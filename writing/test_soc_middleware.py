"""Tests for the SOC log-shipping middleware.

Run with:  python manage.py test writing.test_soc_middleware
"""

from unittest import mock

from django.http import HttpResponse
from django.test import RequestFactory, SimpleTestCase, override_settings

from writing import soc_middleware
from writing.soc_middleware import SocLogMiddleware, _client_ip


def ok_response(request):
    return HttpResponse("ok")


@override_settings(SOC_INGEST_URL="https://soc.example/ingest", SOC_TOKEN="t")
class SocLogMiddlewareTests(SimpleTestCase):
    def setUp(self):
        self.factory = RequestFactory()
        # Drain anything left in the queue between tests.
        while not soc_middleware._log_queue.empty():
            soc_middleware._log_queue.get_nowait()

    def test_disabled_without_env(self):
        with override_settings(SOC_INGEST_URL="", SOC_TOKEN=""):
            mw = SocLogMiddleware(ok_response)
            self.assertFalse(mw.enabled)

    def test_request_is_queued_with_real_ip(self):
        mw = SocLogMiddleware(ok_response)
        request = self.factory.get(
            "/.env",
            HTTP_X_FORWARDED_FOR="203.0.113.9, 10.0.0.1",
            HTTP_USER_AGENT="sqlmap/1.8",
        )
        with mock.patch.object(soc_middleware, "_ensure_worker"):
            response = mw(request)
        self.assertEqual(response.status_code, 200)
        payload = soc_middleware._log_queue.get_nowait()
        self.assertEqual(payload["ip"], "203.0.113.9")
        self.assertEqual(payload["path"], "/.env")
        self.assertEqual(payload["status"], 200)
        self.assertEqual(payload["user_agent"], "sqlmap/1.8")

    def test_cloudflare_ip_wins(self):
        request = self.factory.get(
            "/",
            HTTP_CF_CONNECTING_IP="198.51.100.7",
            HTTP_X_FORWARDED_FOR="203.0.113.9",
        )
        self.assertEqual(_client_ip(request), "198.51.100.7")

    def test_successful_static_file_is_skipped(self):
        mw = SocLogMiddleware(ok_response)
        request = self.factory.get("/static/writing/app.css")
        with mock.patch.object(soc_middleware, "_ensure_worker"):
            mw(request)
        self.assertTrue(soc_middleware._log_queue.empty())

    def test_soc_failure_never_breaks_the_page(self):
        # _send swallows connection errors; the page still returns 200.
        with mock.patch(
            "urllib.request.urlopen", side_effect=OSError("soc down")
        ):
            soc_middleware._send({"ip": "203.0.113.9"})  # must not raise
