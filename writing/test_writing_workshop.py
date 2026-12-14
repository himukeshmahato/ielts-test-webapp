import json
from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from .writing_micro import BY_KEY, TECHNIQUES, chart_contexts, essay_contexts, exercises, exercise_payload, chart_facts
from .writing_workshop import review_prompt, normalise_review
from .diagrams import render_diagram


class WritingWorkshopContentTests(SimpleTestCase):
    def test_full_curriculum_has_unique_stable_contexts_and_all_samples(self):
        self.assertEqual(len(TECHNIQUES),19)
        self.assertEqual(len(chart_contexts()),97)
        self.assertEqual(len(essay_contexts()),20)
        for key in ("a-paraphrase","a-introduction","a-overview","a-details"):
            self.assertEqual(len(exercises(key)),97)
        levels=[set(c["id"] for c in exercises("a-key-"+level)) for level in ("easy","medium","hard")]
        self.assertEqual(len(set.union(*levels)),97)
        self.assertEqual(sum(map(len,levels)),97)
        self.assertEqual(len(exercises("a-data")),71)
        self.assertEqual(len(exercises("a-compare")),71)
        self.assertEqual(sum(len(exercises(s["key"])) for s in TECHNIQUES),813)
        for s in TECHNIQUES:
            self.assertEqual(len(exercises(s["key"])),len({x["id"] for x in exercises(s["key"])}))
            self.assertTrue(s["steps"] and s["demo"] and s["model"] and s["why"] and s["checks"])
            for ctx in exercises(s["key"]):
                with self.subTest(skill=s["key"],exercise=ctx["id"]):
                    item=exercise_payload(s["key"],ctx["id"])
                    self.assertTrue(item["sample"] and item["sample_why"] and item["statement"])
                    if item["diagram"]:
                        self.assertTrue(render_diagram(item["diagram"]))
                    if s["key"]=="a-key-hard":
                        self.assertFalse(item["hint"])
        for ctx in chart_contexts():
            d=ctx["diagram"]
            if d["kind"]=="pie":
                for pie in d["pies"]:
                    self.assertEqual(sum(s["value"] for s in pie["slices"]),100)
            if d["kind"]=="line":
                self.assertTrue(all(len(s["values"])==len(d["x_labels"]) for s in d["series"]))
            if d["kind"]=="bar":
                self.assertTrue(all(len(s["values"])==len(d["categories"]) for s in d["series"]))

    def test_exact_values_and_ranking_for_original_line_chart(self):
        item=exercise_payload("a-details","b1011")
        self.assertIn("South",item["sample"])
        self.assertIn("24",item["sample"])
        self.assertIn("82",item["sample"])
        self.assertIn("65",item["sample"])
        self.assertIn("Visits (thousands)",item["sample"])
        overview=exercise_payload("a-overview","b1011")["sample"]
        self.assertIn("South recorded the highest",overview)
        self.assertIn("Central recorded the lowest",overview)
        self.assertNotIn("82",overview)

    def test_feedback_uses_actual_task_and_filters_invented_quotes(self):
        item=exercise_payload("a-data","b1011")
        answer="South have increased from 24 to 82."
        prompt=review_prompt(item,answer)
        self.assertIn("exact chart values",prompt)
        self.assertIn("South have increased",prompt)
        self.assertIn("not a complete essay",prompt)
        result=normalise_review({"summary":"Check subject–verb agreement.","checks":[],
           "corrections":[{"original":"South have increased","replacement":"The figure for South increased","reason":"Agreement and clarity."},
                          {"original":"not in answer","replacement":"invented","reason":"Bad"}],
           "improved_answer":"The figure for South increased from 24 to 82 thousand visits."},item,answer)
        self.assertEqual(len(result["corrections"]),1)
        self.assertEqual(len(result["checks"]),3)
        self.assertNotIn("band",result)


@override_settings(APP_PIN="")
class WritingWorkshopViewTests(TestCase):
    def setUp(self):
        self.user=get_user_model().objects.create_user(username="workshop-test",password="fixture-only")
        self.client.force_login(self.user)
        self.url=reverse("writing_workshop")
        self.review_url=reverse("writing_workshop_review")

    def test_default_writing_entry_and_old_lessons_preserved(self):
        self.assertRedirects(self.client.get(reverse("training"),{"skill":"Writing"}),self.url,fetch_redirect_response=False)
        old=self.client.get(reverse("training"),{"skill":"Writing","view":"lessons"})
        self.assertEqual(len(old.context["lessons"]),25)
        self.assertEqual(self.client.get(reverse("training"),{"module":"w-t1-paraphrase","exercise":2}).status_code,200)

    def test_catalogue_and_independent_exercises(self):
        home=self.client.get(self.url)
        self.assertContains(home,"97 exercises")
        self.assertContains(home,'data-skill-card=',count=11)
        essay=self.client.get(self.url,{"task":2})
        self.assertContains(essay,'data-skill-card=',count=8)
        listing=self.client.get(self.url,{"skill":"a-introduction"})
        self.assertContains(listing,'data-exercise=',count=97)
        first=self.client.get(self.url,{"skill":"a-introduction","exercise":"b1011"})
        second=self.client.get(self.url,{"skill":"a-introduction","exercise":"b1012"})
        self.assertEqual(first.status_code,200)
        self.assertContains(first,'id="ww-answer"')
        self.assertContains(first,'id="ww-model"')
        self.assertContains(first,"Library visits in three districts")
        self.assertNotEqual(first.context["exercise"]["sample"],second.context["exercise"]["sample"])
        self.assertContains(first,"<svg")
        self.assertEqual(self.client.get(self.url,{"skill":"unknown"}).status_code,404)
        self.assertEqual(self.client.get(self.url,{"skill":"a-introduction","exercise":"unknown"}).status_code,404)

    def test_review_with_mock_provider_and_missing_provider(self):
        payload={"skill":"a-introduction","exercise":"b1011","answer":"The graph shows visits."}
        with patch("writing.writing_workshop.marking.provider_chain",return_value=([],False)):
            response=self.client.post(self.review_url,json.dumps(payload),content_type="application/json")
        self.assertEqual(response.status_code,503)
        fake={"summary":"Include the full scope.","checks":[],
            "corrections":[{"original":"visits","replacement":"annual library visits","reason":"Specify the measure."}],
            "improved_answer":"The line graph presents annual public library visits in three districts from 2004 to 2024."}
        with patch("writing.writing_workshop.marking.provider_chain",return_value=([("fixture",None)],False)),patch("writing.writing_workshop.marking._call_ai",return_value=json.dumps(fake)) as ai:
            response=self.client.post(self.review_url,json.dumps(payload),content_type="application/json")
        self.assertEqual(response.status_code,200)
        self.assertEqual(response.json()["review"]["summary"],fake["summary"])
        self.assertIn("annual visits to public libraries",ai.call_args.args[0])
        self.assertEqual(self.client.post(self.review_url,json.dumps({**payload,"answer":""}),content_type="application/json").status_code,400)
        self.assertEqual(self.client.get(self.review_url).status_code,405)

    def test_login_required(self):
        self.client.logout()
        self.assertEqual(self.client.get(self.url).status_code,302)
        self.assertEqual(self.client.post(self.review_url,"{}",content_type="application/json").status_code,302)
