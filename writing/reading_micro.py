"""Evidence-led micro-reading exercises; all material is independently authored."""
from functools import lru_cache
from html import escape
import re
import unicodedata

from .original_reading import build_reading_test
from .reading_micro_data import PASSAGES
from .reading_diagram_data import SYSTEMS, FLOWS


def skill(key, group, title, detail, steps, example):
    return dict(key=key, group=group, title=title, detail=detail, steps=steps, example=example)


GROUPS = ["Reading foundations", "Judgment and matching", "Multiple choice and comprehension", "Completion and short answers"]
SKILLS = [
    skill("skim", GROUPS[0], "Skimming and main ideas", "Identify the central message rather than a single supporting detail.",
          ["Read the title and each paragraph's opening and closing sentences.", "Summarize the whole text in a few words.", "Reject headings that describe only one example or an unsupported claim."], "A text about a successful pilot and its limits is not simply a text about success."),
    skill("scan", GROUPS[0], "Scanning and locating evidence", "Locate the paragraph containing a precise fact.",
          ["Underline the key noun, number or requested detail.", "Scan for related terms and synonyms.", "Read around the match to verify that it answers the exact question."], "For a question about the initial record, distinguish the original record from a later revision."),
    skill("paraphrase", GROUPS[0], "Paraphrase recognition", "Connect different wording with the same meaning.",
          ["Identify what the question really means.", "Look for a synonym or a different grammatical structure.", "Check qualifiers, comparisons and whether the meaning is preserved."], "A result not sufficient to justify expansion means that more evidence is needed."),
    skill("reference", GROUPS[0], "Reference words and pronouns", "Identify what a pronoun or demonstrative refers to.",
          ["Find the reference word in the paragraph.", "Look at nearby nouns and check number and meaning.", "Replace the pronoun with the candidate noun phrase and reread."], "In 'the researchers collected samples and tested them', them refers to samples."),
    skill("inference", GROUPS[0], "Inference and implication", "Draw the conclusion supported by the text, without adding assumptions.",
          ["Find the stated facts or reasoning.", "Connect them using a small, justified inference.", "Reject claims that are stronger, broader or unrelated to the evidence."], "A short trial supports further investigation, not a universal guarantee."),
    skill("tfng", GROUPS[1], "True / False / Not Given", "Distinguish agreement, explicit contradiction and missing information.",
          ["Find the precise claim and all its qualifiers.", "Choose TRUE if the text establishes it; FALSE if the text contradicts it.", "Choose NOT GIVEN when neither agreement nor contradiction can be established from the entire passage."], "A study lasted six weeks. 'It lasted eight weeks' is FALSE. 'It was publicly funded' is NOT GIVEN if funding is absent."),
    skill("ynng", GROUPS[1], "Yes / No / Not Given", "Identify the writer's views, not merely facts or your own opinions.",
          ["Locate statements expressing the writer's position.", "Choose YES for agreement and NO for a directly opposing position.", "Choose NOT GIVEN if the writer does not state the relevant view."], "The writer supports retaining libraries. A claim that the writer supports closing them is NO."),
    skill("headings", GROUPS[1], "Matching headings", "Select the heading covering a paragraph's overall function.",
          ["Read the specified paragraph for its main idea.", "Distinguish the topic from the point made about it.", "Reject options based only on a striking word or detail."], "A paragraph about a large gain that needs qualification is not simply about the largest figure."),
    skill("information", GROUPS[1], "Matching information", "Find the paragraph containing the requested information.",
          ["Identify what kind of information is requested.", "Scan for paraphrases across all paragraphs.", "Check the whole relevant statement before selecting its letter."], "A restriction and its effects belong together in the paragraph that explains both."),
    skill("features", GROUPS[1], "Matching features and people", "Associate findings, views or responsibilities with the correct person.",
          ["Identify all available people or categories.", "Find each name and its associated action or statement.", "Check attribution carefully; do not confuse adjacent researchers."], "One researcher measures performance while another interviews participants."),
    skill("endings", GROUPS[1], "Matching sentence endings", "Choose a grammatical ending that expresses a supported fact.",
          ["Read the sentence beginning and predict a suitable ending.", "Find the relevant passage information.", "Check both grammatical fit and exact meaning."], "A device introduced before assessment is different from one added after the trial."),
    skill("mcq", GROUPS[2], "Multiple choice", "Choose the option best supported by the passage.",
          ["Read the question and compare the options.", "Locate the relevant paragraph and identify the claim.", "Reject options that contradict, exaggerate or introduce unsupported information."], "A result supports limited testing, not immediate universal adoption."),
    skill("multi", GROUPS[2], "Choose two answers", "Identify two independently supported options.",
          ["Read every option and the required number of choices.", "Find support for each potential answer.", "Select exactly two supported choices; check the others are not established."], "If the study recorded time and cost, do not select an unmeasured satisfaction score."),
    skill("sentence", GROUPS[3], "Sentence completion", "Extract exact words or numbers that fit the sentence.",
          ["Predict the required word class and meaning.", "Scan for the corresponding information.", "Copy the answer accurately and follow the word limit."], "The study involved ___ participants: the blank requires a number."),
    skill("summary", GROUPS[3], "Summary completion", "Follow a paraphrased summary and recover the missing expression.",
          ["Read the summary to identify its topic and flow.", "Locate the equivalent idea in the passage.", "Copy only the missing words and check grammatical fit."], "A summary of a trial may paraphrase the original wording around a missing noun."),
    skill("table", GROUPS[3], "Table completion", "Use headings, units and row labels to locate missing data.",
          ["Read both the column and row labels.", "Locate the exact measurement or category in the passage.", "Enter only the missing value, without repeating a supplied unit."], "A table headed litres already gives the unit; enter the number only."),
    skill("flow", GROUPS[3], "Flow-chart completion", "Follow a procedure and supply the omitted stage.",
          ["Read the arrows in order.", "Find the sequence markers in the passage.", "Identify the missing stage without adding a new operation."], "Inspect → test → record condition → release."),
    skill("diagram", GROUPS[3], "Diagram labelling", "Match a described component to its physical position or function.",
          ["Read the diagram and the surrounding labels.", "Find location and function descriptions in the passage.", "Enter the exact component name within the word limit."], "A wick carries water from a reservoir into a soil tray."),
    skill("short", GROUPS[3], "Short-answer questions", "Answer precisely using words from the passage.",
          ["Identify the question word: who, where, what, how many or when.", "Locate the exact answer in the text.", "Give only the required phrase or number, within the word limit."], "What did the team introduce? Enter the name of the aid, not a complete sentence."),
]
BY_KEY = {s["key"]: s for s in SKILLS}
BANK_TYPES = {"tfng":"tfng", "matching_headings":"headings", "matching_info":"information",
              "mcq":"mcq", "completion":"sentence"}


@lru_cache(maxsize=1)
def bank():
    return tuple(build_reading_test(b,t) for b in range(1,21) for t in range(1,5))


def bank_evidence(q):
    if q["type"]=="tfng" and q["answer"]=="NOT GIVEN":
        return []
    # The original bank explicitly records its evidence paragraph in every
    # answer explanation except NOT GIVEN; matching questions have stable keys.
    found=re.search(r"\bParagraph ([A-H])\b",q["explanation"],re.I)
    if not found:
        raise ValueError("Bank question lacks an explicit evidence reference")
    return [ord(found.group(1).upper())-65]


def bank_item(test, p, i, key):
    passage=test["passages"][p]
    q=passage["questions"][i]
    evidence=bank_evidence(q)
    ident=f"b{test['id']}-p{p+1}-q{i+1}"
    options=[]
    mode="text"
    question=q["text"]
    answer=[str(q["answer"])]
    explanation=q["explanation"]
    if key=="scan":
        if len(evidence)!=1:
            raise ValueError("Scanning requires a unique known evidence paragraph")
        question="Which paragraph contains the information needed to answer this question?\n"+re.sub(r"^Write NO MORE THAN THREE WORDS AND/OR A NUMBER\. ","",question)
        answer=[chr(65+evidence[0])]
        options=[{"value":c,"label":"Paragraph "+c} for c in "ABCDEFGH"]
        mode="choice"
    elif q["type"]=="tfng":
        options=[{"value":v,"label":v.title()} for v in ("TRUE","FALSE","NOT GIVEN")]
        mode="choice"
    elif q["type"]=="matching_headings":
        options=[{"value":v.split(". ",1)[0],"label":v} for v in q["options"]]
        mode="choice"
    elif q["type"]=="matching_info":
        options=[{"value":v,"label":"Paragraph "+v} for v in q["options"]]
        mode="choice"
    elif q["type"]=="mcq":
        options=[{"value":chr(65+j),"label":v} for j,v in enumerate(q["options"])]
        mode="choice"
    return dict(id=ident,title=passage["title"],source=test["title"]+f" · Passage {p+1} · Question {i+1}",
                part=p+1,paragraphs=passage["paragraphs"],question=question,answer=answer,
                explanation=explanation,evidence=evidence,options=options,mode=mode,
                limit=q.get("max_words") if mode=="text" else None,level="full",
                table=None,flow=None,diagram=None)


def extra_item(passage,index,q):
    options=list(q.get("options",[]))
    # Deterministic option rotation prevents a predictable correct position.
    if q["key"]!="ynng" and options:
        shift=index%len(options)
        options=options[shift:]+options[:shift]
    if q["key"]=="ynng":
        choices=[{"value":v,"label":v.title()} for v in options]
        answer=q["answer"]
    else:
        choices=[{"value":chr(65+j),"label":v} for j,v in enumerate(options)]
        mapping={v["label"]:v["value"] for v in choices}
        answer=[mapping[a] for a in q["answer"]] if choices else q["answer"]
    return dict(id=f"x{index:02d}",title=passage["title"],source="Original short reading drill",part=None,
                paragraphs=passage["paragraphs"],question=q["q"],answer=answer,
                explanation=q["ex"],evidence=q["e"],options=choices,mode=q["mode"],
                limit=q.get("limit"),level="short",table=q.get("table"),flow=None,diagram=None)


def diagram_item(index,spec):
    title,a,b,c,d,paragraph,ex=spec
    # A simple original schematic with a highlighted blank component.
    # Use actual placement/relationship for each system, not generic flow.
    configs=[
        [(18,20,160,36),(220,20,170,36),(220,96,170,98),(405,157,105,38)],
        [(62,20,392,220),(87,44,340,170),(105,61,300,135),(221,235,90,28)],
        [(70,173,380,72),(220,108,65,98),(70,70,380,66),(160,15,200,48)],
        [(82,220,210,34),(156,28,57,190),(213,53,195,43),(407,53,85,43)],
        [(35,25,455,230),(62,48,400,185),(89,75,345,130),(276,117,120,40)],
        [(18,168,94,54),(130,153,255,64),(194,26,130,44),(343,30,142,36)],
        [(170,14,180,38),(117,69,286,62),(117,140,286,62),(150,217,220,53)],
        [(105,12,295,36),(120,61,230,80),(115,154,295,54),(130,222,270,41)],
    ]
    # Each blank corresponds to the answer-bearing component in its paragraph.
    target=[1,3,1,3,3,2,2,2][index-1]
    names=[a,b,c,d];rects=configs[index-1]
    shapes=[]
    for j,(x,y,w,h) in enumerate(rects):
        is_blank=j==target
        color="#dbeafe" if is_blank else "#f1f5f9"
        shapes.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{color}" stroke="#64748b" stroke-width="2"/>')
        # Nested shapes are labelled with external callouts rather than
        # drawing text that would be obscured by the child shapes.
    # Label each component in a separate legend with its number; number markers
    # are placed within visible edges of its rectangle.
    for j,(x,y,w,h) in enumerate(rects):
        shapes.append(f'<circle cx="{x+14}" cy="{y+14}" r="10" fill="#1e3a8a"/><text x="{x+14}" y="{y+18}" fill="white" font-size="12" text-anchor="middle">{j+1}</text>')
    svg='<svg viewBox="0 0 530 285" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Numbered schematic of '+escape(title,quote=True)+'"><rect width="530" height="285" fill="#fff"/>'+''.join(shapes)+'</svg>'
    # Labels include the numbered component so the text and visual agree.
    labels=[{"number":i+1,"label":"___" if i==target else name} for i,name in enumerate(names)]
    return dict(id=f"d{index:02d}",title=title,source="Original physical-structure schematic",part=None,
                paragraphs=[paragraph],question=f"Label component {target+1} in the schematic. Write NO MORE THAN THREE WORDS.",
                answer=[names[target]],explanation=ex,evidence=[0],options=[],mode="text",limit=3,
                level="short",table=None,flow=None,diagram={"svg":svg,"labels":labels})


def flow_item(index,spec):
    title,stages,paragraph,answer,ex=spec
    return dict(id=f"f{index:02d}",title=title,source="Original process reading drill",part=None,
                paragraphs=[paragraph],question="Complete the missing stage. Write NO MORE THAN THREE WORDS.",
                answer=[answer],explanation=ex,evidence=[0],options=[],mode="text",limit=3,
                level="short",table=None,flow=["___" if x==answer else x for x in stages],diagram=None)


@lru_cache(maxsize=19)
def exercises(key):
    if key not in BY_KEY:
        return ()
    items=[extra_item(p,i,q) for i,p in enumerate(PASSAGES,1) for q in p["items"] if q["key"]==key]
    if key=="diagram":
        items.extend(diagram_item(i,s) for i,s in enumerate(SYSTEMS,1))
    elif key=="flow":
        items.extend(flow_item(i,s) for i,s in enumerate(FLOWS,1))
    elif key in BANK_TYPES.values() or key=="scan":
        for test in bank():
            for p,passage in enumerate(test["passages"]):
                for i,q in enumerate(passage["questions"]):
                    if BANK_TYPES[q["type"]]==key or (key=="scan" and q["type"]=="completion"):
                        items.append(bank_item(test,p,i,key))
    return tuple(items)


def get_exercise(key, ident):
    if key not in BY_KEY:
        return None
    return next((x for x in exercises(key) if x["id"]==ident),None)


def normal(value):
    return " ".join(unicodedata.normalize("NFKC",str(value)).casefold().strip().split())


def check_answer(item,value,marked):
    if item["mode"]=="multi":
        correct=sorted(value)==sorted(item["answer"])
    elif item["mode"]=="choice":
        correct=value in item["answer"]
    else:
        given=normal(value)
        if item["limit"] and len(given.split())>item["limit"]:
            return {"correct":False,"message":"Your answer exceeds the word limit.",
                    "evidence_match":None if not item["evidence"] or not marked else sorted(marked)==sorted(item["evidence"])}
        correct=given in [normal(a) for a in item["answer"]]
    # Evidence selection is optional and separate from answer correctness.
    match=sorted(marked)==sorted(item["evidence"]) if marked and item["evidence"] else None
    return {"correct":bool(correct),"message":"Correct." if correct else "Not quite. Review the evidence and explanation.",
            "evidence_match":match}
