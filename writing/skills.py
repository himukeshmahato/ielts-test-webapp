"""Listening, Reading and Speaking: content, marking and band scores.

The question content lives in its own modules (reading_tests_a/b,
listening_tests_a/b, speaking_tests) so this file stays about logic:
finding a test, checking answers, converting raw scores to bands,
and asking the AI to evaluate a speaking transcript.

All questions, passages and scripts were written for this app.
"""

import re

from . import marking, original_bank

try:
    from .reading_tests_a import READING_TESTS_A
    from .reading_tests_b import READING_TESTS_B
    READING_TESTS = READING_TESTS_A + READING_TESTS_B
except ImportError:  # content module missing: library shows none
    READING_TESTS = []

try:
    from .listening_tests_a import LISTENING_TESTS_A
    from .listening_tests_b import LISTENING_TESTS_B
    LISTENING_TESTS = LISTENING_TESTS_A + LISTENING_TESTS_B
except ImportError:
    LISTENING_TESTS = []

try:
    from .speaking_tests import SPEAKING_TESTS
except ImportError:
    SPEAKING_TESTS = []


SKILL_META = {
    "listening": {"label": "Listening", "color": "#0d9488",
                  "minutes": 30, "tests": LISTENING_TESTS},
    "reading": {"label": "Reading", "color": "#16a34a",
                "minutes": 60, "tests": READING_TESTS},
    "writing": {"label": "Writing", "color": "#ea580c",
                "minutes": 60, "tests": []},
    "speaking": {"label": "Speaking", "color": "#e11d48",
                 "minutes": 14, "tests": SPEAKING_TESTS},
}

# Full tests pair Practice Tests 1-4 across all four skills; the
# Writing part uses the writing mock with the same number.
FULL_TEST_IDS = [1, 2, 3, 4, *original_bank.TEST_IDS]


def get_test(skill, test_id):
    if original_bank.coordinates(test_id):
        return original_bank.get_test(skill, test_id)
    for test in SKILL_META[skill]["tests"]:
        if test["id"] == test_id:
            return test
    return None


def flat_questions(skill, test, parts=None):
    """All questions of a test in order, each with its part number.

    Reading "parts" are the three passages; Listening parts are the
    four sections. Question numbers run 1..40 across the whole test,
    like the real exam, even when only some parts are taken.
    """
    groups = test["passages"] if skill == "reading" else test["parts"]
    questions = []
    number = 0
    for index, group in enumerate(groups, start=1):
        for question in group["questions"]:
            number += 1
            if parts and index not in parts:
                continue
            questions.append({**question, "number": number, "part": index})
    return questions


# ---------------------------------------------------------------- marking

def _normalise_answer(value):
    """Loose comparison: case, spacing, punctuation, a leading 'the'."""
    text = str(value or "").strip().lower()
    text = re.sub(r"[^a-z0-9 ]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    if text.startswith("the "):
        text = text[4:]
    return text


def answer_is_correct(given, expected):
    """Check one answer; expected may hold alternatives split by '/'."""
    given = _normalise_answer(given)
    if not given:
        return False
    return any(given == _normalise_answer(option)
               for option in str(expected).split("/"))


# Raw score out of 40 -> band. These are the standard approximate
# conversions; real test boundaries move slightly between versions,
# so the app labels the result an estimate.
_LISTENING_BANDS = [
    (39, 9.0), (37, 8.5), (35, 8.0), (32, 7.5), (30, 7.0), (26, 6.5),
    (23, 6.0), (18, 5.5), (16, 5.0), (13, 4.5), (10, 4.0), (8, 3.5),
    (6, 3.0), (4, 2.5), (0, 2.0),
]
_READING_BANDS = [  # Academic reading is marked more strictly
    (39, 9.0), (37, 8.5), (35, 8.0), (33, 7.5), (30, 7.0), (27, 6.5),
    (23, 6.0), (19, 5.5), (15, 5.0), (13, 4.5), (10, 4.0), (8, 3.5),
    (6, 3.0), (4, 2.5), (0, 2.0),
]


def band_for_raw(skill, raw, total=40):
    """Convert a raw score to a band, scaling part-tests up to /40."""
    if not total:
        return None
    scaled = round(raw * 40 / total)
    table = _LISTENING_BANDS if skill == "listening" else _READING_BANDS
    for minimum, band in table:
        if scaled >= minimum:
            return band
    return 2.0


def mark_answers(skill, test, parts, given_answers):
    """Mark a Listening/Reading submission.

    given_answers maps question number (str) -> the user's answer.
    Returns (raw, total, band, review rows for the results page).
    """
    questions = flat_questions(skill, test, parts)
    review = []
    raw = 0
    for question in questions:
        given = str(given_answers.get(str(question["number"]), "")).strip()
        correct = answer_is_correct(given, question["answer"])
        # Original completion questions carry their own word limit. Do
        # not silently give credit to an otherwise correct overlong answer.
        if question.get("max_words") and len(given.split()) > question["max_words"]:
            correct = False
        raw += 1 if correct else 0
        review.append({
            "number": question["number"],
            "part": question["part"],
            "type": question["type"],
            "text": question["text"],
            "given": given,
            "expected": question["answer"],
            "correct": correct,
            "explanation": question.get("explanation", ""),
        })
    total = len(questions)
    return raw, total, band_for_raw(skill, raw, total), review


# ---------------------------------------------------------------- speaking

SPEAKING_CRITERIA = [
    ("fluency_coherence", "Fluency and Coherence"),
    ("lexical_resource", "Lexical Resource"),
    ("grammar", "Grammatical Range and Accuracy"),
    ("pronunciation", "Pronunciation"),
]


def _speaking_prompt(test, transcripts):
    selected = transcripts.get("_parts") or [1, 2, 3]
    part1 = "\n".join(
        f"Q: {q}\nA: {a or '(no answer)'}"
        for q, a in zip(test["part1"], transcripts.get("part1", []))
    )
    part3 = "\n".join(
        f"Q: {q}\nA: {a or '(no answer)'}"
        for q, a in zip(test["part3"], transcripts.get("part3", []))
    )
    if 1 not in selected:
        part1 = "Not selected for this practice sitting. Do not penalise its absence."
    if 3 not in selected:
        part3 = "Not selected for this practice sitting. Do not penalise its absence."
    part2 = (transcripts.get("part2") or "(no answer)") if 2 in selected else "Not selected for this practice sitting. Do not penalise its absence."
    return f"""You are an IELTS Speaking language coach. Evaluate the candidate's transcribed answers using the IELTS Speaking descriptors where text supplies evidence. Base every assessment on evidence, without a preset expected band. Only parts {', '.join(map(str, selected))} were selected. Do not penalise unselected parts.

Give provisional language coaching for three criteria; audio was not assessed:
- Fluency and Coherence: assess logical organisation, relevance, development and discourse markers only. Do not infer speaking speed, vocal hesitation, pauses or effort from text.
- Lexical Resource: range and precision of vocabulary, paraphrase, collocation, idiom. Band 7 flexible vocabulary with some less common/idiomatic items; band 6 adequate range with some inappropriate choices; band 5 limited flexibility, noticeable errors.
- Grammatical Range and Accuracy: variety of structures and error control. Band 7 range of complex structures, frequent error-free sentences; band 6 mix of simple/complex with limited flexibility and errors; band 5 basic forms fairly controlled, complex attempts often faulty.
- Pronunciation: not assessable from a transcript. Return null for its band. Do not estimate it from spelling, word choice or grammar. The three other criteria are provisional transcript-based coaching only; never claim a valid overall IELTS Speaking band.

Part 1 (introduction and interview):
{part1}

Part 2 (long turn): {test["part2"]["topic"]}
Candidate said: {part2}

Part 3 (discussion):
{part3}

Reply with ONLY a JSON object, no markdown, in exactly this shape:
{{
  "overall_band": null,
  "criteria": {{
    "fluency_coherence": {{"band": 6.5, "reason": "evidence from the answers + what stops the next band"}},
    "lexical_resource": {{"band": 6.0, "reason": "..."}},
    "grammar": {{"band": 6.5, "reason": "..."}},
    "pronunciation": {{"band": null, "reason": "Audio was not assessed."}}
  }},
  "summary": "short overall examiner comment, 2-3 sentences",
  "strengths": ["specific strength", "specific strength"],
  "priority_fixes": ["most important thing to fix first", "second thing"],
  "vocabulary_suggestions": [
    {{"instead_of": "word or phrase used", "try": "better alternative", "example": "short example sentence"}}
  ]
}}

Rules:
- For the three assessable criteria, use bands 0-9 in steps of 0.5. Pronunciation and overall_band must be null.
- Very short or missing answers limit the evidence; explain this. Assess organisation and language from the transcript, not actual pace or hesitation.
- Give 2-4 strengths, 2-4 priority fixes, up to 5 vocabulary suggestions."""


def evaluate_speaking(test, transcripts, providers=None):
    """AI-evaluate speaking transcripts. Returns normalised feedback.

    Raises marking.MarkingError when no provider is configured or all
    providers fail; the caller still saves the attempt.
    """
    prompt = _speaking_prompt(test, transcripts)
    raw = marking._parse_feedback(marking._call_ai(prompt, providers))
    criteria_in = raw.get("criteria") or {}
    criteria = {}
    for key, _label in SPEAKING_CRITERIA:
        entry = criteria_in.get(key) or {}
        criteria[key] = {
            "band": marking._clean_band(entry.get("band")),
            "reason": str(entry.get("reason", "")).strip(),
        }
    criteria["pronunciation"] = {
        "band": None, "reason": "Not assessable from a transcript.",
    }
    bands = [c["band"] for c in criteria.values() if c["band"] is not None]
    transcript_estimate = round((sum(bands) / len(bands)) * 2) / 2 if bands else None
    return {
        "overall_band": None,
        "transcript_estimate": transcript_estimate,
        "criteria": criteria,
        "summary": str(raw.get("summary", "")).strip(),
        "strengths": [str(s) for s in raw.get("strengths") or [] if str(s).strip()],
        "priority_fixes": [
            str(s) for s in raw.get("priority_fixes") or [] if str(s).strip()
        ],
        "vocabulary_suggestions": [
            {field: str(item.get(field, "")).strip()
             for field in ("instead_of", "try", "example")}
            for item in raw.get("vocabulary_suggestions") or []
            if isinstance(item, dict)
        ],
        "pronunciation_note": (
            "Pronunciation and actual speech fluency require audio assessment. "
            "The transcript estimate is coaching feedback, not an overall Speaking band."
        ),
    }
