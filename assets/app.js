/* Engineering CAD training site: timer, answer checker, progress. No dependencies. */
(function () {
  'use strict';
  var NS = 'ecad:s:';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* ---------- storage ---------- */
  function load(id) {
    try { return JSON.parse(localStorage.getItem(NS + id)) || null; } catch (e) { return null; }
  }
  function save(id, st) { try { localStorage.setItem(NS + id, JSON.stringify(st)); } catch (e) {} }
  function fresh() { return { status: 'idle', acc: 0, t0: null, items: {}, attempts: [] }; }
  /* Opening an answer key or solution video before a ranked block is finished makes that attempt unrated,
     the same rule as peeking at the drawings. */
  document.addEventListener('click', function (e) {
    var a = e.target.closest('[data-key-block]'); if (!a) return;
    var id = a.getAttribute('data-key-block'), st = load(id) || fresh();
    if (st.attempts.length || st.peeked) return;
    if (!confirm('This block is ranked and you haven\'t finished it yet. If you open the answer now, your first finish won\'t change your ELO (it becomes practice).\n\nOpen it anyway?')) { e.preventDefault(); return; }
    st.peeked = true; save(id, st);
  });
  function elapsedOf(st) {
    if (!st) return 0;
    return st.acc + (st.status === 'running' && st.t0 ? Date.now() - st.t0 : 0);
  }
  function fmt(ms) {
    var s = Math.max(0, Math.floor(ms / 1000)), h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60);
    s = s % 60;
    return h + ':' + (m < 10 ? '0' : '') + m + ':' + (s < 10 ? '0' : '') + s;
  }
  function bestOf(st) {
    if (!st || !st.attempts || !st.attempts.length) return null;
    var full = st.attempts.filter(function (a) { return !a.incomplete; });
    var clean = full.filter(function (a) { return !a.assisted; });
    var pool = clean.length ? clean : full;
    if (!pool.length) return null;
    return pool.reduce(function (b, a) { return !b || a.ms < b.ms ? a : b; }, null);
  }

  /* ---------- theme ---------- */
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-act="theme"]');
    if (!b) return;
    var cur = document.documentElement.getAttribute('data-theme') ||
      'dark';
    var next = cur === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', next);
    try { localStorage.setItem('ecad-theme', next); } catch (err) {}
  });

  /* ---------- left nav ---------- */
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-act="nav"]'); if (!b) return;
    var wide = matchMedia('(min-width: 1100px)').matches && document.body.getAttribute('data-page') !== 'session';
    document.body.classList.toggle(wide ? 'nav-hidden' : 'nav-open');
    if (wide) try { localStorage.setItem('ecad-nav', document.body.classList.contains('nav-hidden') ? 'hidden' : 'shown'); } catch (err) {}
  });
  try { if (localStorage.getItem('ecad-nav') === 'hidden') document.body.classList.add('nav-hidden'); } catch (e) {}
  (function () {
    var cur = document.querySelector('.sn-day.cur');
    if (cur) cur.scrollIntoView({ block: 'center' });
  })();

  function dayState(ids) {
    var done = 0, prog = false, ms = 0;
    ids.forEach(function (id) {
      var st = load(id), b = bestOf(st);
      if (b) { done++; ms += b.ms; } else if (st && st.attempts && st.attempts.length) { done++; ms += st.attempts[st.attempts.length - 1].ms; }
      if (st && (st.status === 'running' || st.status === 'paused')) prog = true;
    });
    return { done: done, total: ids.length, prog: prog, ms: ms };
  }
  function paintDays() {
    $$('[data-day-ids]').forEach(function (el) {
      var s = dayState(el.getAttribute('data-day-ids').split(' '));
      var cls = s.done === s.total ? 'done' : (s.prog || s.done) ? 'prog' : 'none';
      if (el.classList.contains('status-pill')) {
        el.className = 'status-pill s-' + cls;
        el.textContent = cls === 'done' ? '✓ ' + fmt(s.ms) : cls === 'prog' ? s.done + ' of ' + s.total + ' blocks' : 'not started';
      } else {
        el.classList.toggle('d-done', cls === 'done');
        el.classList.toggle('d-prog', cls === 'prog');
      }
    });
    var data = window.ECAD_DAYS, top = $('#top-today'), t = null;
    if (data) t = data.days.filter(function (d) { return dayState(d.blocks.map(function (b) { return b.id; })).done < d.blocks.length; })[0];
    if (top) {
      if (t) { top.href = (window.ECAD_UP || '') + 'days/' + t.slug + '/index.html'; top.textContent = 'Up next: Day ' + t.n + ' →'; }
      else top.hidden = true;
    }
    $$('.sn-day').forEach(function (a) { a.classList.toggle('today', !!t && a.getAttribute('data-day') === String(t.n)); });
    var X = window.ECAD;
    if (X) {
      var st = X.elo(), pe = $('#top-elo');
      if (pe) { pe.textContent = 'ELO ' + Math.round(st.r); pe.title = X.rank(st.r) + (st.n < 15 ? ' · provisional (' + st.n + ' rated questions)' : ''); }
      var due = X.srDue().length, nb = $('#nav-due');
      if (nb) { nb.textContent = due ? due : ''; nb.hidden = !due; }
    }
  }

  /* ---------- status pills (block level) ---------- */
  function paintPills() {
    paintDays();
    $$('[data-status]').forEach(function (el) {
      var st = load(el.getAttribute('data-status')), best = bestOf(st);
      el.className = 'status-pill';
      if (st && (st.status === 'running' || st.status === 'paused')) {
        el.classList.add('s-prog');
        el.textContent = (st.status === 'running' ? '● ' : '❚❚ ') + fmt(elapsedOf(st));
      } else if (st && st.attempts && st.attempts.length && st.attempts[st.attempts.length - 1].tourn) {
        var lt = st.attempts[st.attempts.length - 1];
        el.classList.add(lt.tourn.pct >= 90 ? 's-done' : 's-assist');
        el.textContent = '🏁 ' + lt.tourn.pct + '% · ' + fmt(lt.ms);
      } else if (best) {
        el.classList.add(best.assisted ? 's-assist' : 's-done');
        el.textContent = '✓ ' + fmt(best.ms) + (st.attempts.length > 1 ? ' · ' + st.attempts.length + ' tries' : '');
      } else if (st && st.attempts && st.attempts.length) {
        el.classList.add('s-assist');
        el.textContent = 'ended early · ' + fmt(st.attempts[st.attempts.length - 1].ms);
      } else {
        el.classList.add('s-none');
        el.textContent = 'not started';
      }
    });
  }

  function isoToday() {
    var d = new Date();
    return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
  }

  /* ---------- export / import (any page) ---------- */
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-act="export"],[data-act="import"]'); if (!b) return;
    if (b.getAttribute('data-act') === 'export') {
      var out = {};
      for (var i = 0; i < localStorage.length; i++) {
        var k = localStorage.key(i); if ((k.indexOf('ecad-') === 0 || k.indexOf('ecad:') === 0) && k !== 'ecad-set' && k !== 'ecad-theme' && k !== 'ecad-nav') out[k] = localStorage.getItem(k);
      }
      var set = JSON.parse(localStorage.getItem('ecad-set') || '{}'); delete set.apiKey; out['ecad-set'] = JSON.stringify(set);
      var blob = new Blob([JSON.stringify(out, null, 1)], { type: 'application/json' });
      var acc = window.ECAD && window.ECAD.account(), who = acc ? '-' + acc.name.toLowerCase().replace(/[^a-z0-9]+/g, '-') : '';
      var a = document.createElement('a'); a.href = URL.createObjectURL(blob);
      a.download = 'ecad-progress' + who + '-' + isoToday() + '.json'; a.click();
    } else {
      var inp = document.createElement('input'); inp.type = 'file'; inp.accept = '.json,application/json';
      inp.onchange = function () {
        var f = inp.files[0]; if (!f) return;
        f.text().then(function (txt) {
          try {
            var obj = JSON.parse(txt), keys = Object.keys(obj).filter(function (k) { return k.indexOf('ecad-') === 0 || k.indexOf('ecad:') === 0; });
            if (!keys.length) throw new Error('empty');
            var acc = window.ECAD && window.ECAD.account();
            if (!confirm('Import ' + keys.length + ' saved entries into ' + (acc ? acc.name + '\'s account' : 'this browser') + '? Entries with the same name are replaced.')) return;
            keys.forEach(function (k) {
              if (k === 'ecad-set') { var cur = JSON.parse(localStorage.getItem('ecad-set') || '{}'), inc = JSON.parse(obj[k]); inc.apiKey = cur.apiKey || ''; localStorage.setItem(k, JSON.stringify(inc)); }
              else localStorage.setItem(k, obj[k]);
            });
            alert('Imported ' + keys.length + ' saved entries.'); location.reload();
          } catch (err) { alert('That file is not a progress export.'); }
        });
      };
      inp.click();
    }
  });

  /* ---------- session ---------- */
  var MASS = { lb: 453.59237, oz: 28.349523125, g: 1, kg: 1000 };
  var VOL = { 'mm³': 1, 'cm³': 1000, 'in³': 16387.064, 'm³': 1e9 };
  function measure(it) { return it.kind === 'com' || it.record === 'com' ? 'len' : it.kind === 'vol' || it.record === 'vol' ? 'vol' : 'mass'; }
  function unitsOf(it) { return { len: LEN, vol: VOL, mass: MASS }[measure(it)]; }
  var LEN = { 'in': 25.4, mm: 1, cm: 10, m: 1000, yd: 914.4 };
  var NUM_RE = /[-+−]?(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?/gi;

  function nums(s) {
    return (String(s).replace(/,(?=\d{3}\b)/g, '').match(NUM_RE) || []).map(function (x) { return parseFloat(x.replace('−', '-')); });
  }
  function unitFromText(s, kind) {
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
  }
  function decode(b) { return JSON.parse(atob(b)); }
  function round(x, n) { var p = Math.pow(10, n); return Math.round(x * p) / p; }
  function sig(x) {
    var a = Math.abs(x);
    return a === 0 ? '0' : a >= 100 ? x.toFixed(2) : a >= 1 ? x.toFixed(4) : x.toPrecision(4);
  }

  function initSession() {
    var S = window.SESSION; if (!S) return;
    S.baseTarget = S.target; if (window.ECAD && window.ECAD.paced) S.target = window.ECAD.paced(S.target);
    var st = load(S.id) || fresh();
    /* With a partner (tests only): halves this block's times (target and tournament countdown), nothing else. Fixed while an attempt is open. */
    var SOLO = { target: S.target, baseTarget: S.baseTarget, limit: S.limit };
    function setTimes() {
      var k = st.partner ? 0.5 : 1;
      S.target = SOLO.target * k; S.baseTarget = SOLO.baseTarget * k; if (SOLO.limit) S.limit = SOLO.limit * k;
    }
    setTimes();
    var tolSel = $('#tol');
    try { var t = localStorage.getItem('ecad-tol'); if (t) tolSel.value = t; } catch (e) {}
    tolSel.addEventListener('change', function () { try { localStorage.setItem('ecad-tol', tolSel.value); } catch (e) {} });
    function tol() { return parseFloat(tolSel.value); }
    function persist() { save(S.id, st); }
    function itemState(id) { return st.items[id] || (st.items[id] = { vals: [], ok: false }); }

    /* ----- render items ----- */
    var wrap = $('#items');
    S.items.forEach(function (it) {
      var M = measure(it), word = M === 'vol' ? 'volume' : 'mass', unitOpts = Object.keys(unitsOf(it));
      var sel = '<select class="unit" aria-label="unit">' + unitOpts.map(function (u) {
        return '<option' + (u === it.unit ? ' selected' : '') + '>' + u + '</option>';
      }).join('') + '</select>';
      var isCom = it.kind === 'com' || it.record === 'com';
      var inputs = isCom
        ? ['X', 'Y', 'Z'].map(function (a, i) {
            return '<label class="ax"><span>' + a + '</span><input inputmode="decimal" autocomplete="off" data-i="' + i + '" placeholder="' + a.toLowerCase() + '"></label>';
          }).join('') + sel
        : '<input inputmode="decimal" autocomplete="off" data-i="0" placeholder="' + word + '">' + sel;
      var action = it.kind === 'manual'
        ? '<button class="btn btn-sm btn-ghost" data-do="manual">' + (it.wdwe ? 'Site says correct ✓' : it.video ? 'Matches the video ✓' : it.model ? 'Matches answer model ✓' : 'Done, matches drawing ✓') + '</button>'
        : '<button class="btn btn-sm" data-do="check">Check</button>';
      var badge = it.kind === 'manual'
        ? '<span class="tag tag-self">' + (it.wdwe ? 'checked on the part page' : it.video ? 'compare with the video' : it.model ? 'compare in Onshape' : 'self-check') + '</span>'
        : '<span class="tag tag-key">' + (isCom ? 'center of mass' : word) + ' keyed</span>';
      var el = document.createElement('div');
      el.className = 'item'; el.setAttribute('data-id', it.id);
      var Q = window.ECAD && it.qid ? window.ECAD.q(it.qid) : null;
      el.innerHTML = '<div class="item-head"><div><div class="item-label">' + it.label + '</div><div class="item-sub">' + it.sub + (Q ? ' · ' + window.ECAD.badge(Q) : '') + '</div></div>' + badge + '</div>' +
        '<div class="item-row' + (isCom ? ' com' : '') + '">' + inputs + action + '</div>' +
        '<div class="item-msg" role="status"></div>' +
        (it.kind === 'manual' ? '<div class="item-foot muted small">' + (it.wdwe ? 'Enter your mass in the answer box on the part page (left). When it says correct, press the button. You can also note your mass here.'
          : it.video ? 'Type your mass, then check it against the <a href="' + it.video + '" target="_blank" rel="noopener">solution video</a> (the answer is near the end).'
          : isCom ? 'Type your COM to save it (optional).' : 'Type your ' + word + ' to save it (optional).') + '</div>'
          : '<div class="item-foot"><button class="linkbtn small" data-do="reveal">Show answer</button></div>');
      wrap.appendChild(el);

      var s0 = st.items[it.id];
      if (s0) {
        $$('input', el).forEach(function (inp, i) { if (s0.vals[i] != null) inp.value = s0.vals[i]; });
        if (s0.unit && unitOpts.indexOf(s0.unit) >= 0) $('select', el).value = s0.unit;
      }
      $$('input', el).forEach(function (inp) {
        inp.addEventListener('input', function () {
          if (isCom && inp.getAttribute('data-i') === '0') {
            var n = nums(inp.value);
            if (n.length >= 3) {
              var ins = $$('input', el); ins[0].value = n[0]; ins[1].value = n[1]; ins[2].value = n[2];
            }
          }
          var u = unitFromText(inp.value, M);
          if (u && unitOpts.indexOf(u) >= 0) $('select', el).value = u;
          var s = itemState(it.id);
          s.vals = $$('input', el).map(function (x) { return x.value; });
          s.unit = $('select', el).value;
          persist();
        });
        inp.addEventListener('keydown', function (e) {
          if (e.key === 'Enter') { e.preventDefault(); act(it, el, it.kind === 'manual' ? 'manual' : 'check'); }
        });
      });
      $('select', el).addEventListener('change', function () { itemState(it.id).unit = this.value; persist(); });
      el.addEventListener('click', function (e) {
        var b = e.target.closest('[data-do]'); if (b) act(it, el, b.getAttribute('data-do'));
      });
    });

    function setMsg(el, cls, html) {
      var m = $('.item-msg', el); m.className = 'item-msg ' + (cls || ''); m.innerHTML = html || '';
    }

    function act(it, el, what) {
      var s = itemState(it.id);
      if (inTourn()) {
        if (what === 'reveal') { setMsg(el, 'info', 'Answers stay hidden until you turn in.'); return; }
        s.vals = $$('input', el).map(function (x) { return x.value.trim(); }); s.unit = $('select', el).value;
        if (!s.vals.some(function (v) { return v; })) { setMsg(el, 'bad', 'Type your value from Onshape\'s Mass properties first.'); return; }
        s.saved = true; s.at = elapsedOf(st); persist(); el.classList.add('claimed');
        setMsg(el, 'info', 'Saved at ' + fmt(s.at) + '. Scored when you turn in. You can change it until then.');
        paintProgress(); return;
      }
      if (what === 'reveal') {
        if (!confirm('Show the answer for "' + it.label + '"? This attempt will be marked as assisted.')) return;
        var k = decode(it.key), XQ = window.ECAD && window.ECAD.q(it.qid);
        s.revealed = true; persist();
        setMsg(el, 'reveal', 'Answer: <b>' + (XQ ? window.ECAD.keyText(XQ) : (Array.isArray(k) ? k.map(sig).join(', ') : sig(k)) + ' ' + it.unit) + '</b>');
        return;
      }
      if (st.status === 'done') { setMsg(el, 'info', 'This attempt is finished. Press <b>New attempt</b> to go again.'); return; }
      if (st.status === 'idle') { setMsg(el, 'info', 'Press <b>Start modeling</b> first. The checker only works while the clock runs.'); return; }
      if (st.status === 'paused') { setMsg(el, 'info', 'The clock is paused. Resume it to check answers.'); return; }
      var raw = $$('input', el).map(function (x) { return x.value.trim(); });
      var unit = $('select', el).value;
      s.vals = raw; s.unit = unit;

      if (what === 'manual') {
        s.ok = true; s.at = elapsedOf(st); persist();
        markOk(el, s);
        setMsg(el, 'good', '✓ Marked done at ' + fmt(s.at) + '.');
        maybeFinish();
        if (it.wdwe) nextTab(it.id);
        return;
      }
      var X = window.ECAD, qq = { ck: it.kind, u: it.unit, key: it.key, tol: it.tol, id: it.qid || '' };
      var res = X.check(qq, raw, unit, tol());
      if (res.empty) { setMsg(el, 'bad', res.html); return; }
      if (res.ok) {
        s.ok = true; s.at = elapsedOf(st); persist(); markOk(el, s);
        setMsg(el, 'good', res.html + ' Split: ' + fmt(s.at));
        maybeFinish();
      } else {
        s.ok = false; s.tries = (s.tries || 0) + 1; persist();
        setMsg(el, 'bad', res.html);
        if (it.qid) X.logError({ q: it.qid, ans: raw.join(', ') + ' ' + unit, correct: X.keyText(X.q(it.qid) || qq), msg: res.html.replace(/<[^>]+>/g, ''), type: res.type,
          a: s.tutor || 0, ms: elapsedOf(st), src: 'day' });
      }
    }

    function markOk(el, s) {
      el.classList.toggle('ok', !!s.ok);
      var t = $('.ptab[data-part="' + el.getAttribute('data-id') + '"]'); if (t) t.classList.toggle('done', !!s.ok);
    }

    function allOk() {
      return S.items.every(function (it) { return st.items[it.id] && st.items[it.id].ok; });
    }

    function maybeFinish(force) {
      paintProgress();
      if (!force && !allOk()) return;
      st.acc = elapsedOf(st); st.t0 = null; st.status = 'done';
      var splits = {}, assisted = false, incomplete = false;
      S.items.forEach(function (it) {
        var s = st.items[it.id] || {}; splits[it.id] = s.at; if (s.revealed || (s.tutor || 0) >= 2) assisted = true; if (!s.ok) incomplete = true;
      });
      st.attempts.push({ end: new Date().toISOString(), ms: st.acc, assisted: assisted, incomplete: incomplete, splits: splits, target: S.target, log: attemptLog() });
      persist();
      recordEvents(st.acc);
      paint();
    }
    /* One ranked event per item. Block time is shared out by each part's expected time. Only the first finished attempt is rated. */
    /* What Analytics shows for this attempt: which test, and how each item went. */
    function attemptLog(T) {
      return { title: S.title, day: S.day, kind: S.kind, href: location.pathname.split('/').slice(-3).join('/'),
        items: S.items.map(function (it) {
          var s = st.items[it.id] || {}, r = T && T.scores[it.id];
          return { l: it.label, ok: !!s.ok, tr: s.tries || 0, rv: !!s.revealed, a: s.tutor || 0, self: it.kind === 'manual', pts: r && r.pts != null ? Math.round(r.pts * 10) / 10 : null };
        }) };
    }
    function recordEvents(ms) {
      var X = window.ECAD; if (!X) return;
      var w = S.items.map(function (it) { var q = X.q(it.qid); return q ? q.ex : 1; }), sum = w.reduce(function (a, b) { return a + b; }, 0) || 1;
      var before = X.elo().r;
      S.items.forEach(function (it, i) {
        if (!it.qid) return;
        var s = st.items[it.id] || {};
        X.record({ q: it.qid, m: 'ranked', ok: !!s.ok, ms: ms * w[i] / sum, tg: S.baseTarget * 60000 * w[i] / sum, tries: (s.tries || 0) + (s.ok ? 1 : 0),
          a: s.tutor || 0, rv: !!s.revealed, sk: !s.ok, gave: !s.ok, src: 'day', sess: S.id,
          nr: st.peeked ? 'drawings seen before the clock ran (peek or reset)' : undefined });
      });
      st.eloDelta = X.elo().r - before; persist();
    }
    /* ----- tournament run: one sitting, a countdown, no checking until you turn in ----- */
    /* Official Science Olympiad Engineering CAD scoring (2027 rules):
         each named part   IPS = 100 (1 - |V_you - V_key| / V_key), never below 0
         the assembly      IAS = 100 (1 - |dX|/3 - |dY|/3 - |dZ|/3), d = (CoM_you - CoM_key) / CoM_key on each axis, never below 0
         event score = the sum of every IPS plus the IAS; ties go to the lower modeling time.
       Items with no published key are scored from the answer model's
       value, which you type in after turning in. */
    var canTourn = !!S.limit && S.kind !== 'practice';
    if (canTourn) [$('.veil-box [data-act="peek"]'), $('#btn-tourn')].forEach(function (at, i) {
      if (!at) return;
      var b = document.createElement('button');
      b.className = 'pill pill-ghost partner-btn'; b.setAttribute('data-act', 'partner');
      at.parentNode.insertBefore(b, i ? null : at);
    });
    function paintPartner(s) {
      $$('[data-act="partner"]').forEach(function (b) {
        b.hidden = s === 'running' || s === 'paused'; b.setAttribute('aria-pressed', st.partner ? 'true' : 'false');
        b.textContent = st.partner ? '👥 With a partner: on · half time' : '👥 With a partner';
      });
      var tb = $('.veil-box .tourn-btn'), why = $('.veil-box p.tiny');
      if (tb) tb.textContent = '🏁 Tournament run · ' + S.limit + ' min ' + (st.partner ? 'with a partner' : 'solo');
      if (why) why.textContent = 'A countdown you can\'t pause: ' + limitWhy() + '. Answers are scored when you turn in, not as you go.';
    }
    function limitWhy() {
      return st.partner ? 'half of the ' + SOLO.limit + '-minute solo time, for two people' : 'the real event\'s ' + (S.team || 50) + '-minute team limit, scaled for one person';
    }
    function inTourn() { return st.mode === 'tourn' && st.status === 'running'; }
    function lastAttempt() { return st.attempts[st.attempts.length - 1]; }
    function isCom(it) { return it.kind === 'com' || it.record === 'com'; }
    function scored(it) { return it.id !== 'am'; }
    function firstNum(x) { var m = window.ECAD.nums(x); return m.length ? m[0] : NaN; }
    function scoreItem(it) {
      var s = st.items[it.id] || {}, com = isCom(it), F = unitsOf(it), su = F[s.unit] ? s.unit : it.unit;
      var you = (s.vals || []).slice(0, com ? 3 : 1).map(firstNum);
      if (!you.length || you.length < (com ? 3 : 1) || you.some(isNaN)) return { pts: 0, note: 'No answer' };
      var key = it.kind === 'manual' ? s.mkey : window.ECAD.keyOf({ key: it.key }), keyUnit = it.kind === 'manual' ? su : it.unit;
      if (key == null || (com ? !Array.isArray(key) || key.some(isNaN) : isNaN(key))) return { pts: null, note: 'Type the answer model\'s value below to score this' };
      var f = F[su] / F[keyUnit];
      if (!com) { var d = Math.abs(you[0] * f - key) / Math.abs(key); return { pts: Math.max(0, 100 * (1 - d)), err: d }; }
      var mag = Math.sqrt(key[0] * key[0] + key[1] * key[1] + key[2] * key[2]) || 1;
      // An axis whose correct value is zero can't be divided by: within 0.1% of the CoM's distance from the origin counts as exact, otherwise a full miss.
      var ds = key.map(function (k, i) { var y = you[i] * f; return Math.abs(k) < 1e-9 * mag ? (Math.abs(y) <= 1e-3 * mag ? 0 : 1) : Math.abs(y - k) / Math.abs(k); });
      return { pts: Math.max(0, 100 * (1 - (ds[0] + ds[1] + ds[2]) / 3)), axes: ds, err: (ds[0] + ds[1] + ds[2]) / 3 };
    }
    function tally(T) {
      T.pts = 0; T.max = 0; T.pending = 0;
      S.items.forEach(function (it) {
        var r = T.scores[it.id] = scoreItem(it);
        if (!scored(it)) return;
        T.max += 100; if (r.pts == null) T.pending++; else T.pts += r.pts;
      });
      T.pts = Math.round(T.pts * 10) / 10;
      T.pct = T.max ? Math.round(T.pts / T.max * 100) : 0;
    }
    function startTourn() {
      if (!canTourn || st.status === 'running' || st.status === 'paused') return;
      if (!confirm('Tournament run: a ' + S.limit + '-minute countdown that can\'t be paused: ' + limitWhy() + '.\n\n' +
        '• Type your values as you go; nothing is checked until you turn in.\n• The answer key, Show answer and Ask Claude are off until then.\n' +
        '• When time runs out, whatever you have is turned in.\n• Scored with the official Engineering CAD formulas.\n\nStart now?')) return;
      start('tourn');
    }
    function turnIn(auto) {
      if (!inTourn()) return;
      if (!auto && !confirm('Turn in now? The clock stops and your answers are scored.')) return;
      st.acc = Math.min(elapsedOf(st), S.limit * 60000); st.t0 = null; st.status = 'done';
      var T = { v: 2, title: S.title, day: S.day, limit: S.limit, href: location.pathname.split('/').slice(-3).join('/'), scores: {}, auto: !!auto };
      tally(T); settle(T);
      var splits = {}, X = window.ECAD;
      S.items.forEach(function (it) {
        var s = itemState(it.id), r = T.scores[it.id]; splits[it.id] = s.at;
        if (it.kind !== 'manual' && !s.ok && it.qid && X && (s.vals || []).some(function (v) { return v; }))
          X.logError({ q: it.qid, ans: s.vals.join(', ') + ' ' + (s.unit || it.unit), correct: X.keyText(X.q(it.qid) || { ck: it.kind, u: it.unit, key: it.key }), msg: 'Tournament run: ' + Math.round(r.pts) + ' of 100 points', type: isCom(it) ? 'com-axis' : (r.err > 0.25 ? 'big' : ''), a: 0, ms: st.acc, src: 'tourn' });
      });
      st.attempts.push({ end: new Date().toISOString(), ms: st.acc, assisted: false, incomplete: S.items.some(function (it) { return !st.items[it.id].ok; }), splits: splits, tourn: T, log: attemptLog(T) });
      persist(); recordEvents(st.acc); paint();
      if (auto) alert('Time! Your answers were turned in. Your score sheet is on the right.');
    }
    // An item counts as correct (for ELO and the Review Lab) when it is within the tolerance you picked.
    function settle(T) {
      S.items.forEach(function (it) { var r = T.scores[it.id], s = itemState(it.id); s.ok = r.pts != null && r.err != null && r.err <= tol(); });
    }
    function f1(x) { return (Math.round(x * 10) / 10).toFixed(1); }
    function renderSheet() {
      var box = $('#tsheet'); if (!box) return;
      var a = lastAttempt(), T = a && a.tourn;
      if (st.status !== 'done' || !T) { box.hidden = true; return; }
      box.hidden = false;
      if (T.v !== 2) { box.innerHTML = '<h2>🏁 Score sheet</h2><p class="muted small">This run used an older scoring scheme. Start a new run for an official-formula score sheet.</p>'; return; }
      var prev = st.attempts.filter(function (x) { return x.tourn && x.tourn.v === 2 && x !== a; });
      var rows = S.items.filter(scored).map(function (it) {
        var s = st.items[it.id] || {}, r = T.scores[it.id] || { pts: 0 }, com = isCom(it), u = unitsOf(it)[s.unit] ? s.unit : it.unit;
        var ans = (s.vals || []).filter(function (v) { return v; }).join(', ');
        var pts = r.pts == null ? '<span class="muted">pending</span>' : '<b class="' + (r.pts >= 99 ? 'pt-full' : r.pts >= 90 ? 'pt-part' : 'pt-zero') + '">' + f1(r.pts) + '</b><span class="muted"> / 100</span>';
        var detail = r.axes ? '<div class="muted tiny">' + ['X', 'Y', 'Z'].map(function (ax, i) { return ax + ' −' + f1(100 * r.axes[i] / 3); }).join(' · ') + '</div>' : r.note && r.pts === 0 ? '<div class="muted tiny">' + r.note + '</div>' : '';
        var mk = '';
        if (it.kind === 'manual' && ans) {
          var cur = s.mkey == null ? [] : [].concat(s.mkey);
          mk = '<div class="mkey"><span class="tiny muted">Answer model\'s ' + (com ? 'X, Y, Z' : measure(it) === 'vol' ? 'volume' : 'mass') + ' (' + u + '):</span> ' + (com ? [0, 1, 2] : [0]).map(function (i) {
            return '<input inputmode="decimal" data-mkey="' + it.id + '" data-i="' + i + '" value="' + (cur[i] != null && !isNaN(cur[i]) ? cur[i] : '') + '" aria-label="answer model value">'; }).join('') + '</div>';
        }
        return '<tr><td>' + it.label + (it.id === 'ac' ? ' <span class="muted tiny">(IAS)</span>' : ' <span class="muted tiny">(IPS)</span>') + '</td><td>' +
          (ans ? ans + (/[a-z]/i.test(ans) ? '' : ' ' + u) : '<span class="muted">—</span>') + mk + '</td><td>' + pts + detail + '</td></tr>';
      }).join('');
      var lost = S.items.filter(scored).map(function (it) { var r = T.scores[it.id]; return [it.label, r.pts == null ? null : 100 - r.pts]; })
        .filter(function (x) { return x[1] != null && x[1] >= 0.5; }).sort(function (x, y) { return y[1] - x[1]; });
      var hasAm = S.items.some(function (it) { return !scored(it); });
      box.innerHTML = '<h2>🏁 Score sheet</h2><div class="stats mini"><div><b>' + f1(T.pts) + '</b><span>event score of ' + T.max + (T.pending ? ' · ' + T.pending + ' pending' : '') + '</span></div>' +
        '<div><b>' + T.pct + '%</b><span>of the maximum</span></div><div><b>' + fmt(a.ms) + '</b><span>' + (T.auto ? 'time ran out' : 'modeling time (tiebreaker)') + '</span></div></div>' +
        (prev.length ? '<p class="small">Earlier runs here: ' + prev.map(function (x) { return '<b>' + f1(x.tourn.pts) + '</b> in ' + fmt(x.ms); }).join(', ') + '</p>' : '') +
        '<table class="mini tsheet-t"><thead><tr><th>Item</th><th>Your answer</th><th>Points</th></tr></thead><tbody>' + rows + '</tbody></table>' +
        (lost.length ? '<p class="small"><b>Where points went:</b> ' + lost.map(function (x) { return x[0] + ' (−' + f1(x[1]) + ')'; }).join(', ') + '.</p>' : T.pending ? '' : '<p class="small"><b>Perfect sheet.</b> Next time, beat ' + fmt(a.ms) + '.</p>') +
        '<p class="muted tiny">Scored with the official Science Olympiad Engineering CAD formulas (2027 rules): each part earns 100 × (1 − its volume error as a fraction of the correct volume); ' +
        'the assembly earns 100 × (1 − the average of its X, Y and Z center-of-mass errors, each as a fraction of the correct value); nothing goes below 0. Highest total wins; ties go to the lower modeling time.' +
        (hasAm ? ' The assembly\'s total mass isn\'t part of the official score.' : '') + ' The answer key stays hidden: use <b>Show answer</b> under an item if you want to see it.</p>';
      $$('[data-mkey]', box).forEach(function (inp) {
        inp.addEventListener('change', function () {
          var id = inp.getAttribute('data-mkey'), it = S.items.filter(function (x) { return x.id === id; })[0], s = itemState(id);
          var vals = $$('[data-mkey="' + id + '"]', box).map(function (x) { return firstNum(x.value); });
          s.mkey = isCom(it) ? vals : vals[0]; tally(T); persist(); paint();
        });
      });
    }
    // During a run, the answer key, the tutor and pausing are off.
    document.addEventListener('click', function (e) {
      if (!inTourn()) return;
      var t = e.target.closest('[data-act="tutor"],[data-key-block],[data-act="pause"]'); if (!t) return;
      e.preventDefault(); e.stopPropagation();
      alert(t.hasAttribute('data-key-block') ? 'The answer key stays closed during a tournament run. Turn in first.' : t.getAttribute('data-act') === 'tutor' ? 'Ask Claude is off during a tournament run, like at the real event.' : 'A tournament run can\'t be paused.');
    }, true);

    function submitAsIs() {
      if (inTourn()) { turnIn(false); return; }
      if (st.status !== 'running' && st.status !== 'paused') return;
      var left = S.items.filter(function (it) { return !(st.items[it.id] && st.items[it.id].ok); }).length;
      if (!confirm('Finish this attempt now? ' + left + ' unfinished answer' + (left === 1 ? '' : 's') + ' will count as missed (ranked) and go to your Review Lab.')) return;
      maybeFinish(true);
    }
    window.ECAD_SESSION_ITEMS = function () {
      return S.items.map(function (it) { var s = st.items[it.id] || {}; return { id: it.id, qid: it.qid, label: it.label, ok: !!s.ok, tutor: s.tutor || 0 }; });
    };
    window.ECAD_ON_ASSIST = function (itemId, level) {
      var s = itemState(itemId); if (level > (s.tutor || 0)) { s.tutor = level; persist(); }
    };

    /* ----- timer controls ----- */
    function start(mode) {
      if (st.status === 'running') return;
      if (st.status === 'idle' || st.status === 'done') {
        st.items = {}; st.acc = 0; st.mode = mode === 'tourn' ? 'tourn' : null;
        $$('.item', wrap).forEach(function (el) {
          el.classList.remove('ok', 'claimed'); setMsg(el, '', '');
          $$('input', el).forEach(function (i) { i.value = ''; });
        });
      }
      st.status = 'running'; st.t0 = Date.now(); persist(); paint();
    }
    function pause() {
      if (st.status !== 'running' || st.mode === 'tourn') return;
      st.acc = elapsedOf(st); st.t0 = null; st.status = 'paused'; persist(); paint();
    }
    function reset() {
      var first = !st.attempts.length;
      if (!confirm('Reset this attempt? The clock and your answers are cleared.' + (first && !st.peeked ? ' You have already seen the drawings, so your first finish here will no longer change your ELO.' : ''))) return;
      if (first) st.peeked = true;
      st.status = 'idle'; st.acc = 0; st.t0 = null; st.items = {}; st.mode = null; persist();
      $$('.item', wrap).forEach(function (el) { el.classList.remove('ok', 'claimed'); setMsg(el, '', ''); $$('input', el).forEach(function (i) { i.value = ''; }); });
      paint();
    }
    document.addEventListener('click', function (e) {
      var b = e.target.closest('[data-act]'); if (!b) return;
      var a = b.getAttribute('data-act');
      if (a === 'start') start();
      else if (a === 'start-tourn') startTourn();
      else if (a === 'partner') { if (st.status === 'idle' || st.status === 'done') { st.partner = !st.partner; setTimes(); persist(); paint(); } }
      else if (a === 'pause') pause();
      else if (a === 'reset') reset();
      else if (a === 'submit') submitAsIs();
      else if (a === 'peek') {
        if (!st.attempts.length && !st.peeked && !confirm('Peek at the drawings without the clock? This block is ranked: after a peek, finishing it will no longer change your ELO (it becomes practice).')) return;
        st.peek = true; if (!st.attempts.length) st.peeked = true; persist(); paint();
      }
    });

    var iframe = $('#pdf'), veil = $('#veil'), tabs = $$('.ptab'), lpane = $('#linkpane');
    function showTab(b) {
      tabs.forEach(function (t) { t.classList.toggle('on', t === b); });
      var url = b.getAttribute('data-url'), framed = b.getAttribute('data-frame') === '1', vid = b.getAttribute('data-video');
      if (lpane) {
        lpane.hidden = framed; iframe.hidden = !framed;
        if (!framed) {
          $('#lp-title').textContent = b.textContent;
          $('#lp-btns').innerHTML = '<a class="pill pill-lav" href="' + url + '" target="_blank" rel="noopener">Open the drawing ↗</a>' +
            (vid ? '<a class="pill pill-ghost" href="' + vid + '" target="_blank" rel="noopener">Solution video ↗</a>' : '');
        }
      }
      var packet = framed && ECAD.packet.name(url);
      if (framed && !packet && iframe.getAttribute('src') !== url) iframe.setAttribute('src', url);
      // A part from a tournament packet: a hosted copy has no packets, so offer the public source instead.
      var on = b.getAttribute('data-online');
      if (packet) {
        ECAD.packet.find(url).then(function (at) {
          if (!b.classList.contains('on')) return;
          if (at || !lpane) { if (iframe.getAttribute('src') !== (at || url)) iframe.setAttribute('src', at || url); return; }
          iframe.hidden = true; lpane.hidden = false;
          $('#lp-title').textContent = b.textContent;
          var note = b.getAttribute('data-online-note') || '';
          $('#lp-btns').innerHTML = on === 'none'
            ? '<p class="muted">These drawings aren\'t posted anywhere public, so this online copy can\'t show them. Use the copy your team has.</p>'
            : '<a class="pill pill-lav" href="' + ECAD.esc(on) + '" target="_blank" rel="noopener">' +
              ECAD.esc(b.getAttribute('data-online-title') || 'Drawings') + ' ↗</a>' + (note ? '<p class="muted small">' + ECAD.esc(note) + '</p>' : '');
          $('#lp-btns').appendChild(ECAD.packet.box(packet, function (names) { if (names.indexOf(packet) >= 0 && b.classList.contains('on')) showTab(b); }));
        });
      }
      st.tab = b.getAttribute('data-part'); persist();
    }
    function nextTab(id) {
      var i = tabs.map(function (t) { return t.getAttribute('data-part'); }).indexOf(id);
      for (var j = 1; j <= tabs.length; j++) {
        var t = tabs[(i + j) % tabs.length], s = st.items[t.getAttribute('data-part')];
        if (!(s && s.ok)) { showTab(t); return; }
      }
    }
    tabs.forEach(function (t) { t.addEventListener('click', function () { showTab(t); }); });
    function loadPdf() {
      if (!iframe) return;
      if (tabs.length) {
        if (!iframe.getAttribute('src')) showTab(tabs.filter(function (t) { return t.getAttribute('data-part') === st.tab; })[0] || tabs[0]);
      } else if (!iframe.getAttribute('src')) {
        var ds = iframe.getAttribute('data-src'), miss = $('#missingpane');
        var packet = ECAD.packet.name(ds);
        if (!packet || !miss) { iframe.setAttribute('src', ds); return; }
        // A public copy of this project has no tournament PDFs: show the ones saved in this browser, or say how to add them.
        var show = function () {
          ECAD.packet.find(ds).then(function (at) {
            iframe.hidden = !at; miss.hidden = !!at;
            if (at) { if (iframe.getAttribute('src') !== at) iframe.setAttribute('src', at); return; }
            if ($('.pk-box', miss)) return;
            var old = $('#pdf-pick'), lb = old && old.closest('label');      // the older one-file button: this box replaces it
            if (lb) { var pp = lb.parentNode.previousElementSibling; if (pp) pp.hidden = true; lb.hidden = true; }
            var h = $('h2', miss); h.parentNode.insertBefore(ECAD.packet.box(packet, show), h.nextSibling);
          });
        };
        show();
      }
    }
    tabs.forEach(function (t) {
      var s = st.items[t.getAttribute('data-part')]; t.classList.toggle('done', !!(s && s.ok));
    });

    /* ----- volume -> mass helper (Weekday Weekend parts, 1020 kg/m^3) ----- */
    var cv = $('#conv-v'), cu = $('#conv-u'), co = $('#conv-out');
    function conv() {
      var n = nums(cv.value), f = { 'mm³': 1e-3, 'cm³': 1, 'in³': 16.387064 }[cu.value];
      if (!n.length) { co.textContent = '= — g · — lb'; return; }
      var g = n[0] * f * 1.02;
      co.innerHTML = '= <b>' + sig(g) + ' g</b> · ' + sig(g / 453.59237) + ' lb';
    }
    if (cv) { cv.addEventListener('input', conv); cu.addEventListener('change', conv); }

    var help = $('#answers-help');
    if (help) help.innerHTML = S.kind === 'practice'
      ? 'Weekday Weekend parts have an answer box on their own page (±0.5 g); Model Mania and Onshape parts are checked against their solution video. Mark each part here when it matches. The clock stops when every part is marked.'
      : S.items.some(function (it) { return it.kind !== 'manual'; })
        ? 'Type values exactly as Onshape shows them (any unit). Keyed items are checked automatically. When every item is correct, the clock stops.'
        : 'This test has no numeric key. Compare each part with the answer model (or the drawing) and mark it done. The clock stops when every item is marked.';

    function paintProgress() {
      var n = S.items.filter(function (it) { return st.items[it.id] && st.items[it.id].ok; }).length;
      var el = $('#timer-msg');
      if (inTourn()) {
        var m = S.items.filter(function (it) { var s = st.items[it.id]; return s && s.saved; }).length;
        el.innerHTML = '🏁 ' + m + ' of ' + S.items.length + ' answers in. Nothing is checked until you turn in.'; return;
      }
      if (st.status === 'running' || st.status === 'paused') el.innerHTML = n + ' of ' + S.items.length + ' answers correct';
    }

    function paint() {
      var s = st.status;
      var bs = $('#btn-start'), bp = $('#btn-pause'), br = $('#btn-reset');
      bs.hidden = s === 'running';
      bs.textContent = s === 'paused' ? 'Resume' : s === 'done' ? 'New attempt' : 'Start modeling';
      var tr = st.mode === 'tourn';
      bp.hidden = s !== 'running' || tr;
      br.hidden = !(s === 'running' || s === 'paused');
      $('#btn-submit').hidden = !(s === 'running' || s === 'paused');
      $('#btn-submit').textContent = tr && s === 'running' ? 'Turn in' : 'Finish as is';
      var bt = $('#btn-tourn'); if (bt) bt.hidden = !(canTourn && (s === 'idle' || s === 'done'));
      paintPartner(s);
      document.body.classList.toggle('is-tourn', tr && s === 'running');
      S.items.forEach(function (it) { var si = st.items[it.id], el = $('.item[data-id="' + it.id + '"]', wrap); if (el) el.classList.toggle('claimed', tr && s === 'running' && !!si && !!si.saved);
        var bt2 = el && $('[data-do="check"],[data-do="manual"]', el); if (bt2) { if (!bt2.getAttribute('data-label')) bt2.setAttribute('data-label', bt2.textContent); bt2.textContent = tr && s === 'running' ? 'Save' : bt2.getAttribute('data-label'); } });
      document.body.classList.toggle('is-running', s === 'running');
      document.body.classList.toggle('is-paused', s === 'paused');
      var showVeil = (s === 'idle' && !st.peek) || s === 'paused';
      veil.hidden = !showVeil;
      if (s === 'paused') {
        $('.veil-box p', veil).textContent = 'Paused. The drawings are hidden while the clock is stopped.';
        $('.veil-box [data-act="start"]', veil).textContent = 'Resume';
        $('.veil-box [data-act="peek"]', veil).hidden = true;
      } else {
        $('.veil-box p', veil).textContent = 'The drawings stay hidden until the clock starts, like at a tournament.';
        $('.veil-box [data-act="start"]', veil).textContent = 'Start modeling';
        $('.veil-box [data-act="peek"]', veil).hidden = false;
      }
      if (!showVeil) loadPdf();
      S.items.forEach(function (it) {
        var el = $('.item[data-id="' + it.id + '"]', wrap), si = st.items[it.id];
        markOk(el, si || {});
        if (si && si.ok && !$('.item-msg', el).textContent) setMsg(el, 'good', '✓ Correct · split ' + fmt(si.at));
      });
      var msg = $('#timer-msg');
      if (s === 'done' && lastAttempt().tourn) {
        var lt = lastAttempt();
        msg.innerHTML = '<b>🏁 Event score ' + (lt.tourn.v === 2 ? (Math.round(lt.tourn.pts * 10) / 10) + ' of ' + lt.tourn.max : lt.tourn.pct + '%') + '</b>' + (lt.tourn.pending ? ' (' + lt.tourn.pending + ' pending)' : '') + ', ' + (lt.tourn.auto ? 'time ran out at ' : 'turned in at ') + fmt(lt.ms) + '.' +
          (st.peeked && st.attempts.length === 1 ? ' <span class="muted">Not rated: the drawings were seen before the clock ran.</span>' :
           st.eloDelta != null && st.attempts.length === 1 ? ' <span class="elo-d ' + (st.eloDelta >= 0 ? 'up' : 'down') + '">ELO ' + (st.eloDelta >= 0 ? '+' : '') + Math.round(st.eloDelta) + '</span>' : '');
      } else if (s === 'done') {
        var last = st.attempts[st.attempts.length - 1], goal = last.target || S.target, diff = last.ms - goal * 60000;
        msg.innerHTML = last.incomplete ? '<b>Ended at ' + fmt(last.ms) + ' with answers missing.</b> Unfinished answers count as missed and are in your Review Lab.' : '<b>Finished in ' + fmt(last.ms) + '.</b> ' + (diff <= 0
          ? fmt(-diff) + ' under the ' + goal + '-min target. 🎯'
          : fmt(diff) + ' over the ' + goal + '-min target.') + (last.assisted ? ' <span class="tag tag-self">assisted</span>' : '') +
          (st.peeked && st.attempts.length === 1 ? ' <span class="muted">Not rated: the drawings were seen before the clock ran.</span>' :
           st.eloDelta != null && st.attempts.length === 1 ? ' <span class="elo-d ' + (st.eloDelta >= 0 ? 'up' : 'down') + '">ELO ' + (st.eloDelta >= 0 ? '+' : '') + Math.round(st.eloDelta) + '</span>'
            : st.attempts.length > 1 ? ' <span class="muted">Repeat attempt: practice only, no ELO change.</span>' : '');
      } else if (s === 'idle') {
        msg.textContent = st.attempts.length ? 'Ready for another attempt.' : 'Press Start modeling when you have Onshape open.';
      } else paintProgress();
      renderAttempts(); renderSheet(); tick();
    }

    function renderAttempts() {
      var box = $('#attempts');
      if (!st.attempts.length) { box.textContent = 'None yet.'; return; }
      var best = bestOf(st);
      box.innerHTML = '<ol class="attempts">' + st.attempts.map(function (a, i) {
        var d = new Date(a.end);
        return '<li><b>' + fmt(a.ms) + '</b> <span class="muted">' + d.toLocaleDateString(undefined, { month: 'short', day: 'numeric' }) +
          ' ' + d.toLocaleTimeString(undefined, { hour: 'numeric', minute: '2-digit' }) + '</span>' +
          (a.tourn ? ' <span class="tag tag-tourn">🏁 ' + a.tourn.pct + '%</span>' : '') + (a === best ? ' <span class="tag tag-key">best</span>' : '') + (a.assisted ? ' <span class="tag tag-self">assisted</span>' : '') + (a.incomplete && !a.tourn ? ' <span class="tag tag-self">incomplete</span>' : '') + '</li>';
      }).join('') + '</ol>';
    }

    function tick() {
      var ms = elapsedOf(st), lab = $('#timer-label');
      if (inTourn()) {
        var lim = S.limit * 60000, left = lim - ms;
        if (left <= 0) { turnIn(true); return; }
        $('#clock').textContent = fmt(left); if (lab) lab.textContent = 'Time left';
        var b = $('#bar'); b.style.width = Math.min(100, ms / lim * 100) + '%'; b.className = left < 5 * 60000 ? 'over' : left < 10 * 60000 ? 'warn' : '';
        $('#pace').textContent = '🏁 Tournament run · ' + S.limit + ' min · turn in any time';
        document.title = '🏁 ' + fmt(left) + ' left · ' + S.title;
        return;
      }
      if (lab) lab.textContent = 'Modeling time';
      $('#clock').textContent = fmt(ms);
      var frac = ms / (S.target * 60000);
      var bar = $('#bar');
      bar.style.width = Math.min(100, frac * 100) + '%';
      bar.className = frac > 1 ? 'over' : frac > 0.8 ? 'warn' : '';
      $('#pace').textContent = 'Target: ' + S.target + ' min' + (S.baseTarget !== S.target ? ' (your pace; plan ' + S.baseTarget + ')' : '') + (st.partner ? ' · half time, with a partner' : S.limit ? ' · tournament ' + (S.team || 50) + ' min for two ≈ ' + S.limit + ' solo' : '') +
        (ms ? ' · ' + (frac <= 1 ? fmt(S.target * 60000 - ms) + ' left' : fmt(ms - S.target * 60000) + ' over') : '');
      var la = lastAttempt();
      if (st.status === 'done' && la && la.tourn) $('#pace').textContent = '🏁 Tournament run · ' + la.tourn.limit + '-min limit · ' + (la.tourn.auto ? 'time ran out' : fmt(la.tourn.limit * 60000 - la.ms) + ' to spare');
      document.title = (st.status === 'running' ? '● ' + fmt(ms) + ' · ' : st.status === 'paused' ? '❚❚ ' + fmt(ms) + ' · ' : '') + S.title;
    }
    setInterval(function () { if (st.status === 'running') tick(); }, 250);

    // Keyboard: Alt+P toggles pause/resume
    document.addEventListener('keydown', function (e) {
      if (e.altKey && (e.key === 'p' || e.key === 'P')) { e.preventDefault(); st.status === 'running' ? pause() : start(); }
    });
    // Keep other tabs of the same session in sync
    window.addEventListener('storage', function (e) {
      if (e.key === NS + S.id) { st = load(S.id) || fresh(); paint(); }
    });
    paint();

    // No drawings in this copy: offer to add them on the start screen, before the clock (or a ranked attempt) starts.
    (function () {
      var vb = veil && $('.veil-box', veil), want = tabs.map(function (t) { return t.getAttribute('data-url'); });
      if (iframe && iframe.getAttribute('data-src')) want.push(iframe.getAttribute('data-src'));
      want = want.filter(function (u) { return ECAD.packet.name(u); });
      if (!vb || !want.length) return;
      function check(box) {
        Promise.all(want.map(ECAD.packet.find)).then(function (at) {
          var gone = want.filter(function (u, i) { return !at[i]; })[0];
          if (!gone) { if (box) box.innerHTML = '<p role="status"><b>✓ Drawings ready.</b> They show here when you start.</p>'; return; }
          if (!box) vb.appendChild(box = ECAD.packet.box(ECAD.packet.name(gone), function () { check(box); }));
        });
      }
      check(null);
    })();
  }

  var page = document.body.getAttribute('data-page');
  if (page === 'day' || page === 'home' || page === 'calendar') { paintPills(); setInterval(paintPills, 1000); }
  else if (page === 'session') { initSession(); paintDays(); setInterval(paintDays, 2000); }
  else paintDays();
})();
