"""Persistent cache backed by the same Supabase Postgres used by Django.

Store discovered titles and authorized, sanitized article-body fragments.
Never store or render a complete publisher page, scripts, or generated fallback text.
"""
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
import logging

from django.db.models import Q
from django.utils import timezone

from .models import TipSourceCache
from . import tip_source as source
from .tip_article import parse_full_article, sanitize_html

log = logging.getLogger(__name__)
INDEX_TTL = timedelta(hours=6)
FAILURE_TTL = timedelta(minutes=15)
CLAIM_TTL = timedelta(minutes=2)
VERSION = "source-v1:"


def _key_index(skill):
    return VERSION + "index:" + skill.lower()


def _key_article(url):
    return "source-v3:article:" + source.article_id(url)


def _claim(row):
    now = timezone.now()
    return TipSourceCache.objects.filter(key=row.key).filter(
        Q(next_fetch_at__isnull=True) | Q(next_fetch_at__lte=now)
    ).update(next_fetch_at=now + CLAIM_TTL) == 1


def _save(row, payload, ttl):
    now = timezone.now()
    TipSourceCache.objects.filter(key=row.key).update(
        payload=payload, fetched_at=now, next_fetch_at=now + ttl,
    )


def _defer(row):
    TipSourceCache.objects.filter(key=row.key).update(next_fetch_at=timezone.now() + FAILURE_TTL)


def _entries(row):
    entries = row.payload.get("entries", []) if isinstance(row.payload, dict) else []
    result = []
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        url = source.article_url(entry.get("url"))
        title = entry.get("title")
        if not url or not isinstance(title, str) or not title.strip():
            continue
        tags = source.tags_for(url, title)
        if not tags:
            continue
        result.append({"id": source.article_id(url), "title": title,
                       "url": url, "skill": tags[0], "tags": tags})
    return result


def cached_index():
    entries = {}
    keys = [_key_index(skill) for skill in source.CATEGORY_PATHS]
    for row in TipSourceCache.objects.filter(key__in=keys):
        for entry in _entries(row):
            entries[entry["url"]] = entry
    return list(entries.values())


def refresh_index():
    """Refresh missing or stale category pages, retaining previously seen URLs.

    Database leases prevent duplicate fetches across concurrent requests.
    Source failures preserve cached entries rather than fabricating content.
    """
    rows = []
    for skill in source.CATEGORY_PATHS:
        row, _ = TipSourceCache.objects.get_or_create(key=_key_index(skill))
        if _claim(row):
            rows.append((skill, row))
    if not rows:
        return cached_index()
    try:
        rules = source.robots_rules()
    except Exception as exc:
        log.warning("Source tips index unavailable: %s: %s", type(exc).__name__, str(exc)[:200])
        for _, row in rows:
            _defer(row)
        return cached_index()

    def load(skill):
        try:
            return source.discover(skill, rules)
        except Exception as exc:
            log.warning("Source tips category %s unavailable: %s: %s", skill, type(exc).__name__, str(exc)[:200])
            return None

    # Bounded network concurrency; no ORM connections opened in threads.
    with ThreadPoolExecutor(max_workers=3) as pool:
        jobs = [(row, pool.submit(load, skill)) for skill, row in rows]
        for row, job in jobs:
            incoming = job.result()
            if incoming is None:
                _defer(row)
                continue
            # Keep older real source titles even if the publisher's first
            # listing page has since rolled forward.
            merged = {entry["url"]: entry for entry in _entries(row)}
            for entry in incoming:
                merged[entry["url"]] = entry
            _save(row, {"entries": list(merged.values())}, INDEX_TTL)
    return cached_index()


def get_excerpt(entry):
    """Cache-first. Fetch an individual publisher page only on a cache miss."""
    url = source.article_url(entry["url"])
    if not url:
        return {"state": "unavailable"}
    row, _ = TipSourceCache.objects.get_or_create(key=_key_article(url))
    payload = row.payload if isinstance(row.payload, dict) else {}
    if (row.fetched_at and payload.get("url") == url
            and payload.get("title") == entry["title"]
            and "excerpt" in payload):
        return {"state": "cached", "excerpt": payload["excerpt"],
                "excerpt_truncated": bool(payload.get("excerpt_truncated")),
                "structure": payload.get("structure", {}),
                "table_preview": payload.get("table_preview", [])}
    if not _claim(row):
        return _legacy_excerpt(entry) or {"state": "retry", "retry_after": 5}
    try:
        parsed = source.parse_article(source.fetch_html(url), url, entry["title"])
        result = {"url": url, "title": entry["title"], **parsed}
        _save(row, result, INDEX_TTL)
        return {"state": "fetched", **parsed}
    except Exception as exc:
        log.warning("Source tip excerpt unavailable for %s: %s: %s", source.article_id(url), type(exc).__name__, str(exc)[:200])
        _defer(row)
        return _legacy_excerpt(entry) or {"state": "unavailable"}


def _legacy_excerpt(entry):
    row = TipSourceCache.objects.filter(key="source-v2:article:" + source.article_id(entry["url"]),
                                       fetched_at__isnull=False).first()
    if row and isinstance(row.payload, dict):
        payload = row.payload
        if payload.get("url") == entry["url"] and payload.get("title") == entry["title"] and payload.get("excerpt"):
            return {"state": "cached", "excerpt": payload["excerpt"],
                    "excerpt_truncated": bool(payload.get("excerpt_truncated")), "structure": {}}
    return None


def _full_article_key(url):
    # Older preview records are deliberately not used as complete articles.
    return "source-v4:article:" + source.article_id(url)


def get_article(entry):
    """Cache the complete authorized body on first open; never fall back to a truncated preview."""
    url = source.article_url(entry.get("url"))
    title = entry.get("title")
    if not url or not isinstance(title, str) or not title.strip():
        return {"state": "unavailable"}
    row, _ = TipSourceCache.objects.get_or_create(key=_full_article_key(url))
    payload = row.payload if isinstance(row.payload, dict) else {}
    if (row.fetched_at and payload.get("url") == url and payload.get("title") == title
            and payload.get("format") == "sanitized-article-v1"
            and isinstance(payload.get("html"), str) and payload["html"].strip()):
        html = sanitize_html(payload["html"], url)
        if html.strip():
            return {"state": "cached", "html": html}
    if not _claim(row):
        return {"state": "retry"}
    try:
        parsed = parse_full_article(source.fetch_html(url), url, title)
        _save(row, {"url": url, "title": title, "format": "sanitized-article-v1", **parsed}, INDEX_TTL)
        return {"state": "fetched", "html": parsed["html"]}
    except Exception as exc:
        log.warning("Full source article unavailable for %s: %s: %s",
                    source.article_id(url), type(exc).__name__, str(exc)[:200])
        _defer(row)
        return {"state": "unavailable"}
