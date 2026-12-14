"""Original practice catalogue, immutable identifiers and durable payloads.

The authored builders are deterministic. A release seeds their validated
output into Postgres; Django reads that stored version. No API key, file
upload, external content service or request-time AI generation is needed.
"""

from copy import deepcopy
from hashlib import sha256
import json

REVISION = 1
BOOK_COUNT = 20
TESTS_PER_BOOK = 4
TEST_IDS = tuple(1000 + book * 10 + test
                 for book in range(1, 21) for test in range(1, 5))


def coordinates(test_id):
    try:
        book, number = divmod(int(test_id) - 1000, 10)
    except (TypeError, ValueError):
        return None
    if 1 <= book <= BOOK_COUNT and 1 <= number <= TESTS_PER_BOOK:
        return book, number
    return None


def title(test_id):
    position = coordinates(test_id)
    if position is None:
        return None
    book, number = position
    return f"Practice Book {book:02d} · Test {number}"


def build_test(book, number):
    """Build one complete, original test without touching the database."""
    if not (1 <= book <= BOOK_COUNT and 1 <= number <= TESTS_PER_BOOK):
        raise ValueError("Invalid practice book or test number")
    from .original_listening import build_listening_test
    from .original_reading import build_reading_test
    from .original_writing import build_writing_test
    from .original_speaking import build_speaking_test
    test_id = 1000 + book * 10 + number
    payload = {
        "listening": build_listening_test(book, number),
        "reading": build_reading_test(book, number),
        "writing": build_writing_test(book, number),
        "speaking": build_speaking_test(book, number),
    }
    for skill, content in payload.items():
        content.update(id=test_id, title=title(test_id), book=book,
                       test_number=number, original=True, revision=REVISION)
    # JSON is the storage contract. Normalise tuple-based map coordinates
    # to arrays so local builders and persisted payloads are identical.
    return json.loads(json.dumps(payload, ensure_ascii=False))


def content_hash(payload):
    return sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True,
                             separators=(",", ":")).encode()).hexdigest()


def get_test(skill, test_id):
    """Read the durable bank with a short per-process cache.

    A missing row (e.g. a local test database) can use the same deterministic
    bundled content. Database errors are not hidden as successful reads.
    """
    position = coordinates(test_id)
    if position is None or skill not in ("listening", "reading", "writing", "speaking"):
        return None
    from django.core.cache import cache
    from .models import OriginalPracticeTest
    cache_key = f"original-practice-v{REVISION}:{test_id}"
    payload = cache.get(cache_key)
    if payload is None:
        payload = (OriginalPracticeTest.objects.filter(test_id=test_id)
                   .values_list("payload", flat=True).first())
        if payload is None:
            payload = build_test(*position)
        cache.set(cache_key, payload, timeout=300)
    return deepcopy(payload[skill])


def writing_catalogue():
    """Small writing-only catalogue; no 80-test database scan."""
    from .original_writing import build_writing_test
    return [build_writing_test(book, number) for book in range(1, 21)
            for number in range(1, 5)]


def validate_payload(payload):
    """Reject incomplete releases before their data reaches the database."""
    if set(payload) != {"listening", "reading", "writing", "speaking"}:
        raise ValueError("All four skills are required")
    for skill, groups_key, lengths in (("listening", "parts", (10, 10, 10, 10)),
                                       ("reading", "passages", (13, 13, 14))):
        groups = payload[skill][groups_key]
        if tuple(len(g["questions"]) for g in groups) != lengths:
            raise ValueError(f"Invalid {skill} question counts")
        for group in groups:
            if skill == "reading" and not group.get("paragraphs"):
                raise ValueError("Missing reading passage")
            if skill == "listening" and not group.get("script"):
                raise ValueError("Missing listening script")
            for question in group["questions"]:
                if not all(question.get(key) for key in ("type", "text", "answer", "explanation")):
                    raise ValueError("Incomplete question or answer explanation")
                if question["type"] == "mcq":
                    if question["answer"] not in "ABCD"[:len(question["options"])]:
                        raise ValueError("Invalid multiple-choice answer")
    writing = payload["writing"]
    if not writing["task1"].get("diagram") or not writing["task2"].get("prompt"):
        raise ValueError("Missing writing diagram or essay prompt")
    speaking = payload["speaking"]
    if not all(speaking.get(key) for key in ("part1", "part2", "part3")):
        raise ValueError("Missing speaking part")
