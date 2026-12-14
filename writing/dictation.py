"""Sentence-level dictation and shadowing using the original Listening bank."""
import math
import re

from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import render
from django.views.decorators.cache import never_cache

from .original_bank import get_test

_SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-Z(\"'])")
_WORD = re.compile(r"[A-Za-z]+(?:['’\-][A-Za-z]+)*|\d+(?:[.,:]\d+)*")


def sentences_for_part(part):
    """Split authored dialogue into manageable, numbered listening sentences."""
    sentences = []
    for line in part.get("script", []):
        speaker = line.get("speaker", "")
        raw = line.get("text", "").strip()
        # Avoid splitting common title abbreviations.
        prepared = re.sub(r"\b(Dr|Mr|Mrs|Ms|Prof)\.", r"\1<DOT>", raw)
        for chunk in _SENTENCE_END.split(prepared):
            text = chunk.replace("<DOT>", ".").strip()
            if len(_WORD.findall(text)) >= 4:
                sentences.append({"speaker": speaker, "text": text})
    return sentences


def stage_sentences(test, part_number, stage_number):
    if not 1 <= part_number <= 4:
        raise Http404("Unknown Listening part.")
    lines = sentences_for_part(test["parts"][part_number - 1])
    stages = max(1, math.ceil(len(lines) / 10))
    if not 1 <= stage_number <= stages:
        raise Http404("Unknown dictation stage.")
    return lines[(stage_number - 1) * 10:stage_number * 10], stages


@login_required
@never_cache
def workshop(request):
    try:
        book = int(request.GET.get("book", "1"))
        number = int(request.GET.get("test", "1"))
        part = int(request.GET.get("part", "1"))
        stage = int(request.GET.get("stage", "1"))
    except (TypeError, ValueError):
        raise Http404("Invalid practice selection.")
    if not 1 <= book <= 20 or not 1 <= number <= 4:
        raise Http404("Unknown practice book.")
    test = get_test("listening", 1000 + book * 10 + number)
    if test is None:
        raise Http404("Listening content unavailable.")
    sentences, count = stage_sentences(test, part, stage)
    return render(request, "writing/dictation.html", {
        "book": book, "number": number, "part": part, "stage": stage,
        "books": range(1, 21), "tests": range(1, 5),
        "parts": range(1, 5), "stages": range(1, count + 1),
        "stage_count": count,
        "part_title": test["parts"][part - 1]["title"],
        "sentences": sentences,
        "total": len(sentences), "user_id": request.user.pk,
    })
