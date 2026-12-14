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

Choose a book, then start one skill, selected Reading/Listening/Speaking parts or a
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

### Guided Speaking studio

Speaking opens with an English examiner-voice preview, a three-second
microphone test with playback, and recording or typed-practice choices.
Microphone access follows an explicit learner action. Optional live
transcription may use the browser's speech service and can be left off.

An optional hands-free interview advances after detected speech followed by
five, seven or ten seconds of silence (at least seven for the long turn).
The microphone sample estimates background noise before checking speech.
Initial silence or a single brief noise does not complete an answer. Sound
confirmation, a live input meter and examiner volume support setup, while
the manual Finish control remains available when level detection cannot be
used. These turn-taking rules support rehearsal and are not official exam
timing requirements.

Practice accepts any of the three parts and an optional 10- or 13-minute
limit. The 13-minute simulation includes all three parts, a virtual examiner,
one question at a time, one minute of cue-card preparation and a long turn of
up to two minutes. Part 1 and Part 3 use rehearsal pacing windows within
their phase budgets; these are not official fixed limits per question.
Prompts finish before answer recording begins. Text practice remains
available when a microphone or speech service is unavailable.

The review screen offers playback, transcript correction, per-answer audio
downloads and a transcript download. Practice also permits another take.
Drafts and recordings are scoped to the learner and the sitting, with
resume controls after an interruption. Local audio uses IndexedDB. A failed
write is reported and is never labelled as a saved recording. Clearing
browser data, using another browser profile or changing devices can make
recordings unavailable; download important clips before leaving.

Only transcripts, preparation notes and bounded clip metadata are saved to
the account; the app does not upload the audio files. Saved Speaking
results can replay matching local recordings and request or retry language
feedback after transcript editing. Repeated submission of the same sitting
does not create another attempt or another initial AI request. A reused
sitting ID cannot be attached to a different full-test context.

### Exam tools and progress

The shared toolbar provides text-size controls, focus mode and fullscreen.
Reading and Listening have persistent question flags and a review grid.
Exact-text highlighting covers Reading passages, objective question text
and Writing prompt prose while preserving line breaks. Writing includes
local planning notes; Listening includes volume control. These controls
leave answer fields, diagrams and audio intact.

Practice can use an optional countdown for Reading or Listening. Listening
starts a timed practice countdown when speech begins. With a selected time
limit, objective answers submit when it expires; Speaking opens its review
screen first. No-limit practice retains an elapsed-time display.

Reading and Listening results break down the actual sitting by question
type and part, identify unanswered questions and offer all/missed/blank/
correct answer filters plus a CSV answer-review download. History combines all four skills with
book, skill, mode, status and text filters. Every result and history query
is scoped to the signed-in learner.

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

Migration `0008_speaking_session_identity` adds an optional client sitting
identifier and a partial unique constraint for non-empty identifiers.
Earlier attempts keep their existing identifiers and results.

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
node --test writing/tests_js/*.test.cjs
```

Release tests check all 80 stored payloads against their builders, all 6,400
objective keys, all book/skill pages, authentication and result ownership,
selected-part saving, simulation answer visibility and the full four-skill
submission flow. AI calls are mocked in workflow tests, so those checks do
not assess a live provider's grading.

Speaking workflow tests also exercise selected-part alignment, duplicate
submissions, full-test conflicts, malformed metadata, audio-only attempts,
feedback retry and ownership. Browser-module checks use deterministic
media and storage fakes to cover recording races, cleanup, persistence,
timing rules and safe highlight restoration. These automated checks do not
replace a learner's microphone and headphone check on their own device.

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
