"""Real Chromium layout checks and a simulated-microphone interview.

Uses a local test account, SQLite and synthetic audio; never production data.
"""
from pathlib import Path

from django.contrib.auth import get_user_model
from django.test import LiveServerTestCase, override_settings
from unittest import skipUnless
from django.utils import timezone
from datetime import timedelta
try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None

from .models import Attempt, SkillAttempt, TipSourceCache
from .test_full_tip_article import URL, TITLE, INTRO, ROWS, ARTICLE
from .tip_article import parse_full_article
from .tip_source import article_id


@skipUnless(sync_playwright is not None and Path("tests/fixtures/vad-microphone.wav").exists(),
            "Requires Playwright and generated test microphone WAV")
@override_settings(APP_PIN="")
class MobileSpeakingBrowserTests(LiveServerTestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username="mobile-regression", password="fixture-only-password")
        self.client.force_login(user)
        for band in (0, 3.5, 6.5, 9):
            Attempt.objects.create(user=user, status=Attempt.MARKED, overall_band=band)
        SkillAttempt.objects.create(user=user, skill="reading", test_id=1011, band=6.5)
        for name in ("listening", "reading", "writing", "speaking", "grammar", "vocabulary"):
            TipSourceCache.objects.create(key="source-v1:index:" + name, payload={"entries": []},
                                          fetched_at=timezone.now(), next_fetch_at=timezone.now()+timedelta(hours=1))
        if self._testMethodName == "test_full_article_expands_without_truncation":
            entry = {"id": article_id(URL), "url": URL, "title": TITLE,
                     "skill": "Speaking", "tags": ["Speaking"]}
            TipSourceCache.objects.filter(key="source-v1:index:speaking").update(payload={"entries": [entry]})
            TipSourceCache.objects.create(key="source-v4:article:" + article_id(URL),
                payload={"url": URL, "title": TITLE, "format": "sanitized-article-v1",
                         **parse_full_article(ARTICLE, URL, TITLE)}, fetched_at=timezone.now())
        if self._testMethodName == "test_writing_navigation_overlays_exam_toolbar":
            from . import questions
            question = questions.get_practice_question("mock1011-task1")
            self.retest_id = Attempt.objects.create(
                user=user, mode=Attempt.PRACTICE, status=Attempt.SUBMITTED,
                test_type=Attempt.ACADEMIC, task_number="1",
                prompt_title=question["title"],
                prompt_text=questions.prompt_for_ai(question),
            ).pk
        # Start Playwright after synchronous Django fixtures have been created.
        # Close its event loop before Django flushes the test database.
        self.pw = sync_playwright().start()
        self.addCleanup(self.pw.stop)
        fixture_name = "vad-microphone-noisy.wav" if self._testMethodName == "test_noisy_audio_vad_auto_advances" else "vad-microphone.wav"
        fixture = Path("tests/fixtures", fixture_name).resolve()
        self.browser = self.pw.chromium.launch(headless=True, args=[
            "--use-fake-device-for-media-stream",
            "--use-fake-ui-for-media-stream",
            "--use-file-for-fake-audio-capture=" + str(fixture),
            "--autoplay-policy=no-user-gesture-required",
        ])
        self.addCleanup(self.browser.close)
        self.context = self.browser.new_context(viewport={"width":390,"height":844}, permissions=["microphone"])
        self.addCleanup(self.context.close)
        self.context.add_cookies([{"name":"sessionid","value":self.client.cookies["sessionid"].value,
                                   "url":self.live_server_url}])
        self.page = self.context.new_page()
        self.errors = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))

    def go(self, path):
        result = self.page.goto(self.live_server_url + path, wait_until="domcontentloaded", timeout=30000)
        self.assertEqual(result.status, 200, path)
        self.assertNotIn("/login/", self.page.url)

    def assert_width(self, path, width):
        self.page.set_viewport_size({"width":width,"height":844})
        self.go(path)
        overflow = self.page.evaluate("""() => ({
            viewport: document.documentElement.clientWidth,
            document: document.documentElement.scrollWidth,
            offenders: [...document.querySelectorAll('body *')].filter(e => {
                const r=e.getBoundingClientRect();
                return r.width && r.right > innerWidth+2 && !e.closest('.table-wrap,.diagram,.band-progress-scroll,.listening-map,[hidden]');
            }).slice(0,8).map(e=>e.tagName+'.'+e.className)
        })""")
        self.assertLessEqual(overflow["document"], overflow["viewport"]+2, str((path,width,overflow)))

    def test_mobile_and_desktop_layouts(self):
        paths = ["/dashboard/", "/dashboard/?progress_skill=reading", "/library/",
                 "/history/", "/training/", "/training/?module=w-mixed", "/training/?module=g-agree", "/training/?module=v-people", "/tips/",
                 "/mock/1011/", "/library/reading/1011/?mode=practice",
                 "/library/listening/1011/?mode=practice", "/library/speaking/1011/?mode=practice&parts=1"]
        for width in (320,390,768,1280):
            for path in paths:
                with self.subTest(width=width,path=path):
                    self.assert_width(path,width)
        self.page.set_viewport_size({"width":390,"height":844})
        self.go("/dashboard/")
        button=self.page.locator("#mobile-nav-toggle")
        self.assertTrue(button.is_visible())
        button.click()
        self.page.locator(".studio-nav-menu summary").filter(has_text="Tips & Tricks").click()
        self.assertTrue(self.page.get_by_role("link",name="Reading tips",exact=True).is_visible())
        self.assertLessEqual(self.page.evaluate("document.documentElement.scrollWidth"),392)
        self.assertEqual(self.errors,[])

    def test_writing_navigation_overlays_exam_toolbar(self):
        # Playwright's visibility check alone does not detect an occluded link.
        # Hit-test the real screen coordinates where the toolbar overlaps it.
        p = self.page
        for path in (f"/result/{self.retest_id}/retest/", "/practice/mock1011-task1/"):
            for width in (1280, 1440):
                with self.subTest(path=path, width=width):
                    p.set_viewport_size({"width": width, "height": 844})
                    self.go(path)
                    p.locator(".studio-nav-menu summary").filter(has_text="Tips & Tricks").click()
                    hit_test = p.evaluate("""() => {
                        const dropdown = document.querySelector('.studio-nav-menu[open] .studio-nav-dropdown');
                        const toolbar = document.querySelector('.exam-tools').getBoundingClientRect();
                        const links = [...dropdown.querySelectorAll('a')];
                        return {
                            covered: links.filter(link => {
                                const r = link.getBoundingClientRect();
                                return !link.contains(document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2));
                            }).map(link => link.textContent.trim()),
                            overlaps: links.some(link => {
                                const r = link.getBoundingClientRect();
                                return r.left < toolbar.right && r.right > toolbar.left &&
                                    r.top < toolbar.bottom && r.bottom > toolbar.top;
                            })
                        };
                    }""")
                    self.assertEqual(hit_test["covered"], [], str(hit_test))
                    if width == 1280:
                        self.assertTrue(hit_test["overlaps"], "Regression test must exercise an actual overlap")
                    self.assertTrue(p.get_by_role("link", name="Writing tips", exact=True).is_visible())
        self.assertEqual(self.errors, [])

    def test_real_audio_vad_auto_advances(self):
        self.exercise_audio_auto_advance()

    def test_noisy_audio_vad_auto_advances(self):
        self.exercise_audio_auto_advance()

    def exercise_audio_auto_advance(self):
        self.go("/library/speaking/1011/?mode=practice&parts=1&fresh=1")
        p=self.page
        p.wait_for_function("window.IELTSSpeakingVAD && document.querySelector('#speaking-hands-free').disabled === false")
        p.locator("#speaking-hands-free").check()
        # The runner has no installed examiner voice. Read the displayed prompt
        # while testing actual audio capture and VAD, independently of speech-to-text.
        if p.locator("#speaking-read-prompts").is_checked():
            p.locator("#speaking-read-prompts").uncheck()
        if p.locator("#speaking-transcribe").is_checked():
            p.locator("#speaking-transcribe").uncheck()
        p.locator("#speaking-mic-test").click()
        p.wait_for_function("document.querySelector('#speaking-mic-status').textContent.includes('speech detection passed')",timeout=20000)
        p.locator("#speaking-begin").click()
        p.wait_for_function("document.querySelector('#speaking-phase-label').textContent === 'Your turn'",timeout=20000)
        first=p.locator("#speaking-question").inner_text()
        p.wait_for_function("['Speaking','Pause'].includes(document.querySelector('#speaking-vad-state').textContent)",timeout=20000)
        p.wait_for_function("(first) => document.querySelector('#speaking-question').innerText !== first",arg=first,timeout=40000)
        p.wait_for_function("document.querySelector('#speaking-phase-label').textContent === 'Your turn'",timeout=15000)
        draft=p.evaluate("""() => {
          const config=JSON.parse(document.getElementById('speaking-config').textContent);
          return JSON.parse(localStorage.getItem(config.sessionKey));
        }""")
        self.assertGreaterEqual(len(draft["completed"]),1)
        self.assertTrue(any(clip["size"]>0 for clip in draft["clipMeta"].values()))
        self.assertEqual(draft["current"],1)
        self.assertLessEqual(p.evaluate("document.documentElement.scrollWidth"),392)
        self.assertEqual(self.errors,[])


    def test_full_article_expands_without_truncation(self):
        self.page.route("https://ieltsonlinetests.com/**", lambda route: route.abort())
        self.go("/tips/?skill=Speaking")
        p = self.page
        article = p.locator("details#" + article_id(URL))
        self.assertFalse(article.locator("[data-source-body]").is_visible())
        article.locator("summary").click()
        p.wait_for_function("(id) => document.getElementById(id).dataset.loaded === 'true'", arg=article_id(URL))
        content = article.locator("[data-source-body]")
        self.assertEqual(content.locator("strong").inner_text(), INTRO)
        self.assertEqual(content.locator("tbody tr").count(), 8)
        for index, row in enumerate(ROWS):
            self.assertEqual(content.locator("tbody tr").nth(index).locator("td").all_text_contents(), row)
        self.assertEqual(content.locator("img").get_attribute("src"),
                         "https://ieltsonlinetests.com/sites/default/files/lesson.jpg")
        self.assertEqual(content.locator("figcaption").inner_text(), "Original caption")
        self.assertEqual(content.locator(".tip-source-table-wrap").count(), 1)
        self.assertEqual(article.locator("[data-source-status]").inner_text(), "")
        self.assertLessEqual(p.evaluate("document.documentElement.scrollWidth"), 392)
        self.assertEqual(self.errors, [])


    def test_training_studio_learning_flow(self):
        self.go("/training/")
        p = self.page
        self.assertEqual(p.locator("[data-skill-card]").count(), 6)
        self.assertEqual(p.locator("[data-lesson]").count(), 83)
        p.locator("#th-search").fill("Paraphrase the question")
        self.assertTrue(p.locator('[data-lesson="w-t1-paraphrase"]').is_visible())
        self.assertFalse(p.locator('[data-lesson="s-part1"]').is_visible())
        p.locator('[data-lesson="w-t1-paraphrase"] [data-lesson-link]').click()
        p.wait_for_selector("#th-open-drill textarea")
        p.locator("#th-open-drill textarea").fill("The graph compares household broadband access.")
        p.locator('[data-workout="2"]').click()
        p.wait_for_selector("#th-open-drill textarea")
        self.assertEqual(p.locator("#th-open-drill textarea").input_value(), "")
        p.locator("#th-open-drill textarea").fill("The table compares water use by sector.")
        for checkbox in p.locator(".th-workout-review input[type=checkbox]").all():
            checkbox.check()
        p.get_by_role("button", name="Mark workout complete").click()
        self.assertEqual(p.locator('[data-workout="2"]').get_attribute("data-done"), "true")
        p.locator('[data-workout="1"]').click()
        p.wait_for_selector("#th-open-drill textarea")
        self.assertEqual(p.locator("#th-open-drill textarea").input_value(), "The graph compares household broadband access.")
        self.go("/training/?module=g-agree")
        quiz = p.locator("#th-starter-quiz")
        p.wait_for_selector("#th-starter-quiz .th-choice")
        self.assertEqual(quiz.locator(".th-item:visible").count(), 1)
        for i in range(5):
            quiz.locator(".th-item:visible input[type=radio]").first.check()
            quiz.locator(".th-item:visible").get_by_role("button", name="Check answer").click()
            if i < 4:
                quiz.get_by_role("button", name="Next →").click()
        self.assertIn("Practice result:", quiz.locator(".th-quiz-complete").inner_text())
        self.go("/training/?skill=Writing&view=lessons")
        p.locator("#th-status-filter").select_option("started")
        self.assertEqual(p.locator("[data-lesson]:visible").count(), 1)
        self.assertEqual(p.locator("[data-lesson]:visible").get_attribute("data-lesson"), "w-t1-paraphrase")
        self.go("/training/")
        self.assertGreaterEqual(p.locator("#th-recent a").count(), 2)
        for width in (320, 390, 1280):
            for path in ("/training/", "/training/?skill=Writing&view=lessons",
                         "/training/?module=w-t1-features&exercise=2",
                         "/training/?module=s-part2&exercise=3",
                         "/training/?module=g-agree"):
                self.assert_width(path, width)
        self.assertEqual(self.errors, [])


    def test_writing_workshop_individual_practice(self):
        self.go("/training/?skill=Writing")
        p=self.page
        self.assertIn("/training/writing/",p.url)
        self.assertEqual(p.locator("[data-skill-card]").count(),11)
        p.locator('[data-skill-card="a-introduction"] a').click()
        self.assertEqual(p.locator("[data-exercise]").count(),97)
        p.locator("#ww-kind").select_option("line")
        self.assertEqual(p.locator("[data-exercise]:visible").count(),20)
        p.locator("#ww-search").fill("Library visits")
        self.assertEqual(p.locator("[data-exercise]:visible").count(),1)
        p.locator('[data-exercise="b1011"]').click()
        p.wait_for_selector("#ww-answer")
        self.assertEqual(p.locator("#ww-clock").inner_text(),"06:00")
        p.locator("#ww-answer").fill("The graph shows annual visits.")
        p.wait_for_function("document.querySelector('#ww-clock').textContent !== '06:00'")
        self.assertEqual(p.locator("#ww-words").inner_text(),"5 words")
        p.route("**/training/writing/review/",lambda route: route.fulfill(status=200,json={"review":{
            "summary":"Include the time period and the groups.","checks":[{"criterion":"Correct visual and measurement","status":"partly","reason":"Name the line graph."}],
            "corrections":[{"original":"annual visits","replacement":"annual visits to public libraries","reason":"Specify the measure."}],
            "improved_answer":"The line graph presents annual library visits in three districts from 2004 to 2024.","next_step":"Keep the time period."}}))
        p.locator("#ww-feedback").click()
        p.wait_for_selector("#ww-ai")
        self.assertEqual(p.locator("#ww-ai-annotated mark").inner_text(),"annual visits")
        self.assertTrue(p.locator("#ww-model").is_visible())
        for checkbox in p.locator("[data-review-check]").all():
            checkbox.check()
        p.locator("#ww-complete").click()
        self.assertIn("Reviewed and saved",p.locator("#ww-review-status").inner_text())
        p.locator(".ww-bottom-nav a.button").click()
        p.wait_for_selector("#ww-answer")
        self.assertEqual(p.locator("#ww-answer").input_value(),"")
        self.go("/training/writing/?skill=a-introduction&exercise=b1011")
        self.assertEqual(p.locator("#ww-answer").input_value(),"The graph shows annual visits.")
        self.assertTrue(p.locator("#ww-model").is_visible())
        self.assertTrue(p.locator("#ww-ai").is_visible())
        self.go("/training/writing/?skill=a-introduction")
        p.locator("#ww-status").select_option("done")
        self.assertEqual(p.locator("[data-exercise]:visible").count(),1)
        for width in (320,390,1280):
            for path in ("/training/writing/","/training/writing/?task=2",
                         "/training/writing/?skill=a-overview",
                         "/training/writing/?skill=a-details&exercise=b1011",
                         "/training/writing/?skill=e-introduction&exercise=e01",
                         "/training/writing/?skill=a-map&exercise=b1022"):
                self.assert_width(path,width)
        self.assertEqual(self.errors,[])


    def test_listening_workshop_clip_review_and_dictation(self):
        # Headless Chromium may have no OS voices. Simulate speech events,
        # including playback completion and the exact utterances sent to TTS.
        self.page.add_init_script("""
          window.__utterances=[];
          let generation=0;
          Object.defineProperty(window,'speechSynthesis',{configurable:true,value:{
            paused:false,getVoices:()=>[],addEventListener:()=>{},
            cancel(){generation++;},resume(){this.paused=false;},pause(){this.paused=true;},
            speak(u){const g=generation;window.__utterances.push({text:u.text,rate:u.rate});
              setTimeout(()=>{if(g!==generation)return;if(u.onstart)u.onstart();setTimeout(()=>{if(g===generation&&u.onend)u.onend();},30);},20);}
          }});
        """)
        self.go("/training/?skill=Listening")
        p=self.page
        self.assertIn("/training/listening/",p.url)
        self.assertEqual(p.locator("[data-lw-skill]").count(),21)
        p.locator('[data-lw-skill="numbers"] a').click()
        self.assertEqual(p.locator("[data-lw-exercise]").count(),340)
        self.assertEqual(p.locator("[data-lw-exercise]:visible").count(),30)
        p.locator("#lw-search").fill("Correct the quantity")
        self.assertEqual(p.locator("[data-lw-exercise]:visible").count(),20)
        p.locator('[data-lw-exercise="x01"]').click()
        p.locator("#lw-once").check()
        p.locator("#lw-play").click()
        p.wait_for_function("document.getElementById('lw-audio-status').textContent==='Playback complete.'")
        self.assertEqual(p.locator("#lw-play-count").inner_text(),"1 play")
        self.assertTrue(p.locator("#lw-play").is_disabled())
        self.assertEqual(p.evaluate("window.__utterances[0].rate"),1)
        p.locator("#lw-answer").fill("14")
        p.locator("#lw-check").click()
        p.wait_for_selector("#lw-result")
        self.assertIn("40",p.locator("#lw-result-answer").inner_text())
        self.assertIn("Make that 40 tickets",p.locator('[data-evidence="true"]').inner_text())
        p.locator("#lw-evidence").click()
        p.wait_for_function("document.getElementById('lw-audio-status').textContent==='Playback complete.'")
        self.assertIn("Make that 40 tickets",p.evaluate("window.__utterances.at(-1).text"))
        p.locator("#lw-retry").click()
        p.locator("#lw-answer").fill("40")
        p.locator("#lw-check").click()
        p.wait_for_selector("#lw-result")
        self.assertEqual(p.locator("#lw-result-title").inner_text(),"Correct")
        self.go("/training/listening/?skill=numbers")
        p.locator("#lw-status-filter").select_option("done")
        self.assertEqual(p.locator("[data-lw-exercise]:visible").count(),1)
        self.go("/training/listening/?skill=numbers&exercise=x01")
        self.assertEqual(p.locator("#lw-answer").input_value(),"40")
        self.assertTrue(p.locator("#lw-result").is_visible())
        self.go("/training/listening/?skill=dictation&exercise=x01")
        p.locator("#lw-answer").fill("the library closes nine thirteen")
        p.locator("#lw-check").click()
        p.wait_for_selector("#lw-diff")
        self.assertEqual(p.locator('[data-status="missed"]').count(),1)
        self.assertEqual(p.locator('[data-status="changed"]').count(),1)
        self.assertIn("4 of 6 words correct",p.locator("#lw-explanation").inner_text())
        for width in (320,390,1280):
            for path in ("/training/listening/","/training/listening/?skill=notes",
                         "/training/listening/?skill=maps&exercise=b1011-p2-q4",
                         "/training/listening/?skill=tables&exercise=x01",
                         "/training/listening/?skill=choose-two&exercise=x01",
                         "/training/listening/?skill=shadow&exercise=x01"):
                self.assert_width(path,width)
        self.assertEqual(self.errors,[])


    def test_reading_workshop_evidence_review(self):
        self.go("/training/?skill=Reading")
        p=self.page
        self.assertIn("/training/reading/",p.url)
        self.assertEqual(p.locator("[data-rw-skill]").count(),19)
        p.locator('[data-rw-skill="scan"] a').click()
        self.assertEqual(p.locator("[data-rw-exercise]").count(),720)
        self.assertEqual(p.locator("[data-rw-exercise]:visible").count(),30)
        p.locator("#rw-part").select_option("1")
        p.locator("#rw-search").fill("Practice Book 01 · Test 1")
        self.assertEqual(p.locator("[data-rw-exercise]:visible").count(),3)
        p.locator('[data-rw-exercise="b1011-p1-q8"]').click()
        self.assertEqual(p.locator("[data-paragraph]").count(),8)
        self.assertEqual(p.locator('[data-evidence="true"]').count(),0)
        p.locator("#rw-find").fill("participants")
        self.assertGreater(p.locator(".rw-text mark").count(),0)
        p.locator("#rw-find").fill("")
        self.assertEqual(p.locator(".rw-text mark").count(),0)
        p.locator("#rw-timer").click()
        p.wait_for_function("document.querySelector('#rw-clock').textContent !== '03:00'")
        p.locator('[data-mark="1"]').click()
        p.locator('input[name="answer"][value="B"]').check()
        p.locator("#rw-check").click()
        p.wait_for_selector("#rw-result")
        self.assertEqual(p.locator("#rw-result-title").inner_text(),"Review your answer")
        self.assertIn("Paragraph C",p.locator("#rw-evidence-summary").inner_text())
        self.assertEqual(p.locator('[data-paragraph="2"]').get_attribute("data-evidence"),"true")
        self.assertIn("differs",p.locator("#rw-evidence-feedback").inner_text())
        p.locator("#rw-retry").click()
        p.locator('[data-mark="2"]').click()
        p.locator('input[name="answer"][value="C"]').check()
        p.locator("#rw-check").click()
        p.wait_for_selector("#rw-result")
        self.assertEqual(p.locator("#rw-result-title").inner_text(),"Correct")
        self.assertIn("matches",p.locator("#rw-evidence-feedback").inner_text())
        self.go("/training/reading/?skill=scan")
        p.locator("#rw-status-filter").select_option("done")
        self.assertEqual(p.locator("[data-rw-exercise]:visible").count(),1)
        self.go("/training/reading/?skill=scan&exercise=b1011-p1-q8")
        self.assertTrue(p.locator('input[name="answer"][value="C"]').is_checked())
        self.assertTrue(p.locator("#rw-result").is_visible())
        self.go("/training/reading/?skill=ynng&exercise=x01")
        p.locator('input[name="answer"][value="NOT GIVEN"]').check()
        p.locator("#rw-check").click()
        p.wait_for_selector("#rw-result")
        self.assertIn("No evidence paragraph is invented",p.locator("#rw-evidence-summary").inner_text())
        self.assertEqual(p.locator('[data-evidence="true"]').count(),0)
        self.go("/training/reading/?skill=summary&exercise=x01")
        p.locator("#rw-answer").fill("access code")
        p.locator("#rw-check").click()
        p.wait_for_selector("#rw-result")
        self.assertEqual(p.locator("#rw-result-title").inner_text(),"Correct")
        for width in (320,390,1280):
            for path in ("/training/reading/","/training/reading/?skill=headings",
                         "/training/reading/?skill=scan&exercise=b1011-p1-q8",
                         "/training/reading/?skill=diagram&exercise=d01",
                         "/training/reading/?skill=table&exercise=x01",
                         "/training/reading/?skill=flow&exercise=f01"):
                self.assert_width(path,width)
        self.assertEqual(self.errors,[])


    def test_speaking_workshop_record_review_and_resume(self):
        self.go("/training/?skill=Speaking")
        p=self.page
        self.assertIn("/training/speaking/",p.url)
        self.assertEqual(p.locator("[data-sw-skill]").count(),18)
        p.locator('[data-sw-skill="p1-past"] a').click()
        self.assertEqual(p.locator("[data-sw-exercise]").count(),8)
        p.locator("#sw-search").fill("yesterday evening")
        self.assertEqual(p.locator("[data-sw-exercise]:visible").count(),1)
        p.locator('[data-sw-exercise="x01"]').click()
        p.locator("#sw-record").click()
        p.wait_for_function("document.querySelector('#sw-clock').dataset.active === 'true'")
        p.wait_for_timeout(700)
        p.locator("#sw-finish").click()
        p.wait_for_selector("#sw-playback")
        p.wait_for_function("document.querySelector('#sw-record-status').textContent.includes('Recording saved')")
        self.assertTrue(p.locator("#sw-audio").get_attribute("src").startswith("blob:"))
        self.assertIn("Saved on this device",p.locator("#sw-clip-info").inner_text())
        p.locator("#sw-answer").fill("Yesterday evening I go for a walk.")
        p.route("**/training/speaking/review/",lambda route: route.fulfill(status=200,json={"review":{
            "summary":"Use a past-tense verb.","checks":[{"criterion":"Uses the target technique appropriately","status":"partly","reason":"Change go to went."}],
            "corrections":[{"original":"I go","replacement":"I went","reason":"Finished time."}],
            "improved_answer":"Yesterday evening I went for a walk.","next_step":"Repeat the sentence."}}))
        p.locator("#sw-feedback").click()
        p.wait_for_selector("#sw-ai")
        self.assertIn("I went",p.locator("#sw-ai-corrections").inner_text())
        for checkbox in p.locator("[data-sw-check]").all():
            checkbox.check()
        p.locator("#sw-complete").click()
        self.assertIn("Reviewed and saved",p.locator("#sw-review-status").inner_text())
        self.go("/training/speaking/?skill=p1-past")
        p.locator("#sw-status-filter").select_option("done")
        self.assertEqual(p.locator("[data-sw-exercise]:visible").count(),1)
        self.go("/training/speaking/?skill=p1-past&exercise=x01")
        p.wait_for_selector("#sw-playback")
        self.assertEqual(p.locator("#sw-answer").input_value(),"Yesterday evening I go for a walk.")
        self.assertTrue(p.locator("#sw-ai").is_visible())
        self.assertTrue(p.locator("#sw-history").is_visible())
        self.go("/training/speaking/?skill=p1-past&exercise=x02")
        p.wait_for_function("document.querySelector('#sw-record').disabled === false")
        self.assertEqual(p.locator("#sw-answer").input_value(),"")
        self.assertFalse(p.locator("#sw-playback").is_visible())
        self.go("/training/speaking/?skill=p2-long-turn&exercise=x01")
        p.locator("#sw-prep").click()
        p.wait_for_function("document.querySelector('#sw-prep-clock').textContent !== '60s'")
        p.locator("#sw-notes").fill("classmate; library; maths; confidence")
        self.go("/training/speaking/?skill=p2-long-turn&exercise=x01")
        self.assertEqual(p.locator("#sw-notes").input_value(),"classmate; library; maths; confidence")
        for width in (320,390,1280):
            for path in ("/training/speaking/","/training/speaking/?part=2",
                         "/training/speaking/?part=3","/training/speaking/?part=0",
                         "/training/speaking/?skill=topic-3","/training/speaking/?skill=p2-long-turn&exercise=x01",
                         "/training/speaking/?skill=pron-final-sounds&exercise=x01"):
                self.assert_width(path,width)
        self.assertEqual(self.errors,[])
