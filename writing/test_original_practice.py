"""Release gates: complete content, access boundaries and real saved workflows."""
from collections import Counter
from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse
from . import original_bank, questions, skills
from .diagrams import render_diagram
from .models import Attempt, FullTest, OriginalPracticeTest, SkillAttempt


@override_settings(APP_PIN='', ALLOWED_HOSTS=['testserver', 'localhost'])
class OriginalPracticeTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user('original-learner', password='long-test-password')
        cls.other = get_user_model().objects.create_user('other-learner', password='other-test-password')

    def setUp(self):
        cache.clear()
        self.client.force_login(self.user)

    def test_all_eighty_tests_persisted_and_reproducible(self):
        rows = list(OriginalPracticeTest.objects.all())
        self.assertEqual(len(rows), 80)
        self.assertEqual(Counter(row.book_number for row in rows), {n: 4 for n in range(1, 21)})
        passage_texts, prompts, scripts = set(), set(), set()
        for row in rows:
            with self.subTest(test=row.test_id):
                payload = row.payload
                original_bank.validate_payload(payload)
                self.assertEqual(row.content_hash, original_bank.content_hash(payload))
                self.assertEqual(payload, original_bank.build_test(row.book_number, row.test_number))
                self.assertEqual(row.test_id, 1000 + row.book_number * 10 + row.test_number)
                for passage in payload['reading']['passages']:
                    text = ' '.join(passage['paragraphs'])
                    self.assertGreaterEqual(len(text.split()), 500)
                    self.assertNotIn(text, passage_texts)
                    passage_texts.add(text)
                for part in payload['listening']['parts']:
                    script = ' '.join(line['text'] for line in part['script'])
                    self.assertGreaterEqual(len(script.split()), 300)
                    self.assertNotIn(script, scripts)
                    scripts.add(script)
                for index in (0, 2):
                    self.assertGreaterEqual(len({line['speaker'] for line in payload['listening']['parts'][index]['script']}), 2)
                prompt = payload['writing']['task2']['prompt']
                self.assertNotIn(prompt, prompts)
                prompts.add(prompt)
                self.assertTrue(render_diagram(payload['writing']['task1']['diagram']))
                ai_prompt = questions.prompt_for_ai(payload['writing']['task1'])
                self.assertIn('Diagram data (exact values', ai_prompt)
                if payload['writing']['task1']['diagram']['kind'] == 'maps':
                    self.assertIn('Reference facts:', ai_prompt)
        self.assertEqual(len(passage_texts), 240)
        self.assertEqual(len(scripts), 320)
        self.assertEqual(len(prompts), 80)

    def test_all_answer_keys_score_and_blanks_fail(self):
        for row in OriginalPracticeTest.objects.all():
            for skill in ('reading', 'listening'):
                test = row.payload[skill]
                flat = skills.flat_questions(skill, test)
                answers = {str(q['number']): str(q['answer']).split('/')[0] for q in flat}
                raw, total, _, _ = skills.mark_answers(skill, test, None, answers)
                self.assertEqual((raw, total), (40, 40), (row.test_id, skill))
                self.assertEqual(skills.mark_answers(skill, test, None, {})[0], 0)

    def test_book_selection_and_all_skills_open_without_uploads(self):
        for book in range(1, 21):
            response = self.client.get(reverse('library'), {'book': book})
            self.assertEqual(response.status_code, 200)
            self.assertContains(response, f'Practice Book {book:02d}')
            self.assertNotContains(response, 'type="file"')
            self.assertNotContains(response, 'Cambridge')
            self.assertEqual(len(response.context['collections']), 4)
        self.assertContains(self.client.get(reverse('books')), 'Choose a book')
        for test_id in original_bank.TEST_IDS:
            for skill in ('reading', 'listening', 'speaking'):
                url = reverse('speaking_test', args=[test_id]) if skill == 'speaking' else reverse('skill_test', args=[skill, test_id])
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200, (test_id, skill))
                self.assertNotContains(response, 'type="file"')
                if skill in ('reading', 'listening'):
                    for section in response.context['sections']:
                        for question in section['questions']:
                            if question.get('select_options'):
                                values = [option['value'] for option in question['select_options']]
                                self.assertIn(question['answer'], values, (test_id, question['number']))
            response = self.client.get(reverse('exam_mock', args=[test_id]))
            self.assertEqual(response.status_code, 200)
            self.assertNotContains(response, 'type="file"')

    def test_pages_and_results_require_login_and_ownership(self):
        attempt = SkillAttempt.objects.create(user=self.other, skill='reading', test_id=1011)
        self.assertEqual(self.client.get(reverse('skill_result', args=[attempt.pk])).status_code, 404)
        self.client.logout()
        for url in (reverse('library'), reverse('books'), reverse('skill_test', args=['reading', 1011]), reverse('exam_mock', args=[1011]), reverse('speaking_test', args=[1011])):
            self.assertEqual(self.client.get(url).status_code, 302)

    def test_simulation_hides_answer_keys_and_practice_reveals_them(self):
        response = self.client.get(reverse('skill_test', args=['reading', 1011]), {'mode': 'simulation'})
        self.assertEqual(response.context['practice_answers_json'], '{}')
        self.assertNotContains(response, 'Check answer')
        response = self.client.get(reverse('skill_test', args=['listening', 1011]), {'mode': 'practice'})
        self.assertContains(response, 'Read the transcript')
        self.assertContains(response, 'voice-one')
        self.assertContains(response, 'voice-two')
        self.assertContains(response, '<svg')
        response = self.client.get(reverse('skill_test', args=['listening', 1011]), {'mode': 'simulation'})
        self.assertNotContains(response, 'Read the transcript')

    def test_selected_part_numbers_and_saved_score(self):
        test = skills.get_test('listening', 1011)
        flat = skills.flat_questions('listening', test, [2])
        self.assertEqual([q['number'] for q in flat], list(range(11, 21)))
        response = self.client.post(reverse('skill_test', args=['listening', 1011]), {'parts': '2', 'mode': 'practice', **{f"q_{q['number']}": q['answer'].split('/')[0] for q in flat}})
        self.assertEqual(response.status_code, 302)
        attempt = SkillAttempt.objects.get(user=self.user)
        self.assertEqual((attempt.score_raw, attempt.score_total), (10, 10))
        self.assertEqual(attempt.parts, [2])
        self.assertContains(self.client.get(response.url), '10/10')

    def test_spelled_numbers_and_time_variants_are_accepted(self):
        test = skills.get_test('listening', 1011)
        self.assertEqual(skills.mark_answers('listening', test, [1], {'6': 'eight', '10': 'three'})[0], 2)
        self.assertEqual(skills.mark_answers('listening', test, [1], {'6': 'the eight'})[0], 0)
        afternoon = skills.get_test('listening', 1021)
        for answer in ('14:00', '2:00 pm', '2.00pm'):
            self.assertEqual(skills.mark_answers('listening', afternoon, [1], {'4': answer})[0], 1)

    @patch('writing.views._run_marking', return_value=False)
    @patch('writing.skills.evaluate_speaking', return_value={'overall_band': None, 'criteria': {}})
    def test_full_original_test_persists_all_four_skills(self, _speaking, _writing):
        response = self.client.post(reverse('full_test_start', args=[1011]))
        full = FullTest.objects.get(user=self.user)
        self.assertIn('/library/listening/1011/', response.url)
        for skill in ('listening', 'reading'):
            flat = skills.flat_questions(skill, skills.get_test(skill, 1011))
            response = self.client.post(reverse('skill_test', args=[skill, 1011]), {'full': full.pk, 'parts': '1', **{f"q_{q['number']}": q['answer'].split('/')[0] for q in flat}})
            full.refresh_from_db()
            self.assertEqual(getattr(full, skill).score_raw, 40)
            self.assertEqual(getattr(full, skill).mode, 'simulation')
        self.assertIn('/mock/1011/', response.url)
        response = self.client.post(reverse('exam_mock', args=[1011]), {'full': full.pk, 'essay_task1': 'My chart report.', 'essay_task2': 'My essay.'})
        full.refresh_from_db()
        self.assertIn('Diagram data (exact values', full.writing.prompt_text)
        self.assertIn('/library/speaking/1011/', response.url)
        response = self.client.post(reverse('speaking_test', args=[1011]), {'full': full.pk, 'mode': 'simulation', 'part2_answer': 'My spoken answer.'})
        full.refresh_from_db()
        self.assertIsNotNone(full.speaking_id)
        self.assertIsNone(full.overall_band)
        self.assertContains(self.client.get(response.url), 'All four skills have been submitted')
        self.assertContains(self.client.get(response.url), 'Practice Book 01')

    def test_different_test_cannot_be_attached_to_full_test(self):
        full = FullTest.objects.create(user=self.user, test_id=1011)
        response = self.client.post(reverse('skill_test', args=['reading', 1021]), {'full': full.pk})
        self.assertEqual(response.status_code, 404)
        self.assertFalse(SkillAttempt.objects.filter(user=self.user).exists())
        response = self.client.post(reverse('exam_mock', args=[1021]), {'full': full.pk, 'essay_task1': 'Wrong test.'})
        self.assertEqual(response.status_code, 404)
        self.assertFalse(Attempt.objects.filter(user=self.user).exists())

    def test_single_writing_task_uses_persisted_data(self):
        response = self.client.get(reverse('exam_practice', args=['mock1011-task1']))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '<svg')
        response = self.client.get(reverse('practice_list'), {'book': 20})
        self.assertEqual(sum(len(group[1]) for group in response.context['groups']), 8)
