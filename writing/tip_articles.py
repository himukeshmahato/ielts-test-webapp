"""Curated IELTS Online Tests article headings with original study summaries.

Source URLs were checked during the 2026-12-14 update. Notes are authored
summaries and new teaching examples, not copied article bodies or live HTML.
No network access, embedded scripts, or third-party tracking is required.
"""
import json

ARTICLES = json.loads(r'''[
  {
    "id": "tip-01",
    "skill": "Listening",
    "title": "10 techniques for IELTS Listening",
    "url": "https://ieltsonlinetests.com/listening-tips-reading-tips/10-techniques-ielts-listening",
    "notes": [
      "Before playback, examine instructions and predict the grammatical form of each gap. Use question wording to track the recording, but expect the speaker to express the same meaning differently.",
      "Record the information you actually hear in completion questions. Check spelling, singular/plural endings, numerical formats and the stated word limit.",
      "Keep moving if an answer is missed. At the end, fill remaining gaps with your best supported guesses; incorrect answers do not incur an additional penalty."
    ],
    "example": "If the gap reads 'The course costs £___', prepare to hear a number. A speaker might mention an old fee before confirming the current one."
  },
  {
    "id": "tip-02",
    "skill": "Listening",
    "title": "Three things you must get right in IELTS Listening",
    "url": "https://ieltsonlinetests.com/listening-tips/three-things-you-must-get-right-ielts-listening",
    "notes": [
      "Practise following a recording without pausing or rewinding. Missing one answer should not prevent you from hearing the next one.",
      "Write only the missing information, not words already printed around the gap. Check that the completed phrase is grammatical and correctly spelled.",
      "Make an informed guess rather than leaving a question unanswered. Rehearse several complete recordings under exam conditions."
    ],
    "example": "For 'meet at the ___', if the speaker says 'meet at the library', enter 'library', not 'at the library'."
  },
  {
    "id": "tip-03",
    "skill": "Listening",
    "title": "WHAT IS SIGNPOST EXPRESSION IN IELTS LISTENING?",
    "url": "https://ieltsonlinetests.com/listening-tips/what-signpost-expression-ielts-listening",
    "notes": [
      "Signposting helps you follow the organisation of a talk, especially an academic lecture. Listen for the speaker's introduction, topic changes and summary.",
      "Expressions indicating contrast, illustration or a new stage often tell you which question to expect next. Notice their meaning rather than memorising a single fixed expression.",
      "While practising, divide the transcript into sections and mark where the speaker introduces or changes the subject."
    ],
    "example": "A lecturer says, 'Having considered the costs, we can now examine the benefits.' This signals a transition to the benefits section."
  },
  {
    "id": "tip-04",
    "skill": "Listening",
    "title": "How to Do Flow Chart Type of Questions in IELTS Listening?",
    "url": "https://ieltsonlinetests.com/listening-tips/how-do-flow-chart-type-questions-ielts-listening",
    "notes": [
      "Read the diagram's arrows and numbered gaps to understand the sequence before playback.",
      "Identify key nouns and verbs around each blank and listen for the corresponding stage. Ignore descriptive details that are not required.",
      "Fit the heard information to the gap without breaking its grammar or exceeding the instruction's word limit."
    ],
    "example": "A production chart shows washing → ___ → packaging. If the recording says the items are dried before packing, the missing action may be 'drying', depending on the printed wording."
  },
  {
    "id": "tip-05",
    "skill": "Reading",
    "title": "HOW TO GET A BAND 8 IN IELTS READING",
    "url": "https://ieltsonlinetests.com/reading-tips/how-get-band-8-ielts-reading",
    "notes": [
      "Combine quick reading for overall meaning with targeted searching for evidence. Do not try to understand every word before looking at the questions.",
      "For summary completion, predict the part of speech in each gap and scan for distinctive details such as names, dates or quantities.",
      "Expect synonyms and different sentence structures. Once you locate a relevant passage, read closely to confirm meaning."
    ],
    "example": "A question mentions 'a reduction in expenditure'; the passage may say 'costs fell'. Recognise the shared meaning before checking the details."
  },
  {
    "id": "tip-06",
    "skill": "Reading",
    "title": "How to learn a new word effectively",
    "url": "https://ieltsonlinetests.com/reading-tips/how-learn-new-word-effectively",
    "notes": [
      "Build a vocabulary card with the word on one side and its meaning, related forms, synonyms, opposites and an example on the other.",
      "Try recalling these details before looking at the card. A simple sketch or association can help you remember the meaning.",
      "Practise using the word in a new sentence instead of merely rereading its definition."
    ],
    "example": "Word: sustainable. Related form: sustainability. Example: 'The council is investing in sustainable transport.'"
  },
  {
    "id": "tip-07",
    "skill": "Reading",
    "title": "How to solve TRUE, FALSE, NOT GIVEN in IELTS Reading",
    "url": "https://ieltsonlinetests.com/reading-tips/how-solve-true-false-not-given-ielts-reading",
    "notes": [
      "Find the relevant part of the passage using keywords and paraphrases. Compare the full meaning, not just shared vocabulary.",
      "Choose TRUE if the evidence supports the statement, FALSE if it contradicts it, and NOT GIVEN if the passage does not establish the claim either way.",
      "Check qualifying expressions such as all, only, some and never. Avoid using outside knowledge to fill gaps in the evidence."
    ],
    "example": "Text: 'The library opened in 2018.' Statement: 'It opened in 2020' is FALSE. 'It cost £2 million to build' is NOT GIVEN."
  },
  {
    "id": "tip-08",
    "skill": "Reading",
    "title": "What are the steps to solve IELTS Reading True/False/Not given questions?",
    "url": "https://ieltsonlinetests.com/reading-tips/what-are-steps-solve-ielts-reading-truefalsenot-given-questions",
    "notes": [
      "Distinguish questions about factual claims from questions about the writer's opinion. Use the response labels required by the instructions.",
      "Locate the relevant evidence, compare the statement carefully and decide whether it is supported, contradicted or unresolved.",
      "Treat quantifiers and limitations carefully. There is no need to force a particular distribution of TRUE, FALSE and NOT GIVEN answers."
    ],
    "example": "If the writer supports more cycling lanes but says nothing about reducing bus fares, a statement about the writer's support for cheaper buses is NOT GIVEN."
  },
  {
    "id": "tip-09",
    "skill": "Reading",
    "title": "How to get good score in IELTS reading",
    "url": "https://ieltsonlinetests.com/reading-tips/how-get-good-score-ielts-reading",
    "notes": [
      "Read each task's instructions, including examples, permitted answer lengths and whether matching options can be reused.",
      "For a true/false item, assess every part of the claim. A partial match is not enough to establish truth.",
      "For matching questions, reconsider the available choices rather than assuming a previously selected option is always unavailable. Practise managing time across all three passages."
    ],
    "example": "When a matching task permits repeated letters, the same paragraph may provide evidence for two different statements."
  },
  {
    "id": "tip-10",
    "skill": "Writing",
    "title": "How to Do a Process Chart Type of Question in IELTS Writing Task 1?",
    "url": "https://ieltsonlinetests.com/writing-tips/how-do-process-chart-type-question-ielts-writing-task-1",
    "notes": [
      "Identify the process's starting point, final outcome and any repeating or branching stages. Introduce the diagram in your own words.",
      "Give an overview of the major stages, then organise the detailed explanation into logical groups. Keep the sequence faithful to the arrows.",
      "Use passive constructions when the material is acted upon and active constructions when a natural process is the subject."
    ],
    "example": "Overview: 'Overall, the material passes through three preparation stages before it is packaged for distribution.'"
  },
  {
    "id": "tip-11",
    "skill": "Writing",
    "title": "Do's and Don'ts in IELTS Writing Task 2",
    "url": "https://ieltsonlinetests.com/writing-tips/dos-and-donts-ielts-writing-task-2-ielts-mentor",
    "notes": [
      "Respond to every part of the prompt, take a clear position when requested and develop each main idea with explanation or relevant evidence.",
      "Aim for a suitable academic register and a natural mix of accurate simple and complex sentences. Avoid memorised introductions, exaggerated generalisations and irrelevant examples.",
      "Write at least 250 words, reserve time to proofread and finish with a conclusion consistent with the arguments."
    ],
    "example": "Instead of 'Everyone knows technology is good', write a qualified claim: 'Digital tools can improve access to education when learners have reliable connectivity.'"
  },
  {
    "id": "tip-12",
    "skill": "Writing",
    "title": "How to Use Commas Correctly in an IELTS Test",
    "url": "https://ieltsonlinetests.com/writing-tips/how-use-commas-correctly-ielts-test",
    "notes": [
      "Use commas to separate list items and to mark many introductory phrases or subordinate clauses.",
      "A comma can precede a coordinating conjunction joining two independent clauses. Do not join two complete sentences with a comma alone.",
      "Check whether adjectives independently describe the same noun; not every pair of adjectives requires a comma."
    ],
    "example": "Correct: 'Although the population increased, the demand for water fell.' Also correct: 'Costs rose, but profits remained stable.'"
  },
  {
    "id": "tip-13",
    "skill": "Writing",
    "title": "How to Do Line Graph Type of Question in IELTS Writing task 1?",
    "url": "https://ieltsonlinetests.com/writing-tips/how-do-line-graph-type-question-ielts-writing-task-1",
    "notes": [
      "Check the title, axes, legend, time period and units. Decide what the graph measures before describing it.",
      "Identify overall trends, exceptional peaks, turning points and crossings. Group related lines rather than writing a separate sentence for every number.",
      "Include a clear overview and support comparisons with a small selection of accurate figures. Do not invent causes for trends."
    ],
    "example": "If A rises from 25 to 60 while B falls from 50 to 35, an overview could contrast their directions and note that A eventually overtakes B."
  },
  {
    "id": "tip-14",
    "skill": "Writing",
    "title": "How to Brainstorm the Right Content for IELTS Writing Task 1?",
    "url": "https://ieltsonlinetests.com/writing-tips/how-brainstorm-right-content-ielts-writing-task-1",
    "notes": [
      "Read the visual according to its type: axes and legend for charts, headings for tables, locations for maps, and stages for processes.",
      "Spend a short planning period identifying the strongest patterns and comparisons. For a map, notice changes and unchanged landmarks; for a process, find the beginning and outcome.",
      "Organise the selected details into an overview and supporting paragraphs rather than describing every element indiscriminately."
    ],
    "example": "On a before-and-after map, prioritise a new road, the replacement of housing with a park, and the river that remains in the same location."
  },
  {
    "id": "tip-15",
    "skill": "Speaking",
    "title": "IELTS Speaking Questions 2025: What to Expect and How to Prepare",
    "url": "https://ieltsonlinetests.com/speaking-tips/ielts-speaking-questions-2025-what-expect-and-how-prepare",
    "notes": [
      "Practise the three stages: personal questions, an extended individual response, and broader discussion. The article's dated topic suggestions are practice ideas, not confirmed future exam questions.",
      "Build familiarity with varied subjects such as technology, education, health and the environment. Develop a direct point with a reason and a concrete example.",
      "Practise responding naturally under time pressure instead of memorising an entire script."
    ],
    "example": "Question: 'Should cities invest more in public transport?' Give your position, explain why, and illustrate it with a specific situation."
  },
  {
    "id": "tip-16",
    "skill": "Speaking",
    "title": "How to add details while speaking?",
    "url": "https://ieltsonlinetests.com/speaking-tips/how-add-details-while-speaking",
    "notes": [
      "Build confidence through frequent English conversations and rehearsal with someone acting as an examiner.",
      "Develop ideas by reading about everyday and wider social topics, rather than trying to memorise only likely test prompts.",
      "Extend answers with useful details that directly address the question: reasons, examples, circumstances and consequences."
    ],
    "example": "Short answer: 'I enjoy walking.' Developed answer: 'I enjoy walking because it helps me relax after classes, especially in the evening when the roads are quieter.'"
  },
  {
    "id": "tip-17",
    "skill": "Vocabulary",
    "title": "Memories and experiences Vocabulary",
    "url": "https://ieltsonlinetests.com/speaking-tips/memories-and-experiences-vocabulary",
    "notes": [
      "Learn natural expressions for past events and their emotional impact. Choose vocabulary that fits the situation rather than replacing every simple word.",
      "Build a short personal story around a time, place, action and reflection. Practise moving between past tenses where necessary."
    ],
    "example": "Useful original examples: a vivid recollection, a turning point, a rewarding experience. 'My first presentation was a turning point because it made me more confident.'"
  },
  {
    "id": "tip-18",
    "skill": "Vocabulary",
    "title": "Travel and Transport Vocabulary",
    "url": "https://ieltsonlinetests.com/speaking-tips/travel-and-transport-vocabulary",
    "notes": [
      "Learn vocabulary in context: journey, itinerary, destination, commuter and congestion. Their meanings differ, so avoid treating them as interchangeable synonyms.",
      "Practise explaining transport problems and experiences in complete sentences. Use topic-specific expressions accurately."
    ],
    "example": "An itinerary is a planned route or schedule; a commuter travels regularly between home and work. 'Many commuters experience delays during peak hours.'"
  },
  {
    "id": "tip-19",
    "skill": "Grammar",
    "title": "Action verb definition, usages and examples",
    "url": "https://ieltsonlinetests.com/ielts-grammar/action-verb-definition-usages-and-examples",
    "notes": [
      "Action verbs express activities or processes. Some take an object, while others can stand without one.",
      "Choose the verb tense and form according to the time and grammatical structure. In a process diagram, consider whether the action or its agent deserves emphasis."
    ],
    "example": "Transitive: 'The researcher collected samples.' Intransitive: 'The temperature rose.' Passive: 'The samples were collected.'"
  },
  {
    "id": "tip-20",
    "skill": "Grammar",
    "title": "Compound nouns",
    "url": "https://ieltsonlinetests.com/ielts-grammar/compound-nouns",
    "notes": [
      "Compound nouns combine words into a single concept. They may be written separately, together or with a hyphen.",
      "Identify the central noun to form many plurals correctly. Check established spelling in a dictionary because compound forms do not follow one universal rule.",
      "Use compounds naturally to describe institutions, technologies and everyday objects."
    ],
    "example": "Open: bus stop. Closed: rainfall. Hyphenated: editor-in-chief. Plural: bus stops, editors-in-chief."
  },
  {
    "id": "tip-21",
    "skill": "Grammar",
    "title": "Collective noun",
    "url": "https://ieltsonlinetests.com/ielts-grammar/collective-noun",
    "notes": [
      "A collective noun refers to a group as a unit, such as a committee, audience or fleet.",
      "Verb agreement can depend on whether the group is treated as one body or as individual members. British English permits plural agreement with some collective nouns; keep agreement consistent.",
      "Choose a clear group expression when the distinction matters."
    ],
    "example": "As a unit: 'The committee has reached its decision.' As individuals: 'The committee members have expressed different views.'"
  },
  {
    "id": "tip-22",
    "skill": "Grammar",
    "title": "Verb agreement definition and examples",
    "url": "https://ieltsonlinetests.com/ielts-grammar/verb-agreement-definition-and-examples",
    "notes": [
      "Find the grammatical subject before choosing the verb. In the present simple, a third-person singular subject normally requires an -s form; plural subjects do not.",
      "Words between a subject and its verb do not automatically change the agreement. For Task 1, identify the head noun in expressions involving numbers and proportions.",
      "Check auxiliaries such as is/are and has/have as well as ordinary verbs when proofreading."
    ],
    "example": "Correct: 'The number of visitors has increased.' Correct: 'The visitors have arrived.' Correct: 'A number of visitors are waiting.'"
  }
]''')
