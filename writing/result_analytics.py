"""Describe the actual questions attempted without extrapolating skill mastery."""

TYPE_LABELS = {
    "mcq": "Multiple choice", "tfng": "True / False / Not Given",
    "ynng": "Yes / No / Not Given", "matching_headings": "Matching headings",
    "matching_info": "Matching information", "matching": "Matching",
    "completion": "Completion", "gap": "Gap fill", "short": "Short answers",
    "short_answer": "Short answers", "sentence_completion": "Sentence completion",
    "summary_completion": "Summary completion", "note_completion": "Note completion",
    "form_completion": "Form completion", "table_completion": "Table completion",
    "diagram_label": "Diagram labels", "diagram": "Diagram labels", "map": "Map labels",
}

TIPS = {
    "tfng": "Check whether the passage supports, contradicts or does not establish the statement. Do not fill gaps with outside knowledge.",
    "ynng": "Distinguish the writer's stated view from an idea the text does not establish.",
    "matching_headings": "Identify each paragraph's main purpose before comparing headings; a repeated keyword alone is not enough.",
    "matching_info": "Locate the specific evidence requested, then check the whole sentence before choosing its paragraph.",
    "mcq": "Compare every option against the evidence. Watch for details that are mentioned but do not answer the question.",
    "matching": "Track which detail belongs to each person or item, especially when a speaker changes or corrects an idea.",
}


def summarize(review):
    by_type, by_part = {}, {}
    for row in review:
        kind = row["type"]
        label = TYPE_LABELS.get(kind, kind.replace("_", " ").title())
        row["type_label"] = label
        for groups, key, title in ((by_type, kind, label), (by_part, row["part"], f"Part {row['part']}")):
            group = groups.setdefault(key, {"key": key, "label": title, "correct": 0, "total": 0, "blank": 0})
            group["total"] += 1
            group["correct"] += int(row["correct"])
            group["blank"] += int(not row["given"].strip())
    for group in [*by_type.values(), *by_part.values()]:
        group["percent"] = round(group["correct"] * 100 / group["total"])
        group["missed"] = group["total"] - group["correct"]
    types = sorted(by_type.values(), key=lambda group: (group["percent"], -group["total"], group["label"]))
    weakest = next((group for group in types if group["missed"]), None)
    tip = ""
    if weakest:
        tip = TIPS.get(weakest["key"], "Review the word limit and the evidence for each missed answer. Check spelling, plurals and whether the missing words fit the sentence.")
    return {"by_type": types, "by_part": list(by_part.values()), "weakest": weakest, "tip": tip,
            "blank": sum(not row["given"].strip() for row in review),
            "missed": sum(not row["correct"] for row in review), "total": len(review)}
