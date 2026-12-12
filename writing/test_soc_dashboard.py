"""Tests for the owner-only SOC dashboard page.

Run with:  python manage.py test writing.test_soc_dashboard
"""

import json
from unittest import mock

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

HEALTH = {
    "status": "ok",
    "model": "qwen2.5:1.5b",
    "abuseipdb_configured": True,
    "alert_channels": [],
    "incidents_total": 1,
}
INCIDENTS = {
    "incidents": [
        {
            "id": 1,
            "received_at": "2026-12-12T05:03:28+00:00",
            "ip": "185.220.101.4",
            "method": "GET",
            "path": "/.env",
            "status": 404,
            "user_agent": "sqlmap/1.8",
            "matched_rules": ["status:404", "sensitive_path:/.env"],
            "abuse_score": 100,
            "country": "DE",
            "isp": "Example ISP",
            "attack_type": "Sensitive file probing",
            "mitre_id": "T1083",
            "mitre_name": "File and Directory Discovery",
            "severity": "High",
            "confidence": 0.9,
            "triage_source": "llm",
            "summary": "Probe for env file.",
            "occurrences": 1,
        }
    ]
}


def fake_fetch(path):
    return HEALTH if path == "/health" else INCIDENTS


@override_settings(
    SOC_INGEST_URL="https://soc.example/ingest",
    SOC_TOKEN="test-token-not-real",
    SOC_DASHBOARD_USERS="",
    # Plain storage in tests: no collectstatic manifest locally.
    STORAGES={
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {
            "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"
        },
    },
)
class SocDashboardTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user_model = get_user_model()
        # First registered account = owner of this personal app.
        cls.owner = user_model.objects.create_user(
            username="owner", password="pw-owner-123"
        )
        cls.other = user_model.objects.create_user(
            username="student", password="pw-student-123"
        )

    def test_login_required(self):
        response = self.client.get(reverse("soc_dashboard"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login/", response.url)

    def test_owner_sees_incidents(self):
        self.client.force_login(self.owner)
        with mock.patch(
            "writing.soc_dashboard._fetch", side_effect=fake_fetch
        ):
            response = self.client.get(reverse("soc_dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "T1083")
        self.assertContains(response, "/.env")
        self.assertContains(response, "100/100")
        # The SOC token must never be rendered into the page.
        self.assertNotContains(response, "test-token-not-real")

    def test_other_user_is_forbidden(self):
        self.client.force_login(self.other)
        response = self.client.get(reverse("soc_dashboard"))
        self.assertEqual(response.status_code, 403)

    def test_soc_unreachable_shows_friendly_error(self):
        self.client.force_login(self.owner)
        with mock.patch(
            "writing.soc_dashboard._fetch", side_effect=OSError("paused")
        ):
            response = self.client.get(reverse("soc_dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Could not reach the SOC server")

    def test_fetch_uses_bearer_token_and_base_url(self):
        from writing import soc_dashboard

        captured = {}

        class FakeResponse:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def read(self):
                return json.dumps(HEALTH).encode()

        def fake_urlopen(request, timeout):
            captured["url"] = request.full_url
            captured["auth"] = request.headers.get("Authorization")
            return FakeResponse()

        with mock.patch("urllib.request.urlopen", fake_urlopen):
            soc_dashboard._fetch("/health")
        self.assertEqual(captured["url"], "https://soc.example/health")
        self.assertEqual(captured["auth"], "Bearer test-token-not-real")
