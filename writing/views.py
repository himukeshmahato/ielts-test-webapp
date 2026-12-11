import json

from django.conf import settings
from django.contrib import messages
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from . import marking, questions
from .diagrams import render_diagram
from .middleware import pin_matches
from .models import Attempt, UserSettings


def count_words(text):
    return len((text or "").split())


# ---------------------------------------------------------------- dashboard

def dashboard(request):
    marked = Attempt.objects.filter(status=Attempt.MARKED, overall_band__isnull=False)
    bands = list(marked.values_list("overall_band", flat=True))  # newest first

    stats = {
        "attempts": marked.count(),
        "latest": bands[0] if bands else None,
        "average": round(sum(bands) / len(bands), 1) if bands else None,
        "best": max(bands) if bands else None,
    }
    user_settings = UserSettings.load()

    return render(request, "writing/dashboard.html", {
        "stats": stats,
        "target_band": user_settings.target_band,
        "recent": Attempt.objects.exclude(status=Attempt.DRAFT)[:5],
        "chart_svg": _progress_chart(list(reversed(bands[:12])), user_settings.target_band),
        "ai_ready": marking.ai_ready(),
    })


def _progress_chart(bands, target_band):
    """Tiny inline SVG line chart of recent bands, oldest to newest."""
    if len(bands) < 2:
        return ""
    width, height, pad = 560, 180, 28
    low, high = 4.0, 9.0  # fixed scale so progress is honest

    def x(i):
        return pad + (width - 2 * pad) * i / (len(bands) - 1)

    def y(band):
        return height - pad - (height - 2 * pad) * (band - low) / (high - low)

    points = " ".join(f"{x(i):.0f},{y(b):.0f}" for i, b in enumerate(bands))
    dots = "".join(
        f'<circle cx="{x(i):.0f}" cy="{y(b):.0f}" r="4" fill="#2563eb"/>'
        f'<text x="{x(i):.0f}" y="{y(b) - 10:.0f}" text-anchor="middle" '
        f'font-size="11" fill="#1f2937">{b:g}</text>'
        for i, b in enumerate(bands)
    )
    target_y = y(target_band)
    return (
        f'<svg viewBox="0 0 {width} {height}" style="max-width:100%;height:auto" '
        f'role="img" aria-label="Band score progress">'
        f'<line x1="{pad}" y1="{target_y:.0f}" x2="{width - pad}" y2="{target_y:.0f}" '
        f'stroke="#e07a2f" stroke-dasharray="5 4"/>'
        f'<text x="{width - pad}" y="{target_y - 6:.0f}" text-anchor="end" '
        f'font-size="11" fill="#e07a2f">Target {target_band:g}</text>'
        f'<polyline points="{points}" fill="none" stroke="#2563eb" stroke-width="2.5"/>'
        f"{dots}</svg>"
    )


# ---------------------------------------------------------------- exam pages

def mock_list(request):
    return render(request, "writing/mock_list.html", {"mocks": questions.MOCKS})


def practice_list(request):
    all_questions = questions.practice_questions()
    groups = [
        ("Academic Task 1 (diagrams)",
         [q for q in all_questions if q["task_number"] == 1 and q["test_type"] == "academic"]),
        ("General Training Task 1 (letters)",
         [q for q in all_questions if q["task_number"] == 1 and q["test_type"] == "general"]),
        ("Task 2 (essays)",
         [q for q in all_questions if q["task_number"] == 2]),
    ]
    return render(request, "writing/practice_list.html", {"groups": groups})


def _task_context(number, task):
    return {
        "number": number,
        "title": task["title"],
        "prompt": task["prompt"],
        "diagram_html": render_diagram(task["diagram"]),
        "min_words": 150 if number == 1 else 250,
        "suggested_minutes": 20 if number == 1 else 40,
    }


def exam_mock(request, mock_id):
    mock = questions.get_mock(mock_id)
    if mock is None:
        raise Http404("Mock test not found")
    if request.method == "POST":
        return _handle_submit(
            request,
            test_type=mock["test_type"],
            mode=Attempt.MOCK,
            task_number="both",
            prompt_title=f"{mock['title']}: {mock['task1']['title']} / {mock['task2']['title']}",
            prompts={1: mock["task1"]["prompt"], 2: mock["task2"]["prompt"]},
        )
    return render(request, "writing/exam.html", {
        "heading": mock["title"],
        "test_type_label": "Academic" if mock["test_type"] == "academic" else "General Training",
        "tasks": [_task_context(1, mock["task1"]), _task_context(2, mock["task2"])],
        "duration_minutes": 60,
        "draft_key": f"mock-{mock['id']}",
        "draft_meta": {
            "mode": Attempt.MOCK,
            "test_type": mock["test_type"],
            "task_number": "both",
            "prompt_title": f"{mock['title']}: {mock['task1']['title']} / {mock['task2']['title']}",
            "prompt_text": (
                f"TASK 1\n{mock['task1']['prompt']}\n\nTASK 2\n{mock['task2']['prompt']}"
            ),
        },
    })


def exam_practice(request, question_id):
    question = questions.get_practice_question(question_id)
    if question is None:
        raise Http404("Practice question not found")
    number = question["task_number"]
    if request.method == "POST":
        return _handle_submit(
            request,
            test_type=question["test_type"],
            mode=Attempt.PRACTICE,
            task_number=str(number),
            prompt_title=question["title"],
            prompts={number: question["prompt"]},
        )
    return render(request, "writing/exam.html", {
        "heading": f"Practice: {question['title']}",
        "test_type_label": "Academic" if question["test_type"] == "academic" else "General Training",
        "tasks": [_task_context(number, question)],
        "duration_minutes": 20 if number == 1 else 40,
        "draft_key": f"practice-{question['id']}",
        "draft_meta": {
            "mode": Attempt.PRACTICE,
            "test_type": question["test_type"],
            "task_number": str(number),
            "prompt_title": question["title"],
            "prompt_text": question["prompt"],
        },
    })


def _handle_submit(request, test_type, mode, task_number, prompt_title, prompts):
    essay1 = request.POST.get("essay_task1", "").strip()
    essay2 = request.POST.get("essay_task2", "").strip()
    try:
        time_used = int(request.POST.get("time_used_seconds", 0))
    except ValueError:
        time_used = 0

    # Reuse the autosaved draft row if there is one, so history stays clean.
    attempt = None
    draft_id = request.POST.get("attempt_id")
    if draft_id:
        attempt = Attempt.objects.filter(pk=draft_id, status=Attempt.DRAFT).first()
    if attempt is None:
        attempt = Attempt()

    attempt.test_type = test_type
    attempt.mode = mode
    attempt.task_number = task_number
    attempt.prompt_title = prompt_title
    attempt.prompt_text = "\n\n".join(
        f"TASK {n}\n{text}" for n, text in sorted(prompts.items())
    ) if len(prompts) > 1 else next(iter(prompts.values()))
    attempt.essay_task1 = essay1
    attempt.essay_task2 = essay2
    attempt.word_count_task1 = count_words(essay1)
    attempt.word_count_task2 = count_words(essay2)
    attempt.time_used_seconds = max(0, time_used)
    attempt.status = Attempt.SUBMITTED
    attempt.save()

    # AI marking. If anything goes wrong the attempt is already saved,
    # so the student never loses their writing.
    try:
        if task_number == "both":
            feedback1 = marking.mark_task(
                test_type, 1, prompts[1], essay1, attempt.word_count_task1)
            feedback2 = marking.mark_task(
                test_type, 2, prompts[2], essay2, attempt.word_count_task2)
            feedback = marking.combine_mock_feedback(feedback1, feedback2)
        else:
            number = int(task_number)
            essay = essay1 if number == 1 else essay2
            words = attempt.word_count_task1 if number == 1 else attempt.word_count_task2
            single = marking.mark_task(test_type, number, prompts[number], essay, words)
            feedback = {
                "overall_band": single["overall_band"],
                "criteria": single["criteria"],
                "tasks": {str(number): single},
            }
    except marking.MarkingError as exc:
        if str(exc) == "no_api_key":
            messages.warning(
                request,
                "Your writing is saved, but AI marking is off because no "
                "AI API key is set. Add GROQ_API_KEY or GEMINI_API_KEY "
                "in Render (Environment) "
                "or your local .env, then submit again to get marked.",
            )
        else:
            messages.error(
                request,
                f"Your writing is saved, but marking failed: {exc}",
            )
        return redirect("result", pk=attempt.pk)

    attempt.feedback = feedback
    attempt.overall_band = feedback["overall_band"]
    attempt.status = Attempt.MARKED
    attempt.save()
    return redirect("result", pk=attempt.pk)


@require_POST
def draft_save(request):
    """Autosave endpoint used by exam.js while writing."""
    try:
        data = json.loads(request.body.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"error": "bad json"}, status=400)

    attempt = None
    if data.get("attempt_id"):
        attempt = Attempt.objects.filter(
            pk=data["attempt_id"], status=Attempt.DRAFT).first()
    if attempt is None:
        attempt = Attempt(status=Attempt.DRAFT)

    attempt.mode = data.get("mode", Attempt.PRACTICE)
    attempt.test_type = data.get("test_type", Attempt.ACADEMIC)
    attempt.task_number = str(data.get("task_number", "2"))
    attempt.prompt_title = str(data.get("prompt_title", ""))[:200]
    attempt.prompt_text = str(data.get("prompt_text", ""))
    attempt.essay_task1 = str(data.get("essay_task1", ""))
    attempt.essay_task2 = str(data.get("essay_task2", ""))
    attempt.word_count_task1 = count_words(attempt.essay_task1)
    attempt.word_count_task2 = count_words(attempt.essay_task2)
    try:
        attempt.time_used_seconds = max(0, int(data.get("time_used_seconds", 0)))
    except (TypeError, ValueError):
        pass
    attempt.save()
    return JsonResponse({"attempt_id": attempt.pk})


# ---------------------------------------------------------------- results etc

def result(request, pk):
    attempt = get_object_or_404(Attempt, pk=pk)
    task_results = []
    if attempt.feedback:
        essays = {1: attempt.essay_task1, 2: attempt.essay_task2}
        words = {1: attempt.word_count_task1, 2: attempt.word_count_task2}
        for number_text, feedback in sorted(attempt.feedback.get("tasks", {}).items()):
            number = int(number_text)
            task_results.append({
                "number": number,
                "feedback": feedback,
                "essay": essays.get(number, ""),
                "word_count": words.get(number, 0),
                "criteria_rows": [
                    {
                        "label": label,
                        "band": feedback["criteria"][key]["band"],
                        "reason": feedback["criteria"][key]["reason"],
                    }
                    for key, label in marking.CRITERIA
                ],
            })
    overall_criteria = []
    if attempt.feedback and attempt.task_number == "both":
        overall_criteria = [
            {"label": label, "band": attempt.feedback["criteria"][key]["band"]}
            for key, label in marking.CRITERIA
        ]
    return render(request, "writing/result.html", {
        "attempt": attempt,
        "task_results": task_results,
        "overall_criteria": overall_criteria,
        "ai_ready": marking.ai_ready(),
    })


def history(request):
    attempts = Attempt.objects.exclude(status=Attempt.DRAFT)
    return render(request, "writing/history.html", {"attempts": attempts})


@require_POST
def delete_attempt(request, pk):
    attempt = get_object_or_404(Attempt, pk=pk)
    attempt.delete()
    messages.success(request, "Attempt deleted.")
    return redirect("history")


def settings_page(request):
    user_settings = UserSettings.load()
    if request.method == "POST":
        try:
            target = float(request.POST.get("target_band", ""))
        except ValueError:
            target = None
        if target is not None and 0 <= target <= 9:
            user_settings.target_band = round(target * 2) / 2
            user_settings.save()
            messages.success(request, "Target band saved.")
            return redirect("settings")
        messages.error(request, "Please enter a band between 0 and 9.")
    return render(request, "writing/settings.html", {
        "target_band": user_settings.target_band,
        "ai_ready": marking.ai_ready(),
        "gemini_model": settings.GEMINI_MODEL,
        "groq_ready": bool(settings.GROQ_API_KEY),
        "groq_model": settings.GROQ_MODEL,
        "gemini_ready": bool(settings.GEMINI_API_KEY),
        "openrouter_ready": bool(settings.OPENROUTER_API_KEY),
        "openrouter_model": settings.OPENROUTER_MODEL,
        "pin_enabled": bool(settings.APP_PIN),
    })


def pin_login(request):
    if not settings.APP_PIN:
        return redirect("dashboard")
    error = ""
    if request.method == "POST":
        if pin_matches(request.POST.get("pin", "")):
            request.session["pin_ok"] = True
            next_url = request.POST.get("next") or request.GET.get("next") or "/"
            if not next_url.startswith("/"):
                next_url = "/"
            return redirect(next_url)
        error = "Wrong PIN. Try again."
    return render(request, "writing/pin_login.html", {
        "error": error,
        "next": request.GET.get("next", "/"),
    })
