from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse
from . import skills
from .models import Attempt, FullTest, SkillAttempt
from .skill_views import _next_full_step


@override_settings(APP_PIN="")
class BookWorkspaceTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("book-learner", password="test-password")
        self.client.force_login(self.user)

    def test_book_library_and_four_skills(self):
        response = self.client.get(reverse("private_books"))
        self.assertContains(response, "Cambridge IELTS 21")
        self.assertContains(response, "Cambridge IELTS 1")
        for skill in ("listening", "reading", "writing", "speaking"):
            response = self.client.get(reverse("book_exam", args=[21, 1, skill]))
            self.assertEqual(response.status_code, 200)
            self.assertContains(response, "book-workspace")
        self.assertContains(self.client.get(reverse("book_exam", args=[21, 1, "writing"])), 'value="30"')

    def test_book_requires_login_and_valid_index(self):
        self.assertEqual(self.client.get(reverse("book_exam", args=[22, 1, "reading"])).status_code, 404)
        self.client.logout()
        self.assertEqual(self.client.get(reverse("books")).status_code, 302)

    @patch("writing.views._run_marking", return_value=False)
    def test_private_writing_saves_attempt(self, _mock):
        response = self.client.post(reverse("book_exam", args=[21, 1, "writing"]), {
            "task_number": "1", "prompt1": "Describe a chart.", "chart_data": "A: 12",
            "essay_task1": "The value for A was twelve.",
        })
        self.assertEqual(response.status_code, 302)
        attempt = Attempt.objects.get(user=self.user)
        self.assertIn("A: 12", attempt.prompt_text)
        self.assertEqual(attempt.status, Attempt.SUBMITTED)

    @patch("writing.marking._call_ai")
    def test_transcript_does_not_invent_pronunciation_or_overall_band(self, call):
        call.return_value = '{"overall_band":7,"criteria":{"pronunciation":{"band":9},"grammar":{"band":7},"lexical_resource":{"band":7},"fluency_coherence":{"band":7}}}'
        exam = {"part1": [], "part2": {"topic": "A subject"}, "part3": []}
        feedback = skills.evaluate_speaking(exam, {"part2": "My answer"})
        self.assertIsNone(feedback["overall_band"])
        self.assertIsNone(feedback["criteria"]["pronunciation"]["band"])
        self.assertEqual(feedback["transcript_estimate"], 7)

    @patch("writing.views._run_marking", return_value=False)
    def test_full_writing_links_exact_attempt(self, _mock):
        full = FullTest.objects.create(user=self.user, test_id=1)
        full.listening = SkillAttempt.objects.create(user=self.user, skill="listening", test_id=1)
        full.reading = SkillAttempt.objects.create(user=self.user, skill="reading", test_id=1)
        full.save()
        response = self.client.post(reverse("exam_mock", args=[1]), {
            "full": full.pk, "essay_task1": "A response.", "essay_task2": "An essay.",
        })
        full.refresh_from_db()
        self.assertIsNotNone(full.writing_id)
        self.assertIn("/library/speaking/1/", response.url)

    def test_unscored_skill_is_not_repeated_in_full_test(self):
        full = FullTest.objects.create(user=self.user, test_id=1)
        full.listening = SkillAttempt.objects.create(user=self.user, skill="listening", test_id=1)
        self.assertIn("/library/reading/1/", _next_full_step(full).url)
