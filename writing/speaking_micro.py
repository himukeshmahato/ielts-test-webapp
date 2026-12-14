"""Speaking micro-practice: original techniques, model answers and exam-bank prompts."""
from functools import lru_cache
from .speaking_micro_part1 import PART1
from .speaking_micro_data import CARDS, PART3, PRONUNCIATION
from .original_speaking import build_speaking_test


def skill(key,part,title,detail,steps,example,model,checks,seconds=45,prep=0,level="guided",kind="speech"):
    return dict(key=key,part=part,title=title,detail=detail,steps=steps,example=example,model=model,
                checks=checks,seconds=seconds,prep=prep,level=level,kind=kind)


P2 = [
    ("plan","Plan with keywords","Use the preparation minute to organize the cue points, not write a script.",
     ["Choose one real or plausible example.","Write one or two keywords per cue point.","Speak a short outline in a logical order."],
     "Describe a skill you learned.","Bicycle repair: puncture; neighbour and video; finding the hole; independence.",
     ["Notes cover the cue points","Ideas arranged in a useful order","Short keywords rather than a memorized script"],30,60),
    ("opening","Start the long turn","Introduce the topic clearly and give context without repeating every cue point.",
     ["Name the person, place, event or object.","Give a brief time or place reference if relevant.","Move naturally into the story or description."],
     "Describe a place you enjoy visiting.","I'd like to describe a small library near my home that I visit at weekends.",
     ["Clear subject","Relevant context","Natural opening"],30,30),
    ("sequence","Tell a coherent story","Link events or descriptive details in a meaningful order.",
     ["Choose a chronological or spatial order that suits the card.","Use specific actions and transitions.","Maintain consistent time references."],
     "Describe a day that went differently from your plan.","At first, I missed the bus. While waiting for the next one, I met an old friend. Eventually, we decided to walk together.",
     ["Logical sequence","Specific connected details","Accurate tense choices"],60,40),
    ("detail","Add meaningful details","Develop an important cue point with description, explanation or a specific moment.",
     ["Select the cue point you want to develop.","Add a concrete detail instead of repeating the point.","Explain why it mattered."],
     "Describe a useful object.","The lamp has an adjustable arm, so I can direct the light towards my notes without lighting the whole room.",
     ["Specific relevant details","Explanation adds meaning","Natural descriptive language"],45,30),
    ("extend","Develop a longer answer","Extend the talk with a connected anecdote or reflection when you need more development.",
     ["Choose one detail already introduced.","Explain what happened next or why it matters.","Link the new material back to the cue card."],
     "Describe a skill you learned.","At first I needed help every time. After a few attempts I could do the simpler tasks alone, which gave me more confidence.",
     ["New relevant development","Connected to original topic","No unnecessary repetition"],60,40),
    ("ending","Finish with a reflection","Give a natural closing that explains the significance of the experience.",
     ["Return to why the person, event or object matters.","Summarize your feeling or what you learned.","Finish naturally instead of adding unrelated material."],
     "Describe a memorable journey.","Looking back, the delay mattered less than the discovery. It taught me to allow a little flexibility when I travel.",
     ["Personal significance explained","Closing follows the story","No unrelated new topic"],30,20),
    ("long-turn","Complete a cue-card response","Use all the cue points to sustain a connected long turn.",
     ["Take up to one minute to plan with keywords.","Speak in connected thought groups and develop details.","Aim for one to two minutes; finish naturally."],
     "Describe an achievement.","Introduce the achievement, explain the motivation and practice, describe the result, and reflect on what changed.",
     ["Cue points addressed","Ideas developed and logically ordered","Sustained relevant response"],120,60),
]
SKILLS=[]
for key,title,detail,steps,example,model,rows in PART1:
    SKILLS.append(skill("p1-"+key,1,title,detail,steps,example,model,
        ["Directly addresses the question","Uses the target technique appropriately","Develops a natural relevant response"],
        seconds=40,level="foundation" if key in ("direct","past","common","future","preferences","reason") else "developing"))
for key,title,detail,steps,example,model,checks,seconds,prep in P2:
    SKILLS.append(skill("p2-"+key,2,title,detail,steps,example,model,checks,seconds,prep,"developing"))
for key,title,detail,steps,example,model,rows in PART3:
    SKILLS.append(skill("p3-"+key,3,title,detail,steps,example,model,
        ["Answers the specific discussion question","Applies the target reasoning technique","Uses clear connected supporting language"],60,0,"advanced"))
for key,title,detail,steps,example,rows in PRONUNCIATION:
    SKILLS.append(skill("pron-"+key,0,title,detail,steps,example,example,
        ["Listened to the model and my recording","Checked the target sound or stress pattern","Repeated the sentence at a comfortable pace"],
        30,0,"all levels","pronunciation"))
for part in (1,2,3):
    reference={1:"direct",2:"long-turn",3:"opinion"}[part]
    base=next(s for s in SKILLS if s["key"]==f"p{part}-{reference}")
    SKILLS.append(dict(base,key=f"topic-{part}",title=f"Part {part} · Individual exam-bank prompts",
        detail="Practise a single original exam-bank question or cue card, then review your own response.",
        level="all levels",kind="topic",seconds=120 if part==2 else 60 if part==3 else 40,prep=60 if part==2 else 0))
BY_KEY={s["key"]:s for s in SKILLS}


def exercise(ident,title,prompt,sample,source="Original micro-practice",bullets=None,focus="",notes=None):
    return dict(id=ident,title=title,prompt=prompt,sample=sample,source=source,
                bullets=bullets or [],focus=focus,notes=notes or [])


@lru_cache(maxsize=3)
def topic_bank(part):
    seen=set();result=[]
    for book in range(1,21):
        for number in range(1,5):
            test=build_speaking_test(book,number)
            if part==2:
                card=test["part2"]
                entries=[(card["topic"],list(card["bullets"])+([card["closing"]] if card.get("closing") else []),card["topic"])]
            else:
                entries=[(q,[],test[f"part{part}_topic"]) for q in test[f"part{part}"]]
            for i,(prompt,bullets,title) in enumerate(entries,1):
                signature=(prompt,tuple(bullets))
                if signature in seen: continue
                seen.add(signature)
                result.append(exercise(f"b{test['id']}-q{i}",title,prompt,"",test["title"],bullets,
                    "Use the technique and give your own answer; no fixed personal experience is required."))
    return tuple(result)


@lru_cache(maxsize=40)
def exercises(key):
    s=BY_KEY.get(key)
    if not s:return ()
    if s["kind"]=="topic":return topic_bank(s["part"])
    if s["kind"]=="pronunciation":
        row=next(r for r in PRONUNCIATION if "pron-"+r[0]==key)
        return tuple(exercise(f"x{i:02d}",f"Sentence {i:02d}",line,line,focus="Listen to the sentence, then repeat and compare your recording.") for i,line in enumerate(row[5],1))
    if s["part"]==2:
        typ=key[3:]
        result=[]
        for i,(title,prompt,bullets,notes,opening,sequence,detail,ending,extra) in enumerate(CARDS,1):
            sample={"plan":"; ".join(notes),"opening":opening,"sequence":sequence,"detail":detail,
                    "extend":extra,"ending":ending,"long-turn":" ".join([opening,sequence,detail,extra,ending])}[typ]
            focus={"plan":"Prepare keywords for all four cues, then say a short outline.",
                   "opening":"Say only the opening and context.",
                   "sequence":"Develop a coherent section using time or descriptive order.",
                   "detail":"Choose an important cue point and explain it with a specific detail.",
                   "extend":"Add a relevant connected section beyond your initial description.",
                   "ending":"Speak only a meaningful closing reflection.",
                   "long-turn":"Give the full long turn, developing all the cue points."}[typ]
            result.append(exercise(f"x{i:02d}",title,prompt,sample,bullets=bullets,focus=focus,notes=notes))
        return tuple(result)
    rows=PART1 if s["part"]==1 else PART3
    row=next(r for r in rows if f"p{s['part']}-"+r[0]==key)
    return tuple(exercise(f"x{i:02d}",prompt,prompt,model) for i,(prompt,model) in enumerate(row[6],1))


def get_exercise(key,ident):
    if key not in BY_KEY:return None
    item=next((x for x in exercises(key) if x["id"]==ident),None)
    return dict(item,skill=BY_KEY[key]) if item else None
