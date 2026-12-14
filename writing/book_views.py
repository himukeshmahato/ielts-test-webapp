"""Personal book-based practice; no publisher material is bundled or uploaded.

PDF/audio stay in the browser. Only text submitted explicitly for AI writing
assessment uses the existing authenticated evaluation workflow.
"""
from django.contrib.auth.decorators import login_required
from django.http import Http404, HttpResponseBadRequest
from django.shortcuts import render
from .models import Attempt
from .views import _handle_submit, _marking_chain
from . import marking, skills

# PDF page numbers (not printed page numbers) checked against the supplied
# editions. Other editions can be opened at a page chosen by the learner.
PAGE_HINTS = {
    19: {
        1: (9, 15, 29, 30, 31, 119, 120),
        2: (32, 39, 51, 52, 53, 121, 122),
        3: (54, 61, 74, 75, 76, 123, 124),
        4: (77, 83, 95, 96, 97, 125, 126),
    },
    21: {
        1: (11, 17, 30, 31, 32, 118, 119),
        2: (33, 39, 52, 53, 54, 120, 121),
        3: (55, 61, 73, 74, 75, 122, 123),
        4: (76, 82, 95, 96, 97, 124, 125),
    },
}
SKILLS = ("listening", "reading", "writing", "speaking")


@login_required
def books(request):
    return render(request, "writing/books.html", {
        "books": range(21, 0, -1), "tests": range(1, 5), "skills": SKILLS,
        "pack_key": f"ielts-book-pack-v1:{request.user.pk}",
    })


@login_required
def book_exam(request, book, test_id, skill):
    if book not in range(1, 22) or test_id not in range(1, 5) or skill not in SKILLS:
        raise Http404
    mode = request.GET.get("mode", "simulation")
    if mode not in ("simulation", "practice"):
        mode = "simulation"
    printed_test = test_id + 4 if book == 12 else test_id
    title = f"Cambridge IELTS {book} / Test {printed_test}"
    hint = PAGE_HINTS.get(book, {}).get(test_id)
    pages = dict(zip(("listening", "reading", "writing", "task2", "speaking",
                      "listening_key", "reading_key"), hint)) if hint else {}
    context = {
        "book": book, "test_id": test_id, "skill": skill, "title": title,
        "mode": mode, "pages": pages,
        "page": pages.get(skill, 1),
        "key_page": pages.get(skill + "_key", 1),
        "minutes": {"listening": 30, "reading": 60, "writing": 60, "speaking": 14}[skill],
        "numbers": range(1, 41),
        "storage_key": f"ielts-books-v1:{request.user.pk}:{book}:{test_id}:{skill}:{mode}",
        "pack_key": f"ielts-book-pack-v1:{request.user.pk}",
    }
    if request.method == "POST":
        if skill == "writing":
            task = request.POST.get("task_number", "2")
            if task not in ("1", "2", "both"):
                return HttpResponseBadRequest("Invalid writing task")
            requested = (1, 2) if task == "both" else (int(task),)
            prompts = {}
            for number in requested:
                prompt = request.POST.get(f"prompt{number}", "").strip()
                essay = request.POST.get(f"essay_task{number}", "").strip()
                if not prompt or not essay or len(prompt) > 12000 or len(essay) > 15000:
                    return HttpResponseBadRequest("Supply the question and essay for each selected task (within length limits).")
                if number == 1:
                    prompt += "\n\nReference chart/process/map facts supplied by learner:\n"
                    prompt += request.POST.get("chart_data", "").strip()[:12000] or (
                        "Not supplied. Do not invent values or claim to verify accuracy against an unseen diagram."
                    )
                prompts[number] = prompt
            return _handle_submit(request, Attempt.ACADEMIC,
                                  Attempt.PRACTICE if task != "both" else Attempt.MOCK,
                                  task, title + " — private writing", prompts)
        if skill == "speaking":
            prompt = request.POST.get("speaking_prompt", "").strip()
            answer = request.POST.get("speaking_answer", "").strip()
            if not prompt or not answer or len(prompt) > 12000 or len(answer) > 24000:
                return HttpResponseBadRequest("Supply the speaking questions and transcript (within length limits).")
            # The model cannot infer acoustic pronunciation from text.
            exam = {"part1": [], "part2": {"topic": prompt}, "part3": []}
            try:
                context["speaking_feedback"] = skills.evaluate_speaking(
                    exam, {"part1": [], "part2": answer, "part3": []},
                    _marking_chain(request))
            except marking.MarkingError:
                context["error"] = "AI evaluation unavailable. Your local draft is preserved. Check AI settings and retry."
            context["speaking_prompt"] = prompt
            context["speaking_answer"] = answer
        else:
            return HttpResponseBadRequest("Mark objective tests in the browser.")
    return render(request, "writing/book_exam.html", context)
