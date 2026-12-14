"""Regression coverage for authorized complete publisher readings."""
from unittest.mock import patch
from bs4 import BeautifulSoup
from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from . import tip_source as source, tip_cache
from .tip_article import parse_full_article, sanitize_html
from .models import TipSourceCache

URL = source.ORIGIN + "/speaking-tips/complete-reading"
TITLE = "Complete reading example"
INTRO = "This is a full introductory paragraph with more than twenty words that must stay exactly as written, without any arbitrary cutoff or substituted summary in the reader."
ROWS = [["Common phrase " + str(i), "Alternative " + str(i), "An example sentence for row " + str(i) + "."] for i in range(1, 9)]
ARTICLE = (
    '<header><p>Unrelated global navigation</p></header><div class="field--name-body">Wrong footer</div>'
    '<article class="tip-article tip-article-detail"><h3>' + TITLE + '</h3><div class="ta-meta">Votes</div>'
    '<div class="ta-content"><p><strong>' + INTRO + '</strong></p>'
    '<h4>Vocabulary table</h4><table><thead><tr><th>Common</th><th>Alternative</th><th>Example</th></tr></thead><tbody>'
    + "".join("<tr>" + "".join("<td>" + value + "</td>" for value in row) + "</tr>" for row in ROWS)
    + '</tbody></table><h4>Illustration</h4><figure><img data-src="/sites/default/files/lesson.jpg" src="data:image/gif;base64,AAAA" alt="Study illustration"><figcaption>Original caption</figcaption></figure>'
    '<ol start="2"><li>First step</li><li>Second step</li></ol><p><em>Final paragraph stays in the body.</em></p>'
    '<a href="/reading-tips/related">Related reading</a><script>alert(1)</script><form><input></form>'
    '<p class="ads">Unrelated advert</p></div></article><footer>Wrong footer</footer>'
)


class FullArticleParsingTests(SimpleTestCase):
    def test_full_body_preserves_all_rows_text_and_images(self):
        result = parse_full_article(ARTICLE, URL, TITLE)
        soup = BeautifulSoup(result["html"], "html.parser")
        self.assertEqual(soup.strong.get_text(), INTRO)
        self.assertEqual([[td.get_text() for td in row.select("td")] for row in soup.select("tbody tr")], ROWS)
        self.assertEqual(soup.img["src"], source.ORIGIN + "/sites/default/files/lesson.jpg")
        self.assertEqual(soup.img["alt"], "Study illustration")
        self.assertEqual(soup.figcaption.get_text(), "Original caption")
        self.assertEqual(soup.ol["start"], "2")
        self.assertEqual([li.get_text() for li in soup.select("ol li")], ["First step", "Second step"])
        self.assertEqual(soup.em.get_text(), "Final paragraph stays in the body.")
        self.assertEqual(soup.a["href"], source.ORIGIN + "/reading-tips/related")
        self.assertEqual(result["structure"], {"tables": 1, "images": 1, "headings": 2})
        self.assertGreater(result["word_count"], 70)
        self.assertNotIn("Wrong footer", result["html"])
        self.assertNotIn("Unrelated advert", result["html"])
        self.assertIsNone(soup.script)
        self.assertIsNone(soup.form)

    def test_sanitizer_blocks_executable_content_and_local_urls(self):
        html = """<p onclick="alert(1)" style="position:fixed;color:red">Visible text</p>
        <img src="https://ieltsonlinetests.com/example.png" onerror="alert(1)">
        <img src="http://127.0.0.1/private.png"><a href="javascript:alert(1)">bad link</a>
        <svg><script>alert(1)</script></svg><iframe src="https://example.com"></iframe>
        <object data="https://example.com"></object><table><tr><td colspan="2">Merged</td></tr></table>"""
        soup = BeautifulSoup(sanitize_html(html, URL), "html.parser")
        self.assertIsNone(soup.p.get("onclick"))
        self.assertNotIn("position", soup.p.get("style", ""))
        self.assertIsNone(soup.img.get("onerror"))
        self.assertEqual(soup.img["referrerpolicy"], "no-referrer")
        self.assertIsNone(soup.select("img")[1].get("src"))
        self.assertIsNone(soup.a.get("href"))
        self.assertIsNone(soup.svg)
        self.assertIsNone(soup.iframe)
        self.assertIsNone(soup.object)
        self.assertEqual(soup.td["colspan"], "2")

    def test_mismatching_title_and_footer_rejected(self):
        with self.assertRaises(source.SourceUnavailable):
            parse_full_article(ARTICLE, URL, "Wrong title")
        with self.assertRaises(source.SourceUnavailable):
            parse_full_article('<h1>' + TITLE + '</h1><div class="field--name-body">Footer text</div>', URL, TITLE)


@override_settings(APP_PIN="")
class FullArticleCacheTests(TestCase):
    def setUp(self):
        self.entry = {"id": source.article_id(URL), "url": URL, "title": TITLE, "skill": "Speaking", "tags": ["Speaking"]}
        self.user = get_user_model().objects.create_user(username="full-reading-test", password="fixture-only")
        self.client.force_login(self.user)
        TipSourceCache.objects.create(key="source-v1:index:speaking", payload={"entries": [self.entry]},
                                      fetched_at=timezone.now())

    def test_cache_first_full_body_and_no_legacy_preview(self):
        TipSourceCache.objects.create(key=tip_cache._key_article(URL), payload={"url": URL, "title": TITLE, "excerpt": "Old shortened excerpt"},
                                      fetched_at=timezone.now())
        with patch.object(source, "fetch_html", return_value=ARTICLE) as fetch:
            first = self.client.get(reverse("training_tips"), {"article": self.entry["id"]}).json()
            second = self.client.get(reverse("training_tips"), {"article": self.entry["id"]}).json()
        self.assertEqual(first["state"], "fetched")
        self.assertEqual(second["state"], "cached")
        self.assertEqual(BeautifulSoup(first["html"], "html.parser"),
                         BeautifulSoup(second["html"], "html.parser"))
        self.assertEqual(fetch.call_count, 1)
        self.assertNotIn("Old shortened excerpt", second["html"])
        row = TipSourceCache.objects.get(key=tip_cache._full_article_key(URL))
        self.assertEqual(row.payload["format"], "sanitized-article-v1")
        self.assertGreater(row.payload["word_count"], 70)
        self.assertIn(INTRO, row.payload["html"])

    def test_cache_read_resanitizes(self):
        TipSourceCache.objects.create(key=tip_cache._full_article_key(URL),
            payload={"url": URL, "title": TITLE, "format": "sanitized-article-v1",
                     "html": '<p onclick="alert(1)">Original paragraph</p><script>alert(1)</script>'},
            fetched_at=timezone.now())
        result = tip_cache.get_article(self.entry)
        self.assertEqual(result["state"], "cached")
        self.assertNotIn("onclick", result["html"])
        self.assertNotIn("<script", result["html"])

    def test_no_invented_body_on_failure(self):
        with patch.object(source, "fetch_html", side_effect=source.SourceUnavailable):
            result = tip_cache.get_article(self.entry)
        self.assertEqual(result, {"state": "unavailable"})

    def test_unknown_id_rejected_and_login_required(self):
        self.assertEqual(self.client.get(reverse("training_tips"), {"article": "unknown"}).status_code, 404)
        self.client.logout()
        self.assertEqual(self.client.get(reverse("training_tips"), {"article": self.entry["id"]}).status_code, 302)
