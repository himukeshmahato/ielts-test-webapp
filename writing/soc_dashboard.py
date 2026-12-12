"""SOC dashboard page: view security incidents inside this app.

The incidents live on the SOC server (FastAPI + Ollama on my Instabox
machine), which this app already ships request logs to. This page
fetches them server-side with the SOC_TOKEN, so the token never reaches
the browser, and renders them next to my IELTS dashboard.

Access is owner-only. Incident data (attacker IPs, probed paths) is
not something every registered user should see, so the page allows:
staff/superusers, the first account ever registered (me, the owner of
this personal app), or usernames/emails listed in the
SOC_DASHBOARD_USERS environment variable.
"""

import json
import urllib.request
from collections import Counter

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import render


def _can_view(user):
    if user.is_staff or user.is_superuser:
        return True
    allowed = {
        name.strip().lower()
        for name in getattr(settings, "SOC_DASHBOARD_USERS", "").split(",")
        if name.strip()
    }
    if user.username.lower() in allowed or (user.email or "").lower() in allowed:
        return True
    # Personal app: the first registered account is the owner.
    first = get_user_model().objects.order_by("pk").first()
    return bool(first and first.pk == user.pk)


def _soc_base_url():
    """SOC server root, derived from the ingest URL we already ship to."""
    url = getattr(settings, "SOC_INGEST_URL", "").rstrip("/")
    if url.endswith("/ingest"):
        url = url[: -len("/ingest")]
    return url


def _fetch(path):
    """GET one SOC endpoint with the bearer token. Raises on failure."""
    request = urllib.request.Request(
        _soc_base_url() + path,
        headers={"Authorization": f"Bearer {settings.SOC_TOKEN}"},
    )
    # 12s: the Instabox machine may need a moment to wake from idle
    # auto-pause. This is a page I open deliberately, so waiting a few
    # seconds beats showing a false "down" message.
    with urllib.request.urlopen(request, timeout=12) as response:
        return json.loads(response.read().decode("utf-8"))


@login_required
def soc_dashboard(request):
    if not _can_view(request.user):
        return HttpResponseForbidden(
            "The SOC dashboard is only available to the site owner."
        )

    context = {"health": None, "incidents": [], "error": "", "counts": {}}

    if not (_soc_base_url() and getattr(settings, "SOC_TOKEN", "")):
        context["error"] = (
            "SOC is not configured yet. Set SOC_INGEST_URL and SOC_TOKEN "
            "in the environment to enable this dashboard."
        )
        return render(request, "writing/soc_dashboard.html", context)

    try:
        context["health"] = _fetch("/health")
        data = _fetch("/incidents?limit=50")
        incidents = data.get("incidents", [])
    except Exception:
        # Most likely the Instabox machine is paused (30m idle) or the
        # SOC service is restarting. The website itself is unaffected;
        # log shipping simply drops logs until it is back.
        context["error"] = (
            "Could not reach the SOC server. The Instabox machine may be "
            "paused after idle time — wake it from the Instabox dashboard "
            "and refresh this page."
        )
        return render(request, "writing/soc_dashboard.html", context)

    for incident in incidents:
        # "2026-12-12T05:03:28+00:00" -> "2026-12-12 05:03 UTC"
        received = str(incident.get("received_at", ""))
        incident["received_display"] = received[:16].replace("T", " ") + " UTC"
        incident["rules_display"] = ", ".join(incident.get("matched_rules") or [])

    context["incidents"] = incidents
    context["counts"] = Counter(i.get("severity", "Low") for i in incidents)
    return render(request, "writing/soc_dashboard.html", context)
