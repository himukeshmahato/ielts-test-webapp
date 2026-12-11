"""Question bank: mock tests and extra practice prompts.

All prompts here are written for this app in IELTS style. They are not
copied from Cambridge books or any official test paper, so practising
with them does not spoil real past papers.

Each mock has a Task 1 and a Task 2. Diagram data is plain dicts that
diagrams.render_diagram() turns into SVG figures.
"""

TASK1_TIME = "You should spend about 20 minutes on this task."
TASK2_TIME = "You should spend about 40 minutes on this task."
TASK1_WORDS = "Write at least 150 words."
TASK2_WORDS = "Write at least 250 words."


MOCKS = [
    {
        "id": 1,
        "title": "Mock Test 1",
        "test_type": "academic",
        "task1": {
            "title": "Internet use in three countries",
            "prompt": (
                f"{TASK1_TIME}\n\n"
                "The line graph below shows the percentage of people using "
                "the internet in three countries between 2000 and 2020.\n\n"
                "Summarise the information by selecting and reporting the "
                "main features, and make comparisons where relevant.\n\n"
                f"{TASK1_WORDS}"
            ),
            "diagram": {
                "kind": "line",
                "title": "Internet users (% of population), 2000-2020",
                "x_labels": ["2000", "2005", "2010", "2015", "2020"],
                "y_label": "Percentage of population",
                "series": [
                    {"name": "Country A", "values": [18, 38, 57, 74, 86]},
                    {"name": "Country B", "values": [6, 17, 34, 52, 68]},
                    {"name": "Country C", "values": [42, 55, 66, 75, 81]},
                ],
            },
        },
        "task2": {
            "title": "Technology in the classroom",
            "prompt": (
                f"{TASK2_TIME}\n\n"
                "Some people believe that children should be taught to use "
                "computers and the internet from a very young age, while "
                "others think this harms their development.\n\n"
                "Discuss both views and give your own opinion.\n\n"
                f"{TASK2_WORDS}"
            ),
            "diagram": None,
        },
    },
    {
        "id": 2,
        "title": "Mock Test 2",
        "test_type": "academic",
        "task1": {
            "title": "How people travel to work",
            "prompt": (
                f"{TASK1_TIME}\n\n"
                "The bar chart below shows how people in a city travelled "
                "to work in 1990 and 2020.\n\n"
                "Summarise the information by selecting and reporting the "
                "main features, and make comparisons where relevant.\n\n"
                f"{TASK1_WORDS}"
            ),
            "diagram": {
                "kind": "bar",
                "title": "Main transport to work (% of workers)",
                "categories": ["Car", "Bus", "Train", "Bicycle", "Walking"],
                "y_label": "Percentage of workers",
                "series": [
                    {"name": "1990", "values": [46, 28, 12, 6, 8]},
                    {"name": "2020", "values": [58, 16, 14, 9, 3]},
                ],
            },
        },
        "task2": {
            "title": "Protecting the environment",
            "prompt": (
                f"{TASK2_TIME}\n\n"
                "Many people say that protecting the environment is the "
                "responsibility of governments, not individuals.\n\n"
                "To what extent do you agree or disagree?\n\n"
                f"{TASK2_WORDS}"
            ),
            "diagram": None,
        },
    },
    {
        "id": 3,
        "title": "Mock Test 3",
        "test_type": "academic",
        "task1": {
            "title": "Electricity sources",
            "prompt": (
                f"{TASK1_TIME}\n\n"
                "The pie charts below show where a country's electricity "
                "came from in 1995 and 2025.\n\n"
                "Summarise the information by selecting and reporting the "
                "main features, and make comparisons where relevant.\n\n"
                f"{TASK1_WORDS}"
            ),
            "diagram": {
                "kind": "pie",
                "title": "Sources of electricity",
                "pies": [
                    {
                        "label": "1995",
                        "slices": [
                            {"name": "Coal", "value": 52},
                            {"name": "Gas", "value": 18},
                            {"name": "Hydro", "value": 20},
                            {"name": "Nuclear", "value": 8},
                            {"name": "Solar & wind", "value": 2},
                        ],
                    },
                    {
                        "label": "2025",
                        "slices": [
                            {"name": "Coal", "value": 16},
                            {"name": "Gas", "value": 24},
                            {"name": "Hydro", "value": 22},
                            {"name": "Nuclear", "value": 10},
                            {"name": "Solar & wind", "value": 28},
                        ],
                    },
                ],
            },
        },
        "task2": {
            "title": "Working from home",
            "prompt": (
                f"{TASK2_TIME}\n\n"
                "More and more people are working from home instead of "
                "going to an office.\n\n"
                "What are the advantages and disadvantages of this trend?\n\n"
                f"{TASK2_WORDS}"
            ),
            "diagram": None,
        },
    },
    {
        "id": 4,
        "title": "Mock Test 4",
        "test_type": "academic",
        "task1": {
            "title": "University students by faculty",
            "prompt": (
                f"{TASK1_TIME}\n\n"
                "The table below shows the number of students at one "
                "university in four faculties in 2010 and 2024, divided "
                "by gender.\n\n"
                "Summarise the information by selecting and reporting the "
                "main features, and make comparisons where relevant.\n\n"
                f"{TASK1_WORDS}"
            ),
            "diagram": {
                "kind": "table",
                "title": "Students by faculty and gender",
                "headers": ["Faculty", "Men 2010", "Women 2010", "Men 2024", "Women 2024"],
                "rows": [
                    ["Engineering", "4,200", "1,100", "4,600", "2,300"],
                    ["Medicine", "1,800", "2,400", "2,100", "3,200"],
                    ["Business", "2,600", "2,200", "2,900", "3,100"],
                    ["Arts", "1,200", "2,800", "900", "2,500"],
                ],
            },
        },
        "task2": {
            "title": "Free university education",
            "prompt": (
                f"{TASK2_TIME}\n\n"
                "Some people think university education should be free for "
                "all students. Others believe students should pay for "
                "their own studies.\n\n"
                "Discuss both views and give your own opinion.\n\n"
                f"{TASK2_WORDS}"
            ),
            "diagram": None,
        },
    },
    {
        "id": 5,
        "title": "Mock Test 5",
        "test_type": "academic",
        "task1": {
            "title": "How paper is recycled",
            "prompt": (
                f"{TASK1_TIME}\n\n"
                "The diagram below shows the process of recycling used "
                "paper into new paper products.\n\n"
                "Summarise the information by selecting and reporting the "
                "main features.\n\n"
                f"{TASK1_WORDS}"
            ),
            "diagram": {
                "kind": "process",
                "title": "The paper recycling process",
                "steps": [
                    "Used paper collected from homes and offices",
                    "Paper sorted and cleaned",
                    "Paper mixed with water to make pulp",
                    "Ink and dirt removed from pulp",
                    "Pulp rolled into thin sheets",
                    "Sheets dried and cut to size",
                    "New paper products packaged",
                ],
            },
        },
        "task2": {
            "title": "Global brands and local culture",
            "prompt": (
                f"{TASK2_TIME}\n\n"
                "International brands and fast food chains are now found "
                "in almost every country in the world.\n\n"
                "Is this a positive or negative development?\n\n"
                f"{TASK2_WORDS}"
            ),
            "diagram": None,
        },
    },
    {
        "id": 6,
        "title": "Mock Test 6",
        "test_type": "academic",
        "task1": {
            "title": "Changes to a town centre",
            "prompt": (
                f"{TASK1_TIME}\n\n"
                "The maps below show a town centre in 1995 and the same "
                "town centre today.\n\n"
                "Summarise the information by selecting and reporting the "
                "main features, and make comparisons where relevant.\n\n"
                f"{TASK1_WORDS}"
            ),
            "diagram": {
                "kind": "maps",
                "title": "Town centre, 1995 and today",
                "panels": [
                    {
                        "label": "1995",
                        "items": [
                            {"shape": "river", "points": [(0, 82), (35, 78), (70, 84), (100, 80)],
                             "label": "River"},
                            {"shape": "road", "points": [(0, 45), (100, 45)],
                             "label": "Main Road"},
                            {"shape": "road", "points": [(50, 0), (50, 100)]},
                            {"shape": "rect", "x": 6, "y": 8, "w": 34, "h": 26,
                             "label": "Farmland", "fill": "#fef9c3"},
                            {"shape": "rect", "x": 58, "y": 8, "w": 34, "h": 26,
                             "label": "Houses", "fill": "#fee2e2"},
                            {"shape": "rect", "x": 6, "y": 54, "w": 34, "h": 18,
                             "label": "Small shops", "fill": "#dbeafe"},
                            {"shape": "circle", "cx": 74, "cy": 62, "r": 13,
                             "label": "Park", "fill": "#bbf7d0"},
                        ],
                    },
                    {
                        "label": "Today",
                        "items": [
                            {"shape": "river", "points": [(0, 82), (35, 78), (70, 84), (100, 80)],
                             "label": "River"},
                            {"shape": "road", "points": [(0, 45), (100, 45)],
                             "label": "Main Road"},
                            {"shape": "road", "points": [(50, 0), (50, 100)]},
                            {"shape": "rect", "x": 6, "y": 8, "w": 34, "h": 26,
                             "label": "Shopping mall", "fill": "#dbeafe"},
                            {"shape": "rect", "x": 58, "y": 8, "w": 34, "h": 26,
                             "label": "Apartments", "fill": "#fee2e2"},
                            {"shape": "rect", "x": 6, "y": 54, "w": 34, "h": 18,
                             "label": "Car park", "fill": "#e5e7eb"},
                            {"shape": "rect", "x": 58, "y": 54, "w": 34, "h": 18,
                             "label": "Cinema", "fill": "#ede9fe"},
                        ],
                    },
                ],
            },
        },
        "task2": {
            "title": "City life vs countryside life",
            "prompt": (
                f"{TASK2_TIME}\n\n"
                "In many countries, young people are leaving villages to "
                "live in big cities.\n\n"
                "What problems does this cause, and what solutions can "
                "you suggest?\n\n"
                f"{TASK2_WORDS}"
            ),
            "diagram": None,
        },
    },
    {
        "id": 7,
        "title": "Mock Test 7 (General Training)",
        "test_type": "general",
        "task1": {
            "title": "Letter to your landlord",
            "prompt": (
                f"{TASK1_TIME}\n\n"
                "You rent a flat. For the past two weeks, the heating has "
                "not worked properly and water is leaking from the "
                "bathroom ceiling. Your landlord has not replied to your "
                "phone calls.\n\n"
                "Write a letter to your landlord. In your letter:\n"
                "- explain the problems in the flat\n"
                "- say how these problems are affecting you\n"
                "- ask what action will be taken and when\n\n"
                "Write at least 150 words. You do NOT need to write any "
                "addresses.\n\n"
                "Begin your letter as follows:\nDear Mr Sharma,"
            ),
            "diagram": None,
        },
        "task2": {
            "title": "Money and happiness",
            "prompt": (
                f"{TASK2_TIME}\n\n"
                "Some people believe that having a lot of money is the "
                "most important thing for a happy life. Others say that "
                "health and family matter more.\n\n"
                "Discuss both views and give your own opinion.\n\n"
                f"{TASK2_WORDS}"
            ),
            "diagram": None,
        },
    },
    {
        "id": 8,
        "title": "Mock Test 8 (General Training)",
        "test_type": "general",
        "task1": {
            "title": "Thank-you letter to a teacher",
            "prompt": (
                f"{TASK1_TIME}\n\n"
                "A teacher at your old school helped you a lot when you "
                "were preparing for an important exam, and you have now "
                "passed it.\n\n"
                "Write a letter to this teacher. In your letter:\n"
                "- thank the teacher for the help\n"
                "- tell the teacher your exam result\n"
                "- explain how the result will help your future plans\n\n"
                "Write at least 150 words. You do NOT need to write any "
                "addresses.\n\n"
                "Begin your letter as follows:\nDear Ms Gurung,"
            ),
            "diagram": None,
        },
        "task2": {
            "title": "Social media and friendships",
            "prompt": (
                f"{TASK2_TIME}\n\n"
                "Social media has made it easier to stay in contact with "
                "friends, but some people say friendships are becoming "
                "less real.\n\n"
                "To what extent do you agree or disagree?\n\n"
                f"{TASK2_WORDS}"
            ),
            "diagram": None,
        },
    },
]


# Extra Task 2 essays for single-task practice, on top of the mock ones.
EXTRA_TASK2 = [
    {
        "title": "Advertising to children",
        "prompt": (
            "Some people think advertising aimed at children should be "
            "banned because children cannot understand its purpose.\n\n"
            "To what extent do you agree or disagree?"
        ),
    },
    {
        "title": "Public transport should be free",
        "prompt": (
            "Some cities are making public transport completely free "
            "for everyone.\n\n"
            "What are the advantages and disadvantages of this policy?"
        ),
    },
    {
        "title": "Learning a foreign language",
        "prompt": (
            "Many people today learn English because it is useful for "
            "work, but fewer people learn other foreign languages.\n\n"
            "Why is this happening, and is it a positive or negative "
            "development?"
        ),
    },
    {
        "title": "Older workers vs younger workers",
        "prompt": (
            "Some companies prefer to employ younger workers, while "
            "others value the experience of older employees.\n\n"
            "Discuss both views and give your own opinion."
        ),
    },
    {
        "title": "Space exploration spending",
        "prompt": (
            "Governments spend large amounts of money on space "
            "exploration while many people on Earth still live in "
            "poverty.\n\n"
            "Is space exploration a waste of money?"
        ),
    },
    {
        "title": "Reading books vs watching videos",
        "prompt": (
            "Young people today spend more time watching videos than "
            "reading books.\n\n"
            "What are the reasons for this, and what effects might it "
            "have on their education?"
        ),
    },
]


def get_mock(mock_id):
    for mock in MOCKS:
        if mock["id"] == mock_id:
            return mock
    return None


def practice_questions():
    """Flat list of single-task questions for practice mode.

    Reuses the mock questions (so the diagrams get more use) and adds
    the extra Task 2 essays at the end.
    """
    questions = []
    for mock in MOCKS:
        for number in (1, 2):
            task = mock[f"task{number}"]
            questions.append({
                "id": f"mock{mock['id']}-task{number}",
                "test_type": mock["test_type"],
                "task_number": number,
                "title": task["title"],
                "prompt": task["prompt"],
                "diagram": task["diagram"],
                "source": mock["title"],
            })
    for i, extra in enumerate(EXTRA_TASK2, start=1):
        questions.append({
            "id": f"extra-task2-{i}",
            "test_type": "academic",
            "task_number": 2,
            "title": extra["title"],
            "prompt": f"{TASK2_TIME}\n\n{extra['prompt']}\n\n{TASK2_WORDS}",
            "diagram": None,
            "source": "Extra practice",
        })
    return questions


def get_practice_question(question_id):
    for question in practice_questions():
        if question["id"] == question_id:
            return question
    return None
