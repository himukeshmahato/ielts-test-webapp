"""AI marking with Groq, OpenRouter, Gemini, or the user's own provider.

On submit, each essay is sent to the AI with an examiner-style prompt
and we ask for strict JSON back. The parsed result is stored on the
Attempt so the result page never has to call the API again.

Only the standard library is used (urllib), so requirements stay small.
"""

import json
import re
import time
import urllib.error
import urllib.request

from django.conf import settings

GEMINI_URL = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    "{model}:generateContent"
)
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

CRITERIA = [
    ("task_response", "Task Response / Achievement"),
    ("coherence_cohesion", "Coherence and Cohesion"),
    ("lexical_resource", "Lexical Resource"),
    ("grammar", "Grammatical Range and Accuracy"),
]

# Short plain-English summaries of the public IELTS Writing band
# descriptors (updated May 2023), one per criterion and whole band.
# Shown on the result page so the student can inspect why each
# category got its band. Paraphrased, not the official wording.
DESCRIPTOR_SUMMARIES = {
    "task_response": {
        9: "Task fully answered in depth; ideas fully developed and supported.",
        8: "Task answered well; ideas well developed, only occasional lapses.",
        7: "Main parts answered; clear position or overview, some ideas could be fuller or more precise.",
        6: "Main parts answered but unevenly; some ideas underdeveloped or unclear.",
        5: "Task only partly answered; position or overview weak, ideas limited.",
        4: "Task tackled in a minimal way; ideas hard to identify or weakly supported.",
    },
    "coherence_cohesion": {
        9: "Effortless to follow; linking rarely attracts attention; skilful paragraphing.",
        8: "Easy to follow; ideas logically sequenced and linking well managed.",
        7: "Clear progression; linking used flexibly with some inaccuracy or over/under-use.",
        6: "Clear overall progression, but linking can be faulty or mechanical.",
        5: "Organisation is there but not fully logical; sentences not fluently linked.",
        4: "Ideas not arranged coherently; no clear progression.",
    },
    "lexical_resource": {
        9: "Wide vocabulary used precisely and naturally; errors extremely rare.",
        8: "Wide vocabulary used skilfully for precise meaning; occasional inaccuracies.",
        7: "Enough range for some flexibility; some less common words, a few errors.",
        6: "Adequate vocabulary; meaning clear despite limited range or precision.",
        5: "Limited vocabulary; repetition and word-choice lapses are frequent.",
        4: "Basic, repetitive vocabulary; errors may impede meaning.",
    },
    "grammar": {
        9: "Wide range of structures with full control; errors extremely rare.",
        8: "Wide range used accurately; most sentences error-free.",
        7: "Variety of complex structures; error-free sentences are frequent.",
        6: "Mix of simple and complex sentences; errors rarely block meaning.",
        5: "Limited, repetitive structures; complex sentences often faulty.",
        4: "Very limited structures; frequent errors may impede meaning.",
    },
}


def descriptor_summary(criterion_key, band):
    """Plain-English descriptor for one criterion band, for display.

    Half bands sit between two whole-band descriptors, so both are
    named. Bands under 4 share one honest summary.
    """
    if band is None:
        return ""
    summaries = DESCRIPTOR_SUMMARIES.get(criterion_key, {})
    if band < 4:
        return "Below Band 4: the answer does not yet meet the basic descriptor for this category."
    lower = int(band)
    if band == lower:
        return summaries.get(lower, "")
    return (
        f"Between Band {lower} and Band {lower + 1}: "
        f"{summaries.get(lower, '')} "
        f"Not yet fully: {summaries.get(lower + 1, '')}"
    ).strip()


class MarkingError(Exception):
    """Raised when marking cannot be done; the attempt is still saved."""


def _examiner_prompt(test_type, task_number, prompt_text, essay, word_count):
    """Build the examiner prompt.

    The marking guidance below is our own summary of the public
    IELTS Writing band descriptors (updated May 2023): four criteria
    worth 25% each, scored independently in whole and half bands.
    The anchors are paraphrased, not copied, and they exist to keep
    the AI strict and consistent instead of generous.
    """
    min_words = 150 if task_number == 1 else 250
    is_letter = test_type == "general" and task_number == 1
    task_name = "Task 1 (letter)" if is_letter else f"Task {task_number}"
    first_criterion = (
        "Task Achievement" if task_number == 1 else "Task Response"
    )

    # What "answering the task" means differs per task type, so the
    # examiner gets the checks that apply to this essay only.
    if is_letter:
        task_checks = """- Every bullet point in the letter task is covered and developed.
- The purpose of the letter is clear from the start.
- Tone is consistent and appropriate for the reader (formal, semi-formal or informal as the situation needs), and the opening and closing fit that tone."""
    elif task_number == 1:
        task_checks = """- The introduction paraphrases the question instead of copying it.
- There is a clear overview of the main trends/differences. NO overview caps Task Achievement at band 5, however good the rest is.
- Key features are selected and supported with data; comparisons are made where relevant.
- Check every figure and ranking against the diagram data given with the question. A wrong overview (for example naming the wrong highest/lowest series) or invented figures cap Task Achievement, however good the language is. Reasonable approximations read from a graph are acceptable.
- No personal opinion and no conclusion beyond summarising the information."""
    else:
        task_checks = """- Every part of the question is answered (e.g. both views, or problem AND solution).
- The writer's position is clear throughout where the question asks for one, and the conclusion matches it.
- Main ideas are extended with explanation and/or examples, not just listed."""

    return f"""You are an expert certified IELTS Writing examiner. Mark the essay below exactly as an official examiner would, using the public IELTS Writing band descriptors (updated May 2023).

Test type: {"General Training" if test_type == "general" else "Academic"}
Task: {task_name} (minimum {min_words} words; this essay has {word_count} words)

Question:
{prompt_text}

Student's essay:
\"\"\"
{essay}
\"\"\"

HOW TO SCORE
- Four criteria, each worth 25%, scored independently in whole or half bands from 0 to 9: {first_criterion}, Coherence and Cohesion, Lexical Resource, Grammatical Range and Accuracy.
- The task band is the average of the four criteria, rounded to the nearest 0.5.
- Be accurate, not generous and not harsh. Judge only against the descriptors below, not against what a typical candidate writes: an excellent, error-free essay must be able to reach band 8 or 9, and a weak one must stay low. Award the band whose description best fits the essay; if it sits between two bands, use the half band.
- A script must fully fit the positive features of a band descriptor to get that band. Negative, limiting features (for example no overview, faulty linking, repetitive vocabulary, frequent grammar errors) cap the band even when other parts are strong. Name the limiting feature in your feedback.
- Half bands (6.5, 7.5) mean the essay sits between two whole-band descriptors: it fully meets the lower one and meets some, but not all, of the higher one.
- Judge only what is on the page. Do not reward effort, handwriting-style presentation, or ideas the writer probably meant but did not write.

BAND ANCHORS (use these to calibrate each criterion)
{first_criterion}:
- Band 9: prompt explored in depth; fully developed position/overview; ideas fully extended and supported.
- Band 8: prompt sufficiently addressed; ideas well extended and supported; only occasional lapses.
- Band 7: main parts appropriately addressed; clear, developed position (Task 2) / clear overview with main trends identified (Academic Task 1) / all bullet points covered in an appropriate tone (letter); some over-generalisation or lack of precision is allowed.
- Band 6: main parts addressed but unevenly; relevant position, but the conclusion may be unclear or repetitive; overview attempted (Task 1); ideas sometimes underdeveloped.
- Band 5: only partially addressed; position unclear or not fully developed; limited idea development; overview missing or inaccurate; data or bullet points inadequately covered.
- Band 4: minimal response; position hard to identify; ideas few, weak or irrelevant.
- Below 4: largely off-topic or unrelated to the task.

Coherence and Cohesion:
- Band 9: effortless to follow; cohesion rarely attracts attention; skilful paragraphing.
- Band 8: logical sequencing; cohesion well managed; paragraphing sufficient and appropriate.
- Band 7: clear progression; a range of cohesive devices used flexibly, with some inaccuracy or overuse; each paragraph has a clear central topic.
- Band 6: overall progression clear, but linking may be faulty or mechanical; referencing weak or repetitive; paragraphing not always logical.
- Band 5: organisation evident but not wholly logical; cohesive devices inadequate or inaccurate; paragraphing inadequate.
- Band 4: ideas not arranged coherently; only basic linking.

Lexical Resource:
- Band 9: wide range used precisely and naturally; rare minor slips only.
- Band 8: wide range; less common items used skilfully; occasional inaccuracy.
- Band 7: sufficient range; some less common or idiomatic items with awareness of style and collocation; occasional errors that do not impede meaning.
- Band 6: adequate range; some attempts at less common words, with inaccuracy; spelling and word-formation errors present but meaning stays clear.
- Band 5: limited range; repetitive wording; noticeable spelling/word-formation errors that may strain meaning.
- Band 4: basic vocabulary only; errors impede meaning.

Grammatical Range and Accuracy:
- Band 9: full range of structures with full control; rare slips only.
- Band 8: wide range; the majority of sentences are error-free; occasional errors.
- Band 7: a variety of complex structures; frequent error-free sentences; some errors persist.
- Band 6: a mix of simple and complex forms with limited accuracy; errors rarely block meaning.
- Band 5: limited range; attempts at complex sentences are faulty; frequent errors may cause difficulty for the reader.
- Band 4: very limited structures; errors predominate.

TASK-SPECIFIC CHECKS FOR THIS ESSAY
{task_checks}

CALIBRATION - DO NOT INVENT FAULTS
- Grammar: band 7 needs a variety of complex structures with frequent error-free sentences; band 8 needs a wide range with the majority of sentences error-free. Rare structures such as inversion are NOT required at any band. If you cannot quote a real grammar error, do not give grammar band 6 or below for "limited range" alone when complex sentences are used accurately.
- Coherence: common linking phrases are not automatically "mechanical". Only cap this category when linking is repetitive, inaccurate, or the progression is genuinely hard to follow.
- Vocabulary: standard academic phrases are fine when collocation is precise. Only cap this category for real repetition, imprecision, or errors you can quote.
- If the limiting feature you name is minor, the band must still reflect that: a minor lapse is what bands 8 and 9 allow.

PENALTIES AND RULES
- Under the minimum word count ({min_words}): lower {first_criterion} accordingly and say so.
- Wording copied from the question is not the student's own language; ignore it when judging vocabulary and grammar.
- Memorised or off-topic material is penalised in {first_criterion}.
- Bullet points or notes instead of full paragraphs are penalised in Coherence and Cohesion.
- Irrelevant content earns no credit for language range.
- An empty or completely off-topic essay gets low bands across all criteria.

Reply with ONLY a JSON object, no markdown, no extra text, in exactly this shape:
{{
  "overall_band": 6.5,
  "criteria": {{
    "task_response": {{"band": 6.5, "reason": "why this band, in band-descriptor terms", "evidence": "short quote or specific observation from the essay", "limiting_feature": "the main negative feature that caps this band", "next_band_fix": "the one change that would move this category up"}},
    "coherence_cohesion": {{"band": 6.0, "reason": "why this band, in band-descriptor terms", "evidence": "short quote or specific observation from the essay", "limiting_feature": "the main negative feature that caps this band", "next_band_fix": "the one change that would move this category up"}},
    "lexical_resource": {{"band": 6.5, "reason": "why this band, in band-descriptor terms", "evidence": "short quote or specific observation from the essay", "limiting_feature": "the main negative feature that caps this band", "next_band_fix": "the one change that would move this category up"}},
    "grammar": {{"band": 6.0, "reason": "why this band, in band-descriptor terms", "evidence": "short quote or specific observation from the essay", "limiting_feature": "the main negative feature that caps this band", "next_band_fix": "the one change that would move this category up"}}
  }},
  "summary": "short overall examiner comment, 2-3 sentences",
  "strengths": ["specific strength", "specific strength"],
  "priority_fixes": ["fix with the biggest band impact first", "second fix"],
  "checklist": [
    {{"item": "Clear overview / position", "status": "pass", "evidence": "short quote or observation"}},
    {{"item": "All parts of the question answered", "status": "needs_work", "evidence": "what is missing"}},
    {{"item": "Paragraphing and linking words", "status": "pass", "evidence": "..."}},
    {{"item": "Range of vocabulary", "status": "needs_work", "evidence": "..."}},
    {{"item": "Range of sentence structures", "status": "pass", "evidence": "..."}},
    {{"item": "Word count", "status": "pass", "evidence": "..."}}
  ],
  "corrections": [
    {{"original": "exact sentence or phrase from the essay with an error",
      "corrected": "corrected version",
      "note": "brief explanation"}}
  ],
  "vocabulary_suggestions": [
    {{"instead_of": "word or phrase used", "try": "better alternative", "example": "short example sentence"}}
  ]
}}

Rules for the reply:
- Bands must be numbers from 0 to 9 in steps of 0.5, and overall_band must be the average of the four criteria rounded to the nearest 0.5.
- For every criterion: "reason" explains the band using the descriptor language above, "evidence" quotes or points to something specific in this essay, "limiting_feature" names the main negative feature capping the band (write "none" only at band 9), and "next_band_fix" gives one concrete change, with a short example from the essay where possible, that would raise this category.
- Give 2-4 strengths, 2-4 priority_fixes ordered by band impact (biggest first), exactly the 6 checklist items above (status is "pass" or "needs_work", evidence quoted or specific), up to 6 corrections taken from the student's real sentences, and up to 5 vocabulary suggestions."""

def _call_gemini(prompt):
    """One generateContent call. Returns the model's text reply."""
    url = GEMINI_URL.format(model=settings.GEMINI_MODEL)
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.4,
            "responseMimeType": "application/json",
        },
    }
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "User-Agent": "IELTS-Writing-Practice/1.0",
            # Key goes in a header, not the URL, so it stays out of logs.
            "x-goog-api-key": settings.GEMINI_API_KEY,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="ignore")[:300]
        raise MarkingError(f"Gemini API error ({exc.code}): {detail}") from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        raise MarkingError(f"Could not reach the Gemini API: {exc}") from exc

    try:
        parts = data["candidates"][0]["content"]["parts"]
        return "".join(part.get("text", "") for part in parts)
    except (KeyError, IndexError, TypeError) as exc:
        raise MarkingError("Gemini returned an unexpected response.") from exc


def _call_groq(prompt):
    """One chat completion call to Groq (OpenAI-compatible API)."""
    payload = {
        "model": settings.GROQ_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.4,
        "response_format": {"type": "json_object"},
    }
    request = urllib.request.Request(
        GROQ_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "User-Agent": "IELTS-Writing-Practice/1.0",
            "Authorization": f"Bearer {settings.GROQ_API_KEY}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="ignore")[:300]
        raise MarkingError(f"Groq API error ({exc.code}): {detail}") from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        raise MarkingError(f"Could not reach the Groq API: {exc}") from exc

    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise MarkingError("Groq returned an unexpected response.") from exc


def _call_openrouter(prompt):
    """One chat completion call to OpenRouter (OpenAI-compatible)."""
    payload = {
        "model": settings.OPENROUTER_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.4,
    }
    request = urllib.request.Request(
        OPENROUTER_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "User-Agent": "IELTS-Writing-Practice/1.0",
            "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
            "X-Title": "IELTS Writing Practice",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="ignore")[:300]
        raise MarkingError(f"OpenRouter API error ({exc.code}): {detail}") from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        raise MarkingError(f"Could not reach the OpenRouter API: {exc}") from exc

    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise MarkingError("OpenRouter returned an unexpected response.") from exc


def _call_custom(prompt, name, base_url, api_key, model):
    """One chat completion call to a user's own AI provider.

    Any OpenAI-compatible endpoint works. The base URL is the API
    root (e.g. https://api.example.com/v1); if the user pasted the
    full .../chat/completions URL instead, use it as-is.
    """
    url = base_url.rstrip("/")
    if not url.endswith("/chat/completions"):
        url = f"{url}/chat/completions"
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.4,
    }
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "User-Agent": "IELTS-Writing-Practice/1.0",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="ignore")[:300]
        raise MarkingError(f"{name} API error ({exc.code}): {detail}") from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        raise MarkingError(f"Could not reach the {name} API: {exc}") from exc

    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise MarkingError(f"{name} returned an unexpected response.") from exc


# Built-in providers, best first. The keys come from the environment
# (Render / .env); users can add their own providers on top of these.
BUILTIN_PROVIDERS = [
    ("groq", "Groq", "GROQ_API_KEY", _call_groq),
    ("openrouter", "OpenRouter", "OPENROUTER_API_KEY", _call_openrouter),
    ("gemini", "Gemini", "GEMINI_API_KEY", _call_gemini),
]


def builtin_status():
    """Which built-in providers have a key configured, in order."""
    return [
        {"key": key, "label": label, "configured": bool(getattr(settings, env))}
        for key, label, env, _call in BUILTIN_PROVIDERS
    ]


def ai_ready():
    """True when at least one built-in AI provider key is configured."""
    return any(status["configured"] for status in builtin_status())


def _builtin_chain():
    """Configured built-in providers as (name, call) pairs, best first.

    AI_PROVIDER=gemini/groq in the environment forces one to the front,
    as before.
    """
    available = [
        (key, call)
        for key, _label, env, call in BUILTIN_PROVIDERS
        if getattr(settings, env)
    ]
    wanted = (settings.AI_PROVIDER or "auto").lower()
    names = [name for name, _call in available]
    if wanted in names:
        available.insert(0, available.pop(names.index(wanted)))
    return available


def provider_chain(ai_mode="auto", custom_providers=()):
    """Work out which providers to try for one marking, in order.

    Returns (providers, fell_back): providers is a list of
    (name, call) pairs and fell_back is True when the user picked a
    specific provider that no longer exists (deleted custom provider
    or a built-in whose key was removed), so Auto took over instead.

    Auto tries the user's own providers first (in the order given,
    newest first from the views), then Groq, OpenRouter, Gemini -
    whichever are configured - falling back whenever one fails.
    A specific choice uses only that provider.
    """
    customs = [
        (
            provider.name,
            # Bind this provider now, not whichever the loop ends on.
            lambda prompt, p=provider: _call_custom(
                prompt, p.name, p.base_url, p.api_key, p.model),
        )
        for provider in custom_providers
    ]
    builtins = _builtin_chain()
    auto_chain = customs + builtins

    mode = (ai_mode or "auto").strip().lower()
    if mode == "auto":
        return auto_chain, False
    if mode.startswith("custom:"):
        wanted_id = mode.removeprefix("custom:")
        for provider, entry in zip(custom_providers, customs):
            if str(provider.pk) == wanted_id:
                return [entry], False
        return auto_chain, True
    for entry in builtins:
        if entry[0] == mode:
            return [entry], False
    # Picked a built-in whose key is not set (or an unknown value).
    return auto_chain, True


def _call_ai(prompt, providers=None):
    """Try each provider in the chain; fall back to the next on error.

    A busy provider (503 / rate limit) gets one retry after a short
    wait. If everything fails, the error names each provider and its
    reason, so it is clear which key or service is the problem.
    With no chain passed, the built-in Auto behaviour is used.
    """
    if providers is None:
        providers = _builtin_chain()
    if not providers:
        raise MarkingError("no_api_key")
    errors = []
    for name, call in providers:
        for attempt in (1, 2):
            try:
                return call(prompt)
            except MarkingError as exc:
                busy = "(503)" in str(exc) or "(429)" in str(exc)
                if busy and attempt == 1:
                    time.sleep(5)
                    continue
                errors.append(f"{name}: {exc}")
                break
    raise MarkingError("All AI providers failed. " + " | ".join(errors))


def _parse_feedback(text):
    """Parse the JSON reply, tolerating code fences or stray text."""
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass
    # Last try: pull out the first {...} block.
    match = re.search(r"\{.*\}", cleaned, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            pass
    raise MarkingError("The AI reply could not be read as JSON. Try submitting again.")


def _clean_band(value):
    """Force a band value into the 0-9 range in 0.5 steps, or None."""
    try:
        band = float(value)
    except (TypeError, ValueError):
        return None
    band = max(0.0, min(9.0, band))
    return round(band * 2) / 2


def _normalise(feedback):
    """Fill in defaults so templates never have to guess what exists."""
    criteria = feedback.get("criteria") or {}
    clean_criteria = {}
    for key, _label in CRITERIA:
        entry = criteria.get(key) or {}
        clean_criteria[key] = {
            "band": _clean_band(entry.get("band")),
            "reason": str(entry.get("reason", "")).strip(),
            # Category-by-category inspection fields. Older saved
            # feedback does not have them; empty is fine.
            "evidence": str(entry.get("evidence", "")).strip(),
            "limiting_feature": str(
                entry.get("limiting_feature", "")).strip(),
            "next_band_fix": str(entry.get("next_band_fix", "")).strip(),
        }

    bands = [c["band"] for c in clean_criteria.values() if c["band"] is not None]
    overall = _clean_band(feedback.get("overall_band"))
    if overall is None and bands:
        overall = round((sum(bands) / len(bands)) * 2) / 2

    def clean_list(name, fields):
        items = []
        for item in feedback.get(name) or []:
            if isinstance(item, dict):
                items.append({f: str(item.get(f, "")).strip() for f in fields})
            elif str(item).strip():
                items.append(str(item).strip())
        return items

    return {
        "overall_band": overall,
        "criteria": clean_criteria,
        "summary": str(feedback.get("summary", "")).strip(),
        "strengths": [str(s) for s in feedback.get("strengths") or [] if str(s).strip()],
        "priority_fixes": [
            str(s) for s in feedback.get("priority_fixes") or [] if str(s).strip()
        ],
        "checklist": clean_list("checklist", ["item", "status", "evidence"]),
        "corrections": clean_list("corrections", ["original", "corrected", "note"]),
        "vocabulary_suggestions": clean_list(
            "vocabulary_suggestions", ["instead_of", "try", "example"]
        ),
    }


def mark_task(test_type, task_number, prompt_text, essay, word_count,
              providers=None):
    """Mark one essay. Returns the normalised feedback dict.

    providers is the (name, call) chain from provider_chain(); when
    it is None the built-in Auto chain is used, as before.
    """
    prompt = _examiner_prompt(test_type, task_number, prompt_text, essay, word_count)
    return _normalise(_parse_feedback(_call_ai(prompt, providers)))


def _band9_prompt(test_type, task_number, prompt_text, essay):
    """Prompt for rewriting the student's own answer at band 9 level.

    The point is learning, so the rewrite keeps the student's ideas
    and position and only upgrades how fully and how well they are
    expressed. It must not become a different essay on the topic.
    """
    is_letter = test_type == "general" and task_number == 1
    task_name = "Task 1 (letter)" if is_letter else f"Task {task_number}"
    target_words = "190-230" if task_number == 1 else "290-340"

    if is_letter:
        task_rules = """- Cover every bullet point in the task and develop each one.
- Keep one consistent tone that fits the reader, with a matching opening and closing."""
    elif task_number == 1:
        task_rules = """- Paraphrase the question in the introduction; do not copy it.
- Give a clear overview of the main trends or differences.
- Select the key features, group them logically, and support them with data. Use the exact diagram data given with the question - never invent numbers, and never copy a wrong figure from the student's answer.
- The overview must match the data exactly: name the correct highest and lowest at the start and at the end, and any overtaking or reversal that really happens.
- Give the starting and finishing figure for every series or main category, so nothing important is left without its final data point.
- No personal opinion."""
    else:
        task_rules = """- Answer every part of the question.
- Keep the student's position, make it clear from the introduction to the conclusion, and extend each main idea with explanation and a specific example."""

    return f"""You are an expert IELTS Writing teacher. Rewrite the student's answer below as a Band 9 answer to the same question.

Test type: {"General Training" if test_type == "general" else "Academic"}
Task: {task_name}

Question:
{prompt_text}

Student's answer:
\"\"\"
{essay}
\"\"\"

HOW TO REWRITE IT
- Keep the student's own ideas, examples and position where they are correct. Develop them fully instead of replacing them with new ones, so the student can see their own answer at Band 9 level. But never keep a wrong fact: if the student's figures, ranking or overview contradict the diagram data in the question, correct them.
- Fix every grammar, spelling and word-choice error.
- Use a wide range of vocabulary precisely and naturally, with strong collocations. Do not force rare words in where a simple word is better.
- Use a full range of sentence structures with complete control: mix simple, compound and complex sentences so it reads naturally, not like a grammar exercise.
- Organise it in clear paragraphs with one main idea each. Linking should be natural and rarely attract attention: use reference, comparison and sentence structure to connect ideas, and avoid formulaic paragraph openers such as "In terms of specific developments" or "As for X".
- Show grammatical range naturally: relative clauses, participial phrases, comparatives, passives and conditionals where they fit the meaning - never forced, and every sentence error-free.
- Aim for {target_words} words.
{task_rules}

Reply with ONLY a JSON object, no markdown, no extra text, in exactly this shape:
{{
  "band9_answer": "the full Band 9 answer, paragraphs separated by a blank line",
  "key_upgrades": ["one short, simple-English note on what was upgraded compared with the student's answer"]
}}

Give 3-5 key_upgrades, each about something specific in this answer (for example the overview, a weak paragraph that was developed, or repeated words that were replaced)."""


def band9_answer(test_type, task_number, prompt_text, essay, providers=None):
    """Rewrite one essay at band 9 level.

    Returns {"answer": str, "upgrades": [str, ...]}. Uses the same
    provider chain as marking, so the student's Settings choice and
    the usual fallbacks apply here too.
    """
    prompt = _band9_prompt(test_type, task_number, prompt_text, essay)
    data = _parse_feedback(_call_ai(prompt, providers))
    answer = str(data.get("band9_answer", "")).strip()
    if not answer:
        raise MarkingError(
            "The AI reply did not include a Band 9 answer. Try again.")

    # Models often ignore the word target and write too little to
    # develop the answer fully. One retry, told exactly how short
    # it was, usually fixes it; keep the longer version either way.
    min_words = 185 if task_number == 1 else 280
    if len(answer.split()) < min_words:
        retry_prompt = (
            prompt
            + f"\n\nYour previous attempt was only "
              f"{len(answer.split())} words, which is too short to "
              f"develop the answer fully. Write it again at "
              f"{'190-230' if task_number == 1 else '290-340'} words, "
              "with the same accuracy. Reply with the same JSON shape."
        )
        try:
            retry = _parse_feedback(_call_ai(retry_prompt, providers))
            retry_answer = str(retry.get("band9_answer", "")).strip()
            if len(retry_answer.split()) > len(answer.split()):
                data, answer = retry, retry_answer
        except MarkingError:
            pass  # The first version is still usable.

    # Second pass: an examiner-style check of the draft. Models
    # still slip on rankings and overviews even with exact data
    # (for example calling the second-lowest series "the lowest"),
    # so the draft is checked against the question and diagram
    # data and corrected before the student ever sees it. This
    # doubles the AI calls for one button press, but the result
    # is saved, so it is paid once per task.
    check_prompt = f"""You are an expert IELTS Writing examiner checking a draft Band 9 answer before a student studies it.

Question (including exact diagram data where given):
{prompt_text}

Draft answer:
\"\"\"
{answer}
\"\"\"

Check every claim in the draft against the question and diagram data:
- Every figure must match the diagram data exactly.
- Every ranking claim (highest, lowest, second, overtaking, remaining in a position) must be true at the time it describes. Compare the numbers yourself; do not trust the draft.
- The overview must match the data and must not contradict the body paragraphs.
- Task 2: every part of the question answered, position clear and consistent.
- No grammar, spelling or collocation errors; natural linking, no formulaic paragraph openers.
- Length: {'190-230' if task_number == 1 else '290-340'} words.

Fix anything that fails a check, keeping the parts that are already correct. If the draft already passes every check, return it unchanged.

Reply with ONLY a JSON object, no markdown, in exactly this shape:
{{
  "band9_answer": "the checked, corrected full answer, paragraphs separated by a blank line",
  "key_upgrades": ["short simple-English note on what was upgraded compared with the student's original answer"]
}}
Give 3-5 key_upgrades."""
    try:
        checked = _parse_feedback(_call_ai(check_prompt, providers))
        checked_answer = str(checked.get("band9_answer", "")).strip()
        # Only accept the checked version if it is a real answer,
        # not a stub the model returned by mistake.
        if len(checked_answer.split()) >= (150 if task_number == 1 else 250):
            data, answer = checked, checked_answer
    except MarkingError:
        pass  # Keep the unchecked draft rather than failing.

    upgrades = [
        str(item).strip()
        for item in data.get("key_upgrades") or []
        if str(item).strip()
    ]
    return {"answer": answer, "upgrades": upgrades[:5]}


def combine_mock_feedback(task1_feedback, task2_feedback):
    """Combine both tasks the IELTS way: Task 2 counts double."""
    def weighted(one, two):
        if one is None:
            return two
        if two is None:
            return one
        return round(((one + 2 * two) / 3) * 2) / 2

    criteria = {}
    for key, _label in CRITERIA:
        criteria[key] = {
            "band": weighted(
                task1_feedback["criteria"][key]["band"],
                task2_feedback["criteria"][key]["band"],
            )
        }

    return {
        "overall_band": weighted(
            task1_feedback["overall_band"], task2_feedback["overall_band"]
        ),
        "criteria": criteria,
        "tasks": {"1": task1_feedback, "2": task2_feedback},
    }
