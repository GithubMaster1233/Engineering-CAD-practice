/* Engineering CAD training site: dashboard, practice, runner, review lab, notebook, analytics, academy,
   settings, accounts, and the hooks that open the Claude tutor. Depends on core.js. */
(function () {
  'use strict';
  var X = window.ECAD; if (!X) return;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var esc = X.esc, UP = X.UP, page = document.body.getAttribute('data-page');
  function pct(x) { return x == null ? '—' : Math.round(x * 100) + '%'; }
  function hrs(ms) { return ms < 3600000 ? Math.round(ms / 60000) + 'm' : (ms / 3600000).toFixed(1) + 'h'; }
  function sign(d) { return (d >= 0 ? '+' : '−') + Math.abs(Math.round(d)); }
  function dateStr(t) { return new Date(t).toLocaleDateString(undefined, { month: 'short', day: 'numeric' }); }
  function qName(id) { var q = X.q(id); return q ? X.qTitle(q) : id; }

  /* Start a session, after warning about questions from upcoming calendar days (doing them early spoils that day)
     and about ranked questions whose one rated attempt is already used. */
  /* rf = { part: [missed questions it reviews] } */
  function startRun(ids, mode, title, src, timed, rf) {
    ids = ids.filter(X.q); if (!ids.length) return;
    var up = ids.filter(function (id) { return X.upcoming(X.q(id)); });
    if (up.length) {
      var days = {}; up.forEach(function (id) { days[X.q(id).at[2]] = 1; });
      var dl = Object.keys(days).map(Number).sort(function (a, b) { return a - b; });
      if (!confirm((up.length === ids.length ? (ids.length === 1 ? 'This question is' : 'These questions are') : up.length + ' of these questions are') + ' scheduled later in your calendar (Day ' + dl.slice(0, 6).join(', Day ') + (dl.length > 6 ? ', …' : '') +
        '). Doing ' + (up.length === 1 ? 'it' : 'them') + ' now spoils ' + (dl.length === 1 ? 'that day' : 'those days') + ', and ' + (up.length === 1 ? 'it' : 'they') + ' won\'t be rated there. Start anyway?')) return;
    }
    if (mode === 'ranked') {
      var used = X.rankedUsed(), u = ids.filter(function (id) { return used[id]; });
      if (u.length === ids.length) {
        if (!confirm('You have already used your ranked attempt on ' + (ids.length === 1 ? 'this question' : 'all of these') + ' (only the first ranked attempt counts). Start it as practice instead?')) return;
        mode = 'practice';
      } else if (u.length && !confirm(u.length + ' of these already had their ranked attempt, so only the other ' + (ids.length - u.length) + ' will change your ELO. Start?')) return;
    }
    X.openRun({ title: title || (ids.length === 1 ? X.qTitle(X.q(ids[0])) : ids.length + ' questions'), mode: mode,
      timed: mode === 'ranked' ? true : (timed == null ? X.settings().timed : timed), qids: ids, src: src || 'run', rf: rf });
  }
  X.startRun = startRun;
  function planFor(plan) { var o = {}; plan.forEach(function (p) { if (p.rf) o[p.q] = p.rf; }); return o; }
  /* What the automatic pickers draw from: not on an upcoming calendar day. */
  function open_(q) { return X.available(q); }

  function forMap(v) {
    if (!v) return undefined;
    var o = {}; v.split(' ').forEach(function (x) { var i = x.indexOf('='); o[x.slice(0, i)] = x.slice(i + 1).split('+'); }); return o;
  }

  /* ---------- global actions ---------- */
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-start]');
    if (b) {
      e.preventDefault();
      startRun(b.getAttribute('data-start').split(' '), b.getAttribute('data-mode') || 'practice', b.getAttribute('data-title'), b.getAttribute('data-src'), null, forMap(b.getAttribute('data-for')));
      return;
    }
    b = e.target.closest('[data-act="quick-ranked"]');
    if (b) {
      var used = X.rankedUsed(), base = X.all.filter(function (q) { return open_(q) && !used[q.id]; });
      var pool = base.filter(function (q) { return q.ck !== 'manual'; });
      if (pool.length < 5) pool = base;
      if (!pool.length) { alert('Nothing is left to rank right now: everything you can do without spoiling an upcoming calendar day has had its ranked attempt. Your calendar days are ranked, so the next one is your next rated work.'); return; }
      var pick = X.pick(pool, 5);
      X.openRun({ title: 'Ranked set · ' + pick.length + ' question' + (pick.length > 1 ? 's' : '') + ' near your rating', mode: 'ranked', timed: true, qids: pick.map(function (q) { return q.id; }) });
      return;
    }
    b = e.target.closest('[data-act="tutor"]');
    if (b) { e.preventDefault(); openTutor(b); }
  });

  /* ---------- account link in the top bar ---------- */
  var COLORS = { lav: '#e984d2', mint: '#74fca1', amb: '#fefe31', blue: '#338ced', coral: '#ff8a80' };
  function initial(n) { return (String(n || '?').trim()[0] || '?').toUpperCase(); }
  function avatar(acc, big) { return '<span class="acct-av' + (big ? ' big' : '') + '" style="background:' + (COLORS[acc.color] || COLORS.lav) + '">' + esc(initial(acc.name)) + '</span>'; }
  (function paintAcct() {
    var el = $('#top-acct'), acc = X.account(); if (!el) return;
    if (acc) { el.innerHTML = avatar(acc) + '<span class="acct-name">' + esc(acc.name) + '</span>'; el.title = 'Signed in on this browser as ' + acc.name; }
  })();

  /* ---------- Claude tutor (loaded on demand) ---------- */
  var tutorLoading = null;
  function loadTutor() {
    if (window.ECAD_TUTOR) return Promise.resolve(window.ECAD_TUTOR);
    if (tutorLoading) return tutorLoading;
    tutorLoading = new Promise(function (res, rej) {
      var s = document.createElement('script'); s.src = UP + 'assets/tutor.js?v=' + Date.now();
      s.onload = function () { res(window.ECAD_TUTOR); }; s.onerror = rej; document.head.appendChild(s);
    });
    return tutorLoading;
  }
  function openTutor(btn) {
    var ctx = {};
    if (page === 'session' && window.ECAD_SESSION_ITEMS) {
      ctx.items = window.ECAD_SESSION_ITEMS(); ctx.ranked = true;
      ctx.onAssist = function (itemId, lv) { window.ECAD_ON_ASSIST(itemId, lv); };
    } else if (page === 'run' && window.ECAD_RUN_CTX) {
      ctx = window.ECAD_RUN_CTX();
    } else if (btn.getAttribute('data-q')) {
      ctx.qid = btn.getAttribute('data-q'); ctx.reviewing = true;
    }
    if (btn.getAttribute('data-tutor-topic')) ctx.topic = btn.getAttribute('data-tutor-topic');
    loadTutor().then(function (T) { T.drawer(ctx); });
  }
  X.loadTutor = loadTutor;

  /* ---------- small renderers ---------- */
  function qRowMini(q, mode) {
    return '<li><button class="linkbtn" data-start="' + q.id + '" data-mode="' + (mode || 'practice') + '">' + esc(X.qTitle(q)) + '</button> ' + X.badge(q) + '</li>';
  }
  function bars(rows, o) {
    o = o || {};
    var max = o.max || Math.max.apply(null, rows.map(function (r) { return r.value; }).concat([1e-9]));
    var out = '<div class="hbars">' + rows.map(function (r) {
      var w = Math.max(0, Math.min(100, (r.value - (o.min || 0)) / (max - (o.min || 0)) * 100));
      return '<div class="hb-row" title="' + esc(r.tip || (r.label + ': ' + r.text)) + '"><span class="hb-label">' + esc(r.label) + '</span>' +
        '<span class="hb-track">' + (o.ref != null ? '<i class="hb-ref" style="left:' + ((o.ref - (o.min || 0)) / (max - (o.min || 0)) * 100) + '%"></i>' : '') +
        '<span class="hb-bar" style="width:' + w + '%"></span></span><span class="hb-val">' + esc(r.text) + '</span></div>';
    }).join('') + '</div>';
    out += '<details class="tview"><summary>Table view</summary><table class="mini"><tbody>' + rows.map(function (r) {
      return '<tr><td>' + esc(r.label) + '</td><td>' + esc(r.text) + '</td></tr>';
    }).join('') + '</tbody></table></details>';
    return out;
  }
  function lineChart(el, pts, o) {
    o = o || {};
    if (pts.length < 2) { el.innerHTML = '<p class="muted small">' + (o.empty || 'Not enough data yet.') + '</p>'; return; }
    var W = 640, H = 220, L = 46, R = 12, T = 12, B = 26;
    var t0 = pts[0][0], t1 = pts[pts.length - 1][0] || t0 + 1;
    var vs = pts.map(function (p) { return p[1]; }).concat(o.refs || []);
    var lo = Math.min.apply(null, vs), hi = Math.max.apply(null, vs), pad = Math.max(20, (hi - lo) * 0.12); lo -= pad; hi += pad;
    var x = function (t) { return L + (t - t0) / Math.max(1, t1 - t0) * (W - L - R); }, y = function (v) { return T + (hi - v) / (hi - lo) * (H - T - B); };
    var grid = '', step = Math.pow(10, Math.floor(Math.log10((hi - lo) / 4))), s2 = Math.ceil((hi - lo) / 4 / step) * step;
    for (var g = Math.ceil(lo / s2) * s2; g <= hi; g += s2) grid += '<line class="grid" x1="' + L + '" x2="' + (W - R) + '" y1="' + y(g) + '" y2="' + y(g) + '"/><text class="axis" x="' + (L - 6) + '" y="' + (y(g) + 4) + '" text-anchor="end">' + Math.round(g) + '</text>';
    (o.refs || []).forEach(function (r, i) { grid += '<line class="ref" x1="' + L + '" x2="' + (W - R) + '" y1="' + y(r) + '" y2="' + y(r) + '"/><text class="axis" x="' + (W - R) + '" y="' + (y(r) - 4) + '" text-anchor="end">' + esc((o.refLabels || [])[i] || '') + '</text>'; });
    var d = pts.map(function (p, i) { return (i ? 'L' : 'M') + x(p[0]).toFixed(1) + ' ' + y(p[1]).toFixed(1); }).join(' ');
    el.innerHTML = '<div class="chart"><svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="' + esc(o.label || 'chart') + '">' + grid +
      '<text class="axis" x="' + L + '" y="' + (H - 6) + '">' + dateStr(t0) + '</text><text class="axis" x="' + (W - R) + '" y="' + (H - 6) + '" text-anchor="end">' + dateStr(t1) + '</text>' +
      '<path class="line" d="' + d + '"/><line class="xh" y1="' + T + '" y2="' + (H - B) + '" hidden/><circle class="dot" r="5" hidden/></svg><div class="tip" hidden></div></div>' +
      '<details class="tview"><summary>Table view</summary><table class="mini"><tbody>' + pts.slice(-40).map(function (p) { return '<tr><td>' + new Date(p[0]).toLocaleString() + '</td><td>' + (o.fmt ? o.fmt(p[1]) : Math.round(p[1])) + '</td></tr>'; }).join('') + '</tbody></table></details>';
    var svg = $('svg', el), tip = $('.tip', el), xh = $('.xh', el), dot = $('.dot', el);
    svg.addEventListener('mousemove', function (ev) {
      var r = svg.getBoundingClientRect(), mx = (ev.clientX - r.left) / r.width * W, best = pts[0];
      pts.forEach(function (p) { if (Math.abs(x(p[0]) - mx) < Math.abs(x(best[0]) - mx)) best = p; });
      xh.setAttribute('x1', x(best[0])); xh.setAttribute('x2', x(best[0])); xh.hidden = false;
      dot.setAttribute('cx', x(best[0])); dot.setAttribute('cy', y(best[1])); dot.hidden = false;
      tip.hidden = false; tip.innerHTML = '<b>' + (o.fmt ? o.fmt(best[1]) : Math.round(best[1])) + '</b><br>' + new Date(best[0]).toLocaleDateString() + (best[2] ? '<br>' + esc(best[2]) : '');
      tip.style.left = Math.min(r.width - 150, (x(best[0]) / W) * r.width + 10) + 'px'; tip.style.top = (y(best[1]) / H * r.height - 10) + 'px';
    });
    svg.addEventListener('mouseleave', function () { tip.hidden = true; xh.hidden = true; dot.hidden = true; });
  }

  /* =====================================================================  dashboard */
  function initDash() {
    var st = X.elo(), S = X.settings(), stats = X.stats(), streak = X.streak(), today = X.today(), acc = X.account();
    var kick = $('.dash-hero .kicker');
    if (acc && kick) kick.textContent = 'Welcome back, ' + acc.name + (acc.team ? ' · ' + acc.team : '');
    var R = st.r, nxt = X.nextRank(R), tgt = S.targetElo;
    var prog = Math.max(0, Math.min(1, (R - X.START_R) / Math.max(1, tgt - X.START_R)));
    var lvNow = X.lvOfRating(R);
    $('#elo-card').innerHTML = '<div class="hand kicker">Overall Engineering CAD rating</div>' +
      '<div class="elo-big">' + Math.round(R) + '<span class="rank-name">' + X.rank(R) + '</span></div>' +
      '<div class="muted small">' + (st.n < 15 ? 'Provisional: ' + st.n + ' of 15 rated questions. Ratings move faster until then.' : st.n + ' rated questions · peak ' + Math.round(st.peak)) + '</div>' +
      '<div class="bar big"><span style="width:' + (prog * 100) + '%"></span></div>' +
      '<div class="small">Target <b>' + tgt + '</b> (' + X.rank(tgt) + ')' + (nxt ? ' · next rank <b>' + nxt[1] + '</b> at ' + nxt[0] : '') + '</div>' +
      '<div class="small muted">Estimated skill: handles <b>' + X.tierOfLv(lvNow) + '</b> questions (level ' + Math.max(1, lvNow).toFixed(1) + ' of 10) about half the time.</div>';
    var tiles = [['Overall', st.r, st.n]].concat(X.CATS.map(function (c) { return [c, st.cats[c].r, st.cats[c].n]; }));
    $('#cat-grid').innerHTML = tiles.map(function (t, i) {
      return '<div class="cat-tile' + (i === 0 ? ' overall' : '') + '"><span class="ct-name">' + t[0] + '</span><b>' + Math.round(t[1]) + '</b><span class="ct-rank">' + X.rank(t[1]) +
        ' · ' + t[2] + ' rated</span><span class="ct-bar"><i style="width:' + Math.max(3, Math.min(100, (t[1] - 400) / 16)) + '%"></i></span></div>';
    }).join('');
    var comp = S.compDate ? Math.ceil((new Date(S.compDate + 'T08:00:00') - new Date()) / 86400000) : null;
    $('#dash-stats').innerHTML = [
      [stats.solved, 'questions solved'], [hrs(stats.ms), 'practice time'], [pct(stats.acc), 'accuracy'],
      [stats.eff == null ? '—' : stats.eff.toFixed(2) + '×', 'avg time vs target'], [streak.cur + ' d', 'study streak (best ' + streak.best + ')'],
      [comp == null ? '<a href="settings.html">set date</a>' : comp >= 0 ? comp + ' d' : 'done', 'to competition']
    ].map(function (s) { return '<div><b>' + s[0] + '</b><span>' + s[1] + '</span></div>'; }).join('');

    var days = X.days, target = X.curDay();
    var btn = $('#today-btn');
    if (target) { btn.href = 'days/' + target.slug + '/index.html'; btn.textContent = (target.n === 1 && !X.blockState(target.blocks[0].id) ? 'Start Day 1 →' : 'Up next: Day ' + target.n + ' →'); }
    else btn.textContent = 'Calendar complete 🎉';
    var pr = '';
    if (target) {
      pr += '<div class="prio"><span class="hand">Next up</span><a href="days/' + target.slug + '/index.html"><b>Day ' + target.n + ' · ' + esc(target.title) + '</b></a><ul class="plain">' +
        target.blocks.map(function (b) { var s = X.blockState(b.id), done = s && s.attempts && s.attempts.length;
          return '<li><a href="days/' + target.slug + '/' + b.file + '">' + esc(b.title) + '</a> <span class="muted small">· ' + b.target + ' min · ' + (done ? '✓ done' : s && (s.status === 'running' || s.status === 'paused') ? 'in progress' : 'not started') + '</span></li>'; }).join('') + '</ul></div>';
    }
    var open = X.runs().filter(function (r) { return r.status !== 'done' && (r.status !== 'idle' || Object.keys(r.items).length); }).reverse();
    var openBlocks = [];
    days.forEach(function (d) { d.blocks.forEach(function (b) { var s = X.blockState(b.id); if (s && (s.status === 'running' || s.status === 'paused')) openBlocks.push([d, b]); }); });
    if (open.length || openBlocks.length) {
      pr += '<div class="prio"><span class="hand">Unfinished</span><ul class="plain">' +
        openBlocks.map(function (x) { return '<li><a href="days/' + x[0].slug + '/' + x[1].file + '">Day ' + x[0].n + ' · ' + esc(x[1].title) + '</a> <span class="muted small">paused</span></li>'; }).join('') +
        open.slice(0, 4).map(function (r) { return '<li><a href="run.html?id=' + r.id + '">' + esc(r.title) + '</a> <span class="muted small">· ' + r.mode + ' · ' + Object.keys(r.items).length + ' of ' + r.qids.length + ' touched</span></li>'; }).join('') + '</ul></div>';
      var first = openBlocks.length ? 'days/' + openBlocks[0][0].slug + '/' + openBlocks[0][1].file : 'run.html?id=' + open[0].id;
      $('#qa-resume').href = first; $('#qa-resume-sub').textContent = openBlocks.length ? 'Day ' + openBlocks[0][0].n + ' block' : open[0].title;
    }
    var due = X.srDue();
    pr += '<div class="prio"><span class="hand">Review</span>' + (due.length ? '<b>' + due.length + '</b> question' + (due.length > 1 ? 's' : '') + ' due. <button class="linkbtn"' +
      X.reviewAttrs(X.reviewPlan(due)) + ' data-title="Review Lab · ' + due.length + ' due">Review now →</button>' : '<span class="muted">Nothing due. Nice.</span>') + '</div>';
    var done = X.done(), att = X.attempted();
    var rec = X.pick(X.all.filter(function (q) { return open_(q) && !att[q.id]; }), 3);
    pr += '<div class="prio"><span class="hand">Extra practice</span>' + (rec.length ? '<ul class="plain">' + rec.map(function (q) { return qRowMini(q, 'ranked'); }).join('') + '</ul>'
      : '<span class="muted small">Everything not on an upcoming calendar day is done. More questions open up as you finish each day.</span>') + '</div>';
    if (st.n) {
      var weak = X.weakest(), wq = X.pick(X.all.filter(function (q) { return open_(q) && X.cats(q).indexOf(weak) >= 0 && !done[q.id]; }), 2);
      pr += '<div class="prio"><span class="hand">Weak spot</span><b>' + weak + '</b>' + (wq.length ? '<ul class="plain">' + wq.map(function (q) { return qRowMini(q); }).join('') + '</ul>' : '') + '</div>';
    }
    var up = days.filter(function (d) { return target && d.n > target.n && d.blocks.some(function (b) { return b.kind !== 'practice'; }); }).slice(0, 3);
    if (up.length) pr += '<div class="prio"><span class="hand">Upcoming tests</span><ul class="plain">' + up.map(function (d) {
      return '<li><a href="days/' + d.slug + '/index.html">Day ' + d.n + ' · ' + esc(d.blocks.filter(function (b) { return b.kind !== 'practice'; }).map(function (b) { return b.title; }).join(', ')) + '</a></li>'; }).join('') + '</ul></div>';
    $('#priorities').innerHTML = pr;
    var rated = st.events.filter(function (e) { return e.rated; }).slice(-6).reverse();
    if (rated.length) $('#recent').innerHTML = '<ul class="plain">' + rated.map(function (e) {
      return '<li><span class="elo-d ' + (e.dR >= 0 ? 'up' : 'down') + '">' + sign(e.dR) + '</span> ' + esc(qName(e.q)) + ' <span class="muted">· ' + (e.ok ? 'solved' : 'missed') + '</span></li>'; }).join('') + '</ul>';
    $('#qa-lib').textContent = X.all.length + ' questions';
    if (!acc) $('#banner').innerHTML += '<div class="note banner"><b>Sign in</b> to save your progress to your account and see the drawing PDFs. ' +
      'Anything you have already done here is kept. <a href="account.html">Sign in →</a></div>';
  }

  /* =====================================================================  practice builder + library */
  var SEL = [['question', 'One question'], ['test', 'Whole test'], ['source', 'Source'], ['topic', 'Topic'], ['range', 'Difficulty'], ['weak', 'Weakness'],
    ['random', 'Random'], ['review', 'Review due']];
  function initPractice() {
    var S = X.settings(), sel = 'question', picked = [], plan = [], note = '';
    var tests = Object.keys(X.tests).sort(function (a, b) { return X.tests[a].lv - X.tests[b].lv; });
    var el = $('#builder');
    el.innerHTML = '<h2>Build a session</h2><div class="segs" id="sel">' + SEL.map(function (s) { return '<button data-sel="' + s[0] + '">' + s[1] + '</button>'; }).join('') + '</div>' +
      '<div id="opts" class="opts"></div>' +
      '<div class="opts"><label>Mode <span class="segs sm" id="mode"><button data-mode="ranked">Ranked</button><button data-mode="practice">Practice</button></span></label>' +
      '<label>Timing <span class="segs sm" id="timing"><button data-t="1">Timed</button><button data-t="0">Untimed</button></span></label>' +
      '<label class="cnt">Questions <input type="number" id="count" min="1" max="40" value="' + S.count + '"></label>' +
      '<label class="chk"><input type="checkbox" id="fresh" checked> Skip questions I\'ve already solved</label>' +
      '<label class="chk"><input type="checkbox" id="ahead"> Include questions from upcoming calendar days (spoils those days)</label></div>' +
      '<p class="muted small" id="mode-help"></p><div id="preview"></div>' +
      '<div class="row-btns"><button class="pill pill-lav pill-big" id="go">Start session →</button><button class="pill pill-ghost" id="shuffle">Pick again</button></div>';
    var mode = S.mode, timed = S.timed;
    function paintSegs() {
      $$('#sel button').forEach(function (b) { b.classList.toggle('on', b.getAttribute('data-sel') === sel); });
      $$('#mode button').forEach(function (b) { b.classList.toggle('on', b.getAttribute('data-mode') === mode); });
      if (mode === 'ranked') timed = true;
      $$('#timing button').forEach(function (b) { b.classList.toggle('on', (b.getAttribute('data-t') === '1') === timed); b.disabled = mode === 'ranked' && b.getAttribute('data-t') === '0'; });
      $('#mode-help').innerHTML = mode === 'ranked'
        ? '<b>Ranked:</b> your first attempt at each question changes your ELO. Timed. Claude\'s help costs 10–100% of the credit for that question. Repeats and anything solved implausibly fast don\'t count.'
        : '<b>Practice:</b> no ELO change, unlimited tries, Claude help is free. ' + (timed ? 'Timed against your pace target.' : 'Untimed: the clock runs in the background for your stats only.');
    }
    function opts() {
      var o = '';
      if (sel === 'question') o = '<label class="grow">Question <input id="o-q" list="qlist" placeholder="type a part or test name"></label><datalist id="qlist">' +
        X.all.map(function (q) { return '<option value="' + esc(X.qTitle(q)) + '">'; }).join('') + '</datalist>';
      else if (sel === 'test') o = '<label class="grow">Test <select id="o-t">' + tests.map(function (t) { return '<option value="' + t + '">' + esc(X.tests[t].n) + ' · ' + esc(X.tests[t].ev) + '</option>'; }).join('') + '</select></label>';
      else if (sel === 'source') o = '<label>Source <select id="o-s">' + Object.keys(X.SRC).map(function (k) { return '<option value="' + k + '">' + X.SRC[k] + '</option>'; }).join('') + '</select></label>' + tierSel();
      else if (sel === 'topic') o = '<label>Category <select id="o-c">' + X.CATS.map(function (c) { return '<option>' + c + '</option>'; }).join('') + '</select></label><label class="grow">Skill words (optional) <input id="o-k" placeholder="e.g. revolve, pattern, shell"></label>';
      else if (sel === 'range') o = tierSel(true) + '<label>From level <input type="number" id="o-lo" min="1" max="10" step="0.5" value="' + Math.max(1, Math.floor(X.lvOfRating(X.elo().r))) + '"></label><label>to <input type="number" id="o-hi" min="1" max="10" step="0.5" value="' + Math.min(10, Math.floor(X.lvOfRating(X.elo().r)) + 2) + '"></label>';
      else if (sel === 'weak') o = '<p class="muted small">Picks from your weakest category right now: <b>' + X.weakest() + '</b>, near your rating.</p>';
      else if (sel === 'random') o = '<p class="muted small">Any question from the whole library.</p>';
      else if (sel === 'review') o = '<p class="muted small">Everything due in your Review Lab (' + X.srDue().length + ' now), using a similar part for each miss where there is one.</p>';
      $('#opts').innerHTML = o;
      $$('#opts input, #opts select').forEach(function (i) { i.addEventListener('input', compute); i.addEventListener('change', compute); });
      compute();
    }
    function tierSel(fixed) {
      return '<label>' + (fixed ? 'Fixed difficulty' : 'Difficulty') + ' <select id="o-tier"><option value="">' + (fixed ? 'use the level range →' : 'any') + '</option>' +
        X.TIERS.map(function (t) { return '<option>' + t[0] + '</option>'; }).join('') + '</select></label>';
    }
    function compute() {
      var n = Math.max(1, Math.min(40, +$('#count').value || 5)), fresh = $('#fresh').checked, done = X.done();
      var ahead = $('#ahead').checked, used = X.rankedUsed();
      var pool = X.all.filter(function (q) { return ahead || open_(q); }), order = 'near', dropped = 0;
      if (mode === 'ranked') { var before = pool.length; pool = pool.filter(function (q) { return !used[q.id]; }); dropped = before - pool.length; }
      note = dropped ? dropped + ' question' + (dropped > 1 ? 's' : '') + ' left out: their ranked attempt is already used.' : '';
      var tierV = $('#o-tier') ? $('#o-tier').value : '';
      if (tierV) pool = pool.filter(function (q) { return X.tier(q) === tierV; });
      if (!ahead && ['source', 'topic', 'range', 'weak', 'random'].indexOf(sel) >= 0) note += (note ? ' ' : '') + 'Questions from upcoming calendar days are left out.';
      if (sel === 'question') {
        var v = ($('#o-q') || {}).value || '', q = X.all.filter(function (q) { return X.qTitle(q) === v; })[0];
        picked = q ? [q] : []; return show('Pick a question from the list (start typing).');
      }
      if (sel === 'test') { var t = $('#o-t').value; picked = X.all.filter(function (q) { return q.tid === t; }); return show(); }
      if (sel === 'review') { plan = X.reviewPlan(); picked = plan.map(function (p) { return X.q(p.q); }); return show('Nothing is due.'); }
      if (sel === 'source') pool = pool.filter(function (q) { return q.src === $('#o-s').value; });
      if (sel === 'topic') {
        var c = $('#o-c').value, kw = ($('#o-k').value || '').toLowerCase().split(/[,\s]+/).filter(Boolean);
        pool = pool.filter(function (q) { return X.cats(q).indexOf(c) >= 0; });
        if (kw.length) pool = pool.filter(function (q) { var t = (q.n + ' ' + q.sk.join(' ') + ' ' + q.why).toLowerCase(); return kw.some(function (k) { return t.indexOf(k) >= 0; }); });
      }
      if (sel === 'range' && !tierV) { var lo = +$('#o-lo').value, hi = +$('#o-hi').value; pool = pool.filter(function (q) { var l = X.lv(q); return l >= lo && l <= hi; }); order = 'random'; }
      if (sel === 'weak') { var w = X.weakest(); pool = pool.filter(function (q) { return X.cats(q).indexOf(w) >= 0; }); }
      if (sel === 'random') order = 'random';
      if (fresh) pool = pool.filter(function (q) { return !done[q.id]; });
      picked = X.pick(pool, n, order);
      show('No questions match. Loosen the filters.');
    }
    function show(empty) {
      $('#preview').innerHTML = (picked.length ? '<ol class="preview">' + picked.map(function (q) { return '<li>' + esc(X.qTitle(q)) + ' ' + X.badge(q) + ' <span class="muted small">· ~' + Math.round(q.ex * X.paceMult()) + ' min' +
        (X.upcoming(q) ? ' · <b>Day ' + q.at[2] + ' (upcoming)</b>' : '') + '</span></li>'; }).join('') + '</ol>'
        : '<p class="muted">' + (empty || '') + (sel !== 'question' && sel !== 'test' && !$('#ahead').checked ? ' Most questions are on upcoming calendar days; tick "Include questions from upcoming calendar days" to use them anyway.' : '') + '</p>') +
        (note ? '<p class="muted small">' + note + '</p>' : '');
      $('#go').disabled = !picked.length;
    }
    el.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      if (b.hasAttribute('data-sel')) { sel = b.getAttribute('data-sel'); paintSegs(); opts(); }
      else if (b.hasAttribute('data-mode')) { mode = b.getAttribute('data-mode'); X.setSetting('mode', mode); paintSegs(); compute(); }
      else if (b.hasAttribute('data-t')) { timed = b.getAttribute('data-t') === '1'; X.setSetting('timed', timed); paintSegs(); }
      else if (b.id === 'shuffle') compute();
      else if (b.id === 'go' && picked.length) {
        var title = sel === 'test' ? X.tests[$('#o-t').value].n + ' · whole test' : sel === 'question' ? X.qTitle(picked[0]) : SEL.filter(function (s) { return s[0] === sel; })[0][1] + ' · ' + picked.length + ' questions';
        startRun(picked.map(function (q) { return q.id; }), mode, title, sel === 'review' ? 'review' : 'run', timed, sel === 'review' ? planFor(plan) : undefined);
      }
    });
    $('#count').addEventListener('input', compute); $('#fresh').addEventListener('change', compute); $('#ahead').addEventListener('change', compute);
    var qs = new URLSearchParams(location.search);
    if (qs.get('sel')) sel = qs.get('sel');
    paintSegs(); opts();
    initLibrary();
  }

  function initLibrary() {
    var el = $('#lib');
    el.innerHTML = '<div class="filters"><input id="f-q" placeholder="Search name, test or skill"><select id="f-src"><option value="">All sources</option>' +
      Object.keys(X.SRC).map(function (k) { return '<option value="' + k + '">' + X.SRC[k] + '</option>'; }).join('') + '</select>' +
      '<select id="f-tier"><option value="">All difficulties</option>' + X.TIERS.map(function (t) { return '<option>' + t[0] + '</option>'; }).join('') + '</select>' +
      '<select id="f-cat"><option value="">All categories</option>' + X.CATS.map(function (c) { return '<option>' + c + '</option>'; }).join('') + '</select>' +
      '<select id="f-st"><option value="">Any status</option><option value="open">Open now (not an upcoming day)</option><option value="new">Not tried</option><option value="ok">Solved</option><option value="miss">Missed</option></select></div>' +
      '<div class="table-wrap"><table class="lib"><thead><tr><th>Question</th><th>Difficulty · confidence</th><th>Categories</th><th>You</th><th></th></tr></thead><tbody id="lib-rows"></tbody></table></div><p class="muted small" id="lib-n"></p>';
    function render() {
      var f = { q: $('#f-q').value.toLowerCase(), src: $('#f-src').value, tier: $('#f-tier').value, cat: $('#f-cat').value, st: $('#f-st').value };
      var done = X.done(), att = X.attempted(), used = X.rankedUsed();
      var rows = X.all.filter(function (q) {
        if (f.src && q.src !== f.src) return false;
        if (f.tier && X.tier(q) !== f.tier) return false;
        if (f.cat && X.cats(q).indexOf(f.cat) < 0) return false;
        if (f.st === 'new' && att[q.id]) return false;
        if (f.st === 'open' && X.upcoming(q)) return false;
        if (f.st === 'ok' && !done[q.id]) return false;
        if (f.st === 'miss' && (!att[q.id] || done[q.id])) return false;
        if (f.q && (X.qTitle(q) + ' ' + q.sk.join(' ') + ' ' + X.srcLabel(q)).toLowerCase().indexOf(f.q) < 0) return false;
        return true;
      }).sort(function (a, b) { return X.lv(a) - X.lv(b); });
      $('#lib-n').textContent = rows.length + ' of ' + X.all.length + ' questions. Click a name for details.';
      $('#lib-rows').innerHTML = rows.map(function (q) {
        var you = done[q.id] ? '<span class="tag tag-key">solved</span>' : att[q.id] ? '<span class="tag tag-self">missed</span>' : '<span class="muted small">—</span>';
        return '<tr data-row="' + q.id + '"><td><button class="linkbtn qn" data-more="' + q.id + '">' + esc(q.n) + '</button>' +
          '<div class="muted small">' + esc(q.tid ? X.tests[q.tid].n + ' · ' + X.tests[q.tid].ev : X.SRC[q.src]) +
          (q.at ? ' · <a href="' + q.at[1] + '">Day ' + q.at[2] + '</a>' + (X.upcoming(q) ? ' (upcoming)' : '') : ' · not in the calendar') + '</div></td><td>' + X.badge(q) + '</td><td class="small">' + X.cats(q).map(esc).join(', ') + '</td><td>' + you + '</td>' +
          '<td class="nowrap"><button class="pill pill-ghost sm" data-start="' + q.id + '">Practice</button> ' + (used[q.id] ? '<span class="pill pill-ghost sm" style="opacity:.5" title="Only the first ranked attempt counts, and this one is used">Rated</span>' : '<button class="pill pill-lav sm" data-start="' + q.id + '" data-mode="ranked">Ranked</button>') + '</td></tr>';
      }).join('');
    }
    el.addEventListener('input', render); el.addEventListener('change', render);
    el.addEventListener('click', function (e) {
      var b = e.target.closest('[data-more]'); if (!b) return;
      var id = b.getAttribute('data-more'), tr = b.closest('tr'), nx = tr.nextElementSibling;
      if (nx && nx.classList.contains('more-row')) { nx.remove(); return; }
      var q = X.q(id);
      var check = q.ck !== 'manual' ? 'numeric key (checked by this site)' : { model: 'compare with the answer-key model', self: 'self-check against the drawing', video: 'compare with the solution video' }[q.how];
      var row = document.createElement('tr'); row.className = 'more-row';
      row.innerHTML = '<td colspan="5"><div class="qmore"><p><b>Why ' + X.tier(q) + ':</b> ' + esc(q.why) + '</p><p><b>Skills:</b> ' + q.sk.map(esc).join(' · ') + '</p>' +
        '<p class="small muted">Classification confidence ' + Math.round(q.cf * 100) + '%' + (q.cf < 0.5 ? ' (an estimate; it firms up as you answer)' : '') + ' · expected ' + q.ex + ' min for a strong modeler · answer: ' + check +
        (q.at ? ' · scheduled on <a href="' + q.at[1] + '">Day ' + q.at[2] + '</a>' : ' · not in the calendar') + '</p>' +
        '<div class="row-btns"><button class="pill pill-ghost sm" data-act="tutor" data-q="' + q.id + '">Ask Claude about it</button></div></div></td>';
      tr.after(row);
    });
    render();
  }

  /* =====================================================================  runner */
  function initRun() {
    var id = new URLSearchParams(location.search).get('id'), R = X.get('ecad-run:' + id, null);
    if (!R) { $('#run-title').textContent = 'Session not found'; $('#run-q').innerHTML = '<p>Start one from <a href="practice.html">Practice</a>.</p>'; return; }
    var tolBase = 0.01;
    try { var tv = localStorage.getItem('ecad-tol'); if (tv) tolBase = parseFloat(tv); } catch (e) {}
    function save() { X.set('ecad-run:' + id, R); }
    function cur() { return R.qids[R.cur]; }
    function it(qid) { return R.items[qid] || (R.items[qid] = { tries: 0, ms: 0 }); }
    function elapsed() { return R.acc + (R.status === 'running' && R.t0 ? Date.now() - R.t0 : 0); }
    function flushQ() { if (R.status === 'running' && R.qt0) { var s = it(cur()); s.ms += Date.now() - R.qt0; R.qt0 = Date.now(); } }
    function qms(qid) { var s = R.items[qid] || {}; return (s.ms || 0) + (R.status === 'running' && cur() === qid && R.qt0 ? Date.now() - R.qt0 : 0); }
    $('#run-title').textContent = R.title;
    $('#run-mode').innerHTML = '<span class="mk ' + (R.mode === 'ranked' ? 'lav' : 'mint') + ' sm">' + R.mode + '</span> · ' + (R.timed ? 'timed' : 'untimed') + (R.src === 'review' ? ' · review' : '');
    $('#run-sub').textContent = R.qids.length + ' question' + (R.qids.length > 1 ? 's' : '') + (R.timed ? ' · pace ' + R.pace.toFixed(1) + '× expert time' : '');
    window.ECAD_RUN_CTX = function () {
      return { qid: cur(), ranked: R.mode === 'ranked' && R.status !== 'done', onAssist: function (qid, lv) { if (R.qids.indexOf(qid) < 0) return; var s = it(qid); if (lv > (s.a || 0)) { s.a = lv; save(); if (qid === cur()) paintQ(); } } };
    };

    // A test that lives in Onshape shows its drawing packet when this copy has the PDF, and its Onshape links when it doesn't.
    var packets = {};      // packet path -> where it can be opened (the site's own file, or a private link); null when missing
    function lookFor(src) { X.packet.find(UP + src).then(function (at) { packets[src] = at; $('#run-view').removeAttribute('data-q'); view(); }); }
    function packetAt(src) {
      if (!src || !/^https?:$/.test(location.protocol)) return src && UP + src;
      if (!(src in packets)) { packets[src] = undefined; lookFor(src); }
      return packets[src];
    }
    function view() {
      var q = X.q(cur()), box = $('#run-view'), links = [];
      var veil = (R.status === 'idle' && !R.peek) || R.status === 'paused';
      var inner = '';
      if (q.tid) {
        var T = X.tests[q.tid]; links = T.links.slice();
        var pk = T.view.m === 'pdf' ? T.view.src : T.view.pdf, at = packetAt(pk);
        if (at) { inner = '<iframe class="pdf" src="' + at + '#view=FitH&navpanes=0" title="Drawings"></iframe>'; links.unshift(['Drawings packet (PDF)', at]); }
        else if (T.view.m === 'embed') inner = '<iframe class="embed" src="' + T.view.src + '" title="Drawings"></iframe>';
        else inner = '<div class="linkpanel"><div class="lp-box"><div class="hand kicker">' + (T.lib ? 'Practice Exam Library' : T.view.m === 'pdf' ? 'Tournament test' : 'Onshape test') + '</div><h2>' + esc(T.n) + '</h2>' + (T.view.m === 'pdf' ? '' : '<p class="muted">The drawings live in the Onshape document.</p>') + '<div class="lp-btns">' +
          T.links.map(function (l, i) { return '<a class="pill ' + (i ? 'pill-ghost' : 'pill-lav') + '" href="' + esc(l[1]) + '" target="_blank" rel="noopener">' + esc(l[0]) + ' ↗</a>'; }).join('') + '</div></div></div>';
        inner += '<details class="setup-float"><summary>Setup for this test</summary><ol>' + T.setup.map(function (s) { return '<li>' + s + '</li>'; }).join('') + '</ol></details>';
      } else {
        links = q.links;
        var fs = q.view.pdf || '', fh = fs.indexOf('#'), fb = fh < 0 ? fs : fs.slice(0, fh);
        if (X.packet.name(fs)) { pk = fb; at = packetAt(pk); links = links.filter(function (l) { return at || !X.packet.name(l[1]); }).map(function (l) { return X.packet.name(l[1]) ? [l[0], at + fs.slice(fb.length)] : l; }); }
        if (pk && at) inner = '<iframe class="pdf" src="' + esc(at + fs.slice(fb.length)) + '" title="Drawing"></iframe>';
        else if (!pk && q.view.m === 'frame') inner = '<iframe class="embed" src="' + esc(q.view.src) + '" title="Drawing"></iframe>';
        else if (q.view.m === 'img') inner = '<div class="imgview"><img src="' + esc(q.view.src) + '" alt="Drawing for ' + esc(q.n) + '"></div>';
        else inner = '<div class="linkpanel"><div class="lp-box"><div class="hand kicker">' + esc(X.SRC[q.src]) + '</div><h2>' + esc(q.n) + '</h2><p class="muted">This drawing opens in its own tab.</p><div class="lp-btns">' +
          q.links.map(function (l, i) { return '<a class="pill ' + (i ? 'pill-ghost' : 'pill-lav') + '" href="' + esc(l[1]) + '" target="_blank" rel="noopener">' + esc(l[0]) + ' ↗</a>'; }).join('') + '</div></div></div>';
      }
      if (box.getAttribute('data-q') !== q.id || box.getAttribute('data-veil') !== String(veil)) {
        box.setAttribute('data-q', q.id); box.setAttribute('data-veil', String(veil));
        box.innerHTML = veil ? '<div class="veil"><div class="veil-box"><div class="hand kicker">' + (R.status === 'paused' ? 'Paused' : 'Ready?') + '</div><p>' +
          (R.status === 'paused' ? 'The drawings are hidden while the clock is stopped.' : 'The drawings stay hidden until you start.') + '</p><button class="pill pill-lav pill-big" data-run="start">' + (R.status === 'paused' ? 'Resume' : 'Start') + '</button>' +
          (R.status === 'idle' ? '<button class="linkbtn" data-run="peek">Peek without starting</button>' : '') + '</div></div>' : inner;
        var lp = pk && packets[pk] === null && $(veil ? '.veil-box' : '.linkpanel h2', box);
        if (lp) { var pb = X.packet.box(); if (veil) lp.appendChild(pb); else lp.parentNode.insertBefore(pb, lp.nextSibling); }
      }
      $('#run-links').innerHTML = links.map(function (l) { return '<a href="' + esc(l[1]) + '" target="_blank" rel="noopener">' + esc(l[0]) + '</a>'; }).join('');
    }

    function paintNav() {
      $('#qnav').innerHTML = R.qids.map(function (qid, i) {
        var s = R.items[qid] || {}, c = s.ok ? 'ok' : s.gave ? 'bad' : s.skip ? 'skip' : (s.tries ? 'tried' : '');
        return '<button class="qn-b ' + c + (i === R.cur ? ' cur' : '') + (s.flag ? ' flag' : '') + '" data-go="' + i + '" title="' + esc(X.q(qid).n) + '">' + (i + 1) + '</button>';
      }).join('');
    }
    function paintQ() {
      var q = X.q(cur()), s = it(cur()), isCom = q.ck === 'com' || q.rec === 'com';
      var M = X.measure(q), word = M === 'vol' ? 'volume' : 'mass', units = Object.keys(X.unitsOf(q));
      var sel = '<select class="unit">' + units.map(function (u) { return '<option' + (u === (units.indexOf(s.unit) >= 0 ? s.unit : q.u) ? ' selected' : '') + '>' + u + '</option>'; }).join('') + '</select>';
      var inputs = isCom ? ['X', 'Y', 'Z'].map(function (a, i) { return '<label class="ax"><span>' + a + '</span><input inputmode="decimal" data-i="' + i + '" value="' + esc((s.vals || [])[i] || '') + '"></label>'; }).join('') + sel
        : '<input inputmode="decimal" data-i="0" placeholder="' + word + '" value="' + esc((s.vals || [])[0] || '') + '">' + sel;
      var settled = s.ok || s.gave, keyed = q.ck !== 'manual';
      var how = { model: 'Compare with the answer-key model in Onshape.', self: 'No key: check every dimension against the drawing.', video: 'Check your mass against the solution video (the answer is near the end).' };
      var actions = settled ? (nextOpen() >= 0 ? '<button class="btn btn-sm" data-run="next">Next question →</button>' : '<button class="btn btn-sm" data-run="finish">Finish session</button>') : keyed
        ? '<button class="btn btn-sm" data-run="check">Submit answer</button>'
        : '<button class="btn btn-sm btn-ghost" data-run="manual">' + (q.how === 'video' ? 'Matches the video ✓' : q.how === 'model' ? 'Matches answer model ✓' : 'Done, matches drawing ✓') + '</button>';
      $('#run-q').innerHTML = '<div class="item' + (s.ok ? ' ok' : '') + '"><div class="item-head"><div><div class="item-label">' +
        (R.cur + 1) + '. ' + esc(X.qTitle(q)) + '</div><div class="item-sub">' + esc(X.srcLabel(q)) + ' · material ' + esc(q.mat) + ' · ' + X.badge(q) + '</div>' + (q.nt ? '<div class="item-sub"><b>' + esc(q.nt) + '</b></div>' : '') + ((R.rf || {})[q.id] ? '<div class="item-sub">Reviews your miss on ' + R.rf[q.id].map(function (k) { return '<b>' + esc(qName(k)) + '</b>'; }).join(' and ') + (q.mt ? ': same method, new part' : '') + '</div>' : '') + '</div></div>' +
        '<div class="item-row' + (isCom ? ' com' : '') + '">' + inputs + actions + '</div>' +
        '<div class="item-msg ' + (s.msgCls || '') + '">' + (s.msg || '') + '</div>' +
        '<div class="item-foot small muted">' + (keyed ? (q.atol ? 'Type your mass here, not on the part page. Use every decimal Onshape shows.' : 'Type the value as Onshape shows it, any unit.') : how[q.how]) +
        (settled ? '' : ' · <button class="linkbtn small" data-run="gave">I couldn\'t get it</button>' + (keyed ? ' · <button class="linkbtn small" data-run="reveal">Show answer</button>' : '')) +
        (s.a ? ' · <span class="tag tag-self">Claude level ' + s.a + ' (−' + Math.round(X.DED[s.a] * 100) + '%)</span>' : '') +
        (R.timed ? ' · target ' + Math.round((R.tg[q.id] || 0) / 60000) + ' min' : '') + '</div></div>';
      $('#run-flag').classList.toggle('on', !!s.flag);
      $('#run-flag').textContent = s.flag ? '⚑ Marked for review' : '⚑ Mark for review';
      $$('#run-q input').forEach(function (inp) {
        inp.addEventListener('input', function () {
          if (isCom && inp.getAttribute('data-i') === '0') { var n = X.nums(inp.value); if (n.length >= 3) { var ins = $$('#run-q input'); ins[0].value = n[0]; ins[1].value = n[1]; ins[2].value = n[2]; } }
          var u = X.unitFromText(inp.value, M); if (u && units.indexOf(u) >= 0) $('#run-q select').value = u;
          s.vals = $$('#run-q input').map(function (x) { return x.value; }); s.unit = $('#run-q select').value; save();
        });
        inp.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); act(keyed ? 'check' : 'manual'); } });
      });
      $('#run-q select').addEventListener('change', function () { s.unit = this.value; save(); });
    }
    function paint() {
      var st = R.status;
      $('#run-start').hidden = st === 'running' || st === 'done';
      $('#run-start').textContent = st === 'paused' ? 'Resume' : 'Start';
      $('#run-pause').hidden = st !== 'running';
      $('#run-finish').hidden = st === 'done' || st === 'idle';
      $('#run-clock-label').textContent = R.timed ? 'Session time' : 'Session time (untimed: for your stats only)';
      view(); paintNav(); paintQ(); tick();
      if (st === 'done') showResults();
      X.showGuides($('#guides'), st === 'done' ? R.qids : []);
      var n = R.qids.filter(function (q) { return (R.items[q] || {}).ok; }).length;
      $('#timer-msg').textContent = st === 'done' ? 'Finished.' : n + ' of ' + R.qids.length + ' solved';
    }
    function tick() {
      var ms = elapsed();
      $('#clock').textContent = X.fmt(ms);
      var q = cur(), tg = R.tg[q] || 0, qm = qms(q);
      if (R.timed && tg) {
        var frac = qm / tg; $('#bar').style.width = Math.min(100, frac * 100) + '%'; $('#bar').className = frac > 1 ? 'over' : frac > 0.8 ? 'warn' : '';
        $('#pace').textContent = 'This question: ' + X.fmt(qm) + ' of ' + Math.round(tg / 60000) + ' min';
      } else { $('#pace').textContent = 'This question: ' + X.fmt(qm); $('#bar').style.width = '0'; }
      document.title = (R.status === 'running' ? '● ' + X.fmt(ms) + ' · ' : '') + R.title;
    }
    setInterval(function () { if (R.status === 'running') tick(); }, 500);

    function go(i) {
      if (i < 0 || i >= R.qids.length) return;
      flushQ(); R.cur = i; save(); paint();
    }
    function nextOpen() {
      for (var j = 1; j <= R.qids.length; j++) { var k = (R.cur + j) % R.qids.length, s = R.items[R.qids[k]] || {}; if (!s.ok && !s.gave) return k; }
      return -1;
    }
    function act(what) {
      var q = X.q(cur()), s = it(cur());
      if (what === 'start') { if (R.status === 'done') return; R.status = 'running'; R.t0 = Date.now(); R.qt0 = Date.now(); save(); return paint(); }
      if (what === 'peek') {
        if (R.mode === 'ranked' && !confirm('Peek at the drawings without the clock? In a ranked session that makes the whole session practice (no ELO change).')) return;
        R.peek = true; if (R.mode === 'ranked') R.peeked = true; save(); return paint();
      }
      if (what === 'pause') { flushQ(); R.acc = elapsed(); R.status = 'paused'; R.t0 = null; R.qt0 = null; save(); return paint(); }
      if (what === 'prev') return go(R.cur - 1);
      if (what === 'next') { var kn = nextOpen(); return go(kn >= 0 ? kn : Math.min(R.cur + 1, R.qids.length - 1)); }
      if (what === 'skip') { if (!s.ok && !s.gave) s.skip = true; save(); var k = nextOpen(); return go(k >= 0 && k !== R.cur ? k : Math.min(R.cur + 1, R.qids.length - 1)); }
      if (what === 'flag') { s.flag = !s.flag; save(); paintNav(); return paintQ(); }
      if (what === 'save') { flushQ(); if (R.status === 'running') { R.acc = elapsed(); R.status = 'paused'; R.t0 = null; R.qt0 = null; } save(); location.href = 'index.html'; return; }
      if (what === 'finish') return finish();
      if (s.ok || s.gave) return;
      if (R.status !== 'running') { s.msg = 'Press <b>Start</b> (or Resume) first. Answers only count while the clock runs.'; s.msgCls = 'info'; return paintQ(); }
      if (what === 'reveal') {
        if (!confirm('Show the answer? ' + (R.mode === 'ranked' ? 'This question will score zero for ELO.' : 'It will be marked as assisted.'))) return;
        s.rv = true; s.msg = 'Answer: <b>' + X.keyText(q) + '</b>'; s.msgCls = 'reveal'; save(); return paintQ();
      }
      if (what === 'gave') {
        if (!confirm('Mark this question as not solved? It goes to your Review Lab.')) return;
        s.gave = true; s.msg = 'Marked as not solved.'; s.msgCls = 'bad'; save();
        X.logError({ q: q.id, ans: (s.vals || []).join(', ') + ' ' + (s.unit || ''), correct: X.keyText(q), msg: 'Gave up', type: 'gave', a: s.a || 0, ms: qms(q.id), src: 'run' });
        var k1 = nextOpen(); if (k1 >= 0) go(k1); else paint(); return;
      }
      if (what === 'manual') {
        s.tries++; s.ok = true; s.at = elapsed(); s.msg = '✓ Marked done.'; s.msgCls = 'good'; save();
        var k2 = nextOpen(); if (k2 >= 0) go(k2); else { paint(); if (confirm('Every question is settled. Finish the session?')) finish(); } return;
      }
      if (what === 'check') {
        var raw = $$('#run-q input').map(function (x) { return x.value.trim(); }), unit = $('#run-q select').value;
        s.vals = raw; s.unit = unit;
        var res = X.check(q, raw, unit, tolBase);
        if (res.empty) { s.msg = res.html; s.msgCls = 'bad'; return paintQ(); }
        s.tries++;
        if (res.ok) {
          s.ok = true; s.at = elapsed(); s.msg = res.html + (s.tries > 1 ? ' (' + s.tries + ' tries)' : ''); s.msgCls = 'good'; save();
          var k3 = nextOpen(); paint(); if (k3 < 0 && confirm('Every question is settled. Finish the session?')) finish();
        } else {
          s.msg = res.html; s.msgCls = 'bad'; save(); paintNav(); paintQ();
          X.logError({ q: q.id, ans: raw.join(', ') + ' ' + unit, correct: X.keyText(q), msg: res.html.replace(/<[^>]+>/g, ''), type: res.type, a: s.a || 0, ms: qms(q.id), src: 'run' });
        }
      }
    }
    function finish() {
      if (R.status === 'done') return;
      var open = R.qids.filter(function (q) { var s = R.items[q] || {}; return !s.ok && !s.gave; }).length;
      if (open && !confirm('Finish now? ' + open + ' unsettled question' + (open > 1 ? 's' : '') + ' will count as not solved' + (R.mode === 'ranked' ? ' for your ELO' : '') + '.')) return;
      flushQ(); R.acc = elapsed(); R.status = 'done'; R.t0 = null; R.qt0 = null;
      var before = X.elo().r;
      R.qids.forEach(function (qid) {
        var s = R.items[qid] || {};
        X.record({ q: qid, m: R.mode, ok: !!s.ok, ms: s.ms || 0, tg: R.timed ? R.tg[qid] : null, tries: s.tries || 0, a: s.a || 0, rv: !!s.rv, sk: !s.ok, gave: !!s.gave,
          flag: !!s.flag, src: R.src === 'review' ? 'review' : 'run', rf: (R.rf || {})[qid], sess: R.id, nr: R.peeked ? 'drawings seen before the clock ran (peek)' : undefined });
      });
      R.eloDelta = X.elo().r - before; R.finished = Date.now(); save(); paint();
    }
    function showResults() {
      var box = $('#run-results'); box.hidden = false;
      var st = X.elo(), evs = st.events.filter(function (e) { return e.sess === R.id; });
      var credit = 0, tiers = {}, cats = {};
      var rows = R.qids.map(function (qid) {
        var q = X.q(qid), s = R.items[qid] || {}, ev = evs.filter(function (e) { return e.q === qid; })[0] || {};
        var c = s.ok && !s.rv ? Math.max(0.4, 1 - 0.15 * Math.max(0, (s.tries || 1) - 1)) * (1 - X.DED[s.a || 0]) : 0; credit += c;
        var t = X.tier(q); tiers[t] = tiers[t] || [0, 0]; tiers[t][1]++; if (s.ok) tiers[t][0]++;
        X.cats(q).forEach(function (k) { cats[k] = cats[k] || [0, 0]; cats[k][1]++; if (s.ok) cats[k][0]++; });
        return '<tr><td>' + esc(q.n) + '</td><td>' + (s.ok ? '✓' : s.gave ? '✗' : 'skipped') + '</td><td>' + X.fmt(s.ms || 0) + (R.timed ? ' / ' + Math.round(R.tg[qid] / 60000) + 'm' : '') + '</td><td>' + (s.tries || 0) + '</td><td>' +
          (s.a ? 'L' + s.a + ' −' + Math.round(X.DED[s.a] * 100) + '%' : '—') + (s.rv ? ' · answer shown' : '') + '</td><td>' + (ev.rated ? '<span class="elo-d ' + (ev.dR >= 0 ? 'up' : 'down') + '">' + sign(ev.dR) + '</span>' : '<span class="muted small" title="' + esc(ev.why || '') + '">' + (R.mode === 'ranked' ? 'not rated' : '—') + '</span>') + '</td></tr>';
      });
      var n = R.qids.length, ok = R.qids.filter(function (q) { return (R.items[q] || {}).ok; }).length;
      var flagged = R.qids.filter(function (q) { return (R.items[q] || {}).flag; });
      var misses = R.qids.filter(function (q) { return !(R.items[q] || {}).ok; });
      box.innerHTML = '<h2>Results</h2><div class="stats mini"><div><b>' + Math.round(credit / n * 100) + '%</b><span>score (partial credit)</span></div><div><b>' + ok + '/' + n + '</b><span>accuracy</span></div>' +
        '<div><b>' + X.fmt(R.acc) + '</b><span>total time</span></div><div><b>' + (R.mode === 'ranked' ? '<span class="elo-d ' + (R.eloDelta >= 0 ? 'up' : 'down') + '">' + sign(R.eloDelta || 0) + '</span>' : '—') + '</b><span>' + (R.mode === 'ranked' ? 'ELO change' : 'practice: no ELO') + '</span></div></div>' +
        '<div class="table-wrap"><table class="mini"><thead><tr><th>Question</th><th></th><th>Time</th><th>Tries</th><th>Assistance</th><th>ELO</th></tr></thead><tbody>' + rows.join('') + '</tbody></table></div>' +
        '<div class="two small"><div><b>By difficulty</b><br>' + Object.keys(tiers).map(function (t) { return t + ': ' + tiers[t][0] + '/' + tiers[t][1]; }).join(' · ') + '</div><div><b>By category</b><br>' +
        Object.keys(cats).map(function (t) { return t + ': ' + cats[t][0] + '/' + cats[t][1]; }).join(' · ') + '</div></div>' +
        (flagged.length ? '<p class="small">⚑ ' + flagged.length + ' marked question' + (flagged.length > 1 ? 's were' : ' was') + ' added to your <a href="review.html">Review Lab</a>.</p>' : '') +
        '<div class="row-btns">' + (misses.length ? '<button class="pill pill-lav" data-start="' + misses.join(' ') + '" data-title="Retry: ' + esc(R.title) + '">Practice the misses</button>' : '') +
        '<a class="pill pill-ghost" href="practice.html">New session</a><a class="pill pill-ghost" href="index.html">Dashboard</a></div>';
    }
    document.addEventListener('click', function (e) {
      var b = e.target.closest('[data-run]'); if (b) { act(b.getAttribute('data-run')); return; }
      b = e.target.closest('[data-go]'); if (b) go(+b.getAttribute('data-go'));
    });
    document.addEventListener('keydown', function (e) { if (e.altKey && (e.key === 'p' || e.key === 'P')) { e.preventDefault(); act(R.status === 'running' ? 'pause' : 'start'); } });
    paint();
  }

  /* =====================================================================  review lab */
  function initReview() {
    var el = $('#review'), alt = {};
    function chips(ms) { return ms.map(function (k) { return '<span class="chip">' + esc(X.method(k).n) + '</span>'; }).join(' '); }
    function card(p) {
      var q = X.q(p.q), errs = X.errors(), head = '';
      var missed = p.d.map(function (d) {
        var o = X.q(d.q), last = errs.filter(function (e) { return e.q === d.q; }).slice(-1)[0];
        return '<div class="rv-miss"><div class="small"><b>' + esc(X.qTitle(o)) + '</b> <span class="muted">· ' + esc(d.why) + (d.st ? ' · 1 new part right so far' : '') + '</span></div>' +
          (last ? '<div class="rv-last small"><span>Your answer: <b>' + esc(last.ans) + '</b></span><span>Correct: <b>' + esc(last.correct) + '</b></span><span>' + esc(last.msg) + '</span></div>' : '') +
          '<div class="row-btns">' + (p.rf ? '<button class="linkbtn small" data-start="' + o.id + '" data-src="review">Redo this same one instead</button>' : '') +
          '<button class="linkbtn small" data-act="tutor" data-q="' + o.id + '">Ask Claude to explain</button><button class="linkbtn small" data-und="' + o.id + '">Mark understood</button></div></div>';
      }).join('');
      if (p.rf) {
        var tip = X.method(p.m.same[0]);
        head = '<div class="rv-top"><span class="hand kicker">Model this instead</span><br><b>' + esc(X.qTitle(q)) + '</b> ' + X.badge(q) + '<span class="muted small"> · ~' + Math.round(q.ex * X.paceMult()) + ' min' + (p.m.seen ? ' · you did this one a while ago' : ' · new to you') + '</span></div>' +
          '<p class="small">' + (p.m.close ? '<b>Built the same way:</b> ' : '<b>Looser match, but it also uses:</b> ') + chips(p.m.same) + '<br>' + esc(tip.tip) + '</p>' +
          '<div class="row-btns"><button class="pill pill-lav sm"' + X.reviewAttrs([p]) + '>Start this part</button>' + (p.more ? '<button class="pill pill-ghost sm" data-alt="' + p.d[0].q + '">Show a different part</button>' : '') + '</div>';
      } else {
        head = '<div class="rv-top"><b>' + esc(X.qTitle(q)) + '</b> ' + X.badge(q) + '</div><p class="small">' +
          (q.ck === 'com' ? 'A different assembly can\'t fix this one. Open your old document, check each mate and material against the drawing, and correct what was wrong. No need to model the parts again.'
            : 'No similar part is free right now without spoiling a calendar day, so this one comes back itself.') + '</p>' +
          '<div class="row-btns"><button class="pill pill-lav sm" data-start="' + q.id + '" data-src="review">' + (q.ck === 'com' ? 'Fix and re-check' : 'Reattempt') + '</button></div>';
      }
      return '<div class="rv-card">' + head + '<div class="rv-from"><p class="small muted">' + (p.rf ? (p.d.length > 1 ? 'One part that reviews ' + p.d.length + ' misses' : 'Reviews this miss') + '. Look at what went wrong before you start:' : 'What happened:') + '</p>' + missed + '</div></div>';
    }
    function render() {
      var sr = X.sr(), due = X.srDue(), now = Date.now(), plan = X.reviewPlan(due, alt);
      var up = Object.keys(sr).filter(function (k) { return !sr[k].done && sr[k].due > now && X.q(k); }).sort(function (a, b) { return sr[a].due - sr[b].due; });
      var grads = Object.keys(sr).filter(function (k) { return sr[k].done; });
      var out = '<section class="card"><div class="review-head"><h2>Due now <span class="muted">(' + due.length + ')</span></h2>' +
        (plan.length > 1 ? '<button class="pill pill-lav"' + X.reviewAttrs(plan) + ' data-title="Review Lab · ' + due.length + ' due">Review all due →</button>' : '') + '</div>';
      out += plan.length ? plan.map(card).join('') : '<p class="muted">Nothing due. Misses, skips, slow parts and anything Claude helped with will show up here 1 day later.</p>';
      out += '</section><div class="two"><section class="card"><h2>Coming up</h2>' + (up.length ? '<table class="mini"><tbody>' + up.slice(0, 30).map(function (k) {
        var p = X.reviewPlan([Object.assign({ q: k }, sr[k])])[0];
        return '<tr><td>' + esc(qName(k)) + '</td><td class="muted">' + dateStr(sr[k].due) + '</td><td class="small muted">' + (sr[k].st ? '1 right so far' : '') + '</td><td><button class="linkbtn small"' + X.reviewAttrs([p]) + '>now</button></td></tr>'; }).join('') + '</tbody></table>' : '<p class="muted">Nothing scheduled.</p>') +
        '</section><section class="card"><h2>Understood <span class="muted">(' + grads.length + ')</span></h2>' + (grads.length ? '<ul class="plain small">' + grads.slice(-20).map(function (k) { return '<li>✓ ' + esc(qName(k)) + '</li>'; }).join('') + '</ul>' : '<p class="muted">A miss lands here after you get two new parts of the same kind right, or when you mark it understood.</p>') + '</section></div>';
      el.innerHTML = out;
    }
    render();
    el.addEventListener('click', function (e) {
      var b = e.target.closest('[data-und]'); if (b) { X.srUnderstood(b.getAttribute('data-und')); location.reload(); return; }
      b = e.target.closest('[data-alt]'); if (b) { var k = b.getAttribute('data-alt'); alt[k] = (alt[k] || 0) + 1; render(); }
    });
  }

  /* =====================================================================  notebook */
  function initNotebook() {
    var el = $('#notebook');
    var errs = X.errors().slice().reverse(), types = {};
    errs.forEach(function (e) { types[e.type || 'other'] = (types[e.type || 'other'] || 0) + 1; });
    el.innerHTML = '<section class="card"><h2>Error log <span class="muted">(' + errs.length + ')</span></h2>' +
      (errs.length ? '<p class="small">' + Object.keys(types).map(function (t) { return '<span class="chip">' + esc(X.ERR_LABEL[t] || t) + ' · ' + types[t] + '</span>'; }).join(' ') + '</p>' +
        '<div class="table-wrap"><table class="lib"><thead><tr><th>Date</th><th>Question</th><th>Your answer</th><th>Correct</th><th>Explanation</th><th>Difficulty</th><th>Time</th><th>Help</th><th>Earlier misses</th><th></th></tr></thead><tbody>' +
        errs.map(function (e) {
          var q = X.q(e.q); if (!q) return '';
          return '<tr><td class="nowrap small">' + dateStr(e.t) + '</td><td>' + esc(X.qTitle(q)) + '</td><td class="small">' + esc(e.ans) + '</td><td class="small">' + esc(e.correct) + '</td><td class="small">' + esc(e.msg) + '</td><td>' + X.badge(q) +
            '</td><td class="small">' + X.fmt(e.ms || 0) + '</td><td class="small">' + (e.a ? 'L' + e.a : '—') + '</td><td class="small">' + (e.prev || 0) + '</td><td class="nowrap"><button class="pill pill-ghost sm" data-start="' + q.id + '">Retry</button></td></tr>';
        }).join('') + '</tbody></table></div>' : '<p class="muted">No mistakes logged yet. Wrong checks in any session land here.</p>') + '</section>';
  }

  /* =====================================================================  analytics */
  /* Where a block sits in today's calendar. Attempts store the day they were made on, but a re-plan can move a test. */
  function blockSpot(id) {
    for (var i = 0; i < X.days.length; i++) for (var j = 0; j < X.days[i].blocks.length; j++) {
      var d = X.days[i], b = d.blocks[j]; if (b.id === id) return { day: d.n, href: 'days/' + d.slug + '/' + b.file };
    }
    return { day: null, href: null };
  }
  /* Every tournament run, from each block's saved attempts (all history: runs are few and each one matters). */
  function tournRuns() {
    var out = [];
    for (var i = 0; i < localStorage.length; i++) {
      var k = localStorage.key(i); if (k.indexOf('ecad:s:') !== 0) continue;
      try { (JSON.parse(localStorage.getItem(k)).attempts || []).forEach(function (a) { if (a.tourn) out.push({ t: Date.parse(a.end), ms: a.ms, T: Object.assign({}, a.tourn, blockSpot(k.slice(7))) }); }); } catch (e) {}
    }
    return out.sort(function (a, b) { return a.t - b.t; });
  }
  function tournCard() {
    var runs = tournRuns();
    if (!runs.length) return '<section class="card"><h2>🏁 Tournament runs</h2><p class="muted small">None yet. On any full test, press <b>Tournament run</b>: one sitting on the event\'s clock scaled for one person (50 min for a team ≈ 85 min solo) with no pausing, no answer checking and no hints, then a score sheet using the official Engineering CAD formulas. Do one every few days, more often in the last two weeks.</p></section>';
    var pcts = runs.map(function (r) { return r.T.pct; }), avg = Math.round(pcts.reduce(function (a, b) { return a + b; }, 0) / pcts.length);
    var last5 = pcts.slice(-5), avg5 = Math.round(last5.reduce(function (a, b) { return a + b; }, 0) / last5.length);
    return '<section class="card"><h2>🏁 Tournament runs</h2><div class="stats mini"><div><b>' + runs.length + '</b><span>runs</span></div><div><b>' + avg + '%</b><span>average score</span></div>' +
      '<div><b>' + Math.max.apply(null, pcts) + '%</b><span>best score</span></div><div><b>' + avg5 + '%</b><span>last ' + last5.length + ' runs</span></div></div>' +
      '<table class="mini"><thead><tr><th>When</th><th>Test</th><th>Score</th><th>Time</th></tr></thead><tbody>' + runs.slice(-12).reverse().map(function (r) {
        var d = new Date(r.t);
        return '<tr><td class="small">' + d.toLocaleDateString(undefined, { month: 'short', day: 'numeric' }) + '</td><td>' + (r.T.href ? '<a href="' + UP + esc(r.T.href) + '">Day ' + r.T.day + ' · ' + esc(r.T.title) + '</a>' : esc(r.T.title)) + '</td>' +
          '<td><span class="tourn-score" style="width:' + Math.round(r.T.pct * 0.6) + 'px"></span><b>' + r.T.pct + '%</b> <span class="muted small">' + (Math.round(r.T.pts * 10) / 10) + ' of ' + r.T.max + '</span></td>' +
          '<td class="small">' + X.mins(r.ms) + (r.T.auto ? ' (time ran out)' : '') + '</td></tr>';
      }).join('') + '</tbody></table></section>';
  }
  /* Every finished attempt of a test or block, newest first. Older attempts (saved before the per-item log
     existed) are rebuilt from the answer events they left behind. */
  function testLog(since) {
    var out = [], evs = null;
    for (var i = 0; i < localStorage.length; i++) {
      var k = localStorage.key(i); if (k.indexOf('ecad:s:') !== 0) continue;
      var id = k.slice(7), st; try { st = JSON.parse(localStorage.getItem(k)); } catch (e) { continue; }
      (st && st.attempts || []).forEach(function (a) {
        var t = Date.parse(a.end); if (!(t >= since)) return;
        var L = a.log;
        if (!L) {
          evs = evs || X.events();
          var mine = evs.filter(function (e) { return e.sess === id && Math.abs(e.t - t) < 120000; });
          var q0 = mine.length && X.q(mine[0].q), T0 = q0 && q0.tid && X.test(q0.tid);
          L = { title: a.tourn ? a.tourn.title : T0 ? T0.n : q0 ? q0.n : id, day: a.tourn ? a.tourn.day : q0 && q0.at ? q0.at[0] : null,
            href: a.tourn ? a.tourn.href : q0 && q0.at ? q0.at[1] : null,
            items: mine.map(function (e) { var q = X.q(e.q); return { l: q ? q.n : e.q, ok: !!e.ok, tr: Math.max(0, (e.tries || 0) - (e.ok ? 1 : 0)), rv: !!e.rv, a: e.a || 0, self: q ? q.ck === 'manual' : false, pts: null }; }) };
          if (a.tourn) L.items.forEach(function (x, j) { var sc = a.tourn.scores && a.tourn.scores[Object.keys(a.tourn.scores)[j]]; if (sc && sc.pts != null) x.pts = Math.round(sc.pts * 10) / 10; });
        }
        L = Object.assign({}, L, blockSpot(id));
        var keyed = L.items.filter(function (x) { return !x.self; }), first = keyed.filter(function (x) { return x.ok && !x.tr && !x.rv && (x.a || 0) < 2; });
        out.push({ t: t, ms: a.ms, a: a, L: L, n: L.items.length, solved: L.items.filter(function (x) { return x.ok; }).length,
          keyed: keyed.length, first: first.length, wrong: keyed.reduce(function (s, x) { return s + (x.tr || 0); }, 0),
          acc: a.tourn ? (a.tourn.max ? a.tourn.pts / a.tourn.max : null) : keyed.length ? first.length / keyed.length : null });
      });
    }
    return out.sort(function (a, b) { return b.t - a.t; });
  }
  function testLogCard(since) {
    var rows = testLog(since);
    var head = '<section class="card" id="test-log"><h2>📋 Accuracy log</h2>';
    if (!rows.length) return head + '<p class="muted small">No finished tests in this range. Each test or block you finish (every item correct, or <b>Finish</b>/turn in) is listed here with its accuracy.</p></section>';
    var withAcc = rows.filter(function (r) { return r.acc != null; });
    var avg = withAcc.length ? withAcc.reduce(function (s, r) { return s + r.acc; }, 0) / withAcc.length : null;
    var last5 = withAcc.slice(0, 5), avg5 = last5.length ? last5.reduce(function (s, r) { return s + r.acc; }, 0) / last5.length : null;
    return head + '<div class="stats mini"><div><b>' + rows.length + '</b><span>finished attempts</span></div><div><b>' + pct(avg) + '</b><span>average accuracy</span></div>' +
      '<div><b>' + pct(avg5) + '</b><span>last ' + last5.length + '</span></div><div><b>' + rows.reduce(function (s, r) { return s + r.wrong; }, 0) + '</b><span>wrong checks</span></div></div>' +
      '<table class="mini tlog"><thead><tr><th>When</th><th>Test</th><th>Accuracy</th><th>Solved</th><th>Time</th></tr></thead><tbody>' + rows.map(function (r) {
        var L = r.L, tr = !!r.a.tourn, help = L.items.some(function (x) { return x.rv || (x.a || 0) >= 2; });
        var name = (L.day ? 'Day ' + L.day + ' · ' : '') + esc(L.title || 'Session');
        var det = '<ul class="plain small tlog-items">' + L.items.map(function (x) {
          var st = tr ? (x.pts != null ? x.pts + ' / 100' : x.self ? 'self-check' : 'no answer')
            : x.ok ? (x.self ? '✓ marked done' : x.tr ? '✓ after ' + x.tr + ' wrong check' + (x.tr > 1 ? 's' : '') : '✓ first try') : (x.self ? '— not marked' : '✗ not solved' + (x.tr ? ' (' + x.tr + ' wrong)' : ''));
          return '<li><span class="' + (x.ok ? 'good' : 'muted') + '">' + st + '</span> · ' + esc(x.l) + (x.rv ? ' <span class="tag tag-self">answer shown</span>' : '') + ((x.a || 0) >= 1 ? ' <span class="tag tag-self">Claude L' + x.a + '</span>' : '') + '</li>';
        }).join('') + '</ul>';
        return '<tr><td class="small">' + dateStr(r.t) + '</td><td><details><summary>' + (L.href ? '<a href="' + UP + esc(L.href) + '">' + name + '</a>' : name) +
          (tr ? ' <span class="tag">🏁 tournament</span>' : '') + (help ? ' <span class="tag tag-self">assisted</span>' : '') + '</summary>' + det + '</details></td>' +
          '<td><b>' + pct(r.acc) + '</b> <span class="muted small">' + (tr ? 'score' : r.keyed ? r.first + ' of ' + r.keyed + ' first try' : 'no numeric key') + '</span></td>' +
          '<td class="small">' + r.solved + ' / ' + r.n + '</td><td class="small">' + X.mins(r.ms) + '</td></tr>';
      }).join('') + '</tbody></table><p class="muted small">Accuracy = keyed answers right on the first check, without Show answer or detailed Claude help. Tournament runs show the official score. Open a test to see each part.</p></section>';
  }
  function initAnalytics() {
    var el = $('#analytics'), range = 30;
    function render() {
      var since = range ? Date.now() - range * 86400000 : 0, st = X.elo();
      var evs = X.events().filter(function (e) { return e.t >= since; });
      var stats = X.stats(since), streak = X.streak();
      var assisted = evs.filter(function (e) { return e.a > 0; }), indep = evs.filter(function (e) { return !(e.a > 0); });
      var html = '<div class="segs" id="rng">' + [[7, 'Last 7 days'], [30, 'Last 30 days'], [90, 'Last 90 days'], [0, 'All history']].map(function (r) { return '<button data-r="' + r[0] + '" class="' + (r[0] === range ? 'on' : '') + '">' + r[1] + '</button>'; }).join('') + '</div>';
      html += '<section class="stats wide"><div><b>' + Math.round(st.r) + '</b><span>ELO now · ' + X.rank(st.r) + '</span></div><div><b>' + stats.solved + '</b><span>questions solved</span></div><div><b>' + hrs(stats.ms) + '</b><span>practice time</span></div>' +
        '<div><b>' + pct(stats.acc) + '</b><span>accuracy</span></div><div><b>' + (stats.avgMs ? X.mins(stats.avgMs) : '—') + '</b><span>avg time per solved question</span></div><div><b>' + streak.days + '</b><span>study days (best streak ' + streak.best + ')</span></div></section>';
      html += '<div class="two"><section class="card"><h2>ELO over time</h2><div id="ch-elo"></div></section><section class="card"><h2>Category ratings</h2><div id="ch-cat"></div></section></div>';
      html += '<div class="two"><section class="card"><h2>Accuracy by difficulty</h2><div id="ch-tier"></div><p class="muted small">Blueprint benchmarks for a strong student: Beginner 98%, Intermediate 91%, Advanced 78%, Expert 55%, Godly 30%.</p></section>' +
        '<section class="card"><h2>Time efficiency</h2><div id="ch-eff"></div><p class="muted small">Average time on solved questions as a share of the target. Under 100% means faster than target.</p></section></div>';
      html += '<div class="two"><section class="card"><h2>Study consistency</h2><div id="ch-days"></div></section><section class="card"><h2>Accuracy over time</h2><div id="ch-acc"></div></section></div>';
      html += '<div class="two"><section class="card"><h2>Assistance</h2><div id="ch-assist"></div></section><section class="card"><h2>Mistake patterns</h2><div id="ch-err"></div></section></div>';
      html += testLogCard(since);
      html += tournCard();
      html += '<section class="card"><h2>Weakness report</h2><div id="weak"></div></section>';
      el.innerHTML = html;
      var hist = st.hist.filter(function (h) { return h[0] >= since; }), prior = st.hist.length - hist.length;
      var startR = prior > 0 ? st.hist[prior - 1][1] : X.START_R;
      if (hist.length) hist.unshift([prior > 0 && since ? since : hist[0][0] - 3600000, startR]);
      else if (st.hist.length) hist = [[since, st.r], [Date.now(), st.r]];
      lineChart($('#ch-elo'), hist, { label: 'ELO over time', refs: [X.settings().targetElo], refLabels: ['target'], empty: 'Finish a ranked block or session to start your rating chart.' });
      $('#ch-cat').innerHTML = bars(X.CATS.map(function (c) { var k = st.cats[c]; return { label: c, value: k.r, text: Math.round(k.r) + ' · ' + X.rank(k.r) + ' (' + k.n + ')' }; }), { min: 400, max: Math.max(1600, Math.max.apply(null, X.CATS.map(function (c) { return st.cats[c].r; })) + 50) });
      var byT = {};
      X.TIERS.forEach(function (t) { byT[t[0]] = [0, 0, 0, 0]; });
      evs.forEach(function (e) { var q = X.q(e.q); if (!q) return; var t = byT[X.tier(q)]; t[1]++; if (e.ok) { t[0]++; if (e.tg) { t[2] += e.ms / e.tg; t[3]++; } } });
      $('#ch-tier').innerHTML = bars(X.TIERS.map(function (t) { var v = byT[t[0]]; return { label: t[0], value: v[1] ? v[0] / v[1] : 0, text: v[1] ? pct(v[0] / v[1]) + ' of ' + v[1] : 'no attempts' }; }), { max: 1 });
      $('#ch-eff').innerHTML = bars(X.TIERS.map(function (t) { var v = byT[t[0]]; return { label: t[0], value: v[3] ? v[2] / v[3] : 0, text: v[3] ? Math.round(v[2] / v[3] * 100) + '%' : '—' }; }), { max: 2, ref: 1 });
      var days = [], dset = {}, n = range || Math.max(14, Math.ceil((Date.now() - (X.events()[0] || { t: Date.now() }).t) / 86400000) + 1);
      n = Math.min(n, 120);
      X.events().forEach(function (e) { var d = X.today(new Date(e.t)); dset[d] = dset[d] || { ms: 0, n: 0, ok: 0 }; dset[d].ms += e.ms || 0; dset[d].n++; if (e.ok) dset[d].ok++; });
      for (var i = n - 1; i >= 0; i--) { var dd = new Date(); dd.setDate(dd.getDate() - i); var k = X.today(dd); days.push([k, dset[k] || { ms: 0, n: 0, ok: 0 }]); }
      var maxMs = Math.max.apply(null, days.map(function (d) { return d[1].ms; }).concat([3600000]));
      $('#ch-days').innerHTML = '<div class="colbars">' + days.map(function (d) {
        return '<span class="cb" title="' + d[0] + ': ' + hrs(d[1].ms) + ', ' + d[1].n + ' answers"><i style="height:' + (d[1].ms / maxMs * 100) + '%"></i></span>'; }).join('') + '</div>' +
        '<div class="small muted cb-axis"><span>' + dateStr(days[0][0] + 'T12:00') + '</span><span>hours modeled per day</span><span>today</span></div>';
      var weeks = {};
      evs.forEach(function (e) { var d = new Date(e.t); d.setDate(d.getDate() - d.getDay()); var k = X.today(d); weeks[k] = weeks[k] || [0, 0]; weeks[k][1]++; if (e.ok) weeks[k][0]++; });
      var wk = Object.keys(weeks).sort();
      $('#ch-acc').innerHTML = wk.length ? bars(wk.map(function (k) { return { label: 'Week of ' + dateStr(k + 'T12:00'), value: weeks[k][0] / weeks[k][1], text: pct(weeks[k][0] / weeks[k][1]) + ' of ' + weeks[k][1] }; }), { max: 1 }) : '<p class="muted small">No answers yet.</p>';
      var acc = function (a) { return a.length ? pct(a.filter(function (e) { return e.ok; }).length / a.length) : '—'; };
      var hint = evs.filter(function (e) { return e.a === 1 || e.a === 2; }), det = evs.filter(function (e) { return e.a >= 3; });
      $('#ch-assist').innerHTML = bars([{ label: 'Independent', value: indep.filter(function (e) { return e.ok; }).length, text: indep.filter(function (e) { return e.ok; }).length + ' solved' },
        { label: 'With hints (L1–2)', value: hint.filter(function (e) { return e.ok; }).length, text: hint.filter(function (e) { return e.ok; }).length + ' solved' },
        { label: 'Detailed help (L3–4)', value: det.filter(function (e) { return e.ok; }).length, text: det.filter(function (e) { return e.ok; }).length + ' solved' }]) +
        '<p class="small">Accuracy without assistance <b>' + acc(indep) + '</b> · with assistance <b>' + acc(assisted) + '</b></p>' + aiCost();
      var errs = X.errors().filter(function (e) { return e.t >= since; }), types = {};
      errs.forEach(function (e) { types[e.type || 'other'] = (types[e.type || 'other'] || 0) + 1; });
      var tk = Object.keys(types).sort(function (a, b) { return types[b] - types[a]; });
      $('#ch-err').innerHTML = tk.length ? bars(tk.map(function (t) { return { label: X.ERR_LABEL[t] || t, value: types[t], text: String(types[t]) }; })) : '<p class="muted small">No mistakes logged in this range.</p>';
      var weak = X.weakest(), wcat = st.cats[weak], skills = {};
      errs.forEach(function (e) { var q = X.q(e.q); if (q) q.sk.forEach(function (s) { skills[s] = (skills[s] || 0) + 1; }); });
      var topSk = Object.keys(skills).sort(function (a, b) { return skills[b] - skills[a]; }).slice(0, 4);
      var recs = X.pick(X.all.filter(function (q) { return X.cats(q).indexOf(weak) >= 0 && !X.done()[q.id]; }), 4);
      var lessonFor = { 'Part Modeling': 'pm1', 'Sketching': 'sk1', 'Assemblies': 'as1', 'Mass Properties': 'an1', 'Technical Drawings': 'dr1', 'Advanced Features': 'ad1' };
      $('#weak').innerHTML = '<p>Weakest category: <b>' + weak + '</b> (' + Math.round(wcat.r) + ', ' + wcat.n + ' rated).' + (topSk.length ? ' Skills behind most of your mistakes: <b>' + topSk.map(esc).join(', ') + '</b>.' : '') +
        (tk.length ? ' Most common mistake: <b>' + esc(X.ERR_LABEL[tk[0]] || tk[0]) + '</b>.' : '') + '</p><div class="two"><div><h3>Do these next</h3><ul class="plain">' + recs.map(function (q) { return qRowMini(q); }).join('') +
        '</ul></div><div><h3>Read this</h3><p><a href="academy.html#' + lessonFor[weak] + '">CAD Academy lesson for ' + weak + ' →</a></p><button class="pill pill-ghost sm" data-act="tutor" data-tutor-topic="My weakest area is ' + esc(weak) + (topSk.length ? '; most mistakes in ' + esc(topSk.join(', ')) : '') + '. What should I practice?">Ask Claude for a plan</button></div></div>';
    }
    function aiCost() {
      var c = X.get('ecad-ai', null);
      return c ? '<p class="small muted">Claude tutor use: ' + c.n + ' replies, ' + Math.round((c.in + c.out) / 1000) + 'k tokens, about $' + c.usd.toFixed(2) + ' on your API key.</p>' : '';
    }
    el.addEventListener('click', function (e) { var b = e.target.closest('[data-r]'); if (b) { range = +b.getAttribute('data-r'); render(); } });
    render();
  }

  /* =====================================================================  academy */
  function initAcademy() {
    var Q = window.ECAD_QUIZ || {};
    function paint() {
      var ls = X.lessons();
      $$('[data-ls]').forEach(function (s) { var d = ls[s.getAttribute('data-ls')]; s.textContent = d ? '✓' : '○'; s.className = 'ls-state' + (d ? ' done' : ''); });
      $$('[data-course]').forEach(function (c) {
        var ids = $$('[data-lesson]', c.closest('.course')).map(function (l) { return l.getAttribute('data-lesson'); });
        var n = ids.filter(function (i) { return ls[i]; }).length; c.textContent = n + ' / ' + ids.length;
      });
    }
    $$('.ls-practice').forEach(function (el) {
      var words = el.getAttribute('data-skills').split('|').map(function (w) { return w.toLowerCase(); });
      var qs = X.all.filter(function (q) { var t = (q.n + ' ' + q.sk.join(' ') + ' ' + q.why).toLowerCase(); return words.some(function (w) { return w.charAt(0) === '@' ? q.tid === w.slice(1) : t.indexOf(w) >= 0; }); });
      var pick = X.pick(qs.filter(open_), 4), later = qs.filter(X.upcoming).sort(function (a, b) { return a.at[2] - b.at[2]; })[0];
      el.innerHTML = pick.length ? '<ul class="plain">' + pick.map(function (q) { return qRowMini(q); }).join('') + '</ul>'
        : '<p class="muted small">' + (later ? 'Your first question that practices this is on <a href="' + later.at[1] + '">Day ' + later.at[2] + '</a> of your calendar.' : 'Any part in the library works for this one.') + '</p>';
    });
    $$('.quiz').forEach(function (el) {
      var id = el.getAttribute('data-quiz'), qs = Q[id] || [];
      el.innerHTML = qs.map(function (q, i) {
        return '<div class="qq" data-i="' + i + '"><p><b>' + (i + 1) + '.</b> ' + esc(q.q) + '</p>' + q.o.map(function (o, j) { return '<button class="opt" data-o="' + j + '">' + esc(o) + '</button>'; }).join('') + '<div class="qq-why small"></div></div>';
      }).join('');
      el.addEventListener('click', function (e) {
        var b = e.target.closest('.opt'); if (!b) return;
        var box = b.closest('.qq'), q = qs[+box.getAttribute('data-i')], ok = +b.getAttribute('data-o') === q.a;
        $$('.opt', box).forEach(function (o) { o.classList.remove('right', 'wrong'); });
        b.classList.add(ok ? 'right' : 'wrong'); box.setAttribute('data-ok', ok ? '1' : '0');
        $('.qq-why', box).textContent = (ok ? '✓ ' : '✗ Not quite. ') + q.w;
        if ($$('.qq', el).every(function (x) { return x.getAttribute('data-ok') === '1'; })) {
          var ls = X.lessons(); if (!ls[id]) { ls[id] = Date.now(); X.set('ecad-ls', ls); } paint();
        }
      });
    });
    $$('[data-calc="mass"]').forEach(function (el) {
      el.innerHTML = '<h3>Calculator: mass from volume</h3><div class="item-row"><input id="cm-v" inputmode="decimal" placeholder="volume"><select id="cm-u"><option>mm³</option><option selected>cm³</option><option>in³</option></select>' +
        '<input id="cm-d" inputmode="decimal" value="1.02" title="density g/cm³"><span class="small">g/cm³</span></div><p id="cm-out" class="conv-out"></p>';
      var f = function () { var v = X.nums($('#cm-v').value)[0], d = X.nums($('#cm-d').value)[0], k = { 'mm³': 1e-3, 'cm³': 1, 'in³': 16.387064 }[$('#cm-u').value];
        $('#cm-out').innerHTML = v && d ? '= <b>' + X.sig(v * k * d) + ' g</b> · ' + X.sig(v * k * d / 453.59237) + ' lb' : ''; };
      $$('input,select', el).forEach(function (i) { i.addEventListener('input', f); });
    });
    $$('[data-calc="com"]').forEach(function (el) {
      el.innerHTML = '<h3>Calculator: assembly COM</h3><table class="mini calc-t"><thead><tr><th>mass</th><th>x</th><th>y</th><th>z</th></tr></thead><tbody>' +
        [[2, 0, 0, 0], [1, 3, 0, 0], ['', '', '', '']].map(function (r) { return '<tr>' + r.map(function (v) { return '<td><input inputmode="decimal" value="' + v + '"></td>'; }).join('') + '</tr>'; }).join('') + '</tbody></table><p id="cc-out" class="conv-out"></p>';
      var f = function () {
        var M = 0, s = [0, 0, 0];
        $$('tbody tr', el).forEach(function (tr) { var v = $$('input', tr).map(function (i) { return parseFloat(i.value); }); if (!(v[0] > 0)) return; M += v[0]; for (var k = 0; k < 3; k++) s[k] += v[0] * (v[k + 1] || 0); });
        $('#cc-out').innerHTML = M ? 'COM = (<b>' + s.map(function (x) { return X.sig(x / M); }).join(', ') + '</b>), total mass ' + X.sig(M) : '';
      };
      el.addEventListener('input', f); f();
    });
    paint();
    if (location.hash) { var d = $(location.hash); if (d && d.tagName === 'DETAILS') { d.open = true; d.scrollIntoView(); } }
  }

  /* =====================================================================  settings */
  function paceNote() {
    var p = X.paceInfo();
    return '<p class="muted small">' + (p.n < p.need ? 'Targets follow your pace after ' + p.need + ' finished calendar blocks (' + p.n + ' so far).'
      : 'Your last ' + p.n + ' blocks took ' + Math.round(p.med * 100) + '% of the planned targets, so targets ' + (p.on ? 'are' : 'would be') + ' ×' + p.calc.toFixed(2) + '.') +
      ' Planned targets are a strong modeler\'s solo time × an allowance that tightens every day.</p>';
  }
  function initSettings() {
    var S = X.settings(), el = $('#settings');
    function field(k, label, type, extra) {
      var v = S[k], inp;
      if (type === 'select') inp = '<select data-k="' + k + '">' + extra.map(function (o) { return '<option value="' + o[0] + '"' + (String(o[0]) === String(v) ? ' selected' : '') + '>' + o[1] + '</option>'; }).join('') + '</select>';
      else if (type === 'check') inp = '<input type="checkbox" data-k="' + k + '"' + (v ? ' checked' : '') + '>';
      else inp = '<input type="' + type + '" data-k="' + k + '" value="' + esc(v) + '"' + (extra || '') + '>';
      return '<label class="set-row"><span>' + label + '</span>' + inp + '</label>';
    }
    var tolNow = localStorage.getItem('ecad-tol') || '0.01';
    var acc = X.account();
    el.innerHTML = '<div class="two"><section class="card"><h2>Profile</h2>' +
      (acc ? '<p>' + avatar(acc) + ' <b>' + esc(acc.name) + '</b>' + (acc.team ? ' · ' + esc(acc.team) : '') + '</p>' : '<p>No account yet.</p>') +
      '<p class="small">Competition date: <b>' + (S.compDate ? new Date(S.compDate + 'T12:00').toLocaleDateString(undefined, { weekday: 'short', month: 'long', day: 'numeric', year: 'numeric' }) : 'not set') + '</b> · Target ELO: <b>' + S.targetElo + '</b> (' + X.rank(S.targetElo) + ')</p>' +
      '<p><a class="pill pill-ghost sm" href="account.html">' + (acc ? 'Edit on the Account page' : 'Sign in') + '</a></p>' +
      '<p class="muted small">Your calendar is ' + X.days.length + ' numbered days of about 2–3 hours each. Start any time; the next day opens when you finish the one before. Every setting on this page belongs to the account that is signed in.</p></section>' +
      '<section class="card"><h2>Practice defaults</h2>' + field('mode', 'Default mode', 'select', [['ranked', 'Ranked'], ['practice', 'Practice']]) +
      field('timed', 'Timed by default', 'check') + field('paceAdjust', 'Adjust calendar targets to my pace', 'check') + paceNote() + field('count', 'Default number of questions', 'number', ' min="1" max="40"') +
      '<label class="set-row"><span>Default answer tolerance</span><select id="set-tol">' + [['0.0025', '±0.25% (tournament-tight)'], ['0.005', '±0.5%'], ['0.01', '±1%'], ['0.02', '±2% (learning)']].map(function (o) { return '<option value="' + o[0] + '"' + (o[0] === tolNow ? ' selected' : '') + '>' + o[1] + '</option>'; }).join('') + '</select></label>' + '</section></div>' +
      '<section class="card"><h2>Claude tutor</h2><p class="small">The tutor calls the Anthropic API straight from this browser using <b>your own API key</b>, billed to your Anthropic account. Model: <b>Claude Opus 5.5</b>. Get a key at <a href="https://platform.claude.com" target="_blank" rel="noopener">platform.claude.com</a> → API keys. Paste it here yourself; it\'s saved only in this browser and left out of progress exports.</p>' +
      '<label class="set-row"><span>Anthropic API key</span><span class="keyrow"><input type="password" data-k="apiKey" value="' + esc(S.apiKey) + '" autocomplete="off" placeholder="sk-ant-…"><button class="pill pill-ghost sm" id="showkey">Show</button><button class="pill pill-ghost sm" id="clearkey">Remove</button></span></label>' +
      field('assist', 'Default assistance level', 'select', X.ASSIST.map(function (a, i) { return [i, i + ' · ' + a + ' (−' + Math.round(X.DED[i] * 100) + '% in ranked)']; })) +
      field('detail', 'Explanation detail', 'select', [['brief', 'Brief'], ['normal', 'Normal'], ['detailed', 'Detailed']]) +
      field('style', 'Tutor behavior', 'select', [['coach', 'Coach: asks you questions, makes you think'], ['direct', 'Direct: explains straight away']]) +
      '<p class="muted small">Anyone who can use this browser can use the saved key. Don\'t save it on a shared computer.</p></section>' +
      '<section class="card"><h2>Your data</h2><p class="small">Everything (ratings, sessions, errors, notes) lives in this browser\'s storage' + (acc ? ', under <b>' + esc(acc.name) + '</b>\'s account' : '') + '.</p><div class="row-btns"><button class="pill pill-ghost" data-act="export">Export progress</button><button class="pill pill-ghost" data-act="import">Import progress</button><button class="pill pill-ghost danger" id="wipe">Erase this progress…</button></div></section>';
    el.addEventListener('change', function (e) {
      var t = e.target, k = t.getAttribute('data-k');
      if (t.id === 'set-tol') { localStorage.setItem('ecad-tol', t.value); return; }
      if (!k) return;
      var v = t.type === 'checkbox' ? t.checked : t.type === 'number' ? +t.value : k === 'assist' ? +t.value : t.value;
      X.setSetting(k, v);
    });
    el.addEventListener('click', function (e) {
      if (e.target.id === 'showkey') { var i = $('[data-k="apiKey"]'); i.type = i.type === 'password' ? 'text' : 'password'; e.target.textContent = i.type === 'password' ? 'Show' : 'Hide'; }
      if (e.target.id === 'clearkey') { X.setSetting('apiKey', ''); $('[data-k="apiKey"]').value = ''; }
      if (e.target.id === 'wipe' && confirm('Erase all progress, ratings, notes and settings' + (acc ? ' for ' + acc.name : '') + '? The account itself stays. This cannot be undone; export first if you want a copy.')) {
        X.liveKeys().forEach(function (k) { localStorage.removeItem(k); }); location.reload();
      }
    });
  }
  /* =====================================================================  account */
  function initAccount() {
    var el = $('#account');
    var GOALS = [[1000, 'Advanced (1000): solid at invitationals'], [1200, 'Expert (1200): regional medal'], [1300, 'State medal (1300)'], [1400, 'Master (1400): state champion'], [1600, 'Grandmaster (1600): national level']];
    function form(acc, adding, extra, cls) {
      var S = acc ? X.settings() : { compDate: '', targetElo: 1400 }, c = acc ? acc.color : 'lav';
      return '<form class="acct-form' + (cls ? ' ' + cls : '') + '" autocomplete="' + (cls ? 'on' : 'off') + '">' + (extra || '') +
        '<label class="set-row"><span>Name <b class="req">*</b></span><input name="name" required maxlength="40" value="' + esc(acc ? acc.name : '') + '" placeholder="what the site calls you"></label>' +
        '<label class="set-row"><span>Team or school <span class="muted">(optional)</span></span><input name="team" maxlength="60" value="' + esc(acc ? acc.team : '') + '"></label>' +
        '<label class="set-row"><span>Competition date <span class="muted">(for the countdown)</span></span><input type="date" name="compDate" value="' + esc(S.compDate || '') + '"></label>' +
        '<label class="set-row"><span>Goal</span><select name="targetElo">' + GOALS.map(function (g) { return '<option value="' + g[0] + '"' + (g[0] === +S.targetElo ? ' selected' : '') + '>' + g[1] + '</option>'; }).join('') +
          (GOALS.some(function (g) { return g[0] === +S.targetElo; }) ? '' : '<option value="' + S.targetElo + '" selected>Custom (' + S.targetElo + ')</option>') + '</select></label>' +
        '<div class="set-row"><span>Color</span><span class="swatches">' + Object.keys(COLORS).map(function (k) {
          return '<label class="sw" style="background:' + COLORS[k] + '"><input type="radio" name="color" value="' + k + '"' + (k === c ? ' checked' : '') + ' aria-label="' + k + '"></label>'; }).join('') + '</span></div>' +
        '<p class="form-msg small"></p>' +
        '<div class="row-btns"><button class="pill pill-lav" type="submit">' + (acc ? 'Save changes' : 'Create account') + '</button>' + (adding ? '<button class="pill pill-ghost" type="button" data-acct="cancel">Cancel</button>' : '') + '</div></form>';
    }
    function read(f) {
      var d = new FormData(f), name = String(d.get('name') || '').trim();
      return { name: name, team: String(d.get('team') || '').trim(), compDate: String(d.get('compDate') || ''), targetElo: +d.get('targetElo') || 1400, color: String(d.get('color') || 'lav') };
    }
    function render(adding) {
      var a = X.accounts(), acc = X.account(), live = X.liveKeys().length, sum = X.accountSummary(a.cur);
      var out = '';
      if (!acc || adding) {
        out += '<section class="card"><h2>' + (acc ? 'Add another account' : 'Create your account') + '</h2>' +
          (acc ? '<p class="small">' + esc(acc.name) + '\'s progress is saved and stays with their account. The new account starts fresh at ' + X.START_R + ' ELO on Day 1.</p>'
            : live && (sum.answers || sum.blocks) ? '<p class="small">This browser already has progress (' + sum.blocks + ' calendar block' + (sum.blocks === 1 ? '' : 's') + ', ' + sum.answers + ' recorded answers). It will be kept in your new account.</p>'
            : '<p class="small">It takes ten seconds. You start at ' + X.START_R + ' ELO on Day 1 of the calendar.</p>') +
          form(null, adding) + '</section>';
      }
      if (acc && !adding) {
        var st = X.elo();
        out += '<section class="card acct-card"><div class="acct-head">' + avatar(acc, true) + '<div><h2>' + esc(acc.name) + '</h2><div class="muted small">' + (acc.team ? esc(acc.team) + ' · ' : '') +
          'account created ' + new Date(acc.created).toLocaleDateString(undefined, { month: 'long', day: 'numeric', year: 'numeric' }) + '</div></div></div>' +
          '<div class="stats mini"><div><b>' + Math.round(st.r) + '</b><span>ELO · ' + X.rank(st.r) + '</span></div><div><b>' + sum.blocks + '</b><span>calendar blocks done</span></div>' +
          '<div><b>' + sum.solved + '</b><span>questions solved</span></div><div><b>' + X.streak().best + ' d</b><span>best streak</span></div></div>' +
          '<h3>Edit profile</h3>' + form(acc) + '</section>';
      }
      if (a.list.length) {
        out += '<section class="card"><div class="review-head"><h2>Accounts on this browser</h2>' + (adding ? '' : '<button class="pill pill-ghost" data-acct="add">+ Add another account</button>') + '</div>' +
          '<div class="acct-list">' + a.list.map(function (x) {
            var me = x.id === a.cur, sm = X.accountSummary(x.id);
            return '<div class="acct-row' + (me ? ' cur' : '') + '">' + avatar(x) + '<div class="acct-meta"><b>' + esc(x.name) + '</b><span class="muted small">' + (x.team ? esc(x.team) + ' · ' : '') + sm.blocks + ' blocks · ' + sm.solved + ' solved</span></div>' +
              (me ? '<span class="tag tag-key">signed in</span>' : '<button class="pill pill-lav sm" data-acct="switch" data-id="' + x.id + '">Switch to ' + esc(x.name) + '</button>') +
              '<button class="linkbtn small danger-link" data-acct="delete" data-id="' + x.id + '">Delete</button></div>';
          }).join('') + '</div></section>';
      }
      out += '<section class="card"><h2>How accounts work here</h2><ul class="tri small">' +
        '<li><b>Stored in this browser only.</b> This copy of the site is running without its account server, so profiles and progress stay in this browser. Clearing the browser\'s site data deletes them. Start the site with <code>python server.py</code> for password-protected accounts saved on the server.</li>' +
        '<li><b>No password.</b> Anyone using this browser can switch to any account. A password checked inside the page would be easy to bypass, so the site doesn\'t pretend to have one.</li>' +
        '<li><b>Moving to another computer:</b> use <button class="linkbtn" data-act="export">Export progress</button> here and <b>Import progress</b> there (Settings page). Your Claude API key is never exported.</li>' +
        '<li><b>Each account has its own</b> calendar progress, ELO, Review Lab, error log, lessons, settings and API key.</li></ul></section>';
      el.innerHTML = out;
      $$('.acct-form', el).forEach(function (f) {
        f.addEventListener('submit', function (e) {
          e.preventDefault();
          var p = read(f), msg = $('.form-msg', f);
          if (!p.name) { msg.textContent = 'Please enter a name.'; msg.className = 'form-msg small bad'; return; }
          var clash = X.accounts().list.some(function (x) { return x.name.toLowerCase() === p.name.toLowerCase() && !(acc && !adding && x.id === acc.id); });
          if (clash) { msg.textContent = 'There is already an account called ' + p.name + ' on this browser.'; msg.className = 'form-msg small bad'; return; }
          try {
            if (acc && !adding) { X.updateAccount(p); location.reload(); }
            else { X.createAccount(p); location.href = 'index.html'; }
          } catch (err) { msg.textContent = 'Couldn\'t save: this browser\'s storage is full. Export and erase old progress first.'; msg.className = 'form-msg small bad'; }
        });
      });
    }
    el.addEventListener('click', function (e) {
      var b = e.target.closest('[data-acct]'); if (!b) return;
      var what = b.getAttribute('data-acct'), id = b.getAttribute('data-id'), a = X.accounts();
      var who = (a.list.filter(function (x) { return x.id === id; })[0] || {}).name;
      if (what === 'add') render(true);
      else if (what === 'cancel') render(false);
      else if (what === 'switch') {
        try { X.switchAccount(id); location.href = 'index.html'; } catch (err) { alert('Couldn\'t switch: this browser\'s storage is full.'); }
      } else if (what === 'delete') {
        var typed = prompt('Delete ' + who + '\'s account and all of its progress on this browser? This cannot be undone (export it first if you want a copy).\n\nType the name ' + who + ' to confirm.');
        if (typed == null) return;
        if (typed.trim().toLowerCase() !== String(who).toLowerCase()) { alert('The name didn\'t match, so nothing was deleted.'); return; }
        X.deleteAccount(id); location.reload();
      }
    });
    /* ----- with server.py: password accounts saved on the server ----- */
    function inp(label, attrs) { return '<label class="set-row"><span>' + label + '</span><input ' + attrs + '></label>'; }
    function msgOf(f, text, ok) { var m = $('.form-msg', f); m.textContent = text; m.className = 'form-msg small ' + (ok ? 'ok' : 'bad'); }
    function busy(f, on) { $$('button', f).forEach(function (b) { b.disabled = on; }); }
    function localProfiles() {
      var a = X.accounts();
      return a.list.filter(function (x) { return x.id !== a.cur; }).map(function (x) {
        var d = X.stashData(x.id), n = 0; try { n = JSON.parse(d['ecad-ev'] || '[]').length; } catch (e) {}
        return { p: x, answers: n };
      });
    }
    function renderServer() {
      var info = X.srvInfo(), u = info && info.user, signedIn = u && !info.expired, out = '';
      var cloud = X.cloudMode(), CL = window.ECAD_CLOUD, flash = cloud && CL.flash();
      var handle = function (x) { return cloud ? esc(x.email || x.username) : '@' + esc(x.username); };
      if (flash) out += '<div class="note">' + esc(flash) + '</div>';
      if (signedIn && cloud && CL.recovering()) {
        out += '<section class="card"><h2>Set a new password</h2><form class="reset-form" autocomplete="on">' +
          '<input type="text" name="username" autocomplete="username" value="' + esc(u.username) + '" hidden>' +
          '<p class="small">You opened a reset-password link for <b>' + esc(u.username) + '</b>. Choose a new password to finish.</p>' +
          inp('New password <span class="muted">(8+ characters)</span>', 'type="password" name="new" required minlength="8" autocomplete="new-password"') +
          inp('New password again', 'type="password" name="again" required minlength="8" autocomplete="new-password"') +
          '<p class="form-msg small"></p><div class="row-btns"><button class="pill pill-lav" type="submit">Save new password</button></div></form></section>';
      }
      var guest = X.get('cadsrv-guest', null), locals = localProfiles(), a = X.accounts();
      var curLocal = !u && a.cur ? a.list.filter(function (x) { return x.id === a.cur; })[0] : null, work = !u ? X.localWork() : 0;
      if (signedIn) {
        var st = X.elo(), sum = X.accountSummary(a.cur);
        out += '<section class="card acct-card"><div class="acct-head">' + avatar(u, true) + '<div><h2>' + esc(u.name) + '</h2><div class="muted small">' + handle(u) + (u.team ? ' · ' + esc(u.team) : '') +
          ' · account created ' + new Date(u.created).toLocaleDateString(undefined, { month: 'long', day: 'numeric', year: 'numeric' }) + '</div></div>' +
          '<button class="pill pill-ghost" data-srv="signout" style="margin-left:auto">Sign out</button></div>' +
          '<div class="stats mini"><div><b>' + Math.round(st.r) + '</b><span>ELO · ' + X.rank(st.r) + '</span></div><div><b>' + sum.blocks + '</b><span>calendar blocks done</span></div>' +
          '<div><b>' + sum.solved + '</b><span>questions solved</span></div><div><b>' + X.streak().best + ' d</b><span>best streak</span></div></div>' +
          '<p class="muted small" id="sync-state">Progress is saved ' + (cloud ? 'online' : 'to the server') + ' a few seconds after each change.</p>' +
          '<h3>Edit profile</h3>' + form(u) + '</section>';
        if (guest || locals.length) {
          out += '<section class="card"><h2>Progress from before you signed in</h2><p class="small">Kept on this browser only. Add it to your account to keep it with everything else.</p><div class="acct-list">' +
            (guest ? '<div class="acct-row"><span class="acct-av">?</span><div class="acct-meta"><b>Progress without an account</b><span class="muted small">' + (function () { try { return JSON.parse(guest['ecad-ev'] || '[]').length; } catch (e) { return 0; } })() + ' recorded answers</span></div>' +
              '<button class="pill pill-lav sm" data-srv="add-guest">Add to my account</button><button class="linkbtn small danger-link" data-srv="drop-guest">Discard</button></div>' : '') +
            locals.map(function (x) {
              return '<div class="acct-row">' + avatar(x.p) + '<div class="acct-meta"><b>' + esc(x.p.name) + '</b><span class="muted small">browser-only profile · ' + x.answers + ' recorded answers</span></div>' +
                '<button class="pill pill-lav sm" data-srv="add-local" data-id="' + x.p.id + '">Add to my account</button><button class="linkbtn small danger-link" data-srv="drop-local" data-id="' + x.p.id + '">Delete</button></div>';
            }).join('') + '</div></section>';
        }
        out += '<section class="card"><h2>Change password</h2><form class="pw-form" autocomplete="on">' +
          '<input type="text" name="username" autocomplete="username" value="' + esc(u.username) + '" hidden>' +
          inp('Current password', 'type="password" name="current" required autocomplete="current-password"') +
          inp('New password <span class="muted">(8+ characters)</span>', 'type="password" name="new" required minlength="8" autocomplete="new-password"') +
          inp('New password again', 'type="password" name="again" required minlength="8" autocomplete="new-password"') +
          '<p class="form-msg small"></p><div class="row-btns"><button class="pill pill-lav" type="submit">Change password</button></div>' +
          '<p class="muted small">Changing it signs you out everywhere else.</p></form>' +
          '<details class="danger-zone"><summary class="small">Delete this account</summary><form class="del-form">' +
          '<p class="small">Deletes the account and all of its progress from the server. This cannot be undone. <button class="linkbtn" type="button" data-act="export">Export progress</button> first if you want a copy.</p>' +
          inp('Password', 'type="password" name="password" required autocomplete="current-password"') +
          '<p class="form-msg small"></p><div class="row-btns"><button class="pill pill-ghost danger" type="submit">Delete my account</button></div></form></details></section>';
      } else {
        if (u && info.expired) out += '<div class="note">You\'re signed out of <b>' + esc(u.name) + '</b> (' + handle(u) + '). Sign in again: anything you did since then is still here and will be saved to your account.</div>';
        var carry = curLocal ? 'the browser-only profile <b>' + esc(curLocal.name) + '</b>' : 'this browser\'s progress';
        out += '<div class="two"><section class="card"><h2>Sign in</h2><form class="login-form" autocomplete="on">' +
          inp(cloud ? 'Email' : 'Username', (cloud ? 'type="email" ' : '') + 'name="username" required autocomplete="username" autocapitalize="none" spellcheck="false" value="' + esc(u ? u.username : '') + '"') +
          inp('Password', 'type="password" name="password" required autocomplete="current-password"') +
          (cloud ? '<p class="small"><button class="linkbtn" type="button" data-srv="forgot">Forgot your password?</button></p>' : '') +
          (!u && work ? '<label class="chk small"><input type="checkbox" name="merge" checked><span>Add ' + carry + ' (' + work + ' recorded answers and blocks) to this account</span></label>' : '') +
          '<p class="form-msg small"></p><div class="row-btns"><button class="pill pill-lav" type="submit">Sign in</button></div></form></section>' +
          // Sign-ups are closed on the hosted site; a copy run from server.py can still make its own accounts.
          (cloud ? '<section class="card"><h2>New accounts are closed</h2><p class="small">Only the accounts that already exist can sign in. You can still use the calendar, practice and Academy without one; progress then stays in this browser, and the drawing PDFs stay hidden.</p></section></div>' :
          '<section class="card"><h2>Create an account</h2>' +
          (!u && work ? '<p class="small">Your new account starts with ' + carry + ' (' + work + ' recorded answers and blocks).</p>' : '<p class="small">You start at ' + X.START_R + ' ELO on Day 1.</p>') +
          form(null, false, inp('Username <b class="req">*</b>', 'name="username" required pattern="[a-zA-Z0-9_.\\-]{3,24}" title="3-24 letters, numbers, dot, dash or underscore" autocomplete="username" autocapitalize="none" spellcheck="false"') +
            inp('Password <b class="req">*</b> <span class="muted">(8+ characters)</span>', 'type="password" name="password" required minlength="8" autocomplete="new-password"') +
            inp('Password again <b class="req">*</b>', 'type="password" name="again" required minlength="8" autocomplete="new-password"'), 'reg-form') + '</section></div>');
        if (locals.length) out += '<p class="muted small">This browser also has ' + locals.length + ' browser-only profile' + (locals.length > 1 ? 's' : '') + ' (' + locals.map(function (x) { return esc(x.p.name); }).join(', ') + '). Sign in to add ' + (locals.length > 1 ? 'them' : 'it') + ' to an account.</p>';
      }
      if (cloud) out += '<section class="card"><h2>How accounts work here</h2><ul class="tri small">' +
        '<li><b>Saved online.</b> Your account and progress are kept in this site\'s online database, not just in this browser. Sign in on any computer or phone to pick up where you left off; clearing the browser loses nothing that has synced.</li>' +
        '<li><b>Private.</b> Only you can read your progress. Passwords are handled by the sign-in service (Supabase Auth) and stored only as a hash.</li>' +
        '<li><b>Your Claude API key stays in this browser.</b> It is never uploaded or included in exports.</li>' +
        '<li><b>Two devices at once?</b> Changes from both are combined the next time each one saves.</li></ul></section>';
      else out += '<section class="card"><h2>How accounts work here</h2><ul class="tri small">' +
        '<li><b>Saved on the server.</b> This site is running from <code>server.py</code>, so your account and progress are kept in its <code>server_data</code> folder, not just in this browser. Clearing the browser loses nothing that has synced.</li>' +
        '<li><b>Password protected.</b> The server stores only a salted hash of your password. Sign in from any browser that can reach this server to pick up where you left off.</li>' +
        '<li><b>Your Claude API key stays in this browser.</b> It is never sent to the server or included in exports.</li>' +
        '<li><b>Two devices at once?</b> Changes from both are combined the next time each one saves.</li></ul></section>';
      el.innerHTML = out;
      wireServer(u);
    }
    function wireServer(u) {
      var lf = $('.login-form', el);
      if (lf) lf.addEventListener('submit', function (e) {
        e.preventDefault();
        var d = new FormData(lf), m = lf.querySelector('[name=merge]');
        busy(lf, true); msgOf(lf, 'Signing in…', true);
        X.api('POST', 'login', { username: d.get('username'), password: d.get('password') })
          .then(function (r) { return X.srvAdopt(r.user, m && m.checked ? 'merge' : 'keep'); })
          .then(function () { location.href = 'index.html'; })
          .catch(function (err) { busy(lf, false); msgOf(lf, err.message); });
      });
      var rf = $('.reg-form', el);
      if (rf) rf.addEventListener('submit', function (e) {
        e.preventDefault();
        var d = new FormData(rf), p = read(rf);
        if (d.get('password') !== d.get('again')) return msgOf(rf, 'The two passwords don\'t match.');
        busy(rf, true); msgOf(rf, 'Creating your account…', true);
        X.api('POST', 'register', { username: String(d.get('username') || '').trim().toLowerCase(), password: d.get('password'), name: p.name, team: p.team, color: p.color })
          .then(function (r) {
            return X.srvAdopt(r.user, 'merge').then(function () {
              var s = X.get('ecad-set', {}); if (p.compDate) s.compDate = p.compDate; s.targetElo = p.targetElo; X.set('ecad-set', s);
              return X.srvPush();
            });
          })
          .then(function () { location.href = 'index.html'; })
          .catch(function (err) { if (!err.confirm) busy(rf, false); msgOf(rf, err.message, err.confirm); });
      });
      var xf = $('.reset-form', el);
      if (xf) xf.addEventListener('submit', function (e) {
        e.preventDefault();
        var d = new FormData(xf);
        if (d.get('new') !== d.get('again')) return msgOf(xf, 'The two passwords don\'t match.');
        busy(xf, true);
        X.api('POST', 'reset-password', { new: d.get('new') })
          .then(function () { msgOf(xf, 'New password saved. Other devices are signed out.', true); setTimeout(function () { location.reload(); }, 1500); })
          .catch(function (err) { busy(xf, false); msgOf(xf, err.message); });
      });
      var pf = $('.acct-form:not(.reg-form)', el);
      if (pf) pf.addEventListener('submit', function (e) {
        e.preventDefault();
        var p = read(pf);
        if (!p.name) return msgOf(pf, 'Please enter a name.');
        busy(pf, true);
        X.api('PATCH', 'me', { name: p.name, team: p.team, color: p.color }).then(function (r) {
          X.srvUpdateUser(r.user);
          X.setSetting('compDate', p.compDate); X.setSetting('targetElo', p.targetElo);
          return X.srvPush();
        }).then(function () { location.reload(); }).catch(function (err) { busy(pf, false); msgOf(pf, err.message); });
      });
      var wf = $('.pw-form', el);
      if (wf) wf.addEventListener('submit', function (e) {
        e.preventDefault();
        var d = new FormData(wf);
        if (d.get('new') !== d.get('again')) return msgOf(wf, 'The two new passwords don\'t match.');
        busy(wf, true);
        X.api('POST', 'password', { current: d.get('current'), new: d.get('new') })
          .then(function () { wf.reset(); busy(wf, false); msgOf(wf, 'Password changed. Other devices are signed out.', true); })
          .catch(function (err) { busy(wf, false); msgOf(wf, err.message); });
      });
      var df = $('.del-form', el);
      if (df) df.addEventListener('submit', function (e) {
        e.preventDefault();
        if (!confirm('Delete ' + (X.cloudMode() ? u.username : '@' + u.username) + ' and all of its progress from the server? This cannot be undone.')) return;
        busy(df, true);
        X.api('POST', 'delete', { password: new FormData(df).get('password') })
          .then(function () { X.srvForget(); location.href = 'index.html'; })
          .catch(function (err) { busy(df, false); msgOf(df, err.message); });
      });
    }
    el.addEventListener('click', function (e) {
      var b = e.target.closest('[data-srv]'); if (!b) return;
      var what = b.getAttribute('data-srv'), id = b.getAttribute('data-id');
      if (what === 'forgot') {
        var lf = $('.login-form', el), typed = lf ? String(new FormData(lf).get('username') || '').trim() : '';
        if (!typed) { msgOf(lf, 'Type your email above first, then click "Forgot your password?" again.'); return; }
        b.disabled = true; msgOf(lf, 'Sending…', true);
        X.api('POST', 'recover', { email: typed })
          .then(function () { msgOf(lf, 'If ' + typed + ' has an account, a reset link is on its way. Open it on this device (check spam too).', true); })
          .catch(function (err) { msgOf(lf, err.message); }).then(function () { b.disabled = false; });
      }
      else if (what === 'signout') { b.disabled = true; X.srvSignOut().then(function () { location.href = 'account.html'; }); }
      else if (what === 'add-guest') X.srvMergeIn(X.get('cadsrv-guest', {})).then(function () { localStorage.removeItem('cadsrv-guest'); location.reload(); });
      else if (what === 'drop-guest') { if (confirm('Discard the progress from before you signed in? This cannot be undone.')) { localStorage.removeItem('cadsrv-guest'); renderServer(); } }
      else if (what === 'add-local') X.srvMergeIn(X.stashData(id)).then(function () { X.dropLocalProfile(id); location.reload(); });
      else if (what === 'drop-local') {
        var who = (X.accounts().list.filter(function (x) { return x.id === id; })[0] || {}).name;
        if (confirm('Delete the browser-only profile ' + who + ' and its progress? This cannot be undone.')) { X.dropLocalProfile(id); renderServer(); }
      }
    });
    el.innerHTML = '<p class="muted">Checking for the account server…</p>';
    X.srvReady.then(function () { if (X.serverMode) renderServer(); else render(false); });
  }

  /* =====================================================================  tutor page */
  function initTutorPage() {
    var qid = new URLSearchParams(location.search).get('q');
    loadTutor().then(function (T) { T.mount($('#tutor-page'), { qid: qid, full: true }); }).catch(function () {
      $('#tutor-page').innerHTML = '<p class="note">Couldn\'t load the tutor script.</p>';
    });
  }

  /* ---------- dispatch ---------- */
  var init = { home: initDash, practice: initPractice, run: initRun, review: initReview, notebook: initNotebook, analytics: initAnalytics,
    academy: initAcademy, settings: initSettings, tutor: initTutorPage, account: initAccount }[page];
  if (init) try { init(); } catch (err) { console.error(err); var m = $('main'); if (m) m.insertAdjacentHTML('afterbegin', '<p class="note">Something went wrong on this page: ' + esc(err.message) + '</p>'); }
})();
