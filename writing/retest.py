"""Start a fresh sitting for a previously submitted individual Writing task."""
import re
from uuid import uuid4

from django.contrib.auth.decorators import login_required
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from . import questions
from .models import Attempt
from .views import _handle_submit, _task_context


def original_question(attempt):
    """Match the saved prompt, not just its potentially repeated title.

    Older attempts stored the visible prompt without its diagram data.
    Only restore such a chart if the matching catalogue entry is unique.
    """
    matches = [
        q for q in questions.practice_questions()
        if q["task_number"] == int(attempt.task_number)
        and q["test_type"] == attempt.test_type
        and q["title"] == attempt.prompt_title
    ]
    exact = [q for q in matches if questions.prompt_for_ai(q) == attempt.prompt_text]
    if len(exact) == 1:
        return exact[0]
    legacy = [q for q in matches if q["prompt"] == attempt.prompt_text]
    return legacy[0] if len(legacy) == 1 else None


@login_required
@never_cache
@require_http_methods(["GET", "POST"])
def writing_retest(request, pk):
    attempt = get_object_or_404(
        Attempt, pk=pk, user=request.user, mode=Attempt.PRACTICE,
        task_number__in=("1", "2"),
        status__in=(Attempt.SUBMITTED, Attempt.MARKED),
    )
    run = request.GET.get("run", "")
    if not re.fullmatch(r"[0-9a-f]{32}", run):
        if request.method == "POST":
            return HttpResponseBadRequest("Invalid retest session.")
        # Each click starts a new blank sitting. Reloading that sitting
        # retains its own draft instead of loading a previous answer.
        return redirect(reverse("writing_retest", args=[pk]) + "?run=" + uuid4().hex)

    number = int(attempt.task_number)
    question = original_question(attempt)
    notice = ""
    if question:
        prompt = questions.prompt_for_ai(question)
    else:
        # Private/legacy questions may not have a catalogue entry.
        # Never substitute a different chart or essay question.
        question = {
            "title": attempt.prompt_title, "prompt": attempt.prompt_text,
            "diagram": None,
        }
        prompt = attempt.prompt_text
        if number == 1 and attempt.test_type == Attempt.ACADEMIC:
            notice = ("This older or private question is restored from its saved text. "
                      "The original diagram could not be recovered. Refer to your original "
                      "figure if it is not described in the saved prompt.")
    if request.method == "POST":
        return _handle_submit(
            request, test_type=attempt.test_type, mode=Attempt.PRACTICE,
            task_number=str(number), prompt_title=attempt.prompt_title,
            prompts={number: prompt},
        )
    return render(request, "writing/exam.html", {
        "heading": f"Retest: {attempt.prompt_title}",
        "test_type_label": attempt.get_test_type_display(),
        "tasks": [_task_context(number, question)],
        "duration_minutes": 20 if number == 1 else 40,
        "draft_key": f"retest-{request.user.pk}-{pk}-{run}",
        "retest_notice": notice,
        "draft_meta": {
            "mode": Attempt.PRACTICE,
            "test_type": attempt.test_type,
            "task_number": str(number),
            "prompt_title": attempt.prompt_title,
            "prompt_text": prompt,
        },
    })
