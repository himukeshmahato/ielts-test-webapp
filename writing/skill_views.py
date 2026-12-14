"""Views for the exam library and the Listening/Reading/Speaking tests.

Writing keeps its own views in views.py; this module adds the
four-skill library around it, modelled on a typical IELTS exam
library: collections of Practice Tests, each with a card per skill,
a start dialog (practice/simulation, part picker), test pages with
a timer and part navigator, and band-score results pages.
"""

import json

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404, HttpResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from . import marking, questions, skills, original_bank, speaking_studio, result_analytics
from .models import Attempt, FullTest, SkillAttempt, UserSettings
from .views import _marking_chain

SKILL_ORDER = ["listening", "reading", "writing", "speaking"]


# ------------------------------------------------------------------ helpers

def _latest_bands(user):
    """Latest band per skill, for library cards and the dashboard."""
    bands = {}
    for skill in ("listening", "reading", "speaking"):
        attempt = (SkillAttempt.objects.filter(user=user, skill=skill,
                                               band__isnull=False)
                   .order_by("-created_at").first())
        bands[skill] = attempt.band if attempt else None
    writing = (Attempt.objects.filter(user=user, status=Attempt.MARKED,
                                      overall_band__isnull=False)
               .order_by("-created_at").first())
    bands["writing"] = writing.overall_band if writing else None
    return bands


def _test_band(user, skill, test_id):
    """Best band this user has for one skill test (None = not taken)."""
    if skill == "writing":
        attempt = (Attempt.objects.filter(
            user=user, mode=Attempt.MOCK, status=Attempt.MARKED,
            prompt_title__startswith=(original_bank.title(test_id) or f"Mock Test {test_id}") + ":",
            overall_band__isnull=False)
            .order_by("-overall_band").first())
        return attempt.overall_band if attempt else None
    attempt = (SkillAttempt.objects.filter(
        user=user, skill=skill, test_id=test_id, band__isnull=False)
        .order_by("-band").first())
    return attempt.band if attempt else None


def _parse_parts(request, skill):
    """Selected part numbers from ?parts=1,3 (default: all parts)."""
    total = 3 if skill in ("reading", "speaking") else 4
    if skill == "speaking":
        raw = ",".join(request.GET.getlist("parts") or request.POST.getlist("parts"))
    else:
        raw = request.GET.get("parts") or request.POST.get("parts") or ""
    parts = []
    for piece in raw.split(","):
        piece = piece.strip()
        if piece.isdigit() and 1 <= int(piece) <= total:
            parts.append(int(piece))
    return sorted(set(parts)) or list(range(1, total + 1))


def _parse_mode(request):
    mode = request.GET.get("mode") or request.POST.get("mode") or "practice"
    return mode if mode in ("practice", "simulation") else "practice"


def _full_test(request):
    """The FullTest this skill sitting belongs to, if any."""
    full_id = request.GET.get("full") or request.POST.get("full")
    if full_id and str(full_id).isdigit():
        return FullTest.objects.filter(pk=full_id, user=request.user).first()
    return None


def _link_full(full, skill, attempt):
    """Attach a finished skill attempt to its full test."""
    if full is None:
        return
    if getattr(attempt, "test_id", full.test_id) != full.test_id:
        return
    setattr(full, skill, attempt)
    full.refresh_overall()
    full.save()


def _next_full_step(full):
    """Where to send the user next inside a full test."""
    for skill in SKILL_ORDER:
        if getattr(full, skill + "_id") is None:
            if skill == "writing":
                return redirect(f"/mock/{full.test_id}/?full={full.pk}")
            return redirect(
                f"/library/{skill}/{full.test_id}/"
                f"?mode=simulation&full={full.pk}")
    return redirect("full_test_result", pk=full.pk)


# ------------------------------------------------------------------ library

@login_required
def library(request):
    """Select a ready-to-use practice book and one of its four tests."""
    skill_filter = request.GET.get("skill", "all")
    if skill_filter not in ("all", *SKILL_ORDER):
        skill_filter = "all"
    try:
        selected_book = int(request.GET.get("book", 1))
    except (TypeError, ValueError):
        selected_book = 1
    if selected_book not in range(1, 21):
        selected_book = 1
    legacy = request.GET.get("collection") == "legacy"
    test_ids = [1, 2, 3, 4] if legacy else [1000 + selected_book * 10 + n for n in range(1, 5)]
    search = (request.GET.get("q") or "").strip().lower()
    collections = []
    for test_id in test_ids:
        cards = []
        for skill in SKILL_ORDER:
            meta = skills.SKILL_META[skill]
            content = questions.get_mock(test_id) if skill == "writing" else skills.get_test(skill, test_id)
            if content is None:
                continue
            if skill == "writing":
                url = f"/mock/{test_id}/"
                detail = "2 tasks · 60 minutes"
                topic = content["task1"]["title"]
            elif skill == "reading":
                url = f"/library/{skill}/{test_id}/"
                detail = "3 passages · 40 questions · 60 minutes"
                topic = content["passages"][0]["title"]
            elif skill == "listening":
                url = f"/library/{skill}/{test_id}/"
                detail = "4 parts · 40 questions · 30 minutes"
                topic = content["parts"][0]["title"]
            else:
                url = f"/library/speaking/{test_id}/"
                detail = "3 parts · 13-minute simulation"
                topic = content.get("part1_topic", "Interview, cue card and discussion")
            cards.append({
                "skill": skill, "label": meta["label"], "color": meta["color"],
                "url": url, "detail": detail, "topic": topic,
                "band": _test_band(request.user, skill, test_id),
                "parts": 3 if skill in ("reading", "speaking") else 4,
                "task1_url": f"/practice/mock{test_id}-task1/",
                "task2_url": f"/practice/mock{test_id}-task2/",
            })
        test_title = original_bank.title(test_id) or f"Original Practice Test {test_id}"
        searchable = " ".join([test_title, *(c["topic"] for c in cards)]).lower()
        if search and search not in searchable:
            continue
        if skill_filter != "all":
            cards = [c for c in cards if c["skill"] == skill_filter]
        collections.append({"id": test_id, "title": test_title, "cards": cards})
    return render(request, "writing/library.html", {
        "collections": collections, "skill_filter": skill_filter,
        "search": request.GET.get("q", ""), "selected_book": selected_book,
        "books": [{"number": n, "label": f"Practice Book {n:02d}"} for n in range(1, 21)],
        "legacy": legacy, "skill_order": SKILL_ORDER,
    })


# ------------------------------------------------------- listening / reading

@login_required
def skill_test(request, skill, test_id):
    """Take a Listening or Reading test (GET) and mark it (POST)."""
    if skill not in ("listening", "reading"):
        raise Http404("Skill not found")
    test = skills.get_test(skill, test_id)
    if test is None:
        raise Http404("Test not found")
    meta = skills.SKILL_META[skill]
    mode = _parse_mode(request)
    parts = _parse_parts(request, skill)
    full = _full_test(request)
    if full is not None:
        if full.test_id != test_id:
            raise Http404("This skill does not belong to the selected full test")
        mode = "simulation"
        parts = list(range(1, 4 if skill == "reading" else 5))

    groups = test["passages"] if skill == "reading" else test["parts"]
    standard_minutes = (meta["minutes"] if len(parts) == len(groups)
                        else max(5, round(meta["minutes"] * len(parts) / len(groups))))
    try:
        practice_limit = int((request.POST if request.method == "POST" else request.GET).get("time_limit_minutes", 0))
    except (ValueError, TypeError):
        practice_limit = 0
    if practice_limit not in ((0, 10, 20, 30, 60) if skill == "reading" else (0, 10, 20, 30)):
        practice_limit = 0
    duration_minutes = standard_minutes if mode == "simulation" else practice_limit

    if request.method == "POST":
        given = {}
        for key, value in request.POST.items():
            if key.startswith("q_") and key[2:].isdigit():
                given[key[2:]] = value
        raw, total, band, _review = skills.mark_answers(
            skill, test, parts, given)
        try:
            time_used = int(request.POST.get("time_used_seconds", 0))
        except ValueError:
            time_used = 0
        attempt = SkillAttempt.objects.create(
            user=request.user, skill=skill, test_id=test_id, mode=mode,
            parts=parts, answers=given, score_raw=raw, score_total=total,
            band=band, time_used_seconds=max(0, time_used),
        )
        _link_full(full, skill, attempt)
        if full is not None:
            return _next_full_step(full)
        return redirect("skill_result", pk=attempt.pk)

    sections = []
    number = 0
    for index, group in enumerate(groups, start=1):
        section_questions = []
        for question in group["questions"]:
            number += 1
            entry = {**question, "number": number}
            if question["type"] == "mcq":
                entry["options_pairs"] = list(
                    zip("ABCD", question["options"]))
            elif question["type"] in ("matching_headings", "matching_info", "matching"):
                entry["select_options"] = [{
                    "label": option,
                    "value": (option.split()[0].rstrip(".")
                              if question["type"] == "matching_headings"
                              else option[0] if question["type"] == "matching"
                              else option),
                } for option in question["options"]]
            section_questions.append(entry)
        if index in parts:
            sections.append({
                "index": index,
                "title": group.get("title", f"Part {index}"),
                "context": group.get("context", ""),
                "paragraphs": group.get("paragraphs", []),
                "script": group.get("script", []),
                "questions": section_questions,
                "diagram_svg": group.get("diagram_svg", ""),
                "diagram_description": group.get("diagram_description", ""),
            })

    # Practice mode may reveal answers in the page; simulation may not.
    practice_answers = {}
    if mode == "practice":
        for section in sections:
            for question in section["questions"]:
                practice_answers[str(question["number"])] = {
                    "answer": question["answer"],
                    "explanation": question.get("explanation", ""),
                    "max_words": question.get("max_words"),
                }

    return render(request, "writing/skill_test.html", {
        "skill": skill,
        "meta": meta,
        "test": test,
        "sections": sections,
        "mode": mode,
        "parts": parts,
        "full": full,
        "duration_minutes": duration_minutes,
        "practice_limit": practice_limit,
        "practice_answers_json": json.dumps(practice_answers).replace("<", "\\u003c"),
        "script_json": json.dumps({
            str(section["index"]): section["script"]
            for section in sections
        }).replace("<", "\\u003c") if skill == "listening" else "{}",
    })


@login_required
def skill_result(request, pk):
    """Band gauge, answer key with explanations, listening transcript."""
    attempt = get_object_or_404(SkillAttempt, pk=pk, user=request.user)
    test = skills.get_test(attempt.skill, attempt.test_id)
    if test is None:
        raise Http404("Test not found")
    context = {
        "attempt": attempt,
        "meta": skills.SKILL_META[attempt.skill],
        "test": test,
    }
    if attempt.skill in ("listening", "reading"):
        _raw, _total, _band, review = skills.mark_answers(
            attempt.skill, test, attempt.parts or None, attempt.answers)
        context["review"] = review
        context["analysis"] = result_analytics.summarize(review)
        context["scaled"] = (attempt.score_total or 40) != 40
        if attempt.skill == "listening":
            context["transcript"] = [
                part for index, part in enumerate(test["parts"], start=1)
                if not attempt.parts or index in attempt.parts
            ]
    else:  # speaking
        feedback = attempt.feedback or {}
        context["criteria_rows"] = [
            {"label": label,
             "band": (feedback.get("criteria") or {}).get(key, {}).get("band"),
             "reason": (feedback.get("criteria") or {}).get(key, {}).get("reason", "")}
            for key, label in skills.SPEAKING_CRITERIA
        ]
        context["feedback"] = feedback
        context.update(speaking_studio.result_context(attempt, test))
    # Gauge: band 0-9 as a percentage of the circle.
    context["gauge_percent"] = round((attempt.band or 0) / 9 * 100)
    return render(request, "writing/skill_result.html", context)


# ------------------------------------------------------------------ speaking

@login_required
def speaking_test(request, test_id):
    """Guided Speaking sitting with durable transcript and clip metadata."""
    test = skills.get_test("speaking", test_id)
    if test is None:
        raise Http404("Test not found")
    full = _full_test(request)
    if full is not None and full.test_id != test_id:
        raise Http404("This speaking test does not belong to the full test")
    mode = "simulation" if full else _parse_mode(request)
    if (not full and request.GET.get("select_parts") == "1"
            and not any(part in ("1", "2", "3") for part in request.GET.getlist("parts"))):
        return HttpResponseBadRequest("Select at least one speaking part. Return to the selection and check a part.")
    parts = [1, 2, 3] if full else _parse_parts(request, "speaking")

    if request.method == "POST":
        try:
            sid, transcripts = speaking_studio.clean_submission(request, test, mode, parts, full)
        except ValueError as exc:
            return HttpResponseBadRequest(str(exc) + " Use your browser's Back button to return to your saved draft.")
        transcripts["_parts"] = parts
        try:
            time_used = int(request.POST.get("time_used_seconds", 0))
        except ValueError:
            time_used = 0
        values = {"mode": mode, "parts": parts, "answers": transcripts,
                  "time_used_seconds": min(21600, max(0, time_used))}
        if sid:
            attempt, created = SkillAttempt.objects.get_or_create(
                user=request.user, skill="speaking", test_id=test_id,
                client_session_id=sid, defaults=values)
        else:
            attempt = SkillAttempt.objects.create(user=request.user, skill="speaking",
                                                   test_id=test_id, **values)
            created = True
        if not created:
            previous = attempt.answers.get("_session", {})
            if (attempt.mode != mode or attempt.parts != parts
                    or previous.get("full_id") != (full.pk if full else None)):
                return HttpResponse(
                    "This sitting was already saved with different practice settings. "
                    "Return to the Speaking page and start a new sitting.", status=409)
        if created:
            _evaluate_speaking_attempt(request, attempt, test)
        _link_full(full, "speaking", attempt)
        if full is not None:
            return _next_full_step(full)
        return redirect("skill_result", pk=attempt.pk)

    duration = speaking_studio.practice_duration(request, mode, parts)
    return render(request, "writing/speaking.html", {
        "test": test,
        "mode": mode, "parts": parts,
        "part_choices": speaking_studio.part_choices(parts),
        "duration_seconds": duration,
        "duration_label": f"{duration // 60}:{duration % 60:02d}",
        "meta": skills.SKILL_META["speaking"],
        "full": full,
        "speaking_config": {
            "testId": test_id, "title": test["title"], "userKey": str(request.user.pk),
            "mode": mode, "parts": parts,
            "part1": test["part1"], "part2": test["part2"], "part3": test["part3"],
            "sessionKey": speaking_studio.session_key(request.user.pk, test_id, mode, parts, full.pk if full else None),
            "fullId": full.pk if full else None,
            "durationSeconds": duration,
            "fresh": request.GET.get("fresh") == "1",
        },
    })


def _evaluate_speaking_attempt(request, attempt, test):
    texts = [*attempt.answers.get("part1", []), attempt.answers.get("part2", ""),
             *attempt.answers.get("part3", [])]
    if not any(str(text).strip() for text in texts):
        messages.info(request, "Your sitting is saved. Add or correct the transcript below when you want language feedback. Recordings remain in this browser.")
        return
    try:
        attempt.feedback = skills.evaluate_speaking(test, attempt.answers, _marking_chain(request))
        attempt.band = None
        attempt.save(update_fields=["feedback", "band"])
    except marking.MarkingError as exc:
        if str(exc) == "no_api_key":
            messages.warning(request, "Your answers are saved. Add an AI provider in Settings, then use Update transcript and get feedback on this result.")
        else:
            messages.error(request, f"Your answers are saved, but feedback was unavailable: {exc}. You can retry below.")


@login_required
@require_POST
def speaking_feedback(request, pk):
    attempt = get_object_or_404(SkillAttempt, pk=pk, user=request.user, skill="speaking")
    test = skills.get_test("speaking", attempt.test_id)
    if test is None:
        raise Http404("Test not found")
    try:
        _sid, transcripts = speaking_studio.clean_submission(
            request, test, attempt.mode, attempt.parts or [1, 2, 3])
    except ValueError as exc:
        return HttpResponseBadRequest(str(exc))
    for key in ("part1", "part2", "part3"):
        attempt.answers[key] = transcripts[key]
    attempt.answers["_parts"] = attempt.parts or [1, 2, 3]
    attempt.feedback = None
    attempt.band = None
    attempt.save(update_fields=["answers", "feedback", "band"])
    _evaluate_speaking_attempt(request, attempt, test)
    return redirect("skill_result", pk=attempt.pk)


# ---------------------------------------------------------------- full test

@login_required
@require_POST
def full_test_start(request, test_id):
    if test_id not in skills.FULL_TEST_IDS:
        raise Http404("Full test not found")
    full = FullTest.objects.create(user=request.user, test_id=test_id)
    return _next_full_step(full)


@login_required
def full_test_result(request, pk):
    full = get_object_or_404(FullTest, pk=pk, user=request.user)
    # Writing is taken on the existing exam page; link the matching
    # marked mock attempt when the user comes back here.
    if full.writing is None:
        attempt = (Attempt.objects.filter(
            user=request.user, mode=Attempt.MOCK, status=Attempt.MARKED,
            prompt_title__startswith=(original_bank.title(full.test_id) or f"Mock Test {full.test_id}") + ":",
            created_at__gte=full.created_at)
            .order_by("-created_at").first())
        if attempt is not None:
            full.writing = attempt
            full.refresh_overall()
            full.save()
    bands = full.skill_bands()
    rows = [{
        "skill": skill,
        "label": skills.SKILL_META[skill]["label"],
        "color": skills.SKILL_META[skill]["color"],
        "band": bands[skill],
        "done": getattr(full, skill + "_id") is not None,
        "attempt_id": getattr(full, skill + "_id"),
    } for skill in SKILL_ORDER]
    return render(request, "writing/full_test.html", {
        "full": full,
        "test_title": original_bank.title(full.test_id) or f"Full Test {full.test_id}",
        "book_number": (original_bank.coordinates(full.test_id) or (None, None))[0],
        "rows": rows,
        "complete": all(row["done"] for row in rows),
        "scored": all(band is not None for band in bands.values()),
        "gauge_percent": round((full.overall_band or 0) / 9 * 100),
    })
