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
