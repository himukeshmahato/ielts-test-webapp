# IELTS Django app — Supabase database wiring (for Render free hosting)

Render's free Postgres expires after 30 days, so the database lives on
Supabase (free Postgres) and the Django app on Render connects to it
through one environment variable: `DATABASE_URL`.

## 1. requirements.txt (add these)

```
dj-database-url
psycopg[binary]
gunicorn
whitenoise
```

## 2. settings.py — database block

```python
import os
import dj_database_url

DATABASES = {
    "default": dj_database_url.config(
        default="sqlite:///db.sqlite3",   # local development fallback
        conn_max_age=0,                    # required for Supabase pooler (transaction mode)
        ssl_require=True,                  # Supabase requires SSL
    )
}
```

Locally (no DATABASE_URL set) it uses SQLite. On Render, DATABASE_URL
points to Supabase Postgres. Same code, no changes needed.

Also for Render:
```python
ALLOWED_HOSTS = [".onrender.com", "localhost", "127.0.0.1"]
STATIC_ROOT = BASE_DIR / "staticfiles"
MIDDLEWARE.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")
```

## 3. Where DATABASE_URL comes from (Supabase)

Supabase dashboard -> your project -> Connect (top bar) -> 
"Connection string" -> URI tab. Use the **Transaction pooler** string
(port 6543), it looks like:

```
postgresql://postgres.<project-ref>:<YOUR-DB-PASSWORD>@aws-0-<region>.pooler.supabase.com:6543/postgres
```

Replace `<YOUR-DB-PASSWORD>` with the database password you set when
creating the project. Never paste this full string into chat — it
contains your password. It goes only into Render's environment settings.

## 4. Render setup (free web service)

- Build command: `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate --noinput`
- Start command: `gunicorn <project>.wsgi:application`
- Environment variables:
  - `DATABASE_URL` = the Supabase pooler URI from step 3
  - `SECRET_KEY` = a long random string
  - `GEMINI_API_KEY` = your Gemini key (for AI marking)
  - `DEBUG` = `False` (read it in settings.py)

## 5. Notes

- Supabase free tier: 500 MB database, project pauses after ~1 week of
  no activity (one click in the dashboard wakes it). Fine for this app.
- Region: Singapore (ap-southeast-1) is closest to Nepal.
- Migrations run on every Render deploy (build command above), so new
  models create their tables in Supabase automatically.
