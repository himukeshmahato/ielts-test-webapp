"""Authorized full article-body extraction; never mirror a complete page.

Permission to reproduce the publisher's educational material was confirmed by
the site operator. Keep the visible educational text and structure, not scripts,
ads, global navigation, tracking attributes, forms or executable content.
"""
import ipaddress
import re
from urllib.parse import urljoin, urlsplit

import nh3
from bs4 import BeautifulSoup

from . import tip_source as source

TAGS = {
    "article", "section", "div", "aside", "p", "span", "h1", "h2", "h3", "h4", "h5", "h6",
    "strong", "b", "em", "i", "u", "s", "del", "ins", "mark", "small", "sub", "sup",
    "br", "hr", "blockquote", "q", "pre", "code", "kbd", "samp", "abbr", "cite",
    "ol", "ul", "li", "dl", "dt", "dd", "table", "caption", "thead", "tbody", "tfoot",
    "tr", "th", "td", "colgroup", "col", "figure", "figcaption", "img", "a",
    "details", "summary", "ruby", "rt", "rp",
}
ATTRIBUTES = {
    "*": {"title", "lang", "dir", "style"},
    "a": {"href"}, "img": {"src", "alt", "width", "height"},
    "table": {"summary"}, "th": {"scope", "colspan", "rowspan", "abbr"},
    "td": {"colspan", "rowspan"}, "col": {"span"}, "colgroup": {"span"},
    "ol": {"start", "reversed", "type"}, "li": {"value"}, "details": {"open"},
}
DROP_CONTENT = {
    "script", "style", "noscript", "iframe", "object", "embed", "applet",
    "template", "form", "button", "input", "select", "textarea", "svg", "math",
    "nav", "footer", "link", "meta", "base",
}
REMOVE = (
    "script, style, noscript, iframe, object, embed, applet, template, form, "
    "nav, footer, .ta-meta, .advertisement, .ads, .share, .social-share, "
    ".share-lesson, .related-posts, .comments, .article-meta, .site-footer, "
    ".region-footer, .homepage-v2025-footer, .modal, .recommend-box, [hidden], "
    "[aria-hidden=true]"
)
STYLE_PROPERTIES = {
    "text-align", "vertical-align", "font-weight", "font-style",
    "text-decoration", "list-style-type", "white-space", "color", "background-color",
}


def resource_url(value, base, image=False):
    """Resolve relative source assets without letting them target our own origin."""
    if not isinstance(value, str) or not value.strip():
        return None
    value = value.strip()
    if re.search(r"[\x00-\x20\x7f\\]", value):
        return None
    try:
        url = urljoin(base, value)
        parts = urlsplit(url)
        if parts.scheme not in (("https",) if image else ("https", "http")):
            return None
        if not parts.hostname or parts.username or parts.password:
            return None
        if parts.port not in (None, 443 if parts.scheme == "https" else 80):
            return None
        host = parts.hostname.lower().rstrip(".")
        try:
            if not ipaddress.ip_address(host).is_global:
                return None
        except ValueError:
            if "." not in host or host.endswith((".localhost", ".local", ".internal", ".test")):
                return None
        return url
    except (ValueError, TypeError):
        return None


def sanitize_html(html, url):
    """Return a safe HTML fragment; apply again on cache reads for defense in depth."""
    def attr_filter(tag, name, value):
        if name == "href" and tag == "a":
            return resource_url(value, url)
        if name == "src" and tag == "img":
            return resource_url(value, url, image=True)
        if name in ("colspan", "rowspan", "span"):
            return value if value.isdecimal() and 1 <= int(value) <= 100 else None
        if name in ("width", "height"):
            return value if value.isdecimal() and 1 <= int(value) <= 5000 else None
        return value

    return nh3.clean(
        html, tags=TAGS, clean_content_tags=DROP_CONTENT,
        attributes=ATTRIBUTES, attribute_filter=attr_filter,
        filter_style_properties=STYLE_PROPERTIES, url_schemes={"http", "https"},
        link_rel="noopener noreferrer",
        set_tag_attribute_values={
            "a": {"target": "_blank"},
            "img": {"loading": "lazy", "decoding": "async", "referrerpolicy": "no-referrer"},
        },
    )


def _matching_body(soup, title):
    expected = source.title_key(title)
    for selector in source.ARTICLE_SELECTORS:
        for article in soup.select(selector):
            if not any(source.title_key(h.get_text(" ", strip=True)) == expected
                       for h in article.select("h1,h2,h3,h4")):
                continue
            for body_selector in source.BODY_SELECTORS:
                body = article.select_one(body_selector)
                if body is not None:
                    return body
    meta = soup.find("meta", attrs={"property": "og:title"})
    body = soup.select_one('[itemprop="articleBody"]')
    if meta and body and source.title_key(meta.get("content")) == expected:
        return body
    raise source.SourceUnavailable("Verified publisher article body not found.")


def _image_url(img, url):
    # Publishers frequently put the actual image in a lazy-loading attribute.
    # Never copy placeholder data URIs or executable srcset strings.
    for key in ("data-src", "data-original", "data-lazy-src", "data-lazy", "src"):
        candidate = resource_url(img.get(key), url, image=True)
        if candidate:
            return candidate
    for key in ("data-srcset", "srcset"):
        value = img.get(key)
        if isinstance(value, str):
            for item in value.split(","):
                tokens = item.split()
                if tokens:
                    candidate = resource_url(tokens[0], url, image=True)
                    if candidate:
                        return candidate
    return None


def parse_full_article(html, url, title):
    """Select the source's .ta-content, retain every visible educational block."""
    canonical = source.article_url(url)
    if not canonical:
        raise source.SourceUnavailable("Unapproved article URL.")
    soup = BeautifulSoup(html, "html.parser")
    body = _matching_body(soup, title)
    for node in body.select(REMOVE):
        if node.parent is not None:
            node.decompose()
    for image in body.select("img"):
        resolved = _image_url(image, canonical)
        if resolved:
            image["src"] = resolved
        elif image.get("alt"):
            image.replace_with(str(image["alt"]))
        else:
            image.decompose()
    fragment = sanitize_html(body.decode_contents(), canonical)
    parsed = BeautifulSoup(fragment, "html.parser")
    if not source.clean(parsed.get_text(" ", strip=True)) and not parsed.select_one("img[src]"):
        raise source.SourceUnavailable("Publisher article body is empty.")
    return {"html": fragment,
            "structure": {"tables": len(parsed.select("table")),
                          "images": len(parsed.select("img[src]")),
                          "headings": len(parsed.select("h1,h2,h3,h4,h5,h6"))},
            "word_count": len(source.clean(parsed.get_text(" ", strip=True)).split())}
