"""Regression tests for the publisher-only reader."""
from unittest.mock import patch

from django.test import SimpleTestCase, TestCase
from django.utils import timezone
from . import tip_source as source
from . import tip_cache
from .models import TipSourceCache
from .tip_filters import build_context


class SourceParsingTests(SimpleTestCase):
    def test_source_url_and_title(self):
        url = source.ORIGIN + "/reading-tips"
        html = """
        <nav><h3><a href="/reading-tips/ignore">Navigation</a></h3></nav>
        <h3><a href="/reading-tips-writing-tips/real-heading?utm_source=example">
        Exact source heading</a></h3>
        <h3><a href="https://example.com/reading-tips/fake">External</a></h3>
        <h3><a href="/reading-tips-writing-tips/real-heading">Exact source heading</a></h3>
        <h3><a href="/announcements/advertisement">Promotion</a></h3>
        """
        entries = source.parse_listing(html, url)
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["title"], "Exact source heading")
        self.assertEqual(entries[0]["tags"], ["Reading", "Writing"])
        self.assertTrue(entries[0]["url"].endswith("/real-heading"))

    def test_safe_origin_and_robots(self):
        self.assertEqual(source.safe_url("/robots.txt"), source.ORIGIN + "/robots.txt")
        for url in ("http://ieltsonlinetests.com/reading-tips/a",
                    "https://evil.test/reading-tips/a",
                    "https://ieltsonlinetests.com@evil.test/reading-tips/a",
                    "https://ieltsonlinetests.com:444/reading-tips/a",
                    "https://ieltsonlinetests.com/reading-tips/%2e%2e"):
            self.assertIsNone(source.article_url(url))

    def test_body_only_verbatim_bounded_excerpt(self):
        html = """<article><header><h3>Exact source heading</h3></header>
        <div class="field--name-body"><aside><p>Ignore this advertisement please.</p></aside>
        <p>This is a test paragraph with the precise wording that the parser
        should retain and no generated or extra rewritten wording at all.</p>
        <p>Never include the second paragraph in the cache.</p></div></article>"""
        result = source.parse_article(html, source.ORIGIN + "/reading-tips/a", "Exact source heading")
        self.assertEqual(result["excerpt"], "This is a test paragraph with the precise wording that the parser should retain and no generated or extra rewritten")
        self.assertTrue(result["excerpt_truncated"])
        self.assertLessEqual(len(result["excerpt"].split()) + len("Exact source heading".split()), 25)

    def test_current_publisher_layout_ignores_generic_fields(self):
        html = """<div class="field--name-body"><p>Unrelated top promotional text must not be extracted.</p></div>
        <article class="tip-article tip-article-detail">
        <h3>Example source heading</h3><div class="ta-meta"><p>12,345 votes</p></div>
        <div class="ta-content"><div class="standfirst"><p>This paragraph is the actual original article text.</p></div>
        <p>Additional unrelated paragraph.</p></div></article>
        <div class="field--name-body"><p>Generic company footer text should never appear.</p></div>"""
        result = source.parse_article(html, source.ORIGIN + "/reading-tips/a", "Example source heading")
        self.assertEqual(result["excerpt"], "This paragraph is the actual original article text.")

    def test_punctuation_normalization_and_plain_body(self):
        html = """<article class="tip-article-detail"><h3>Reading tips — example</h3>
        <div class="ta-content">This is a verified plain text article body.</div></article>"""
        result = source.parse_article(html, source.ORIGIN + "/reading-tips/a", "Reading tips - example")
        self.assertEqual(result["excerpt"], "This is a verified plain text article body.")

    def test_source_table_and_image_structure(self):
        html = """<article class="tip-article-detail"><h3>Vocabulary example</h3>
        <div class="ta-content"><p>Source introduction is not copied alongside the table.</p>
        <table><tr><th>Word</th><th>Meaning</th></tr><tr><td>Rapid</td><td>Fast</td></tr>
        <tr><td>Slow</td><td>Not fast</td></tr></table>
        <img src="/sample.png" alt="Example"></div></article>"""
        result = source.parse_article(html, source.ORIGIN + "/ielts-vocabulary/example", "Vocabulary example")
        self.assertEqual(result["table_preview"], [["Word", "Meaning"], ["Rapid", "Fast"], ["Slow", "Not fast"]])
        self.assertEqual(result["excerpt"], "")
        self.assertEqual(result["structure"]["tables"], 1)
        self.assertEqual(result["structure"]["images"], 1)
        self.assertLessEqual(sum(len(cell.split()) for row in result["table_preview"] for cell in row) + 2, 25)

    def test_dedicated_vocabulary_catalog(self):
        entries = source.parse_listing('<h3><a href="/ielts-vocabulary/research">Research</a></h3>',
                                       source.ORIGIN + "/ielts-vocabulary")
        self.assertEqual(entries[0]["tags"], ["Vocabulary"])
        self.assertEqual(source.CATEGORY_PATHS["Vocabulary"], "/ielts-vocabulary")

    def test_unrelated_global_body_is_not_article(self):
        with self.assertRaises(source.SourceUnavailable):
            source.parse_article('<h3>Expected title</h3><div class="field--name-body"><p>Unrelated website footer content should not appear.</p></div>',
                                 source.ORIGIN + "/reading-tips/a", "Expected title")

    def test_fail_closed_on_incorrect_page(self):
        with self.assertRaises(source.SourceUnavailable):
            source.parse_article("<h1>Log in</h1><p>This is an unrelated page.</p>",
                                 source.ORIGIN + "/reading-tips/a", "Expected title")

    def test_only_actual_next_page(self):
        page = source.ORIGIN + "/reading-tips"
        self.assertEqual(source.next_page('<a rel="next" href="?page=1">Next</a>', page), page + "?page=1")
        self.assertIsNone(source.next_page('<a rel="next" href="https://example.com/">Next</a>', page))


class CacheTests(TestCase):
    def setUp(self):
        self.url = source.ORIGIN + "/reading-tips/test-heading"
        self.entry = {"id": source.article_id(self.url), "url": self.url,
                      "title": "Test heading", "skill": "Reading", "tags": ["Reading"]}

    def test_first_fetch_and_cached_read(self):
        with patch.object(source, "fetch_html", return_value="<article><h1>Test heading</h1><div class='article-body'><p>Only the original text from the source.</p></div></article>") as fetch:
            first = tip_cache.get_excerpt(self.entry)
            second = tip_cache.get_excerpt(self.entry)
        self.assertEqual(first["state"], "fetched")
        self.assertEqual(second["state"], "cached")
        self.assertEqual(first["excerpt"], second["excerpt"])
        self.assertEqual(fetch.call_count, 1)

    def test_failure_does_not_generate(self):
        with patch.object(source, "fetch_html", side_effect=source.SourceUnavailable):
            result = tip_cache.get_excerpt(self.entry)
        self.assertEqual(result, {"state": "unavailable"})
        self.assertEqual(TipSourceCache.objects.get(key=tip_cache._key_article(self.url)).payload, {})

    def test_index_discovery_preserves_cache_and_filters(self):
        def discover(skill, rules):
            if skill == "Reading":
                return [self.entry]
            return []
        with patch.object(source, "robots_rules", return_value=object()), patch.object(source, "discover", side_effect=discover) as fetch:
            first = tip_cache.refresh_index()
            second = tip_cache.refresh_index()
        self.assertEqual(first, second)
        self.assertEqual(len(first), 1)
        self.assertEqual(fetch.call_count, len(source.CATEGORY_PATHS))
        context = build_context(first, "Reading", "test heading")
        self.assertEqual(context["shown"], 1)
        self.assertEqual(context["total"], 1)
        self.assertEqual(build_context(first, "Writing", "")["shown"], 0)
