"""
Django settings for the IELTS Writing Test App.

Everything secret or environment-specific comes from environment
variables, so the same code runs on my laptop (SQLite, debug on) and
on Render (Supabase Postgres, debug off) without changes.
"""

import os
from pathlib import Path

import dj_database_url

BASE_DIR = Path(__file__).resolve().parent.parent


def env(name, default=""):
    return os.environ.get(name, default)


# SECURITY WARNING: keep the secret key used in production secret!
# The fallback is only so local dev runs out of the box. On Render,
# set a real SECRET_KEY in the dashboard.
SECRET_KEY = env("SECRET_KEY", "dev-only-key-change-me-on-render")

DEBUG = env("DEBUG", "True").lower() in ("1", "true", "yes")

ALLOWED_HOSTS = [
    ".onrender.com",
    "ielts.mukeshmahato369.com.np",
    "localhost",
    "127.0.0.1",
]
# Extra hosts can be added as a comma-separated env var if needed.
extra_hosts = env("ALLOWED_HOSTS")
if extra_hosts:
    ALLOWED_HOSTS += [h.strip() for h in extra_hosts.split(",") if h.strip()]

# Render terminates HTTPS at its proxy, so trust the forwarded header.
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
CSRF_TRUSTED_ORIGINS = [
    "https://*.onrender.com",
    "https://ielts.mukeshmahato369.com.np",
]


INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "writing",
]

MIDDLEWARE = [
    # Outermost, so it also logs PIN redirects and 404s. No-op unless
    # SOC_INGEST_URL and SOC_TOKEN are set (see writing/soc_middleware.py).
    "writing.soc_middleware.SocLogMiddleware",
    "django.middleware.security.SecurityMiddleware",
    # WhiteNoise serves the CSS/JS in production, no separate static host.
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    # Optional PIN gate (only active when APP_PIN is set).
    "writing.middleware.PinGateMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"


# Database: Supabase Postgres on Render, SQLite on my laptop.
# Render's free Postgres expires after 30 days, which is why the real
# database lives on Supabase and is passed in as DATABASE_URL.
DATABASE_URL = env("DATABASE_URL")
if DATABASE_URL:
    DATABASES = {
        "default": dj_database_url.parse(
            DATABASE_URL,
            # conn_max_age=0 is needed for Supabase's transaction pooler,
            # and Supabase requires SSL.
            conn_max_age=0,
            ssl_require=True,
        )
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }


AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]


LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kathmandu"
USE_I18N = True
USE_TZ = True


STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
# Compressed + hashed file names in production. In DEBUG, WhiteNoise
# still serves from the app folders, so runserver just works.
STORAGES = {
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# --- App-specific settings -------------------------------------------------

# AI marking. Two providers are supported; set either key (or both).
# Groq is tried first when both are set because it is fast and the
# free tier is generous. Set AI_PROVIDER=gemini or groq to force one.
GEMINI_API_KEY = env("GEMINI_API_KEY")
GEMINI_MODEL = env("GEMINI_MODEL", "gemini-2.5-flash")
GROQ_API_KEY = env("GROQ_API_KEY")
# llama-3.3-70b-versatile was shut down on Groq free/developer
# tiers in Aug 2026; gpt-oss-120b is Groq's named replacement.
GROQ_MODEL = env("GROQ_MODEL", "openai/gpt-oss-120b")
OPENROUTER_API_KEY = env("OPENROUTER_API_KEY")
OPENROUTER_MODEL = env(
    # The old llama-3.3 :free slug is no longer free; openrouter/free
    # always routes to a currently-available free model.
    "OPENROUTER_MODEL", "openrouter/free"
)
AI_PROVIDER = env("AI_PROVIDER", "auto")

# Optional PIN. If set, the app asks for it once per browser session.
# Useful on the public Render URL so strangers cannot burn API quota.
APP_PIN = env("APP_PIN")

# SOC log shipping: every request is POSTed (background thread,
# fail-safe) to the SOC server on my Instabox machine, which filters,
# enriches and LLM-classifies suspicious traffic. Leave unset locally.
SOC_INGEST_URL = env("SOC_INGEST_URL")
SOC_TOKEN = env("SOC_TOKEN")
# Extra usernames/emails allowed to open the /soc/ dashboard, comma
# separated. Staff and the first registered account always can.
# Default to my own account: the first registered account was a test
# account, so without this my real login gets a 403 on /soc/.
SOC_DASHBOARD_USERS = env("SOC_DASHBOARD_USERS") or "mukeshmahato"


# Login: landing page is public, everything else needs an account.
LOGIN_URL = "/login/"
LOGIN_REDIRECT_URL = "/dashboard/"
LOGOUT_REDIRECT_URL = "/"
from .settings_append import *
