"""Account-scoped dashboard charts. All coordinates are finite and bounded."""
import math

from django.utils import timezone

from .models import Attempt, SkillAttempt

SKILLS = (
    ("writing", "Writing"),
    ("listening", "Listening"),
    ("reading", "Reading"),
    ("speaking", "Speaking"),
)
MAX_POINTS = 12
WIDTH, HEIGHT = 760, 306
LEFT, RIGHT, TOP, BOTTOM = 48, 726, 38, 254


def valid_band(value):
    try:
        band = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return band if math.isfinite(band) and 0 <= band <= 9 else None


def _coord(value):
    return f"{value:.1f}"


def _y(band):
    return BOTTOM - (BOTTOM - TOP) * band / 9


def chart_data(records, target):
    """Records arrive in chronological order; omit missing or invalid scores."""
    valid = [(record, valid_band(record["band"])) for record in records]
    valid = [(record, band) for record, band in valid if band is not None][-MAX_POINTS:]
    target = valid_band(target)
    ticks = [{"label": band, "y": _coord(_y(band))} for band in range(10)]
    points = []
    for index, (record, band) in enumerate(valid):
        x = (LEFT + RIGHT) / 2 if len(valid) == 1 else LEFT + (RIGHT - LEFT) * index / (len(valid) - 1)
        y = _y(band)
        points.append({
            "x": _coord(x), "y": _coord(y), "label_y": _coord(y - 13),
            "band": f"{band:g}", "number": index + 1,
            "date": record["date"], "detail": record.get("detail", ""),
        })
    bands = [band for _, band in valid]
    change = bands[-1] - bands[0] if len(bands) > 1 else None
    return {
        "points": points, "ticks": ticks,
        "polyline": " ".join(p["x"] + "," + p["y"] for p in points),
        "target": None if target is None else f"{target:.1f}",
        "target_y": "" if target is None else _coord(_y(target)),
        "count": len(points),
        "latest": f"{bands[-1]:.1f}" if bands else None,
        "best": f"{max(bands):.1f}" if bands else None,
        "change": f"{change:+.1f}" if change is not None else None,
    }


def dashboard_progress(user, target, requested="writing"):
    selected = requested if requested in dict(SKILLS) else "writing"
    if selected == "writing":
        rows = list(Attempt.objects.filter(
            user=user, status=Attempt.MARKED,
            overall_band__gte=0, overall_band__lte=9,
        ).order_by("-created_at", "-pk")[:MAX_POINTS])
        records = [{"band": row.overall_band,
                    "date": timezone.localtime(row.created_at).strftime("%d %b %Y, %H:%M"),
                    "detail": row.task_label} for row in reversed(rows)]
    else:
        rows = list(SkillAttempt.objects.filter(
            user=user, skill=selected, band__gte=0, band__lte=9,
        ).order_by("-created_at", "-pk")[:MAX_POINTS])
        records = [{"band": row.band,
                    "date": timezone.localtime(row.created_at).strftime("%d %b %Y, %H:%M"),
                    "detail": row.get_mode_display() + (" · Selected parts" if row.parts and len(row.parts) < (4 if selected == "listening" else 3) else "")}
                   for row in reversed(rows)]
    return {
        **chart_data(records, target), "skill": selected,
        "label": dict(SKILLS)[selected],
        "skills": [{"key": key, "label": label} for key, label in SKILLS],
    }
