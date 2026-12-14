"""Filter the publisher-only article directory without authored lessons."""
import re
import unicodedata

CATEGORIES = ("Listening", "Reading", "Writing", "Speaking", "Grammar", "Vocabulary")
ALIASES = {"all": "All", "all tips": "All", "all skills": "All",
           "ielts grammar": "Grammar", "ielts vocabulary": "Vocabulary"}
for name in CATEGORIES:
    ALIASES[name.lower()] = name
    ALIASES[name.lower() + " tips"] = name


def normalize(text):
    text = unicodedata.normalize("NFKD", str(text or "")).casefold()
    text = "".join(c for c in text if not unicodedata.combining(c))
    return " ".join(re.findall(r"[a-z0-9]+", text))


def category(value):
    return ALIASES.get(normalize(value), "All")


def catalog(articles, modules=None):
    # Keep the prior argument for compatibility with the training view,
    # but never mix independently authored exercises into this directory.
    entries = []
    seen = set()
    for source in articles:
        if source["url"] in seen:
            continue
        seen.add(source["url"])
        article = {key: source[key] for key in
                   ("id", "skill", "title", "url", "excerpt", "excerpt_truncated", "published")
                   if key in source}
        article["tags"] = list(dict.fromkeys([source["skill"], *source.get("tags", [])]))
        entries.append(article)
    return entries


def searchable(entry):
    return normalize(" ".join([entry["title"], *entry["tags"],
                               entry.get("excerpt", "")]))


def query_matches(entry, query):
    haystack = searchable(entry)
    return all(term in haystack for term in normalize(query).split())


def select(entries, skill="All", query=""):
    skill = category(skill)
    return [entry for entry in entries if
            (skill == "All" or skill in entry["tags"]) and query_matches(entry, query)]


def build_context(articles, modules=None, requested_skill="", requested_query=""):
    entries = catalog(articles)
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
            "source_total": len(entries), "study_total": 0}
