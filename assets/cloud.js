/* Online accounts through Supabase (assets/cloud-config.js).
   core.js talks to an account backend through api(method, path, body): server.py when the site runs from it,
   otherwise this file, which answers the same calls with Supabase Auth (email + password) and the progress
   table from supabase/setup.sql. Nothing here runs when cloud-config.js is empty.
   The session (access + refresh token) is kept in localStorage under cadcloud-session, outside the ecad-* keys
   that make up progress, so it is never uploaded or exported. */
(function () {
  'use strict';
  var C = window.ECAD_CLOUD_CONFIG || {};
  if (!C.url || !C.key || !/^https?:$/.test(location.protocol) || typeof fetch !== 'function') return;
  var BASE = String(C.url).replace(/\/+$/, ''), KEY = String(C.key);
  var SS = 'cadcloud-session', REC = 'cadcloud-recovery', MSG = 'cadcloud-msg';
  var me = document.currentScript && document.currentScript.src || '';
  var ROOT = me ? me.replace(/assets\/cloud\.js(\?.*)?$/, '') : '';

  function load() { try { return JSON.parse(localStorage.getItem(SS)) || null; } catch (e) { return null; } }
  function save(s) { if (s) localStorage.setItem(SS, JSON.stringify(s)); else { localStorage.removeItem(SS); localStorage.removeItem('cadcloud-links'); } }
  function nowS() { return Date.now() / 1000; }
  function fromToken(t, user) {
    return { access_token: t.access_token, refresh_token: t.refresh_token,
      expires_at: +t.expires_at || Math.floor(nowS()) + (+t.expires_in || 3600), user: t.user || user || null };
  }
  function err(status, msg) { var e = new Error(msg); e.status = status; return e; }

  /* Links in Supabase's emails (confirm sign-up, reset password) come back with the session in the address
     hash. Take it, clear it from the address bar, and send a password reset on to the Account page. */
  (function () {
    var h = location.hash || '';
    if (!/(access_token|error_description)=/.test(h)) return;
    var q = new URLSearchParams(h.slice(1));
    history.replaceState(null, '', location.pathname + location.search);
    if (q.get('error_description')) {
      sessionStorage.setItem(MSG, 'That email link didn\'t work: ' + q.get('error_description').replace(/\+/g, ' ') + '. Links expire after a while; ask for a new one.');
      return;
    }
    if (!q.get('access_token') || !q.get('refresh_token')) return;
    save(fromToken({ access_token: q.get('access_token'), refresh_token: q.get('refresh_token'),
      expires_at: q.get('expires_at'), expires_in: q.get('expires_in') }));
    if (q.get('type') === 'recovery') {
      localStorage.setItem(REC, '1');
      if (!/account\.html$/.test(location.pathname)) location.replace(ROOT + 'account.html');
    } else if (q.get('type') === 'signup') sessionStorage.setItem(MSG, 'Email confirmed. You\'re signed in.');
  })();

  function nice(j, status) {
    var m = String(j.msg || j.error_description || j.message || j.error || ('HTTP ' + status)), code = String(j.error_code || j.code || '');
    if (/invalid login credentials/i.test(m) || code === 'invalid_credentials') return 'Wrong email or password.';
    if (/email not confirmed/i.test(m) || code === 'email_not_confirmed') return 'Confirm your email first: open the link we emailed you, then sign in.';
    if (/already (been )?registered|already exists/i.test(m) || code === 'user_already_exists') return 'There is already an account with that email. Sign in instead.';
    if (status === 429 || /rate limit/i.test(m)) return 'Too many tries or emails right now. Wait a while (up to an hour) and try again.';
    if (code === 'weak_password' || /password should/i.test(m)) return 'That password is too weak. Use at least 8 characters.';
    if (code === 'same_password' || /different from the old/i.test(m)) return 'The new password has to be different from the old one.';
    if (status >= 500) return 'The account service had a problem. Try again in a minute.';
    return m;
  }
  function req(method, path, body, token, keepalive) {
    var o = { method: method, headers: { apikey: KEY } };
    if (token) o.headers.Authorization = 'Bearer ' + token;
    if (body !== undefined) { o.headers['Content-Type'] = 'application/json'; o.body = JSON.stringify(body); }
    if (keepalive) o.keepalive = true;
    return fetch(BASE + path, o).then(function (r) {
      return r.text().then(function (t) {
        var j = {}; try { j = t ? JSON.parse(t) : {}; } catch (e) {}
        if (!r.ok) { var e = err(r.status, nice(j || {}, r.status)); e.data = j; throw e; }
        return j;
      });
    }, function () { throw err(0, 'Couldn\'t reach the account service. Check your internet connection.'); });
  }

  /* A usable session, refreshed shortly before it expires; null when signed out. */
  var refreshing = null;
  function session() {
    var s = load();
    if (!s || !s.refresh_token) return Promise.resolve(null);
    if (s.expires_at - 60 > nowS()) return Promise.resolve(s);
    if (refreshing) return refreshing;
    refreshing = req('POST', '/auth/v1/token?grant_type=refresh_token', { refresh_token: s.refresh_token })
      .then(function (t) { var n = fromToken(t, s.user); save(n); return n; }, function (e) {
        var again = load();                                  // another tab may have refreshed it already
        if (again && again.access_token !== s.access_token && again.expires_at - 60 > nowS()) return again;
        if (e.status >= 400 && e.status < 500) { save(null); return null; }   // revoked or expired: signed out
        throw e;                                             // offline: keep it and try again later
      })
      .then(function (x) { refreshing = null; return x; }, function (e) { refreshing = null; throw e; });
    return refreshing;
  }
  function authed(method, path, body, keepalive) {
    return session().then(function (s) {
      if (!s) throw err(401, 'Not signed in.');
      return req(method, path, body, s.access_token, keepalive);
    });
  }
  function currentUser() {
    return authed('GET', '/auth/v1/user').then(function (u) { var s = load(); if (s) { s.user = u; save(s); } return u; });
  }

  function pub(u) {
    var m = u.user_metadata || {};
    return { id: u.id, username: u.email, email: u.email, name: m.name || String(u.email || '').split('@')[0],
      team: m.team || '', color: m.color || 'lav', created: Date.parse(u.created_at) || Date.now() };
  }
  var COLORS = { lav: 1, mint: 1, amb: 1, blue: 1, coral: 1 };
  function profile(b, partial) {
    var o = {};
    if ('name' in b || !partial) {
      var n = String(b.name || '').trim();
      if (n.length < 1 || n.length > 40) throw err(400, 'Please enter a name (up to 40 characters).');
      o.name = n;
    }
    if ('team' in b || !partial) o.team = String(b.team || '').trim().slice(0, 60);
    if ('color' in b || !partial) o.color = COLORS[b.color] ? b.color : 'lav';
    return o;
  }
  function checkPw(p) {
    if (typeof p !== 'string' || p.length < 8) throw err(400, 'Use a password of at least 8 characters.');
    if (p.length > 72) throw err(400, 'Use a password of at most 72 characters.');
  }
  function email(v) {
    var e = String(v || '').trim().toLowerCase();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(e)) throw err(400, 'Please enter a valid email address.');
    return e;
  }
  function progress() {
    return authed('GET', '/rest/v1/progress?select=rev,data,updated').then(function (rows) {
      return rows && rows[0] || { rev: 0, data: {}, updated: 0 };
    });
  }
  /* Check a password by signing in with it again (this also renews the session). */
  function confirmPassword(pw, wrong) {
    return currentUser().then(function (u) {
      return req('POST', '/auth/v1/token?grant_type=password', { email: u.email, password: String(pw || '') })
        .then(function (t) { save(fromToken(t, u)); return u; }, function (e) { if (e.status === 400) throw err(401, wrong); throw e; });
    });
  }

  function call(method, path, body, keepalive) {
    return Promise.resolve().then(function () {
      var b = body || {};
      switch (method + ' ' + path) {
        case 'GET status':
          return session().then(function (s) { return { ok: true, server: 'ecad', cloud: true, signedIn: !!s }; },
            function () { return { ok: true, server: 'ecad', cloud: true, signedIn: !!load(), offline: true }; });

        case 'POST register':                              // sign-ups are closed (also turned off in Supabase)
          throw err(403, 'New accounts are closed on this site.');
        case 'POST login':
          return req('POST', '/auth/v1/token?grant_type=password', { email: email(b.email || b.username), password: String(b.password || '') })
            .then(function (t) { save(fromToken(t)); return { user: pub(t.user) }; });

        case 'POST logout': {
          var s0 = load(); save(null); localStorage.removeItem(REC);
          if (!s0) return { ok: true };
          return req('POST', '/auth/v1/logout?scope=local', {}, s0.access_token).catch(function () {}).then(function () { return { ok: true }; });
        }
        case 'POST recover':
          return req('POST', '/auth/v1/recover', { email: email(b.email) }).then(function () { return { ok: true }; });

        case 'GET me':
          return Promise.all([currentUser(), progress()]).then(function (r) { return { user: pub(r[0]), rev: r[1].rev }; });
        case 'PATCH me':
          return authed('PUT', '/auth/v1/user', { data: profile(b, true) }).then(function (u) { return { user: pub(u) }; });

        case 'POST password':
          checkPw(b.new);
          return confirmPassword(b.current, 'Your current password is wrong.')
            .then(function () { return authed('PUT', '/auth/v1/user', { password: b.new }); })
            .then(function () { return authed('POST', '/auth/v1/logout?scope=others', {}).catch(function () {}); })
            .then(function () { return { ok: true }; });
        case 'POST reset-password':                       // after a reset-password email: no old password needed
          checkPw(b.new);
          return authed('PUT', '/auth/v1/user', { password: b.new })
            .then(function () { localStorage.removeItem(REC); return authed('POST', '/auth/v1/logout?scope=others', {}).catch(function () {}); })
            .then(function () { return { ok: true }; });

        case 'POST delete':
          return confirmPassword(b.password, 'Wrong password, so nothing was deleted.')
            .then(function () { return authed('POST', '/rest/v1/rpc/delete_my_account', {}); })
            .then(function () { save(null); localStorage.removeItem(REC); return { ok: true }; });

        case 'GET progress':
          return progress();
        case 'PUT progress':
          return authed('POST', '/rest/v1/rpc/save_progress',
            { p_base: b.base == null ? -1 : +b.base, p_data: b.data || {}, p_force: !!b.force }, keepalive)
            .then(function (r) {
              if (r && r.error === 'conflict') { var e = err(409, 'conflict'); e.data = { rev: r.rev, data: r.data || {}, updated: r.updated }; throw e; }
              return r;
            });
      }
      throw err(404, 'No such API route.');
    });
  }

  /* Drawing PDFs: a private storage bucket (supabase/drawings.sql) that only the site's accounts can read. A page asks
     for a link to each PDF it shows; the links stop working after a few hours. */
  var UK = 'cadcloud-links', LIFE = 6 * 3600, waiting = null;
  function links() { try { return JSON.parse(localStorage.getItem(UK)) || {}; } catch (e) { return {}; } }
  function link(name) {                                      // -> address, or null when this visitor can't have it
    var s = load(); if (!s || !s.user) return Promise.resolve(null);
    var c = links(), h = c.who === s.user.id && c.urls && c.urls[name];
    if (h && h[1] - 1800 > nowS()) return Promise.resolve(h[0]);
    if (!waiting) {                                          // everything a page asks for at once goes in one request
      var names = [], p = new Promise(function (ok) { setTimeout(ok, 30); }).then(function () {
        waiting = null;
        return authed('POST', '/storage/v1/object/sign/packets', { expiresIn: LIFE, paths: names.map(function (n) { return n + '.pdf'; }) });
      }).then(function (rows) {
        var got = {}, k = links(), me = (load() || {}).user; if (!me) return got;
        if (k.who !== me.id) k = { who: me.id, urls: {} };
        (Array.isArray(rows) ? rows : []).forEach(function (r) {
          var u = r.signedURL || r.signedUrl; if (!u || r.error) return;
          var n = String(r.path).replace(/\.pdf$/, ''); got[n] = BASE + '/storage/v1' + u; k.urls[n] = [got[n], nowS() + LIFE];
        });
        try { localStorage.setItem(UK, JSON.stringify(k)); } catch (e) {}
        return got;
      });
      waiting = { names: names, p: p };
    }
    if (waiting.names.indexOf(name) < 0) waiting.names.push(name);
    return waiting.p.then(function (got) { return got[name] || null; }, function () { return null; });
  }

  window.ECAD_CLOUD = {
    call: call,
    packets: {
      link: link,
      signedIn: function () { return !!load(); },
      mayUpload: function () { return authed('POST', '/rest/v1/rpc/can_upload_packets', {}).then(function (x) { return x === true; }); },
      upload: function (name, blob) {                        // used by _build/upload.html only
        return session().then(function (s) {
          if (!s) throw err(401, 'Not signed in.');
          return fetch(BASE + '/storage/v1/object/packets/' + name + '.pdf', { method: 'POST', body: blob,
            headers: { apikey: KEY, Authorization: 'Bearer ' + s.access_token, 'Content-Type': 'application/pdf', 'x-upsert': 'true', 'cache-control': 'max-age=86400' } });
        }).then(function (r) { if (!r.ok) return r.json().catch(function () { return {}; }).then(function (j) { throw err(r.status, nice(j, r.status)); }); });
      }
    },
    recovering: function () { return localStorage.getItem(REC) === '1' && !!load(); },
    flash: function () { var m = sessionStorage.getItem(MSG); sessionStorage.removeItem(MSG); return m; }
  };
})();
