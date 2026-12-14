"""Source-only article directory for IELTS Online Tests.

Titles and destinations were checked against the publisher's pages on
2026-12-14. Optional excerpts are short verbatim passages, not generated
advice. Full articles stay on the publisher's website.
"""
import json

ARTICLES = json.loads(r'''[
  {
    "id": "tip-01",
    "skill": "Listening",
    "title": "10 techniques for IELTS Listening",
    "url": "https://ieltsonlinetests.com/listening-tips-reading-tips/10-techniques-ielts-listening",
    "tags": [
      "Listening",
      "Reading"
    ],
    "excerpt": "MAKE SURE YOU SPELL YOUR ANSWER CORRECTLY",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-02",
    "skill": "Listening",
    "title": "Three things you must get right in IELTS Listening",
    "url": "https://ieltsonlinetests.com/listening-tips/three-things-you-must-get-right-ielts-listening",
    "tags": [
      "Listening"
    ],
    "excerpt": "In the Listening test, you need to be very precise when answering the questions.",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-03",
    "skill": "Listening",
    "title": "WHAT IS SIGNPOST EXPRESSION IN IELTS LISTENING?",
    "url": "https://ieltsonlinetests.com/listening-tips/what-signpost-expression-ielts-listening",
    "tags": [
      "Listening"
    ],
    "excerpt": "It is used to make clear what has just happened, and what is going to happen next.",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-04",
    "skill": "Listening",
    "title": "How to Do Flow Chart Type of Questions in IELTS Listening?",
    "url": "https://ieltsonlinetests.com/listening-tips/how-do-flow-chart-type-questions-ielts-listening",
    "tags": [
      "Listening"
    ],
    "excerpt": "Audio Information Always Flows in Sequence",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-05",
    "skill": "Reading",
    "title": "HOW TO GET A BAND 8 IN IELTS READING",
    "url": "https://ieltsonlinetests.com/reading-tips/how-get-band-8-ielts-reading",
    "tags": [
      "Reading"
    ],
    "excerpt": "Skim read the summary to get a general understanding of what it’s about.",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-06",
    "skill": "Reading",
    "title": "How to learn a new word effectively",
    "url": "https://ieltsonlinetests.com/reading-tips/how-learn-new-word-effectively",
    "tags": [
      "Reading",
      "Vocabulary"
    ],
    "excerpt": "",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-07",
    "skill": "Reading",
    "title": "How to solve TRUE, FALSE, NOT GIVEN in IELTS Reading",
    "url": "https://ieltsonlinetests.com/reading-tips/how-solve-true-false-not-given-ielts-reading",
    "tags": [
      "Reading"
    ],
    "excerpt": "",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-08",
    "skill": "Reading",
    "title": "What are the steps to solve IELTS Reading True/False/Not given questions?",
    "url": "https://ieltsonlinetests.com/reading-tips/what-are-steps-solve-ielts-reading-truefalsenot-given-questions",
    "tags": [
      "Reading"
    ],
    "excerpt": "",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-09",
    "skill": "Reading",
    "title": "How to get good score in IELTS reading",
    "url": "https://ieltsonlinetests.com/reading-tips/how-get-good-score-ielts-reading",
    "tags": [
      "Reading"
    ],
    "excerpt": "",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-10",
    "skill": "Writing",
    "title": "How to Do a Process Chart Type of Question in IELTS Writing Task 1?",
    "url": "https://ieltsonlinetests.com/writing-tips/how-do-process-chart-type-question-ielts-writing-task-1",
    "tags": [
      "Writing"
    ],
    "excerpt": "Step 1: Read Question Properly and Write Introduction",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-11",
    "skill": "Writing",
    "title": "Do's and Don'ts in IELTS Writing Task 2",
    "url": "https://ieltsonlinetests.com/writing-tips/dos-and-donts-ielts-writing-task-2-ielts-mentor",
    "tags": [
      "Writing"
    ],
    "excerpt": "respond to all parts of the prompt fully.",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-12",
    "skill": "Writing",
    "title": "How to Use Commas Correctly in an IELTS Test",
    "url": "https://ieltsonlinetests.com/writing-tips/how-use-commas-correctly-ielts-test",
    "tags": [
      "Writing",
      "Grammar"
    ],
    "excerpt": "Commas are used to separate words and phrases when there are three or more of them.",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-13",
    "skill": "Writing",
    "title": "How to Do Line Graph Type of Question in IELTS Writing task 1?",
    "url": "https://ieltsonlinetests.com/writing-tips/how-do-line-graph-type-question-ielts-writing-task-1",
    "tags": [
      "Writing"
    ],
    "excerpt": "",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-14",
    "skill": "Writing",
    "title": "How to Brainstorm the Right Content for IELTS Writing Task 1?",
    "url": "https://ieltsonlinetests.com/writing-tips/how-brainstorm-right-content-ielts-writing-task-1",
    "tags": [
      "Writing"
    ],
    "excerpt": "",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-15",
    "skill": "Speaking",
    "title": "IELTS Speaking Questions 2025: What to Expect and How to Prepare",
    "url": "https://ieltsonlinetests.com/speaking-tips/ielts-speaking-questions-2025-what-expect-and-how-prepare",
    "tags": [
      "Speaking"
    ],
    "excerpt": "The IELTS Speaking test assesses your spoken English skills through a structured interview format comprising three parts:",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-16",
    "skill": "Speaking",
    "title": "How to add details while speaking?",
    "url": "https://ieltsonlinetests.com/speaking-tips/how-add-details-while-speaking",
    "tags": [
      "Speaking"
    ],
    "excerpt": "Let us first understand the causes of the problem and then we will learn how to solve it.",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-17",
    "skill": "Vocabulary",
    "title": "Memories and experiences Vocabulary",
    "url": "https://ieltsonlinetests.com/speaking-tips/memories-and-experiences-vocabulary",
    "tags": [
      "Vocabulary",
      "Speaking"
    ],
    "excerpt": "",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-18",
    "skill": "Vocabulary",
    "title": "Travel and Transport Vocabulary",
    "url": "https://ieltsonlinetests.com/speaking-tips/travel-and-transport-vocabulary",
    "tags": [
      "Vocabulary",
      "Speaking"
    ],
    "excerpt": "",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-19",
    "skill": "Grammar",
    "title": "Action verb definition, usages and examples",
    "url": "https://ieltsonlinetests.com/ielts-grammar/action-verb-definition-usages-and-examples",
    "tags": [
      "Grammar",
      "Writing",
      "Speaking"
    ],
    "excerpt": "Action verbs can be either transitive or intransitive:",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-20",
    "skill": "Grammar",
    "title": "Compound nouns",
    "url": "https://ieltsonlinetests.com/ielts-grammar/compound-nouns",
    "tags": [
      "Grammar",
      "Vocabulary",
      "Writing",
      "Speaking"
    ],
    "excerpt": "Compound nouns are formed by combining two or more words to create a single noun.",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-21",
    "skill": "Grammar",
    "title": "Collective noun",
    "url": "https://ieltsonlinetests.com/ielts-grammar/collective-noun",
    "tags": [
      "Grammar",
      "Writing",
      "Speaking"
    ],
    "excerpt": "",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-22",
    "skill": "Grammar",
    "title": "Verb agreement definition and examples",
    "url": "https://ieltsonlinetests.com/ielts-grammar/verb-agreement-definition-and-examples",
    "tags": [
      "Grammar",
      "Writing",
      "Speaking"
    ],
    "excerpt": "When the subject of a sentence is singular, the verb must be in the singular form.",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-23",
    "skill": "Listening",
    "title": "How to fetch high marks in listening test?",
    "url": "https://ieltsonlinetests.com/listening-tips/how-fetch-high-marks-listening-test",
    "tags": [
      "Listening"
    ],
    "excerpt": "",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-24",
    "skill": "Listening",
    "title": "How to Crack Section 1 of IELTS listening",
    "url": "https://ieltsonlinetests.com/listening-tips/how-crack-section-1-ielts-listening",
    "tags": [
      "Listening"
    ],
    "excerpt": "Let us find out the strategy you can adopt for section 1 of IELTS listening.",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-25",
    "skill": "Listening",
    "title": "378 High Frequency Words in IELTS Listening",
    "url": "https://ieltsonlinetests.com/listening-tips/378-high-frequency-words-in-listening",
    "tags": [
      "Listening",
      "Vocabulary"
    ],
    "excerpt": "",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-26",
    "skill": "Listening",
    "title": "How to avoid “silly” mistakes with telephone numbers in Part 1 IELTS listening",
    "url": "https://ieltsonlinetests.com/listening-tips/how-avoid-silly-mistakes-telephone-numbers-part-1-ielts-listening",
    "tags": [
      "Listening"
    ],
    "excerpt": "",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-27",
    "skill": "Reading",
    "title": "110 IELTS Words, IELTS Vocabulary List",
    "url": "https://ieltsonlinetests.com/reading-tips/110-ielts-words-ielts-vocabulary-list",
    "tags": [
      "Reading",
      "Vocabulary"
    ],
    "excerpt": "",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-28",
    "skill": "Reading",
    "title": "10 Important IELTS Reading Tips",
    "url": "https://ieltsonlinetests.com/reading-tips/10-important-ielts-reading-tips",
    "tags": [
      "Reading"
    ],
    "excerpt": "Develop a habit of reading in your free time!",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-29",
    "skill": "Reading",
    "title": "How to Find the Right Keywords in Reading Comprehension?",
    "url": "https://ieltsonlinetests.com/reading-tips/how-find-right-keywords-reading-comprehension",
    "tags": [
      "Reading"
    ],
    "excerpt": "An important part of skimming the passage is underlining keywords.",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-30",
    "skill": "Reading",
    "title": "How to Do Matching Heading Type of Questions in IELTS Reading?",
    "url": "https://ieltsonlinetests.com/reading-tips/how-do-matching-heading-type-questions-ielts-reading",
    "tags": [
      "Reading"
    ],
    "excerpt": "Headings are short sentences that summarise the information in a paragraph.",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-31",
    "skill": "Reading",
    "title": "IELTS Reading- Matching Information to Paragraphs",
    "url": "https://ieltsonlinetests.com/reading-tips/ielts-reading-matching-information-paragraphs",
    "tags": [
      "Reading"
    ],
    "excerpt": "",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-32",
    "skill": "Reading",
    "title": "How to Do Summary Completion Type of Questions in IELTS Reading?",
    "url": "https://ieltsonlinetests.com/reading-tips/how-do-summary-completion-type-questions-ielts-reading",
    "tags": [
      "Reading"
    ],
    "excerpt": "",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-33",
    "skill": "Reading",
    "title": "IELTS Reading Tips (Previewing & Skimming)",
    "url": "https://ieltsonlinetests.com/reading-tips/ielts-reading-tips-previewing-skimming",
    "tags": [
      "Reading"
    ],
    "excerpt": "",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-34",
    "skill": "Writing",
    "title": "Tips for IELTS Writing",
    "url": "https://ieltsonlinetests.com/writing-tips/tips-ielts-writing",
    "tags": [
      "Writing"
    ],
    "excerpt": "",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-35",
    "skill": "Writing",
    "title": "Common Spelling Errors and How to Avoid Them",
    "url": "https://ieltsonlinetests.com/writing-tips/common-spelling-errors-and-how-avoid-them",
    "tags": [
      "Writing",
      "Grammar",
      "Vocabulary"
    ],
    "excerpt": "",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-36",
    "skill": "Writing",
    "title": "Describing Maps: Changes in the Future",
    "url": "https://ieltsonlinetests.com/writing-tips/describing-maps-changes-future",
    "tags": [
      "Writing",
      "Grammar"
    ],
    "excerpt": "In this week's webinar, IELTS expert Stephen will guide us through describing a map in Academic Writing: Task 1.",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-37",
    "skill": "Writing",
    "title": "What are the Common Errors While Writing an Essay?",
    "url": "https://ieltsonlinetests.com/writing-tips/what-are-common-errors-while-writing-essay",
    "tags": [
      "Writing",
      "Grammar"
    ],
    "excerpt": "",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-38",
    "skill": "Speaking",
    "title": "IELTS Speaking tips",
    "url": "https://ieltsonlinetests.com/recent-actual-tests/ielts-speaking-tips",
    "tags": [
      "Speaking"
    ],
    "excerpt": "",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-39",
    "skill": "Vocabulary",
    "title": "Housing and places Vocabulary",
    "url": "https://ieltsonlinetests.com/speaking-tips/housing-and-places-vocabulary",
    "tags": [
      "Vocabulary",
      "Speaking"
    ],
    "excerpt": "",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-40",
    "skill": "Vocabulary",
    "title": "Fitness and environment Vocabulary",
    "url": "https://ieltsonlinetests.com/speaking-tips/fitness-and-environment-vocabulary",
    "tags": [
      "Vocabulary",
      "Speaking"
    ],
    "excerpt": "",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-41",
    "skill": "Vocabulary",
    "title": "Shopping and lifestyle Vocabulary",
    "url": "https://ieltsonlinetests.com/speaking-tips/shopping-and-lifestyle-vocabulary",
    "tags": [
      "Vocabulary",
      "Speaking"
    ],
    "excerpt": "",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-42",
    "skill": "Vocabulary",
    "title": "People and Wildlife Vocabulary",
    "url": "https://ieltsonlinetests.com/speaking-tips/people-and-wildlife-vocabulary",
    "tags": [
      "Vocabulary",
      "Speaking"
    ],
    "excerpt": "",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-43",
    "skill": "Speaking",
    "title": "Memories and experiences part 2",
    "url": "https://ieltsonlinetests.com/speaking-tips/memories-and-experiences-part-2",
    "tags": [
      "Speaking"
    ],
    "excerpt": "",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-44",
    "skill": "Speaking",
    "title": "Fitness and environment part 2",
    "url": "https://ieltsonlinetests.com/speaking-tips/fitness-and-environment-part-2",
    "tags": [
      "Speaking"
    ],
    "excerpt": "",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-45",
    "skill": "Speaking",
    "title": "Work and Study part 2",
    "url": "https://ieltsonlinetests.com/speaking-tips/work-and-study-part-2",
    "tags": [
      "Speaking"
    ],
    "excerpt": "",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-46",
    "skill": "Grammar",
    "title": "Open Compounds",
    "url": "https://ieltsonlinetests.com/ielts-grammar/open-compounds",
    "tags": [
      "Grammar",
      "Vocabulary",
      "Writing",
      "Speaking"
    ],
    "excerpt": "",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-47",
    "skill": "Grammar",
    "title": "Hyphenated Noun Compounds",
    "url": "https://ieltsonlinetests.com/ielts-grammar/hyphenated-noun-compounds",
    "tags": [
      "Grammar",
      "Vocabulary",
      "Writing",
      "Speaking"
    ],
    "excerpt": "",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-48",
    "skill": "Grammar",
    "title": "Closed or Solid Noun Compounds",
    "url": "https://ieltsonlinetests.com/ielts-grammar/closed-or-solid-noun-compounds",
    "tags": [
      "Grammar",
      "Vocabulary",
      "Writing",
      "Speaking"
    ],
    "excerpt": "",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-49",
    "skill": "Grammar",
    "title": "Plural and Possessive Forms of Nouns",
    "url": "https://ieltsonlinetests.com/ielts-grammar/plural-and-possessive-forms-nouns",
    "tags": [
      "Grammar",
      "Writing",
      "Speaking"
    ],
    "excerpt": "",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-50",
    "skill": "Grammar",
    "title": "Uncountable nouns",
    "url": "https://ieltsonlinetests.com/ielts-grammar/uncountable-nouns",
    "tags": [
      "Grammar",
      "Writing",
      "Speaking"
    ],
    "excerpt": "Uncountable nouns are considered as a mass or a whole, rather than as individual units.",
    "verified_on": "2026-12-14"
  },
  {
    "id": "tip-51",
    "skill": "Grammar",
    "title": "Countable Nouns",
    "url": "https://ieltsonlinetests.com/ielts-grammar/countable-nouns",
    "tags": [
      "Grammar",
      "Writing",
      "Speaking"
    ],
    "excerpt": "",
    "verified_on": "2026-12-14"
  }
]''')
