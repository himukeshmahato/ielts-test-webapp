"""Speaking release checks through the authenticated public workflows.

Audio bytes remain in the browser. These tests cover the durable sitting,
transcript, validated clip metadata, ownership and safe retry behaviour.
"""
import copy
import json
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse

from . import marking, skills
from .models import Attempt, FullTest, SkillAttempt


TEST_STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}


@override_settings(APP_PIN="", ALLOWED_HOSTS=["testserver", "localhost"], STORAGES=TEST_STORAGES)
class SpeakingStudioTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            "speaking-learner", password="long-speaking-test-password")
        cls.other = get_user_model().objects.create_user(
            "speaking-other", password="different-speaking-test-password")

    def setUp(self):
        cache.clear()
        self.client.force_login(self.user)
        self.test = skills.get_test("speaking", 1011)
        self.url = reverse("speaking_test", args=[1011])
        self.feedback = {
            "overall_band": None,
            "transcript_estimate": 6.5,
            "criteria": {},
            "summary": "Develop each idea with a concrete example.",
        }
        evaluator = patch("writing.skills.evaluate_speaking", return_value=self.feedback)
        self.evaluate = evaluator.start()
        self.addCleanup(evaluator.stop)

    def payload(self, **overrides):
        data = {
            "session_id": "qa-sitting-0001",
            "mode": "practice",
            "parts": "1,2,3",
            "time_used_seconds": "97",
        }
        data.update(overrides)
        return data

    def clip(self, question="p1-0", **overrides):
        data = {
            "questionKey": question,
            "durationSeconds": 12.345,
            "size": 2048,
            "mimeType": "audio/webm;codecs=opus",
            "saved": True,
            "updatedAt": "2026-12-14T12:34:56.789Z",
        }
        data.update(overrides)
        return data

    def submit(self, **overrides):
        response = self.client.post(self.url, self.payload(**overrides))
        self.assertEqual(response.status_code, 302)
        return SkillAttempt.objects.get(
            user=self.user, skill="speaking", test_id=1011,
            client_session_id=overrides.get("session_id", "qa-sitting-0001")), response

    def test_studio_submission_and_feedback_require_login(self):
        attempt = SkillAttempt.objects.create(
            user=self.user, skill="speaking", test_id=1011)
        self.client.logout()
        for method, url in (
            ("get", self.url),
            ("post", self.url),
            ("get", reverse("skill_result", args=[attempt.pk])),
            ("post", reverse("speaking_feedback", args=[attempt.pk])),
        ):
            with self.subTest(method=method, url=url):
                response = getattr(self.client, method)(url)
                self.assertEqual(response.status_code, 302)
                self.assertIn("login", response.url)
        self.assertEqual(SkillAttempt.objects.count(), 1)
        self.evaluate.assert_not_called()

    def test_selected_parts_preserve_each_question_index_and_ignore_other_parts(self):
        first = [f"Part one answer {i}." for i in range(len(self.test["part1"]))]
        third = [f"Part three answer {i}." for i in range(len(self.test["part3"]))]
        for selected in ([1], [2], [3], [1, 3]):
            with self.subTest(parts=selected):
                sid = "qa-selected-" + "-".join(map(str, selected))
                attempt, _ = self.submit(
                    session_id=sid, parts=",".join(map(str, selected)),
                    part1_answer=first + ["Ignore this extra answer."],
                    part2_answer="My long turn.", part3_answer=third)
                self.assertEqual(attempt.parts, selected)
                self.assertEqual(attempt.answers["_parts"], selected)
                self.assertEqual(attempt.answers["part1"], first if 1 in selected else [""] * len(first))
                self.assertEqual(attempt.answers["part2"], "My long turn." if 2 in selected else "")
                self.assertEqual(attempt.answers["part3"], third if 3 in selected else [""] * len(third))
                result = self.client.get(reverse("skill_result", args=[attempt.pk]))
                rows = result.context["speaking_answers"]
                self.assertEqual({row["part"] for row in rows}, set(selected))
                for part, count in ((1, len(first)), (2, 1), (3, len(third))):
                    self.assertEqual(result.content.decode().count(f'name="part{part}_answer"'),
                                     count if part in selected else 0)
                for row in rows:
                    expected = "My long turn." if row["part"] == 2 else (
                        first if row["part"] == 1 else third)[row["number"] - 1]
                    self.assertEqual(row["answer"], expected)
        self.assertEqual(self.evaluate.call_count, 4)

    def test_short_answer_arrays_are_padded_without_shifting_positions(self):
        attempt, _ = self.submit(parts="1", part1_answer=["First answer.", "", "Third answer."])
        self.assertEqual(attempt.answers["part1"][:3], ["First answer.", "", "Third answer."])
        self.assertEqual(attempt.answers["part1"][3:], [""] * (len(self.test["part1"]) - 3))
        self.assertEqual(len(attempt.answers["part3"]), len(self.test["part3"]))

    def test_practice_config_normalizes_selection_and_owns_browser_scope(self):
        response = self.client.get(self.url, {
            "parts": "3,1,3,9,invalid", "time_limit_seconds": "600",
            "sessionKey": "someone-elses-browser-recordings", "fresh": "1",
        })
        self.assertEqual(response.status_code, 200)
        config = response.context["speaking_config"]
        self.assertEqual(config["parts"], [1, 3])
        self.assertEqual(config["durationSeconds"], 600)
        self.assertEqual(config["userKey"], str(self.user.pk))
        self.assertEqual(config["sessionKey"], f"ielts-speaking-v2:{self.user.pk}:1011:practice:1,3:solo")
        self.assertTrue(config["fresh"])
        self.assertIsNone(config["fullId"])
        self.assertContains(response, 'name="preparation_notes"')

    def test_practice_duration_uses_only_supported_choices(self):
        for requested, expected in (("0", 0), ("600", 600), ("780", 780),
                                    ("30", 0), ("-1", 0), ("invalid", 0)):
            with self.subTest(requested=requested):
                response = self.client.get(self.url, {"time_limit_seconds": requested})
                self.assertEqual(response.context["speaking_config"]["durationSeconds"], expected)

    def test_all_seven_selections_in_both_modes(self):
        cases = [([1], 270), ([2], 180), ([3], 300), ([1, 2], 450),
                 ([1, 3], 570), ([2, 3], 480), ([1, 2, 3], 780)]
        for mode in ("practice", "simulation"):
            for parts, duration in cases:
                with self.subTest(mode=mode, parts=parts):
                    selection = ",".join(map(str, parts))
                    response = self.client.get(self.url, {"mode": mode, "parts": selection})
                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(response.context["parts"], parts)
                    self.assertEqual(response.context["speaking_config"]["durationSeconds"],
                                     duration if mode == "simulation" else 0)
                    self.assertEqual(len(response.context["part_choices"]), 3)
                    self.assertEqual([int(choice["value"]) for choice in response.context["part_choices"] if choice["selected"]], parts)
                    self.assertContains(response, 'type="checkbox" name="parts"', count=3)
                    self.assertNotContains(response, 'id="speaking-part-choice"')
                    self.assertContains(response, f'id="speaking-parts-field" value="{selection}"')
                    attempt, _ = self.submit(
                        mode=mode, parts=selection, session_id="qa-" + mode + "-" + selection.replace(",", "-"),
                        part1_answer=["Interview answer."], part2_answer="Long turn answer.",
                        part3_answer=["Discussion answer."])
                    self.assertEqual(attempt.parts, parts)
                    self.assertEqual(attempt.answers["_session"]["duration_limit"],
                                     duration if mode == "simulation" else 0)
                    self.assertEqual(bool(attempt.answers["part1"][0]), 1 in parts)
                    self.assertEqual(bool(attempt.answers["part2"]), 2 in parts)
                    self.assertEqual(bool(attempt.answers["part3"][0]), 3 in parts)
                    result = self.client.get(reverse("skill_result", args=[attempt.pk]))
                    self.assertEqual({row["part"] for row in result.context["speaking_answers"]}, set(parts))

    def test_checkbox_defaults_and_native_form_submissions(self):
        response = self.client.get(self.url)
        self.assertEqual([choice["selected"] for choice in response.context["part_choices"]], [True, True, True])
        self.assertContains(response, 'type="checkbox" name="parts"', count=3)
        for selected in ([1], [2], [3], [1, 2], [1, 3], [2, 3], [1, 2, 3]):
            for mode in ("practice", "simulation"):
                with self.subTest(selected=selected, mode=mode):
                    response = self.client.get(self.url, {"select_parts": "1", "parts": selected, "mode": mode})
                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(response.context["parts"], selected)
                    self.assertEqual([int(c["value"]) for c in response.context["part_choices"] if c["selected"]], selected)
        self.assertEqual(self.client.get(self.url, {"select_parts": "1"}).status_code, 400)

    def test_full_test_forces_simulation_and_links_the_actual_sitting(self):
        full = FullTest.objects.create(user=self.user, test_id=1011)
        response = self.client.get(self.url, {"full": full.pk, "parts": "1", "mode": "practice"})
        self.assertEqual(response.context["speaking_config"]["fullId"], full.pk)
        self.assertEqual(response.context["speaking_config"]["mode"], "simulation")
        self.assertEqual(response.context["speaking_config"]["parts"], [1, 2, 3])
        attempt, _ = self.submit(full=full.pk, mode="practice", parts="1", part1_answer=["My answer."])
        full.refresh_from_db()
        self.assertEqual(full.speaking_id, attempt.pk)
        self.assertEqual(attempt.mode, "simulation")
        self.assertEqual(attempt.parts, [1, 2, 3])
        self.assertEqual(attempt.answers["_session"]["full_id"], full.pk)

    def test_foreign_full_test_cannot_be_modified(self):
        full = FullTest.objects.create(user=self.other, test_id=1011)
        response = self.client.post(self.url, self.payload(full=full.pk, part2_answer="My answer."))
        self.assertIn(response.status_code, (302, 404))
        full.refresh_from_db()
        self.assertIsNone(full.speaking_id)
        self.assertFalse(SkillAttempt.objects.filter(user=self.other).exists())
        for attempt in SkillAttempt.objects.filter(user=self.user):
            self.assertIsNone(attempt.answers["_session"]["full_id"])

    def test_full_test_with_different_test_number_is_rejected(self):
        full = FullTest.objects.create(user=self.user, test_id=1021)
        for method in ("get", "post"):
            with self.subTest(method=method):
                response = getattr(self.client, method)(self.url, self.payload(full=full.pk, part2_answer="Wrong test."))
                self.assertEqual(response.status_code, 404)
        self.assertFalse(SkillAttempt.objects.exists())
        self.evaluate.assert_not_called()

    def test_resubmitting_a_sitting_is_idempotent_and_keeps_the_first_answers(self):
        attempt, first = self.submit(parts="2", part2_answer="The answer I submitted first.")
        replay = self.client.post(self.url, self.payload(parts="2", part2_answer="A duplicate request changed this."))
        self.assertEqual(replay.status_code, 302)
        self.assertEqual(replay.url, first.url)
        self.assertEqual(SkillAttempt.objects.count(), 1)
        self.evaluate.assert_called_once()
        attempt.refresh_from_db()
        self.assertEqual(attempt.answers["part2"], "The answer I submitted first.")

    def test_replaying_a_session_in_a_different_context_cannot_satisfy_a_full_test(self):
        full = FullTest.objects.create(user=self.user, test_id=1011)
        conflicts = ({"parts": "2"}, {"mode": "simulation"}, {"full": full.pk})
        for index, conflict in enumerate(conflicts):
            with self.subTest(conflict=conflict):
                sid = f"qa-context-conflict-{index}"
                attempt, _ = self.submit(session_id=sid, parts="1", part1_answer=["Practice only."])
                payload = self.payload(session_id=sid, parts="1", part1_answer=["Replayed answer."])
                payload.update(conflict)
                response = self.client.post(self.url, payload)
                self.assertIn(response.status_code, (400, 409))
                attempt.refresh_from_db()
                self.assertEqual(attempt.mode, "practice")
                self.assertEqual(attempt.parts, [1])
                self.assertEqual(attempt.answers["part1"][0], "Practice only.")
                full.refresh_from_db()
                self.assertIsNone(full.speaking_id)
        self.assertEqual(SkillAttempt.objects.count(), 3)
        self.assertEqual(self.evaluate.call_count, 3)

    def test_same_sitting_id_is_scoped_to_owner_and_test(self):
        first, _ = self.submit(part2_answer="First learner.")
        self.client.force_login(self.other)
        second = self.client.post(self.url, self.payload(part2_answer="Another learner."))
        third = self.client.post(reverse("speaking_test", args=[1012]), self.payload(part2_answer="Another test."))
        self.assertEqual((second.status_code, third.status_code), (302, 302))
        self.assertEqual(SkillAttempt.objects.count(), 3)
        self.assertEqual(SkillAttempt.objects.filter(user=self.other).count(), 2)
        self.assertEqual(self.client.get(reverse("skill_result", args=[first.pk])).status_code, 404)
        self.assertEqual(self.evaluate.call_count, 3)

    def test_invalid_sitting_ids_are_rejected_before_saving_or_feedback(self):
        for sid in ("short", "a" * 65, "bad/sitting", "bad sitting", "<script>", "not-ASCII-é"):
            with self.subTest(sid=sid):
                response = self.client.post(self.url, self.payload(session_id=sid, part2_answer="My answer."))
                self.assertEqual(response.status_code, 400)
        self.assertFalse(SkillAttempt.objects.exists())
        self.evaluate.assert_not_called()

    def test_invalid_recording_manifest_envelopes_are_rejected(self):
        for manifest in ("{", "{}", "null", '"audio"', json.dumps([self.clip()] * 61)):
            with self.subTest(manifest=manifest[:30]):
                response = self.client.post(self.url, self.payload(recording_manifest=manifest))
                self.assertEqual(response.status_code, 400)
        self.assertFalse(SkillAttempt.objects.exists())
        self.evaluate.assert_not_called()

    def test_malformed_clip_entries_are_ignored_without_crashing_submission(self):
        malformed = [None, "audio", 1, [], {}, {"questionKey": []}, {"questionKey": {}}, self.clip()]
        attempt, _ = self.submit(recording_manifest=json.dumps(malformed))
        clips = attempt.answers["_session"]["recordings"]
        self.assertEqual([clip["questionKey"] for clip in clips], ["p1-0"])
        self.evaluate.assert_not_called()

    def test_recording_metadata_is_bounded_and_never_accepts_client_storage_scope(self):
        manifest = [
            self.clip(url="https://example.invalid/audio", sessionKey="foreign", arbitrary="ignored"),
            self.clip("p3-0"),
            self.clip("p1-1", durationSeconds=float("nan")),
            self.clip("p1-2", durationSeconds=float("inf")),
            self.clip("p1-3", durationSeconds=-1),
            self.clip("p1-4", durationSeconds=1801),
            self.clip("p1-5", size=100_000_001),
            self.clip("p1-6", size=-1),
            self.clip("p1-7", mimeType="text/html"),
            self.clip("p1-8", size={}),
        ]
        attempt, _ = self.submit(parts="1", recording_manifest=json.dumps(manifest),
                                  session_scope="foreign", sessionKey="foreign", userKey=self.other.pk)
        session = attempt.answers["_session"]
        expected = self.clip(durationSeconds=12.35)
        self.assertEqual(session["recordings"], [expected])
        self.assertEqual(session["scope"], f"ielts-speaking-v2:{self.user.pk}:1011:practice:1:solo:qa-sitting-0001")
        self.assertEqual(session["parts"], [1])
        self.assertEqual(session["id"], attempt.client_session_id)
        self.assertEqual(session["version"], 2)

    def test_audio_only_or_whitespace_answers_are_saved_without_ai_scoring(self):
        attempt, response = self.submit(
            part1_answer=["  ", "\n"], part2_answer="\t", part3_answer=[" "],
            recording_manifest=json.dumps([self.clip()]))
        self.evaluate.assert_not_called()
        self.assertIsNone(attempt.feedback)
        self.assertIsNone(attempt.band)
        result = self.client.get(response.url)
        summary = result.context["speaking_summary"]
        self.assertEqual(summary["answered"], 0)
        self.assertEqual(summary["words"], 0)
        self.assertEqual(summary["recordings"], 1)
        self.assertEqual(summary["recorded_seconds"], 12)

    def test_time_used_is_bounded_and_unparseable_values_are_safe(self):
        for index, (value, expected) in enumerate((("-5", 0), ("99999999", 21600), ("invalid", 0), ("125", 125))):
            with self.subTest(value=value):
                attempt, _ = self.submit(session_id=f"qa-time-value-{index}", time_used_seconds=value)
                self.assertEqual(attempt.time_used_seconds, expected)
        self.evaluate.assert_not_called()

    def test_oversized_transcript_is_rejected_but_preparation_notes_are_bounded(self):
        response = self.client.post(self.url, self.payload(part2_answer="x" * 20001))
        self.assertEqual(response.status_code, 400)
        self.assertFalse(SkillAttempt.objects.exists())
        attempt, _ = self.submit(preparation_notes="n" * 10000)
        self.assertEqual(len(attempt.answers["_session"]["notes"]), 6000)
        self.evaluate.assert_not_called()

    def test_feedback_endpoint_requires_ownership_speaking_and_post(self):
        attempt, _ = self.submit()
        feedback_url = reverse("speaking_feedback", args=[attempt.pk])
        self.assertEqual(self.client.get(feedback_url).status_code, 405)
        other_attempt = SkillAttempt.objects.create(user=self.other, skill="speaking", test_id=1011)
        reading = SkillAttempt.objects.create(user=self.user, skill="reading", test_id=1011)
        for forbidden in (other_attempt, reading):
            response = self.client.post(reverse("speaking_feedback", args=[forbidden.pk]), {"part2_answer": "Attempted edit."})
            self.assertEqual(response.status_code, 404)
            forbidden.refresh_from_db()
            self.assertEqual(forbidden.answers, {})
        self.evaluate.assert_not_called()

    def test_feedback_retry_preserves_sitting_and_recordings_after_provider_failure(self):
        self.evaluate.side_effect = [marking.MarkingError("no_api_key"), self.feedback]
        attempt, _ = self.submit(parts="1", part1_answer=["Original transcript."],
                                  preparation_notes="My preparation.",
                                  recording_manifest=json.dumps([self.clip()]))
        self.assertIsNone(attempt.feedback)
        session = copy.deepcopy(attempt.answers["_session"])
        response = self.client.post(reverse("speaking_feedback", args=[attempt.pk]), {
            "part1_answer": ["Corrected transcript."],
            "part2_answer": "Ignore an unselected part.",
            "parts": "2", "mode": "simulation", "session_id": "qa-injected-session",
            "recording_manifest": json.dumps([self.clip("p2")]),
            "sessionKey": "foreign", "preparation_notes": "Do not replace saved notes.",
        })
        self.assertRedirects(response, reverse("skill_result", args=[attempt.pk]))
        attempt.refresh_from_db()
        self.assertEqual(SkillAttempt.objects.count(), 1)
        self.assertEqual(attempt.answers["part1"][0], "Corrected transcript.")
        self.assertEqual(attempt.answers["part2"], "")
        self.assertEqual(attempt.answers["_session"], session)
        self.assertEqual(attempt.answers["_parts"], [1])
        self.assertEqual(attempt.client_session_id, "qa-sitting-0001")
        self.assertEqual(attempt.mode, "practice")
        self.assertEqual(attempt.feedback, self.feedback)
        self.assertIsNone(attempt.band)
        self.assertEqual(self.evaluate.call_count, 2)

    def test_rejected_feedback_edit_does_not_mutate_saved_transcript_or_feedback(self):
        attempt, _ = self.submit(part2_answer="Keep this transcript.")
        before = copy.deepcopy(attempt.answers)
        self.evaluate.reset_mock()
        response = self.client.post(reverse("speaking_feedback", args=[attempt.pk]), {"part2_answer": "x" * 20001})
        self.assertEqual(response.status_code, 400)
        attempt.refresh_from_db()
        self.assertEqual(attempt.answers, before)
        self.assertEqual(attempt.feedback, self.feedback)
        self.evaluate.assert_not_called()

    def test_clearing_a_transcript_clears_obsolete_feedback_without_scoring_audio(self):
        attempt, _ = self.submit(part2_answer="A previous answer.", recording_manifest=json.dumps([self.clip()]))
        session = copy.deepcopy(attempt.answers["_session"])
        self.evaluate.reset_mock()
        response = self.client.post(reverse("speaking_feedback", args=[attempt.pk]), {"part2_answer": "  "})
        self.assertEqual(response.status_code, 302)
        attempt.refresh_from_db()
        self.assertIsNone(attempt.feedback)
        self.assertIsNone(attempt.band)
        self.assertEqual(attempt.answers["_session"], session)
        self.evaluate.assert_not_called()

    def test_legacy_submission_without_session_id_still_saves_and_renders(self):
        for _ in range(2):
            response = self.client.post(self.url, {"part2_answer": "Legacy long turn."})
            self.assertEqual(response.status_code, 302)
            result = self.client.get(response.url)
            self.assertEqual(result.status_code, 200)
            self.assertEqual(result.context["speaking_recordings"]["sessionKey"], "")
        self.assertEqual(SkillAttempt.objects.filter(client_session_id="").count(), 2)
        self.assertEqual(self.evaluate.call_count, 2)

    def test_result_uses_owner_derived_scope_and_exact_question_recordings(self):
        manifest = [self.clip("p3-1"), self.clip("p3-4", saved=False)]
        attempt, _ = self.submit(parts="3", part3_answer=["First.", "Second answer."],
                                  recording_manifest=json.dumps(manifest))
        attempt.answers["_session"]["scope"] = "an-untrusted-client-scope"
        attempt.save(update_fields=["answers"])
        response = self.client.get(reverse("skill_result", args=[attempt.pk]))
        context = response.context
        self.assertEqual(context["speaking_recordings"]["sessionKey"],
                         f"ielts-speaking-v2:{self.user.pk}:1011:practice:3:solo:qa-sitting-0001")
        rows = {row["key"]: row for row in context["speaking_answers"]}
        self.assertEqual(len(rows), len(self.test["part3"]))
        self.assertIsNone(rows["p3-0"]["recording"])
        self.assertEqual(rows["p3-1"]["recording"]["updatedAt"], manifest[0]["updatedAt"])
        self.assertFalse(rows["p3-4"]["recording"]["saved"])
        self.assertEqual(context["speaking_summary"]["answered"], 2)
        self.assertEqual(context["speaking_summary"]["questions"], len(self.test["part3"]))
        self.assertIsNone(attempt.band)


@override_settings(APP_PIN="", ALLOWED_HOSTS=["testserver", "localhost"], STORAGES=TEST_STORAGES)
class SpeakingCoachingEvidenceTests(TestCase):
    @patch("writing.marking._call_ai")
    def test_partial_practice_limits_coaching_to_selected_parts_and_never_invents_audio_score(self, call_ai):
        user = get_user_model().objects.create_user("speaking-evidence", password="long-evidence-password")
        self.client.force_login(user)
        call_ai.return_value = json.dumps({
            "overall_band": 8,
            "criteria": {
                "fluency_coherence": {"band": 7},
                "lexical_resource": {"band": 6},
                "grammar": {"band": 6.5},
                "pronunciation": {"band": 9},
            },
        })
        response = self.client.post(reverse("speaking_test", args=[1011]), {
            "parts": "2", "mode": "practice", "session_id": "qa-evidence-session",
            "part2_answer": "I recently learned how to repair a bicycle with a friend.",
        })
        self.assertEqual(response.status_code, 302)
        attempt = SkillAttempt.objects.get(user=user)
        self.assertIsNone(attempt.band)
        self.assertIsNone(attempt.feedback["overall_band"])
        self.assertIsNone(attempt.feedback["criteria"]["pronunciation"]["band"])
        self.assertEqual(attempt.feedback["transcript_estimate"], 6.5)
        prompt = call_ai.call_args.args[0]
        self.assertIn("Only parts 2 were selected", prompt)
        self.assertIn("Do not penalise unselected parts", prompt)
        self.assertIn("Do not infer speaking speed", prompt)
        self.assertEqual(prompt.count("Not selected for this practice sitting"), 2)


@override_settings(APP_PIN="", ALLOWED_HOSTS=["testserver", "localhost"], STORAGES=TEST_STORAGES)
class PracticeHistoryAndAnalysisTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user("history-learner", password="history-test-password")
        cls.other = get_user_model().objects.create_user("history-other", password="other-history-password")
        cls.writing = Attempt.objects.create(
            user=cls.user, mode=Attempt.MOCK, status=Attempt.MARKED, task_number="both",
            prompt_title="Practice Book 01 · Test 1: Writing", overall_band=6.5,
            word_count_task1=160, word_count_task2=270)
        cls.draft = Attempt.objects.create(user=cls.user, status=Attempt.DRAFT, prompt_title="My unfinished draft")
        cls.reading = SkillAttempt.objects.create(
            user=cls.user, skill="reading", test_id=1011, parts=[1],
            mode="practice", score_raw=0, score_total=13, band=2)
        cls.listening = SkillAttempt.objects.create(
            user=cls.user, skill="listening", test_id=1021, parts=[1, 2, 3, 4],
            mode="simulation", score_raw=25, score_total=40, band=6)
        cls.speaking_saved = SkillAttempt.objects.create(
            user=cls.user, skill="speaking", test_id=1012, parts=[2], mode="practice")
        cls.speaking_feedback = SkillAttempt.objects.create(
            user=cls.user, skill="speaking", test_id=1013, parts=[1], mode="practice",
            feedback={"summary": "Example-based coaching.", "criteria": {}})
        cls.other_writing = Attempt.objects.create(
            user=cls.other, status=Attempt.MARKED, prompt_title="PRIVATE OWNER ESSAY", overall_band=8)
        cls.other_speaking = SkillAttempt.objects.create(
            user=cls.other, skill="speaking", test_id=1011, answers={"part2": "PRIVATE OWNER TRANSCRIPT"})

    def setUp(self):
        cache.clear()
        self.client.force_login(self.user)

    def history(self, **filters):
        response = self.client.get(reverse("history"), filters)
        self.assertEqual(response.status_code, 200)
        return response

    def urls(self, response):
        return {row["url"] for row in response.context["history_rows"]}

    def test_history_combines_four_skills_but_only_owned_saved_attempts(self):
        response = self.history()
        expected = {reverse("result", args=[self.writing.pk])}
        expected.update(reverse("skill_result", args=[attempt.pk]) for attempt in (
            self.reading, self.listening, self.speaking_saved, self.speaking_feedback))
        self.assertEqual(self.urls(response), expected)
        self.assertEqual(response.context["total_attempts"], 5)
        self.assertEqual({item["name"]: item["count"] for item in response.context["skill_counts"]},
                         {"listening": 1, "reading": 1, "writing": 1, "speaking": 2})
        self.assertNotContains(response, "PRIVATE OWNER")
        self.assertNotContains(response, "My unfinished draft")
        self.client.logout()
        self.assertEqual(self.client.get(reverse("history")).status_code, 302)

    def test_history_skill_mode_book_and_task_filters_match_actual_attempts(self):
        cases = (
            ({"skill": "speaking"}, [self.speaking_saved, self.speaking_feedback], []),
            ({"mode": "simulation"}, [self.listening], [self.writing]),
            ({"mode": "mock"}, [], [self.writing]),
            ({"mode": "practice"}, [self.reading, self.speaking_saved, self.speaking_feedback], []),
            ({"book": "1"}, [self.reading, self.speaking_saved, self.speaking_feedback], [self.writing]),
            ({"book": "2"}, [self.listening], []),
            ({"task": "both"}, [], [self.writing]),
            ({"skill": "speaking", "book": "2"}, [], []),
        )
        for filters, others, writings in cases:
            with self.subTest(filters=filters):
                expected = {reverse("skill_result", args=[item.pk]) for item in others}
                expected.update(reverse("result", args=[item.pk]) for item in writings)
                self.assertEqual(self.urls(self.history(**filters)), expected)

    def test_history_distinguishes_saved_audio_from_feedback_and_zero_score(self):
        ready = self.history(status="marked")
        self.assertIn(reverse("skill_result", args=[self.reading.pk]), self.urls(ready))
        self.assertIn(reverse("skill_result", args=[self.speaking_feedback.pk]), self.urls(ready))
        self.assertNotIn(reverse("skill_result", args=[self.speaking_saved.pk]), self.urls(ready))
        saved = self.history(status="submitted")
        self.assertEqual(self.urls(saved), {reverse("skill_result", args=[self.speaking_saved.pk])})
        self.assertEqual(saved.context["history_rows"][0]["status"], "Saved")
        self.assertIsNone(saved.context["history_rows"][0]["band"])

    def test_history_search_and_invalid_filters_cannot_expose_other_owners(self):
        self.assertEqual(self.history(q="PRIVATE OWNER").context["total_attempts"], 0)
        self.assertEqual(self.urls(self.history(q="speaking")), {
            reverse("skill_result", args=[self.speaking_saved.pk]),
            reverse("skill_result", args=[self.speaking_feedback.pk]),
        })
        response = self.history(skill="invalid", book="<script>", page="bad")
        self.assertEqual(response.context["total_attempts"], 5)
        self.assertNotContains(response, "PRIVATE OWNER")

    def test_selected_part_result_counts_right_wrong_and_blank_once(self):
        test = skills.get_test("listening", 1011)
        questions = skills.flat_questions("listening", test, [2])
        given = {
            f"q_{questions[0]['number']}": str(questions[0]["answer"]).split("/")[0],
            f"q_{questions[1]['number']}": str(questions[1]["answer"]).split("/")[0],
            f"q_{questions[2]['number']}": "a deliberately incorrect answer",
        }
        response = self.client.post(reverse("skill_test", args=["listening", 1011]),
                                    {"mode": "practice", "parts": "2", **given})
        self.assertEqual(response.status_code, 302)
        result = self.client.get(response.url)
        analysis = result.context["analysis"]
        self.assertEqual((analysis["total"], analysis["missed"], analysis["blank"]), (10, 8, 7))
        self.assertEqual(len(analysis["by_part"]), 1)
        part = analysis["by_part"][0]
        self.assertEqual((part["key"], part["correct"], part["total"], part["blank"], part["percent"]), (2, 2, 10, 7, 20))
        self.assertEqual(sum(group["total"] for group in analysis["by_type"]), 10)
        self.assertEqual(sum(group["correct"] for group in analysis["by_type"]), 2)
        self.assertEqual(sum(group["blank"] for group in analysis["by_type"]), 7)
        self.assertIsNotNone(analysis["weakest"])
        self.assertTrue(analysis["tip"])
        self.assertEqual([row["number"] for row in result.context["review"]], list(range(11, 21)))

    def test_perfect_subset_does_not_invent_a_weakness(self):
        test = skills.get_test("reading", 1011)
        questions = skills.flat_questions("reading", test, [3])
        response = self.client.post(reverse("skill_test", args=["reading", 1011]), {
            "mode": "practice", "parts": "3",
            **{f"q_{question['number']}": str(question["answer"]).split("/")[0] for question in questions},
        })
        self.assertEqual(response.status_code, 302)
        result = self.client.get(response.url)
        analysis = result.context["analysis"]
        self.assertEqual(analysis["total"], len(questions))
        self.assertEqual((analysis["missed"], analysis["blank"]), (0, 0))
        self.assertIsNone(analysis["weakest"])
        self.assertEqual(analysis["tip"], "")
        self.assertTrue(all(group["percent"] == 100 for group in analysis["by_type"]))

    def test_reading_and_listening_practice_limits_accept_only_supported_choices(self):
        for skill in ("reading", "listening"):
            for raw in ("0", "10", "20", "30", "60", "-1", "invalid"):
                with self.subTest(skill=skill, value=raw):
                    allowed = ("0", "10", "20", "30", "60") if skill == "reading" else ("0", "10", "20", "30")
                    expected = int(raw) if raw in allowed else 0
                    response = self.client.get(reverse("skill_test", args=[skill, 1011]),
                                               {"mode": "practice", "time_limit_minutes": raw})
                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(response.context["duration_minutes"], expected)

    def test_reading_and_listening_simulation_do_not_use_practice_time_override(self):
        for skill in ("reading", "listening"):
            with self.subTest(skill=skill):
                response = self.client.get(reverse("skill_test", args=[skill, 1011]),
                                           {"mode": "simulation", "time_limit_minutes": "10"})
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.context["duration_minutes"], skills.SKILL_META[skill]["minutes"])
