from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse
from .training import MODULES, BY_ID, SKILLS, _tracks
from .training_tracks import NEW_MODULES, VARIATIONS


class TrainingCurriculumTests(SimpleTestCase):
    def test_all_lessons_appear_once_in_ordered_tracks(self):
        ids = [m["id"] for track in _tracks("All") for m in track["lessons"]]
        self.assertEqual(len(ids), 83)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(set(ids), set(BY_ID))
        self.assertEqual(set(SKILLS), {m["skill"] for m in MODULES})
        self.assertEqual(sum(m["workout_count"] for m in MODULES), 60)
        self.assertEqual(sum(len(m["items"]) for m in MODULES), 164)
        for skill in SKILLS:
            self.assertTrue(all(m["skill"] == skill for track in _tracks(skill) for m in track["lessons"]))

    def test_targeted_new_exercises_are_distinct_and_complete(self):
        self.assertEqual(len(NEW_MODULES), 8)
        for m in NEW_MODULES + [m for m in MODULES if m["skill"] == "Speaking"]:
            workouts = BY_ID[m["id"]]["workouts"]
            self.assertEqual(len(workouts), 3)
            self.assertEqual(len({w["prompt"] for w in workouts}), 3)
            for w in workouts:
                self.assertTrue(w["prompt"] and w["example"] and w["checklist"])
                self.assertGreater(w["seconds"], 0)
                if w.get("table"):
                    table = w["table"]
                    self.assertTrue(all(len(row) == len(table["columns"]) for row in table["rows"]))


@override_settings(APP_PIN="")
class TrainingWorkspaceTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username="training-studio-test", password="fixture-only")
        self.client.force_login(user)
        self.url = reverse("training")

    def test_home_and_writing_path(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'data-skill-card=', count=6)
        self.assertContains(response, 'id="th-resume-link"')
        response = self.client.get(self.url, {"skill": "Writing", "view": "lessons"})
        self.assertContains(response, "Task 1 foundations")
        self.assertContains(response, "Task 2 essay foundations")
        self.assertContains(response, "Paraphrase the question")
        self.assertNotContains(response, 'data-lesson="s-part1"')
        self.assertEqual(len(response.context["lessons"]), 25)

    def test_individual_workouts_and_existing_urls(self):
        for lesson in ("w-t1-features", "w-t2-intro", "s-part2"):
            prompts = []
            for exercise in range(1, 4):
                response = self.client.get(self.url, {"module": lesson, "exercise": exercise})
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.context["exercise"], exercise)
                self.assertEqual(response.context["lesson_data"]["module"]["workout_count"], 3)
                self.assertContains(response, 'data-workout=', count=3)
                prompts.append(response.context["lesson_data"]["module"]["open"]["prompt"])
            self.assertEqual(len(set(prompts)), 3)
        self.assertEqual(self.client.get(self.url, {"module": "w-t1-features", "exercise": 999}).context["exercise"], 3)
        self.assertEqual(self.client.get(self.url, {"module": "s-part1", "exercise": -1}).context["exercise"], 1)
        response = self.client.get(self.url, {"module": "g-agree"})
        self.assertContains(response, 'id="th-theory-heading"')
        self.assertContains(response, 'id="th-starter-quiz"')
        self.assertContains(response, "The number of visitors has increased.")

    def test_auth_required(self):
        self.client.logout()
        self.assertEqual(self.client.get(self.url).status_code, 302)
