from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse
from .training import MODULES
from .language_theory import THEORY
from .supplied_readings import MEMORIES_READING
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

    def test_tips_stay_source_only(self):
        entry = {"id": article_id(MEMORIES_READING["source"]), "url": MEMORIES_READING["source"],
                 "title": MEMORIES_READING["title"], "skill": "Speaking", "tags": ["Speaking","Vocabulary"]}
        with patch("writing.training.refresh_index", return_value=[entry]):
            response = self.client.get(reverse("training_tips"), {"skill":"Vocabulary"})
        self.assertContains(response, entry["title"])
        self.assertContains(response, "Read the complete eight-row table you supplied")
        self.assertNotContains(response, "This exquisite wedding gown is handmade.")
        self.assertNotContains(response, "Original study explanations")
