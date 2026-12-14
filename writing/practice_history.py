"""One owner-scoped history for all four skills."""
from functools import lru_cache
import re

from django.core.paginator import Paginator
from django.db.models import BooleanField, Case, Count, Q, Value, When
from django.shortcuts import render
from django.urls import reverse

from . import original_bank, skills
from .models import Attempt, SkillAttempt


@lru_cache(maxsize=1)
def writing_titles():
    result = {}
    for test in original_bank.writing_catalogue():
        for number in (1, 2):
            result[test[f"task{number}"]["title"]] = test["book"]
    return result


def test_title(test_id):
    return original_bank.title(test_id) or f"Earlier Practice Test {test_id}"


def history(request):
    skill = request.GET.get("skill", "all")
    if skill not in ("all", "writing", "listening", "reading", "speaking"):
        skill = "all"
    mode = request.GET.get("mode", "")
    task = request.GET.get("task", "")
    status = request.GET.get("status", "")
    search = request.GET.get("q", "").strip()[:200]
    try:
        book = int(request.GET.get("book", 0))
    except ValueError:
        book = 0
    if book not in range(1, 21):
        book = 0

    writing = Attempt.objects.filter(user=request.user).exclude(status=Attempt.DRAFT)
    others = SkillAttempt.objects.filter(user=request.user)
    counts = {row["skill"]: row["count"] for row in others.values("skill").annotate(count=Count("id"))}
    counts["writing"] = writing.count()
    if skill != "all":
        if skill == "writing":
            others = others.none()
        else:
            writing = writing.none()
            others = others.filter(skill=skill)
    if mode in ("mock", "simulation"):
        writing = writing.filter(mode=Attempt.MOCK)
        others = others.none() if mode == "mock" else others.filter(mode=SkillAttempt.SIMULATION)
    elif mode == "practice":
        writing = writing.filter(mode=Attempt.PRACTICE)
        others = others.filter(mode=SkillAttempt.PRACTICE)
    if task in ("1", "2", "both"):
        writing = writing.filter(task_number=task)
        others = others.none()
    feedback_present = Q(feedback__isnull=False) & ~Q(feedback={})
    if status == "marked":
        writing = writing.filter(status=Attempt.MARKED)
        others = others.filter(Q(score_raw__isnull=False) | feedback_present)
    elif status == "submitted":
        writing = writing.filter(status=Attempt.SUBMITTED)
        others = others.filter(score_raw__isnull=True).exclude(feedback_present)
    if book:
        writing = writing.filter(Q(prompt_title__startswith=f"Practice Book {book:02d} ·") |
                                 Q(prompt_title__in=[t for t, b in writing_titles().items() if b == book]))
        others = others.filter(test_id__in=[1000 + book * 10 + n for n in range(1, 5)])
    if search:
        writing = writing.filter(Q(prompt_title__icontains=search) | Q(prompt_text__icontains=search))
        ids = [tid for tid in skills.FULL_TEST_IDS if search.lower() in test_title(tid).lower()]
        others = others.filter(Q(test_id__in=ids) | Q(skill__icontains=search))

    rows = []
    writing = writing.defer("prompt_text", "essay_task1", "essay_task2", "feedback", "band9_answers")
    for attempt in writing:
        match = re.match(r"Practice Book (\d{2}) ·", attempt.prompt_title)
        row_book = int(match.group(1)) if match else writing_titles().get(attempt.prompt_title)
        rows.append({"created_at": attempt.created_at, "skill": "writing", "label": "Writing",
                     "title": attempt.prompt_title, "url": reverse("result", args=[attempt.pk]),
                     "mode": "Timed Writing" if attempt.mode == Attempt.MOCK else "Practice",
                     "detail": attempt.task_label, "words": attempt.total_words,
                     "time": attempt.time_used_display, "band": attempt.overall_band,
                     "raw": None, "status": "Feedback ready" if attempt.status == Attempt.MARKED else "Saved",
                     "book": row_book, "delete_url": reverse("delete_attempt", args=[attempt.pk])})
    others = others.defer("answers", "feedback").annotate(
        has_feedback=Case(When(feedback_present, then=Value(True)), default=Value(False), output_field=BooleanField()))
    for attempt in others:
        position = original_bank.coordinates(attempt.test_id)
        rows.append({"created_at": attempt.created_at, "skill": attempt.skill,
                     "label": attempt.get_skill_display(), "title": test_title(attempt.test_id),
                     "url": reverse("skill_result", args=[attempt.pk]), "mode": attempt.get_mode_display(),
                     "detail": "Parts " + ", ".join(map(str, attempt.parts)) if attempt.parts else "All parts",
                     "words": None, "time": attempt.time_used_display, "band": attempt.band,
                     "raw": f"{attempt.score_raw}/{attempt.score_total}" if attempt.score_raw is not None else None,
                     "status": "Feedback ready" if attempt.has_feedback else "Scored" if attempt.score_raw is not None else "Saved",
                     "book": position[0] if position else None, "delete_url": None})
    rows.sort(key=lambda row: row["created_at"], reverse=True)
    page = Paginator(rows, 25).get_page(request.GET.get("page"))
    query = request.GET.copy()
    query.pop("page", None)
    return render(request, "writing/history.html", {
        "page_obj": page, "history_rows": page.object_list, "total_attempts": len(rows),
        "pagination_query": query.urlencode(), "books": range(1, 21),
        "skill_counts": [{"name": name, "label": name.title(), "count": counts.get(name, 0)}
                         for name in ("listening", "reading", "writing", "speaking")],
        "filters": {"skill": skill, "mode": mode, "task": task, "status": status, "q": search, "book": book},
    })
