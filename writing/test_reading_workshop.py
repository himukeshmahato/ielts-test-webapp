import json
from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from .reading_micro import SKILLS, BY_KEY, bank, exercises, get_exercise, check_answer, bank_evidence, BANK_TYPES, normal


class ReadingMicroContentTests(SimpleTestCase):
    def test_all_skills_and_exact_answers(self):
        self.assertEqual(len(SKILLS),19)
        self.assertEqual(len(bank()),80)
        self.assertEqual(sum(len(exercises(s["key"])) for s in SKILLS),4068)
        bank_ids=set()
        for skill in SKILLS:
            items=exercises(skill["key"])
            self.assertTrue(items and skill["steps"] and skill["example"])
            self.assertEqual(len(items),len({x["id"] for x in items}))
            for item in items:
                self.assertTrue(item["question"] and item["answer"] and item["explanation"])
                self.assertTrue(item["paragraphs"])
                self.assertTrue(all(type(i) is int and 0<=i<len(item["paragraphs"]) for i in item["evidence"]))
                if item["answer"]==["NOT GIVEN"]:
                    self.assertEqual(item["evidence"],[])
                else:
                    self.assertTrue(item["evidence"])
                if item["id"].startswith("b") and skill["key"]!="scan":
                    bank_ids.add(item["id"])
                value=item["answer"] if item["mode"]=="multi" else item["answer"][0]
                self.assertTrue(check_answer(item,value,item["evidence"])["correct"],(skill["key"],item["id"]))
                if item["mode"]=="text":
                    self.assertLessEqual(len(value.split()),item["limit"])
                    self.assertTrue(any(normal(value) in normal(item["paragraphs"][i]) for i in item["evidence"]),
                                    (skill["key"],item["id"],value))
                if item["options"]:
                    self.assertTrue(set(item["answer"]).issubset({o["value"] for o in item["options"]}))
                    self.assertEqual(len(item["options"]),len({o["value"] for o in item["options"]}))
                if item["mode"]=="multi":
                    self.assertEqual(len(item["answer"]),2)
                    self.assertFalse(check_answer(item,item["answer"][:1],[])["correct"])
        self.assertEqual(len(bank_ids),3200)
        self.assertEqual(len(exercises("scan")),720)
        self.assertEqual(len(exercises("diagram")),8)
        self.assertEqual(len(exercises("flow")),8)

    def test_bank_evidence_matches_original_questions(self):
        for test in bank():
            for p,passage in enumerate(test["passages"],1):
                for i,q in enumerate(passage["questions"],1):
                    item=get_exercise(BANK_TYPES[q["type"]],f"b{test['id']}-p{p}-q{i}")
                    self.assertEqual(item["paragraphs"],passage["paragraphs"])
                    self.assertEqual(item["answer"],[q["answer"]])
                    self.assertEqual(item["evidence"],bank_evidence(q))
        self.assertEqual(get_exercise("scan","b1011-p1-q8")["answer"],["C"])

    def test_absence_is_not_fabricated_evidence(self):
        ng=get_exercise("tfng","b1011-p1-q3")
        self.assertEqual(ng["answer"],["NOT GIVEN"])
        self.assertEqual(ng["evidence"],[])
        self.assertIsNone(check_answer(ng,"NOT GIVEN",[1])["evidence_match"])
        self.assertFalse(check_answer(ng,"FALSE",[])["correct"])
        for key in ("ynng","tfng"):
            self.assertTrue(any(x["answer"]==["NOT GIVEN"] for x in exercises(key)))
        text=get_exercise("summary","x01")
        self.assertTrue(check_answer(text,"  ACCESS CODE  ",[0])["correct"])
        self.assertFalse(check_answer(text,"a temporary access code",[0])["correct"])
        self.assertFalse(check_answer(text,"access code",[1])["evidence_match"])


@override_settings(APP_PIN="")
class ReadingWorkshopViewTests(TestCase):
    def setUp(self):
        user=get_user_model().objects.create_user(username="reading-workshop-test",password="fixture-only")
        self.client.force_login(user)
        self.url=reverse("reading_workshop")
        self.check_url=reverse("reading_workshop_check")

    def submit(self,key,ident,answer,marked=None):
        return self.client.post(self.check_url,json.dumps({"skill":key,"exercise":ident,"answer":answer,"marked":marked or []}),content_type="application/json")

    def test_routes_and_catalogue(self):
        self.assertRedirects(self.client.get(reverse("training"),{"skill":"Reading"}),self.url,fetch_redirect_response=False)
        self.assertEqual(self.client.get(reverse("training"),{"skill":"Reading","view":"lessons"}).status_code,200)
        home=self.client.get(self.url)
        self.assertContains(home,'data-rw-skill=',count=19)
        self.assertContains(home,"4068 skill-specific")
        listing=self.client.get(self.url,{"skill":"headings"})
        self.assertContains(listing,'data-rw-exercise=',count=480)
        question=self.client.get(self.url,{"skill":"scan","exercise":"b1011-p1-q8"})
        self.assertContains(question,'data-paragraph=',count=8)
        self.assertContains(question,'id="rw-result" hidden')
        self.assertNotIn("answer",question.context["data"])
        self.assertNotIn("evidence",question.context["data"])
        self.assertContains(self.client.get(self.url,{"skill":"diagram","exercise":"d01"}),"<svg")
        self.assertContains(self.client.get(self.url,{"skill":"flow","exercise":"f01"}),'class="rw-flow"')
        self.assertEqual(self.client.get(self.url,{"skill":"unknown"}).status_code,404)
        self.assertEqual(self.client.get(self.url,{"skill":"scan","exercise":"unknown"}).status_code,404)

    def test_answer_and_evidence_review(self):
        result=self.submit("scan","b1011-p1-q8","C",[2]).json()["result"]
        self.assertTrue(result["correct"])
        self.assertTrue(result["evidence_match"])
        self.assertEqual(result["evidence_labels"],["C"])
        result=self.submit("scan","b1011-p1-q8","B",[1]).json()["result"]
        self.assertFalse(result["correct"])
        self.assertFalse(result["evidence_match"])
        result=self.submit("tfng","b1011-p1-q3","NOT GIVEN").json()["result"]
        self.assertTrue(result["correct"])
        self.assertTrue(result["missing_information"])
        self.assertEqual(result["evidence"],[])
        self.assertEqual(self.submit("scan","b1011-p1-q8","C",[99]).status_code,400)
        self.assertEqual(self.submit("scan","b1011-p1-q8","C",[True]).status_code,400)
        multi=get_exercise("multi","x01")
        self.assertEqual(self.submit("multi","x01",multi["answer"][:1]).status_code,400)
        self.assertTrue(self.submit("multi","x01",multi["answer"]).json()["result"]["correct"])
        self.assertEqual(self.submit("summary","x01","").status_code,400)
        self.assertEqual(self.client.get(self.check_url).status_code,405)
        self.client.logout()
        self.assertEqual(self.client.get(self.url).status_code,302)
        self.assertEqual(self.submit("scan","b1011-p1-q8","C").status_code,302)
