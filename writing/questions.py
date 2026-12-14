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
    {
        "id": 9,
        "title": "Mock Test 9",
        "test_type": "academic",
        "task1": {
            "title": "Daily screen time by age group",
            "prompt": (
                f"{TASK1_TIME}\n\n"
                "The line graph below shows the average number of hours "
                "per day that people in three age groups spent looking "
                "at screens between 2010 and 2025.\n\n"
                "Summarise the information by selecting and reporting the "
                "main features, and make comparisons where relevant.\n\n"
                f"{TASK1_WORDS}"
            ),
            "diagram": {
                "kind": "line",
                "title": "Average daily screen time (hours), 2010-2025",
                "x_labels": ["2010", "2015", "2020", "2025"],
                "y_label": "Hours per day",
                "series": [
                    {"name": "Ages 16-24", "values": [4.5, 6.0, 7.5, 8.0]},
                    {"name": "Ages 25-44", "values": [3.5, 4.5, 5.5, 6.0]},
                    {"name": "Ages 45+", "values": [2.0, 2.5, 3.5, 4.5]},
                ],
            },
        },
        "task2": {
            "title": "Limiting children's screen time",
            "prompt": (
                f"{TASK2_TIME}\n\n"
                "Parents should strictly limit the amount of time their "
                "children spend using phones, tablets and computers.\n\n"
                "To what extent do you agree or disagree?\n\n"
                f"{TASK2_WORDS}"
            ),
            "diagram": None,
        },
    },
    {
        "id": 10,
        "title": "Mock Test 10",
        "test_type": "academic",
        "task1": {
            "title": "Household appliances",
            "prompt": (
                f"{TASK1_TIME}\n\n"
                "The bar chart below shows the percentage of households "
                "in one country that owned five electrical appliances in "
                "2000 and 2024.\n\n"
                "Summarise the information by selecting and reporting the "
                "main features, and make comparisons where relevant.\n\n"
                f"{TASK1_WORDS}"
            ),
            "diagram": {
                "kind": "bar",
                "title": "Households owning each appliance (%)",
                "categories": ["Washing machine", "Dishwasher",
                               "Air conditioner", "Computer", "Microwave"],
                "y_label": "Percentage of households",
                "series": [
                    {"name": "2000", "values": [72, 18, 9, 35, 48]},
                    {"name": "2024", "values": [91, 46, 38, 88, 79]},
                ],
            },
        },
        "task2": {
            "title": "Taking a gap year",
            "prompt": (
                f"{TASK2_TIME}\n\n"
                "Many students take a year off between finishing school "
                "and starting university in order to travel or work.\n\n"
                "What are the advantages and disadvantages of this?\n\n"
                f"{TASK2_WORDS}"
            ),
            "diagram": None,
        },
    },
    {
        "id": 11,
        "title": "Mock Test 11",
        "test_type": "academic",
        "task1": {
            "title": "Household spending",
            "prompt": (
                f"{TASK1_TIME}\n\n"
                "The pie charts below show how an average household in "
                "one country spent its money in 2005 and 2025.\n\n"
                "Summarise the information by selecting and reporting the "
                "main features, and make comparisons where relevant.\n\n"
                f"{TASK1_WORDS}"
            ),
            "diagram": {
                "kind": "pie",
                "title": "Household spending by category",
                "pies": [
                    {
                        "label": "2005",
                        "slices": [
                            {"name": "Housing", "value": 28},
                            {"name": "Food", "value": 24},
                            {"name": "Transport", "value": 16},
                            {"name": "Leisure", "value": 12},
                            {"name": "Clothing", "value": 10},
                            {"name": "Other", "value": 10},
                        ],
                    },
                    {
                        "label": "2025",
                        "slices": [
                            {"name": "Housing", "value": 36},
                            {"name": "Food", "value": 19},
                            {"name": "Transport", "value": 13},
                            {"name": "Leisure", "value": 15},
                            {"name": "Clothing", "value": 7},
                            {"name": "Other", "value": 10},
                        ],
                    },
                ],
            },
        },
        "task2": {
            "title": "Should zoos be closed?",
            "prompt": (
                f"{TASK2_TIME}\n\n"
                "Some people believe that zoos should be closed because "
                "it is cruel to keep animals in captivity. Others argue "
                "that zoos help to protect endangered species.\n\n"
                "Discuss both views and give your own opinion.\n\n"
                f"{TASK2_WORDS}"
            ),
            "diagram": None,
        },
    },
    {
        "id": 12,
        "title": "Mock Test 12",
        "test_type": "academic",
        "task1": {
            "title": "Leisure activities by age",
            "prompt": (
                f"{TASK1_TIME}\n\n"
                "The table below shows the percentage of people in four "
                "age groups who took part in three leisure activities at "
                "least once a month in 2024.\n\n"
                "Summarise the information by selecting and reporting the "
                "main features, and make comparisons where relevant.\n\n"
                f"{TASK1_WORDS}"
            ),
            "diagram": {
                "kind": "table",
                "title": "Monthly participation in leisure activities (%)",
                "headers": ["Age group", "Cinema", "Live sport", "Museum"],
                "rows": [
                    ["16-24", "68", "45", "22"],
                    ["25-44", "54", "38", "31"],
                    ["45-64", "39", "29", "42"],
                    ["65+", "24", "15", "48"],
                ],
            },
        },
        "task2": {
            "title": "AI in education",
            "prompt": (
                f"{TASK2_TIME}\n\n"
                "Some people predict that artificial intelligence will "
                "soon replace human teachers in schools and "
                "universities.\n\n"
                "To what extent do you agree or disagree?\n\n"
                f"{TASK2_WORDS}"
            ),
            "diagram": None,
        },
    },
    {
        "id": 13,
        "title": "Mock Test 13",
        "test_type": "academic",
        "task1": {
            "title": "How chocolate is made",
            "prompt": (
                f"{TASK1_TIME}\n\n"
                "The diagram below shows how chocolate is produced from "
                "cocoa beans.\n\n"
                "Summarise the information by selecting and reporting the "
                "main features.\n\n"
                f"{TASK1_WORDS}"
            ),
            "diagram": {
                "kind": "process",
                "title": "Chocolate production",
                "steps": [
                    "Ripe cocoa pods harvested from trees",
                    "Beans removed and fermented for several days",
                    "Beans dried in the sun",
                    "Beans roasted and shells removed",
                    "Cocoa nibs ground into a thick paste",
                    "Sugar and milk added and mixture refined",
                    "Chocolate poured into moulds and cooled",
                    "Bars wrapped and sent to shops",
                ],
            },
        },
        "task2": {
            "title": "Taxing unhealthy food",
            "prompt": (
                f"{TASK2_TIME}\n\n"
                "Governments should put a high tax on unhealthy food "
                "and sugary drinks in order to improve public "
                "health.\n\n"
                "To what extent do you agree or disagree?\n\n"
                f"{TASK2_WORDS}"
            ),
            "diagram": None,
        },
    },
    {
        "id": 14,
        "title": "Mock Test 14",
        "test_type": "academic",
        "task1": {
            "title": "Changes to a village",
            "prompt": (
                f"{TASK1_TIME}\n\n"
                "The maps below show a village in 1980 and the same "
                "village today.\n\n"
                "Summarise the information by selecting and reporting the "
                "main features, and make comparisons where relevant.\n\n"
                f"{TASK1_WORDS}"
            ),
            "diagram": {
                "kind": "maps",
                "title": "A village, 1980 and today",
                "panels": [
                    {
                        "label": "1980",
                        "items": [
                            {"shape": "river", "points": [(0, 15), (40, 20), (75, 12), (100, 18)],
                             "label": "River"},
                            {"shape": "road", "points": [(0, 55), (100, 55)],
                             "label": "Village Road"},
                            {"shape": "rect", "x": 6, "y": 28, "w": 36, "h": 20,
                             "label": "Fields", "fill": "#fef9c3"},
                            {"shape": "rect", "x": 58, "y": 28, "w": 36, "h": 20,
                             "label": "Houses", "fill": "#fee2e2"},
                            {"shape": "rect", "x": 6, "y": 64, "w": 36, "h": 20,
                             "label": "Village shop", "fill": "#dbeafe"},
                            {"shape": "circle", "cx": 76, "cy": 74, "r": 12,
                             "label": "Woodland", "fill": "#bbf7d0"},
                        ],
                    },
                    {
                        "label": "Today",
                        "items": [
                            {"shape": "river", "points": [(0, 15), (40, 20), (75, 12), (100, 18)],
                             "label": "River"},
                            {"shape": "road", "points": [(0, 55), (100, 55)],
                             "label": "Village Road"},
                            {"shape": "road", "points": [(50, 55), (50, 100)]},
                            {"shape": "rect", "x": 6, "y": 28, "w": 36, "h": 20,
                             "label": "New houses", "fill": "#fee2e2"},
                            {"shape": "rect", "x": 58, "y": 28, "w": 36, "h": 20,
                             "label": "Houses", "fill": "#fee2e2"},
                            {"shape": "rect", "x": 6, "y": 64, "w": 36, "h": 20,
                             "label": "Supermarket", "fill": "#dbeafe"},
                            {"shape": "rect", "x": 58, "y": 64, "w": 36, "h": 20,
                             "label": "Sports centre", "fill": "#ede9fe"},
                        ],
                    },
                ],
            },
        },
        "task2": {
            "title": "Tourism and local culture",
            "prompt": (
                f"{TASK2_TIME}\n\n"
                "International tourism brings money to a country, but it "
                "can also damage local culture and traditions.\n\n"
                "Is the development of tourism a positive or negative "
                "trend overall?\n\n"
                f"{TASK2_WORDS}"
            ),
            "diagram": None,
        },
    },
    {
        "id": 15,
        "title": "Mock Test 15",
        "test_type": "academic",
        "task1": {
            "title": "Unemployment in three countries",
            "prompt": (
                f"{TASK1_TIME}\n\n"
                "The line graph below shows unemployment rates in three "
                "countries between 2008 and 2024.\n\n"
                "Summarise the information by selecting and reporting the "
                "main features, and make comparisons where relevant.\n\n"
                f"{TASK1_WORDS}"
            ),
            "diagram": {
                "kind": "line",
                "title": "Unemployment rate (%), 2008-2024",
                "x_labels": ["2008", "2012", "2016", "2020", "2024"],
                "y_label": "Percentage of workforce",
                "series": [
                    {"name": "Country A", "values": [5, 9, 7, 11, 6]},
                    {"name": "Country B", "values": [8, 12, 10, 13, 9]},
                    {"name": "Country C", "values": [4, 5, 4, 7, 5]},
                ],
            },
        },
        "task2": {
            "title": "Supporting unemployed people",
            "prompt": (
                f"{TASK2_TIME}\n\n"
                "Some people think the government should give money to "
                "unemployed people. Others believe unemployed people "
                "should find work without government help.\n\n"
                "Discuss both views and give your own opinion.\n\n"
                f"{TASK2_WORDS}"
            ),
            "diagram": None,
        },
    },
    {
        "id": 16,
        "title": "Mock Test 16",
        "test_type": "academic",
        "task1": {
            "title": "Sports participation",
            "prompt": (
                f"{TASK1_TIME}\n\n"
                "The bar chart below shows the percentage of men and "
                "women in one country who regularly played five sports "
                "in 2024.\n\n"
                "Summarise the information by selecting and reporting the "
                "main features, and make comparisons where relevant.\n\n"
                f"{TASK1_WORDS}"
            ),
            "diagram": {
                "kind": "bar",
                "title": "Regular sports participation in 2024 (%)",
                "categories": ["Football", "Running", "Swimming",
                               "Tennis", "Cycling"],
                "y_label": "Percentage of adults",
                "series": [
                    {"name": "Men", "values": [34, 28, 21, 14, 26]},
                    {"name": "Women", "values": [12, 31, 27, 16, 19]},
                ],
            },
        },
        "task2": {
            "title": "Athletes' salaries",
            "prompt": (
                f"{TASK2_TIME}\n\n"
                "Professional sports stars are paid far too much money "
                "compared with people in important jobs such as doctors "
                "and teachers.\n\n"
                "To what extent do you agree or disagree?\n\n"
                f"{TASK2_WORDS}"
            ),
            "diagram": None,
        },
    },
    {
        "id": 17,
        "title": "Mock Test 17",
        "test_type": "academic",
        "task1": {
            "title": "How students spend free time",
            "prompt": (
                f"{TASK1_TIME}\n\n"
                "The pie charts below show how university students in "
                "one country spent their free time in 2015 and 2025.\n\n"
                "Summarise the information by selecting and reporting the "
                "main features, and make comparisons where relevant.\n\n"
                f"{TASK1_WORDS}"
            ),
            "diagram": {
                "kind": "pie",
                "title": "Students' free time by activity",
                "pies": [
                    {
                        "label": "2015",
                        "slices": [
                            {"name": "Socialising", "value": 32},
                            {"name": "Sport", "value": 21},
                            {"name": "TV and films", "value": 24},
                            {"name": "Reading", "value": 13},
                            {"name": "Gaming", "value": 10},
                        ],
                    },
                    {
                        "label": "2025",
                        "slices": [
                            {"name": "Socialising", "value": 24},
                            {"name": "Sport", "value": 17},
                            {"name": "TV and films", "value": 18},
                            {"name": "Reading", "value": 8},
                            {"name": "Gaming", "value": 33},
                        ],
                    },
                ],
            },
        },
        "task2": {
            "title": "Should homework be abolished?",
            "prompt": (
                f"{TASK2_TIME}\n\n"
                "Some people believe schoolchildren should not be given "
                "homework because they need time to relax and play.\n\n"
                "To what extent do you agree or disagree?\n\n"
                f"{TASK2_WORDS}"
            ),
            "diagram": None,
        },
    },
    {
        "id": 18,
        "title": "Mock Test 18",
        "test_type": "academic",
        "task1": {
            "title": "City populations",
            "prompt": (
                f"{TASK1_TIME}\n\n"
                "The table below shows the population of four cities in "
                "1990 and 2020, and the predicted population in "
                "2050.\n\n"
                "Summarise the information by selecting and reporting the "
                "main features, and make comparisons where relevant.\n\n"
                f"{TASK1_WORDS}"
            ),
            "diagram": {
                "kind": "table",
                "title": "Population (millions)",
                "headers": ["City", "1990", "2020", "2050 (predicted)"],
                "rows": [
                    ["City A", "3.2", "6.8", "10.5"],
                    ["City B", "5.1", "7.4", "8.9"],
                    ["City C", "1.8", "4.6", "8.2"],
                    ["City D", "6.4", "6.9", "7.1"],
                ],
            },
        },
        "task2": {
            "title": "Overcrowded cities",
            "prompt": (
                f"{TASK2_TIME}\n\n"
                "In many large cities, housing is becoming too expensive "
                "for ordinary people because too many people want to "
                "live there.\n\n"
                "What problems does this cause, and what solutions can "
                "you suggest?\n\n"
                f"{TASK2_WORDS}"
            ),
            "diagram": None,
        },
    },
    {
        "id": 19,
        "title": "Mock Test 19",
        "test_type": "academic",
        "task1": {
            "title": "How honey is produced",
            "prompt": (
                f"{TASK1_TIME}\n\n"
                "The diagram below shows how honey is produced by bees "
                "and collected by beekeepers.\n\n"
                "Summarise the information by selecting and reporting the "
                "main features.\n\n"
                f"{TASK1_WORDS}"
            ),
            "diagram": {
                "kind": "process",
                "title": "Honey production",
                "steps": [
                    "Bees collect nectar from flowers",
                    "Nectar carried back to the hive",
                    "Bees pass nectar mouth to mouth and add enzymes",
                    "Nectar stored in honeycomb cells",
                    "Bees fan wings to remove water",
                    "Cells sealed with wax when honey is ready",
                    "Beekeeper removes frames from hive",
                    "Honey extracted, filtered and put into jars",
                ],
            },
        },
        "task2": {
            "title": "Protecting nature",
            "prompt": (
                f"{TASK2_TIME}\n\n"
                "Many species of plants and animals are disappearing "
                "because of human activity.\n\n"
                "Why is this happening, and what can individuals do to "
                "help?\n\n"
                f"{TASK2_WORDS}"
            ),
            "diagram": None,
        },
    },
    {
        "id": 20,
        "title": "Mock Test 20 (General Training)",
        "test_type": "general",
        "task1": {
            "title": "Letter to your manager",
            "prompt": (
                f"{TASK1_TIME}\n\n"
                "You work full-time, but you have recently started an "
                "evening course. You would like to change your working "
                "hours so that you can attend classes.\n\n"
                "Write a letter to your manager. In your letter:\n"
                "- explain why you want to change your working hours\n"
                "- say what hours you would like to work\n"
                "- explain how your work will still be completed\n\n"
                "Write at least 150 words. You do NOT need to write any "
                "addresses.\n\n"
                "Begin your letter as follows:\nDear Mr Khan,"
            ),
            "diagram": None,
        },
        "task2": {
            "title": "Job satisfaction vs salary",
            "prompt": (
                f"{TASK2_TIME}\n\n"
                "Some people choose a job because of the high salary, "
                "while others choose a job they enjoy even if it pays "
                "less.\n\n"
                "Discuss both views and give your own opinion.\n\n"
                f"{TASK2_WORDS}"
            ),
            "diagram": None,
        },
    },
    {
        "id": 21,
        "title": "Mock Test 21 (General Training)",
        "test_type": "general",
        "task1": {
            "title": "Apology letter to a friend",
            "prompt": (
                f"{TASK1_TIME}\n\n"
                "You borrowed your friend's camera for a trip, but you "
                "accidentally damaged it.\n\n"
                "Write a letter to your friend. In your letter:\n"
                "- apologise for damaging the camera\n"
                "- explain how it happened\n"
                "- say what you will do to repair or replace it\n\n"
                "Write at least 150 words. You do NOT need to write any "
                "addresses.\n\n"
                "Begin your letter as follows:\nDear Sita,"
            ),
            "diagram": None,
        },
        "task2": {
            "title": "Living alone",
            "prompt": (
                f"{TASK2_TIME}\n\n"
                "In many countries, more and more people are choosing to "
                "live alone instead of with family or friends.\n\n"
                "What are the reasons for this trend, and is it a "
                "positive or negative development?\n\n"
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
    from . import original_bank
    if original_bank.coordinates(mock_id):
        return original_bank.get_test("writing", mock_id)
    for mock in MOCKS:
        if mock["id"] == mock_id:
            return mock
    return None


def practice_questions():
    """Flat list of single-task questions for practice mode.

    Reuses the mock questions (so the diagrams get more use) and adds
    the extra Task 2 essays at the end.
    """
    from .original_bank import writing_catalogue
    questions = []
    for mock in [*writing_catalogue(), *MOCKS]:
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
                "book": mock.get("book"),
                "reference_facts": task.get("reference_facts", ""),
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
    # Read the same persisted version used by the full writing test.
    import re
    match = re.fullmatch(r"mock(\d+)-task([12])", question_id)
    if match:
        from . import original_bank
        test_id, number = map(int, match.groups())
        if original_bank.coordinates(test_id):
            mock = get_mock(test_id)
            return {**mock[f"task{number}"], "id": question_id,
                    "test_type": mock["test_type"], "task_number": number,
                    "source": mock["title"], "book": mock["book"]}
    for question in practice_questions():
        if question["id"] == question_id:
            return question
    return None


def diagram_data_text(diagram):
    """The exact diagram data as plain text, for the AI.

    The student sees the chart as a picture, but the AI marker and
    the Band 9 writer only receive text. Without this they cannot
    check figures against the graph, so a rewrite can keep the
    student's wrong numbers and the marker cannot tell.
    """
    if not diagram:
        return ""
    kind = diagram.get("kind")
    lines = [f"Diagram: {diagram.get('title', '')}"]
    if kind in ("line", "bar"):
        labels = diagram.get("x_labels") or diagram.get("categories") or []
        if diagram.get("y_label"):
            lines.append(f"Values are: {diagram['y_label']}")
        for series in diagram.get("series", []):
            pairs = ", ".join(
                f"{label}: {value}"
                for label, value in zip(labels, series["values"])
            )
            lines.append(f"- {series['name']}: {pairs}")
        # Pre-computed rankings, so the AI does not have to work
        # out highest/lowest itself and get the overview wrong.
        if kind == "line" and labels:
            for index in {0, len(labels) - 1}:
                ranked = sorted(
                    diagram["series"],
                    key=lambda series: series["values"][index],
                    reverse=True,
                )
                order = " > ".join(
                    f"{series['name']} ({series['values'][index]})"
                    for series in ranked
                )
                lines.append(f"Ranking at {labels[index]}: {order}")
    elif kind == "pie":
        for pie in diagram.get("pies", []):
            slices = ", ".join(
                f"{s['name']}: {s['value']}" for s in pie["slices"])
            lines.append(f"- {pie['label']}: {slices}")
            ranked = sorted(
                pie["slices"], key=lambda s: s["value"], reverse=True)
            order = " > ".join(
                f"{s['name']} ({s['value']})" for s in ranked)
            lines.append(f"Ranking in {pie['label']}: {order}")
    elif kind == "table":
        lines.append(" | ".join(diagram.get("headers", [])))
        for row in diagram.get("rows", []):
            lines.append(" | ".join(str(cell) for cell in row))
    elif kind == "process":
        for i, step in enumerate(diagram.get("steps", []), start=1):
            lines.append(f"{i}. {step}")
    elif kind == "maps":
        lines.append("North is at the top; x increases eastwards and y southwards.")
        for panel in diagram.get("panels", []):
            lines.append(f"- {panel['label']}:")
            for item in panel.get("items", []):
                if item.get("label"):
                    position = ", ".join(f"{k}={item[k]}" for k in
                                         ("shape", "x", "y", "w", "h", "x1", "y1", "x2", "y2") if k in item)
                    lines.append(f"  {item['label']} ({position})")
    return "\n".join(lines)


def prompt_for_ai(task):
    """Question text plus exact diagram data, for marking/Band 9."""
    data = diagram_data_text(task.get("diagram"))
    facts = task.get("reference_facts")
    if facts:
        data += "\nReference facts: " + ("; ".join(facts) if isinstance(facts, list) else str(facts))
    if not data:
        return task["prompt"]
    return (
        f"{task['prompt']}\n\n"
        "Diagram data (exact values from the figure the student saw; "
        "use these to check every figure and ranking):\n"
        f"{data}"
    )


def enrich_prompt(prompt_title, task_number, prompt_text):
    """Add diagram data to an old saved prompt that does not have it.

    Attempts saved before this fix store only the question text.
    The task is found again by its title (practice attempts store
    the task title; mocks store "Mock Test N: Task1 title / Task2
    title"), so re-marking and Band 9 regeneration on old results
    also get the exact figures.
    """
    if "Diagram data (exact values" in (prompt_text or ""):
        return prompt_text
    titles = {prompt_title}
    if ": " in prompt_title:
        rest = prompt_title.split(": ", 1)[1]
        titles.update(part.strip() for part in rest.split(" / "))
    for mock in MOCKS:
        task = mock[f"task{task_number}"]
        if task["title"] in titles and task.get("diagram"):
            return prompt_for_ai(task)
    return prompt_text
