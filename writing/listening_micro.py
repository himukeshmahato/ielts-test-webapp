"""Original short listening exercises with explicit evidence segments.

Each bank question maps to its known answer-bearing utterance(s), by index,
not guessed keyword matches. New drills supplement skills missing in the bank.
No remote audio service, publisher material or database migration is required.
"""
from functools import lru_cache
import re
import unicodedata

from .original_listening import build_listening_test


def skill(key, group, title, detail, steps, example):
    return dict(key=key, group=group, title=title, detail=detail, steps=steps, example=example)


GROUPS = ["Listening foundations", "Question-type practice", "Academic listening", "Dictation and shadowing"]
SKILLS = [
    skill("spelling", GROUPS[0], "Names and spelling", "Catch letters and distinguish similar-sounding names.",
          ["Predict whether the gap needs a surname or first name.", "Listen to the spelled letters, not just the first pronunciation.", "Check the final spelling and any repeated letters."], "A speaker says a name and then spells it. Use the spelled form."),
    skill("numbers", GROUPS[0], "Numbers and confusing sounds", "Distinguish teen/tens and record the final number.",
          ["Listen to stress: fourteen and forty differ in stress and ending.", "Write the digits as you hear them.", "Wait for the confirmed figure if the speaker corrects a number."], "If the speaker corrects 14 to 40, enter 40."),
    skill("times", GROUPS[0], "Times and appointments", "Understand quarter past, half past and arrival versus start times.",
          ["Identify whether the question asks for arrival or start.", "Convert spoken times into a familiar written format.", "Check morning or afternoon if specified."], "Quarter past ten means 10:15."),
    skill("dates", GROUPS[0], "Dates and days", "Catch days, ordinal dates and revised arrangements.",
          ["Predict the required day or date.", "Listen for phrases such as moved to or instead.", "Use the final arrangement and follow the answer format."], "A booking moved from Tuesday to Thursday: enter Thursday."),
    skill("prices", GROUPS[0], "Prices and fees", "Separate normal prices, discounts and totals.",
          ["Read whether the blank already includes the currency.", "Distinguish the usual price from the amount payable.", "Record the final amount, not the first number."], "Usual £50, special rate £36: write 36 if £ is supplied."),
    skill("addresses", GROUPS[0], "Addresses and reference codes", "Record house numbers, street names and letter-number codes.",
          ["Predict the expected format from the form.", "Listen for each letter and digit.", "Notice corrections and preserve the order."], "K Q seven zero four becomes KQ704."),
    skill("corrections", GROUPS[0], "Distractors and changed answers", "Recognize when a speaker rejects or corrects a detail.",
          ["Hold the first plausible answer provisionally.", "Listen for but, actually, rather than and the final decision.", "Check that the answer matches the precise question."], "The advertised price may not be the price you pay."),
    skill("forms", GROUPS[1], "Form completion", "Extract specific personal or booking details.",
          ["Scan field labels and word limits.", "Predict the answer type, then listen for the matching detail.", "Check spelling and whether the unit is already printed."], "Maximum participants: enter a number, not a description."),
    skill("tables", GROUPS[1], "Table completion", "Follow row and column headings to the correct entry.",
          ["Read column headings first.", "Follow the speaker's order and the requested row.", "Write only the missing value, not repeated headings."], "A weekday fee is different from a weekend fee."),
    skill("maps", GROUPS[1], "Map and plan labelling", "Follow orientation, landmarks and relative positions.",
          ["Locate the entrance and north.", "Relate left/right to the direction you face.", "Select the letter at the described location."], "Facing north, the west side is on your left."),
    skill("mcq", GROUPS[1], "Multiple choice", "Identify the speaker's intended meaning and reject distractors.",
          ["Read the stem and compare options before playing.", "Listen to the whole exchange; the first option mentioned may be rejected.", "Choose the paraphrase that matches the final meaning."], "A change made for access is not necessarily an expansion."),
    skill("choose-two", GROUPS[1], "Choose two answers", "Distinguish confirmed reasons from rejected alternatives.",
          ["Read all options before listening.", "Mark the two explicitly supported choices.", "Check that exactly two options are selected."], "If cost and access are confirmed, do not select an attractive third option."),
    skill("matching", GROUPS[1], "Match speakers and opinions", "Track who says what in an exchange.",
          ["Identify the speaker labels before playback.", "Note each person's final position.", "Match meaning rather than repeated vocabulary."], "A speaker may mention an idea only to reject it."),
    skill("sentence", GROUPS[1], "Sentence completion", "Predict grammar and complete the sentence within the limit.",
          ["Read the words before and after the blank.", "Predict noun, verb or adjective.", "Use the spoken answer in a grammatical form and respect the limit."], "The team recorded ___. Look for a noun or noun phrase."),
    skill("notes", GROUPS[2], "Lecture note completion", "Catch technical terms and distinguish examples from key ideas.",
          ["Read the note before the lecture starts.", "Follow topic shifts and paraphrases.", "Write the term that completes the note exactly."], "A lecture may explain a concept before naming it."),
    skill("signposts", GROUPS[2], "Lecture signposts and organization", "Recognize transitions between points and stages.",
          ["Listen for first, next, finally and contrast markers.", "Notice whether the speaker is introducing a new point or summarizing.", "Use the signal to predict the next idea."], "Finally often introduces the last point, not necessarily the last sentence."),
    skill("discussion", GROUPS[2], "Academic discussion and opinions", "Follow decisions, limitations and agreements in Part 3.",
          ["Distinguish evidence, opinions and proposals.", "Listen for qualifications and disagreement.", "Choose the option matching what the students actually conclude."], "Further testing is different from proving a universal result."),
    skill("dictation", GROUPS[3], "Full-sentence dictation", "Listen and type an entire sentence, then inspect word-level differences.",
          ["Listen once for meaning.", "Replay for small words, endings and exact wording.", "Compare the typed sentence with the transcript."], "Listen for articles, prepositions and plural endings."),
    skill("gap", GROUPS[3], "Dictation · fill a gap", "Focus on a single missing word in a spoken sentence.",
          ["Read the surrounding words.", "Listen for the missing sound and its grammatical form.", "Check spelling after submission."], "The new route is more ___. The word must fit the adjective position."),
    skill("pick", GROUPS[3], "Dictation · pick the word", "Recognize confusing sounds using a choice of words.",
          ["Read the options and predict the sound difference.", "Listen to the whole sentence.", "Choose the word actually spoken, not just the plausible meaning."], "Station and situation differ in syllable count."),
    skill("shadow", GROUPS[3], "Shadowing and recording", "Listen and repeat, then compare your recording with the transcript.",
          ["Listen to the sentence at a comfortable speed.", "Repeat its thought groups and stress pattern aloud.", "Record, listen back and compare with the model; repeat as needed."], "Aim for intelligibility, not imitation of a particular accent."),
]
BY_KEY = {s["key"]: s for s in SKILLS}

# Explicit evidence mapping: question number within part -> inclusive clip lines.
# All indices are zero-based. Multiple utterances retain the relevant context.
MAP = {
    1: [(2,3),(4,5),(6,6),(6,6),(7,8),(9,10),(11,12),(13,13),(15,16),(17,18)],
    2: [(0,0),(1,1),(3,3),(5,5),(6,6),(7,7),(9,9),(10,10),(13,13),(14,14)],
    3: [(0,1),(2,2),(3,3),(4,5),(7,7),(8,8),(10,11),(12,12),(13,13),(15,15)],
    4: [(i,i) for i in range(2,12)],
}
BANK_SELECTION = {
    "spelling": [(1,0)], "numbers": [(1,5),(2,0),(3,1),(4,8)],
    "times": [(1,3)], "dates": [(1,2),(2,9),(3,9)],
    "prices": [(1,4)], "corrections": [(1,1),(1,2),(1,4),(3,1),(4,8),(4,9)],
    "forms": [(1,i) for i in (0,2,3,4,5,6,9)],
    "maps": [(2,i) for i in range(3,8)],
    "mcq": [(1,i) for i in (1,7,8)] + [(2,i) for i in (1,2,8)] + [(3,i) for i in (0,2,3,5,6,8)],
    "sentence": [(1,6),(1,9),(3,4),(3,7),(4,8),(4,9)],
    "notes": [(4,i) for i in range(10)],
    "discussion": [(3,i) for i in (0,2,3,5,6,8)],
}


@lru_cache(maxsize=1)
def bank():
    return tuple(build_listening_test(b,t) for b in range(1,21) for t in range(1,5))


def bank_clip(test, part, index):
    section=test["parts"][part-1]
    q=section["questions"][index]
    first,last=MAP[part][index]
    script=section["script"][first:last+1]
    options=[]
    if q["type"]=="mcq":
        options=[{"value":"ABC"[i],"label":v} for i,v in enumerate(q["options"])]
    elif q["type"]=="matching":
        options=[{"value":v[0],"label":v} for v in q["options"]]
    return dict(id=f"b{test['id']}-p{part}-q{index+1}", title=section["title"].split("—")[-1].strip(),
                source=test["title"]+f" · Part {part} · Q{(part-1)*10+index+1}", part=part,
                question=q["text"], answer=q["answer"].split("/"), explanation=q["explanation"],
                limit=q.get("max_words"), options=options, mode="choice" if options else "text",
                script=script, evidence=len(script)-1, diagram=section.get("diagram_svg","") if q["type"]=="matching" else "",
                difficulty="guided" if part<3 else "independent")


def line(speaker, text):
    return {"speaker":speaker,"text":text}


def original(key, i, title, question, answer, script, explanation, part=1, options=None, mode=None, limit=1, evidence=None, difficulty="guided"):
    return dict(id=f"x{i:02d}",title=title,source="Original short drill",part=part,
                question=question,answer=answer,script=script,explanation=explanation,
                mode=mode or ("choice" if options else "text"),options=options or [],limit=limit,
                evidence=len(script)-1 if evidence is None else evidence,diagram="",difficulty=difficulty)


def choices(values):
    return [{"value":chr(65+i),"label":v} for i,v in enumerate(values)]


def extra_drills(key):
    result=[]
    if key=="numbers":
        pairs=[(14,40),(13,30),(15,50),(16,60),(17,70),(18,80),(19,90),(40,14),(30,13),(50,15),(60,16),(70,17),(80,18),(90,19),(24,42),(35,53),(26,62),(49,94),(37,73),(68,86)]
        for i,(old,new) in enumerate(pairs,1):
            result.append(original(key,i,"Correct the quantity","Final number of tickets: ___",[str(new)],
                [line("Customer",f"Could I reserve {old} tickets?"),line("Customer",f"Sorry, I have checked the list. Make that {new} tickets, please.")],
                f"The customer corrects {old} to {new}. Enter the confirmed number."))
    elif key=="dates":
        days=["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
        months=["March","April","May","June","July","August","September","October","November","December"]
        ordinals=["first","second","third","fourth","fifth","sixth","seventh","eighth","ninth","tenth","eleventh","twelfth","thirteenth","fourteenth","fifteenth","sixteenth","seventeenth","eighteenth","nineteenth","twentieth"]
        for i in range(1,21):
            month=months[(i-1)%10];old=i;new=i+1 if i<20 else 1
            result.append(original(key,i,"Calendar change",f"The appointment is on which day of {month}? (Enter the day number.)",[str(new)],
                [line("Receptionist",f"We pencilled you in for the {ordinals[old-1]} of {month}."),line("Receptionist",f"That slot is no longer available. Your confirmed appointment is the {ordinals[new-1]} of {month}.")],
                f"The confirmed date is {new} {month}."))
    elif key=="addresses":
        streets=["Briar","Cedar","Maple","Willow","Hazel","Oak","Ash","Elm","Pine","Birch","Linden","Rowan","Ivy","Holly","Laurel","Beech","Alder","Chestnut","Yew","Poplar"]
        for i,street in enumerate(streets,1):
            if i<=10:
                n=14+i*3
                result.append(original(key,i,"Delivery address","House number: ___",[str(n)],
                    [line("Clerk",f"Is that {n+10} {street} Road?"),line("Caller",f"No, it is {n} {street} Road, next to the corner shop.")],
                    f"The caller confirms house number {n}, not {n+10}."))
            else:
                code=f"{chr(65+i%20)}{chr(65+(i+7)%20)}{210+i*13}"
                spoken=" ".join(code[:2])+" "+" ".join(code[2:])
                result.append(original(key,i,"Reference code","Booking reference (letters and digits, no spaces): ___",[code],
                    [line("Clerk","Please read the reference from your confirmation."),line("Caller",f"It is {spoken}. That is the complete code.")],
                    f"The letters and digits in order form {code}."))
    elif key=="tables":
        venues=["Museum","Gallery","Sports centre","Library","Garden","Aquarium","Arts centre","Theatre","Heritage centre","Science centre","Swimming pool","Climbing centre","Music hall","Craft studio","Park visitor centre","Railway museum","Botanical garden","Community hall","Workshop","Exhibition centre"]
        for i,venue in enumerate(venues,1):
            weekday=5+i;weekend=weekday+3
            d=original(key,i,venue,"Complete the weekend adult fee (£): ___",[str(weekend)],
                [line("Guide",f"The adult weekday admission to the {venue.lower()} is {weekday} pounds. At weekends adults pay {weekend} pounds. Children pay {max(1,weekday-3)} pounds on either day.")],
                f"The weekend adult fee is {weekend}; {weekday} applies on weekdays.",part=2)
            d["table"]={"headers":["Ticket","Weekday (£)","Weekend (£)"],"rows":[["Adult",str(weekday),"?"],["Child",str(max(1,weekday-3)),str(max(1,weekday-3))]]}
            result.append(d)
    elif key in ("choose-two","matching"):
        topics=[
            ("Community garden","easier access to green space","meeting neighbours","lower bus fares","longer opening hours"),
            ("Study centre","quiet work areas","access to computers","free meals","sports coaching"),
            ("Travel scheme","reliable services","affordable tickets","larger car parks","new shops"),
            ("Library project","longer opening hours","better digital resources","new sports courts","free transport"),
            ("Course design","practical demonstrations","individual feedback","formal certificates","expensive equipment"),
            ("Volunteer programme","clear roles","regular meetings","extra funding","new software"),
            ("Museum visit","interactive exhibits","helpful guides","lower parking charges","free food"),
            ("Research plan","comparable groups","consistent measurements","larger posters","a more expensive laptop"),
            ("School initiative","more reading time","small discussion groups","longer exams","new uniforms"),
            ("Local market","fresh produce","support for local sellers","free parking","later bus services"),
            ("Energy project","reduced waste","lower running costs","more storage space","new furniture"),
            ("Walking trail","clear signs","accessible paths","new cafés","higher admission fees"),
            ("Community event","inclusive activities","easy access","expensive prizes","long speeches"),
            ("Online course","flexible study times","replayable lessons","shorter textbooks","printed certificates"),
            ("Workplace change","fewer interruptions","better coordination","larger desks","new uniforms"),
            ("Public park","shade in summer","places to sit","larger car parks","more shops"),
            ("Training day","relevant examples","opportunities to practise","longer lectures","formal examinations"),
            ("Recycling service","simple instructions","regular collection","new street lamps","lower rents"),
            ("Arts programme","affordable classes","experienced tutors","free equipment for everyone","more competitions"),
            ("Language club","conversation practice","supportive feedback","long grammar lectures","written examinations")]
        for i,(topic,a,b,c,d) in enumerate(topics,1):
            if key=="choose-two":
                opts=[a,b,c,d];shift=i%4;opts=opts[shift:]+opts[:shift]
                ans=[chr(65+opts.index(a)),chr(65+opts.index(b))]
                result.append(original(key,i,topic,"Choose TWO benefits the speakers agree are important.",ans,
                    [line("Maya",f"I thought we might emphasize {c}, but that is not part of this proposal."),line("Jonas",f"I agree. The important benefits are {a} and {b}. We cannot promise {d}.")],
                    f"The confirmed benefits are {a} and {b}. The other possibilities are rejected.",part=3,options=choices(opts),mode="multi"))
            else:
                opts=["Maya","Jonas","Both"];wanted="A" if i%2 else "B"
                script=[line("Maya",f"For me, the main benefit is {a}. I am less interested in {b}."),line("Jonas",f"I see it differently. I would prioritize {b}, not {a}.")]
                target=a if wanted=="A" else b
                result.append(original(key,i,topic,f"Who prioritizes {target}?",[wanted],script,
                    f"{opts[ord(wanted)-65]} explicitly prioritizes {target}; the other speaker has a different priority.",part=3,options=choices(opts),evidence=0 if wanted=="A" else 1))
    elif key=="signposts":
        signals=[("To begin with","Introduces the first point"),("However","Introduces a contrast"),("For example","Introduces an example"),("Finally","Introduces the final point"),("In contrast","Introduces a contrast"),("In other words","Restates an idea"),("As a result","Introduces a consequence"),("To sum up","Summarizes the main points"),("The next issue is","Introduces a new point"),("More importantly","Emphasizes a point")]
        tails=["the initial record needs careful checking","the figures do not tell the whole story","one small case illustrates the method","we need to consider the limits of the study","the second group showed a different pattern","the two measures represent different things","the team revised its recommendation","our evidence supports further investigation","the researchers must record the conditions","the findings should be interpreted cautiously"]
        for i,(signal,meaning) in enumerate(signals,1):
            opts=[meaning,"Introduces a date or price","Spells a person's name","Asks a direct question"]
            shift=i%4;opts=opts[shift:]+opts[:shift]
            result.append(original(key,i,"Lecture transition","What is the function of the opening signal?",[chr(65+opts.index(meaning))],
                [line("Lecturer",signal+", "+tails[i-1]+".")],f"The phrase {signal} signals: {meaning.lower()}.",part=4,options=choices(opts)))
    return result


# Curated sentence drills: target word and three plausible sound/meaning distractors.
# These same sentences are intentionally reusable in distinct practice modes.
SENTENCES = [
(1,"The library closes at nine thirty.","thirty",["thirteen","forty","three"]),
(1,"Please bring your notebook to the workshop.","notebook",["notepad","textbook","handbook"]),
(1,"The appointment has been moved to Thursday.","Thursday",["Tuesday","Wednesday","Friday"]),
(1,"The total fee includes all the materials.","materials",["material","meals","manuals"]),
(1,"Your booking reference is printed on the confirmation.","reference",["preference","difference","conference"]),
(1,"The entrance is beside the pharmacy.","pharmacy",["factory","library","gallery"]),
(1,"We need a deposit before the course begins.","deposit",["receipt","discount","payment"]),
(1,"The instructor will provide individual feedback.","individual",["independent","additional","initial"]),
(1,"There are only fifteen places left.","fifteen",["fifty","fourteen","sixteen"]),
(1,"Could you confirm the spelling of your surname?","surname",["first name","street name","username"]),
(2,"The garden is immediately opposite the main entrance.","opposite",["outside","alongside","behind"]),
(2,"Visitors can return later on the same day.","return",["remain","reserve","receive"]),
(2,"The exhibition features objects from local workshops.","objects",["subjects","projects","products"]),
(2,"Follow the path towards the northern boundary.","boundary",["building","balcony","beyond"]),
(2,"The new ramp improves access for wheelchair users.","access",["excess","assess","assets"]),
(2,"The guided tour lasts approximately forty minutes.","forty",["fourteen","four","fifty"]),
(2,"Please collect a map from the reception desk.","reception",["reservation","registration","selection"]),
(2,"The demonstration takes place in the eastern building.","eastern",["western","central","southern"]),
(2,"The original building was converted into a gallery.","converted",["constructed","connected","covered"]),
(2,"Refreshments are available near the courtyard.","courtyard",["coastguard","car park","courtroom"]),
(3,"We should explain the limitations of our research.","limitations",["locations","illustrations","invitations"]),
(3,"The participants completed the survey independently.","independently",["immediately","individually","initially"]),
(3,"The results suggest a need for further investigation.","investigation",["investment","innovation","information"]),
(3,"We cannot assume that the groups are equivalent.","equivalent",["evident","equal","efficient"]),
(3,"The presentation should focus on the evidence.","evidence",["events","experience","elements"]),
(3,"We recorded the measurements at regular intervals.","intervals",["interviews","interventions","interests"]),
(3,"The original proposal was too ambitious.","ambitious",["ambiguous","anxious","additional"]),
(3,"The deadline was extended by two weeks.","extended",["intended","attended","expanded"]),
(3,"Both approaches have advantages and disadvantages.","approaches",["applications","appointments","appropriate"]),
(3,"We need to distinguish correlation from causation.","causation",["conversation","calculation","correction"]),
(4,"Repeated observations help researchers identify patterns.","observations",["operations","organizations","obligations"]),
(4,"The initial measurement provides a useful baseline.","baseline",["boundary","background","balance"]),
(4,"The process depends on the availability of resources.","availability",["ability","variability","reliability"]),
(4,"Environmental conditions can influence the outcome.","influence",["include","introduce","increase"]),
(4,"The sample was collected from the upper layer.","layer",["later","label","level"]),
(4,"The findings should be interpreted with caution.","caution",["question","condition","option"]),
(4,"The system requires regular maintenance.","maintenance",["management","measurement","movement"]),
(4,"The researchers excluded incomplete records.","excluded",["included","concluded","extended"]),
(4,"The second phase involves comparing the two methods.","phase",["face","place","phrase"]),
(4,"A consistent procedure improves the reliability of results.","reliability",["availability","responsibility","flexibility"]),
]


def sentence_drills(key):
    items=[]
    for i,(part,sentence,target,wrong) in enumerate(SENTENCES,1):
        mode={"dictation":"dictation","gap":"text","pick":"choice","shadow":"shadow"}[key]
        prompt="Type the complete sentence you hear." if key=="dictation" else "Listen and repeat the sentence aloud." if key=="shadow" else re.sub(r"\b"+re.escape(target)+r"\b","___",sentence,count=1,flags=re.I)
        opts=[]
        ans=[sentence] if mode in ("dictation","shadow") else [target]
        if key=="pick":
            values=[target]+wrong;shift=i%4;values=values[shift:]+values[:shift];opts=choices(values)
            ans=[chr(65+values.index(target))]
        items.append(original(key,i,f"Sentence {i:02d} · Part {part}",prompt,ans,[line("Speaker",sentence)],
                    "Compare each word with the spoken sentence, including small words and endings." if key in ("dictation","shadow") else f"The spoken word is {target}.",
                    part=part,options=opts,mode=mode,limit=None,difficulty="guided" if part<3 else "independent"))
    return items


@lru_cache(maxsize=None)
def exercises(key):
    if key not in BY_KEY:
        return ()
    if key in ("dictation","gap","pick","shadow"):
        return tuple(sentence_drills(key))
    items=extra_drills(key)
    for test in bank() if key in BANK_SELECTION else ():
        items.extend(bank_clip(test,part,index) for part,index in BANK_SELECTION[key])
    return tuple(items)


def get_exercise(key, ident):
    if key not in BY_KEY:
        return None
    return next((x for x in exercises(key) if x["id"]==ident),None)


def normal(value):
    return " ".join(unicodedata.normalize("NFKC",str(value)).casefold().strip().split())


def word_tokens(value):
    return re.findall(r"[^\W_]+(?:['’\-][^\W_]+)*",normal(value),flags=re.UNICODE)


def dictation_diff(expected, given):
    """Word-level Levenshtein alignment; insertion, deletion, substitution."""
    a,b=word_tokens(expected),word_tokens(given)
    rows=[[0]*(len(b)+1) for _ in range(len(a)+1)]
    for i in range(len(a)+1): rows[i][0]=i
    for j in range(len(b)+1): rows[0][j]=j
    for i in range(1,len(a)+1):
        for j in range(1,len(b)+1):
            rows[i][j]=min(rows[i-1][j]+1,rows[i][j-1]+1,rows[i-1][j-1]+(a[i-1]!=b[j-1]))
    i,j=len(a),len(b);alignment=[]
    while i or j:
        if i and j and rows[i][j]==rows[i-1][j-1]+(a[i-1]!=b[j-1]):
            alignment.append({"expected":a[i-1],"given":b[j-1],"status":"correct" if a[i-1]==b[j-1] else "changed"});i-=1;j-=1
        elif i and rows[i][j]==rows[i-1][j]+1:
            alignment.append({"expected":a[i-1],"given":"","status":"missed"});i-=1
        else:
            alignment.append({"expected":"","given":b[j-1],"status":"extra"});j-=1
    return list(reversed(alignment)), max(0,len(a)-rows[len(a)][len(b)]),len(a)


def check_answer(item, value):
    mode=item["mode"]
    if mode=="shadow":
        return {"correct":None,"message":"Recording and comparison are self-reviewed; no pronunciation score is inferred."}
    if mode=="dictation":
        alignment,score,total=dictation_diff(item["answer"][0],value)
        return {"correct":score==total,"alignment":alignment,"score":score,"total":total,
                "message":f"{score} of {total} words correct (word-edit scoring)."}
    if mode=="multi":
        correct=sorted(value)==sorted(item["answer"])
    elif mode=="choice":
        correct=value in item["answer"]
    else:
        given=normal(value)
        # A word limit counts hyphenated compounds as one; times may include am/pm.
        too_long=item["limit"] and len(given.split())>item["limit"] and given not in [normal(x) for x in item["answer"] if re.match(r"^\d",x)]
        correct=not too_long and given in [normal(x) for x in item["answer"]]
        if too_long:
            return {"correct":False,"message":"Answer exceeds the stated word limit."}
    return {"correct":bool(correct),"message":"Correct." if correct else "Not quite. Review the answer-bearing line."}
