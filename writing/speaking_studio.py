"""Validated Speaking session metadata and recording-review context.

Audio stays in the learner's browser. Only bounded transcript and clip
metadata are stored in Django; browser scopes are derived from the owner.
"""
import json
import math
import re

SESSION_ID = re.compile(r"^[A-Za-z0-9_-]{8,64}$")
PART_BUDGETS = {1: 270, 2: 180, 3: 300}
PART_SELECTIONS = (
    ([1], "Part 1 only — Interview"),
    ([2], "Part 2 only — Cue card"),
    ([3], "Part 3 only — Discussion"),
    ([1, 2], "Parts 1 + 2"),
    ([1, 3], "Parts 1 + 3"),
    ([2, 3], "Parts 2 + 3"),
    ([1, 2, 3], "All three parts"),
)


def simulation_duration(parts):
    selected = sorted(set(parts or [1, 2, 3]))
    return 780 if selected == [1, 2, 3] else sum(PART_BUDGETS[p] for p in selected)


def part_choices(parts):
    return [{"value": ",".join(map(str, selection)), "label": label,
             "selected": selection == parts, "seconds": simulation_duration(selection)}
            for selection, label in PART_SELECTIONS]


def session_key(user_id, test_id, mode, parts, full_id=None):
    selected = ",".join(str(p) for p in sorted(parts))
    return f"ielts-speaking-v2:{user_id}:{test_id}:{mode}:{selected}:{full_id or 'solo'}"


def practice_duration(request, mode, parts=None):
    if mode == "simulation":
        return simulation_duration(parts)
    raw = request.POST.get("time_limit_seconds") if request.method == "POST" else request.GET.get("time_limit_seconds")
    try:
        value = int(raw or 0)
    except (ValueError, TypeError):
        return 0
    return value if value in (0, 600, 780) else 0


def question_rows(test, parts=None, answers=None):
    parts = parts or [1, 2, 3]
    answers = answers or {}
    rows = []
    for part in (1, 2, 3):
        if part not in parts:
            continue
        prompts = [test["part2"]["topic"]] if part == 2 else test[f"part{part}"]
        texts = [answers.get("part2", "")] if part == 2 else answers.get(f"part{part}", [])
        for index, prompt in enumerate(prompts):
            text = texts[index] if index < len(texts) else ""
            rows.append({"key": "p2" if part == 2 else f"p{part}-{index}",
                         "part": part, "number": index + 1, "prompt": prompt,
                         "answer": text, "words": len(str(text).split())})
    return rows


def clean_submission(request, test, mode, parts, full=None):
    sid = request.POST.get("session_id", "").strip()
    if sid and not SESSION_ID.fullmatch(sid):
        raise ValueError("This sitting ID is invalid. Return to the Speaking page and resume your saved draft.")

    def clean_text(value):
        value = str(value or "").strip()
        if len(value) > 20000:
            raise ValueError("An answer is too long to save. Keep each answer below 20,000 characters.")
        return value

    answers = {}
    for part in (1, 3):
        submitted = request.POST.getlist(f"part{part}_answer")
        answers[f"part{part}"] = [
            clean_text(submitted[i]) if part in parts and i < len(submitted) else ""
            for i in range(len(test[f"part{part}"]))]
    answers["part2"] = clean_text(request.POST.get("part2_answer")) if 2 in parts else ""

    try:
        manifest = json.loads(request.POST.get("recording_manifest") or "[]")
    except (ValueError, TypeError):
        raise ValueError("Recording details could not be read. Your draft is still in this browser; reopen its review and submit again.")
    if not isinstance(manifest, list) or len(manifest) > 60:
        raise ValueError("Recording details do not match this sitting.")
    valid_keys = {row["key"] for row in question_rows(test, parts)}
    clips = {}
    for entry in manifest:
        if (not isinstance(entry, dict) or not isinstance(entry.get("questionKey"), str)
                or entry["questionKey"] not in valid_keys):
            continue
        try:
            duration = float(entry.get("durationSeconds", 0))
            size = int(entry.get("size", 0))
        except (ValueError, TypeError, OverflowError):
            continue
        mime = str(entry.get("mimeType", ""))
        if not math.isfinite(duration) or not 0 <= duration <= 1800 or not 0 <= size <= 100_000_000:
            continue
        if not re.fullmatch(r"audio/[A-Za-z0-9.+_-]+(?:;[A-Za-z0-9=., _-]+)?", mime):
            continue
        key = entry["questionKey"]
        updated = str(entry.get("updatedAt", ""))
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z", updated):
            updated = ""
        clips[key] = {"questionKey": key, "durationSeconds": round(duration, 2),
                      "mimeType": mime, "size": size, "saved": entry.get("saved") is True,
                      "updatedAt": updated}

    if sid:
        base = session_key(request.user.pk, test["id"], mode, parts, full.pk if full else None)
        answers["_session"] = {
            "id": sid, "scope": f"{base}:{sid}", "version": 2,
            "parts": parts, "full_id": full.pk if full else None,
            "duration_limit": practice_duration(request, mode, parts),
            "recordings": list(clips.values()),
            "notes": str(request.POST.get("preparation_notes", ""))[:6000],
        }
    return sid, answers


def result_context(attempt, test):
    session = attempt.answers.get("_session", {})
    if not isinstance(session, dict):
        session = {}
    rows = question_rows(test, attempt.parts or None, attempt.answers)
    recorded = {r["questionKey"]: r for r in session.get("recordings", [])
                if isinstance(r, dict) and r.get("questionKey")}
    for row in rows:
        row["recording"] = recorded.get(row["key"])
    sid = attempt.client_session_id
    # Never accept an arbitrary storage scope from the submitted form.
    scope = ""
    if sid:
        scope = session_key(attempt.user_id, attempt.test_id, attempt.mode,
                            attempt.parts or [1, 2, 3], session.get("full_id")) + ":" + sid
    return {
        "speaking_answers": rows,
        "speaking_notes": session.get("notes", ""),
        "speaking_recordings": {"sessionKey": scope, "clips": list(recorded.values())},
        "speaking_summary": {
            "answered": sum(bool(row["answer"].strip()) for row in rows),
            "questions": len(rows), "words": sum(row["words"] for row in rows),
            "recordings": len(recorded),
            "recorded_seconds": round(sum(float(row.get("durationSeconds", 0)) for row in recorded.values())),
        },
    }
