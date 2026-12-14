"""Original targeted practice exercises and ordered learning tracks.

Reference-inspired organization only; all prompts and examples are independently written.
"""
import json
DATA = json.loads(r'''{
  "modules": [
    {
      "id": "w-t1-paraphrase",
      "skill": "Writing",
      "title": "Task 1 • Paraphrase the question",
      "tip": "Rewrite the task description without changing its scope, unit, date range or subject.",
      "steps": [
        "Identify the chart type, subject, location and period.",
        "Change the sentence structure or choose a precise synonym.",
        "Compare the new sentence with the original to catch lost details."
      ],
      "items": [],
      "open": {
        "prompt": "The line graph shows the percentage of households with broadband access in three regions between 2010 and 2025. Rewrite this in one sentence.",
        "example": "The line graph compares the proportions of households with broadband access in three regions from 2010 to 2025.",
        "checklist": [
          "Retain the chart type and three regions",
          "Keep the household percentage meaning",
          "Include both dates",
          "Do not add findings"
        ],
        "hint": "Try a comparison verb rather than repeating shows.",
        "seconds": 360,
        "prep": 0
      }
    },
    {
      "id": "w-t1-features",
      "skill": "Writing",
      "title": "Task 1 • Select key features",
      "tip": "Find the most important pattern and one comparison before writing. Separate overall features from supporting figures.",
      "steps": [
        "Identify highest and lowest categories.",
        "Look for changes, convergence or divergence.",
        "Group information into two meaningful patterns."
      ],
      "items": [],
      "open": {
        "prompt": "Identify two key features, without copying every figure. Summarize the table in two brief notes.",
        "example": "Rail and cycling increased, whereas car use declined. Cars remained the most common mode despite the fall.",
        "checklist": [
          "Identify the contrasting trends",
          "Recognise the largest category",
          "Use no invented data",
          "Do not list every figure"
        ],
        "hint": "First compare each row across time, then compare the final column.",
        "table": {
          "caption": "Share of commuter journeys (%)",
          "columns": [
            "Mode",
            "2010",
            "2025"
          ],
          "rows": [
            [
              "Car",
              "65",
              "48"
            ],
            [
              "Rail",
              "20",
              "30"
            ],
            [
              "Cycle",
              "15",
              "22"
            ]
          ]
        },
        "seconds": 360,
        "prep": 0
      }
    },
    {
      "id": "w-t1-sentence",
      "skill": "Writing",
      "title": "Task 1 • Turn data into accurate sentences",
      "tip": "Report figures with accurate subjects, units, tense and prepositions.",
      "steps": [
        "Choose the subject and its unit.",
        "Select a verb or comparison pattern.",
        "Use from/to for levels and by for the difference."
      ],
      "items": [],
      "open": {
        "prompt": "Write one complete sentence describing the change in rail passengers.",
        "example": "The number of rail passengers rose by 1.5 million, from 2.5 million in 2015 to 4 million in 2025.",
        "checklist": [
          "Use the past tense",
          "Include the unit million",
          "Use from/to/by accurately"
        ],
        "hint": "Difference = final minus initial.",
        "table": {
          "caption": "Rail passengers",
          "columns": [
            "Year",
            "Millions"
          ],
          "rows": [
            [
              "2015",
              "2.5"
            ],
            [
              "2025",
              "4.0"
            ]
          ]
        },
        "seconds": 360,
        "prep": 0
      }
    },
    {
      "id": "w-t1-body",
      "skill": "Writing",
      "title": "Task 1 • Write a detail paragraph",
      "tip": "Group related figures into a coherent paragraph rather than listing values in isolation.",
      "steps": [
        "Select a group with a common trend.",
        "State the pattern and support it with two or three figures.",
        "Compare within the group and use a logical order."
      ],
      "items": [],
      "open": {
        "prompt": "Write a 45–65-word detail paragraph comparing the changes in online and shop sales.",
        "example": "Online sales doubled from £20 million in 2018 to £40 million in 2024. In contrast, shop sales declined by £10 million over the same period, although at £50 million they remained higher than online sales in the final year.",
        "checklist": [
          "Include both channels",
          "Use selected figures with correct units",
          "Make at least one explicit comparison",
          "No invented explanations"
        ],
        "hint": "Compare the two directions and the final ranking.",
        "table": {
          "caption": "Retail sales (£ million)",
          "columns": [
            "Channel",
            "2018",
            "2024"
          ],
          "rows": [
            [
              "Online",
              "20",
              "40"
            ],
            [
              "Shop",
              "60",
              "50"
            ]
          ]
        },
        "seconds": 360,
        "prep": 0
      }
    },
    {
      "id": "w-t2-outline",
      "skill": "Writing",
      "title": "Task 2 • Plan an essay",
      "tip": "Decide exactly what the question requires before writing. Plan a clear position and two developed ideas.",
      "steps": [
        "Underline the instruction and scope.",
        "Choose two distinct, defensible ideas.",
        "For each idea, plan a reason and an example."
      ],
      "items": [],
      "open": {
        "prompt": "Some people think public transport should be free. To what extent do you agree or disagree? Write a thesis and a two-paragraph outline.",
        "example": "Thesis: I partly agree; targeted free travel is better than a universal subsidy. Body 1: lower costs improve access to work for low-income residents. Body 2: universal free fares may reduce funds for frequent, reliable services; targeted discounts can protect access and quality.",
        "checklist": [
          "State a clear degree of agreement",
          "Outline two distinct ideas",
          "Develop each with a reason or example",
          "Maintain the same position"
        ],
        "hint": "Distinguish affordability from service quality.",
        "seconds": 360,
        "prep": 0
      }
    },
    {
      "id": "w-t2-intro",
      "skill": "Writing",
      "title": "Task 2 • Introduction and thesis",
      "tip": "Write a concise introduction that establishes the issue and answers the question.",
      "steps": [
        "Restate the issue without changing meaning.",
        "Respond to every instruction in a thesis.",
        "Keep the introduction focused; save detailed evidence for the body."
      ],
      "items": [],
      "open": {
        "prompt": "Some think employers should allow staff to work from home whenever possible. To what extent do you agree or disagree? Write an introduction.",
        "example": "Whether employees should be permitted to work remotely whenever their duties allow is widely debated. I largely support flexible working, provided employers maintain effective communication and ensure that essential on-site tasks are covered.",
        "checklist": [
          "Paraphrase the topic",
          "State a clear degree of agreement",
          "Do not introduce an unrelated debate"
        ],
        "hint": "A conditional qualification can make your position precise.",
        "seconds": 360,
        "prep": 0
      }
    },
    {
      "id": "w-t2-idea",
      "skill": "Writing",
      "title": "Task 2 • Develop a body paragraph",
      "tip": "Move from a clear claim to explanation and a specific example. Do not merely repeat the claim.",
      "steps": [
        "Write a topic sentence with one main idea.",
        "Explain how or why the idea matters.",
        "Use a concrete, plausible example; link it back to the argument."
      ],
      "items": [],
      "open": {
        "prompt": "Develop one argument for improving public libraries: access to digital resources.",
        "example": "Public libraries can reduce barriers to digital participation. People who cannot afford a computer or a reliable internet connection may struggle to complete job applications or access government services. A library with free computers and basic technical support gives such residents a practical way to perform these tasks.",
        "checklist": [
          "One clear central claim",
          "Explain a causal mechanism",
          "Use a relevant example",
          "Avoid fabricated statistics"
        ],
        "hint": "Ask how a resident benefits in practice.",
        "seconds": 360,
        "prep": 0
      }
    },
    {
      "id": "w-t2-conclusion",
      "skill": "Writing",
      "title": "Task 2 • Write a conclusion",
      "tip": "Restate your answer and synthesize the main reasons without adding new evidence.",
      "steps": [
        "Return to the question and your thesis.",
        "Summarize the strongest reasoning in fresh language.",
        "Avoid new arguments, examples or unsupported predictions."
      ],
      "items": [],
      "open": {
        "prompt": "Your essay argues that cities should prioritize affordable public transport and safe cycling infrastructure over new car lanes. Write a conclusion.",
        "example": "In conclusion, cities should give priority to accessible public transport and safe cycling routes rather than expand road capacity for cars, as these measures can offer residents practical alternatives to driving and reduce pressure on existing roads.",
        "checklist": [
          "Restate the position",
          "Synthesize existing reasons",
          "No new argument"
        ],
        "hint": "Use one or two sentences.",
        "seconds": 360,
        "prep": 0
      }
    }
  ],
  "variations": {
    "w-t1-paraphrase": [
      {
        "prompt": "The table gives information about the amount of water used by agriculture, industry and households in two cities in 2024. Write a report opening.",
        "example": "The table compares water consumption across three sectors in two cities in 2024.",
        "checklist": [
          "Retain sectors and two cities",
          "Keep year",
          "Preserve water consumption",
          "Avoid an opinion"
        ],
        "hint": "The subject can become a noun phrase.",
        "seconds": 360,
        "prep": 0
      },
      {
        "prompt": "The maps illustrate changes to a public park between 2000 and the present day. Write an introduction.",
        "example": "The two maps show how a public park has changed since 2000.",
        "checklist": [
          "Retain map type",
          "Keep the public park",
          "Retain the time comparison",
          "Avoid describing invented changes"
        ],
        "hint": "A how-clause can express the change.",
        "seconds": 360,
        "prep": 0
      }
    ],
    "w-t1-features": [
      {
        "prompt": "Identify the two strongest features in this static table.",
        "example": "The north had the highest library visits in both categories; the south recorded the fewest adult visits and the fewest child visits.",
        "checklist": [
          "Compare equivalent units",
          "Identify both extremes",
          "Keep categories accurate"
        ],
        "hint": "Rank each column separately.",
        "table": {
          "caption": "Library visits (thousands)",
          "columns": [
            "District",
            "Adults",
            "Children"
          ],
          "rows": [
            [
              "North",
              "82",
              "41"
            ],
            [
              "Central",
              "61",
              "36"
            ],
            [
              "South",
              "34",
              "20"
            ]
          ]
        },
        "seconds": 360,
        "prep": 0
      },
      {
        "prompt": "Write two notes about the main changes shown.",
        "example": "Solar and wind output both expanded, with solar overtaking wind by 2025; coal declined substantially.",
        "checklist": [
          "Identify growing sources",
          "Identify coal decline",
          "Notice the crossing",
          "No invented causes"
        ],
        "hint": "Check which renewable source was larger at the start and end.",
        "table": {
          "caption": "Electricity production (GWh)",
          "columns": [
            "Source",
            "2015",
            "2025"
          ],
          "rows": [
            [
              "Coal",
              "80",
              "40"
            ],
            [
              "Wind",
              "20",
              "45"
            ],
            [
              "Solar",
              "10",
              "50"
            ]
          ]
        },
        "seconds": 360,
        "prep": 0
      }
    ],
    "w-t1-sentence": [
      {
        "prompt": "Write one sentence comparing household internet access in the two regions.",
        "example": "In 2025, the proportion of households with internet access in the north was 18 percentage points higher than in the south.",
        "checklist": [
          "Compare percentages correctly",
          "Distinguish percentage points from percent",
          "Name both regions"
        ],
        "hint": "Subtract 64 from 82.",
        "table": {
          "caption": "Households with internet access, 2025",
          "columns": [
            "Region",
            "Percentage"
          ],
          "rows": [
            [
              "North",
              "82%"
            ],
            [
              "South",
              "64%"
            ]
          ]
        },
        "seconds": 360,
        "prep": 0
      },
      {
        "prompt": "Write a sentence describing the predicted change.",
        "example": "Electricity consumption is forecast to increase from 120 GWh in 2025 to 150 GWh in 2035.",
        "checklist": [
          "Use forecast language",
          "Retain the units",
          "Include both years"
        ],
        "hint": "The future value is a prediction, not an observed result.",
        "table": {
          "caption": "Electricity consumption (GWh)",
          "columns": [
            "Year",
            "Value"
          ],
          "rows": [
            [
              "2025",
              "120"
            ],
            [
              "2035 (forecast)",
              "150"
            ]
          ]
        },
        "seconds": 360,
        "prep": 0
      }
    ],
    "w-t1-body": [
      {
        "prompt": "Write a detail paragraph comparing food and housing expenditure. Other spending is grouped separately.",
        "example": "Food accounted for a larger share of household spending than housing in both years, although its proportion declined from 35% to 30%. Housing expenditure rose from 25% to 29%, leaving only a one-percentage-point gap in 2025.",
        "checklist": [
          "Report both categories and their changes",
          "Use percentage points for the gap",
          "Compare rather than list"
        ],
        "hint": "Focus on the narrowing gap.",
        "table": {
          "caption": "Household spending (%)",
          "columns": [
            "Category",
            "2015",
            "2025"
          ],
          "rows": [
            [
              "Food",
              "35",
              "30"
            ],
            [
              "Housing",
              "25",
              "29"
            ],
            [
              "Other",
              "40",
              "41"
            ]
          ]
        },
        "seconds": 360,
        "prep": 0
      },
      {
        "prompt": "Describe the changes in the western area of a town: a former car park became a garden, a cafe was built next to the garden and the road remained unchanged.",
        "example": "In the western section, the former car park was converted into a public garden. A cafe was constructed adjacent to the new green space, while the road along the western boundary was retained.",
        "checklist": [
          "Identify the area",
          "Describe each stated change",
          "Use accurate passive and location phrases",
          "Do not invent details"
        ],
        "hint": "Organize the paragraph by location.",
        "seconds": 360,
        "prep": 0
      }
    ],
    "w-t2-outline": [
      {
        "prompt": "Many cities face increasing traffic congestion. What causes this problem, and what solutions can be introduced? Write an outline.",
        "example": "Cause: dependence on private cars, reinforced by unreliable public transport. Solution: frequent bus routes and integrated fares provide alternatives; parking charges discourage unnecessary car journeys.",
        "checklist": [
          "Address causes and solutions",
          "Connect solutions to causes",
          "Avoid unrelated environmental claims"
        ],
        "hint": "Pair each solution with a named cause.",
        "seconds": 360,
        "prep": 0
      },
      {
        "prompt": "Some believe children should learn practical skills at school; others prioritize academic subjects. Discuss both views and give your opinion. Plan the essay.",
        "example": "View 1: practical skills prepare pupils for daily responsibilities. View 2: academic subjects build transferable knowledge and reasoning. Position: a core academic curriculum should include practical projects rather than treat the two as mutually exclusive.",
        "checklist": [
          "Include both views",
          "State your own opinion",
          "Plan development for each view"
        ],
        "hint": "Do not turn discussion into a one-sided opinion essay.",
        "seconds": 360,
        "prep": 0
      }
    ],
    "w-t2-intro": [
      {
        "prompt": "Some people prefer living in cities, while others choose the countryside. Discuss both views and give your opinion.",
        "example": "Urban and rural living offer different benefits, with cities providing wider access to services and the countryside offering greater space and tranquillity. Although both choices have merit, I prefer urban living because reliable access to work and education matters most to me.",
        "checklist": [
          "Introduce both views",
          "Give a clear opinion",
          "Keep reasoning relevant"
        ],
        "hint": "Name the key contrast rather than saying both have advantages.",
        "seconds": 360,
        "prep": 0
      },
      {
        "prompt": "Many young people spend less time outdoors than in the past. Why is this happening, and is it a positive or negative development? Write an introduction.",
        "example": "Outdoor activities have become less common among young people, partly because digital entertainment and busy schedules compete for their time. I regard this trend as largely negative because it may limit opportunities for exercise and social interaction.",
        "checklist": [
          "Answer the cause question",
          "Evaluate the development",
          "Preserve the age group"
        ],
        "hint": "Answer both parts in the thesis.",
        "seconds": 360,
        "prep": 0
      }
    ],
    "w-t2-idea": [
      {
        "prompt": "Develop a paragraph arguing that excessive homework can reduce learning quality.",
        "example": "Excessive homework may undermine learning by leaving students too little time to rest and consolidate new material. A pupil who spends several hours completing repetitive exercises may arrive at school tired and struggle to concentrate. Shorter, purposeful tasks can therefore be more useful than large volumes of similar work.",
        "checklist": [
          "State a clear claim",
          "Explain rather than repeat",
          "Include a realistic example",
          "Connect to learning quality"
        ],
        "hint": "Use a mechanism linking workload to concentration.",
        "seconds": 360,
        "prep": 0
      },
      {
        "prompt": "Develop a paragraph about a potential drawback of remote work.",
        "example": "Remote working can make informal collaboration more difficult. In an office, colleagues can often resolve minor uncertainties through quick conversations, whereas remote employees may need to arrange a call or wait for a reply. Teams that depend on frequent coordination may therefore benefit from scheduled shared working hours.",
        "checklist": [
          "Identify one drawback",
          "Explain the contrast",
          "Use a specific work situation",
          "Avoid claiming remote work is always harmful"
        ],
        "hint": "Compare how communication happens in two settings.",
        "seconds": 360,
        "prep": 0
      }
    ],
    "w-t2-conclusion": [
      {
        "prompt": "Your essay discusses online education: flexibility is useful, but face-to-face instruction provides interaction. Your position supports blended learning. Write the conclusion.",
        "example": "Overall, online learning can widen access through flexibility, while classroom instruction offers valuable opportunities for interaction. A blended approach is therefore preferable because it combines the benefits of both formats.",
        "checklist": [
          "Recognize both views",
          "Maintain blended-learning position",
          "Avoid adding a new topic"
        ],
        "hint": "Summarize the relationship between the two views.",
        "seconds": 360,
        "prep": 0
      },
      {
        "prompt": "Your essay explains that food waste is caused by poor planning and confusing labels, and proposes clearer labels and better meal planning. Write the conclusion.",
        "example": "In conclusion, food waste is partly driven by inadequate meal planning and misunderstandings about product dates. Clearer labelling and more deliberate purchasing habits can help households address these causes.",
        "checklist": [
          "Summarize causes and solutions",
          "Keep solutions linked to causes",
          "No new proposal"
        ],
        "hint": "Answer both parts directly.",
        "seconds": 360,
        "prep": 0
      }
    ],
    "s-part1": [
      {
        "prompt": "What do you usually do at weekends?",
        "example": "I usually spend Saturday catching up on errands, but I try to keep Sunday free. I often go for a walk with a friend because it helps me relax before the new week.",
        "checklist": [
          "Answer directly",
          "Add a reason",
          "Give a specific detail"
        ],
        "hint": "Answer naturally rather than reciting a long speech.",
        "seconds": 30,
        "prep": 0,
        "speak": true
      },
      {
        "prompt": "Do you enjoy using public transport?",
        "example": "Most of the time, yes. I can read or listen to music on the bus instead of concentrating on traffic, although crowded buses can be uncomfortable.",
        "checklist": [
          "State your preference",
          "Explain it",
          "Use one relevant qualification"
        ],
        "hint": "A short contrast can make an answer more natural.",
        "seconds": 30,
        "prep": 0,
        "speak": true
      }
    ],
    "s-part2": [
      {
        "prompt": "Describe a useful skill you learned. You should say what it is, when you learned it, how you learned it and why it is useful.",
        "example": "One skill I learned recently is preparing simple meals. I started when I needed to manage my own schedule. At first, I followed basic recipes, but gradually I learned to adjust ingredients and timings. It is useful because I can save money and plan healthier meals.",
        "checklist": [
          "Cover all four cue points",
          "Organize events in time",
          "Develop why it matters",
          "Speak in connected sentences"
        ],
        "hint": "Prepare four keywords, not a memorized script.",
        "seconds": 120,
        "prep": 60,
        "speak": true
      },
      {
        "prompt": "Describe a place you enjoy visiting. Say where it is, when you go, what you do there and why you like it.",
        "example": "I enjoy visiting a small park near my home. I usually go there in the early evening after work. I walk around the paths and sometimes meet friends. I like it because the open space gives me a break from screens and traffic.",
        "checklist": [
          "Cover cue points",
          "Add sensory or personal detail",
          "Explain the preference"
        ],
        "hint": "Choose a real place and build a short story.",
        "seconds": 120,
        "prep": 60,
        "speak": true
      }
    ],
    "s-part3": [
      {
        "prompt": "Why do some people prefer public transport to private cars?",
        "example": "Cost is one reason, especially in cities where parking is expensive. Public transport also allows people to use travel time for reading or work. However, its appeal depends on whether the network is frequent and reliable.",
        "checklist": [
          "Give a reason",
          "Develop with an example or qualification",
          "Use appropriate abstract language"
        ],
        "hint": "Consider cost, access and convenience.",
        "seconds": 55,
        "prep": 0,
        "speak": true
      },
      {
        "prompt": "How might technology change the way people learn in the future?",
        "example": "Technology could make learning more flexible by allowing students to revisit explanations at their own pace. However, access to equipment and reliable internet may remain unequal. Teachers will still be important for guidance and interaction.",
        "checklist": [
          "Give a reasoned prediction",
          "Discuss an implication",
          "Qualify certainty"
        ],
        "hint": "Use could or might instead of unsupported certainty.",
        "seconds": 55,
        "prep": 0,
        "speak": true
      }
    ],
    "s-fluency": [
      {
        "prompt": "Explain a small change that made your daily routine easier.",
        "example": "I started planning my tasks the evening before. At first, I only listed urgent things, but soon I added time estimates. That helped me avoid rushing in the morning and made my day feel more manageable.",
        "checklist": [
          "Keep ideas connected",
          "Use natural pauses",
          "Avoid excessive fillers"
        ],
        "hint": "Use a before-and-after structure.",
        "seconds": 45,
        "prep": 0,
        "speak": true
      },
      {
        "prompt": "Talk about something you do to relax.",
        "example": "I usually take a short walk after studying. It helps me clear my mind, especially if I have been sitting for several hours. I sometimes listen to music, but I also enjoy walking without my phone.",
        "checklist": [
          "Stay on one topic",
          "Explain why",
          "Avoid memorized linking phrases"
        ],
        "hint": "Speak in short connected thought groups.",
        "seconds": 45,
        "prep": 0,
        "speak": true
      }
    ],
    "s-pronounce": [
      {
        "prompt": "Repeat aloud: Regular practice helps students develop confidence over time.",
        "example": "Regular practice helps students develop confidence over time.",
        "checklist": [
          "Make key words clear",
          "Keep final consonants intelligible",
          "Compare recording with model"
        ],
        "hint": "Listen first; focus on stress, not copying an accent.",
        "seconds": 30,
        "prep": 0,
        "speak": true
      },
      {
        "prompt": "Repeat aloud: Although the journey was long, the experience was worthwhile.",
        "example": "Although the journey was long, the experience was worthwhile.",
        "checklist": [
          "Pause naturally at the clause boundary",
          "Stress journey, long, experience and worthwhile",
          "Keep speech intelligible"
        ],
        "hint": "Say the two thought groups separately before joining them.",
        "seconds": 30,
        "prep": 0,
        "speak": true
      }
    ],
    "s-lexical": [
      {
        "prompt": "Describe a person who supported you during a difficult period.",
        "example": "A close friend encouraged me when I was struggling with a project. Rather than solving the problem for me, she helped me break it into manageable steps.",
        "checklist": [
          "Use precise descriptive vocabulary",
          "Explain words in context",
          "Avoid forced idioms"
        ],
        "hint": "Choose natural collocations rather than rare synonyms.",
        "seconds": 45,
        "prep": 0,
        "speak": true
      },
      {
        "prompt": "Describe a useful piece of technology.",
        "example": "My phone is particularly useful for managing appointments. Its reminders help me keep track of deadlines, and navigation apps make unfamiliar journeys easier.",
        "checklist": [
          "Use topic-specific words",
          "Avoid repeating useful too often",
          "Keep examples natural"
        ],
        "hint": "Describe functions rather than listing adjectives.",
        "seconds": 45,
        "prep": 0,
        "speak": true
      }
    ],
    "s-range": [
      {
        "prompt": "Describe a change in your study habits over time.",
        "example": "I used to study late at night, but I have recently switched to shorter morning sessions. Although it took time to adjust, I find that I can concentrate better now.",
        "checklist": [
          "Use past and present accurately",
          "Use a natural subordinate clause",
          "Maintain agreement"
        ],
        "hint": "Use used to, present perfect and although where appropriate.",
        "seconds": 45,
        "prep": 0,
        "speak": true
      },
      {
        "prompt": "If you could improve one public service in your area, what would it be?",
        "example": "If I could improve one service, I would make local bus routes more frequent. People who rely on buses would have more flexibility, particularly during the evening.",
        "checklist": [
          "Use an accurate conditional",
          "Develop with a relative clause",
          "Avoid unnecessary complex structures"
        ],
        "hint": "Use if + past and would + base.",
        "seconds": 45,
        "prep": 0,
        "speak": true
      }
    ]
  },
  "groups": {
    "Writing": [
      [
        "Task 1 foundations",
        [
          "w-t1-paraphrase",
          "w-t1-features",
          "w-overview",
          "w-t1-sentence",
          "w-detail",
          "w-t1-body"
        ]
      ],
      [
        "Task 1 chart types",
        [
          "w-line",
          "w-bar",
          "w-pie",
          "w-table",
          "w-map",
          "w-process",
          "w-mixed"
        ]
      ],
      [
        "Task 2 essay foundations",
        [
          "w-t2-outline",
          "w-t2-intro",
          "w-t2-idea",
          "w-coherence",
          "w-t2-conclusion",
          "w-edit"
        ]
      ],
      [
        "Task 2 question types",
        [
          "w-opinion",
          "w-discuss",
          "w-advantages",
          "w-problem",
          "w-two",
          "w-positive"
        ]
      ]
    ],
    "Speaking": [
      [
        "Interview by part",
        [
          "s-part1",
          "s-part2",
          "s-part3"
        ]
      ],
      [
        "Answer quality",
        [
          "s-fluency",
          "s-pronounce",
          "s-lexical",
          "s-range"
        ]
      ]
    ],
    "Listening": [
      [
        "Practise by part",
        [
          "l-form",
          "l-map",
          "l-discussion",
          "l-lecture"
        ]
      ],
      [
        "Question techniques",
        [
          "l-spelling",
          "l-matching",
          "l-table",
          "l-flow",
          "l-sentence",
          "l-multiple"
        ]
      ]
    ],
    "Reading": [
      [
        "Core question types",
        [
          "r-tfng",
          "r-ynng",
          "r-headings",
          "r-information",
          "r-features",
          "r-endings",
          "r-mcq"
        ]
      ],
      [
        "Completion and reading strategies",
        [
          "r-sentence",
          "r-summary",
          "r-diagram",
          "r-short",
          "r-scan"
        ]
      ]
    ],
    "Grammar": [
      [
        "Sentence foundations",
        [
          "g-sentences",
          "g-agree",
          "g-tense",
          "g-articles",
          "g-nouns",
          "g-nounforms",
          "g-verbforms",
          "g-prepositions",
          "g-passive"
        ]
      ],
      [
        "Accuracy and range",
        [
          "g-compare",
          "g-clauses",
          "g-condition",
          "g-punctuation",
          "g-parallel",
          "g-reference"
        ]
      ]
    ],
    "Vocabulary": [
      [
        "Academic language",
        [
          "v-trends",
          "v-paraphrase",
          "v-collocation",
          "v-linking",
          "v-word-learning",
          "v-research"
        ]
      ],
      [
        "Topic vocabulary",
        [
          "v-education",
          "v-environment",
          "v-technology",
          "v-health",
          "v-cities",
          "v-people",
          "v-shopping",
          "v-culture"
        ]
      ]
    ]
  }
}''')
NEW_MODULES = DATA["modules"]
VARIATIONS = DATA["variations"]
TRACKS = DATA["groups"]
