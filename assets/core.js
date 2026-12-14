/* Engineering CAD training site: shared engine.
   Question catalog, answer checking, ELO with rating protection, spaced-repetition review, error log,
   settings and accounts. Progress lives in localStorage; with server.py it is also saved to the server (see "server accounts"). */
(function () {
  'use strict';
  var E = window.ECAD = {};
  var CAT = window.ECAD_CAT || { q: [], tests: {} };
  var BY = {};
  CAT.q.forEach(function (q) { BY[q.id] = q; });
  E.all = CAT.q; E.tests = CAT.tests;
  E.q = function (id) { return BY[id]; };
  E.test = function (tid) { return CAT.tests[tid]; };
  E.days = (window.ECAD_DAYS || { days: [] }).days;
  E.UP = window.ECAD_UP || '';

  /* ---------- storage ---------- */
  E.get = function (k, d) { try { var v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } };
  E.set = function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} E._cache = null; };
  E.esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };
  E.today = function (d) {
    d = d || new Date();
    return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
  };
  E.fmt = function (ms) {
    var s = Math.max(0, Math.floor(ms / 1000)), h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60); s = s % 60;
    return h + ':' + (m < 10 ? '0' : '') + m + ':' + (s < 10 ? '0' : '') + s;
  };
  E.mins = function (ms) { var m = Math.round(ms / 60000); return m < 60 ? m + ' min' : Math.floor(m / 60) + ' h ' + String(m % 60).padStart(2, '0') + ' min'; };
  E.sig = function (x) { var a = Math.abs(x); return a === 0 ? '0' : a >= 100 ? x.toFixed(2) : a >= 1 ? x.toFixed(4) : x.toPrecision(4); };

  /* ---------- accounts (local profiles) ----------
     Each account's data is the set of ecad-* / ecad:* keys. The active account's data is "live" (what every page reads);
     the others are packed into one stash key each. Theme and menu state are per device, not per account. */
  var AK = 'cadacct', DEVICE = { 'ecad-theme': 1, 'ecad-nav': 1 };
  E.liveKeys = function () {
    var ks = [];
    for (var i = 0; i < localStorage.length; i++) { var k = localStorage.key(i); if ((k.indexOf('ecad-') === 0 || k.indexOf('ecad:') === 0) && !DEVICE[k]) ks.push(k); }
    return ks;
  };
  E.accounts = function () { var a = E.get(AK, null); return a && a.list ? a : { cur: null, list: [] }; };
  E.account = function () { var su = E.serverUser(); if (su) return su; var a = E.accounts(); return a.list.filter(function (x) { return x.id === a.cur; })[0] || null; };
  function saveAccts(a) { localStorage.setItem(AK, JSON.stringify(a)); }
  function stashLive(id) {
    var o = {}, ks = E.liveKeys();
    ks.forEach(function (k) { o[k] = localStorage.getItem(k); });
    localStorage.setItem(AK + ':' + id, JSON.stringify(o));          // throws if storage is full: nothing is removed then
    ks.forEach(function (k) { localStorage.removeItem(k); });
  }
  function unstash(id) {
    var o = E.get(AK + ':' + id, {});
    Object.keys(o).forEach(function (k) { localStorage.setItem(k, o[k]); });
    localStorage.removeItem(AK + ':' + id);
  }
  /* p: {name, team, color, compDate, targetElo}. The first account keeps any progress already in this browser. */
  E.createAccount = function (p) {
    var a = E.accounts(), id = 'a' + Date.now().toString(36);
    if (a.cur) stashLive(a.cur);
    a.list.push({ id: id, name: p.name, team: p.team || '', color: p.color || 'lav', created: Date.now() });
    a.cur = id; saveAccts(a);
    var set = E.get('ecad-set', {}); if (p.compDate != null) set.compDate = p.compDate; if (p.targetElo) set.targetElo = p.targetElo; E.set('ecad-set', set);
    E._cache = null; return id;
  };
  E.updateAccount = function (p) {
    var a = E.accounts(); a.list.forEach(function (x) { if (x.id === a.cur) { x.name = p.name; x.team = p.team || ''; x.color = p.color || x.color; } }); saveAccts(a);
    if (p.compDate != null) E.setSetting('compDate', p.compDate);
    if (p.targetElo) E.setSetting('targetElo', p.targetElo);
  };
  E.switchAccount = function (id) {
    var a = E.accounts(); if (id === a.cur || !a.list.some(function (x) { return x.id === id; })) return;
    if (a.cur) stashLive(a.cur); else E.liveKeys().forEach(function (k) { localStorage.removeItem(k); });
    unstash(id); a.cur = id; saveAccts(a); E._cache = null;
  };
  E.deleteAccount = function (id) {
    var a = E.accounts();
    if (id === a.cur) {
      E.liveKeys().forEach(function (k) { localStorage.removeItem(k); });
      a.cur = null;
      var next = a.list.filter(function (x) { return x.id !== id; })[0];
      if (next) { unstash(next.id); a.cur = next.id; }
    } else localStorage.removeItem(AK + ':' + id);
    a.list = a.list.filter(function (x) { return x.id !== id; }); saveAccts(a); E._cache = null;
  };
  /* Summary of a stored (inactive) account without switching to it. */
  E.accountSummary = function (id) {
    var a = E.accounts(), o = id === a.cur ? null : E.get(AK + ':' + id, {});
    var read = function (k, d) { if (!o) return E.get(k, d); try { return o[k] == null ? d : JSON.parse(o[k]); } catch (e) { return d; } };
    var evs = read('ecad-ev', []), blocks = 0;
    E.days.forEach(function (d) { d.blocks.forEach(function (b) { var s = read('ecad:s:' + b.id, null); if (s && s.attempts && s.attempts.length) blocks++; }); });
    return { answers: evs.length, solved: Object.keys(evs.reduce(function (m, e) { if (e.ok) m[e.q] = 1; return m; }, {})).length, blocks: blocks };
  };

  /* ---------- server accounts ----------
     Opened through server.py, accounts live on the server (username + password) and each account's progress is
     saved there. This browser keeps a working copy (the live ecad-* keys): changes upload a few seconds after
     they happen, and a newer copy from another device is merged in when a page opens.
     Opened any other way (a static host such as GitHub Pages, or index.html directly) there is no server and the
     browser-only profiles above are used. The Claude API key never leaves this browser. */
  var SK = 'cadsrv';                 // {user, rev, keys: {key: hash at last sync}}: whose data the live keys are
  E.srvInfo = function () { return E.get(SK, null); };
  E.serverUser = function () { var s = E.srvInfo(); return s && s.user || null; };
  E.serverMode = null;               // null = not checked yet, then true / false
  /* Online accounts (assets/cloud.js) answer the same calls when server.py isn't there and Supabase is set up. */
  var CLOUD = window.ECAD_CLOUD || null, viaCloud = false;
  E.cloudMode = function () { return viaCloud; };
  function api(method, path, body, keepalive) {
    if (viaCloud) return CLOUD.call(method, path, body, keepalive);
    var o = { method: method, credentials: 'same-origin', headers: {} };
    if (body !== undefined) { o.headers['Content-Type'] = 'application/json'; o.body = JSON.stringify(body); }
    if (keepalive) o.keepalive = true;
    return fetch('/api/' + path, o).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (j) {
        if (!r.ok) { var e = new Error(j.error || 'HTTP ' + r.status); e.status = r.status; e.data = j; throw e; }
        return j;
      });
    });
  }
  E.api = api;

  /* Drawing packets (pdf/tests/<test>.pdf). The tournaments' PDFs aren't published with the site: a hosted copy gets them
     from private storage (assets/cloud.js), which only the site's accounts can read. */
  var PK = {};
  function pkName(src) { var m = /pdf\/tests\/([\w-]+)\.pdf/.exec(src || ''); return m ? m[1] : null; }
  E.packet = {
    name: pkName,
    /* The address that shows a packet: the site's own file, else a private link for this account, else null. Keeps any #page=… part. */
    find: function (src) {
      var base = src.split('#')[0], hash = src.slice(base.length), n = pkName(src);
      if (!n || !/^https?:$/.test(location.protocol)) return Promise.resolve(src);
      if (!PK[n]) PK[n] = fetch(base, { method: 'HEAD' }).then(function (r) { return r.status !== 404; }, function () { return true; })
        .then(function (there) { return there ? base : CLOUD && CLOUD.packets ? CLOUD.packets.link(n) : null; });
      return PK[n].then(function (u) { return u ? u + hash : null; });
    },
    /* Shown where a packet is missing. */
    box: function () {
      var d = document.createElement('div'), me = document.querySelector('#top-acct'); d.className = 'pk-box';
      if (!CLOUD || !CLOUD.packets) { d.hidden = true; return d; }
      d.innerHTML = CLOUD.packets.signedIn()
        ? '<p>The PDF of these drawings couldn\'t be loaded. Reload the page to try again.</p>'
        : '<p><b>Sign in to see the PDF</b> of the assembly and every part here.</p><a class="pill pill-lav" href="' + E.esc(me ? me.getAttribute('href') : 'account.html') + '">Sign in</a>';
      return d;
    }
  };

  /* A hosted copy (e.g. on Vercel) has no tournament PDF packets: point links to a missing packet at the Test
     Exchange instead of a 404. Only links into pdf/tests/ are checked, once per file. */
  (function () {
    if (!/^https?:$/.test(location.protocol) || typeof fetch !== 'function') return;
    var links = [].slice.call(document.querySelectorAll('a[href*="pdf/tests/"]'));
    links.forEach(point);
    function point(a) {
      var u = a.getAttribute('href');
      E.packet.find(u).then(function (at) {
        if (at) {
          if (at !== u) { a.setAttribute('href', at); a.setAttribute('target', '_blank'); }
          return;
        }
        var to = a.getAttribute('data-online'), what = a.getAttribute('data-online-title') || 'Science Olympiad Test Exchange';
        if (!to || to === 'none') {   // nothing public to point at: say so instead of linking a search page
          a.removeAttribute('href'); a.removeAttribute('target');
          a.title = 'These drawings aren\'t posted anywhere public, so this online copy can\'t show them.';
          a.textContent = 'Drawings: not posted publicly'; return;
        }
        a.setAttribute('href', to); a.setAttribute('rel', 'noopener');
        a.title = 'This online copy has no tournament packets: get the drawings from ' + what + '.';
        var b = a.querySelector('b'), sub = a.querySelector('.rc-txt span');
        if (b) b.textContent = 'Drawings ↗'; else a.textContent = 'Drawings: ' + what + ' ↗';
        if (sub) sub.textContent = what + '. ' + (a.getAttribute('data-online-note') || '');
      });
    }
  })();
  function hs(s) { var h = 5381, i = s.length; while (i) h = (h * 33) ^ s.charCodeAt(--i); return (h >>> 0).toString(36) + '.' + s.length; }
  /* What gets uploaded: every live key, minus the API key inside the settings. */
  function snapshot() {
    var o = {};
    E.liveKeys().forEach(function (k) {
      var v = localStorage.getItem(k);
      if (k === 'ecad-set') { try { var s = JSON.parse(v); delete s.apiKey; v = JSON.stringify(s); } catch (e) {} }
      o[k] = v;
    });
    return o;
  }
  function hashes(data) { var h = {}; Object.keys(data).forEach(function (k) { h[k] = hs(data[k]); }); return h; }
  /* Both sides changed one value: arrays are combined (no duplicates, in time order when items have t),
     objects are combined key by key, and anything else keeps this browser's value. */
  function mergeJSON(a, b, depth) {
    if (Array.isArray(a) && Array.isArray(b)) {
      var seen = {}, out = [];
      a.concat(b).forEach(function (x) { var j = JSON.stringify(x); if (!seen[j]) { seen[j] = 1; out.push(x); } });
      if (out.every(function (x) { return x && typeof x.t === 'number'; })) out.sort(function (x, y) { return x.t - y.t; });
      return out;
    }
    if (a && b && typeof a === 'object' && typeof b === 'object' && !Array.isArray(a) && !Array.isArray(b) && depth < 3) {
      var o = {};
      Object.keys(b).forEach(function (k) { o[k] = b[k]; });
      Object.keys(a).forEach(function (k) { o[k] = k in b ? mergeJSON(a[k], b[k], depth + 1) : a[k]; });
      return o;
    }
    return a;
  }
  /* Three-way merge of local vs server, given the hashes both sides had at the last sync. */
  function merge3(local, remote, base) {
    var out = {}, keys = {};
    Object.keys(local).concat(Object.keys(remote)).forEach(function (k) { keys[k] = 1; });
    Object.keys(keys).forEach(function (k) {
      var L = local[k], R = remote[k], b = base[k], v;
      if (L === undefined) v = (b !== undefined && hs(R) === b) ? undefined : R;          // deleted here, unchanged there
      else if (R === undefined) v = (b !== undefined && hs(L) === b) ? undefined : L;     // deleted there, unchanged here
      else if (L === R || hs(R) === b) v = L;
      else if (hs(L) === b) v = R;
      else { try { v = JSON.stringify(mergeJSON(JSON.parse(L), JSON.parse(R), 0)); } catch (e) { v = L; } }
      if (v !== undefined) out[k] = v;
    });
    return out;
  }
  /* Replace the live keys with data, keeping this browser's API key if it is the same person. */
  function applyLive(data, sameUser) {
    var key = sameUser ? E.get('ecad-set', {}).apiKey : '';
    E.liveKeys().forEach(function (k) { localStorage.removeItem(k); });
    Object.keys(data).forEach(function (k) { localStorage.setItem(k, data[k]); });
    if (key) { var s = E.get('ecad-set', {}); s.apiKey = key; localStorage.setItem('ecad-set', JSON.stringify(s)); }
    E._cache = null;
  }
  function changedSinceSync(info) {
    var now = hashes(snapshot()), base = info.keys || {};
    var ks = Object.keys(now).concat(Object.keys(base));
    return ks.some(function (k) { return now[k] !== base[k]; });
  }
  function workIn(data) {
    var n = 0; try { n = JSON.parse(data['ecad-ev'] || '[]').length; } catch (e) {}
    Object.keys(data).forEach(function (k) { if (k.indexOf('ecad:s:') === 0) n++; });
    return n;
  }
  E.localWork = function () { return workIn(snapshot()); };
  var pushing = null;
  /* Upload the live data if it changed. A conflict (another device saved first) merges and tries again. */
  E.srvPush = function (keepalive) {
    var info = E.srvInfo();
    if (!info || !info.user || info.expired || pushing) return pushing || Promise.resolve();
    var data = snapshot();
    if (!changedSinceSync(info)) return Promise.resolve();
    var body = { data: data, base: info.rev };
    if (keepalive && JSON.stringify(body).length > 60000) keepalive = false;   // browsers cap keepalive bodies
    pushing = api('PUT', 'progress', body, keepalive).then(function (r) {
      info.rev = r.rev; info.keys = hashes(data); E.set(SK, info);
    }, function (e) {
      if (e.status === 409 && e.data) {
        var merged = merge3(snapshot(), e.data.data || {}, info.keys || {});
        applyLive(merged, true);
        info.rev = e.data.rev; info.keys = hashes(e.data.data || {}); E.set(SK, info);
        pushing = null; return E.srvPush();
      }
      if (e.status === 401) { info.expired = true; E.set(SK, info); }
    }).then(function () { pushing = null; }, function () { pushing = null; });
    return pushing;
  };
  /* Start using a server account in this browser. guest: what to do with progress that belongs to no account
     ('merge' adds it to the account; anything else drops it). Progress left by a different account that never
     uploaded is parked for that account's next sign-in. */
  E.srvAdopt = function (user, guest) {
    return api('GET', 'progress').then(function (p) {
      var info = E.srvInfo(), local = snapshot(), remote = p.data || {}, merged = remote;
      if (info && info.user && info.user.id !== user.id && changedSinceSync(info)) localStorage.setItem('cadsrv-park:' + info.user.id, JSON.stringify(local));
      if (!(info && info.user)) {
        // The live keys are browser-only progress: the active local profile's, or a guest's. Kept unless added.
        var a = E.accounts();
        if (guest === 'merge') { if (a.cur) a.list = a.list.filter(function (x) { return x.id !== a.cur; }); }
        else if (workIn(local)) { if (a.cur) stashLive(a.cur); else localStorage.setItem('cadsrv-guest', JSON.stringify(local)); }
        if (a.list.length || a.cur) { a.cur = null; saveAccts(a); }
      }
      var parked = E.get('cadsrv-park:' + user.id, null);
      if (info && info.user && info.user.id === user.id) merged = merge3(local, remote, info.keys || {});
      else if (!(info && info.user) && guest === 'merge') merged = merge3(local, remote, {});
      if (parked) { merged = merge3(parked, merged, {}); localStorage.removeItem('cadsrv-park:' + user.id); }
      applyLive(merged, !!(info && info.user && info.user.id === user.id));
      E.set(SK, { user: user, rev: p.rev, keys: hashes(remote) });
      return E.srvPush();
    });
  };
  E.srvSignOut = function () {
    return E.srvPush().then(function () { return api('POST', 'logout', {}); }).catch(function () {}).then(function () {
      var info = E.srvInfo();
      if (info && info.user && changedSinceSync(info)) localStorage.setItem('cadsrv-park:' + info.user.id, JSON.stringify(snapshot()));
      E.liveKeys().forEach(function (k) { localStorage.removeItem(k); });
      localStorage.removeItem(SK); E._cache = null;
    });
  };
  E.srvForget = function () {          // the account was deleted on the server
    E.liveKeys().forEach(function (k) { localStorage.removeItem(k); });
    localStorage.removeItem(SK); E._cache = null;
  };
  /* Add other progress (a browser-only profile or the guest copy) into the signed-in account. */
  E.srvMergeIn = function (data) { applyLive(merge3(snapshot(), data, {}), true); return E.srvPush(); };
  E.stashData = function (id) { return E.get(AK + ':' + id, {}); };
  E.dropLocalProfile = function (id) { var a = E.accounts(); localStorage.removeItem(AK + ':' + id); a.list = a.list.filter(function (x) { return x.id !== id; }); if (a.cur === id) a.cur = null; saveAccts(a); };
  E.srvUpdateUser = function (user) { var info = E.srvInfo(); if (info) { info.user = user; E.set(SK, info); } };
  /* On every page: find out whether the server is there, pull a newer copy if another device saved one, then keep
     uploading changes. Resolves with the status once known. */
  E.srvReady = (typeof fetch === 'function' && /^https?:$/.test(location.protocol) ? api('GET', 'status') : Promise.reject(new Error('no server')))
    .then(function (st) { if (st.server !== 'ecad') throw new Error('not this server'); return st; })
    .catch(function (e) { if (!CLOUD) throw e; viaCloud = true; return CLOUD.call('GET', 'status'); })   // server.py first, then Supabase
    .then(function (st) {
      if (st.server !== 'ecad') throw new Error('not this server');
      E.serverMode = true;
      var info = E.srvInfo();
      if (!st.signedIn) { if (info && info.user && !info.expired) { info.expired = true; E.set(SK, info); } return st; }
      return api('GET', 'me').then(function (me) {
        info = E.srvInfo();
        if (!info || !info.user || info.user.id !== me.user.id) return E.srvAdopt(me.user, 'merge').then(function () { location.reload(); return st; });
        info.user = me.user; delete info.expired; E.set(SK, info);
        if (me.rev !== info.rev) {
          return api('GET', 'progress').then(function (p) {
            var before = JSON.stringify(snapshot()), merged = merge3(snapshot(), p.data || {}, info.keys || {});
            applyLive(merged, true);
            info.rev = p.rev; info.keys = hashes(p.data || {}); E.set(SK, info);
            if (JSON.stringify(snapshot()) !== before && !sessionStorage.getItem('cadsrv-reloaded')) { sessionStorage.setItem('cadsrv-reloaded', '1'); location.reload(); }
            return E.srvPush().then(function () { return st; });
          });
        }
        sessionStorage.removeItem('cadsrv-reloaded');
        return st;
      });
    })
    .catch(function (e) { if (E.serverMode !== true) E.serverMode = false; return { ok: false, signedIn: false, error: String(e && e.message || e) }; });
  E.srvReady.then(function () {
    if (!E.serverMode) return;
    setInterval(function () { E.srvPush(); }, 4000);
    window.addEventListener('pagehide', function () { E.srvPush(true); });
    document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'hidden') E.srvPush(true); });
  });

  /* ---------- settings ---------- */
  var DEF = { compDate: '', targetElo: 1400, mode: 'ranked', timed: true, count: 5, apiKey: '', assist: 1, detail: 'normal', style: 'coach', paceAdjust: true };
  E.settings = function () { var s = E.get('ecad-set', {}); var o = {}; for (var k in DEF) o[k] = s[k] === undefined ? DEF[k] : s[k]; return o; };
  E.setSetting = function (k, v) { var s = E.get('ecad-set', {}); s[k] = v; E.set('ecad-set', s); };

  /* ---------- difficulty ---------- */
  E.TIERS = [['Beginner', 0, 3], ['Intermediate', 3, 4.5], ['Advanced', 4.5, 6], ['Expert', 6, 8], ['Godly', 8, 99]];
  E.tierOfLv = function (lv) { for (var i = 0; i < E.TIERS.length; i++) if (lv < E.TIERS[i][2]) return E.TIERS[i][0]; return 'Godly'; };
  E.RANKS = [[0, 'Beginner'], [800, 'Intermediate'], [1000, 'Advanced'], [1200, 'Expert'], [1400, 'Master'], [1600, 'Grandmaster'], [1800, 'Godly']];
  E.rank = function (r) { var n = E.RANKS[0][1]; E.RANKS.forEach(function (x) { if (r >= x[0]) n = x[1]; }); return n; };
  E.nextRank = function (r) { for (var i = 0; i < E.RANKS.length; i++) if (r < E.RANKS[i][0]) return E.RANKS[i]; return null; };
  E.CATS = ['Part Modeling', 'Sketching', 'Assemblies', 'Mass Properties', 'Technical Drawings', 'Advanced Features'];
  E.DED = [0, 0.10, 0.25, 0.50, 1];
  E.ASSIST = ['No help', 'General hint', 'Specific hint', 'Step-by-step guidance', 'Full solution'];
  E.START_R = 700;
  E.qRating = function (lv) { return 500 + 140 * lv; };
  E.lvOfRating = function (r) { return (r - 500) / 140; };
  E.SRC = { tourn: 'Tournament tests', lib: 'Practice Exam Library', wd: 'Weekday Weekend', mm: 'Model Mania', os: 'Onshape challenge' };

  E.lv = function (q) { return q.lv; };
  E.tier = function (q) { return E.tierOfLv(E.lv(q)); };
  E.cats = function (q) { return q.cat; };
  E.keyOf = function (q) { return q.key ? JSON.parse(atob(q.key)) : null; };
  E.badge = function (q) {
    var lv = E.lv(q), t = E.tierOfLv(lv);
    return '<span class="tier t-' + t.toLowerCase() + '" title="Level ' + lv.toFixed(1) + ' of 10 · classification confidence ' + Math.round(q.cf * 100) + '%">' +
      t + ' <small>' + lv.toFixed(1) + ' · ' + Math.round(q.cf * 100) + '%</small></span>';
  };
  E.qTitle = function (q) {
    if (q.tid) { var T = E.test(q.tid); return T.n + ' · ' + q.n; }
    return q.n;
  };
  E.srcLabel = function (q) { return q.tid ? E.test(q.tid).ev : E.SRC[q.src]; };

  /* ---------- answer checking ---------- */
  E.MASS = { lb: 453.59237, oz: 28.349523125, g: 1, kg: 1000 };
  E.LEN = { 'in': 25.4, mm: 1, cm: 10, m: 1000, yd: 914.4 };
  E.VOL = { 'mm³': 1, 'cm³': 1000, 'in³': 16387.064, 'm³': 1e9 };
  /* What an item measures: 'len' (center of mass), 'vol' (part volume) or 'mass'. */
  E.measure = function (q) { var c = q.ck || q.kind, r = q.rec || q.record; return c === 'com' || r === 'com' ? 'len' : c === 'vol' || r === 'vol' ? 'vol' : 'mass'; };
  E.unitsOf = function (q) { return { len: E.LEN, vol: E.VOL, mass: E.MASS }[E.measure(q)]; };
  var NUM_RE = /[-+−]?(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?/gi;
  E.nums = function (s) { return (String(s).replace(/,(?=\d{3}\b)/g, '').match(NUM_RE) || []).map(function (x) { return parseFloat(x.replace('−', '-')); }); };
  E.unitFromText = function (s, kind) {
    s = String(s).toLowerCase();
    if (kind === 'vol') {
      s = s.replace(/\^\s*3|\*\*\s*3/g, '³');
      if (/mm\s*(?:³|3\b)|cubic\s*mill/.test(s)) return 'mm³';
      if (/cm\s*(?:³|3\b)|\bcc\b|cubic\s*cent/.test(s)) return 'cm³';
      if (/in\s*(?:³|3\b)|cubic\s*inch/.test(s)) return 'in³';
      if (/(?:^|[^a-z])m\s*(?:³|3\b)|cubic\s*met/.test(s)) return 'm³';
      return null;
    }
    if (kind === 'mass') {
      if (/ounce|\boz/.test(s)) return 'oz';
      if (/\blb|pound/.test(s)) return 'lb';
      if (/\bkg|kilogram/.test(s)) return 'kg';
      if (/\bg\b|gram/.test(s)) return 'g';
    } else {
      if (/\bmm\b|millimet/.test(s)) return 'mm';
      if (/\bcm\b/.test(s)) return 'cm';
      if (/\bin\b|inch|"/.test(s)) return 'in';
      if (/\byd\b|yard/.test(s)) return 'yd';
    }
    return null;
  };
  E.keyText = function (q) {
    var k = E.keyOf(q);
    if (k == null) return q.how === 'video' ? 'in the solution video' : q.how === 'model' ? 'in the answer-key model' : 'no key (self-check)';
    return (Array.isArray(k) ? k.map(E.sig).join(', ') : E.sig(k)) + ' ' + q.u;
  };
  /* q needs ck ('vol'|'mass'|'com'), u, key (or override); returns {ok, cls, html, type} */
  E.check = function (q, raw, unit, tol) {
    var tl = Math.max(tol, q.tol || 0), key = E.keyOf(q);
    if (q.ck === 'mass' || q.ck === 'vol') {
      var vol = q.ck === 'vol', F = vol ? E.VOL : E.MASS;
      var v = E.nums(raw[0]);
      if (!v.length) return { ok: false, empty: true, html: 'Type a number first.' };
      var ug = v[0] * (F[unit] || F[q.u]), kg = key * F[q.u], err = (ug - kg) / kg;
      if (q.atol) {       // Weekday Weekend parts: the part page's own tolerance (grams or pounds), plus the rounding of what was typed
        var dec = /\.(\d+)/.exec(String(raw[0]).replace(/,/g, '')), step = 0.5 * Math.pow(10, -(dec ? dec[1].length : 0)) * (F[unit] || F[q.u]) / kg;
        tl = q.atol / key + Math.min(step, 0.006) + 1e-9;
      }
      if (Math.abs(err) <= tl) return { ok: true, html: '✓ Correct, within ' + (Math.round(Math.abs(err) * 1e5) / 1e3) + '% of the key.' };
      var pct = (err > 0 ? '+' : '') + (Math.abs(err) < 5e-4 ? E.sig(err * 100) : Math.round(err * 1e4) / 100) + '%', ratio = ug / kg, hint = '', type = '';
      (vol ? [[16387.064, 'mm³ vs in³ (25.4³)'], [1000, 'cm³ vs mm³'], [16.387064, 'in³ vs cm³'], [46656, 'yards vs inches (36³)'], [1e6, 'm³ vs cm³'], [1e9, 'm³ vs mm³']]
        : [[453.59237, 'lb vs g'], [28.349523125, 'oz vs g'], [16, 'lb vs oz'], [1000, 'kg vs g'], [46656, 'yards vs inches (36³)'], [16387.064, 'mm vs in (25.4³)'], [16.387064, 'in³ vs cm³']]).forEach(function (p) {
        if (!hint && (Math.abs(ratio / p[0] - 1) < 0.03 || Math.abs(ratio * p[0] - 1) < 0.03)) { hint = ' Off by a factor of ~' + p[0] + ': looks like a units mix-up (' + p[1] + ').'; type = 'units'; }
      });
      if (q.atol && Math.abs(err) < 0.005) { hint = ' Very close: type every decimal Onshape shows. If it still misses, look for one small wrong dimension or fillet.'; type = err > 0 ? 'heavy' : 'light'; }
      if (!hint && Math.abs(err) > 0.25) { hint = vol ? ' A big miss. Check the overall size and the document units first.' : ' A big miss. Check the material first, then the overall size.'; type = 'big'; }
      else if (!hint) {
        type = err > 0 ? 'heavy' : 'light';
        hint = vol ? (err > 0 ? ' Too big: a missing cut, hole or fillet, or a feature extruded too far.' : ' Too small: a cut too deep, or a missing boss or rib.')
          : err > 0 ? ' Too heavy: a missing cut, hole or fillet, a feature extruded too far, or the wrong material.'
          : ' Too light: a cut too deep, a missing boss or rib, or the wrong material.';
      }
      return { ok: false, type: type, err: err, html: '✗ Not yet: ' + pct + ' from the key.' + hint };
    }
    var xs = raw.map(function (r) { var n = E.nums(r); return n.length ? n[0] : NaN; });
    if (xs.some(isNaN)) return { ok: false, empty: true, html: 'Fill in X, Y and Z.' };
    var u = xs.map(function (x) { return x * E.LEN[unit]; }), k = key.map(function (x) { return x * E.LEN[q.u]; });
    var mag = Math.sqrt(k[0] * k[0] + k[1] * k[1] + k[2] * k[2]);
    var d = [u[0] - k[0], u[1] - k[1], u[2] - k[2]], dist = Math.sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2]);
    var lim = tl * Math.max(mag, 1);
    if (dist <= lim) return { ok: true, html: '✓ Correct center of mass (off by ' + E.sig(dist / E.LEN[unit]) + ' ' + unit + ').' };
    var flips = 0, bad = 0;
    var parts = ['X', 'Y', 'Z'].map(function (a, i) {
      if (Math.abs(d[i]) <= lim / Math.sqrt(3)) return a + ' ✓';
      bad++;
      var flip = Math.abs(u[i] + k[i]) <= lim && Math.abs(k[i]) > lim; if (flip) flips++;
      return '<b>' + a + (flip ? ' sign flipped' : ' off by ' + (d[i] > 0 ? '+' : '') + E.sig(d[i] / E.LEN[unit]) + ' ' + unit) + '</b>';
    });
    var hint2 = parts.join(' · ') + '. ' + (bad === 3 ? 'All three axes are off, so check the origin/fixed part first, or a part with the wrong size or material.'
      : 'Look at mates that position parts along the flagged axis, or a part whose size or material is wrong.');
    return { ok: false, type: flips ? 'com-sign' : bad === 3 ? 'com-all' : 'com-axis', html: '✗ Not yet. ' + hint2 };
  };
  E.ERR_LABEL = { units: 'Units mix-up', big: 'Big miss (material or size)', heavy: 'Too big (missing cut/fillet)', light: 'Too small (cut too deep / missing feature)',
    'com-all': 'COM: origin or base placement', 'com-axis': 'COM: one mate/axis', 'com-sign': 'COM: sign flipped (orientation)', gave: 'Gave up / not finished', revealed: 'Looked at the answer' };

  /* ---------- error log ---------- */
  E.errors = function () { return E.get('ecad-err', []); };
  E.logError = function (e) {
    var all = E.errors();
    e.t = e.t || Date.now();
    e.prev = all.filter(function (x) { return x.q === e.q; }).length;
    all.push(e); E.set('ecad-err', all);
  };

  /* ---------- events, review queue ---------- */
  E.events = function () { return E.get('ecad-ev', []); };
  E.record = function (ev) {
    ev.t = ev.t || Date.now();
    var all = E.events(); all.push(ev); E.set('ecad-ev', all);
    E.srUpdate(ev);
  };
  var DAY = 86400000, INT = [1, 3, 7, 14];
  E.sr = function () { return E.get('ecad-sr', {}); };
  E.srAdd = function (qid, why) {
    var s = E.sr(), cur = s[qid];
    if (cur && !cur.done) { if (why && cur.why.indexOf(why) < 0) cur.why += ', ' + why; }
    else s[qid] = { st: 0, due: Date.now() + DAY, why: why || 'added', added: Date.now() };
    E.set('ecad-sr', s);
  };
  E.srRemove = function (qid) { var s = E.sr(); delete s[qid]; E.set('ecad-sr', s); };
  E.srUnderstood = function (qid) { var s = E.sr(); if (s[qid]) { s[qid].done = true; s[qid].doneAt = Date.now(); E.set('ecad-sr', s); } };
  E.srUpdate = function (ev) {
    if (ev.src === 'review') {
      // ev.rf: the missed questions this part was a review for (a different part built the same way).
      var s = E.sr(), fast = ev.tg && ev.ms && ev.ms <= ev.tg;
      (ev.rf || [ev.q]).forEach(function (id) {
        var c = s[id] || { st: 0, why: 'review', added: Date.now() };
        if (ev.ok && !ev.rv && (ev.a || 0) < 2) {
          c.st += ev.rf || fast ? 2 : 1;      // a part you had never seen proves more than the same one again
          if (c.st >= 4) { c.done = true; c.doneAt = Date.now(); }
          c.due = Date.now() + INT[Math.min(c.st, 3)] * DAY;
        } else { c.st = 0; c.due = Date.now() + DAY; c.done = false; }
        c.last = Date.now(); s[id] = c;
      });
      E.set('ecad-sr', s);
      if (ev.rf && ev.flag) E.srAdd(ev.q, 'marked for review');
      return;
    }
    var why = [];
    if (ev.sk && !ev.ok) why.push(ev.gave ? 'not finished' : 'skipped');
    else if (!ev.ok) why.push('incorrect');
    if (ev.rv) why.push('looked at the answer');
    if ((ev.a || 0) >= 2) why.push('needed Claude (level ' + ev.a + ')');
    if (ev.ok && ev.tries > 1) why.push(ev.tries + ' tries');
    if (ev.ok && ev.tg && ev.ms > 1.5 * ev.tg) why.push('slow');
    if (ev.flag) why.push('marked for review');
    if (why.length) E.srAdd(ev.q, why.join(', '));
  };
  E.srDue = function (at) {
    at = at || Date.now(); var s = E.sr();
    return Object.keys(s).filter(function (k) { return !s[k].done && s[k].due <= at && BY[k]; }).map(function (k) { return Object.assign({ q: k }, s[k]); });
  };

  /* ---------- ELO ---------- */
  E.elo = function () {
    var key = (localStorage.getItem('ecad-ev') || '').length;
    if (E._cache && E._cache.key === key) return E._cache.v;
    var evs = E.events();
    var st = { r: E.START_R, n: 0, peak: E.START_R, hist: [], cats: {}, events: [] };
    E.CATS.forEach(function (c) { st.cats[c] = { r: E.START_R, n: 0, hist: [] }; });
    var seen = {}, easy = {};
    evs.forEach(function (ev) {
      var rec = Object.assign({}, ev, { rated: false, why: '', dR: 0 }); st.events.push(rec);
      var q = BY[ev.q];
      if (!q) { rec.why = 'question no longer in the library'; return; }
      if (ev.m !== 'ranked') { rec.why = 'practice mode'; return; }
      if (seen[ev.q]) { rec.why = 'repeat (only the first ranked attempt counts)'; return; }
      seen[ev.q] = true;
      if (ev.nr) { rec.why = ev.nr; return; }
      var lv = E.lv(q), Rq = E.qRating(lv);
      rec.Rq = Rq; rec.before = st.r;
      if (ev.ok && ev.ms && q.ex && ev.ms < 0.2 * q.ex * 60000) { rec.why = 'too fast to be real (under 20% of an expert\'s time)'; return; }
      var day = E.today(new Date(ev.t));
      if (Rq < st.r - 300) {
        easy[day] = (easy[day] || 0) + 1;
        if (easy[day] > 5) { rec.why = 'easy-question limit (5 a day far below your rating)'; return; }
      }
      var S = 0;
      if (ev.ok && !ev.rv) {
        S = Math.max(0.4, 1 - 0.15 * (Math.max(0, (ev.tries || 1) - 1)));
        var r = ev.tg ? ev.ms / ev.tg : 1;
        if (r > 1) S *= Math.max(0.6, 1 - 0.2 * (r - 1));
        S *= 1 - E.DED[ev.a || 0];
      }
      rec.S = S;
      var Ex = 1 / (1 + Math.pow(10, (Rq - st.r) / 400)), K = st.n < 15 ? 48 : 32;
      var d = K * (S - Ex);
      st.r += d; st.n++; st.peak = Math.max(st.peak, st.r);
      rec.dR = d; rec.rated = true; rec.R = st.r; rec.Ex = Ex;
      st.hist.push([ev.t, st.r]);
      E.cats(q).forEach(function (c) {
        var cs = st.cats[c]; if (!cs) return;
        var Ec = 1 / (1 + Math.pow(10, (Rq - cs.r) / 400)), Kc = cs.n < 10 ? 48 : 32;
        cs.r += Kc * (S - Ec); cs.n++; cs.hist.push([ev.t, cs.r]);
      });
    });
    E._cache = { key: key, v: st };
    return st;
  };
  /* Target time multiplier for practice runs, from your rating: generous for beginners, tournament pace at Master. */
  E.paceMult = function (r) { r = r == null ? E.elo().r : r; return Math.max(1.3, Math.min(3.0, 3.0 - (r - 800) / 600 * 1.7)); };

  /* ---------- CAD Academy lessons ---------- */
  E.lessons = function () { return E.get('ecad-ls', {}); };

  /* ---------- day-session attempts (calendar blocks) ---------- */
  E.blockState = function (id) { return E.get('ecad:s:' + id, null); };
  E.dayDone = function (d) { return d.blocks.every(function (b) { var s = E.blockState(b.id); return s && s.attempts && s.attempts.length; }); };

  /* ---------- aggregates ---------- */
  E.stats = function (since) {
    since = since || 0;
    var evs = E.events().filter(function (e) { return e.t >= since; });
    var ok = evs.filter(function (e) { return e.ok; });
    var solved = {}; ok.forEach(function (e) { solved[e.q] = 1; });
    var ms = evs.reduce(function (a, e) { return a + (e.ms || 0); }, 0);
    var eff = ok.filter(function (e) { return e.tg; });
    return {
      n: evs.length, solved: Object.keys(solved).length, ms: ms,
      acc: evs.length ? ok.length / evs.length : null,
      eff: eff.length ? eff.reduce(function (a, e) { return a + e.ms / e.tg; }, 0) / eff.length : null,
      avgMs: ok.length ? ok.reduce(function (a, e) { return a + (e.ms || 0); }, 0) / ok.length : null
    };
  };
  E.studyDates = function () {
    var set = {};
    E.events().forEach(function (e) { set[E.today(new Date(e.t))] = 1; });
    E.days.forEach(function (d) { d.blocks.forEach(function (b) { var s = E.blockState(b.id); (s && s.attempts || []).forEach(function (a) { set[E.today(new Date(a.end))] = 1; }); }); });
    return set;
  };
  E.streak = function () {
    var set = E.studyDates(), cur = 0, best = 0, run = 0;
    var d = new Date(); if (!set[E.today(d)]) d.setDate(d.getDate() - 1);
    while (set[E.today(d)]) { cur++; d.setDate(d.getDate() - 1); }
    var keys = Object.keys(set).sort(), prev = null;
    keys.forEach(function (k) { var t = new Date(k + 'T12:00:00'); run = prev && (t - prev) < 1.5 * DAY ? run + 1 : 1; best = Math.max(best, run); prev = t; });
    return { cur: cur, best: best, days: keys.length };
  };

  /* ---------- runs (practice sessions) ---------- */
  E.runs = function () { return E.get('ecad-runs', []).map(function (id) { return E.get('ecad-run:' + id, null); }).filter(Boolean); };
  E.newRun = function (o) {
    var id = 'r' + Date.now().toString(36);
    var R = E.elo().r, m = E.paceMult(R);
    var run = { id: id, title: o.title, mode: o.mode, timed: o.timed, src: o.src || 'run', rf: o.rf || undefined, qids: o.qids, created: Date.now(), status: 'idle', acc: 0, t0: null, cur: 0, items: {},
      tg: {}, pace: m };
    o.qids.forEach(function (qid) { var q = BY[qid]; run.tg[qid] = Math.round(q.ex * m * 60000); });
    E.set('ecad-run:' + id, run);
    var ids = E.get('ecad-runs', []); ids.push(id);
    ids.slice(0, -60).forEach(function (old) { try { localStorage.removeItem('ecad-run:' + old); } catch (e) {} });
    E.set('ecad-runs', ids.slice(-60));
    return id;
  };
  E.openRun = function (o) { var id = E.newRun(o); location.href = E.UP + 'run.html?id=' + id; };

  /* ---------- your pace ---------- */
  /* Calendar targets are planned as a strong modeler's SOLO time x a novice allowance that tightens day by day.
     Once you have finished PACE_MIN calendar blocks (at least half the parts right, no revealed answers), they
     also follow your own speed: the median of (your time / the planned target) over your last PACE_N blocks closes three quarters of the gap,
     kept between 0.75x and 1.6x. Ratios use the planned target, so the adjustment never feeds on itself. */
  var PACE_MIN = 8, PACE_N = 10;
  E.paceInfo = function () {
    /* One finished block saves one event per part, all at the same moment: add them back up into the block. A block
       with a revealed answer or heavy tutor help (level 2+) doesn't show your own pace, so it is left out. */
    var blk = {}, order = [];
    E.events().forEach(function (e) {
      if (e.src !== 'day' || !e.sess || !(e.tg > 0) || !(e.ms > 0)) return;
      var k = e.sess + '@' + Math.round(e.t / 60000), b = blk[k];
      if (!b) { b = blk[k] = { ms: 0, tg: 0, ok: 0, n: 0, bad: false }; order.push(k); }
      b.ms += e.ms; b.tg += e.tg; b.n++; if (e.ok) b.ok++; if (e.rv || (e.a || 0) >= 2) b.bad = true;
    });
    var r = order.map(function (k) { return blk[k]; }).filter(function (b) { return !b.bad && b.ok * 2 >= b.n; })
      .map(function (b) { return b.ms / b.tg; }).slice(-PACE_N);
    var info = { f: 1, n: r.length, need: PACE_MIN, on: !!E.settings().paceAdjust };
    if (r.length < PACE_MIN) return info;
    var s = r.slice().sort(function (a, b) { return a - b; }), h = s.length >> 1;
    info.med = s.length % 2 ? s[h] : (s[h - 1] + s[h]) / 2;
    info.calc = Math.round(Math.min(1.6, Math.max(0.75, 1 + 0.75 * (info.med - 1))) * 100) / 100;
    if (info.on) info.f = info.calc;
    return info;
  };
  E.paced = function (min, f) {
    f = f == null ? E.paceInfo().f : f; if (f === 1) return min;
    var v = min * f; return Math.max(5, v < 30 ? Math.round(v) : Math.round(v / 5) * 5);
  };
  E.hm = function (m) { return m >= 60 ? Math.floor(m / 60) + ' h' + (m % 60 ? ' ' + String(m % 60).padStart(2, '0') + ' min' : '') : m + ' min'; };
  function paintPace() {
    var p = E.paceInfo();
    if (p.f !== 1) document.querySelectorAll('[data-tmin]').forEach(function (el) {
      var plus = +(el.getAttribute('data-tplus') || 0);
      el.textContent = E.hm(E.paced(+el.getAttribute('data-tmin'), p.f) + plus);
      el.title = 'Adjusted to your pace (×' + p.f.toFixed(2) + ')';
    });
    document.querySelectorAll('[data-pace-chip]').forEach(function (el) {
      if (p.f === 1) return;
      el.hidden = false; el.textContent = 'your pace ×' + p.f.toFixed(2);
      el.title = 'Targets on this page are scaled to your last ' + p.n + ' finished blocks. Turn this off in Settings.';
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', paintPace); else paintPace();

  /* ---------- question picking ---------- */
  /* The current day is the first calendar day not finished yet. A question scheduled on a later day is "upcoming":
     practicing it early spoils that day. Days open one at a time as you finish them, whatever the date. */
  E.curDay = function () { for (var i = 0; i < E.days.length; i++) if (!E.dayDone(E.days[i])) return E.days[i]; return null; };
  E.upcoming = function (q) { var c = E.curDay(); return !!(q.at && c && q.at[2] > c.n); };
  E.available = function (q) { return !E.upcoming(q); };
  /* ---------- reviewing with a different part ---------- */
  /* Fastest way to build each part. data/guides.js loads only after a block is finished, so it can't spoil one. */
  var guideLoad;
  function loadGuides() {
    return guideLoad || (guideLoad = new Promise(function (done, fail) {
      if (window.ECAD_GUIDES) return done(window.ECAD_GUIDES);
      var s = document.createElement('script'), cat = document.querySelector('script[src*="data/catalog.js"]');
      s.src = cat ? cat.getAttribute('src').replace('catalog.js', 'guides.js') : (window.ECAD_UP || '') + 'data/guides.js';
      s.onload = function () { window.ECAD_GUIDES ? done(window.ECAD_GUIDES) : fail(); };
      s.onerror = function () { guideLoad = null; s.remove(); fail(); };
      document.head.appendChild(s);
    }));
  }
  /* Fills box with one guide per question; an empty list hides it. */
  E.showGuides = function (box, qids) {
    if (!box) return;
    qids = qids.filter(function (id, i) { return id && E.q(id) && qids.indexOf(id) === i; });
    var sig = qids.join(' '), oneTest = qids.every(function (id) { return E.q(id).tid === E.q(qids[0]).tid; });
    if (box.getAttribute('data-for') === sig) return;
    box.setAttribute('data-for', sig); box.hidden = !qids.length; box.innerHTML = '';
    if (!qids.length) return;
    loadGuides().then(function (G) {
      if (box.getAttribute('data-for') !== sig) return;
      box.innerHTML = '<h2>Fastest way to build ' + (qids.length > 1 ? 'each part' : 'it') + '</h2>' +
        '<p class="muted small">Compare this with how you built it. If your way took more features, try this order next time.</p>' +
        qids.map(function (id) {
          var q = E.q(id), g = G[id], m = E.method((q.mt || [])[0]);
          return '<details class="guide" data-guide="' + E.esc(id) + '"' + (qids.length === 1 ? ' open' : '') + '><summary>' + E.esc((oneTest ? q.n : E.qTitle(q)).replace(' · center of mass', '')) + '</summary>' + (g
            ? '<ol>' + g.s.map(function (x) { return '<li>' + E.esc(x) + '</li>'; }).join('') + '</ol><p class="guide-w"><b>Watch out:</b> ' + E.esc(g.w) + '</p>'
            : '<p class="muted small">No step-by-step guide for this one: its drawing needs an account to open.</p>' + (m ? '<p><b>' + E.esc(m.n) + ':</b> ' + E.esc(m.tip) + '</p>' : '')) + '</details>';
        }).join('');
    }, function () {
      if (box.getAttribute('data-for') !== sig) return;
      box.removeAttribute('data-for'); box.innerHTML = '<p class="muted small">The build guides didn\'t load. Reload the page to try again.</p>';
    });
  };
  E.method = function (k) { var m = (CAT.methods || {})[k]; return m ? { n: m[0], tip: m[1] } : null; };
  /* Parts to review q with, best first: built the same way, near its level, never opened, and not on today's or a later
     calendar day. A part you did over three weeks ago is a last resort. 'close' means one's main method is the other's
     main or secondary method. Centers of mass have no stand-in: the mistake is in that one assembly. */
  var OLD = 21 * 86400000;
  E.similar = function (q) {
    if (!q.mt) return [];
    var c = E.curDay(), seen = {}, sr = E.sr(), now = Date.now();
    E.events().forEach(function (e) { seen[e.q] = Math.max(seen[e.q] || 0, e.t); });
    return E.all.filter(function (o) {
      return o.mt && o.id !== q.id && !(q.tid && o.tid === q.tid) && !/^p:(mm\d+p2|cswp|ttt)/.test(o.id) && !(sr[o.id] && !sr[o.id].done) &&
        !(o.at && c && o.at[2] >= c.n && !seen[o.id]) && !(o.at && E.upcoming(o)) && !(seen[o.id] && now - seen[o.id] < OLD) && Math.abs(o.lv - q.lv) <= 2.5;
    }).map(function (o) {
      var a = q.mt, b = o.mt, same = a.filter(function (m) { return b.indexOf(m) >= 0; });
      if (!same.length) return null;
      var main = a[0] === b[0], close = main || b.indexOf(a[0]) >= 0 || a.indexOf(b[0]) >= 0;
      return { q: o, same: same, close: close, seen: !!seen[o.id],
        s: (main ? 6 : b.indexOf(a[0]) >= 0 ? 4 : close ? 3 : 0) + 1.2 * same.length - 1.6 * Math.abs(o.lv - q.lv) + (o.ck === 'manual' ? 0 : 1) - 0.08 * o.ex - (seen[o.id] ? 5 : 0) };
    }).filter(Boolean).sort(function (x, y) { return y.s - x.s || (x.q.id < y.q.id ? -1 : 1); });
  };
  /* One entry per thing to do: { q: part to model, rf: [missed questions it reviews], m: the match, d: [queue entries] }.
     A part that fits two due misses covers both. rf is null when the missed question itself has to be redone.
     alt = { missed question: how many suggestions to skip }. */
  E.reviewPlan = function (due, alt) {
    var out = [], used = {};
    (due || E.srDue()).forEach(function (d) {
      var q = BY[d.q], n = (alt || {})[d.q] || 0, all = E.similar(q);
      var shared = !n && all.filter(function (x) { return x.close && used[x.q.id] && Math.abs(x.q.lv - q.lv) <= 1.5; })[0];
      if (shared) { var u = used[shared.q.id]; u.rf.push(d.q); u.d.push(d); return; }
      var free = all.filter(function (x) { return !used[x.q.id]; }), m = free.length ? free[n % Math.min(free.length, 8)] : null;
      var e = { q: m ? m.q.id : d.q, rf: m ? [d.q] : null, m: m, d: [d], more: Math.min(free.length, 8) > 1 };
      if (m) used[m.q.id] = e;
      out.push(e);
    });
    return out;
  };
  /* Button attributes that start these reviews (see data-start in pages.js). */
  E.reviewAttrs = function (plan) {
    return ' data-start="' + plan.map(function (p) { return p.q; }).join(' ') + '" data-src="review" data-for="' +
      plan.filter(function (p) { return p.rf; }).map(function (p) { return p.q + '=' + p.rf.join('+'); }).join(' ') + '"';
  };
  /* Questions whose one rated attempt is already used (any ranked attempt, rated or not). */
  E.rankedUsed = function () { var d = {}; E.events().forEach(function (e) { if (e.m === 'ranked') d[e.q] = 1; }); return d; };
  E.done = function () { var d = {}; E.events().forEach(function (e) { if (e.ok) d[e.q] = 1; }); return d; };
  E.attempted = function () { var d = {}; E.events().forEach(function (e) { d[e.q] = 1; }); return d; };
  E.pick = function (pool, n, how) {
    var R = E.elo().r;
    pool = pool.slice();
    if (how === 'random') pool.sort(function () { return Math.random() - 0.5; });
    else {
      var sc = pool.map(function (q) { return [q, Math.abs(E.qRating(E.lv(q)) - R - 60) + Math.random() * 90]; });
      sc.sort(function (a, b) { return a[1] - b[1]; }); pool = sc.map(function (x) { return x[0]; });
    }
    return pool.slice(0, n);
  };
  E.weakest = function () {
    var st = E.elo();
    var c = E.CATS.map(function (k) { return [k, st.cats[k].r, st.cats[k].n]; });
    var tried = c.filter(function (x) { return x[2] > 0; });
    (tried.length ? tried : c).sort(function (a, b) { return a[1] - b[1]; });
    return (tried.length ? tried : c)[0][0];
  };

  /* ---------- full screen drawings ----------
     Session and practice-run pages: the drawing (with its part tabs) fills the screen and the clock stays in view.
     Where the browser has no full screen of its own (iPhone), the drawing fills the page instead. */
  (function () {
    var view = document.querySelector('.viewer'), wrap = view && view.querySelector('.pdfwrap'); if (!wrap) return;
    var bar = document.createElement('div'); bar.className = 'fs-bar';
    bar.innerHTML = '<b class="fs-clock" aria-hidden="true"></b><button type="button" class="pill pill-ghost sm fs-btn"></button>';
    view.insertBefore(bar, wrap);
    var btn = bar.querySelector('.fs-btn'), clk = bar.querySelector('.fs-clock'), src = document.getElementById('clock'), body = document.body, ran = false, timer = null;
    function native() { return document.fullscreenElement || document.webkitFullscreenElement || null; }
    function on() { return view.classList.contains('fs-on'); }
    function tick() {
      clk.textContent = src ? src.textContent : '';
      // The block ended (a tournament run can run out of time): leave, so the results can be seen.
      var live = body.classList.contains('is-running') || body.classList.contains('is-paused');
      if (ran && !live) return leave();
      ran = live;
    }
    function set(v) {
      view.classList.toggle('fs-on', v); body.classList.toggle('fs-lock', v);
      btn.textContent = v ? 'Exit full screen (Esc)' : '⛶ Full screen';
      btn.title = v ? '' : 'Fill the screen with the drawing (F)';
      clearInterval(timer); ran = false;
      if (v) { tick(); timer = setInterval(tick, 250); }
    }
    function enter() {
      set(true);
      var f = view.requestFullscreen || view.webkitRequestFullscreen; if (!f) return;
      try { var p = f.call(view); if (p && p.catch) p.catch(function () {}); } catch (e) {}
    }
    function leave() {
      set(false);
      if (native()) { var p = (document.exitFullscreen || document.webkitExitFullscreen).call(document); if (p && p.catch) p.catch(function () {}); }
    }
    function change() {
      if (!native() && on()) set(false);
      else if (native() === view && !on()) leave();          // left again before the browser had finished going full screen
    }
    document.addEventListener('fullscreenchange', change); document.addEventListener('webkitfullscreenchange', change);
    btn.addEventListener('click', function () { on() ? leave() : enter(); });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && on()) return leave();
      if ((e.key !== 'f' && e.key !== 'F') || e.ctrlKey || e.altKey || e.metaKey || e.repeat) return;
      if (/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName) || e.target.isContentEditable || !btn.getClientRects().length) return;
      e.preventDefault(); on() ? leave() : enter();
    });
    set(false);
  })();

})();
