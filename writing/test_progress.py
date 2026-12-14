from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from .models import Attempt, SkillAttempt
from .progress import chart_data, dashboard_progress, LEFT, RIGHT, TOP, BOTTOM


def records(values):
    return [{"band": value, "date": "14 Dec 2026", "detail": "Practice"} for value in values]


class ProgressGeometryTests(SimpleTestCase):
    def test_full_scale_and_labels(self):
        chart = chart_data(records([0, 1, 3.5, 4, 9]), 7)
        self.assertEqual(chart["count"], 5)
        self.assertEqual(chart["points"][0]["band"], "0")
        self.assertEqual(float(chart["points"][0]["y"]), BOTTOM)
        self.assertEqual(float(chart["points"][-1]["y"]), TOP)
        self.assertEqual(chart["target"], "7.0")
        self.assertEqual(len(chart["ticks"]), 10)
        for point in chart["points"]:
            self.assertTrue(LEFT <= float(point["x"]) <= RIGHT)
            self.assertTrue(TOP <= float(point["y"]) <= BOTTOM)
            self.assertGreater(float(point["label_y"]), 0)

    def test_single_and_empty(self):
        one = chart_data(records([6.5]), 7)
        self.assertEqual(one["count"], 1)
        self.assertEqual(float(one["points"][0]["x"]), (LEFT + RIGHT) / 2)
        self.assertIsNone(one["change"])
        empty = chart_data(records([]), 7)
        self.assertEqual(empty["count"], 0)
        self.assertIsNone(empty["latest"])

    def test_invalid_and_long_history(self):
        chart = chart_data(records([None, -1, 10, float("nan"), float("inf")] + [5] * 12 + [6.5]), None)
        self.assertEqual(chart["count"], 12)
        self.assertEqual(chart["latest"], "6.5")
        self.assertEqual(chart["best"], "6.5")
        self.assertEqual(chart["change"], "+1.5")
        self.assertIsNone(chart["target"])
        self.assertEqual(len(set(point["x"] for point in chart["points"])), 12)
        self.assertNotIn("nan", chart["polyline"].lower())
        self.assertNotIn("inf", chart["polyline"].lower())

    def test_decrease(self):
        chart = chart_data(records([7.5, 6]), 7)
        self.assertEqual(chart["change"], "-1.5")
        self.assertGreater(float(chart["points"][1]["y"]), float(chart["points"][0]["y"]))


@override_settings(APP_PIN="")
class ProgressDashboardTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(username="chart-student", password="test-only")
        self.other = user_model.objects.create_user(username="chart-other", password="test-only")
        self.client.force_login(self.user)

    def test_writing_uses_only_own_marked_attempts(self):
        Attempt.objects.create(user=self.user, status=Attempt.MARKED, overall_band=0)
        Attempt.objects.create(user=self.user, status=Attempt.MARKED, overall_band=6.5)
        Attempt.objects.create(user=self.user, status=Attempt.DRAFT, overall_band=8)
        Attempt.objects.create(user=self.other, status=Attempt.MARKED, overall_band=9)
        data = dashboard_progress(self.user, 7, "writing")
        self.assertEqual([point["band"] for point in data["points"]], ["0", "6.5"])
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'class="band-progress-svg"')
        self.assertContains(response, "Band score progress")
        self.assertEqual(response.context["progress"]["count"], 2)

    def test_skill_switch_and_single_score(self):
        for skill in ("listening", "reading", "speaking"):
            SkillAttempt.objects.create(user=self.user, skill=skill, test_id=1001, band=3.5)
            SkillAttempt.objects.create(user=self.other, skill=skill, test_id=1001, band=9)
            SkillAttempt.objects.create(user=self.user, skill=skill, test_id=1002, band=None)
            response = self.client.get(reverse("dashboard"), {"progress_skill": skill})
            self.assertEqual(response.status_code, 200)
            data = response.context["progress"]
            self.assertEqual(data["skill"], skill)
            self.assertEqual(data["count"], 1)
            self.assertEqual(data["points"][0]["band"], "3.5")
            self.assertContains(response, 'class="band-chart-dot"')
            self.assertNotContains(response, 'class="band-chart-line"')

    def test_empty_and_invalid_skill(self):
        response = self.client.get(reverse("dashboard"), {"progress_skill": "invalid"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["progress"]["skill"], "writing")
        self.assertContains(response, "No scored Writing attempts yet")
        self.assertNotContains(response, 'class="band-progress-svg"')

    def test_requires_login(self):
        self.client.logout()
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 302)
