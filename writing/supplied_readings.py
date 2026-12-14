"""The exact passage and table explicitly supplied by the user for study.

This is user-supplied material, not scraped article content. Keep it distinct
from the publisher-only live source index and independently authored lessons.
"""
import json
MEMORIES_READING = json.loads(r'''{
  "intro": "In the left column are the words that are quite common or the candidate uses incorrect semantics. In the right column are the words you should use when taking the IELTS test to get a high score.",
  "title": "Memories and experiences Vocabulary",
  "source": "https://ieltsonlinetests.com/speaking-tips/memories-and-experiences-vocabulary",
  "columns": [
    "Quite common",
    "Should use",
    "Example"
  ],
  "rows": [
    [
      "Unforgettable",
      "Memorable/impressive",
      "The gig I went to last weekend was so memorable."
    ],
    [
      "Memory",
      "A lasting impression",
      "This film left a lasting impression on my mind."
    ],
    [
      "A rare opportunity",
      "A once-in-a-lifetime chance",
      "This is a once-in-a-lifetime chance, I won't let it go."
    ],
    [
      "In my memory",
      "In retrospect",
      "In retrospect, I made the right decision at the very beginning."
    ],
    [
      "Remember",
      "Recall",
      "We recalled all good memories we had in high school."
    ],
    [
      "Starting point",
      "Incentive",
      "The incentive was that I wanted to extend my own limits."
    ],
    [
      "Get married",
      "Tie the knot (infml)",
      "Today is the big day for my sister to tie the knot."
    ],
    [
      "Wedding dress",
      "Wedding gown",
      "This exquisite wedding gown is handmade."
    ]
  ]
}''')


# Only user-provided or explicitly authorized material belongs in this
# registry. Publisher discovery and preview fetching remain independent.
# The renderer accepts structured blocks, not untrusted page HTML.
def reading_blocks(reading):
    blocks = reading.get("blocks")
    if blocks is None:
        blocks = [
            {"kind": "paragraph", "text": reading["intro"], "strong": True},
            {"kind": "table", "columns": reading["columns"], "rows": reading["rows"]},
        ]
    result = []
    for block in blocks:
        kind = block.get("kind")
        if kind in ("paragraph", "heading", "quote") and isinstance(block.get("text"), str):
            result.append({"kind": kind, "text": block["text"], "strong": bool(block.get("strong"))})
        elif kind in ("ordered_list", "unordered_list") and isinstance(block.get("items"), list):
            if all(isinstance(item, str) for item in block["items"]):
                result.append({"kind": kind, "items": block["items"]})
        elif kind == "table":
            columns, rows = block.get("columns"), block.get("rows")
            if (isinstance(columns, list) and columns and all(isinstance(cell, str) for cell in columns)
                    and isinstance(rows, list) and all(isinstance(row, list) and
                        len(row) == len(columns) and all(isinstance(cell, str) for cell in row) for row in rows)):
                result.append({"kind": kind, "columns": columns, "rows": rows})
        elif kind == "image":
            # Only an image explicitly supplied or authorized for use.
            # Do not turn publisher image discovery into an automatic mirror.
            from urllib.parse import urlsplit
            url = block.get("url")
            if not isinstance(url, str):
                continue
            try:
                parsed = urlsplit(url)
                allowed = (parsed.scheme == "https" and bool(parsed.hostname)
                           and not parsed.username and not parsed.password
                           and not any(c.isspace() for c in url))
            except ValueError:
                allowed = False
            if allowed:
                result.append({"kind": kind, "url": url, "alt": str(block.get("alt") or ""),
                               "caption": str(block.get("caption") or "")})
    return result


SUPPLIED_BY_SOURCE = {MEMORIES_READING["source"]: MEMORIES_READING}


def inline_reading(url):
    reading = SUPPLIED_BY_SOURCE.get(url)
    if reading is None:
        return None
    return {"title": reading["title"], "source": reading["source"],
            "blocks": reading_blocks(reading)}
