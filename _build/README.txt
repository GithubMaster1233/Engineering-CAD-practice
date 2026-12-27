Engineering CAD training site
==============================

Open it:  python server.py   then visit http://localhost:8766   (see ../README.md for options)
(server.py serves the site, tells the browser not to reuse stale pages after a rebuild, and runs the
account API: password accounts whose progress is saved in server_data/. _build/serve.py still works and
just runs server.py. Opening index.html directly or from a static host also works: the site then falls
back to browser-only profiles in localStorage.)

Rebuild after editing:  python -E -P "_build\build.py"
The build prints the schedule (day, level, target multiplier, minutes, blocks) and stops with an error if
day levels ever go down, a day falls outside 105-180 min, or the calendar isn't exactly NDAYS (39) days.

Files
  _build/more_tests.py  the 12 tests added 2026-12-26 (entries, part notes and drawing links)
  _build/more_tests2.py 20 more, added later that day (levels 3.4 to 5.5; estimates from the drawings)
  _build/build.py     tests (TESTS), Weekday Weekend parts (WDWE), the schedule, and every page writer
  _build/content.py   Model Mania parts (MM), the Onshape challenge (SPEED), Practice Exam Library (PEL),
                      per-part difficulty notes for tournament tests (PDIFF), CAD Academy lessons + quizzes
                      (ACADEMY + ACADEMY_MORE: 37 lessons; LESSON_TESTS maps each lesson to the tests that use it) and the Resources page links (RESOURCES)
  data/days.js        the generated calendar
  data/catalog.js     the generated question library: every test part, assembly COM and practice part with
                      difficulty level (1-10), confidence, explanation, skills, categories, expert minutes,
                      answer key and where it sits in the calendar
  assets/core.js      engine: answer checking, ELO, Review Lab spacing, error log, stats, settings, accounts,
                      and the server sync (live ecad-* keys upload a few seconds after a change; a newer
                      copy from another device is merged in with a three-way merge per key)
  ../server.py        web server + account API: /api/register, login, logout, me, password, delete, progress
  assets/app.js       calendar day + session pages (timer, checking, "Finish as is", ranked recording)
  assets/pages.js     dashboard, practice builder + library, session runner, Review Lab, error log,
                      analytics, academy, settings, account
  assets/tutor.js     Claude tutor (loaded only when opened)
  account.html        server accounts, or browser-only profiles when there is no server
  assets/style.css    all styling (dark by default)

How the calendar is made
  - 39 numbered days (NDAYS), Day 1 .. Day 39, with no calendar dates: the student starts whenever they like and
    the "current day" is the first one not finished (core.js E.curDay). Pages live in days/day-01 .. day-39.
    Saved clocks and answers are keyed on block ids. An id belongs to a test or set of parts, not to a day, so a re-plan
    can move blocks safely: block_ids.json keeps the ids from before 2026-12-26, newer blocks are named by content (t-mso1).
  - Each day is 70-145 min of timed modeling (DAY_LO..DAY_HI) + 35 min review, at most DAY_MAX_TOTAL (3 h) give or
    take DAY_SLACK minutes of rounding. If the practice parts can't all fit beside the full tests, the planner leaves the
    easiest Weekday Weekend parts off the calendar. DAY_ADD hand-picks extra parts for a day (empty for now).
  - Everything is planned SOLO. A full test's expert time is solo_expert(): 3 min reading + (10 + 1.5 x level) x
    parts^0.6 modeling (averaged with the answer key's measured feature count where known) + 2 + 1 per part for the
    assembly. SOLO = 1.7: the 50-min team limit is about 85 min for one person; a tournament run uses that solo clock.
  - Full tests (tournament + Practice Exam Library) are sorted by level. Days without one come first,
    alternating with test days; after that almost every day has a full test. Practice parts (Weekday Weekend difficulty >= 3, Model Mania, the Onshape challenge) are
    sorted by level and split across days by a DP that keeps every day's total in range. Day chunks are
    then ordered by level.
  - Only tests you can finish completely are included. EXCLUDED in build.py lists the ones left out and
    why: the Phone Stand, Small Clamp, Bevel Gearbox and Toggle Clamp drills (provided parts only existed
    in the tournament's Onshape classroom), and the first Nail Clipper (an undrawn "given" split ring).
    Every other test's provided parts were checked to load from its public
    document. The 17 Practice Exam Library tests were checked signed in to Onshape on 2026-12-08: every
    provided part loads, and PEL_DATA in content.py holds their real parts, materials and answer-key masses
    and assembly COMs (read from each answer-key document's Mass properties). If Onshape changes a key
    document, recheck it there and update PEL_DATA.
  - Target = expert time x the DAY's multiplier, which shrinks from 3.0 (Day 1) to 1.3 (Day 39), so the clock
    tightens every day. On the site, targets then follow the user's own pace once 8 calendar blocks are finished
    (core.js E.paceInfo: median of time/planned target over the last 10, closing 3/4 of the gap, kept in 0.75-1.6x;
    the paceAdjust setting turns it off). Elements with data-tmin are re-labelled. build() asserts that
    day levels never go down and the multiplier never goes up.
  - Retests: RETESTS is empty since 2026-12-26 (the last one, colthornet, made room for a new test). A test named there is done
    again RETEST_BUMP (1.5) levels above the original, at a faster clock, and reuses its questions, so it never changes ELO.
  - FROZEN lists the days the student has already reached (Days 1-8 on 2026-12-27; Days 9-11 and their tests hatch, purdue26 and crank were deleted that day). plan() puts them first, unchanged, and
    plans only the days after them. Add the newly finished days to it before the next re-plan.
  - FIXED (build.py) lists every day after the frozen ones as it is; plan() packs nothing while it is filled.
  - OFF_CALENDAR: tests kept in the Practice library but not scheduled. On 2026-12-26 the nine hardest (atx, ggso, cornell,
    usc, rsoi, lasso, mvso, rickards, mit) went there to make room for the 12 easier tests in more_tests.py.
    Later that day the easy ones (level 3.6 to 3.9) and the hard ones with no answer keys (mason, utinv27, carmel) made room for
    11 of the 20 tests in more_tests2.py. The other nine are easy or have few keys, so they are extra practice.
  - Days without a full test are spread evenly before the final FINAL_DAYS and planned PRACTICE_PAD minutes longer,
    so they stay near 2 hours once retimed.
  - Model Mania Phase 2 (MM_P2 in content.py): each edits its Phase 1 part; plan() swaps the two if Phase 2 would come first.
  - RERATE (build.py): levels blended from the answer-key geometry (faces and surface types per modeled part, via
    Onshape bodydetails) with the earlier level; library tests then drop LIB_DISCOUNT (0.7). Tests under level 2.5
    after that are in EXCLUDED as too easy (oakbox, hylas, miniphone, pel_caution, pel_signpost, pel_testtube).
  - Tests with no public key (mason, cornell) are self-check: parts are 'per drawing' with no key.
  - nv26 (Travel Mug) has no public key either, but its keys (calc=True) were calculated from the packet's sizes on
    2026-12-21: volumes in mm³, and the COM uses the provided mug's volume, center and position read in Onshape.
  - iolani (Bottle Cap) works the same way (2026-12-21, in³): sizes its drawings leave out are in each part's note, and the
    COM uses the provided bottle read in Onshape.
  - EXTRA (content.py): hard single parts from TooTallToby (free tier) and a CSWP practice exam; levels estimated.
  - Tests added 2026-12-09 from public Onshape answer keys: oakbox, crank, hatch, purdue26, boom, ggso, greatoak, rickards
    (levels are estimates, conf 0.4). purdue26's key is the median of three competitors' models, not an official key.
  - Practice parts start at Weekday Weekend difficulty WD_MIN = 4 and the clock at M_START = 3.0x, so the first
    weeks are harder than the original 3 and 4.0x.
  - Levels: MEASURED in build.py re-rates 21 tests from their answer-key models (Onshape feature lists read
    2026-12-09; formula in the comment there). Not measured yet: miniphone, hh26, rsoi, mit, pel_toggle (Onshape
    API rate limit), and cu, uc, atx, mvso (no model with history). Day level = expert-time-weighted item level.
  - Calendar blocks are ranked: the first finished attempt changes ELO. "New attempt" is practice only.

Ratings (core.js)
  - Start 700. Question rating = 500 + 140 x level. K = 48 for the first 15 rated questions, then 32.
  - Score: correct and not revealed = 1 - 0.15 per extra try (min 0.4), lowered if slower than target,
    then reduced by the Claude help deduction (levels 0-4: 0/10/25/50/100%).
  - Protection: only the first ranked attempt per question counts; anything under 20% of expert time
    isn't rated; at most 5 rated questions a day that sit 300+ below your rating; practice is unrated.
  - Removed on 2026-12-08 as not helping a student improve: achievements, bookmarks and collections,
    the admin overrides for levels/keys, and dashboard reminders. Old ecad-bm / ecad-col / ecad-ovr
    keys in a browser are simply ignored.

Spoiler protection
  - Almost every question is scheduled on a calendar day. Automatic picks (dashboard, quick ranked set,
    practice builder, Review Lab "similar", Academy practice) only use questions on days up to the current one (the first unfinished day) or
    that aren't in the calendar. Starting an upcoming one by hand asks first. Peeking at a ranked block's
    drawings or resetting it mid-attempt makes that first attempt unrated.

Accounts
  - With server.py: username + password accounts (server_data/users.json, PBKDF2 hashes), sessions in an
    HttpOnly SameSite=Strict cookie, progress in server_data/progress/<user>.json (+ .previous.json, one
    step of undo). cadsrv in localStorage records whose data the live keys are and the last synced revision.
    The first sign-in offers to add browser-only progress; anything declined stays as a browser-only profile
    (or cadsrv-guest) that the account page can add later.
  - Without a server (static hosting or file://), the browser-only profiles below are used:
  - Local profiles, no server and no password (a password checked in the page could be bypassed).
  - The signed-in account's data is the live ecad-* / ecad:* keys; other accounts are packed into
    cadacct:<id>, and the list is in cadacct. Theme and menu state are shared by the device.
  - The first account keeps any progress made before accounts existed. Export/Import moves one account's
    progress between computers (the API key is never exported, and an import keeps the current key).

Claude tutor
  - Uses YOUR Anthropic API key (Settings page), called from the browser with the official SDK
    (loaded from esm.sh). Model claude-opus-5-5, streamed, with server-side refusal fallbacks.
  - The key stays in this browser and is left out of progress exports. Usage cost is tallied on the
    Analytics page.

Add a test
  1. If it has a drawing PDF, copy it into _build\src\ (short name, e.g. state.pdf) and use
     viewer=dict(mode="pdf", pages=[("state", 0), ("state", 1), ...]).
     Onshape-only tests: viewer=dict(mode="links"). Google Doc or Drive folder: viewer=dict(mode="embed", src=...).
  2. Add an entry to TESTS: level, expert, parts (name, mat, optional key=(mass, "lb"|"oz"|"g"|"kg")),
     asm=dict(key=dict(com=(x,y,z), unit="in"|"mm", mass=optional), note=...) or asm=None + noasm text,
     links [(label, url, "start"|"test"|"key"|"drawings")], and a setup checklist.
     Optional: add per-part (level, note) pairs to PDIFF in content.py for better classification.
  3. Run build.py. The test is placed by level and the calendar rebalances (still NDAYS days).

Back up progress with "Export progress" on the dashboard, Settings or Account page.

Online accounts (Supabase), added 2026-12-09:
  - assets/cloud-config.js holds the project URL + publishable key (empty = browser-only profiles).
  - assets/cloud.js answers core.js's api() calls (status, register, login, logout, recover, me, password,
    reset-password, delete, progress) with Supabase Auth + supabase/setup.sql (progress table, save_progress and
    delete_my_account RPCs, RLS). core.js tries server.py's /api/status first and only then uses Supabase.
  - Email links (confirm / reset) land on the Site URL with tokens in the hash; cloud.js takes them and sends a
    reset on to account.html ("Set a new password").

Access check, 2026-12-09: every test must be reachable from the hosted site.
  - ONLINE (build.py): a public source for each test drawn in a PDF packet (soinc.org folders, Onshape drawing tabs,
    Test Exchange pages). The build fails if a PDF-packet test has no entry. On the hosted copy, core.js swaps
    packet links for ONLINE's first source and the timed page lists them all.
  - Columbia (cu) is in EXCLUDED: its drawings aren't published anywhere public.
  - Practice Exam Library documents open only for signed-in Onshape users (anonymous API: 403). Purdue's drawings
    moved to the Test Exchange because the competitor document is no longer public.

Volume scoring, 2026-12-09 (2027 rules score each part by VOLUME, the assembly by center of mass):
  - Part keys stay masses in TESTS/PEL_DATA (what answer models and printed keys report). build.py turns each into a
    volume key with densities.json: "materials" = Onshape Material Library densities (kg/m^3, read from the library
    document 2718281828459eacfeeda11f), "parts" = exact model volumes (mm^3) for parts with no material.
    The build stops on a keyed part whose material has no density; add it to densities.json.
  - Weekday Weekend and Model Mania checkers are external and still use mass (WDWE: 1020 kg/m^3).
  - Each finished attempt saves a per-item log (attempts[].log) that Analytics shows in the Accuracy log card.
