# IELTS Writing Test App

A small Django app I built for my own IELTS Writing practice. It gives me
full mock tests with a timer like the real exam, and marks my essays with
Google Gemini acting as the examiner.

I am preparing for IELTS while studying Computer Engineering, so I wanted
something simple that I can open, write under time pressure, and get
feedback on straight away. That is basically what this is.

## What it does

- **8 mock tests** - 6 Academic, 2 General Training. Each one is Task 1 +
  Task 2 in 60 minutes, with task tabs, word counts and autosave.
- **Diagrams drawn in code** - line graph, bar chart, pie charts, table,
  process diagram and before/after maps, all rendered as SVG from data in
  `writing/questions.py`. No image files needed.
- **Practice mode** - single Task 1 (20 min) or Task 2 (40 min) from the
  question bank, if I do not have a full hour.
- **AI marking** - on submit, the AI marks each task like an examiner
  using the official IELTS Writing band descriptors (updated May 2023):
  overall band, feedback for each of the four categories (what the band
  means, evidence from my answer, what limits the band, and how to move
  up), strengths, priority fixes, a checklist, sentence corrections and
  vocabulary upgrades. For mocks, Task 2 counts double, same as the
  real test.
- **Band 9 answer button** - on the result page, one press rewrites my
  own answer at Band 9 level (keeping my ideas) with notes on what was
  upgraded. It is saved, so viewing it again does not call the AI again.
- **Dashboard and history** - latest / average / best band, a small
  progress chart, target band setting, and every past attempt saved.
- **Optional PIN lock** - if `APP_PIN` is set, the app asks for a PIN once
  per session. Useful because the Render URL is public and I do not want
  strangers using my Gemini quota.

All questions are written for this app in IELTS style. They are not copied
from Cambridge books or official papers.

## Run it locally

```bash
git clone <this-repo>
cd ielts-writing-app
python -m venv venv
source venv/bin/activate        # on Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Then open http://127.0.0.1:8000

Locally it uses SQLite, so there is nothing else to set up. AI marking
needs a Gemini API key (free from Google AI Studio):

```bash
export GEMINI_API_KEY=your-key-here
python manage.py runserver
```

Without the key the app still works - attempts are saved, they just do
not get marked.

## Deploy on Render + Supabase

I host the app on Render's free tier, but Render's free Postgres database
expires after 30 days. So the database lives on Supabase (free Postgres)
and Render only runs the web service. The app reads the database from one
environment variable, `DATABASE_URL`. Full notes are in
`SUPABASE_DATABASE_SETUP.md`; short version:

1. Create a free project on [Supabase](https://supabase.com) (Singapore
   region is closest to Nepal). Set a database password and keep it safe.
2. In Supabase, click **Connect** and copy the **Transaction pooler**
   connection string (port 6543). Put your password in it.
3. On [Render](https://render.com), create a **Web Service** from this
   GitHub repo. The included `render.yaml` already has the build and
   start commands:
   - Build: `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate --noinput`
   - Start: `gunicorn config.wsgi:application`
4. In Render, open **Environment** and set the variables from the table
   below. `DATABASE_URL` is the Supabase string from step 2.
5. Deploy. Migrations run during the build, so the tables are created in
   Supabase automatically.

Two free-tier things to know: Render free services sleep after inactivity
(first load can take about a minute), and Supabase free projects pause
after about a week without use (one click in the dashboard wakes it).

## Environment variables

| Variable | Needed | What it does |
| --- | --- | --- |
| `DATABASE_URL` | On Render | Supabase Postgres connection string. Leave unset locally for SQLite. |
| `SECRET_KEY` | On Render | Long random string for Django. |
| `DEBUG` | No | `True` locally (default), `False` on Render. |
| `GROQ_API_KEY` | For marking | Groq key from console.groq.com. Tried first. |
| `GEMINI_API_KEY` | For marking | Google Gemini key from AI Studio. Backup if Groq fails. |
| `GEMINI_MODEL` | No | Defaults to `gemini-2.5-flash`. |
| `APP_PIN` | No | If set, locks the app behind a PIN. |

See `.env.example` for a template. Never commit real keys or the database
password to GitHub.

## Project structure

```
config/            Django project settings and URLs
writing/
  questions.py     mock tests + practice question bank (data only)
  diagrams.py      turns diagram data into SVG figures
  marking.py       Gemini examiner prompt + JSON parsing
  models.py        Attempt and UserSettings
  views.py         dashboard, exam, result, history, settings
  templates/       plain Django templates
  static/          one CSS file, one JS file (timer/autosave)
render.yaml        Render deployment config
```

## Notes for future me

- To add a new mock, copy one entry in `writing/questions.py` and change
  the prompt and diagram data. Nothing else needs touching.
- Marking quality depends on the Gemini model. If bands look too generous
  or too strict, adjust the prompt in `writing/marking.py`.
- Drafts autosave to the browser and to the database every 20 seconds, so
  a crash or a sleeping Render service should not lose an essay.


## Personal Cambridge book workspace

Open **My Cambridge books** from the navigation. Volumes 1–21 have four
practice slots with separate Listening, Reading, Writing and Speaking
workspaces. The user's own PDF and matching licensed audio are opened
locally in the browser; they are not uploaded to Render or committed to
this repository. Page hints are available for the supplied editions of
Books 19 and 21; enter the page manually for other editions. The
objective answer sheet accepts a locally pasted or imported 40-answer
key, including slash-separated alternatives and paired answers in
either order (e.g. 21&22: B, D). Private key-pack JSON may use
{"tests":{"21-1":{"listening":{"key":"1. example\\n..."}}}}.
Writing uses the existing AI settings, saves attempts in the existing
history and supports the existing Band 9 feature. Enter the original
question and chart data as text for accurate AI assessment; the AI
cannot see the locally displayed PDF. Speaking recordings can be
played back/downloaded; transcript feedback does not invent a
pronunciation or overall Speaking band. Local drafts are per browser.
Official free sample and Cambridge One links are in the library.

The existing independently authored four-skill mocks remain available.
No new environment variables or database migration is required.

A private study pack may also supply task prompts and diagram reference facts:
`{"tests":{"21-1":{"writing":{"prompt1":"...","chart_data":"...","prompt2":"..."},"speaking":{"prompt":"..."}}}}`.
Import once on My Cambridge books; question/answer content remains in browser
storage. A remembered PDF is kept in browser IndexedDB (remove using the
Forget saved PDF button). The browser may evict saved files; retain originals.


## Organized private study pack workflow

The Cambridge library now selects one volume and shows its four tests, with
skill filters and separate simulation/practice entry points. Install a
prepared ZIP (uncompressed ZIP entries, manifest.json schema 2, local PDF
and JPEG assets) once through Content setup. Question papers and exact
Writing task images open automatically; matching answer keys are prefilled
where supplied. The prepared ZIP is a private learner artifact, never
committed to this public repository. Additional books can be selected
together as PDF files. Authorized audio can be imported in bulk with names
such as b19-t1-part1.mp3 and is saved locally per test. Authorized YouTube
videos can be saved in practice mode using the visible embedded player; no
audio is extracted or downloaded from YouTube. The official IELTS tutorial
and Cambridge free sample resource are linked separately, not presented as
book-specific recordings.

An optional explicit Gemini image-reading action uses GEMINI_API_KEY and
GEMINI_MODEL already configured on Render to transcribe both original writing
images and extract chart facts. Review its output against the original.
Existing text AI providers and writing marking are unchanged. No new
database migration or required environment variable.
