import json
import re
from datetime import timedelta

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model, login
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import Http404, HttpResponse, HttpResponseRedirect, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from . import marking, questions, skills, original_bank
from .diagrams import render_diagram
from .forms import AIProviderForm, ProfileForm, RegisterForm
from .middleware import pin_matches
from .models import AIProvider, Attempt, FullTest, UserSettings

User = get_user_model()


def count_words(text):
    return len((text or "").split())


# ------------------------------------------------------------------- public

def healthz(request):
    """Tiny public health check. The keep-alive ping hits this
    every 10 minutes so the free Render service does not sleep,
    and uptime checks can tell the site is really up."""
    return HttpResponse("ok", content_type="text/plain")


def landing(request):
    """Front page for visitors. Logged-in users go straight to work."""
    if request.user.is_authenticated:
        return redirect("dashboard")
    return render(request, "writing/landing.html")


def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            # Before login existed this was a single-user app, so old
            # attempts have no owner. The very first account created
            # claims them instead of losing that history.
            is_first_user = not User.objects.exists()
            user = form.save()
            if is_first_user:
                claimed = Attempt.objects.filter(user__isnull=True).update(user=user)
                legacy = UserSettings.objects.filter(user__isnull=True).first()
                if legacy is not None:
                    legacy.user = user
                    legacy.save(update_fields=["user"])
                if claimed:
                    messages.success(
                        request,
                        f"Welcome! Your {claimed} earlier attempt(s) were "
                        "moved into this account.",
                    )
            login(request, user)
            return redirect("dashboard")
    else:
        form = RegisterForm()
    return render(request, "writing/register.html", {"form": form})


# ---------------------------------------------------------------- dashboard

# One short, practical tip per criterion, shown for the weakest one.
CRITERION_TIPS = {
    "task_response": (
        "Answer every part of the question and state your position "
        "clearly in the introduction and conclusion."
    ),
    "coherence_cohesion": (
        "Use one main idea per paragraph, with a clear topic sentence "
        "and linking words that show the logic (however, as a result...)."
    ),
    "lexical_resource": (
        "Learn topic vocabulary in phrases, not single words, and avoid "
        "repeating the same word in every sentence."
    ),
    "grammar": (
        "Mix sentence types (simple, complex, conditional) and check "
        "verb tenses and articles before you submit."
    ),
}


def _streak_days(attempts):
    """Consecutive days with a submitted attempt, ending today/yesterday.

    Counting yesterday too means the streak does not look broken just
    because today's writing has not happened yet.
    """
    days = {timezone.localtime(a.created_at).date() for a in attempts}
    today = timezone.localdate()
    start = today if today in days else today - timedelta(days=1)
    streak = 0
    while start - timedelta(days=streak) in days:
        streak += 1
    return streak


def _criteria_averages(marked):
    """Average band per marking criterion across marked attempts."""
    totals = {key: [] for key, _label in marking.CRITERIA}
    for attempt in marked:
        criteria = (attempt.feedback or {}).get("criteria") or {}
        for key, _label in marking.CRITERIA:
            band = (criteria.get(key) or {}).get("band")
            if band is not None:
                totals[key].append(band)
    rows = []
    for key, label in marking.CRITERIA:
        values = totals[key]
        rows.append({
            "key": key,
            "label": label,
            "average": round(sum(values) / len(values), 1) if values else None,
        })
    return rows


def _achievements(attempts, marked, streak, total_words):
    """Simple badges, computed fresh from the attempts each time.

    Nothing is stored: if the numbers say you earned it, you have it.
    """
    bands = [a.overall_band for a in marked if a.overall_band is not None]
    # Distinct mock tests attempted, from titles like "Mock Test 7 ...".
    mock_numbers = set()
    original_numbers = set()
    for attempt in attempts:
        if attempt.mode == Attempt.MOCK:
            match = re.match(r"Mock Test (\d+)", attempt.prompt_title or "")
            if match:
                mock_numbers.add(int(match.group(1)))
            original = re.match(r"Practice Book (\d{2}) · Test ([1-4]):", attempt.prompt_title or "")
            if original:
                test_id = 1000 + int(original.group(1)) * 10 + int(original.group(2))
                if test_id in original_bank.TEST_IDS:
                    original_numbers.add(test_id)
    total_mocks = len(questions.MOCKS)

    def badge(name, description, earned, progress=""):
        return {"name": name, "description": description,
                "earned": earned, "progress": progress}

    return [
        badge("First essay", "Submit your first attempt",
              len(attempts) >= 1, f"{min(len(attempts), 1)}/1"),
        badge("Getting going", "Submit 5 attempts",
              len(attempts) >= 5, f"{min(len(attempts), 5)}/5"),
        badge("Regular writer", "Submit 10 attempts",
              len(attempts) >= 10, f"{min(len(attempts), 10)}/10"),
        badge("Mock marathon", f"Attempt all {total_mocks} mock tests",
              len(mock_numbers) >= total_mocks,
              f"{len(mock_numbers)}/{total_mocks}"),
        badge("Practice book explorer", "Complete Writing in all 80 original tests",
              len(original_numbers) == 80, f"{len(original_numbers)}/80"),
        badge("Band 6.5+", "Score band 6.5 or higher",
              bool(bands) and max(bands) >= 6.5),
        badge("Band 7.0+", "Score band 7.0 or higher",
              bool(bands) and max(bands) >= 7.0),
        badge("7-day streak", "Write on 7 days in a row",
              streak >= 7, f"{min(streak, 7)}/7 days"),
        badge("10,000 words", "Write 10,000 words in total",
              total_words >= 10000, f"{total_words:,}/10,000"),
    ]


@login_required
def dashboard(request):
    mine = Attempt.objects.filter(user=request.user)
    submitted = list(mine.exclude(status=Attempt.DRAFT))
    marked = [a for a in submitted
              if a.status == Attempt.MARKED and a.overall_band is not None]
    bands = [a.overall_band for a in marked]  # newest first (model ordering)

    stats = {
        "attempts": len(marked),
        "latest": bands[0] if bands else None,
        "average": round(sum(bands) / len(bands), 1) if bands else None,
        "best": max(bands) if bands else None,
    }
    user_settings = UserSettings.load(request.user)

    # --- analytics ---------------------------------------------------
    streak = _streak_days(submitted)
    today = timezone.localdate()
    week_start = today - timedelta(days=today.weekday())  # Monday
    this_week = sum(
        1 for a in submitted
        if timezone.localtime(a.created_at).date() >= week_start
    )
    weekly_goal = user_settings.weekly_goal or 1
    criteria_rows = _criteria_averages(marked)
    scored = [row for row in criteria_rows if row["average"] is not None]
    weakest = min(scored, key=lambda row: row["average"]) if scored else None
    if weakest:
        weakest = {**weakest, "tip": CRITERION_TIPS[weakest["key"]]}

    total_words = sum(a.total_words for a in submitted)
    total_seconds = sum(a.time_used_seconds for a in submitted)
    hours, minutes = divmod(total_seconds // 60, 60)
    time_practised = f"{hours}h {minutes:02d}m" if hours else f"{minutes}m"

    exam_days_left = None
    if user_settings.exam_date:
        exam_days_left = (user_settings.exam_date - today).days

    return render(request, "writing/dashboard.html", {
        "stats": stats,
        "target_band": user_settings.target_band,
        "exam_date": user_settings.exam_date,
        "exam_days_left": exam_days_left,
        "recent": submitted[:5],
        "chart_svg": _progress_chart(list(reversed(bands[:12])), user_settings.target_band),
        "ai_ready": _ai_ready(request.user),
        "streak": streak,
        "this_week": this_week,
        "weekly_goal": weekly_goal,
        "weekly_percent": min(100, round(this_week * 100 / weekly_goal)),
        "weekly_remaining": max(0, weekly_goal - this_week),
        "criteria_rows": criteria_rows,
        "weakest": weakest,
        "total_words": total_words,
        "time_practised": time_practised,
        "achievements": _achievements(submitted, marked, streak, total_words),
        "skill_overview": _skill_overview(request.user),
    })


def _skill_overview(user):
    """Latest band per skill + overall estimate, for the dashboard."""
    from .skill_views import _latest_bands  # avoid a circular import

    latest = _latest_bands(user)
    rows = [{
        "skill": skill,
        "label": skills.SKILL_META[skill]["label"],
        "color": skills.SKILL_META[skill]["color"],
        "band": latest[skill],
    } for skill in ("listening", "reading", "writing", "speaking")]
    done = [row["band"] for row in rows if row["band"] is not None]
    overall = round((sum(done) / len(done)) * 2) / 2 if len(done) == 4 else None
    return {"rows": rows, "overall": overall}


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
        f'font-size="11" fill="currentColor">{b:g}</text>'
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

@login_required
def mock_list(request):
    return render(request, "writing/mock_list.html", {"mocks": questions.MOCKS})


@login_required
def practice_list(request):
    all_questions = questions.practice_questions()
    selected_book = request.GET.get("book", "")
    if selected_book.isdigit():
        all_questions = [q for q in all_questions if q.get("book") == int(selected_book)]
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


@login_required
def exam_mock(request, mock_id):
    mock = questions.get_mock(mock_id)
    if mock is None:
        raise Http404("Mock test not found")
    full = None
    full_id = request.POST.get("full") or request.GET.get("full")
    if full_id and str(full_id).isdigit():
        full = FullTest.objects.filter(pk=full_id, user=request.user).first()
        if full is not None and full.test_id != mock_id:
            raise Http404("This writing test does not belong to the full test")
    if request.method == "POST":
        return _handle_submit(
            request,
            test_type=mock["test_type"],
            mode=Attempt.MOCK,
            task_number="both",
            prompt_title=f"{mock['title']}: {mock['task1']['title']} / {mock['task2']['title']}",
            prompts={1: questions.prompt_for_ai(mock["task1"]),
                     2: questions.prompt_for_ai(mock["task2"])},
            full=full,
        )
    return render(request, "writing/exam.html", {
        "heading": mock["title"],
        "test_type_label": "Academic" if mock["test_type"] == "academic" else "General Training",
        "tasks": [_task_context(1, mock["task1"]), _task_context(2, mock["task2"])],
        "duration_minutes": 60,
        "full": full,
        "draft_key": f"mock-{mock['id']}" + (f"-full-{full.pk}" if full else ""),
        "draft_meta": {
            "mode": Attempt.MOCK,
            "test_type": mock["test_type"],
            "task_number": "both",
            "prompt_title": f"{mock['title']}: {mock['task1']['title']} / {mock['task2']['title']}",
            "prompt_text": (
                f"TASK 1\n{questions.prompt_for_ai(mock['task1'])}\n\nTASK 2\n{questions.prompt_for_ai(mock['task2'])}"
            ),
        },
    })


@login_required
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
            prompts={number: questions.prompt_for_ai(question)},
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
            "prompt_text": questions.prompt_for_ai(question),
        },
    })


def _ai_ready(user):
    """True when marking can run for this user: a built-in key is set
    on the server, or the user added a provider of their own."""
    return marking.ai_ready() or user.ai_providers.exists()


def _marking_chain(request):
    """The provider chain for this user's next marking.

    Follows their Settings choice: Auto (their providers first, then
    the built-ins, falling back on failure) or one specific provider.
    If that provider has gone away since they picked it, Auto takes
    over and we tell them, instead of marking silently failing.
    """
    user_settings = UserSettings.load(request.user)
    providers, fell_back = marking.provider_chain(
        user_settings.ai_mode,
        list(request.user.ai_providers.all()),  # newest first (model ordering)
    )
    if fell_back:
        messages.info(
            request,
            "Your chosen AI provider is no longer available, so Auto "
            "was used instead. You can pick another in Settings.",
        )
    return providers


def _run_marking(request, attempt, prompts):
    """Mark a saved attempt with the AI and store the feedback.

    Shared by the submit flow and the "mark again" button. Returns True
    when marking succeeded. On failure the attempt stays saved as
    submitted and the user gets a clear message instead of an error page.
    """
    providers = _marking_chain(request)
    try:
        if attempt.task_number == "both":
            feedback1 = marking.mark_task(
                attempt.test_type, 1, prompts[1],
                attempt.essay_task1, attempt.word_count_task1,
                providers=providers)
            feedback2 = marking.mark_task(
                attempt.test_type, 2, prompts[2],
                attempt.essay_task2, attempt.word_count_task2,
                providers=providers)
            feedback = marking.combine_mock_feedback(feedback1, feedback2)
        else:
            number = int(attempt.task_number)
            essay = attempt.essay_task1 if number == 1 else attempt.essay_task2
            words = (attempt.word_count_task1 if number == 1
                     else attempt.word_count_task2)
            single = marking.mark_task(
                attempt.test_type, number, prompts[number], essay, words,
                providers=providers)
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
                "AI provider is available. Add your own provider in "
                "Settings, or ask the site owner to set a built-in key, "
                "then use the mark again button on the result page.",
            )
        else:
            messages.error(
                request,
                f"Your writing is saved, but marking failed: {exc} "
                "You can retry from the result page.",
            )
        return False

    attempt.feedback = feedback
    attempt.overall_band = feedback["overall_band"]
    attempt.status = Attempt.MARKED
    attempt.save()
    return True


def _handle_submit(request, test_type, mode, task_number, prompt_title, prompts, full=None):
    essay1 = request.POST.get("essay_task1", "").strip()
    essay2 = request.POST.get("essay_task2", "").strip()
    try:
        time_used = int(request.POST.get("time_used_seconds", 0))
    except ValueError:
        time_used = 0

    # Reuse the autosaved draft row if there is one, so history stays clean.
    # Scoped to this user, so nobody can submit into someone else's draft.
    attempt = None
    draft_id = request.POST.get("attempt_id")
    if draft_id:
        attempt = Attempt.objects.filter(
            pk=draft_id, user=request.user, status=Attempt.DRAFT).first()
    if attempt is None:
        attempt = Attempt(user=request.user)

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
    _run_marking(request, attempt, prompts)
    if full is not None:
        full.writing = attempt
        full.refresh_overall()
        full.save()
        from .skill_views import _next_full_step
        return _next_full_step(full)
    return redirect("result", pk=attempt.pk)


@login_required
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
            pk=data["attempt_id"], user=request.user,
            status=Attempt.DRAFT).first()
    if attempt is None:
        attempt = Attempt(user=request.user, status=Attempt.DRAFT)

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

@login_required
def result(request, pk):
    # Scoped to the owner: another user's attempt is simply not found.
    attempt = get_object_or_404(Attempt, pk=pk, user=request.user)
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
                "band9": (attempt.band9_answers or {}).get(str(number)),
                # One row per marking category, so the result page
                # can show the band, the descriptor behind it, and
                # the examiner's evidence for this answer.
                "criteria_rows": [
                    {
                        # Task 1 is marked on Task Achievement,
                        # Task 2 on Task Response (official names).
                        "label": (
                            ("Task Achievement" if number == 1
                             else "Task Response")
                            if key == "task_response" else label
                        ),
                        "band": feedback["criteria"][key]["band"],
                        "reason": feedback["criteria"][key].get("reason", ""),
                        "evidence": feedback["criteria"][key].get(
                            "evidence", ""),
                        "limiting_feature": feedback["criteria"][key].get(
                            "limiting_feature", ""),
                        "next_band_fix": feedback["criteria"][key].get(
                            "next_band_fix", ""),
                        "descriptor": marking.descriptor_summary(
                            key, feedback["criteria"][key]["band"]),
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
    band9_answers = attempt.band9_answers or {}
    return render(request, "writing/result.html", {
        "attempt": attempt,
        "task_results": task_results,
        "overall_criteria": overall_criteria,
        "ai_ready": _ai_ready(request.user),
        # For attempts that are saved but not marked yet, the essay
        # cards still offer the Band 9 button.
        "band9_task1": band9_answers.get("1"),
        "band9_task2": band9_answers.get("2"),
    })


def _stored_prompts(attempt):
    """Recover the original question text saved with the attempt.

    Mocks store both prompts as "TASK 1\\n...\\n\\nTASK 2\\n...";
    single-task practice stores the prompt as-is.
    """
    if attempt.task_number == "both":
        task1, _, task2 = attempt.prompt_text.partition("\n\nTASK 2\n")
        prompts = {1: task1.removeprefix("TASK 1\n"), 2: task2}
    else:
        prompts = {int(attempt.task_number): attempt.prompt_text}
    # Old attempts were saved without the diagram data; add the
    # exact figures back so marking and Band 9 can check them.
    return {
        number: questions.enrich_prompt(
            attempt.prompt_title, number, text)
        for number, text in prompts.items()
    }


@login_required
@require_POST
def remark(request, pk):
    """Re-run AI marking on an attempt that is already saved."""
    attempt = get_object_or_404(Attempt, pk=pk, user=request.user)
    if attempt.status == Attempt.DRAFT:
        messages.warning(request, "Finish and submit this attempt first.")
        return redirect("result", pk=attempt.pk)
    if _run_marking(request, attempt, _stored_prompts(attempt)):
        messages.success(request, "Marking updated.")
    return redirect("result", pk=attempt.pk)


@login_required
@require_POST
def band9(request, pk, task_number):
    """Rewrite one task's essay at band 9 level and save it.

    The result is stored on the attempt, so pressing the button
    again just shows the saved answer instead of calling (and
    paying for) the AI a second time. The small regenerate button
    sends regenerate=1 when a fresh version is really wanted.
    """
    attempt = get_object_or_404(Attempt, pk=pk, user=request.user)
    result_url = reverse("result", kwargs={"pk": attempt.pk})
    anchor = f"#band9-task-{task_number}"

    if task_number not in (1, 2) or attempt.status == Attempt.DRAFT:
        messages.warning(request, "Finish and submit this attempt first.")
        return redirect("result", pk=attempt.pk)

    essay = attempt.essay_task1 if task_number == 1 else attempt.essay_task2
    if not essay.strip():
        messages.warning(
            request, f"There is no Task {task_number} writing to upgrade.")
        return HttpResponseRedirect(result_url + anchor)

    saved = dict(attempt.band9_answers or {})
    if saved.get(str(task_number)) and request.POST.get("regenerate") != "1":
        return HttpResponseRedirect(result_url + anchor)

    prompts = _stored_prompts(attempt)
    try:
        upgraded = marking.band9_answer(
            attempt.test_type, task_number,
            prompts.get(task_number, attempt.prompt_text), essay,
            providers=_marking_chain(request))
    except marking.MarkingError as exc:
        if str(exc) == "no_api_key":
            messages.warning(
                request,
                "Band 9 answer needs an AI provider. Add your own "
                "provider in Settings, or ask the site owner to set "
                "a built-in key, then press the button again.",
            )
        else:
            messages.error(
                request,
                f"Could not write the Band 9 answer: {exc} "
                "Your writing and feedback are unchanged; try again.",
            )
        return HttpResponseRedirect(result_url + anchor)

    saved[str(task_number)] = upgraded
    attempt.band9_answers = saved
    attempt.save(update_fields=["band9_answers", "updated_at"])
    messages.success(
        request, f"Task {task_number} Band 9 answer is ready below.")
    return HttpResponseRedirect(result_url + anchor)


@login_required
def history(request):
    attempts = Attempt.objects.filter(user=request.user).exclude(
        status=Attempt.DRAFT)

    # Filters come from the form at the top of the history page.
    mode = request.GET.get("mode", "")
    task = request.GET.get("task", "")
    status = request.GET.get("status", "")
    search = request.GET.get("q", "").strip()
    if mode in (Attempt.MOCK, Attempt.PRACTICE):
        attempts = attempts.filter(mode=mode)
    if task in ("1", "2", "both"):
        attempts = attempts.filter(task_number=task)
    if status in (Attempt.SUBMITTED, Attempt.MARKED):
        attempts = attempts.filter(status=status)
    if search:
        attempts = attempts.filter(
            Q(prompt_title__icontains=search) | Q(prompt_text__icontains=search))

    return render(request, "writing/history.html", {
        "attempts": attempts,
        "filters": {"mode": mode, "task": task, "status": status, "q": search},
    })


@login_required
@require_POST
def delete_attempt(request, pk):
    attempt = get_object_or_404(Attempt, pk=pk, user=request.user)
    attempt.delete()
    messages.success(request, "Attempt deleted.")
    return redirect("history")


@login_required
def settings_page(request):
    user_settings = UserSettings.load(request.user)
    profile_form = ProfileForm(initial={
        "first_name": request.user.first_name,
        "target_band": user_settings.target_band,
        "exam_date": user_settings.exam_date,
        "weekly_goal": user_settings.weekly_goal,
    })
    provider_form = AIProviderForm()

    if request.method == "POST":
        # Three small forms share this page; "action" says which one
        # was submitted. No action means the profile form, as before.
        action = request.POST.get("action", "profile")
        if action == "add_provider":
            provider_form = AIProviderForm(request.POST)
            if provider_form.is_valid():
                provider = provider_form.save(commit=False)
                provider.user = request.user
                provider.save()
                messages.success(
                    request, f"AI provider \"{provider.name}\" added.")
                return redirect("settings")
        elif action == "ai_mode":
            choice = request.POST.get("ai_mode", "auto")
            if _valid_ai_mode(request.user, choice):
                user_settings.ai_mode = choice
                user_settings.save(update_fields=["ai_mode"])
                messages.success(request, "AI provider choice saved.")
                return redirect("settings")
            messages.error(
                request, "That AI provider is not available. "
                "Pick Auto or one of the listed providers.")
        else:
            profile_form = ProfileForm(request.POST)
            if profile_form.is_valid():
                request.user.first_name = profile_form.cleaned_data["first_name"]
                request.user.save(update_fields=["first_name"])
                user_settings.target_band = profile_form.cleaned_data["target_band"]
                user_settings.exam_date = profile_form.cleaned_data["exam_date"]
                user_settings.weekly_goal = profile_form.cleaned_data["weekly_goal"]
                user_settings.save()
                messages.success(request, "Settings saved.")
                return redirect("settings")

    my_providers = list(request.user.ai_providers.all())
    for provider in my_providers:
        provider.is_selected = user_settings.ai_mode == f"custom:{provider.pk}"

    return render(request, "writing/settings.html", {
        "form": profile_form,
        "provider_form": provider_form,
        "my_providers": my_providers,
        "ai_mode": user_settings.ai_mode,
        "builtin_providers": marking.builtin_status(),
        "target_band": user_settings.target_band,
        "ai_ready": _ai_ready(request.user),
        "gemini_model": settings.GEMINI_MODEL,
        "groq_ready": bool(settings.GROQ_API_KEY),
        "groq_model": settings.GROQ_MODEL,
        "gemini_ready": bool(settings.GEMINI_API_KEY),
        "openrouter_ready": bool(settings.OPENROUTER_API_KEY),
        "openrouter_model": settings.OPENROUTER_MODEL,
        "pin_enabled": bool(settings.APP_PIN),
    })


def _valid_ai_mode(user, choice):
    """A choice from the settings radio list: Auto, a built-in whose
    key is configured, or one of this user's own providers."""
    if choice == "auto":
        return True
    if choice.startswith("custom:"):
        provider_id = choice.removeprefix("custom:")
        return provider_id.isdigit() and user.ai_providers.filter(
            pk=provider_id).exists()
    return any(
        status["key"] == choice and status["configured"]
        for status in marking.builtin_status()
    )


@login_required
@require_POST
def delete_provider(request, pk):
    """Remove one of the user's own AI providers."""
    provider = get_object_or_404(AIProvider, pk=pk, user=request.user)
    name = provider.name
    provider.delete()
    # If marking was set to use exactly this provider, back to Auto.
    user_settings = UserSettings.load(request.user)
    if user_settings.ai_mode == f"custom:{pk}":
        user_settings.ai_mode = "auto"
        user_settings.save(update_fields=["ai_mode"])
    messages.success(request, f'AI provider "{name}" deleted.')
    return redirect("settings")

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
