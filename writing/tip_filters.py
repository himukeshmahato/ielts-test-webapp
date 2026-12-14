"""Inclusive, deterministic filtering for the local tips library."""
import re
import unicodedata

CATEGORIES = ("Listening", "Reading", "Writing", "Speaking", "Grammar", "Vocabulary")
ALIASES = {
    "all": "All", "all tips": "All", "all skills": "All",
    "ielts grammar": "Grammar", "ielts vocabulary": "Vocabulary",
}
for name in CATEGORIES:
    ALIASES[name.lower()] = name
    ALIASES[name.lower() + " tips"] = name


def normalize(text):
    text = unicodedata.normalize("NFKD", str(text or "")).casefold()
    text = "".join(c for c in text if not unicodedata.combining(c))
    return " ".join(re.findall(r"[a-z0-9]+", text))


def category(value):
    return ALIASES.get(normalize(value), "All")


# Cross-category tags for general teaching skills. The primary category
# is retained for the all-tips view, so a note is never duplicated there.
LESSON_TAGS = {
    "l-spelling": ("Vocabulary",), "l-form": ("Vocabulary",),
    "r-scan": ("Vocabulary",), "w-edit": ("Grammar",),
    "w-coherence": ("Grammar",), "w-detail": ("Grammar", "Vocabulary"),
    "w-overview": ("Grammar",), "w-map": ("Grammar",),
    "s-pronounce": ("Vocabulary",), "s-lexical": ("Vocabulary",),
    "s-range": ("Grammar",), "v-trends": ("Writing",),
    "v-paraphrase": ("Reading", "Writing", "Speaking"),
    "v-linking": ("Listening", "Reading", "Writing", "Speaking"),
}
SEARCH_ALIASES = {
    "w-map": "map maps location plans diagram north south east west future changes",
    "w-process": "process flow chart flowchart stages passive voice",
    "w-mixed": "mixed charts combined diagrams task 1 task1",
    "w-overview": "summary overview main features task 1 task1",
    "w-opinion": "agree disagree opinion essay task 2 task2",
    "w-discuss": "both views discussion essay task 2 task2",
    "w-advantages": "advantages disadvantages outweigh essay task 2 task2",
    "w-problem": "cause effect problem solution essay task 2 task2",
    "w-two": "double question two part direct question essay",
    "g-agree": "subject verb agreement sva number proportion",
    "r-tfng": "tfng true false not given",
    "r-ynng": "ynng yes no not given",
    "r-headings": "matching heading headings main idea gist",
    "s-part2": "part2 cue card cuecard long turn",
    "l-form": "part 1 section 1 gap filling form completion",
    "l-map": "plan map diagram labelling labeling",
    "l-flow": "flow chart flowchart sequence",
}
ARTICLE_ALIASES = {
    "tip-01": "listening reading general technique",
    "tip-22": "subject verb agreement sva number proportion",
}


def lesson_note(module):
    """Make every original training technique available as a local study note."""
    skill = module["skill"]
    tags = [skill, *LESSON_TAGS.get(module["id"], ())]
    if skill == "Grammar":
        tags += ["Writing", "Speaking"]
    if skill == "Vocabulary":
        tags += ["Reading", "Writing", "Speaking"]
    open_task = module.get("open") or {}
    first = (module.get("items") or [{}])[0]
    example = open_task.get("example") or ""
    if not example and first.get("explanation"):
        example = first["text"] + " Answer: " + first["answer"].replace("/", " / ") + ". " + first["explanation"]
    notes = [module["tip"]]
    if open_task.get("checklist"):
        notes.append("Check your response: " + "; ".join(open_task["checklist"]) + ".")
    return {
        "id": "study-" + module["id"], "skill": skill,
        "tags": list(dict.fromkeys(tags)), "title": module["title"],
        "notes": notes, "example": example, "url": "",
        "module_id": module["id"], "kind": "Original study guide",
        "aliases": SEARCH_ALIASES.get(module["id"], ""),
    }


def catalog(articles, modules):
    entries = []
    for source in articles:
        article = dict(source)
        article["tags"] = list(dict.fromkeys([article["skill"], *article.get("tags", [])]))
        article["kind"] = "Source-based study summary"
        article["aliases"] = ARTICLE_ALIASES.get(article["id"], "")
        entries.append(article)
    entries.extend(lesson_note(module) for module in modules)
    return entries


def searchable(entry):
    return normalize(" ".join([
        entry["title"], entry["skill"], *entry.get("tags", []),
        *entry.get("notes", []), entry.get("example") or "",
        entry.get("aliases", ""),
    ]))


def query_matches(entry, query):
    terms = normalize(query).split()
    if not terms:
        return True
    haystack = searchable(entry)
    # All terms can appear in any order, across headings, tags and notes.
    return all(term in haystack for term in terms)


def select(entries, skill="All", query=""):
    skill = category(skill)
    return [entry for entry in entries
            if (skill == "All" or skill in entry["tags"])
            and query_matches(entry, query)]


def build_context(articles, modules, requested_skill="", requested_query=""):
    entries = catalog(articles, modules)
    skill = category(requested_skill)
    query = str(requested_query or "").strip()[:160]
    matches = select(entries, skill, query)
    groups = []
    for name in CATEGORIES if skill == "All" else (skill,):
        items = [a for a in matches if skill != "All" or a["skill"] == name]
        if items:
            groups.append({"skill": name, "articles": items})
    choices = [{"name": name, "count": len(select(entries, name))}
               for name in ("All", *CATEGORIES)]
    return {"groups": groups, "skill": skill, "query": query,
            "choices": choices, "total": len(entries), "shown": len(matches),
            "source_total": len(articles), "study_total": len(modules)}
