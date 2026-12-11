"""AI marking with Groq or Google Gemini.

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


class MarkingError(Exception):
    """Raised when marking cannot be done; the attempt is still saved."""


def _examiner_prompt(test_type, task_number, prompt_text, essay, word_count):
    min_words = 150 if task_number == 1 else 250
    task_name = (
        "Task 1 (letter)" if test_type == "general" and task_number == 1
        else f"Task {task_number}"
    )
    return f"""You are an experienced IELTS Writing examiner. Mark the essay below strictly using the official IELTS band descriptors. Be honest: most students score between 5.5 and 7.5. Do not inflate the band.

Test type: {"General Training" if test_type == "general" else "Academic"}
Task: {task_name} (minimum {min_words} words; this essay has {word_count} words)

Question:
{prompt_text}

Student's essay:
\"\"\"
{essay}
\"\"\"

Reply with ONLY a JSON object, no markdown, no extra text, in exactly this shape:
{{
  "overall_band": 6.5,
  "criteria": {{
    "task_response": {{"band": 6.5, "reason": "one or two sentences"}},
    "coherence_cohesion": {{"band": 6.0, "reason": "one or two sentences"}},
    "lexical_resource": {{"band": 6.5, "reason": "one or two sentences"}},
    "grammar": {{"band": 6.0, "reason": "one or two sentences"}}
  }},
  "summary": "short overall examiner comment, 2-3 sentences",
  "strengths": ["specific strength", "specific strength"],
  "priority_fixes": ["most important thing to fix first", "second thing"],
  "checklist": [
    {{"item": "Clear position / purpose", "status": "pass", "evidence": "short quote or observation"}},
    {{"item": "All parts of the question answered", "status": "needs_work", "evidence": "what is missing"}},
    {{"item": "Paragraphing and linking words", "status": "pass", "evidence": "..."}},
    {{"item": "Range of vocabulary", "status": "needs_work", "evidence": "..."}},
    {{"item": "Range of sentence structures", "status": "pass", "evidence": "..."}},
    {{"item": "Word count and time use", "status": "pass", "evidence": "..."}}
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

Rules:
- Bands must be numbers from 0 to 9 in steps of 0.5.
- overall_band is the average of the four criteria, rounded to the nearest 0.5.
- Give 2-4 strengths, 2-4 priority_fixes, exactly the 6 checklist items above (status is "pass" or "needs_work"), up to 6 corrections taken from the student's real sentences, and up to 5 vocabulary suggestions.
- If the essay is far below the minimum word count, lower task_response accordingly and say so.
- If the essay is empty or off-topic, give low bands and explain in the summary."""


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


def ai_ready():
    """True when at least one AI provider key is configured."""
    return bool(
        settings.GROQ_API_KEY
        or settings.GEMINI_API_KEY
        or settings.OPENROUTER_API_KEY
    )


def _providers():
    """Providers we can use, in order. Groq first when both keys are
    set; AI_PROVIDER=gemini/groq in the environment forces one first."""
    available = []
    if settings.GROQ_API_KEY:
        available.append("groq")
    if settings.OPENROUTER_API_KEY:
        available.append("openrouter")
    if settings.GEMINI_API_KEY:
        available.append("gemini")
    wanted = (settings.AI_PROVIDER or "auto").lower()
    if wanted in available:
        available.remove(wanted)
        available.insert(0, wanted)
    return available


def _call_ai(prompt):
    """Try each configured provider; fall back to the next on error.

    A busy provider (503 / rate limit) gets one retry after a short
    wait. If everything fails, the error names each provider and its
    reason, so it is clear which key or service is the problem.
    """
    providers = _providers()
    if not providers:
        raise MarkingError("no_api_key")
    errors = []
    for provider in providers:
        call = {
            "groq": _call_groq,
            "openrouter": _call_openrouter,
            "gemini": _call_gemini,
        }[provider]
        for attempt in (1, 2):
            try:
                return call(prompt)
            except MarkingError as exc:
                busy = "(503)" in str(exc) or "(429)" in str(exc)
                if busy and attempt == 1:
                    time.sleep(5)
                    continue
                errors.append(f"{provider}: {exc}")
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


def mark_task(test_type, task_number, prompt_text, essay, word_count):
    """Mark one essay. Returns the normalised feedback dict."""
    prompt = _examiner_prompt(test_type, task_number, prompt_text, essay, word_count)
    return _normalise(_parse_feedback(_call_ai(prompt)))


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
