# IELTS Practice

A personal Django app for practising Listening, Academic Reading, Academic
Writing and Speaking. Open **Practice books** after signing in to start a
ready-to-use test. The default library does not require a PDF, audio file,
answer-key import or content-generation API.

## Original practice library

The collection has **20 Practice Books with four complete tests each**.
Stable identifiers keep attempts attached to the correct test.

| Skill | Content in the 80-test collection |
| --- | --- |
| Listening | 320 parts and 3,200 questions, keys and explanations. Parts 1 and 3 use two-person dialogue; Part 2 includes a labelled map; Part 4 is a short lecture. |
| Reading | 240 passages and 3,200 questions, keys and paragraph-based explanations. Tests have 13, 13 and 14 questions across three passages. |
| Writing | 80 Task 1 diagrams and 80 Task 2 prompts: 14 line graphs, 14 bar charts, 13 pie-chart tasks, 13 tables, 13 processes and 13 pairs of maps. |
| Speaking | 80 three-part tests, each with nine interview questions, one cue card and six discussion questions. |

All new content is independently authored for this app. Reading and
Listening use fictional case studies and structured scenario variations;
these are practice materials, not published research or official papers.
Reading has 60 topic profiles developed through four study approaches.
Writing essay prompts and Speaking cue cards are individually authored.
The material has not been calibrated against real examination difficulty.

Choose a book, then start one skill, selected Reading/Listening parts or a
complete Listening → Reading → Writing → Speaking sitting. Practice mode
allows answer checks, explanations and Listening transcripts. Simulation
hides these checks and uses a countdown. Existing attempts, account settings,
AI providers and earlier practice tests remain available.

### Listening playback

Original scripts are read with the browser's **synthetic English voices**.
Two voice selectors and a preview let the learner choose voices for the two
speakers. With only one installed voice, the app uses two pitch settings and
explains that limitation. If English speech is unavailable, the app displays
setup guidance; transcripts remain available in practice mode.

Practice supports replay, speed changes and part selection. Simulation plays
parts in order, starts the timer when speech actually begins and preserves
progress across a reload. It allows resuming an interrupted sentence but
does not replay completed parts. Speech quality and accents depend on the
browser and operating system. These are not recorded human voices.

### Scoring, feedback and saved work

Reading and Listening check answers against supplied keys, including answer
alternatives and completion word limits. Displayed bands are approximate
practice estimates. Scores for selected parts are scaled and labelled.

Writing retains AI feedback, word counts, timer, autosave, history and the
model-answer feature. The AI receives exact chart values, process steps and
map reference facts alongside each prompt. A saved attempt remains available
if the provider is unavailable. Feedback requires a configured AI provider;
the question library does not.

Speaking supports recording and transcript-based feedback. Text alone does
not support a pronunciation score or a valid overall Speaking band. The app
therefore does not invent those scores or a complete four-skill overall band.

## Run locally

```bash
git clone https://github.com/himukeshmahato/ielts-test-webapp.git
cd ielts-test-webapp
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

On Windows, activate with `.venv\Scripts\activate`. Open
<http://127.0.0.1:8000> and sign in or create an account. Without
`DATABASE_URL`, Django uses local SQLite. No private credentials are bundled.

## Persistent storage and deployment

Render runs Django and Supabase supplies Postgres through the existing
`DATABASE_URL`. The build command is:

```bash
pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate --noinput
```

The start command is `gunicorn config.wsgi:application`.

Migration `0006_original_practice_bank` creates the bank table and restricts
it to the Django backend. On Postgres it enables row-level security and
revokes direct access from `PUBLIC`, `anon` and `authenticated` roles.
Migration `0007_seed_original_practice` loads all 80 complete payloads from a
frozen compressed fixture and verifies their SHA-256 hashes. The migration
makes no AI or external content requests. Existing account and attempt
records are not rewritten.

The app reads persisted content with a five-minute cache. Deterministic
bundled builders also support an empty local development bank. Updates to a
published bank require a new revision and data migration; do not overwrite
the frozen v1 fixture after release.

### Configuration

| Variable | Purpose |
| --- | --- |
| `DATABASE_URL` | Production Postgres connection string; omit for local SQLite. |
| `SECRET_KEY` | Production Django secret. |
| `DEBUG` | Set `False` in production. |
| `ALLOWED_HOSTS` | Optional additional comma-separated host names. |
| `APP_PIN` | Optional session PIN gate in addition to account sign-in. |
| `GROQ_API_KEY`, `GEMINI_API_KEY`, `OPENROUTER_API_KEY` | Existing optional AI marking providers. |
| `GROQ_MODEL`, `GEMINI_MODEL`, `OPENROUTER_MODEL` | Optional model selections for those providers. |
| `AI_PROVIDER` | Existing provider selection; user providers are also available in Settings. |

See `.env.example` and `SUPABASE_DATABASE_SETUP.md` for existing setup notes.
Keep real secrets out of source control.

## Validation

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py validate_original_bank --database
python manage.py test writing
node --check writing/static/writing/original-listening.js
node --check writing/static/writing/original-library.js
node --test writing/tests_js/original_listening.test.cjs
```

Release tests check all 80 stored payloads against their builders, all 6,400
objective keys, all book/skill pages, authentication and result ownership,
selected-part saving, simulation answer visibility and the full four-skill
submission flow. AI calls are mocked in workflow tests, so those checks do
not assess a live provider's grading.

## Main files

| Path | Responsibility |
| --- | --- |
| `writing/original_bank.py` | Stable identifiers, validation and durable content access. |
| `writing/original_listening.py` | Original scripts, maps, questions and keys. |
| `writing/original_reading.py`, `writing/original_reading_data.py` | Reading topics, passages, questions and keys. |
| `writing/original_writing.py`, `writing/original_speaking.py` | Writing and Speaking tasks. |
| `writing/data/original-bank-v1.json.gz` | Frozen database seed for the first release. |
| `writing/diagrams.py` | Exact diagrams rendered as SVG or HTML tables. |
| `writing/skill_views.py`, `writing/views.py` | Library, tests, marking, attempts and results. |
| `writing/static/writing/original-listening.js` | Two-speaker synthetic playback and progress. |

The optional older personal-file workspace remains at `/private-files/`,
with existing local browser data and deep links preserved. It is separate
from the default ready-to-use practice collection.
