import json
from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from .listening_micro import SKILLS, BY_KEY, bank, bank_clip, exercises, get_exercise, check_answer, dictation_diff, MAP


class ListeningMicroContentTests(SimpleTestCase):
    def test_all_curriculum_and_answers(self):
        self.assertEqual(len(SKILLS),21)
        self.assertEqual(len(bank()),80)
        self.assertEqual(sum(len(exercises(s["key"])) for s in SKILLS),5250)
        bank_ids=set()
        for skill in SKILLS:
            items=exercises(skill["key"])
            self.assertTrue(items and skill["steps"] and skill["example"])
            self.assertEqual(len(items),len({x["id"] for x in items}))
            for item in items:
                self.assertTrue(item["question"] and item["answer"] and item["explanation"])
                self.assertTrue(0 <= item["evidence"] < len(item["script"]))
                self.assertTrue(all(x["speaker"] and x["text"] for x in item["script"]))
                if item["id"].startswith("b"):
                    bank_ids.add(item["id"])
                if item["mode"]=="shadow":
                    self.assertIsNone(check_answer(item,"review")["correct"])
                elif item["mode"]=="multi":
                    self.assertEqual(len(item["answer"]),2)
                    self.assertTrue(check_answer(item,list(reversed(item["answer"])))["correct"])
                    self.assertFalse(check_answer(item,item["answer"][:1])["correct"])
                else:
                    self.assertTrue(check_answer(item,item["answer"][0])["correct"], (skill["key"],item["id"],item["answer"]))
                if item["options"]:
                    self.assertEqual(len(item["options"]),len({o["value"] for o in item["options"]}))
                    self.assertTrue(set(item["answer"]).issubset({o["value"] for o in item["options"]}))
        self.assertEqual(len(bank_ids),3200)
        self.assertEqual(len(exercises("dictation")),40)
        self.assertEqual(len(exercises("maps")),400)

    def test_evidence_and_map_positions(self):
        # Compare the clip against the actual original bank, not a guessed substring.
        for test in bank():
            for part in range(1,5):
                for i in range(10):
                    item=bank_clip(test,part,i)
                    a,b=MAP[part][i]
                    self.assertEqual(item["script"],test["parts"][part-1]["script"][a:b+1])
                    self.assertEqual(item["answer"],test["parts"][part-1]["questions"][i]["answer"].split("/"))
            for i in range(3,8):
                item=bank_clip(test,2,i)
                self.assertIn("svg",item["diagram"])
                self.assertIn(item["answer"][0], "ABCDEFGH")
        clip=bank_clip(bank()[0],1,0)
        self.assertIn("spell",clip["script"][0]["text"].lower())
        self.assertIn(" - ",clip["script"][clip["evidence"]]["text"])
        self.assertIn("finally",bank_clip(bank()[0],4,7)["script"][0]["text"].lower())

    def test_dictation_alignment(self):
        diff,score,total=dictation_diff("The library closes at nine thirty.","the library closes nine thirteen")
        self.assertEqual((score,total),(4,6))
        self.assertIn("missed",[x["status"] for x in diff])
        self.assertIn("changed",[x["status"] for x in diff])
        self.assertEqual(dictation_diff("One two three.","ONE, two three!")[1:],(3,3))
        self.assertEqual(dictation_diff("one two","one extra two")[1:],(1,2))
        self.assertIsNone(get_exercise("unknown","x01"))


@override_settings(APP_PIN="")
class ListeningWorkshopViewTests(TestCase):
    def setUp(self):
        self.user=get_user_model().objects.create_user(username="listening-micro-test",password="fixture-only")
        self.client.force_login(self.user)
        self.url=reverse("listening_workshop")
        self.check_url=reverse("listening_workshop_check")

    def submit(self,skill,ident,answer):
        return self.client.post(self.check_url,json.dumps({"skill":skill,"exercise":ident,"answer":answer}),content_type="application/json")

    def test_routes_and_existing_lessons(self):
        self.assertRedirects(self.client.get(reverse("training"),{"skill":"Listening"}),self.url,fetch_redirect_response=False)
        old=self.client.get(reverse("training"),{"skill":"Listening","view":"lessons"})
        self.assertEqual(old.status_code,200)
        home=self.client.get(self.url)
        self.assertContains(home,'data-lw-skill=',count=21)
        self.assertContains(home,"5250 skill-specific")
        listing=self.client.get(self.url,{"skill":"spelling"})
        self.assertContains(listing,'data-lw-exercise=',count=80)
        exercise=self.client.get(self.url,{"skill":"maps","exercise":"b1011-p2-q4"})
        self.assertContains(exercise,"<svg")
        self.assertContains(exercise,'id="lw-result" hidden')
        self.assertNotContains(exercise,"Answer evidence")
        self.assertEqual(self.client.get(self.url,{"skill":"unknown"}).status_code,404)
        self.assertEqual(self.client.get(self.url,{"skill":"spelling","exercise":"unknown"}).status_code,404)

    def test_objective_feedback_and_exact_transcript(self):
        item=get_exercise("spelling","b1011-p1-q1")
        response=self.submit("spelling",item["id"],item["answer"][0].upper())
        self.assertEqual(response.status_code,200)
        result=response.json()["result"]
        self.assertTrue(result["correct"])
        self.assertEqual(result["script"],item["script"])
        self.assertEqual(result["evidence"],item["evidence"])
        self.assertFalse(self.submit("spelling",item["id"],"incorrect").json()["result"]["correct"])
        two=get_exercise("choose-two","x01")
        self.assertEqual(self.submit("choose-two","x01",[two["answer"][0]]).status_code,400)
        self.assertEqual(self.submit("choose-two","x01",[two["answer"][0]]*2).status_code,400)
        self.assertTrue(self.submit("choose-two","x01",two["answer"]).json()["result"]["correct"])
        self.assertIsNone(self.submit("shadow","x01","review").json()["result"]["correct"])
        self.assertEqual(self.submit("spelling",item["id"],"").status_code,400)
        self.assertEqual(self.client.get(self.check_url).status_code,405)
        self.client.logout()
        self.assertEqual(self.client.get(self.url).status_code,302)
        self.assertEqual(self.submit("spelling",item["id"],"test").status_code,302)
