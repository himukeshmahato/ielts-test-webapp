"""Tests for the Band 9 answer button on the result page.

The AI call is mocked: these tests check the saving and caching
behaviour around it, not any real provider.
"""

from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from . import marking
from .models import Attempt

User = get_user_model()

FAKE = {"answer": "A much better essay.\n\nSecond paragraph.",
        "upgrades": ["Clearer position", "Better linking"]}


# Plain storage in tests: no collectstatic manifest locally.
@override_settings(STORAGES={
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"
    },
})
class Band9ButtonTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("mukesh", password="pw12345x")
        self.attempt = Attempt.objects.create(
            user=self.user,
            test_type=Attempt.ACADEMIC,
            task_number="2",
            prompt_title="Technology essay",
            prompt_text="Some people think technology makes life easier.",
            essay_task2="Technology is good for people in many ways.",
            word_count_task2=8,
            status=Attempt.MARKED,
            overall_band=6.0,
            feedback={
                "overall_band": 6.0,
                "criteria": {
                    key: {"band": 6.0, "reason": "ok"}
                    for key, _label in marking.CRITERIA
                },
                "tasks": {"2": {
                    "overall_band": 6.0,
                    "criteria": {
                        key: {
                            "band": 6.0,
                            "reason": "Descriptor-level reason.",
                            "evidence": "Quoted evidence.",
                            "limiting_feature": "A limiting feature.",
                            "next_band_fix": "One clear fix.",
                        }
                        for key, _label in marking.CRITERIA
                    },
                    "summary": "Fine.",
                    "strengths": [],
                    "priority_fixes": [],
                    "checklist": [],
                    "corrections": [],
                    "vocabulary_suggestions": [],
                }},
            },
        )
        self.url = reverse("band9", args=[self.attempt.pk, 2])
        self.client.force_login(self.user)

    def test_result_page_shows_button(self):
        response = self.client.get(
            reverse("result", args=[self.attempt.pk]))
        self.assertContains(response, "Show Band 9 answer")
        self.assertContains(response, "Copy my essay")
        # Category-by-category descriptor feedback is shown neatly.
        self.assertContains(response, "Band score by category")
        self.assertContains(response, "Task Response")
        self.assertContains(response, "Coherence and Cohesion")
        self.assertContains(response, "Lexical Resource")
        self.assertContains(response, "Grammatical Range and Accuracy")
        self.assertContains(response, "What this band means")
        self.assertContains(response, "Evidence from your answer")
        self.assertContains(response, "What limits your band")
        self.assertContains(response, "To move up")

    @patch("writing.views.marking.band9_answer", return_value=FAKE)
    def test_pressing_button_saves_answer(self, mock_ai):
        response = self.client.post(self.url)
        self.assertRedirects(
            response,
            reverse("result", args=[self.attempt.pk]) + "#band9-task-2",
            fetch_redirect_response=False)
        self.attempt.refresh_from_db()
        self.assertEqual(self.attempt.band9_answers["2"], FAKE)
        mock_ai.assert_called_once()

        # The saved answer now shows on the result page.
        page = self.client.get(reverse("result", args=[self.attempt.pk]))
        self.assertContains(page, "Band 9 answer")
        self.assertContains(page, "A much better essay.")
        self.assertContains(page, "Clearer position")
        self.assertContains(page, "Copy Band 9 answer")

    @patch("writing.views.marking.band9_answer", return_value=FAKE)
    def test_second_press_uses_saved_answer_without_ai(self, mock_ai):
        self.attempt.band9_answers = {"2": FAKE}
        self.attempt.save()
        self.client.post(self.url)
        mock_ai.assert_not_called()

    @patch("writing.views.marking.band9_answer", return_value=FAKE)
    def test_regenerate_calls_ai_again(self, mock_ai):
        self.attempt.band9_answers = {"2": FAKE}
        self.attempt.save()
        self.client.post(self.url, {"regenerate": "1"})
        mock_ai.assert_called_once()

    def test_other_user_cannot_use_button(self):
        other = User.objects.create_user("someone", password="pw12345x")
        self.client.force_login(other)
        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 404)

    @patch("writing.views.marking.band9_answer",
           side_effect=marking.MarkingError("no_api_key"))
    def test_no_provider_shows_friendly_message(self, _mock_ai):
        response = self.client.post(self.url, follow=True)
        self.assertContains(response, "needs an AI provider")
        self.attempt.refresh_from_db()
        self.assertEqual(self.attempt.band9_answers, {})


class Band9MarkingTests(TestCase):
    @patch("writing.marking._call_ai")
    def test_band9_answer_parses_json_reply(self, mock_call):
        mock_call.return_value = (
            '{"band9_answer": "Para one.\\n\\nPara two.",'
            ' "key_upgrades": ["a", "b", "c", "d", "e", "f"]}'
        )
        result = marking.band9_answer(
            "academic", 2, "Question?", "My essay.", providers=[])
        self.assertEqual(result["answer"], "Para one.\n\nPara two.")
        self.assertEqual(len(result["upgrades"]), 5)  # capped

    @patch("writing.marking._call_ai", return_value='{"band9_answer": ""}')
    def test_empty_answer_is_an_error(self, _mock_call):
        with self.assertRaises(marking.MarkingError):
            marking.band9_answer(
                "academic", 2, "Question?", "My essay.", providers=[])


class DiagramDataTests(TestCase):
    """The AI must see the exact graph data, not just the question."""

    def test_prompt_for_ai_includes_exact_figures(self):
        from . import questions
        task = questions.MOCKS[0]["task1"]  # Internet use, line graph
        prompt = questions.prompt_for_ai(task)
        self.assertIn("Country A: 2000: 18", prompt)
        self.assertIn("2020: 86", prompt)
        self.assertIn("Country B: 2000: 6", prompt)
        self.assertIn("2020: 68", prompt)

    def test_enrich_old_prompt_by_title(self):
        from . import questions
        task = questions.MOCKS[0]["task1"]
        enriched = questions.enrich_prompt(
            "Internet use in three countries", 1, task["prompt"])
        self.assertIn("Diagram data (exact values", enriched)
        # Already-enriched prompts are left alone.
        self.assertEqual(
            questions.enrich_prompt(
                "Internet use in three countries", 1, enriched),
            enriched)

    def test_all_diagram_kinds_serialise(self):
        from . import questions
        for mock in questions.MOCKS:
            for number in (1, 2):
                task = mock[f"task{number}"]
                if task["diagram"]:
                    text = questions.diagram_data_text(task["diagram"])
                    self.assertIn(task["diagram"]["title"], text)


class Band9RetryTests(TestCase):
    @patch("writing.marking._call_ai")
    def test_short_answer_is_retried_once(self, mock_call):
        short = '{"band9_answer": "Too short.", "key_upgrades": []}'
        long_answer = " ".join(["word"] * 200)
        mock_call.side_effect = [
            short,
            '{"band9_answer": "%s", "key_upgrades": ["x"]}' % long_answer,
            # Third call is the examiner check pass.
            '{"band9_answer": "%s", "key_upgrades": ["x"]}' % long_answer,
        ]
        result = marking.band9_answer(
            "academic", 1, "Question?", "My essay.", providers=[])
        self.assertEqual(len(result["answer"].split()), 200)
        self.assertEqual(mock_call.call_count, 3)
