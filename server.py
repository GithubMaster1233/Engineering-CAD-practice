#!/usr/bin/env python3
"""Engineering CAD training site: local web server with accounts.

    python server.py                    open http://localhost:8766 (only this computer can reach it)
    python server.py --port 9000        another port
    python server.py --host 0.0.0.0     let other devices on your network use it too. It is plain HTTP, so only
                                        do this on a network you trust (home, school lab).

It serves the site and a small JSON API under /api/ for accounts. Accounts and each account's progress are
kept in the server_data/ folder next to this file (or the folder named by the ECAD_DATA environment
variable). Passwords are never stored: only a salted PBKDF2-SHA256 hash of each one. Sign-ins use an
HttpOnly, SameSite=Strict cookie. No packages to install: Python 3.8+ standard library only.

Back up server_data/ to keep everyone's progress. Delete it to start over.
"""
import argparse, hashlib, hmac, http.server, json, os, re, secrets, shutil, threading, time, urllib.parse

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.abspath(os.environ.get("ECAD_DATA") or os.path.join(ROOT, "server_data"))
ITERATIONS = 240_000                  # PBKDF2 rounds for new or changed passwords
SESSION_DAYS = 60
MAX_BODY = 16 * 1024 * 1024           # a year of heavy use is well under 2 MB of progress
USER_RE = re.compile(r"^[a-z0-9_.-]{3,24}$")
COLORS = {"lav", "mint", "amb", "blue", "coral"}
COOKIE = "ecad_session"
LOCK = threading.RLock()
# Never served as static files, wherever they sit under ROOT.
HIDDEN_TOP = {"server_data", "_build"}


def now():
    return int(time.time())


def read_json(path, default):
    try:
        with open(path, encoding="utf8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def write_json(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf8") as f:
        json.dump(obj, f, separators=(",", ":"))
    os.replace(tmp, path)                 # atomic: a crash never leaves half a file


def pw_hash(password, salt=None, iterations=ITERATIONS):
    salt = salt or secrets.token_hex(16)
    h = hashlib.pbkdf2_hmac("sha256", password.encode("utf8"), bytes.fromhex(salt), iterations).hex()
    return dict(salt=salt, hash=h, iter=iterations)


def pw_ok(user, password):
    h = pw_hash(password, user["salt"], user["iter"])["hash"]
    return hmac.compare_digest(h, user["hash"])


class Store:
    """users.json: {uid: user}. sessions.json: {sha256(token): {uid, exp}}. progress/<uid>.json: {rev, updated, data}."""

    def __init__(self, folder):
        self.dir = folder
        os.makedirs(os.path.join(folder, "progress"), exist_ok=True)
        self.users = read_json(self.path("users.json"), {})
        self.sessions = read_json(self.path("sessions.json"), {})
        t = now()
        self.sessions = {k: v for k, v in self.sessions.items() if v["exp"] > t and v["uid"] in self.users}
        self.fails = {}

    def path(self, *p):
        return os.path.join(self.dir, *p)

    def save_users(self):
        write_json(self.path("users.json"), self.users)

    def save_sessions(self):
        write_json(self.path("sessions.json"), self.sessions)

    def new_session(self, uid):
        token = secrets.token_urlsafe(32)
        self.sessions[hashlib.sha256(token.encode()).hexdigest()] = dict(uid=uid, exp=now() + SESSION_DAYS * 86400)
        self.save_sessions()
        return token

    def session_uid(self, token):
        if not token:
            return None
        s = self.sessions.get(hashlib.sha256(token.encode()).hexdigest())
        if not s or s["exp"] < now() or s["uid"] not in self.users:
            return None
        return s["uid"]

    def end_session(self, token):
        if token and self.sessions.pop(hashlib.sha256(token.encode()).hexdigest(), None):
            self.save_sessions()

    def end_all_sessions(self, uid, keep=None):
        keep_h = hashlib.sha256(keep.encode()).hexdigest() if keep else None
        self.sessions = {k: v for k, v in self.sessions.items() if v["uid"] != uid or k == keep_h}
        self.save_sessions()

    def progress(self, uid):
        return read_json(self.path("progress", uid + ".json"), dict(rev=0, updated=0, data={}))

    def save_progress(self, uid, data):
        p = self.path("progress", uid + ".json")
        cur = self.progress(uid)
        if os.path.exists(p):
            shutil.copyfile(p, self.path("progress", uid + ".previous.json"))   # one step of undo, kept on the server
        new = dict(rev=cur["rev"] + 1, updated=now(), data=data)
        write_json(p, new)
        return new

    def delete_user(self, uid):
        self.users.pop(uid, None)
        self.save_users()
        self.end_all_sessions(uid)
        for name in (uid + ".json", uid + ".previous.json"):
            try:
                os.remove(self.path("progress", name))
            except FileNotFoundError:
                pass

    # Slow down password guessing: at most 8 failed sign-ins per account and address in 15 minutes.
    def too_many_fails(self, key):
        t = now()
        self.fails[key] = [x for x in self.fails.get(key, []) if x > t - 900]
        return len(self.fails[key]) >= 8

    def failed(self, key):
        self.fails.setdefault(key, []).append(now())


def public(u):
    return {k: u[k] for k in ("id", "username", "name", "team", "color", "created")}


class ApiError(Exception):
    def __init__(self, status, msg):
        super().__init__(msg)
        self.status, self.msg = status, msg


def clean_profile(body, partial=False):
    out = {}
    if "name" in body or not partial:
        name = str(body.get("name") or "").strip()
        if not 1 <= len(name) <= 40:
            raise ApiError(400, "Please enter a name (up to 40 characters).")
        out["name"] = name
    if "team" in body or not partial:
        out["team"] = str(body.get("team") or "").strip()[:60]
    if "color" in body or not partial:
        c = str(body.get("color") or "lav")
        out["color"] = c if c in COLORS else "lav"
    return out


def check_password(pw):
    if not isinstance(pw, str) or len(pw) < 8:
        raise ApiError(400, "Use a password of at least 8 characters.")
    if len(pw) > 200:
        raise ApiError(400, "That password is too long.")


def clean_data(data):
    """Progress is the account's localStorage entries: {key: raw string}. Only the site's own keys are kept."""
    if not isinstance(data, dict):
        raise ApiError(400, "Progress must be an object.")
    out = {}
    for k, v in data.items():
        if isinstance(k, str) and isinstance(v, str) and (k.startswith("ecad-") or k.startswith("ecad:")) and len(k) < 200:
            out[k] = v
    return out


class Handler(http.server.SimpleHTTPRequestHandler):
    server_version = "ECAD"
    sys_version = ""

    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "same-origin")
        super().end_headers()

    def log_message(self, fmt, *args):
        if self.path.startswith("/api/") or (args and str(args[1])[:1] in "45"):
            super().log_message(fmt, *args)

    # ---- static files
    def hidden(self):
        parts = [p for p in urllib.parse.unquote(urllib.parse.urlsplit(self.path).path).split("/") if p]
        if not parts:
            return False
        if parts[0] in HIDDEN_TOP or any(p.startswith(".") for p in parts) or parts[-1].endswith(".py"):
            return True
        full = os.path.abspath(os.path.join(ROOT, *parts))
        return full == DATA or full.startswith(DATA + os.sep)

    def do_GET(self):
        if self.path.startswith("/api/"):
            return self.api("GET")
        if self.hidden():
            return self.send_error(404)
        super().do_GET()

    def do_HEAD(self):
        if self.path.startswith("/api/") or self.hidden():
            return self.send_error(404)
        super().do_HEAD()

    def do_POST(self):
        self.api("POST")

    def do_PUT(self):
        self.api("PUT")

    def do_PATCH(self):
        self.api("PATCH")

    def do_DELETE(self):
        self.api("DELETE")

    # ---- API
    def cookie_token(self):
        for part in (self.headers.get("Cookie") or "").split(";"):
            k, _, v = part.strip().partition("=")
            if k == COOKIE:
                return v
        return None

    def send_json(self, status, obj, cookie=None):
        body = json.dumps(obj).encode("utf8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        if cookie is not None:
            attrs = "; Path=/; HttpOnly; SameSite=Strict"
            self.send_header("Set-Cookie", f"{COOKIE}={cookie}{attrs}; Max-Age={SESSION_DAYS * 86400}" if cookie else f"{COOKIE}={attrs}; Max-Age=0")
        self.end_headers()
        self.wfile.write(body)

    def body(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n > MAX_BODY:
            raise ApiError(413, "That's too much data to save at once.")
        if not n:
            return {}
        try:
            obj = json.loads(self.rfile.read(n).decode("utf8"))
        except (ValueError, UnicodeDecodeError):
            raise ApiError(400, "Bad JSON.")
        if not isinstance(obj, dict):
            raise ApiError(400, "Bad JSON.")
        return obj

    def same_origin(self):
        """Changes must come from this site's own pages: JSON content type and, when the browser sends one, a matching Origin."""
        if "application/json" not in (self.headers.get("Content-Type") or ""):
            return False
        origin = self.headers.get("Origin")
        return not origin or urllib.parse.urlsplit(origin).netloc == self.headers.get("Host")

    def api(self, method):
        route = urllib.parse.urlsplit(self.path).path
        try:
            if method != "GET" and not self.same_origin():
                raise ApiError(403, "Request refused.")
            with LOCK:
                self.route(method, route)
        except ApiError as e:
            self.send_json(e.status, dict(error=e.msg))
        except Exception as e:                      # keep the server up, report the problem
            self.log_error("API error on %s %s: %r", method, route, e)
            self.send_json(500, dict(error="The server hit an error. Check the terminal running server.py."))

    def route(self, method, route):
        S = STORE
        token = self.cookie_token()
        uid = S.session_uid(token)

        if route == "/api/status" and method == "GET":
            return self.send_json(200, dict(ok=True, server="ecad", signedIn=bool(uid)))

        if route == "/api/register" and method == "POST":
            b = self.body()
            username = str(b.get("username") or "").strip().lower()
            if not USER_RE.match(username):
                raise ApiError(400, "Usernames are 3-24 characters: lowercase letters, numbers, dot, dash or underscore.")
            if username in S.users:
                raise ApiError(409, "That username is taken.")
            check_password(b.get("password"))
            u = dict(id=username, username=username, created=int(time.time() * 1000), **clean_profile(b), **pw_hash(b["password"]))
            S.users[username] = u
            S.save_users()
            return self.send_json(201, dict(user=public(u)), cookie=S.new_session(username))

        if route == "/api/login" and method == "POST":
            b = self.body()
            username = str(b.get("username") or "").strip().lower()
            key = (self.client_address[0], username)
            if S.too_many_fails(key):
                raise ApiError(429, "Too many wrong passwords. Wait 15 minutes and try again.")
            u = S.users.get(username)
            if not u or not pw_ok(u, str(b.get("password") or "")):
                if not u:
                    pw_hash("x" * 8)                 # same work either way, so timing doesn't reveal usernames
                S.failed(key)
                raise ApiError(401, "Wrong username or password.")
            S.fails.pop(key, None)
            return self.send_json(200, dict(user=public(u)), cookie=S.new_session(username))

        if route == "/api/logout" and method == "POST":
            S.end_session(token)
            return self.send_json(200, dict(ok=True), cookie="")

        if not uid:
            raise ApiError(401, "Not signed in.")
        u = S.users[uid]

        if route == "/api/me":
            if method == "GET":
                return self.send_json(200, dict(user=public(u), rev=S.progress(uid)["rev"]))
            if method == "PATCH":
                u.update(clean_profile(self.body(), partial=True))
                S.save_users()
                return self.send_json(200, dict(user=public(u)))

        if route == "/api/password" and method == "POST":
            b = self.body()
            if not pw_ok(u, str(b.get("current") or "")):
                raise ApiError(401, "Your current password is wrong.")
            check_password(b.get("new"))
            u.update(pw_hash(b["new"]))
            S.save_users()
            S.end_all_sessions(uid, keep=token)      # sign out every other device
            return self.send_json(200, dict(ok=True))

        if route == "/api/delete" and method == "POST":
            if not pw_ok(u, str(self.body().get("password") or "")):
                raise ApiError(401, "Wrong password, so nothing was deleted.")
            S.delete_user(uid)
            return self.send_json(200, dict(ok=True), cookie="")

        if route == "/api/progress":
            if method == "GET":
                return self.send_json(200, S.progress(uid))
            if method == "PUT":
                b = self.body()
                cur = S.progress(uid)
                if not b.get("force") and int(b.get("base", -1)) != cur["rev"]:
                    # Saved from another device since this browser last synced: send the newer copy back.
                    return self.send_json(409, dict(error="conflict", **cur))
                new = S.save_progress(uid, clean_data(b.get("data")))
                return self.send_json(200, dict(rev=new["rev"], updated=new["updated"]))

        raise ApiError(404, "No such API route.")


STORE = None


def main():
    global STORE
    ap = argparse.ArgumentParser(description="Engineering CAD training site with accounts")
    ap.add_argument("port", nargs="?", type=int, default=None, help="port (default 8766)")
    ap.add_argument("--port", dest="port_opt", type=int, default=8766)
    ap.add_argument("--host", default="127.0.0.1", help="127.0.0.1 = this computer only (default); 0.0.0.0 = your network too")
    a = ap.parse_args()
    port = a.port or a.port_opt
    STORE = Store(DATA)
    srv = http.server.ThreadingHTTPServer((a.host, port), Handler)
    print(f"Engineering CAD site: http://localhost:{port}")
    print(f"Accounts and progress are saved in {DATA}")
    if a.host not in ("127.0.0.1", "localhost"):
        print("Other devices on your network can open it at this computer's address. Plain HTTP: use trusted networks only.")
    print("Press Ctrl+C to stop.")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
