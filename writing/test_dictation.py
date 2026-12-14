"""Dictation stages, access control, and original-bank content checks."""
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .dictation import sentences_for_part, stage_sentences
from .original_bank import build_test


class DictationWorkshopTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(username="dictation-learner", password="private-test-pass")

    def test_login_required(self):
        response = self.client.get(reverse("dictation_workshop"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("login", response.url)

    def test_renders_without_uploaded_audio_or_ai(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("dictation_workshop"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Dictation &amp; Shadowing")
        self.assertContains(response, 'id="dt-sentences"')
        self.assertContains(response, "Full sentence")
        self.assertContains(response, "Shadowing")

    def test_all_80_tests_four_parts_have_sentences(self):
        for book in range(1, 21):
            for number in range(1, 5):
                original = build_test(book, number)["listening"]
                for part in range(1, 5):
                    lines = sentences_for_part(original["parts"][part - 1])
                    self.assertTrue(lines, (book, number, part))
                    self.assertTrue(all(row["speaker"] and row["text"] for row in lines))
                    self.assertEqual(stage_sentences(original, part, 1)[0], lines[:10])

    def test_skill_training_has_visible_dictation_entry(self):
        self.client.force_login(self.user)
        overview = self.client.get(reverse("training"))
        self.assertEqual(overview.status_code, 200)
        self.assertContains(overview, 'data-skill-card="Dictation"')
        self.assertContains(overview, reverse("dictation_workshop"))
        listening = self.client.get(reverse("training"), {"skill": "Listening", "view": "lessons"})
        self.assertContains(listening, "Dictation &amp; Shadowing")

    def test_invalid_input_is_404(self):
        self.client.force_login(self.user)
        base = reverse("dictation_workshop")
        for query in ("?book=0", "?book=21", "?test=5", "?part=0", "?part=5", "?stage=999", "?book=x"):
            with self.subTest(query=query):
                self.assertEqual(self.client.get(base + query).status_code, 404)

    def test_user_identity_is_scoped_to_signed_in_learner(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("dictation_workshop"))
        self.assertContains(response, '"dt-user"')
        self.assertContains(response, str(self.user.pk))
