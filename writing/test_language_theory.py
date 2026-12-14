from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse
from django.template.loader import render_to_string
from bs4 import BeautifulSoup
from .training import MODULES
from .language_theory import THEORY
from .supplied_readings import MEMORIES_READING, inline_reading, reading_blocks
from .tip_source import article_id


class LanguageCoverageTests(SimpleTestCase):
    def test_all_language_modules_have_theory_and_questions(self):
        modules = [m for m in MODULES if m["skill"] in ("Grammar", "Vocabulary")]
        self.assertEqual(len(modules), 29)
        self.assertEqual(len({m["id"] for m in MODULES}), len(MODULES))
        self.assertEqual(set(THEORY), {m["id"] for m in modules})
        for m in modules:
            self.assertGreaterEqual(len(m["theory"]["rows"]), 5)
            self.assertTrue(m["theory"]["mistakes"])
            self.assertTrue(m["theory"]["source"].startswith("https://ieltsonlinetests.com/"))
            for item in m["items"]:
                self.assertIn(item["answer"], [o["value"] for o in item["options"]])

    def test_supplied_table_preserved(self):
        self.assertEqual(len(MEMORIES_READING["rows"]), 8)
        self.assertTrue(all(len(row) == 3 for row in MEMORIES_READING["rows"]))
        self.assertEqual(MEMORIES_READING["rows"][7][1], "Wedding gown")


@override_settings(APP_PIN="")
class LanguagePageTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username="language-test", password="test-only")
        self.client.force_login(user)

    def test_theory_before_practice(self):
        response = self.client.get(reverse("training"), {"module": "g-agree"})
        self.assertEqual(response.status_code, 200)
        html = response.content.decode()
        self.assertLess(html.index('id="th-theory-heading"'), html.index('id="th-starter-quiz"'))
        self.assertContains(response, "The number of visitors has increased.")

    def test_complete_supplied_table(self):
        response = self.client.get(reverse("training"), {"module": "v-people"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Complete passage and table supplied by you")
        for row in MEMORIES_READING["rows"]:
            for cell in row:
                self.assertContains(response, cell.replace("'", "&#x27;"), html=False)
        self.assertContains(response, "This exquisite wedding gown is handmade.")

    def test_tips_show_complete_supplied_reading_inline(self):
        entry = {"id": article_id(MEMORIES_READING["source"]), "url": MEMORIES_READING["source"],
                 "title": MEMORIES_READING["title"], "skill": "Speaking", "tags": ["Speaking","Vocabulary"]}
        other_url = "https://ieltsonlinetests.com/speaking-tips/example"
        other = {"id": article_id(other_url), "url": other_url, "title": "Another source article",
                 "skill": "Speaking", "tags": ["Speaking","Vocabulary"]}
        with patch("writing.training.refresh_index", return_value=[entry, other]), patch("writing.training.get_article") as fetch:
            response = self.client.get(reverse("training_tips"), {"skill":"Vocabulary"})
        self.assertEqual(response.status_code, 200)
        fetch.assert_not_called()
        soup = BeautifulSoup(response.content, "html.parser")
        article = soup.find("details", id=entry["id"])
        self.assertFalse(article.select_one("[data-source-body]").has_attr("hidden"))
        self.assertEqual(article.select_one("[data-complete-reading] strong").get_text(), MEMORIES_READING["intro"])
        self.assertEqual([th.get_text() for th in article.select("thead th")], MEMORIES_READING["columns"])
        self.assertEqual([[td.get_text() for td in tr.select("td")] for tr in article.select("tbody tr")],
                         MEMORIES_READING["rows"])
        self.assertIsNone(article.select_one("[data-source-excerpt]"))
        self.assertTrue(article.select_one("[data-source-retry]").has_attr("hidden"))
        self.assertIsNotNone(article.find("a", href=entry["url"]))
        remaining = soup.find("details", id=other["id"])
        self.assertTrue(remaining.select_one("[data-source-body]").has_attr("hidden"))
        self.assertIsNotNone(remaining.select_one("[data-source-retry]"))
        self.assertIsNone(remaining.select_one("[data-complete-reading]"))
        self.assertNotContains(response, "Original study explanations")
        self.assertNotContains(response, "Short source preview")
        self.assertNotContains(response, "Original page includes")

    def test_rich_reading_blocks_preserve_formats_and_escape_html(self):
        material = {"blocks": [
            {"kind": "heading", "text": "Example heading"},
            {"kind": "paragraph", "text": "<script>alert(1)</script>", "strong": True},
            {"kind": "ordered_list", "items": ["Step one", "Step two"]},
            {"kind": "unordered_list", "items": ["Example item"]},
            {"kind": "quote", "text": "Quoted text"},
            {"kind": "table", "columns": ["Term", "Meaning"], "rows": [["One", "First"]]},
            {"kind": "image", "url": "https://example.com/approved.png", "alt": "Approved illustration",
             "caption": "An approved example figure"},
            {"kind": "image", "url": "javascript:alert(1)"},
            {"kind": "image", "url": "https://user:secret@example.com/image.png"},
            {"kind": "table", "columns": ["One", "Two"], "rows": [["Malformed"]]},
        ]}
        html = render_to_string("writing/reading_blocks.html", {"reading": {"blocks": reading_blocks(material)}})
        soup = BeautifulSoup(html, "html.parser")
        self.assertEqual(soup.h3.get_text(), "Example heading")
        self.assertIsNone(soup.script)
        self.assertEqual(soup.strong.get_text(), "<script>alert(1)</script>")
        self.assertEqual(len(soup.select("ol li")), 2)
        self.assertEqual(len(soup.select("ul li")), 1)
        self.assertEqual(soup.blockquote.get_text(), "Quoted text")
        self.assertEqual(len(soup.select("table")), 1)
        self.assertEqual(len(soup.select("img")), 1)
        self.assertEqual(soup.img["src"], "https://example.com/approved.png")
        self.assertEqual(soup.img["loading"], "lazy")
        self.assertEqual(soup.figcaption.get_text(), "An approved example figure")
        self.assertIsNone(inline_reading("https://example.com/another-article"))
