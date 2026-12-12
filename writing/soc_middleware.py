"""Ship one JSON log line per HTTP request to my SOC server.

The SOC pipeline (FastAPI + Ollama on my Instabox machine) watches this
app's traffic for attacks: it pre-filters benign requests, enriches
suspicious IPs with AbuseIPDB, and asks a local LLM to classify the rest.

Render containers are ephemeral and their logs disappear, so telemetry
has to leave the app at request time. Two rules keep this safe:

1. Never slow the site down. Payloads go into a bounded in-memory queue
   and a single background thread POSTs them. If the queue is full
   (SOC machine asleep or down), logs are dropped, not queued forever.
2. Never break the site. Every error here is swallowed. If the SOC
   server is unreachable, the website behaves exactly as before.

Turn it on with two environment variables (Render dashboard):
    SOC_INGEST_URL=https://<instabox-https-url>/ingest
    SOC_TOKEN=<same bearer token the SOC server expects>
With either one missing, this middleware does nothing at all.
"""

import json
import queue
import threading
import urllib.request
from datetime import datetime, timezone

from django.conf import settings

# Bounded so a dead SOC server can never eat the app's memory.
_log_queue = queue.Queue(maxsize=500)
_worker_started = False
_worker_lock = threading.Lock()


def _client_ip(request):
    """Real visitor IP, not Render's proxy IP.

    Cloudflare sets CF-Connecting-IP when the site sits behind it;
    Render sets X-Forwarded-For (client first, then each proxy).
    """
    cf_ip = request.headers.get("CF-Connecting-IP")
    if cf_ip:
        return cf_ip.strip()
    forwarded = request.headers.get("X-Forwarded-For", "")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "")


def _send(payload):
    """POST one payload to the SOC server. Silent on any failure.

    The 15s timeout gives the Instabox machine time to wake from its
    idle auto-pause; this runs in the background thread, so visitors
    never wait for it.
    """
    try:
        body = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            settings.SOC_INGEST_URL,
            data=body,
            method="POST",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {settings.SOC_TOKEN}",
            },
        )
        urllib.request.urlopen(req, timeout=15).close()
    except Exception:
        pass  # SOC down or waking up: drop the log, keep the site fast.


def _worker():
    while True:
        payload = _log_queue.get()
        try:
            _send(payload)
        finally:
            _log_queue.task_done()


def _ensure_worker():
    global _worker_started
    if _worker_started:
        return
    with _worker_lock:
        if not _worker_started:
            thread = threading.Thread(
                target=_worker, name="soc-log-shipper", daemon=True
            )
            thread.start()
            _worker_started = True


class SocLogMiddleware:
    """Log every request/response pair to the SOC server, fail-safe."""

    def __init__(self, get_response):
        self.get_response = get_response
        self.enabled = bool(
            getattr(settings, "SOC_INGEST_URL", "")
            and getattr(settings, "SOC_TOKEN", "")
        )

    def __call__(self, request):
        response = self.get_response(request)
        if self.enabled:
            try:
                self._enqueue(request, response)
            except Exception:
                pass  # Logging must never break a page.
        return response

    def _enqueue(self, request, response):
        # Successful static files are pure noise; the SOC pre-filter
        # would drop them anyway, so don't waste the queue on them.
        if request.path.startswith("/static/") and response.status_code < 400:
            return

        payload = {
            "ip": _client_ip(request),
            "method": request.method,
            "path": request.get_full_path()[:2048],
            "status": response.status_code,
            "user_agent": request.headers.get("User-Agent", "")[:512],
            "referer": request.headers.get("Referer", "")[:512],
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "source": "ieltsmkm.onrender.com",
        }
        _ensure_worker()
        try:
            _log_queue.put_nowait(payload)
        except queue.Full:
            pass  # SOC unreachable for a while: drop rather than block.
