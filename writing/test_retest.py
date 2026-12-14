"""Regression tests for fresh individual Writing retests."""
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from . import questions
from .models import Attempt


@override_settings(STORAGES={
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
})
class WritingRetestTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user("retest-learner")
        cls.other = get_user_model().objects.create_user("other-learner")

    def setUp(self):
        self.client.force_login(self.user)

    def make_attempt(self, number=1, legacy=False):
        question = next(q for q in questions.practice_questions()
                        if q["task_number"] == number and q["test_type"] == "academic")
        attempt = Attempt.objects.create(
            user=self.user, mode=Attempt.PRACTICE, status=Attempt.SUBMITTED,
            test_type=question["test_type"], task_number=str(number),
            prompt_title=question["title"],
            prompt_text=question["prompt"] if legacy else questions.prompt_for_ai(question),
            essay_task1="Old answer." if number == 1 else "",
            essay_task2="Old answer." if number == 2 else "",
        )
        return attempt, question

    def test_individual_result_retest_preserves_original_task_and_diagram(self):
        for number in (1, 2):
            attempt, question = self.make_attempt(number)
            url = reverse("writing_retest", args=[attempt.pk])
            result = self.client.get(reverse("result", args=[attempt.pk]))
            self.assertContains(result, f'href="{url}"')
            self.assertContains(result, ">Retest</a>")
            exam = self.client.get(url, follow=True)
            self.assertEqual(exam.status_code, 200)
            self.assertEqual(exam.context["duration_minutes"], 20 if number == 1 else 40)
            self.assertEqual(exam.context["tasks"][0]["prompt"], question["prompt"])
            self.assertEqual(exam.context["tasks"][0]["number"], number)
            self.assertEqual(bool(exam.context["tasks"][0]["diagram_html"]), number == 1)
            self.assertNotContains(exam, "Old answer.")
            another = self.client.get(url, follow=True)
            self.assertNotEqual(exam.context["draft_key"], another.context["draft_key"])

    def test_legacy_prompt_recovers_chart(self):
        attempt, _ = self.make_attempt(1, legacy=True)
        page = self.client.get(reverse("writing_retest", args=[attempt.pk]), follow=True)
        self.assertTrue(page.context["tasks"][0]["diagram_html"])

    def test_retest_submission_creates_new_attempt(self):
        attempt, question = self.make_attempt(2)
        redirect_response = self.client.get(reverse("writing_retest", args=[attempt.pk]))
        with patch("writing.views._run_marking", return_value=False):
            response = self.client.post(redirect_response.url, {
                "essay_task2": "A new answer.", "time_used_seconds": "60",
                "attempt_id": attempt.pk,
            })
        self.assertEqual(response.status_code, 302)
        attempt.refresh_from_db()
        self.assertEqual(attempt.essay_task2, "Old answer.")
        new = Attempt.objects.exclude(pk=attempt.pk).get(user=self.user)
        self.assertEqual(new.essay_task2, "A new answer.")
        self.assertEqual(new.prompt_text, questions.prompt_for_ai(question))
        self.assertEqual(new.task_number, "2")
        self.assertEqual(new.time_used_seconds, 60)

    def test_owner_and_completed_individual_only(self):
        attempt, _ = self.make_attempt()
        url = reverse("writing_retest", args=[attempt.pk])
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.client.force_login(self.user)
        attempt.status = Attempt.DRAFT
        attempt.save()
        self.assertEqual(self.client.get(url).status_code, 404)
        attempt.status = Attempt.SUBMITTED
        attempt.mode = Attempt.MOCK
        attempt.task_number = "both"
        attempt.save()
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_unmatched_private_task_uses_saved_text_with_warning(self):
        attempt = Attempt.objects.create(
            user=self.user, mode=Attempt.PRACTICE, status=Attempt.SUBMITTED,
            task_number="1", test_type="academic", prompt_title="Private diagram",
            prompt_text="Describe the diagram in your original paper.",
        )
        page = self.client.get(reverse("writing_retest", args=[attempt.pk]), follow=True)
        self.assertEqual(page.context["tasks"][0]["prompt"], attempt.prompt_text)
        self.assertContains(page, "The original diagram could not be recovered")
