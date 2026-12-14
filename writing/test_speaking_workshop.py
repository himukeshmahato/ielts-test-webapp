import json
from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from .speaking_micro import SKILLS, BY_KEY, exercises, get_exercise, topic_bank
from .original_speaking import build_speaking_test
from .speaking_workshop import review_prompt


class SpeakingMicroContentTests(SimpleTestCase):
    def test_complete_curriculum(self):
        targeted=[s for s in SKILLS if s["kind"]!="topic"]
        self.assertEqual(len(SKILLS),40)
        self.assertEqual(len(targeted),37)
        self.assertEqual(sum(len(exercises(s["key"])) for s in targeted),296)
        self.assertEqual([sum(s["part"]==part for s in targeted) for part in (1,2,3,0)],[17,7,9,4])
        for s in SKILLS:
            items=exercises(s["key"])
            self.assertTrue(items and s["steps"] and s["checks"] and s["example"] and s["model"])
            self.assertEqual(len(items),len({x["id"] for x in items}))
            self.assertTrue(0<s["seconds"]<=120)
            self.assertTrue(0<=s["prep"]<=60)
            for x in items:
                self.assertTrue(x["prompt"] and x["title"])
                self.assertEqual(get_exercise(s["key"],x["id"])["skill"],s)
                if s["kind"]!="topic":self.assertTrue(x["sample"])
                if s["part"]==2:self.assertGreaterEqual(len(x["bullets"]),3)
        for item in exercises("p2-long-turn"):
            self.assertGreater(len(item["sample"].split()),115)
        self.assertIsNone(get_exercise("unknown","x01"))

    def test_topic_bank_exact_source_and_deduplication(self):
        counts=[]
        for part in (1,2,3):
            expected=set()
            for book in range(1,21):
                for test in range(1,5):
                    source=build_speaking_test(book,test)
                    if part==2:
                        expected.add((source["part2"]["topic"],tuple(source["part2"]["bullets"])+((source["part2"]["closing"],) if source["part2"].get("closing") else ())))
                    else:expected.update((q,()) for q in source[f"part{part}"])
            actual=topic_bank(part)
            self.assertEqual(len(actual),len(expected))
            self.assertEqual({(x["prompt"],tuple(x["bullets"])) for x in actual},expected)
            self.assertTrue(all(not x["sample"] for x in actual))
            counts.append(len(actual))
        self.assertEqual(counts[1],80)
        print("Speaking topic-bank counts:",counts,"total exercises:",296+sum(counts))

    def test_transcript_review_is_not_acoustic_scoring(self):
        item=get_exercise("p1-past","x01")
        prompt=review_prompt(item,"Yesterday I go for a walk.")
        self.assertIn("Do not assess pronunciation",prompt)
        self.assertIn("Do not assign any IELTS band",prompt)
        self.assertIn("Yesterday I go for a walk.",prompt)
        self.assertIn(item["prompt"],prompt)


@override_settings(APP_PIN="")
class SpeakingWorkshopViewTests(TestCase):
    def setUp(self):
        self.user=get_user_model().objects.create_user(username="speaking-micro-test",password="fixture-only")
        self.client.force_login(self.user)
        self.url=reverse("speaking_workshop")
        self.review_url=reverse("speaking_workshop_review")

    def submit(self,key,ident,answer):
        return self.client.post(self.review_url,json.dumps({"skill":key,"exercise":ident,"answer":answer}),content_type="application/json")

    def test_routes_parts_and_old_simulator(self):
        self.assertRedirects(self.client.get(reverse("training"),{"skill":"Speaking"}),self.url,fetch_redirect_response=False)
        self.assertEqual(self.client.get(reverse("training"),{"skill":"Speaking","view":"lessons"}).status_code,200)
        for part,count in ((1,18),(2,8),(3,10),(0,4)):
            self.assertContains(self.client.get(self.url,{"part":part}),'data-sw-skill=',count=count)
        self.assertContains(self.client.get(self.url,{"skill":"p1-past"}),'data-sw-exercise=',count=8)
        cue=self.client.get(self.url,{"skill":"p2-long-turn","exercise":"x01"})
        self.assertContains(cue,'id="sw-prep-clock"')
        self.assertContains(cue,'id="sw-record"')
        self.assertEqual(cue.context["data"]["seconds"],120)
        self.assertEqual(cue.context["data"]["prep"],60)
        pron=self.client.get(self.url,{"skill":"pron-final-sounds","exercise":"x01"})
        self.assertNotContains(pron,'id="sw-feedback"')
        self.assertContains(self.client.get(self.url,{"skill":"topic-2","exercise":topic_bank(2)[0]["id"]}),"Technique example on another prompt")
        self.assertEqual(self.client.get(self.url,{"skill":"unknown"}).status_code,404)
        self.assertEqual(self.client.get(self.url,{"skill":"p1-past","exercise":"unknown"}).status_code,404)
        self.assertEqual(self.client.get(reverse("speaking_test",args=[1011]),{"mode":"practice","parts":"1"}).status_code,200)

    def test_feedback_validation_and_fallback(self):
        answer="Yesterday I go for a walk."
        with patch("writing.speaking_workshop.marking.provider_chain",return_value=([],False)):
            self.assertEqual(self.submit("p1-past","x01",answer).status_code,503)
        fake={"summary":"Use the past form.","checks":[],
              "corrections":[{"original":"I go","replacement":"I went","reason":"Finished time."},
                             {"original":"invented","replacement":"changed","reason":"Not in transcript."}],
              "improved_answer":"Yesterday I went for a walk.","next_step":"Repeat with a finished time phrase.","band":9}
        with patch("writing.speaking_workshop.marking.provider_chain",return_value=([("fixture",None)],False)),patch("writing.speaking_workshop.marking._call_ai",return_value=json.dumps(fake)):
            response=self.submit("p1-past","x01",answer)
        self.assertEqual(response.status_code,200)
        review=response.json()["review"]
        self.assertEqual(len(review["corrections"]),1)
        self.assertEqual(len(review["checks"]),3)
        self.assertNotIn("band",review)
        self.assertEqual(self.submit("pron-final-sounds","x01","We walked past the shops.").status_code,400)
        self.assertEqual(self.submit("p1-past","x01","").status_code,400)
        self.assertEqual(self.client.get(self.review_url).status_code,405)
        self.client.logout()
        self.assertEqual(self.client.get(self.url).status_code,302)
        self.assertEqual(self.submit("p1-past","x01",answer).status_code,302)
