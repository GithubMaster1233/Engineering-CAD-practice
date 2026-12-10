/* Claude tutor for the Engineering CAD site.
   Calls the Anthropic API from the browser with the student's own API key (Settings), through the official
   TypeScript/JavaScript SDK loaded from a CDN. Model: Claude Opus 5.5, streamed, with server-side refusal fallbacks.
   Assistance levels 0-4 are recorded on the current question so ranked scoring can deduct 0/10/25/50/100%. */
(function () {
  'use strict';
  var X = window.ECAD;
  var esc = X.esc;
  var MODEL = 'claude-opus-5-5';
  var PRICE_IN = 4 / 1e6, PRICE_OUT = 20 / 1e6;   // USD per token, Claude Opus 5.5
  var LEVEL_RULES = [
    'Level 0 · No help. Do not give any guidance specific to the current question (no features, views, dimensions or order of operations for it). You may answer general CAD, Onshape or drawing-reading questions that are not about solving it. If asked for help with the question itself, say that needs level 1 or higher.',
    'Level 1 · General hint. One or two sentences naming the kind of approach or feature family (e.g. "think about which view shows the profile you could revolve"). No specific dimensions, no step lists.',
    'Level 2 · Specific hint. Point at the exact feature, view, note or trap that matters for this question, and why. Still no full step list.',
    'Level 3 · Step-by-step guidance. Give an ordered modeling plan (sketch planes, features, order, what to check), but let the student read the numbers off the drawing.',
    'Level 4 · Full solution. Walk through the complete modeling of the part or assembly in Onshape, feature by feature, including any values the student has shared, and how to verify mass and COM.'
  ];
  var SYSTEM = [
    'You are the Claude tutor inside a training site for the Science Olympiad Division C event Engineering CAD. The student models parts and assemblies in Onshape from 2D engineering drawings, assigns materials, and is scored on each part\'s mass and the assembly\'s center of mass, with ties broken by time. They are a novice aiming to win their state tournament.',
    'You know Onshape well (sketch tools and constraints, extrude, revolve, sweep, loft, fillet, chamfer, shell, draft, hole, patterns, booleans, variables, mate connectors and mates, Mass properties), how to read third-angle orthographic drawings, section and detail views, title blocks and notes, and the physics of mass, volume, density and center of mass.',
    'Help in the way a good coach would: be accurate, concrete and brief. Use Onshape menu and shortcut names. Prefer short numbered steps for procedures. When something depends on the drawing and you cannot see it, say so and ask the student to describe it or attach a screenshot. Never invent a dimension, a mass or an answer key; the site checks answers, you don\'t. If the student shares a wrong mass, reason about what kind of mistake gives that ratio (units, material, missing feature, wrong instance count) before suggesting fixes.',
    'Each student message starts with a bracketed assistance level from 0 to 4. Follow it strictly for anything about the current question, because in ranked mode the level costs the student part of their rating for that question:',
    LEVEL_RULES.join('\n'),
    'General explanations of concepts (what a conic is, how shell works, how COM is computed) are always fine at any level. You can also make up a similar practice exercise when asked, and recommend the site\'s CAD Academy lessons: Sketching (fully defined sketches; arcs, tangency and slots; polygons, text and conics), Part Modeling (extrude vs revolve; fillets, chamfers and feature order; shell, draft, sweep and loft), Advanced Modeling (patterns; booleans and multi-body), Assemblies (fix the base, then mate; provided parts and instances), Engineering Analysis (mass = density × volume; center of mass), Technical Drawings (reading the views; section and detail views), Competition Strategy.',
    'Plain text with light Markdown (bold, short lists, inline code). Keep most replies under 200 words unless the level is 3 or 4 or the student asks for more.'
  ].join('\n\n');

  var sdkP = null;
  function sdk() {
    if (!sdkP) sdkP = import('https://esm.sh/@anthropic-ai/sdk').then(function (m) { return m.default || m.Anthropic; });
    return sdkP;
  }

  function md(t) {
    var s = esc(t);
    s = s.replace(/```[\w-]*\n([\s\S]*?)```/g, function (_, c) { return '<pre>' + c + '</pre>'; });
    s = s.replace(/`([^`\n]+)`/g, '<code>$1</code>').replace(/\*\*([^*\n]+)\*\*/g, '<b>$1</b>').replace(/(^|[^*])\*([^*\n]+)\*/g, '$1<i>$2</i>');
    var out = [], list = null;
    s.split('\n').forEach(function (line) {
      var m = line.match(/^\s*(?:[-*•]|(\d+)[.)])\s+(.*)$/);
      if (m) {
        var tag = m[1] ? 'ol' : 'ul';
        if (!list || list !== tag) { if (list) out.push('</' + list + '>'); out.push('<' + tag + '>'); list = tag; }
        out.push('<li>' + m[2] + '</li>'); return;
      }
      if (list) { out.push('</' + list + '>'); list = null; }
      var h = line.match(/^#{1,4}\s+(.*)$/);
      if (h) out.push('<h4>' + h[1] + '</h4>');
      else if (line.trim() === '') out.push('<br>');
      else out.push('<p>' + line + '</p>');
    });
    if (list) out.push('</' + list + '>');
    return out.join('').replace(/(<br>)+/g, '<br>');
  }

  function studentContext() {
    var st = X.elo(), s = X.stats();
    var cats = X.CATS.map(function (c) { return c + ' ' + Math.round(st.cats[c].r); }).join(', ');
    return 'Student: overall ELO ' + Math.round(st.r) + ' (' + X.rank(st.r) + ', ' + st.n + ' rated questions); categories: ' + cats + '; weakest: ' + X.weakest() +
      '; ' + s.solved + ' questions solved so far, accuracy ' + (s.acc == null ? 'n/a' : Math.round(s.acc * 100) + '%') + '.';
  }
  function questionContext(qid, topic) {
    var lines = [];
    if (topic) lines.push('The student is reading the lesson: ' + topic + '.');
    var q = qid && X.q(qid);
    if (!q) return lines.join('\n');
    lines.push('Current question: ' + X.qTitle(q) + ' (' + X.srcLabel(q) + ').');
    if (q.tid) { var T = X.test(q.tid); lines.push('Test units: ' + T.u + '. Test tips: ' + T.tips.join(' ').replace(/<[^>]+>/g, '')); }
    lines.push('Material: ' + q.mat + '. Difficulty: ' + X.tier(q) + ', level ' + X.lv(q).toFixed(1) + '/10 (classification confidence ' + Math.round(q.cf * 100) + '%). Why: ' + q.why);
    lines.push('Skills involved: ' + q.sk.join('; ') + '. What is checked: ' + (q.ck === 'com' ? 'assembly center of mass' : q.ck === 'vol' ? 'part volume' : q.ck === 'mass' ? 'part mass' : q.rec === 'vol' ? 'part volume (self-checked)' : q.rec === 'com' ? 'assembly center of mass (self-checked)' : 'part mass (self-checked against ' + ({ model: 'the answer-key model', self: 'the drawing', wdwe: 'the Weekday Weekend checker', video: 'the solution video' }[q.how]) + ')') + '.');
    var errs = X.errors().filter(function (e) { return e.q === qid; }).slice(-3);
    if (errs.length) lines.push('Earlier wrong answers on this question: ' + errs.map(function (e) { return '"' + e.ans + '" → ' + e.msg; }).join(' | '));
    return lines.join('\n');
  }

  function cost(usage) {
    if (!usage) return '';
    var inn = (usage.input_tokens || 0) + (usage.cache_creation_input_tokens || 0) + (usage.cache_read_input_tokens || 0), out = usage.output_tokens || 0;
    var usd = (usage.input_tokens || 0) * PRICE_IN + (usage.cache_creation_input_tokens || 0) * PRICE_IN * 1.25 + (usage.cache_read_input_tokens || 0) * PRICE_IN * 0.1 + out * PRICE_OUT;
    var c = X.get('ecad-ai', { n: 0, in: 0, out: 0, usd: 0 });
    c.n++; c.in += inn; c.out += out; c.usd += usd; X.set('ecad-ai', c);
    return inn + ' in / ' + out + ' out tokens · ≈ $' + usd.toFixed(3);
  }

  /* ---------- chat component ---------- */
  function mount(root, ctx) {
    ctx = ctx || {};
    var S = X.settings();
    var history = [], sentCtxFor = null, busy = false, attach = null;
    var level = S.assist;
    var qOptions = '';
    if (ctx.items) qOptions = ctx.items.map(function (it) { return '<option value="' + esc(it.id) + '" data-qid="' + esc(it.qid || '') + '">' + esc(it.label) + (it.ok ? ' ✓' : '') + '</option>'; }).join('');
    var firstOpen = ctx.items ? (ctx.items.filter(function (i) { return !i.ok; })[0] || ctx.items[0] || {}).id : null;
    root.innerHTML = '<div class="tutor">' +
      '<div class="tu-ctx">' +
      (ctx.items ? '<label>Question <select class="tu-q">' + qOptions + '<option value="">— general question —</option></select></label>'
        : ctx.full ? '<label>Question <input class="tu-qsearch" list="tu-qlist" placeholder="optional: pick a part or test"><datalist id="tu-qlist">' + X.all.map(function (q) { return '<option value="' + esc(X.qTitle(q)) + '">'; }).join('') + '</datalist></label>'
        : ctx.qid ? '<div class="small"><b>' + esc(X.qTitle(X.q(ctx.qid))) + '</b></div>' : ctx.topic ? '<div class="small"><b>' + esc(ctx.topic) + '</b></div>' : '') +
      '<label>Help level <select class="tu-lv">' + X.ASSIST.map(function (a, i) { return '<option value="' + i + '"' + (i === level ? ' selected' : '') + '>' + i + ' · ' + a + '</option>'; }).join('') + '</select></label>' +
      '<div class="tu-ded small"></div></div>' +
      '<div class="tu-log" aria-live="polite"></div>' +
      '<div class="tu-quick">' + ['How should I start this?', 'Explain my last mistake', 'What does this drawing note mean?', 'Give me a similar practice exercise'].map(function (t) { return '<button class="chip-btn" data-quick="' + esc(t) + '">' + esc(t) + '</button>'; }).join('') + '</div>' +
      '<div class="tu-compose"><textarea class="tu-in" rows="2" placeholder="Ask about this part, a feature, Onshape, the drawing…  (paste a screenshot with Ctrl+V)"></textarea>' +
      '<div class="tu-row"><label class="linkbtn small tu-att">📎 Screenshot<input type="file" accept="image/png,image/jpeg,image/webp,image/gif" hidden></label><span class="tu-attname small muted"></span>' +
      '<button class="pill pill-lav tu-send">Send</button></div></div>' +
      '<p class="tu-foot small muted">Claude Opus 5.5 via your API key · <a href="' + X.UP + 'settings.html">settings</a></p></div>';
    var $ = function (s) { return root.querySelector(s); };
    var log = $('.tu-log'), inp = $('.tu-in');
    if (ctx.items && firstOpen) $('.tu-q').value = firstOpen;
    if ($('.tu-qsearch') && ctx.qid) $('.tu-qsearch').value = X.qTitle(X.q(ctx.qid));
    function curQ() {
      if (ctx.items) { var o = $('.tu-q').selectedOptions[0]; return o && o.value ? { item: o.value, qid: o.getAttribute('data-qid') } : null; }
      if ($('.tu-qsearch')) { var v = $('.tu-qsearch').value, q = X.all.filter(function (x) { return X.qTitle(x) === v; })[0]; return q ? { qid: q.id } : null; }
      return ctx.qid ? { qid: ctx.qid } : null;
    }
    function paintDed() {
      var lv = +$('.tu-lv').value, q = curQ();
      $('.tu-ded').innerHTML = ctx.ranked && !q ? '<span class="muted">Ranked session: general questions are answered at level 0 (concepts only) and are free.</span>'
        : ctx.ranked && q ? (lv ? '<span class="tag tag-self">Ranked: using level ' + lv + ' costs ' + Math.round(X.DED[lv] * 100) + '% of this question\'s credit</span>' : '<span class="muted">Level 0 is free.</span>')
        : '<span class="muted">' + (q ? 'Practice: help is free (it\'s still recorded for your analytics).' : 'General question: no question is charged.') + '</span>';
    }
    $('.tu-lv').addEventListener('change', paintDed);
    if ($('.tu-q')) $('.tu-q').addEventListener('change', paintDed);
    if ($('.tu-qsearch')) $('.tu-qsearch').addEventListener('change', paintDed);
    paintDed();
    if (!S.apiKey) {
      log.innerHTML = '<div class="tu-msg sys">To use the tutor, paste your Anthropic API key on the <a href="' + X.UP + 'settings.html">Settings</a> page (get one at platform.claude.com → API keys). It stays in this browser, and usage is billed to your Anthropic account.</div>';
    } else if (ctx.reviewing) {
      inp.value = 'I got this one wrong. Help me understand what probably went wrong and how to fix it.';
    }
    function bubble(cls, html) { var d = document.createElement('div'); d.className = 'tu-msg ' + cls; d.innerHTML = html; log.appendChild(d); log.scrollTop = log.scrollHeight; return d; }

    function readFile(f) {
      if (!f || !/^image\//.test(f.type)) return;
      if (f.size > 4.5e6) { $('.tu-attname').textContent = 'Image too large (max ~4.5 MB)'; return; }
      var r = new FileReader();
      r.onload = function () { attach = { media_type: f.type, data: String(r.result).split(',')[1] }; $('.tu-attname').textContent = '📷 ' + (f.name || 'pasted image') + ' attached'; };
      r.readAsDataURL(f);
    }
    $('.tu-att input').addEventListener('change', function () { readFile(this.files[0]); this.value = ''; });
    inp.addEventListener('paste', function (e) {
      var items = (e.clipboardData || {}).items || [];
      for (var i = 0; i < items.length; i++) if (items[i].kind === 'file') { readFile(items[i].getAsFile()); e.preventDefault(); break; }
    });
    inp.addEventListener('keydown', function (e) { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send(); } });
    $('.tu-send').addEventListener('click', send);
    root.addEventListener('click', function (e) { var b = e.target.closest('[data-quick]'); if (b) { inp.value = b.getAttribute('data-quick'); send(); } });

    function send() {
      var text = inp.value.trim(); if (!text || busy) return;
      var key = X.settings().apiKey;
      if (!key) { bubble('sys', 'Add your API key in <a href="' + X.UP + 'settings.html">Settings</a> first.'); return; }
      var lv = +$('.tu-lv').value, q = curQ();
      if (ctx.ranked && !q) lv = 0;
      var ctxKey = (q ? q.qid : '') + '|' + (ctx.topic || '');
      var header = '[Assistance level ' + lv + ' · ' + X.ASSIST[lv] + ']';
      if (sentCtxFor !== ctxKey) {
        header += '\n<context>\n' + studentContext() + (q || ctx.topic ? '\n' + questionContext(q && q.qid, ctx.topic) : '\nNo specific question selected.') + '\nDetail preference: ' + X.settings().detail +
          '. Style: ' + (X.settings().style === 'coach' ? 'coach (ask a guiding question before explaining, when that helps learning)' : 'direct (explain straight away)') + '.\n</context>';
        sentCtxFor = ctxKey;
      }
      var content = [];
      if (attach) content.push({ type: 'image', source: { type: 'base64', media_type: attach.media_type, data: attach.data } });
      content.push({ type: 'text', text: header + '\n\n' + text });
      bubble('me', esc(text).replace(/\n/g, '<br>') + (attach ? '<div class="small muted">📷 screenshot attached</div>' : ''));
      attach = null; $('.tu-attname').textContent = ''; inp.value = '';
      history.push({ role: 'user', content: content });
      if (q && ctx.onAssist && lv > 0) ctx.onAssist(q.item || q.qid, lv);
      run();
    }

    function run() {
      busy = true; $('.tu-send').disabled = true;
      var out = bubble('ai', '<span class="muted">Thinking…</span>'), text = '';
      sdk().then(function (Anthropic) {
        var client = new Anthropic({ apiKey: X.settings().apiKey, dangerouslyAllowBrowser: true });
        var stream = client.beta.messages.stream({
          model: MODEL,
          max_tokens: 64000,
          betas: ['server-side-fallback-2026-07-01'],
          fallbacks: 'default',
          output_config: { effort: 'medium' },
          system: SYSTEM,
          messages: history
        });
        return (async function () {
          for await (var event of stream) {
            if (event.type === 'content_block_delta' && event.delta.type === 'text_delta') { text += event.delta.text; out.innerHTML = md(text); log.scrollTop = log.scrollHeight; }
          }
          var msg = await stream.finalMessage();
          if (msg.stop_reason === 'refusal') {
            out.innerHTML = (text ? md(text) : '') + '<p class="muted small">Claude declined to continue this reply. Try rephrasing the question.</p>';
            history.pop();
          } else {
            history.push({ role: 'assistant', content: msg.content });
            if (!text) out.innerHTML = '<p class="muted">(no text in the reply)</p>';
            if (msg.stop_reason === 'max_tokens') out.innerHTML += '<p class="muted small">The reply hit its length limit.</p>';
          }
          var foot = document.createElement('div'); foot.className = 'tu-cost'; foot.textContent = cost(msg.usage); out.appendChild(foot);
        })().catch(function (err) { throw { err: err, Anthropic: Anthropic }; });
      }).catch(function (e) {
        var err = e && e.err ? e.err : e, A = e && e.Anthropic;
        var m = 'Something went wrong: ' + esc(err && err.message || String(err));
        if (A && err instanceof A.AuthenticationError) m = 'The API key was rejected. Check it in <a href="' + X.UP + 'settings.html">Settings</a>.';
        else if (A && err instanceof A.PermissionDeniedError) m = 'This key isn\'t allowed to use ' + MODEL + '.';
        else if (A && err instanceof A.RateLimitError) m = 'Rate limited. Wait a minute and try again.';
        else if (A && err instanceof A.APIConnectionError) m = 'Couldn\'t reach the Anthropic API. Check your connection.';
        else if (!A) m = 'Couldn\'t load the Anthropic SDK from esm.sh (offline or blocked?).';
        out.innerHTML = '<span class="bad">' + m + '</span>';
        history.pop();
      }).then(function () { busy = false; $('.tu-send').disabled = false; });
    }
    return { focus: function () { inp.focus(); } };
  }

  /* ---------- side drawer ---------- */
  var drawerEl = null;
  function drawer(ctx) {
    if (drawerEl) drawerEl.remove();
    drawerEl = document.createElement('aside');
    drawerEl.className = 'tu-drawer';
    drawerEl.innerHTML = '<div class="tu-dhead"><span class="hand">Claude tutor</span><button class="icon-btn" aria-label="Close tutor">✕</button></div><div class="tu-dbody"></div>';
    document.body.appendChild(drawerEl);
    drawerEl.querySelector('.icon-btn').addEventListener('click', function () { drawerEl.remove(); drawerEl = null; });
    mount(drawerEl.querySelector('.tu-dbody'), ctx).focus();
  }

  window.ECAD_TUTOR = { mount: mount, drawer: drawer };
})();
