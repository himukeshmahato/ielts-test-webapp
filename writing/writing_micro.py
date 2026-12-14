"""Focused, independently authored Writing drills.

The same original chart can be studied through several distinct skills.
Examples are generated deterministically from exact chart values, not AI.
No source website content or network access is needed for study.
"""
from functools import lru_cache
import re

from . import original_bank
from .writing_micro_data import CHARTS, ESSAYS

# Each technique has a small teaching sequence and a separate worked example.
def technique(key, task, title, description, instruction, steps, demo, model, why, checks, target, seconds=360):
    return dict(key=key, task=task, title=title, description=description, instruction=instruction,
                steps=steps, demo=demo, model=model, why=why, checks=checks, target=target, seconds=seconds)


TECHNIQUES = [
    technique("a-paraphrase", 1, "Paraphrasing the task", "Change wording and structure without changing the meaning.",
        "Rewrite the chart description in one sentence. Keep the subject, units, groups and time period.",
        ["Identify the visual type, what is measured, the groups and the time frame.",
         "Change the grammar or one accurate expression; do not force a synonym for every word.",
         "Compare your version with the original. Preserve quantities, limits and qualifiers."],
        "The graph shows the percentage of households with solar panels in two cities from 2010 to 2020.",
        "The graph compares the proportions of households with solar panels in two cities between 2010 and 2020.",
        "Proportion preserves the percentage meaning; the groups and dates remain unchanged. No chart findings are invented.",
        ["Meaning and scope preserved", "Natural paraphrasing rather than copying", "Grammatical accuracy"], "One sentence · about 15–35 words"),
    technique("a-introduction", 1, "Introduction writing", "Write a complete, precise opening for an Academic report.",
        "Write the report introduction only. Identify the visual and describe what it presents; do not write the overview.",
        ["Identify the diagram type and subject.", "Include groups, location and time period when given.", "Write one concise sentence; add a second only if needed to clarify units or multiple visuals."],
        "A table presents electricity use by four sectors in a town in 2024, in GWh.",
        "The table compares electricity consumption in four sectors of a town in 2024, measured in GWh.",
        "The introduction establishes what the reader will see. It contains no major trend, opinion or invented cause.",
        ["Correct visual and measurement", "Relevant scope and time period", "Concise opening"], "1–2 sentences · about 20–40 words"),
    technique("a-key-easy", 1, "Key features · guided", "Identify two significant observations with detailed guidance.",
        "Study the visual and write two key features as short statements. Do not report individual figures.",
        ["Use the guided clues to find patterns.", "Pick one broad pattern and a separate striking comparison.", "Check that both are supported by the figure."],
        "A rises from 20 to 50; B falls from 45 to 30.",
        "A rises while B falls. A overtakes B and finishes higher.",
        "These are separate observations: direction and final ranking. The statements do not list data points.",
        ["Two distinct features", "Main patterns rather than minor points", "Accurate observations"], "Two short statements"),
    technique("a-key-medium", 1, "Key features · brief hints", "Recognize major patterns with less support.",
        "Write two important features of the visual, without listing individual figures.",
        ["Inspect the overall directions or the largest and smallest values.", "Look for a second feature: ranking change, contrast, common pattern or notable difference.", "Ensure the two notes are not repetitions."],
        "In two categories, X is larger than Y; in the third, Y is larger.",
        "X leads in most categories. The third category reverses this relationship.",
        "The two notes identify a general relationship and the exception.",
        ["Two non-overlapping features", "Accurate comparison", "No unnecessary figures"], "Two short statements"),
    technique("a-key-hard", 1, "Key features · independent", "Analyze the visual without hints.",
        "Independently identify two central features of the visual. Write short observations, not a full report.",
        ["Decide what kind of visual you are studying.", "Scan for patterns, extremes, changes or stages.", "Select and verify two distinct features without a supplied clue."],
        "An old market becomes a community hall; the access road is unchanged.",
        "The site is repurposed for community use. Its main access route is retained.",
        "A key feature captures the overall change or continuity rather than inventing physical changes.",
        ["Independent analysis", "Two important features", "No unsupported inference"], "Two short statements"),
    technique("a-overview", 1, "Overview writing", "Summarize the dominant patterns in one or two sentences.",
        "Write an overview only. Select the broad trends, contrasts or main stages; avoid individual data values.",
        ["Choose two key features before writing.", "Group similar changes and contrast the exceptions.", "Use an overview signal if helpful; verify the final ranking and avoid causes."],
        "A: 12 → 32; B: 48 → 35; C: 20 → 20.",
        "Overall, A increased considerably and B declined, while C remained stable. Despite its fall, B still had the highest final figure.",
        "The overview mentions the central directions and an accurate final ranking without reciting figures.",
        ["Major features covered", "Accurate grouping and comparisons", "No opinion or invented explanation"], "1–2 sentences · about 25–50 words"),
    technique("a-data", 1, "Transform data into a sentence", "Turn a selected figure or comparison into one accurate sentence.",
        "Write one sentence reporting the highlighted data relationship. Include appropriate values, labels and units.",
        ["Read the axis or column unit.", "Choose a suitable comparison or change verb.", "Check dates, values, units and singular/plural agreement."],
        "Visitors: 40 thousand in 2015; 65 thousand in 2025.",
        "The number of visitors increased by 25,000, from 40,000 in 2015 to 65,000 in 2025.",
        "By expresses the difference, whereas from and to identify the endpoints.",
        ["Correct values and units", "Accurate relationship and tense", "One well-formed sentence"], "One sentence"),
    technique("a-compare", 1, "Comparison sentences", "Compare like with like, including percentage-point differences.",
        "Compare the indicated figures in one or two sentences. Use the original labels and units.",
        ["Find comparable figures within the same measurement.", "Use higher/lower, whereas or an accurate difference.", "Do not compare unlike columns; use percentage points for differences between percentages."],
        "North: 82%; South: 64%.",
        "The proportion in the north was 18 percentage points higher than that in the south (82% versus 64%).",
        "The difference is 18 percentage points, not a relative increase of 18%.",
        ["Comparable quantities", "Accurate values and units", "Clear comparative grammar"], "1–2 sentences"),
    technique("a-details", 1, "Main body · detail paragraph", "Support an important feature with selected facts and comparisons.",
        "Write one body paragraph about the focus described below. Group the relevant details and support them with accurate evidence.",
        ["Begin with a clear pattern or category.", "Support it with selected figures, stages or locations.", "Connect sentences through a meaningful comparison or sequence; do not list everything."],
        "Online sales: £20m → £40m; shop sales: £60m → £50m.",
        "Online sales doubled from £20 million to £40 million. In contrast, shop sales fell by £10 million, although at £50 million they remained higher than online sales at the end.",
        "Both series are linked by contrast and the final comparison. Every number is supported by the data.",
        ["Clear focus and grouping", "Accurate supporting facts", "Connected descriptive sentences"], "One paragraph · about 40–80 words"),
    technique("a-map", 1, "Maps · describe changes", "Describe a change in land use or location accurately.",
        "Write one body paragraph about the selected locations. Describe what changed and what remained, using the map.",
        ["Orient using north and the central route.", "Compare the same location on the two plans.", "Use accurate location phrases and passive constructions when appropriate; do not assume size or distance."],
        "A car park in the west becomes a garden; the road stays in place.",
        "In the western section, the former car park was replaced by a garden, while the adjacent road remained in the same position.",
        "The sentence names the location and change without inventing size or new roads.",
        ["Correct location and change", "Appropriate tense or passive", "No invented physical details"], "One paragraph · about 35–70 words"),
    technique("a-process", 1, "Processes · sequence and passive", "Connect stages in their actual order.",
        "Describe the indicated stages in a coherent paragraph. Use sequence markers and passive voice where natural.",
        ["Read the flow from start to finish.", "Group adjacent stages into meaningful phases.", "Use present simple for a general process and passive voice when the actor is unimportant."],
        "Bottles are washed, inspected and packed.",
        "Initially, the bottles are washed before being inspected for defects. The acceptable containers are then packed.",
        "The order is preserved and the grammar links the stages without adding an unshown operation.",
        ["Correct sequence", "Accurate description of stages", "Natural linking and voice"], "One paragraph · about 35–70 words"),
    technique("e-paraphrase", 2, "Paraphrase an essay question", "Restate the issue at word and sentence level.",
        "Rewrite the topic statement only. Keep the original issue, groups and qualifications. Do not state your opinion yet.",
        ["Separate the topic statement from the question instruction.", "Preserve modifiers such as some, should and when possible.", "Change sentence structure or vocabulary without distorting the argument."],
        "Some believe students should learn practical skills at school.",
        "It is argued that schools ought to equip pupils with practical abilities.",
        "Should is preserved as ought to; the sentence does not claim that all people support this view.",
        ["Meaning preserved", "Natural word/structure changes", "Accurate grammar"], "1–2 sentences"),
    technique("e-demands", 2, "Analyze the question", "Identify the question type, scope and required response.",
        "Identify what the question asks you to do. Write the question type and the specific parts your essay must address.",
        ["Read the instruction, not just the topic.", "Identify whether it asks for an opinion, both views, advantages/disadvantages, causes/solutions or two answers.", "List each required response; only add a personal position where relevant."],
        "Discuss both views and give your opinion.",
        "Discuss the first view; discuss the opposing view; give and maintain my own reasoned opinion.",
        "All three demands are recognized before planning; this prevents an incomplete response.",
        ["Question type identified", "All instructions addressed", "Relevant scope"], "2–4 planning notes"),
    technique("e-outline", 2, "Plan the essay", "Create a clear answer and a logical outline.",
        "Write a position or direct answer and an outline for two body paragraphs. Include a reason or development point for each.",
        ["Decide what you actually think or how you will answer both parts.", "Select distinct points that directly address the instruction.", "Add a mechanism or example to develop each point; arrange paragraphs logically."],
        "Should schools reduce homework?",
        "Position: largely agree, with targeted revision retained. Body 1: excessive homework reduces rest and concentration. Body 2: brief, purposeful tasks can reinforce learning.",
        "The two points support the same qualified position and can be developed without repetition.",
        ["Answers all demands", "Distinct body ideas", "Position consistent"], "Thesis + two body-plan notes"),
    technique("e-introduction", 2, "Introduction and thesis", "Write an opening that paraphrases the topic and answers the question.",
        "Write the introduction only. Paraphrase the topic and give a clear response to the specific question.",
        ["Restate the issue accurately.", "Write a thesis that answers every relevant instruction.", "Be concise; reserve examples and detailed reasons for the body."],
        "Some believe libraries are unnecessary because of the internet. To what extent do you agree?",
        "The availability of information online has led some to question the need for public libraries. I disagree, since libraries provide access and study facilities that the internet alone cannot supply.",
        "The introduction distinguishes the topic from the position; the thesis is direct and defensible.",
        ["Accurate topic paraphrase", "Clear complete thesis", "Relevant concise language"], "2–3 sentences · about 35–65 words"),
    technique("e-topic", 2, "Write a topic sentence", "State one defensible main idea that supports the essay.",
        "Write one topic sentence for the first body paragraph, using the focus supplied. Make it a claim, not a list or an example.",
        ["Choose one claim related to the question.", "Make the controlling idea precise.", "Avoid starting with a statistic or a vague phrase that promises no argument."],
        "Idea: unreliable transport limits access to jobs.",
        "Infrequent public transport can restrict employment opportunities for residents without cars.",
        "The sentence identifies a mechanism, a consequence and the affected group.",
        ["One clear controlling idea", "Relevant to the prompt", "Complete grammatical sentence"], "One sentence"),
    technique("e-body", 2, "Main body · develop an idea", "Build a paragraph with a claim, explanation and support.",
        "Write one developed body paragraph about the supplied main idea. Explain why or how it matters, and support it with a relevant example or comparison.",
        ["Write a topic sentence.", "Explain the mechanism or reasoning, not just the same idea in new words.", "Add a plausible example and explain its relevance. Keep one main focus."],
        "Main idea: online courses help working adults study.",
        "Online courses offer flexibility to adults who work irregular hours. Because recordings can be accessed at different times, learners can fit lessons around changing shifts. A worker who cannot attend a fixed evening class can therefore continue studying online.",
        "The explanation shows how flexibility solves the scheduling problem, and the example makes the mechanism concrete.",
        ["Clear claim and development", "Relevant example or comparison", "Logical cohesion and accurate language"], "One paragraph · about 65–100 words"),
    technique("e-support", 2, "Explain and support an idea", "Add meaningful reasoning and an example instead of repeating your claim.",
        "Develop the supplied topic sentence with two or three supporting sentences. Explain the reason or mechanism, and add a concrete example or implication.",
        ["Ask why the claim is true or how it works.", "Choose a plausible example, not an invented study or statistic.", "Show the connection between the evidence and the claim."],
        "Libraries improve digital access.",
        "People who cannot afford a computer may struggle to apply for jobs online. A library with free computers allows such residents to complete applications and obtain guidance.",
        "The supporting sentences specify who benefits and how the service helps them.",
        ["Explanation adds meaning", "Plausible and relevant support", "Links back to the claim"], "2–3 supporting sentences"),
    technique("e-conclusion", 2, "Conclusion writing", "Restate the answer and synthesize the reasoning.",
        "Write a conclusion for the supplied essay plan. Restate its answer and summarize the main reasons without introducing new arguments.",
        ["Return to the original question.", "Restate the position or answers using concise new wording.", "Combine the main reasons; leave out new examples and unsupported predictions."],
        "Plan: support blended learning; online flexibility and classroom interaction.",
        "In conclusion, a blended approach is preferable because it combines the accessibility of online study with the opportunities for interaction offered by classrooms.",
        "The conclusion resolves the question using the two existing ideas and introduces no new argument.",
        ["Position consistent", "Main reasoning synthesized", "No new claims"], "1–2 sentences · about 25–50 words"),
]
BY_KEY = {s["key"]: s for s in TECHNIQUES}


def human_list(items):
    items = [str(x) for x in items]
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + " and " + items[-1]


def lower_first(text):
    return text[:1].lower() + text[1:]


def num(value):
    return f"{value:g}" if isinstance(value, (int, float)) else str(value)


def extra_chart(index, spec):
    kind, title, subject, *rest = spec
    if kind in ("line", "bar"):
        unit, labels, series = rest
        diagram = {"kind": kind, "title": title, "y_label": unit,
                   "series": [{"name": name, "values": values} for name, values in series],
                   "x_labels" if kind == "line" else "categories": labels}
        statement = f"The {'line graph' if kind == 'line' else 'bar chart'} below shows {subject}."
    elif kind == "pie":
        labels, pies = rest
        diagram = {"kind": kind, "title": title,
                   "pies": [{"label": label, "slices": [{"name": n, "value": v} for n, v in zip(labels, values)]} for label, values in pies]}
        statement = f"The pie charts below show {subject}. All figures are percentages."
    else:
        headers, rows = rest
        diagram = {"kind": kind, "title": title, "headers": headers, "rows": rows}
        statement = f"The table below gives information about {subject}."
    return dict(id=f"x{index:02d}", title=title, statement=statement, diagram=diagram,
                source="Original additional practice dataset", reference_facts="All data are invented for practice.")


@lru_cache(maxsize=1)
def chart_contexts():
    result = []
    for test in original_bank.writing_catalogue():
        task = test["task1"]
        result.append(dict(id=f"b{test['id']}", title=task["title"], statement=task["prompt"].split("\n\n")[1],
                           diagram=task["diagram"], source=test["title"], reference_facts=task["reference_facts"]))
    result.extend(extra_chart(i, spec) for i, spec in enumerate(CHARTS, 1))
    return tuple(result)


def _names_at(values, target):
    return human_list([name for name, value in values if value == target])


def chart_facts(diagram):
    """Produce checked features and detail examples from the exact visual.
    Labels and units are explicit; no relative percent change is invented.
    """
    kind = diagram["kind"]
    if kind == "line":
        xs, series, unit = diagram["x_labels"], diagram["series"], diagram["y_label"]
        rising = [s["name"] for s in series if s["values"][-1] > s["values"][0]]
        falling = [s["name"] for s in series if s["values"][-1] < s["values"][0]]
        same = [s["name"] for s in series if s["values"][-1] == s["values"][0]]
        directions = []
        if rising: directions.append(f"the figures for {human_list(rising)} rose")
        if falling: directions.append(f"the figures for {human_list(falling)} fell")
        if same: directions.append(f"the figures for {human_list(same)} ended at their initial levels")
        f1 = "Over the period, " + "; ".join(directions) + "."
        last = [(s["name"], s["values"][-1]) for s in series]
        hi, lo = max(v for _, v in last), min(v for _, v in last)
        f2 = f"At the end, { _names_at(last, hi)} recorded the highest figure, while {_names_at(last, lo)} recorded the lowest." if hi != lo else "The series ended at the same level."
        focus = max(series, key=lambda s: abs(s["values"][-1] - s["values"][0]))
        vals, name = focus["values"], focus["name"]
        mid = len(xs)//2
        detail = f"For {name}, the figure was {num(vals[0])} at {xs[0]}, reached {num(vals[mid])} at {xs[mid]} and ended at {num(vals[-1])} at {xs[-1]} ({unit})."
        # Use 'in' for year/month labels, avoiding 'at 2004'.
        detail = detail.replace(" at " + xs[0], " in " + xs[0]).replace(" at " + xs[mid], " in " + xs[mid]).replace(" at " + xs[-1], " in " + xs[-1])
        verb = "rose" if vals[-1] > vals[0] else "fell" if vals[-1] < vals[0] else "was unchanged"
        sentence = (f"The figure for {name} {verb} from {num(vals[0])} in {xs[0]} to {num(vals[-1])} in {xs[-1]} ({unit})."
                    if verb != "was unchanged" else f"The figure for {name} was {num(vals[0])} in both {xs[0]} and {xs[-1]} ({unit}).")
        compare = f"In {xs[-1]}, the highest figure was {num(hi)} for {_names_at(last, hi)}, compared with {num(lo)} for {_names_at(last, lo)} ({unit})."
        return dict(features=[f1, f2], detail=detail+" "+compare, sentence=sentence, comparison=compare,
                    focus=f"Describe the trend for {name} and compare the final figures.",
                    data_focus=f"Report the first-to-last change for {name} ({unit}).",
                    compare_focus=f"Compare the highest and lowest figures in {xs[-1]} ({unit}).",
                    guided=f"Compare the first and last values of each series. Then rank the series in {xs[-1]}.",
                    brief="Look at overall directions and the final ranking.")
    if kind == "bar":
        labels, series, unit = diagram["categories"], diagram["series"], diagram["y_label"]
        points = [(f"{label} ({s['name']})", s["values"][i]) for s in series for i, label in enumerate(labels)]
        hi, lo = max(v for _, v in points), min(v for _, v in points)
        f1 = f"The highest figure was recorded for {_names_at(points, hi)}, whereas the lowest was for {_names_at(points, lo)}."
        # Select the category with the largest within-category spread.
        index = max(range(len(labels)), key=lambda i: max(s["values"][i] for s in series)-min(s["values"][i] for s in series))
        same_category = [(s["name"], s["values"][index]) for s in series]
        a, b = max(v for _, v in same_category), min(v for _, v in same_category)
        f2 = f"The largest gap between groups was in the {labels[index]} category."
        detail = f"For {labels[index]}, " + human_list([f"the figure for {name} was {num(v)}" for name,v in same_category]) + f" ({unit})."
        compare = f"In the {labels[index]} category, {_names_at(same_category, a)} recorded {num(a)}, compared with {num(b)} for {_names_at(same_category, b)} ({unit})."
        other = max((i for i in range(len(labels)) if i != index), key=lambda i: max(s["values"][i] for s in series))
        detail += f" In the {labels[other]} category, " + human_list([f"{s['name']} recorded {num(s['values'][other])}" for s in series]) + f" ({unit})."
        return dict(features=[f1,f2], detail=detail, sentence=compare, comparison=compare,
                    focus=f"Compare the groups for {labels[index]} and {labels[other]}.",
                    data_focus=f"Report the highest and lowest group values for {labels[index]} ({unit}).",
                    compare_focus=f"Compare the groups in the {labels[index]} category ({unit}).",
                    guided="Locate the tallest and shortest bars, then compare the spread between groups in each category.",
                    brief="Look for extremes and the largest within-category gap.")
    if kind == "pie":
        pies = diagram["pies"]
        first, second = pies[0], pies[-1]
        a = [(s["name"],s["value"]) for s in first["slices"]]
        b = [(s["name"],s["value"]) for s in second["slices"]]
        av, bv = dict(a), dict(b)
        high_a, high_b = max(av.values()), max(bv.values())
        name = max(av, key=lambda n: abs(bv[n]-av[n]))
        f1 = f"The largest share in {first['label']} belonged to {_names_at(a, high_a)}, while in {second['label']} it belonged to {_names_at(b, high_b)}."
        f2 = f"{name} showed the greatest difference in share between the two charts."
        sentence = f"The share of {name} was {num(av[name])}% in {first['label']}, compared with {num(bv[name])}% in {second['label']}."
        diff = abs(bv[name]-av[name])
        detail = sentence + f" This represents a difference of {num(diff)} percentage points."
        other = max((n for n in av if n != name), key=lambda n: abs(bv[n]-av[n]))
        detail += f" Meanwhile, {other} accounted for {num(av[other])}% and {num(bv[other])}% in the two charts, respectively."
        return dict(features=[f1,f2], detail=detail, sentence=sentence, comparison=sentence,
                    focus=f"Compare the shares of {name} and {other} across the two charts.",
                    data_focus=f"Report the two shares for {name}.", compare_focus=f"Compare the two shares of {name}.",
                    guided="Find the largest slice in each chart. Then find the category with the largest difference in share.",
                    brief="Compare the leading categories and the largest difference.")
    if kind == "table":
        headers, rows = diagram["headers"], diagram["rows"]
        def column(i):
            return [(r[0], r[i]) for r in rows]
        one,two=column(1),column(2)
        hi,lo=max(v for _,v in one),min(v for _,v in one)
        hi2,lo2=max(v for _,v in two),min(v for _,v in two)
        f1=f"For {headers[1]}, {_names_at(one,hi)} had the highest figure and {_names_at(one,lo)} the lowest."
        f2=f"For {headers[2]}, {_names_at(two,hi2)} recorded the highest value, compared with {_names_at(two,lo2)} at the lower end."
        sentence=f"The highest value for {headers[1]} was {num(hi)} ({_names_at(one,hi)}), compared with the lowest value of {num(lo)} ({_names_at(one,lo)})."
        detail=sentence+f" For {headers[2]}, the figures ranged from {num(lo2)} for {_names_at(two,lo2)} to {num(hi2)} for {_names_at(two,hi2)}."
        return dict(features=[f1,f2], detail=detail, sentence=sentence, comparison=sentence,
                    focus=f"Compare the extremes separately for {headers[1]} and {headers[2]}.",
                    data_focus=f"Report the highest and lowest values in the {headers[1]} column.",
                    compare_focus=f"Compare the highest and lowest values for {headers[1]}.",
                    guided="Rank the first two numerical columns separately. Keep each column's own units.",
                    brief="Compare like units within individual columns.")
    if kind == "process":
        steps = diagram["steps"]
        f1=f"The workflow begins when {lower_first(steps[0]).rstrip('.')} and ends when {lower_first(steps[-1]).rstrip('.')}."
        f2=f"Before the final stage, the procedure includes the sequence in which {lower_first(steps[-3]).rstrip('.')} and then {lower_first(steps[-2]).rstrip('.')}."
        selected = steps[1:5]
        detail = selected[0].rstrip(".") + ". Next, " + lower_first(selected[1]).rstrip(".") + ". Subsequently, " + lower_first(selected[2]).rstrip(".") + ", and " + lower_first(selected[3]).rstrip(".") + "."
        return dict(features=[f1,f2], detail=detail, focus="Describe stages 2–5 in the order shown.",
                    guided="Identify the initial and final stages. Group the middle stages into a short sequence.",
                    brief="Look for the beginning, ending and major intermediate stages.")
    if kind == "maps":
        first,second=diagram["panels"]
        places=("north-west","north-east","west","east","south-west","south-east")
        old=[i["label"] for i in first["items"] if i["shape"]=="rect"]
        new=[i["label"] for i in second["items"] if i["shape"]=="rect"]
        changes=[(p,a,b) for p,a,b in zip(places,old,new) if a!=b]
        p,a,b=changes[0]
        p2,a2,b2=changes[-1]
        f1="The plans show changes to the uses of sites, while the central north–south route remains in the same position."
        f2=f"The {p} site is labelled {a} on the first plan and {b} on the second."
        detail=f"On the first plan, the {p} site is occupied by {a}; on the later plan, this location contains {b}. In the {p2}, {a2} is replaced by {b2}. The central route remains in the same position."
        return dict(features=[f1,f2], detail=detail, focus=f"Compare the {p} and {p2} sites and the central route.",
                    guided="Check the same positions on both maps, and notice the unchanged central route.",
                    brief="Compare changed uses and retained features.")
    raise ValueError("Unsupported diagram")


def paraphrase_model(statement):
    # Deliberately conservative: preserve exact subject/scope, change the
    # reporting clause instead of substituting inaccurate synonyms.
    for prefix, alternative in [
        ("The line graph below shows ", "The line graph presents data on "),
        ("The bar chart below shows ", "The bar chart compares "),
        ("The pie charts below show ", "The pie charts present information about "),
        ("The table below gives information about ", "The table presents data on "),
        ("The diagram below shows ", "The diagram illustrates "),
        ("The plans below show ", "The two plans illustrate "),
    ]:
        if statement.startswith(prefix):
            # Keep clarifying sentences, e.g. percentages or north orientation.
            return alternative + statement[len(prefix):]
    return statement


@lru_cache(maxsize=1)
def essay_contexts():
    result=[]
    for index,row in enumerate(ESSAYS,1):
        title, statement, paraphrase, thesis, idea1, idea2, topic, body, conclusion, advice, kind=row
        result.append(dict(id=f"e{index:02d}",title=title,statement=statement,paraphrase=paraphrase,
                           thesis=thesis,ideas=[idea1,idea2],topic=topic,body=body,conclusion=conclusion,
                           advice=advice,kind=kind,source="Original essay practice topic"))
    return tuple(result)


DEMANDS = {
    "opinion": "State the extent of agreement or disagreement and support a consistent position.",
    "discussion": "Explain both viewpoints fairly and give your own reasoned opinion.",
    "advantages": "Discuss benefits and drawbacks; give a clear weighing judgment if the question asks whether one outweighs the other.",
    "causes": "Answer the specific causes, problems or effects requested, and give relevant solutions.",
    "two-part": "Answer both questions explicitly, including any evaluation requested.",
    "positive-negative": "Evaluate whether the development is positive or negative and support that judgment.",
}


@lru_cache(maxsize=None)
def exercises(key):
    skill=BY_KEY[key]
    if skill["task"]==2:
        return essay_contexts()
    charts=chart_contexts()
    if key in ("a-data","a-compare"):
        return tuple(c for c in charts if c["diagram"]["kind"] in ("line","bar","pie","table"))
    if key=="a-map":
        return tuple(c for c in charts if c["diagram"]["kind"]=="maps")
    if key=="a-process":
        return tuple(c for c in charts if c["diagram"]["kind"]=="process")
    # Each difficulty level has a disjoint set of charts. Scaffolding, not
    # unverifiable statistical difficulty, determines the level.
    if key.startswith("a-key-"):
        order=sorted(charts,key=lambda c: ({"line":0,"bar":1,"pie":2,"process":3,"table":4,"maps":5}[c["diagram"]["kind"]],c["id"]))
        split=(len(order)+2)//3
        return tuple(order[{"a-key-easy":0,"a-key-medium":1,"a-key-hard":2}[key]*split:({"a-key-easy":0,"a-key-medium":1,"a-key-hard":2}[key]+1)*split])
    return charts


def exercise_payload(key, ident):
    skill=BY_KEY.get(key)
    if skill is None:
        return None
    ctx=next((c for c in exercises(key) if c["id"]==ident),None)
    if ctx is None:
        return None
    focus=hint=""
    if skill["task"]==1:
        facts=chart_facts(ctx["diagram"])
        if key in ("a-paraphrase","a-introduction"):
            sample=paraphrase_model(ctx["statement"])
            hint="Keep every group, date and measurement. Change the reporting verb or sentence structure."
            why="The model keeps the visual's subject, scope and any clarifying statement. It changes the reporting clause without inventing information."
        elif key.startswith("a-key-"):
            sample="\n".join(f"{i+1}. {f}" for i,f in enumerate(facts["features"]))
            hint=facts["guided"] if key=="a-key-easy" else facts["brief"] if key=="a-key-medium" else ""
            why="The two observations focus on distinct major features. Other accurate, important features are also acceptable."
        elif key=="a-overview":
            sample="Overall, "+lower_first(facts["features"][0])+" "+facts["features"][1]
            hint=facts["brief"]
            why="The overview summarizes main patterns or features rather than listing individual data points."
        elif key=="a-data":
            sample=facts["sentence"];focus=facts["data_focus"];hint="Check the exact values and the measurement label."
            why="The sentence reports the selected relationship with the original values and units."
        elif key=="a-compare":
            sample=facts["comparison"];focus=facts["compare_focus"];hint="Compare the indicated values using the same measurement."
            why="The comparison uses like quantities, exact labels and the original unit."
        else:
            sample=facts["detail"];focus=facts["focus"];hint=facts["brief"]
            why="The paragraph groups the indicated information and uses only facts shown in the visual."
        return dict(**ctx, skill=skill, sample=sample, sample_why=why, focus=focus,hint=hint,
                    features=facts["features"])
    plan=f"Answer: {ctx['thesis']}\nBody 1: {ctx['ideas'][0]}\nBody 2: {ctx['ideas'][1]}"
    if key=="e-paraphrase": sample=ctx["paraphrase"];hint="Restate the issue, not the instruction."
    elif key=="e-demands": sample=ctx["kind"].replace("-"," ").title()+": "+DEMANDS[ctx["kind"]];hint="Underline the exact instruction."
    elif key=="e-outline": sample=plan;hint=ctx["advice"]
    elif key=="e-introduction": sample=ctx["paraphrase"]+" "+ctx["thesis"];hint="Separate the topic paraphrase from the answer."
    elif key=="e-topic": sample=ctx["topic"];focus="Focus: "+ctx["ideas"][0];hint="Make one clear claim."
    elif key=="e-body": sample=ctx["body"];focus="Develop: "+ctx["topic"];hint=ctx["advice"]
    elif key=="e-support":
        sample=ctx["body"][len(ctx["topic"]):].strip() if ctx["body"].startswith(ctx["topic"]) else ctx["body"]
        focus="Topic sentence: "+ctx["topic"];hint=ctx["advice"]
    else: sample=ctx["conclusion"];focus=plan;hint="Summarize this plan without adding a new idea."
    # Keep only relevant support in the task context.
    return dict(id=ctx["id"],title=ctx["title"],statement=ctx["statement"],diagram=None,source=ctx["source"],
                skill=skill,sample=sample,sample_why=ctx["advice"],focus=focus,hint=hint,
                question_type=ctx["kind"],demands=DEMANDS[ctx["kind"]])
