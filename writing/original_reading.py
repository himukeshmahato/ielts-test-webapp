"""Original academic reading practice: 20 books, four complete tests each.

Each book explores three different subjects through four distinct fictional
case-study designs. The scenarios, numbers, institutions and findings are
invented for reading practice, not representations of published research.
Question keys refer to explicit evidence in the corresponding passage.
"""

from random import Random

from .original_reading_data import PROFILES

BOOK_COUNT = 20
TESTS_PER_BOOK = 4

_VARIANTS = (
    {
        "name": "From proposal to evidence",
        "design": "paired comparison",
        "record": "baseline",
        "follow": "checklist",
        "condition": "ordinary operating conditions",
        "headings": [
            "A practical difficulty becomes a research question",
            "Creating a fair comparison before making a change",
            "Recording the process as well as the outcome",
            "An improvement that needs careful interpretation",
            "A local restriction that the design cannot ignore",
            "Disagreement about evidence needed for expansion",
            "Testing a small revision to the procedure",
            "Conditions for a cautious next step",
        ],
    },
    {
        "name": "Who gains from the change?",
        "design": "access study",
        "record": "starting profile",
        "follow": "access guide",
        "condition": "a wider range of users",
        "headings": [
            "A successful service can still exclude people",
            "Selecting participants beyond the usual audience",
            "Following the whole experience of a user",
            "Why the overall figure is insufficient",
            "A practical barrier with unequal consequences",
            "Two different definitions of fair access",
            "An adjustment designed for overlooked users",
            "Judging expansion by who can participate",
        ],
    },
    {
        "name": "After the launch",
        "design": "maintenance study",
        "record": "condition register",
        "follow": "handover guide",
        "condition": "routine maintenance arrangements",
        "headings": [
            "Looking beyond the excitement of an opening",
            "Separating a system from its temporary support",
            "Documenting small events before they accumulate",
            "A performance measure with a hidden cost",
            "A constraint that makes upkeep difficult",
            "Whether maintenance belongs in the evaluation",
            "A revision that makes responsibility clearer",
            "Planning for the full life of an intervention",
        ],
    },
    {
        "name": "What the measurements leave out",
        "design": "measurement study",
        "record": "reference record",
        "follow": "coding manual",
        "condition": "consistent recording procedures",
        "headings": [
            "A disagreement about what to count",
            "Comparing two ways of recording the same event",
            "Keeping uncertain observations visible",
            "A numerical improvement tied to a stated definition",
            "A site condition that limits observation",
            "Two advisers disagree about transferable evidence",
            "Making a recording rule more explicit",
            "Using evidence without claiming certainty",
        ],
    },
)


def _profile(index):
    keys = (
        "title", "subject", "setting", "problem", "proposal", "mechanism",
        "restriction", "group", "instrument", "physical_record",
    )
    return dict(zip(keys, PROFILES[index]))


def _case(profile_index, version):
    p = _profile(profile_index)
    v = _VARIANTS[version]
    facts = {
        **p, **v,
        "weeks": 12 + (profile_index % 5) * 2 + version,
        "participants": 84 + profile_index * 3 + version * 5,
        "before": 41 + (profile_index * 3 + version) % 13,
        "after": 67 + (profile_index * 2 + version * 3) % 14,
        "recorders": 2 + (profile_index + version) % 3,
        "advisor": ("Mira Tarrant", "Jonas Hale", "Nadia Ferris", "Owen Dacre")[version],
        "critic": ("Elliot Venn", "Rosa Bell", "Lina Ward", "Samir Lorne")[version],
    }
    facts["revised"] = min(97, facts["after"] + 7)
    f = facts
    if version == 0:
        paragraphs = [
            f"{f['setting']} {f['problem']} {f['proposal']} This fictional case study concerns {f['subject']}. The project began with a practical question, rather than a claim that the proposed design was already effective. Local organisers could describe several occasions on which existing arrangements had failed, but memorable incidents were an uncertain guide to everyday performance. A service might appear unreliable because one striking failure was repeatedly discussed, or it might appear satisfactory because less confident users no longer attempted to use it. The team therefore decided that both the problem and the proposed improvement needed a record that other people could examine.",
            f"The researchers called their approach a paired comparison. They followed the project for {f['weeks']} weeks and recruited {f['participants']} participants. Before changing the arrangements, they collected a baseline: an account of what happened under the existing procedure. Observations were then made during a comparable period using the revised procedure. The order of routine activities was kept as similar as possible, and unusual events were recorded separately. This was not a claim that the two periods were identical. Instead, the comparison provided a way to ask whether an apparent improvement remained plausible once differences in conditions were taken into account.",
            f"{f['mechanism']} The principal written records were {f['instrument']}. Observers used them rather than relying only on a final satisfaction rating. Each entry described an attempted activity, the point at which a difficulty arose and what happened next. The {f['instrument']} were supplemented by {f['physical_record']} to retain details that might otherwise be forgotten. The records distinguished a task completed without assistance from a task completed after someone intervened. Both could be valuable outcomes, but combining them in a single category would have hidden the amount of support required. The method was intended to make that distinction visible.",
            f"The first summary was encouraging. In a set of 100 routine trials under the original procedure, {f['before']} met the agreed success criterion; in an equivalent set under the revised procedure, {f['after']} did so. These figures describe trial outcomes, not the number of individual participants. Within each set of 100 trials, several participants made more than one attempt, so some people contributed several outcomes. The comparison suggested that the new arrangement deserved further investigation, but it did not establish that every user had benefited equally. In particular, the team resisted turning an increase in successful trials into a claim that the original problem had disappeared.",
            f"The site imposed an important restriction. {f['restriction']} The team found that {f['group']} were especially likely to encounter this difficulty. An average across all activities made their experience easy to overlook. Researchers therefore kept a separate record of interrupted attempts and asked why each interruption had occurred. Some difficulties were part of the proposed procedure, whereas others arose from conditions the project could not change. Separating the two was essential: otherwise the designers might try to repair the wrong part of the system, or dismiss a genuine design problem as an unavoidable feature of the location.",
            f"Two advisers drew different conclusions from the same material. {f['advisor']} argued that the rise in the success count justified extending the project immediately. {f['critic']} disagreed, pointing out that the record did not yet show how much work the improved procedure required. The disagreement was not about whether the reported rise existed. It concerned what should count as sufficient evidence for a decision. A system might complete more tasks while also depending on support that would be difficult to provide elsewhere. The second adviser therefore wanted the team to examine the resources behind the result before recommending expansion.",
            f"A small revision was then introduced: a checklist specifying the steps that were easily missed. A further set of 100 trials produced {f['revised']} successful outcomes. The team also employed {f['recorders']} independent recorders to review a sample of entries. When they disagreed, they retained both interpretations until the relevant record could be checked. This process took time, but it revealed ambiguities that a single observer would have been unlikely to notice. The researchers treated the new result as a reason to continue, while recognising that the checklist and the renewed attention of staff had been introduced together.",
            f"The report recommended a limited next stage under {f['condition']}. It did not recommend immediate adoption at every possible site. Future users were asked to keep the same distinctions between attempts, completed tasks and assistance, so that a later comparison would remain meaningful. The larger lesson was methodological: an intervention should be assessed through the work people actually do around it. A promising design is a starting point for investigation. Its value becomes clearer when the process producing a favourable number is recorded with the same care as the number itself.",
        ]
    elif version == 1:
        paragraphs = [
            f"{f['setting']} {f['problem']} A discussion of {f['subject']} initially concentrated on the people who already used the existing arrangement. Their comments were useful, but they could not explain why other people stayed away. {f['proposal']} The team responsible for this fictional study decided to examine access before treating popularity as evidence of success. A service may receive favourable ratings from its regular users while remaining impractical for people with different schedules, knowledge or resources. The question was therefore not simply whether the proposed change attracted more activity, but whether it altered who could participate.",
            f"The access study lasted {f['weeks']} weeks and involved {f['participants']} participants. Recruitment included occasional users and people who had previously abandoned an attempt, rather than only enthusiastic volunteers. Each participant contributed to a starting profile describing the conditions under which the activity was possible for them. The team did not assume that everyone could attend at the same time or follow the same sequence. Instead, it compared a series of ordinary tasks under the earlier and revised arrangements. This made it possible to investigate access as an experience, not merely as the presence of an entrance or an invitation.",
            f"The principal written records were {f['instrument']}, following an activity from the decision to try it through to its completion or abandonment. These {f['instrument']} were supplemented by {f['physical_record']} completed at the time. Participants therefore did not have to reconstruct the whole experience in a later interview. {f['mechanism']} These records included small obstacles that did not always appear serious in isolation. A person might tolerate one delay but abandon an activity after several such delays accumulated. Recording the sequence therefore helped researchers understand why an arrangement that looked accessible on a plan could be difficult to use in practice.",
            f"The project used 100 routine trials to compare each procedure. Under the earlier arrangement, {f['before']} trials reached the agreed successful outcome. Under the revised arrangement, the number was {f['after']}. The figures were counts of outcomes, not a count of different people; some participants attempted more than one trial within each set. The overall increase was useful, but it did not describe how benefits were distributed. The researchers checked which participants had completed tasks on both occasions and which had gained a new opportunity. Without that distinction, a convenient improvement for existing users could have been mistaken for an improvement in access for everybody.",
            f"One restriction was particularly revealing. {f['restriction']} It mattered most to {f['group']}. Their unsuccessful attempts were not random exceptions that could simply be removed from the analysis. They showed where the design's assumptions fitted some lives better than others. The team therefore retained these cases when presenting the results and described the circumstances that made them difficult. This approach did not imply that every obstacle could be removed. It allowed a decision-maker to see whose needs would remain unmet and to compare that limitation with the advantages the project had produced.",
            f"The findings led to a disagreement about fairness. {f['advisor']} supported immediate expansion because the total number of successful outcomes had risen. {f['critic']} argued that the distribution of those outcomes mattered as well. In the second view, a service should not be described as equally accessible merely because everyone receives the same written instructions. Identical rules can have different consequences when users begin with different constraints. The researchers reported both positions, but their own recommendation required further attention to the group facing the largest practical barrier. A higher overall figure was not treated as a complete answer.",
            f"The team tested an access guide explaining where to begin, which support was available and what to do if a usual step could not be followed. In a further 100 trials, {f['revised']} met the success criterion. To check interpretation, {f['recorders']} independent recorders compared a sample of participants' accounts. Disagreements were preserved until the original account could be examined, rather than automatically giving priority to the most senior recorder. The guide appeared promising, although the report acknowledged that information does not remove every physical barrier. Some users still needed practical assistance, so the availability of support remained part of the design problem.",
            f"The final recommendation was a limited extension involving {f['condition']}. The team opposed immediate universal adoption because the study had exposed differences that another location might amplify. It proposed reporting completed activities alongside information about abandoned attempts, assistance and the circumstances of participation. Access, in this account, was not a property that a designer could establish once and assume forever. It had to be examined through actual use. A meaningful evaluation would ask who found the revised arrangement workable, who still did not, and which changes could improve that balance without removing the benefits already achieved.",
        ]
    elif version == 2:
        paragraphs = [
            f"{f['setting']} {f['proposal']} The launch of the scheme attracted attention because it offered a visible response to a familiar difficulty: {f['problem'][0].lower() + f['problem'][1:]} Yet the fictional study of {f['subject']} began after the opening event. The researchers were interested in what happened when temporary organisers left and routine responsibility passed to ordinary staff or volunteers. A successful launch can demonstrate that an idea is possible. It cannot, on its own, show whether the arrangement will remain useful when equipment wears, personnel change and unusual enthusiasm gives way to competing everyday demands.",
            f"The maintenance study ran for {f['weeks']} weeks and included {f['participants']} participants. It began with a condition register that recorded the state of the arrangement and the support available to keep it working. The investigators compared ordinary activities under the previous procedure and the revised one. They also distinguished tasks performed by permanent staff from tasks completed by temporary project workers. This distinction was necessary because the second group would not remain indefinitely. The study aimed to discover which results depended on the design itself and which depended on extra attention that might disappear once the trial ended.",
            f"The principal written records were {f['instrument']}, which observers used to record minor interruptions as they occurred. The {f['instrument']} were supplemented by {f['physical_record']} so that a future worker could trace what had happened. {f['mechanism']} The method deliberately included events that were too small to become formal complaints. A missing instruction or an unclear handover might be corrected quickly by an experienced worker, yet cause repeated difficulty when that person was absent. Counting only complete breakdowns would have hidden the ordinary work that kept the arrangement functioning between those more dramatic events.",
            f"The results appeared favourable when expressed as completed trials. The earlier procedure achieved the agreed outcome in {f['before']} of 100 routine trials, while the revised procedure achieved it in {f['after']} of an equivalent 100. The units were trials rather than individual participants, and several people contributed more than one attempt within each set. Researchers then examined the effort behind these outcomes. A result reached after an unplanned adjustment was recorded separately from a result reached without intervention. Both were successes in one sense, but only the second suggested that the arrangement worked without additional maintenance at that moment.",
            f"The investigators could not ignore a site constraint: {f['restriction'][0].lower() + f['restriction'][1:]} This was especially significant for {f['group']}. The team examined whether the constraint created a one-time installation problem or a continuing demand on staff. The difference mattered because a budget for construction would not necessarily provide money for repeated future work. They also recorded who noticed each problem and who was expected to respond. Several apparent equipment difficulties turned out to be uncertainties about responsibility, showing why maintenance should be studied as an organisational activity as well as a physical one.",
            f"The advisers disagreed over the proper boundary of the evaluation. {f['advisor']} favoured immediate expansion on the strength of the increased success count. {f['critic']} said that a result depending on unrecorded labour was incomplete evidence. The latter did not deny the improvement; the concern was that another site might lack the people who made it possible. The report therefore treated maintenance time as part of the system's performance. An arrangement was not described as self-sustaining merely because its visible components continued to work during a period when unusually attentive people were looking after them.",
            f"A handover guide was introduced to clarify routine responsibilities and the order in which checks should be made. In a further 100 trials, {f['revised']} reached the success criterion. The records were reviewed by {f['recorders']} independent recorders, who kept disagreements visible until they could consult the original evidence. The guide did not remove the need for skill or judgement. It reduced dependence on information held by one experienced person. The researchers nevertheless warned that a document must be revised when practice changes; otherwise it can gradually become a confident description of a procedure that no longer exists.",
            f"The report recommended a limited next stage with {f['condition']}, rather than immediate adoption everywhere. Any future evaluation would need to distinguish the cost of starting the system from the effort of keeping it available. The team also proposed preserving the condition register as a working record rather than filing it away after the trial. The central conclusion was that durability is not only a characteristic of materials. It emerges from the relationship between an arrangement, the people who understand it and the procedures that help new people take over when circumstances change.",
        ]
    else:
        paragraphs = [
            f"{f['setting']} {f['problem']} {f['proposal']} In this fictional investigation of {f['subject']}, the central disagreement concerned evidence. Different observers described the same activity using different categories, and their summaries therefore appeared to tell different stories. Before deciding whether the proposed change should spread, researchers asked what their most attractive number actually represented. A measurement can be precise in its calculation while still being uncertain in its meaning. The team wanted to make the recording rules visible enough that a reader could reconstruct how an observation became an entry and how those entries became a result.",
            f"The measurement study lasted {f['weeks']} weeks and involved {f['participants']} participants. A reference record was assembled before the new procedure was assessed. The investigators then compared the previous and revised procedures using ordinary tasks whose outcomes could be observed directly. They also arranged for some of the same events to be recorded independently. The aim was not to select the observer producing the most favourable figure. It was to identify the points at which reasonable people interpreted the categories differently. If such differences remained hidden, a change in recording practice could easily be mistaken for a change in the activity itself.",
            f"The principal written records were {f['instrument']}, supplemented by {f['physical_record']} completed close to the time of each event. {f['mechanism']} Recorders were allowed to mark an entry as uncertain instead of forcing it into a definite category. Uncertain entries were retained for later discussion. This rule initially made the dataset look less complete, but it preserved information about the limits of observation. A table containing a confident answer in every cell can be misleading when some answers were guesses. The researchers preferred a visible gap that could be investigated to an invisible assumption that would travel unchallenged into the final calculation.",
            f"Using the agreed definition of success, the previous procedure achieved the outcome in {f['before']} of 100 routine trials. The revised procedure achieved it in {f['after']} of another 100. These were counts of trial outcomes, not counts of unique participants, because some people made several attempts within each set. The team then tested whether the result changed when ambiguous cases were reviewed. A favourable comparison survived the review, but its interpretation still depended on the stated definition. The researchers therefore published the definition beside the figure. They did not present the number as if its meaning were obvious without explanation.",
            f"A local restriction affected what could be observed. {f['restriction']} The difficulty was particularly relevant to {f['group']}. The investigators described missing observations rather than treating them as unsuccessful attempts. They also avoided treating a missing observation as proof of success. Neither assumption was justified by an event that had not been recorded. This distinction made the summary less simple, but it prevented a recording problem from silently becoming a judgement about users. It also helped future investigators decide whether an apparent difference between sites reflected actual performance or merely different opportunities to collect evidence.",
            f"Two advisers offered competing interpretations. {f['advisor']} argued for immediate expansion because the revised procedure had the higher success count. {f['critic']} wanted the team to demonstrate that the same recording rules could be applied by people who had not designed the trial. The second adviser accepted the numerical result but questioned its portability. If a rule relies on the unspoken judgement of its original authors, another team may produce an apparently comparable number with a different meaning. The report adopted this concern and treated a transferable method as a necessary part of a convincing recommendation.",
            f"A coding manual was introduced to explain the boundaries between the categories. In another 100 trials, {f['revised']} met the success criterion. A sample was reviewed by {f['recorders']} independent recorders, and their disagreements were preserved until the original records could be checked. The manual included difficult examples rather than only obvious ones. Its purpose was not to eliminate judgement completely, but to make the reasoning behind judgement available for discussion. The researchers also kept the earlier version so that a future reader could identify when a change in the rules might have affected the results.",
            f"The recommendation was to proceed through a limited next stage using {f['condition']}. Immediate universal adoption was rejected. The investigators considered the new arrangement promising, yet insisted that evidence includes its method of production. Future reports would need to show the definition of a trial, the treatment of uncertain entries and the role of assistance. The final lesson was neither that numbers are useless nor that every conclusion is equally plausible. It was that an informative number carries an explanation of what was counted, how the counting was done and which questions the resulting comparison can reasonably answer.",
        ]
    return f, paragraphs


def _mcq(rng, text, correct, distractors, explanation):
    choices = [correct, *distractors]
    rng.shuffle(choices)
    return {
        "type": "mcq", "text": text, "options": choices,
        "answer": "ABCD"[choices.index(correct)], "explanation": explanation,
    }


def _completion(text, answer, explanation):
    return {
        "type": "completion",
        "text": "Write NO MORE THAN THREE WORDS AND/OR A NUMBER. " + text,
        "answer": str(answer), "explanation": explanation,
        "max_words": 3,
    }


def _tf(text, answer, explanation):
    return {"type": "tfng", "text": text, "answer": answer,
            "explanation": explanation}


def _matching(text, paragraph, explanation):
    return {
        "type": "matching_info", "text": text,
        "options": list("ABCDEFGH"), "answer": paragraph,
        "explanation": explanation,
    }


def _heading_questions(rng, facts, letters):
    headings = list(enumerate(facts["headings"])) + [
        (8, "A technical invention that removes the need for people"),
        (9, "A recommendation to replace all existing arrangements immediately"),
    ]
    rng.shuffle(headings)
    roman = ["i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x"]
    options = [f"{roman[i]}. {text}" for i, (_, text) in enumerate(headings)]
    answers = {original: roman[i] for i, (original, _) in enumerate(headings)}
    return [{
        "type": "matching_headings",
        "text": f"Choose the best heading for Paragraph {letter}.",
        "options": list(options), "answer": answers[ord(letter) - 65],
        "explanation": f"Paragraph {letter} is principally about: {facts['headings'][ord(letter) - 65]}.",
    } for letter in letters]


def _questions(f, passage_number, seed):
    rng = Random(seed)
    # Vary both the assertion and its truth value. The evidence stays tied to
    # an explicit sentence, so FALSE never depends on a merely absent claim.
    true_duration = bool(rng.getrandbits(1))
    duration_claim = f["weeks"] if true_duration else f["weeks"] + 6
    unique_people = bool(rng.getrandbits(1))
    expand_everywhere = bool(rng.getrandbits(1))
    tf = [
        _tf(
            f"The study continued for {duration_claim} weeks.",
            "TRUE" if true_duration else "FALSE",
            f"Paragraph B states a duration of {f['weeks']} weeks.",
        ),
        _tf(
            "Each of the 100 trials represented a different participant." if unique_people
            else "Some participants could contribute more than one trial outcome.",
            "FALSE" if unique_people else "TRUE",
            "Paragraph D distinguishes trial outcomes from individual people and explicitly states that some participants made more than one attempt.",
        ),
        _tf(
            rng.choice([
                "The project was funded entirely by a national government grant.",
                "Every participant had previously taken part in a research project.",
                "The independent recorders were all employed by the same university.",
                "The researchers published their findings in a national newspaper.",
            ]), "NOT GIVEN",
            "The passage gives no information establishing or contradicting this specific claim.",
        ),
        _tf(
            "The final report recommended immediate adoption at every possible site." if expand_everywhere
            else "The report supported a limited next stage rather than immediate universal adoption.",
            "FALSE" if expand_everywhere else "TRUE",
            "Paragraph H recommends a limited next stage and explicitly rejects immediate universal adoption.",
        ),
    ]
    critic_reason = {
        "paired comparison": "the resources and assistance behind the improved result",
        "access study": "how the benefits were distributed among different users",
        "maintenance study": "the continuing labour and maintenance behind the improved result",
        "measurement study": "whether other teams could apply the same recording rules consistently",
    }[f["design"]]
    mcq = [
        _mcq(
            rng, f"Which problem prompted the proposal concerning {f['subject']}?",
            f["problem"],
            [
                "Changes in participant numbers made the existing annual records impossible to compare.",
                "A popular arrangement required more physical space than the organisation could obtain.",
                "The cost of employing additional specialists exceeded the project budget.",
            ],
            f"Paragraph A identifies the practical difficulty: {f['problem']}",
        ),
        _mcq(
            rng, f"What was the principal difference between {f['advisor']} and {f['critic']}?",
            "Whether an increased success count was enough to justify immediate expansion.",
            ["Whether participants should be paid for each completed trial.",
             "Whether the earlier procedure should be restored without another investigation.",
             "Whether the results should count unique participants instead of trial outcomes."],
            f"Paragraph F says {f['advisor']} favoured expansion on the success count, whereas {f['critic']} requested attention to {critic_reason}.",
        ),
        _mcq(
            rng, "Which statement best represents the writer's conclusion?",
            "A promising result should be interpreted together with the conditions and methods that produced it.",
            ["The total number of volunteers is the most useful measure of a project.",
             "The main value of a pilot is to locate the place with the highest success count.",
             "An improved total is sufficient evidence even when its production is not documented."],
            "Paragraph H supports a limited next stage while retaining evidence about conditions, assistance and recording methods.",
        ),
    ]
    completion_pool = [
        _completion(
            "The study involved ___ participants.", f["participants"],
            f"Paragraph B gives the number of participants as {f['participants']}.",
        ),
        _completion(
            "Before assessment, the team created a record described as a ___.", f["record"],
            f"Paragraph B names the initial record a {f['record']}.",
        ),
        _completion(
            "The later revision introduced a new aid known as the ___.", f["follow"],
            f"Paragraph G identifies the additional intervention as the {f['follow']}.",
        ),
        _completion(
            "The principal written records used during observations were ___.", f["instrument"],
            f"Paragraph C identifies the records as {f['instrument']}.",
        ),
        _completion(
            f"The {f['instrument']} were supplemented by ___.", f["physical_record"],
            f"Paragraph C describes the use of {f['physical_record']} to support the records.",
        ),
        _completion(
            "In the first comparison, before the later revision, the revised procedure succeeded in ___ of 100 trials.", f["after"],
            f"Paragraph D gives {f['after']} successful trials for the revised procedure. This is the original comparison, not the later revision in Paragraph G.",
        ),
    ]
    # Two topic-specific records always occur, plus a rotating numerical or
    # methodological item. Each passage still has three completion questions.
    completion = [completion_pool[3], completion_pool[4], rng.choice(completion_pool[:3] + completion_pool[5:])]
    matching = [
        _matching(
            "Which paragraph identifies a site restriction and explains its particular consequences for a specified group of users?", "E",
            f"Paragraph E explains this restriction: {f['restriction']}",
        ),
        _matching(
            "Which paragraph gives the outcome of the original comparison using two sets of 100 trials?", "D",
            f"Paragraph D reports {f['before']} successes under the previous procedure and {f['after']} under the revised procedure.",
        ),
        _matching(
            "Which paragraph describes independent recorders checking a sample of entries?", "G",
            f"Paragraph G identifies {f['recorders']} independent recorders and explains how disagreements were retained and checked.",
        ),
    ]
    if passage_number == 1:
        return tf + mcq + completion + matching
    if passage_number == 2:
        return _heading_questions(rng, f, "ABCD") + tf[:3] + mcq + completion
    return tf + mcq[:2] + matching + completion + _heading_questions(rng, f, "FH")


def build_reading_test(book, test_number):
    """Return a complete, deterministic original reading paper.

    The id range is separate from the legacy tests so saved attempts keep
    referring to the same content. Invalid book/test coordinates fail clearly.
    """
    if not isinstance(book, int) or isinstance(book, bool) or not 1 <= book <= BOOK_COUNT:
        raise ValueError("book must be an integer from 1 to 20")
    if not isinstance(test_number, int) or isinstance(test_number, bool) or not 1 <= test_number <= TESTS_PER_BOOK:
        raise ValueError("test_number must be an integer from 1 to 4")
    passages = []
    for i in range(3):
        profile_index = (book - 1) * 3 + i
        version = (test_number - 1 + i) % 4
        facts, paragraphs = _case(profile_index, version)
        passage = {
            "title": f"{facts['title']}: {facts['name']}",
            "context": "Original academic-style practice. The people, project details and reported findings in this case study are fictional.",
            "paragraphs": paragraphs,
            "questions": _questions(facts, i + 1, 10000 * book + 100 * test_number + i),
        }
        passages.append(passage)
    return {
        "id": 1000 + book * 10 + test_number,
        "title": f"Practice Book {book:02d} · Test {test_number}",
        "test_type": "academic",
        "book": book,
        "test_number": test_number,
        "content_version": 1,
        "original": True,
        "passages": passages,
    }


def validate_reading_bank():
    """Validate structure and content invariants without a database or web API."""
    import hashlib
    seen_passages = set()
    counts = []
    question_count = 0
    for book in range(1, BOOK_COUNT + 1):
        for number in range(1, TESTS_PER_BOOK + 1):
            test = build_reading_test(book, number)
            assert [len(p["questions"]) for p in test["passages"]] == [13, 13, 14]
            for passage in test["passages"]:
                joined = "\n".join(passage["paragraphs"])
                digest = hashlib.sha256(joined.encode()).hexdigest()
                assert digest not in seen_passages, "Duplicate reading passage"
                seen_passages.add(digest)
                word_count = len(joined.split())
                assert word_count >= 650, (passage["title"], word_count)
                counts.append(word_count)
                for q in passage["questions"]:
                    assert q["answer"] and q["explanation"]
                    if q["type"] == "mcq":
                        assert len(q["options"]) == 4 and q["answer"] in "ABCD"
                    elif q["type"] == "tfng":
                        assert q["answer"] in ("TRUE", "FALSE", "NOT GIVEN")
                    elif q["type"] == "matching_info":
                        assert q["answer"] in q["options"]
                    elif q["type"] == "matching_headings":
                        assert any(option.startswith(q["answer"] + ". ") for option in q["options"])
                    else:
                        assert q["type"] == "completion"
                        assert len(str(q["answer"]).split()) <= 3
                        assert str(q["answer"]).lower() in joined.lower(), "Completion answer absent from passage"
                    question_count += 1
    return {
        "tests": 80, "passages": len(seen_passages), "questions": question_count,
        "minimum_passage_words": min(counts), "maximum_passage_words": max(counts),
        "average_passage_words": round(sum(counts) / len(counts)),
    }
