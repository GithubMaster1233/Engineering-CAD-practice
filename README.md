# Engineering CAD training site

A self-paced training site for the Science Olympiad **Engineering CAD** event (Division C, Onshape). It takes
a novice to solid invitational level in 42 numbered days of about 2–3 hours each, with:

- **Calendar:** Day 1 to Day 42. 38 days have a full test (37 different tests, some with no public answer key, plus 1 benchmark retest done again from a fresh copy at a faster clock); the rest are practice-part days. Test levels come from measuring each answer-key model's geometry, and library tests are rated below invitationals of the same size. Practice parts include Model Mania Phase 2 drawings, which edit an earlier Phase 1 part. Each day has timed blocks: full invitational and Practice Exam Library
  tests, plus single practice parts. They get a little harder every day. The hardest tests (MIT, Lasso, MVSO and others above level 6.2) are off the calendar and stay in the Practice library. Everything is planned for **one person
  working alone**: a test's target is a strong modeler's solo time (reading, every part, the assembly; set from part
  count and level) times a novice allowance that tightens from 3.0× on day 1 to 1.3× on day 42. After 8 finished
  blocks, targets also follow your own pace (median of your last 10 blocks, kept within 0.75–1.6×; Settings can turn
  this off). Start whenever you like. The next day opens when you finish the one
  before.
- **Answer checking:** enter each part's volume and the assembly's center of mass, in any units, and the site
  checks them against the answer key (2027 rules: parts are scored by volume).
- **Tournament runs:** any full test can be run as one solo sitting on the event clock scaled for one person
  (the 50-minute team limit × 1.7 ≈ 85 minutes): a countdown you can't pause,
  no answer checking, answer key or tutor until you turn in, then a score sheet using the official
  Science Olympiad formulas (100 points per part by volume error, 100 for the assembly's center of mass). Analytics keeps the history of every run.
- **Accuracy log:** Analytics lists every finished test with its first-try accuracy and how each part went.
- **ELO rating:** your rating moves with your first ranked attempt at each question. It shows your weakest
  categories and runs a spaced-repetition Review Lab that reviews each miss with a different part built the same way (labels in `_build/methods.py`).
- When a block is finished, its page shows the fastest way to build each part (written in `_build/guides.txt`, loaded from `data/guides.js`). Guides for tournament parts describe features and leave out nearly all sizes.
- **CAD Academy:** 37 short lessons with step-by-step Onshape instructions, practice questions and a quiz.
  Together they cover every technique used in the calendar's tests.
- **Claude tutor:** optional. It needs your own Anthropic API key, which stays in your browser.
- **Accounts:** username and password accounts saved by the included server, so progress follows you
  between browsers and devices.

## Run it

You need [Python 3.8+](https://www.python.org/downloads/). Nothing else is required to run the site.

```
git clone <this repository>
cd <the folder>
python server.py
```

Then open <http://localhost:8766> and create an account.

- `python server.py --port 9000` uses another port.
- `python server.py --host 0.0.0.0` lets other devices on your network (a teammate's laptop, your phone)
  use it at `http://<your computer's address>:8766`. It's plain HTTP, so only do this on a network you trust.

Accounts and progress are saved in `server_data/`, next to `server.py`. Back that folder up to keep
everyone's progress. Passwords are stored only as salted PBKDF2-SHA256 hashes. The `server_data/` folder is
in `.gitignore`, so it never gets committed.

### Without the server

The site also works as plain static files: GitHub Pages, any static host, or opening `index.html`
directly. In that mode there's no account server. The site falls back to browser-only profiles with no
password, kept in that browser's localStorage. **Settings → Export / Import progress** moves progress
between browsers.

## Deploy on Vercel

The site is plain static files (the generated HTML, `assets/` and `data/`), so Vercel serves it with no build step:

1. Push this repository to GitHub.
2. On vercel.com: **Add New → Project**, import the repository, leave **Framework Preset** on *Other* and the build
   and output settings empty, then **Deploy**.

`vercel.json` pins the project to static hosting, and `.vercelignore` keeps `server.py`, the build tooling and
`server_data/` out of the upload. On Vercel there is no account server, so profiles and progress are saved in each
visitor's browser (the Account page says so). Tournament PDF packets aren't in the repository (they're copyrighted);
session pages link to the drawings online instead.

To change the content, edit `_build/build.py` or `_build/content.py`, run `python _build/build.py` locally, commit the
regenerated pages and push: Vercel redeploys on every push.

## Online accounts (Supabase)

On Vercel there is no `server.py`, so out of the box profiles live in each browser. With a free
[Supabase](https://supabase.com) project, people sign in with an email and password instead, and their progress
is saved online: it follows them to any device and survives clearing the browser.

1. Create a free account at supabase.com and a **New project** (any name; pick a region near you; save the
   database password somewhere, the site never needs it).
2. **SQL Editor → New query**: paste all of [`supabase/setup.sql`](supabase/setup.sql) and click **Run**.
   It creates the progress table, locked so each person can only read their own.
3. **Authentication → URL Configuration**: set **Site URL** to your Vercel address
   (for example `https://engineering-cad-practice.vercel.app`). Confirmation and reset-password emails link there.
4. **Project Settings → API** (or the **Connect** button): copy the **Project URL** and the **publishable**
   (or `anon` public) key into [`assets/cloud-config.js`](assets/cloud-config.js). Never use the secret /
   `service_role` key: the site doesn't need it, and it would give anyone full access.
5. Commit and push. Vercel redeploys, and the Account page now offers **Sign in**.
6. Accounts are made in Supabase, not on the site: **Authentication → Users → Add user**. Turn off
   **Allow new users to sign up** under **Authentication → Sign In / Providers**.

Good to know:
- Free projects pause after about a week with no visitors. Nothing is lost: open the project on supabase.com and
  click **Restore**.
- Run locally with `python server.py`, the site keeps using `server.py` accounts; Supabase is used everywhere
  `server.py` isn't running. Move progress between them with **Export / Import progress** on the Settings page.
- Your Claude API key is never uploaded.

## Tournament drawings

Invitational drawing packets belong to the tournaments that wrote them, so this repository doesn't include
them (`_build/src/` and `pdf/` are ignored). Every test still works through its Onshape documents and
answer keys. Where a test is drawn in a PDF packet, its session page says which file to download and
where to save it:

1. Get the packet. Each test's session page links to a public copy: the official practice-test folders on
   soinc.org, the drawing tabs of a public Onshape document, or the Science Olympiad
   [Test Exchange](https://scioly.org/tests) (free scioly.org account). These sources are listed in `ONLINE` in `_build/build.py`.
2. Save it in `_build/src/` under the name the session page shows, for example `_build/src/atx.pdf`.
3. Rebuild (below).

Tests that live in Onshape can show a packet too: save the assembly and part drawings as one PDF at
`_build/src/pk_<test id>.pdf` (for example `pk_mason.pdf`) and rebuild. Without it, the page links to each drawing in Onshape.

**PDFs on the hosted site.** [`supabase/drawings.sql`](supabase/drawings.sql) creates a private storage bucket that only
the accounts existing when it runs can read. While one of them is signed in, every test page shows its PDF through a link
that expires after a few hours; everyone else sees a **Sign in** button and the public source links. To fill the bucket,
set `uploader = true` for your row in `packet_access` (SQL Editor), serve this folder with
`python -m http.server 8792 --bind 127.0.0.1`, sign in there, open `_build/upload.html`, then set it back to `false`.

Practice Exam Library tests, Weekday Weekend, Model Mania and the Onshape speed challenge are linked from
their original sites, not copied.

## Change or rebuild the site

The pages are generated. Edit the sources in `_build/`, then rebuild:

```
pip install -r requirements.txt     # PyMuPDF, only needed for rebuilding
python _build/build.py
```

- `_build/build.py`: tests, practice parts, the calendar planner and every page writer.
- `_build/content.py`: Academy lessons and quizzes, Practice Exam Library answer keys, resources.
- `assets/`: the engine (`core.js`), page scripts (`app.js`, `pages.js`, `tutor.js`) and `style.css`.
- `server.py`: the web server and account API (standard-library Python).

`_build/README.txt` explains how the calendar, ratings and spoiler protection work.

## License

The site's code and written content are under the [MIT License](LICENSE). Tournament drawings, Practice
Exam Library documents, Weekday Weekend and Model Mania drawings belong to their own authors and aren't
covered: this project only links to them.

## Privacy

- Progress is stored on the server you run (or in your browser without one).
- The Claude tutor sends your question straight from your browser to Anthropic with your own API key. That
  key is never sent to the server or included in exports.
- No analytics and no third-party trackers.
