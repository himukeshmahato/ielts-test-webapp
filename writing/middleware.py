import hmac

from django.conf import settings
from django.shortcuts import redirect
from django.urls import reverse


class PinGateMiddleware:
    """Simple PIN lock for the public Render URL.

    If APP_PIN is set in the environment, every page asks for the PIN
    once per browser session. If it is not set (local dev), the app is
    open. This is not real security, it just stops random visitors
    from using up the Gemini API quota.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        pin = getattr(settings, "APP_PIN", "")
        if pin and not request.session.get("pin_ok"):
            allowed = (reverse("pin_login"), "/static/", "/favicon.ico")
            if not request.path.startswith(allowed):
                login_url = reverse("pin_login")
                return redirect(f"{login_url}?next={request.path}")
        return self.get_response(request)


def pin_matches(entered):
    """Constant-time compare so the PIN cannot be guessed by timing."""
    return hmac.compare_digest(str(entered), str(settings.APP_PIN))
