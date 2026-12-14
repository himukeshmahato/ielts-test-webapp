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
    "example": "If the gap reads 'The course costs £___', prepare to hear a number. A speaker might mention an old fee before confirming the current one.",
    "tags": [
      "Listening",
      "Reading"
    ]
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
    "example": "For 'meet at the ___', if the speaker says 'meet at the library', enter 'library', not 'at the library'.",
    "tags": [
      "Listening"
    ]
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
    "example": "A lecturer says, 'Having considered the costs, we can now examine the benefits.' This signals a transition to the benefits section.",
    "tags": [
      "Listening"
    ]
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
    "example": "A production chart shows washing → ___ → packaging. If the recording says the items are dried before packing, the missing action may be 'drying', depending on the printed wording.",
    "tags": [
      "Listening"
    ]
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
    "example": "A question mentions 'a reduction in expenditure'; the passage may say 'costs fell'. Recognise the shared meaning before checking the details.",
    "tags": [
      "Reading"
    ]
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
    "example": "Word: sustainable. Related form: sustainability. Example: 'The council is investing in sustainable transport.'",
    "tags": [
      "Reading",
      "Vocabulary"
    ]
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
    "example": "Text: 'The library opened in 2018.' Statement: 'It opened in 2020' is FALSE. 'It cost £2 million to build' is NOT GIVEN.",
    "tags": [
      "Reading"
    ]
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
    "example": "If the writer supports more cycling lanes but says nothing about reducing bus fares, a statement about the writer's support for cheaper buses is NOT GIVEN.",
    "tags": [
      "Reading"
    ]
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
    "example": "When a matching task permits repeated letters, the same paragraph may provide evidence for two different statements.",
    "tags": [
      "Reading"
    ]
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
    "example": "Overview: 'Overall, the material passes through three preparation stages before it is packaged for distribution.'",
    "tags": [
      "Writing"
    ]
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
    "example": "Instead of 'Everyone knows technology is good', write a qualified claim: 'Digital tools can improve access to education when learners have reliable connectivity.'",
    "tags": [
      "Writing"
    ]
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
    "example": "Correct: 'Although the population increased, the demand for water fell.' Also correct: 'Costs rose, but profits remained stable.'",
    "tags": [
      "Writing",
      "Grammar"
    ]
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
    "example": "If A rises from 25 to 60 while B falls from 50 to 35, an overview could contrast their directions and note that A eventually overtakes B.",
    "tags": [
      "Writing"
    ]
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
    "example": "On a before-and-after map, prioritise a new road, the replacement of housing with a park, and the river that remains in the same location.",
    "tags": [
      "Writing"
    ]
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
    "example": "Question: 'Should cities invest more in public transport?' Give your position, explain why, and illustrate it with a specific situation.",
    "tags": [
      "Speaking"
    ]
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
    "example": "Short answer: 'I enjoy walking.' Developed answer: 'I enjoy walking because it helps me relax after classes, especially in the evening when the roads are quieter.'",
    "tags": [
      "Speaking"
    ]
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
    "example": "Useful original examples: a vivid recollection, a turning point, a rewarding experience. 'My first presentation was a turning point because it made me more confident.'",
    "tags": [
      "Vocabulary",
      "Speaking"
    ]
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
    "example": "An itinerary is a planned route or schedule; a commuter travels regularly between home and work. 'Many commuters experience delays during peak hours.'",
    "tags": [
      "Vocabulary",
      "Speaking"
    ]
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
    "example": "Transitive: 'The researcher collected samples.' Intransitive: 'The temperature rose.' Passive: 'The samples were collected.'",
    "tags": [
      "Grammar",
      "Writing",
      "Speaking"
    ]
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
    "example": "Open: bus stop. Closed: rainfall. Hyphenated: editor-in-chief. Plural: bus stops, editors-in-chief.",
    "tags": [
      "Grammar",
      "Vocabulary",
      "Writing",
      "Speaking"
    ]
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
    "example": "As a unit: 'The committee has reached its decision.' As individuals: 'The committee members have expressed different views.'",
    "tags": [
      "Grammar",
      "Writing",
      "Speaking"
    ]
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
    "example": "Correct: 'The number of visitors has increased.' Correct: 'The visitors have arrived.' Correct: 'A number of visitors are waiting.'",
    "tags": [
      "Grammar",
      "Writing",
      "Speaking"
    ]
  },
  {
    "id": "tip-23",
    "skill": "Listening",
    "title": "How to fetch high marks in listening test?",
    "url": "https://ieltsonlinetests.com/listening-tips/how-fetch-high-marks-listening-test",
    "notes": [
      "Build listening stamina with everyday English and lectures, then practise full tests without replay. Predict gaps from their grammatical context and follow corrections or contrasts before entering the final answer.",
      "Review spelling and numbering; practise both academic and everyday conversations. Use the time allowed in your chosen test format rather than assuming paper-test transfer time applies to computer tests."
    ],
    "example": "A speaker first proposes 6 pm, then agrees on 7 pm. Write the final confirmed time.",
    "tags": [
      "Listening"
    ]
  },
  {
    "id": "tip-24",
    "skill": "Listening",
    "title": "How to Crack Section 1 of IELTS listening",
    "url": "https://ieltsonlinetests.com/listening-tips/how-crack-section-1-ielts-listening",
    "notes": [
      "Expect everyday transactions such as bookings or enquiries. Identify the required information before listening: names, addresses, times, prices or facilities.",
      "Practise distinguishing similar-sounding letters, numbers and corrections. Check the form's instructions and complete only the missing information."
    ],
    "example": "The receptionist says, 'It is Kent Road, K-E-N-T.' Enter Kent if Road is already printed.",
    "tags": [
      "Listening"
    ]
  },
  {
    "id": "tip-25",
    "skill": "Listening",
    "title": "378 High Frequency Words in IELTS Listening",
    "url": "https://ieltsonlinetests.com/listening-tips/378-high-frequency-words-in-listening",
    "notes": [
      "Study high-frequency listening vocabulary in small groups: dates, addresses, accommodation, education, transport and everyday services. Practise writing words from audio without looking.",
      "Keep an error log of confusing sounds and spellings, and revisit them in short dictation sessions."
    ],
    "example": "Original dictation set: accommodation, Wednesday, receipt, timetable, deposit.",
    "tags": [
      "Listening",
      "Vocabulary"
    ]
  },
  {
    "id": "tip-26",
    "skill": "Listening",
    "title": "How to avoid “silly” mistakes with telephone numbers in Part 1 IELTS listening",
    "url": "https://ieltsonlinetests.com/listening-tips/how-avoid-silly-mistakes-telephone-numbers-part-1-ielts-listening",
    "notes": [
      "Practise writing digits at natural speaking speed. Pay attention to repeated numbers, zero pronounced as oh, and corrections.",
      "Keep your place in the conversation even if you miss a digit. Check the completed number against the expected format during review."
    ],
    "example": "Double seven, oh, four means 7704.",
    "tags": [
      "Listening"
    ]
  },
  {
    "id": "tip-27",
    "skill": "Reading",
    "title": "110 IELTS Words, IELTS Vocabulary List",
    "url": "https://ieltsonlinetests.com/reading-tips/110-ielts-words-ielts-vocabulary-list",
    "notes": [
      "Build a personalised academic word list from reading passages. Record the meaning, word family and a natural collocation instead of memorising a bare translation.",
      "Use retrieval practice: cover the definition, recall it, then make a new sentence. Distinguish similar words by context."
    ],
    "example": "Assess → assessment; conduct an assessment; assess the impact of a policy.",
    "tags": [
      "Reading",
      "Vocabulary"
    ]
  },
  {
    "id": "tip-28",
    "skill": "Reading",
    "title": "10 Important IELTS Reading Tips",
    "url": "https://ieltsonlinetests.com/reading-tips/10-important-ielts-reading-tips",
    "notes": [
      "Read the instructions, identify the question type and budget your time across three passages. Use skimming for structure and scanning for specific evidence.",
      "Answers must be supported by the text. Keep track of word limits and check spelling before submission."
    ],
    "example": "For a 60-minute sitting, reserve time to review uncertain answers instead of spending ten minutes on one item.",
    "tags": [
      "Reading"
    ]
  },
  {
    "id": "tip-29",
    "skill": "Reading",
    "title": "How to Find the Right Keywords in Reading Comprehension?",
    "url": "https://ieltsonlinetests.com/reading-tips/how-find-right-keywords-reading-comprehension",
    "notes": [
      "Select distinctive terms such as names, numbers, technical nouns and unusual phrases. Predict equivalent expressions before scanning.",
      "When a likely location is found, read the surrounding sentence and confirm qualifiers, negation and the precise relationship."
    ],
    "example": "The question says 'shorter waiting times'; search for 'reduced delays' or similar wording.",
    "tags": [
      "Reading"
    ]
  },
  {
    "id": "tip-30",
    "skill": "Reading",
    "title": "How to Do Matching Heading Type of Questions in IELTS Reading?",
    "url": "https://ieltsonlinetests.com/reading-tips/how-do-matching-heading-type-questions-ielts-reading",
    "notes": [
      "A heading describes the paragraph's main purpose, not an isolated example. Skim the topic and closing sentences, then consider the whole paragraph.",
      "Compare all headings before committing; eliminate choices that are too narrow or refer only to supporting details."
    ],
    "example": "A paragraph explains why a pilot was introduced and mentions one cost. A heading about its motivation fits better than one about the cost.",
    "tags": [
      "Reading"
    ]
  },
  {
    "id": "tip-31",
    "skill": "Reading",
    "title": "IELTS Reading- Matching Information to Paragraphs",
    "url": "https://ieltsonlinetests.com/reading-tips/ielts-reading-matching-information-paragraphs",
    "notes": [
      "Match a specific fact or claim rather than the overall topic. Scan for paraphrases and distinctive details.",
      "Information can appear in a different order from the questions. Reuse a paragraph letter only if the instructions permit it."
    ],
    "example": "A question asks who funded a project; locate the funding statement rather than choosing the paragraph that introduces the project.",
    "tags": [
      "Reading"
    ]
  },
  {
    "id": "tip-32",
    "skill": "Reading",
    "title": "How to Do Summary Completion Type of Questions in IELTS Reading?",
    "url": "https://ieltsonlinetests.com/reading-tips/how-do-summary-completion-type-questions-ielts-reading",
    "notes": [
      "Read the summary as a whole and identify the part of speech needed in each blank. Locate the corresponding passage using paraphrases.",
      "When words are supplied, choose the option that fits both meaning and grammar. When answers must come from the passage, obey the word limit and copy the required words accurately."
    ],
    "example": "The passage says 'the devices were inspected weekly'. In 'The devices underwent a weekly ___', an available noun such as 'inspection' may fit a word-list task.",
    "tags": [
      "Reading"
    ]
  },
  {
    "id": "tip-33",
    "skill": "Reading",
    "title": "IELTS Reading Tips (Previewing & Skimming)",
    "url": "https://ieltsonlinetests.com/reading-tips/ielts-reading-tips-previewing-skimming",
    "notes": [
      "Preview headings, illustrations and paragraph structure before close reading. Skim for the central argument without stopping at every unfamiliar word.",
      "Use that mental map to locate evidence, then read the relevant section carefully. Skimming alone is not enough to verify an answer."
    ],
    "example": "After previewing a passage about water conservation, identify which paragraph describes a study and which reports its results.",
    "tags": [
      "Reading"
    ]
  },
  {
    "id": "tip-34",
    "skill": "Writing",
    "title": "Tips for IELTS Writing",
    "url": "https://ieltsonlinetests.com/writing-tips/tips-ielts-writing",
    "notes": [
      "Allocate roughly 20 minutes to Academic Task 1 and 40 to Task 2. Task 2 contributes more to the Writing score. Plan and proofread both tasks.",
      "Task 1 needs an overview and accurate comparisons; Task 2 needs a complete response and developed arguments. Both require clear organisation, vocabulary and grammar."
    ],
    "example": "For a 60-minute practice test, use separate planning, writing and proofreading periods for each task.",
    "tags": [
      "Writing"
    ]
  },
  {
    "id": "tip-35",
    "skill": "Writing",
    "title": "Common Spelling Errors and How to Avoid Them",
    "url": "https://ieltsonlinetests.com/writing-tips/common-spelling-errors-and-how-avoid-them",
    "notes": [
      "Keep a list of your recurring spelling mistakes and practise correct word forms in context. Pay special attention to double consonants, unstressed vowels and suffixes.",
      "Proofread for spelling alongside grammar; use a consistent recognised English spelling convention."
    ],
    "example": "Practise: accommodate, necessary, separate, successful, government.",
    "tags": [
      "Writing",
      "Grammar",
      "Vocabulary"
    ]
  },
  {
    "id": "tip-36",
    "skill": "Writing",
    "title": "Describing Maps: Changes in the Future",
    "url": "https://ieltsonlinetests.com/writing-tips/describing-maps-changes-future",
    "notes": [
      "Compare the existing plan with proposed developments. Identify additions, removals, conversions and unchanged features before writing.",
      "Use future and planned-change language accurately. Group changes by location or function; do not invent reasons."
    ],
    "example": "A car park is planned for the western side, while the existing path will remain.",
    "tags": [
      "Writing",
      "Grammar"
    ]
  },
  {
    "id": "tip-37",
    "skill": "Writing",
    "title": "What are the Common Errors While Writing an Essay?",
    "url": "https://ieltsonlinetests.com/writing-tips/what-are-common-errors-while-writing-essay",
    "notes": [
      "Check that the essay answers every instruction and that each paragraph advances one relevant idea. Avoid unclear opinions, irrelevant examples and memorised filler.",
      "Edit agreement, articles, word forms and sentence boundaries. Connect ideas by meaning, not by inserting a linking word mechanically."
    ],
    "example": "Change 'People is affected' to 'People are affected'. Explain the effect with a relevant example.",
    "tags": [
      "Writing",
      "Grammar"
    ]
  },
  {
    "id": "tip-38",
    "skill": "Speaking",
    "title": "IELTS Speaking tips",
    "url": "https://ieltsonlinetests.com/recent-actual-tests/ielts-speaking-tips",
    "notes": [
      "Respond naturally to the examiner's actual question. Add a reason or example rather than stopping at yes or no.",
      "Record your practice and review clarity, fluency and natural organisation. You may ask for clarification if needed; avoid memorised speeches."
    ],
    "example": "Question: Do you enjoy cooking? Answer directly, then explain what you cook and why you enjoy it.",
    "tags": [
      "Speaking"
    ]
  },
  {
    "id": "tip-39",
    "skill": "Vocabulary",
    "title": "Housing and places Vocabulary",
    "url": "https://ieltsonlinetests.com/speaking-tips/housing-and-places-vocabulary",
    "notes": [
      "Learn precise language for accommodation, neighbourhoods and facilities. Practise describing location, layout and what makes a place convenient.",
      "Use collocations in complete sentences rather than memorising disconnected synonyms."
    ],
    "example": "A residential area, a spacious apartment, within walking distance, well connected.",
    "tags": [
      "Vocabulary",
      "Speaking"
    ]
  },
  {
    "id": "tip-40",
    "skill": "Vocabulary",
    "title": "Fitness and environment Vocabulary",
    "url": "https://ieltsonlinetests.com/speaking-tips/fitness-and-environment-vocabulary",
    "notes": [
      "Distinguish health habits from environmental concerns. Learn phrases for physical activity, pollution and sustainable choices.",
      "Practise linking a specific action to an effect."
    ],
    "example": "Regular exercise improves stamina; reliable public transport can reduce emissions.",
    "tags": [
      "Vocabulary",
      "Speaking"
    ]
  },
  {
    "id": "tip-41",
    "skill": "Vocabulary",
    "title": "Shopping and lifestyle Vocabulary",
    "url": "https://ieltsonlinetests.com/speaking-tips/shopping-and-lifestyle-vocabulary",
    "notes": [
      "Use vocabulary for purchasing decisions, daily routines and consumer habits. Explain why a product or routine suits you.",
      "Practise comparing price, quality, convenience and environmental effects."
    ],
    "example": "An impulse purchase, good value for money, a balanced routine.",
    "tags": [
      "Vocabulary",
      "Speaking"
    ]
  },
  {
    "id": "tip-42",
    "skill": "Vocabulary",
    "title": "People and Wildlife Vocabulary",
    "url": "https://ieltsonlinetests.com/speaking-tips/people-and-wildlife-vocabulary",
    "notes": [
      "Learn expressions for behaviour, relationships and animal habitats. Distinguish individual characteristics from general claims about species.",
      "Use accurate examples to develop a description or discussion."
    ],
    "example": "A supportive colleague, a natural habitat, wildlife conservation.",
    "tags": [
      "Vocabulary",
      "Speaking"
    ]
  },
  {
    "id": "tip-43",
    "skill": "Speaking",
    "title": "Memories and experiences part 2",
    "url": "https://ieltsonlinetests.com/speaking-tips/memories-and-experiences-part-2",
    "notes": [
      "Use the preparation minute to note the event, people, sequence and why it mattered. Tell a coherent story rather than reading a memorised script.",
      "Develop the account with specific details and a reflection on the experience."
    ],
    "example": "Original cue card: Describe a time when you learned something unexpectedly. Explain where it happened, what you learned and why you remember it.",
    "tags": [
      "Speaking"
    ]
  },
  {
    "id": "tip-44",
    "skill": "Speaking",
    "title": "Fitness and environment part 2",
    "url": "https://ieltsonlinetests.com/speaking-tips/fitness-and-environment-part-2",
    "notes": [
      "Prepare a specific experience or place connected to health or the environment. Describe it clearly and explain your personal reaction.",
      "Use the cue-card points to organise an extended response, with details rather than repetitive general statements."
    ],
    "example": "Original cue card: Describe an outdoor activity you enjoy. Explain where, when and why you do it.",
    "tags": [
      "Speaking"
    ]
  },
  {
    "id": "tip-45",
    "skill": "Speaking",
    "title": "Work and Study part 2",
    "url": "https://ieltsonlinetests.com/speaking-tips/work-and-study-part-2",
    "notes": [
      "Organise your answer around a specific job, course or learning experience. Explain your responsibilities, challenges and outcomes.",
      "Use accurate tenses and relevant work or education vocabulary, and include a personal reflection."
    ],
    "example": "Original cue card: Describe a project you completed with other people. Explain your role and what you learned.",
    "tags": [
      "Speaking"
    ]
  },
  {
    "id": "tip-46",
    "skill": "Grammar",
    "title": "Open Compounds",
    "url": "https://ieltsonlinetests.com/ielts-grammar/open-compounds",
    "notes": [
      "Some compound nouns are written as separate words. Their meaning functions as a single unit.",
      "Check conventional spelling in a dictionary and pluralise the relevant head noun."
    ],
    "example": "Bus stop → bus stops; washing machine → washing machines.",
    "tags": [
      "Grammar",
      "Vocabulary",
      "Writing",
      "Speaking"
    ]
  },
  {
    "id": "tip-47",
    "skill": "Grammar",
    "title": "Hyphenated Noun Compounds",
    "url": "https://ieltsonlinetests.com/ielts-grammar/hyphenated-noun-compounds",
    "notes": [
      "Some established compound nouns use hyphens. Do not assume every compound requires one.",
      "For many multiword compounds, plural marking belongs on the main noun rather than the last word."
    ],
    "example": "Editor-in-chief → editors-in-chief; mother-in-law → mothers-in-law.",
    "tags": [
      "Grammar",
      "Vocabulary",
      "Writing",
      "Speaking"
    ]
  },
  {
    "id": "tip-48",
    "skill": "Grammar",
    "title": "Closed or Solid Noun Compounds",
    "url": "https://ieltsonlinetests.com/ielts-grammar/closed-or-solid-noun-compounds",
    "notes": [
      "Closed compounds combine elements into one written word. Learn their established spelling as a unit.",
      "Distinguish closed forms from related open compounds; check the dictionary when uncertain."
    ],
    "example": "Rainfall, greenhouse, notebook, timetable.",
    "tags": [
      "Grammar",
      "Vocabulary",
      "Writing",
      "Speaking"
    ]
  },
  {
    "id": "tip-49",
    "skill": "Grammar",
    "title": "Plural and Possessive Forms of Nouns",
    "url": "https://ieltsonlinetests.com/ielts-grammar/plural-and-possessive-forms-nouns",
    "notes": [
      "Plural nouns show number, whereas possessives show a relationship or ownership. Regular plural nouns ending in s take an apostrophe after that s when possessive.",
      "Irregular plurals and singular nouns generally use apostrophe-s. Avoid using apostrophes simply to form plurals."
    ],
    "example": "One student's answer; several students' answers; children's books.",
    "tags": [
      "Grammar",
      "Writing",
      "Speaking"
    ]
  },
  {
    "id": "tip-50",
    "skill": "Grammar",
    "title": "Uncountable nouns",
    "url": "https://ieltsonlinetests.com/ielts-grammar/uncountable-nouns",
    "notes": [
      "Uncountable nouns generally do not take a plural ending or a/an. Use quantifiers such as much, some or a piece of where appropriate.",
      "Some nouns have countable and uncountable meanings depending on context."
    ],
    "example": "Information, advice, equipment; a piece of advice; much information.",
    "tags": [
      "Grammar",
      "Writing",
      "Speaking"
    ]
  },
  {
    "id": "tip-51",
    "skill": "Grammar",
    "title": "Countable Nouns",
    "url": "https://ieltsonlinetests.com/ielts-grammar/countable-nouns",
    "notes": [
      "Countable nouns can be singular or plural. Singular countable nouns normally need a determiner; use many and fewer with countable plurals.",
      "Check irregular plural forms and subject–verb agreement."
    ],
    "example": "A person, two people; fewer cars; many students.",
    "tags": [
      "Grammar",
      "Writing",
      "Speaking"
    ]
  }
]''')
