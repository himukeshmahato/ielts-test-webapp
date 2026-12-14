"""Original sentence-by-sentence dictation and shadowing over the complete listening bank."""
from functools import lru_cache
import re
from .listening_micro import bank, SENTENCES, dictation_diff, normal, word_tokens

MODES=("full","gap","pick","shadow")
STAGE_SIZE=10
TOKEN=re.compile(r"[^\W_]+(?:['’\-][^\W_]+)*",re.UNICODE)
# Split at sentence boundaries, not decimal points or intra-word punctuation.
# Preserve every original character except inter-sentence whitespace.
BOUNDARY=re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'“‘])")
STOP={"the","and","that","with","this","there","have","will","from","were","been","your","then","which","would","could","should","they","their","what","when","about","some","more","than","into","only","also","just","each","very","much","many","most","does","not","are","was","you","our","has","can","had","for","its","but","out","all","one","two","first","next"}


def split_sentences(text):
    return [s.strip() for s in BOUNDARY.split(text.strip()) if s.strip()]


@lru_cache(maxsize=1)
def catalogue():
    result=[]
    for part in range(1,5):
        rows=[dict(text=s,speaker="Speaker",target=t,wrong=w) for p,s,t,w in SENTENCES if p==part]
        result.append(dict(id=f"foundation-{part}",title=f"Foundations · Part {part}",part=part,book=0,test=0,
                           description="Curated short sentences and confusing words",rows=tuple(rows)))
    for test in bank():
        for i,p in enumerate(test["parts"],1):
            rows=tuple(dict(text=s,speaker=line["speaker"]) for line in p["script"] for s in split_sentences(line["text"]))
            result.append(dict(id=f"b{test['id']}-p{i}",title=test["title"]+f" · Part {i}",part=i,
                book=test["book"],test=test["test_number"],description=p["title"],rows=rows))
    return tuple(result)


@lru_cache(maxsize=1)
def by_id():
    return {x["id"]:x for x in catalogue()}


@lru_cache(maxsize=1)
def vocabulary():
    words=set()
    for entry in catalogue():
        for row in entry["rows"]:
            words.update(w for w in word_tokens(row["text"]) if w.isalpha() and len(w)>=3 and w not in STOP)
    return tuple(sorted(words))


def distractors(target,text,index):
    """Deterministic near-spelling distractors from the original bank vocabulary.
    These are word recognition choices, not asserted phonetic minimal pairs."""
    t=normal(target)
    excluded=set(word_tokens(text))|{t}
    def score(w):
        same_prefix=0
        for a,b in zip(t,w):
            if a!=b:break
            same_prefix+=1
        return (abs(len(w)-len(t)), -same_prefix, -int(w[-2:]==t[-2:]), -len(set(w)&set(t)), w)
    pool=[w for w in vocabulary() if w not in excluded and w[0]==t[0]]
    if len(pool)<3:pool=[w for w in vocabulary() if w not in excluded]
    return sorted(pool,key=score)[:3]


def sentence(entry,index):
    row=entry["rows"][index]
    text=row["text"]
    candidates=list(TOKEN.finditer(text))
    if not candidates:raise ValueError("Empty sentence")
    if row.get("target"):
        target=row["target"]
        match=next(m for m in candidates if normal(m.group())==normal(target))
        wrong=row["wrong"]
    else:
        useful=[m for m in candidates if m.group().isalpha() and len(m.group())>=4 and normal(m.group()) not in STOP]
        if not useful:useful=[m for m in candidates if m.group().isalpha() and len(m.group())>=2] or candidates
        match=useful[(index*7+3)%len(useful)]
        target=match.group()
        wrong=distractors(target,text,index)
    opts=[target]+list(wrong)
    shift=(index+entry["part"])%len(opts)
    opts=opts[shift:]+opts[:shift]
    return dict(index=index,text=text,speaker=row["speaker"],gap=text[:match.start()]+"___"+text[match.end():],
                target=target,options=opts)


def stage_rows(entry,stage):
    first=(stage-1)*STAGE_SIZE
    return [sentence(entry,i) for i in range(first,min(first+STAGE_SIZE,len(entry["rows"])))]


def check(entry,index,mode,answer):
    item=sentence(entry,index)
    if mode in ("full","shadow"):
        alignment,score,total=dictation_diff(item["text"],answer)
        return dict(correct=score==total,alignment=alignment,score=score,total=total,
                    transcript=item["text"],mode=mode,
                    message=f"{score} of {total} words correct (word-edit comparison).")
    correct=normal(answer)==normal(item["target"])
    return dict(correct=correct,score=int(correct),total=1,transcript=item["text"],
                target=item["target"],mode=mode,message="Correct." if correct else "Review the missing word.")
