"""Read public source metadata and a bounded quotation. Never generate prose."""
from datetime import datetime
import hashlib
import re
import time
from urllib.error import HTTPError
from urllib.parse import urljoin, urlsplit, urlunsplit
from urllib.request import Request, HTTPRedirectHandler, build_opener
from urllib.robotparser import RobotFileParser

from bs4 import BeautifulSoup

ORIGIN = "https://ieltsonlinetests.com"
CATEGORY_PATHS = {
    "Listening": "/listening-tips",
    "Reading": "/reading-tips",
    "Writing": "/writing-tips",
    "Speaking": "/speaking-tips",
    "Grammar": "/ielts-grammar",
}
CATEGORIES = tuple(CATEGORY_PATHS) + ("Vocabulary",)
USER_AGENT = "IELTSPracticeStudioSourceReader/1.0"
MAX_BYTES = 3_000_000
TIMEOUT = 4
_robots = None
_robots_expiry = 0


class SourceUnavailable(Exception):
    pass


def clean(value):
    return " ".join(str(value or "").split())


def safe_url(href, base=ORIGIN):
    try:
        u = urlsplit(urljoin(base, str(href or "")))
        if (u.scheme != "https" or u.netloc not in
                ("ieltsonlinetests.com", "www.ieltsonlinetests.com")
                or u.username or u.password or "%" in u.path
                or ".." in u.path.split("/") or "\\" in u.path):
            return None
        if u.path != "/robots.txt" and not re.fullmatch(r"/[A-Za-z0-9_/-]*", u.path):
            return None
        return urlunsplit(("https", "ieltsonlinetests.com", u.path.rstrip("/") or "/", u.query, ""))
    except (ValueError, TypeError):
        return None


def article_url(href, base=ORIGIN):
    url = safe_url(href, base)
    if not url:
        return None
    u = urlsplit(url)
    pieces = u.path.strip("/").split("/")
    if len(pieces) != 2 or not re.fullmatch(r"[A-Za-z0-9_-]+", pieces[1]):
        return None
    if not any(path.strip("/") in pieces[0] for path in CATEGORY_PATHS.values()):
        return None
    return urlunsplit((u.scheme, u.netloc, u.path, "", ""))


def tags_for(url, title):
    first = urlsplit(url).path.strip("/").split("/")[0]
    tags = [name for name, path in CATEGORY_PATHS.items() if path.strip("/") in first]
    if re.search(r"\b(vocabulary|words|word list|word effectively|collocation|synonyms?)\b", title, re.I):
        tags.append("Vocabulary")
    return list(dict.fromkeys(tags))


def article_id(url):
    return hashlib.sha256(url.encode()).hexdigest()[:24]


class OriginRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = safe_url(newurl, req.full_url)
        if not target:
            raise SourceUnavailable("Source redirected outside the allowed publisher.")
        return super().redirect_request(req, fp, code, msg, headers, target)


def fetch_raw(url):
    url = safe_url(url)
    if not url:
        raise SourceUnavailable("Unapproved source URL.")
    request = Request(url, headers={"User-Agent": USER_AGENT,
                                     "Accept": "text/html, text/plain;q=0.9"})
    try:
        with build_opener(OriginRedirect()).open(request, timeout=TIMEOUT) as response:
            if not safe_url(response.geturl()):
                raise SourceUnavailable("Unexpected source destination.")
            content_type = response.headers.get_content_type()
            if content_type not in ("text/html", "text/plain", "application/xhtml+xml"):
                raise SourceUnavailable("Source returned an unsupported content type.")
            content = response.read(MAX_BYTES + 1)
            if len(content) > MAX_BYTES:
                raise SourceUnavailable("Source response was too large.")
            return content.decode(response.headers.get_content_charset() or "utf-8", errors="replace")
    except HTTPError:
        raise
    except (OSError, ValueError) as exc:
        raise SourceUnavailable("Publisher could not be reached.") from exc


def robots_rules():
    """Respect source rules. Never bypass a block, login or rate limit."""
    global _robots, _robots_expiry
    if _robots is not None and time.monotonic() < _robots_expiry:
        return _robots
    parser = RobotFileParser(ORIGIN + "/robots.txt")
    try:
        data = fetch_raw(ORIGIN + "/robots.txt")
        if "<html" in data[:500].lower():
            raise SourceUnavailable("Publisher robots rules unavailable.")
        parser.parse(data.splitlines())
    except HTTPError as exc:
        if exc.code != 404:
            raise SourceUnavailable("Publisher access rules unavailable.") from exc
        parser.parse(["User-agent: *", "Disallow:"])
    _robots = parser
    _robots_expiry = time.monotonic() + 3600
    return parser


def fetch_html(url, rules=None):
    rules = rules or robots_rules()
    if not rules.can_fetch(USER_AGENT, url):
        raise SourceUnavailable("Publisher does not permit this automated request.")
    try:
        return fetch_raw(url)
    except HTTPError as exc:
        raise SourceUnavailable("Publisher request unavailable.") from exc


def soup_for(html):
    soup = BeautifulSoup(html, "html.parser")
    for node in soup.select("script, style, noscript, iframe, nav, footer, form, aside"):
        node.decompose()
    return soup


def parse_listing(html, page_url):
    """Extract exact linked headings only; no descriptions or inferred titles."""
    soup = soup_for(html)
    found = {}
    for heading in soup.select("h1,h2,h3,h4,h5"):
        link = heading.find("a", href=True) or heading.find_parent("a", href=True)
        if not link:
            continue
        url = article_url(link["href"], page_url)
        title = clean(heading.get_text(" ", strip=True))
        if not url or not title or len(title) > 350:
            continue
        tags = tags_for(url, title)
        if not tags:
            continue
        found[url] = {"id": article_id(url), "url": url, "title": title,
                      "skill": tags[0], "tags": tags}
    return list(found.values())


def next_page(html, page_url):
    soup = BeautifulSoup(html, "html.parser")
    for node in soup.select('a[rel~="next"], .pager__item--next a, .pagination .next a, li.pager-next a'):
        url = safe_url(node.get("href"), page_url)
        if url and urlsplit(url).path == urlsplit(page_url).path and url != page_url:
            return url
    return None


def discover(skill, rules, max_pages=2):
    page_url = ORIGIN + CATEGORY_PATHS[skill]
    found = {}
    visited = set()
    # The first page is sufficient for newly published titles. Follow a
    # real publisher next link when available; never invent pagination.
    for _ in range(max_pages):
        if page_url in visited:
            break
        visited.add(page_url)
        html = fetch_html(page_url, rules)
        for entry in parse_listing(html, page_url):
            if skill in entry["tags"]:
                found[entry["url"]] = entry
        page_url = next_page(html, page_url)
        if not page_url:
            break
    if not found:
        raise SourceUnavailable("No matching publisher article headings were detected.")
    return list(found.values())


BODY_SELECTORS = (
    '[itemprop="articleBody"]', '.field--name-body', '.field-name-body',
    '.field--type-text-with-summary', '.field--type-text-long',
    '.article-body', '.article-content', '.post-content', '.blog-content',
    '.node__content .field--name-body', '.node-content .field-name-body',
    '.detail-content', '.content-detail', '.tip-content',
)


def parse_article(html, url, expected_title):
    """Return only an actual short quotation, or fail closed on unknown markup."""
    soup = soup_for(html)
    # Confirm this is the linked article, not a sign-in or error page.
    matches = [h for h in soup.select("h1,h2,h3,h4")
               if clean(h.get_text(" ", strip=True)).casefold() == clean(expected_title).casefold()]
    meta_title = soup.find("meta", attrs={"property": "og:title"})
    if not matches and (not meta_title or clean(meta_title.get("content")).casefold()
                        != clean(expected_title).casefold()):
        raise SourceUnavailable("Article heading could not be verified.")
    title = clean(matches[0].get_text(" ", strip=True)) if matches else clean(meta_title.get("content"))
    budget = max(0, min(20, 25 - len(title.split())))
    if not budget:
        return {"excerpt": "", "excerpt_truncated": False}
    body = next((soup.select_one(selector) for selector in BODY_SELECTORS
                 if soup.select_one(selector) is not None), None)
    if body is None and matches:
        body = matches[0].find_parent("article")
    if body is None:
        raise SourceUnavailable("Publisher article body could not be identified.")
    for node in body.select(".advertisement, .ads, .share, .social-share, .related-posts, .comments, .author, .article-meta"):
        node.decompose()
    for p in body.select("p, li"):
        text = clean(p.get_text(" ", strip=True))
        # Short boilerplate such as author/date is excluded. Only one
        # actual contiguous quotation is retained, never the full body.
        if len(text.split()) < 5 or re.match(r"^(share|read more|sign up|log in|copyright|subscribe)\b", text, re.I):
            continue
        words = text.split()
        return {"excerpt": " ".join(words[:budget]),
                "excerpt_truncated": len(words) > budget}
    raise SourceUnavailable("No suitable original article excerpt was detected.")
