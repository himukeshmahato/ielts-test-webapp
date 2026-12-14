"""Original study lessons with links to full publisher readings, not copied articles."""
import json
DATA = json.loads(r'''{
  "theory": {
    "g-agree": {
      "kind": "grammar",
      "intro": "Identify the grammatical subject, not the nearest noun.",
      "rows": [
        {
          "term": "Singular / plural",
          "meaning": "Singular uses is/has or present -s; plural uses are/have or the base verb.",
          "example": "The rate rises; the rates rise."
        },
        {
          "term": "The number / a number",
          "meaning": "The number is singular; a number of means several.",
          "example": "The number has grown; a number of students have left."
        },
        {
          "term": "Fractions / percentages",
          "meaning": "Agreement follows the noun after of in most cases.",
          "example": "Half of the land is forested; half of the residents are employed."
        },
        {
          "term": "Each / every",
          "meaning": "Each and every normally take singular agreement.",
          "example": "Each category represents 25%."
        },
        {
          "term": "Uncountable / collective",
          "meaning": "Mass nouns take singular verbs; some group nouns admit singular or plural in British English.",
          "example": "The equipment is new."
        },
        {
          "term": "Compound subjects",
          "meaning": "And usually takes plural; with either/or, agreement often follows the nearer subject.",
          "example": "Rail and road are essential."
        },
        {
          "term": "There is / are",
          "meaning": "Agree with the following subject.",
          "example": "There are three stages."
        }
      ],
      "mistakes": [
        {
          "wrong": "The number of visitors have increased.",
          "right": "The number of visitors has increased.",
          "reason": "The head noun number is singular."
        }
      ],
      "source": "https://ieltsonlinetests.com/ielts-grammar/verb-agreement-definition-and-examples"
    },
    "g-tense": {
      "kind": "grammar",
      "intro": "Choose tense by time and aspect; introduce a Task 1 visual in the present and describe completed years in the past.",
      "rows": [
        {
          "term": "Present simple",
          "meaning": "base verb / -s; facts",
          "example": "The chart shows demand."
        },
        {
          "term": "Present continuous",
          "meaning": "am/is/are + -ing; ongoing",
          "example": "Demand is rising."
        },
        {
          "term": "Present perfect",
          "meaning": "has/have + participle; connected to now",
          "example": "Demand has risen since 2020."
        },
        {
          "term": "Present perfect continuous",
          "meaning": "has/have been + -ing; ongoing duration",
          "example": "I have been studying for two hours."
        },
        {
          "term": "Past simple",
          "meaning": "past form; finished time",
          "example": "Sales fell in 2018."
        },
        {
          "term": "Past continuous",
          "meaning": "was/were + -ing; past activity",
          "example": "I was studying when it rained."
        },
        {
          "term": "Past perfect",
          "meaning": "had + participle; earlier past",
          "example": "The factory had closed before work began."
        },
        {
          "term": "Past perfect continuous",
          "meaning": "had been + -ing; past duration",
          "example": "They had been waiting for an hour."
        },
        {
          "term": "Future simple",
          "meaning": "will + base / forecast",
          "example": "Output is projected to reach 60."
        },
        {
          "term": "Future continuous",
          "meaning": "will be + -ing",
          "example": "I will be travelling tomorrow."
        },
        {
          "term": "Future perfect",
          "meaning": "will have + participle",
          "example": "By June, the bridge will have opened."
        },
        {
          "term": "Future perfect continuous",
          "meaning": "will have been + -ing",
          "example": "By June, I will have been studying for a year."
        }
      ],
      "mistakes": [
        {
          "wrong": "In 2010, output has risen.",
          "right": "In 2010, output rose.",
          "reason": "2010 is a completed period."
        }
      ],
      "source": "https://ieltsonlinetests.com/ielts-grammar/ielts-grammar-101-iot"
    },
    "g-articles": {
      "kind": "grammar",
      "intro": "Choose the article by countability and whether the noun is identifiable.",
      "rows": [
        {
          "term": "a/an",
          "meaning": "Unspecified singular count noun; choose by sound.",
          "example": "A university; an engineer."
        },
        {
          "term": "the",
          "meaning": "Specified or previously mentioned noun.",
          "example": "A school opened. The school is popular."
        },
        {
          "term": "Zero article",
          "meaning": "General plural or mass nouns.",
          "example": "Education improves opportunities."
        },
        {
          "term": "Determiners",
          "meaning": "Every/each with singular; many with plural; much with mass nouns.",
          "example": "Every student needs access."
        },
        {
          "term": "Geography",
          "meaning": "Most names need no article; some include the.",
          "example": "Nepal; the United Kingdom."
        }
      ],
      "mistakes": [
        {
          "wrong": "An university",
          "right": "A university",
          "reason": "The first sound is a consonant /j/."
        }
      ],
      "source": "https://ieltsonlinetests.com/ielts-grammar/ielts-grammar-101-iot"
    },
    "g-nouns": {
      "kind": "grammar",
      "intro": "Countability affects articles, agreement, quantifiers and plural forms.",
      "rows": [
        {
          "term": "Countable",
          "meaning": "a/an, numbers, many, fewer",
          "example": "Three buses; fewer cars."
        },
        {
          "term": "Uncountable",
          "meaning": "much, less, some; usually no plural",
          "example": "Useful information; less waste."
        },
        {
          "term": "Units",
          "meaning": "Count a unit rather than the mass noun.",
          "example": "Two pieces of advice."
        },
        {
          "term": "Dual meanings",
          "meaning": "Some nouns can be countable or uncountable.",
          "example": "Experience is useful; several experiences were memorable."
        },
        {
          "term": "Number / amount",
          "meaning": "Number for count nouns; amount for mass nouns.",
          "example": "Number of vehicles; amount of fuel."
        },
        {
          "term": "Irregular plurals",
          "meaning": "Learn the exceptions.",
          "example": "Child → children; person → people."
        }
      ],
      "mistakes": [
        {
          "wrong": "The equipments were new.",
          "right": "The equipment was new.",
          "reason": "Equipment is normally uncountable."
        }
      ],
      "source": "https://ieltsonlinetests.com/ielts-grammar/uncountable-nouns"
    },
    "g-prepositions": {
      "kind": "grammar",
      "intro": "Prepositions specify time, location and quantities. A wrong one can change a statistic.",
      "rows": [
        {
          "term": "from … to",
          "meaning": "Starting and ending values",
          "example": "Sales rose from 20 to 35."
        },
        {
          "term": "by",
          "meaning": "Size of change",
          "example": "Sales rose by 15 units."
        },
        {
          "term": "at",
          "meaning": "A value or clock time",
          "example": "The rate stood at 5%."
        },
        {
          "term": "in / on / at",
          "meaning": "Year/month, date/day, time",
          "example": "In 2020; on Monday; at 9 am."
        },
        {
          "term": "between … and",
          "meaning": "Two boundaries",
          "example": "Between 30 and 40."
        },
        {
          "term": "of / in",
          "meaning": "Amount of change / thing measured",
          "example": "A rise of ten units in production."
        },
        {
          "term": "Map location",
          "meaning": "North of, adjacent to, opposite, along",
          "example": "A path runs along the boundary."
        }
      ],
      "mistakes": [
        {
          "wrong": "The rate rose by 20% to 30% (starting level intended).",
          "right": "The rate rose from 20% to 30%.",
          "reason": "From introduces the starting level."
        }
      ],
      "source": "https://ieltsonlinetests.com/ielts-grammar/ielts-grammar-101-iot"
    },
    "g-passive": {
      "kind": "grammar",
      "intro": "Use passive voice when the action or affected object is more important than its agent.",
      "rows": [
        {
          "term": "Active",
          "meaning": "Subject + verb + object",
          "example": "Workers sort paper."
        },
        {
          "term": "Present passive",
          "meaning": "am/is/are + participle",
          "example": "Paper is sorted."
        },
        {
          "term": "Past passive",
          "meaning": "was/were + participle",
          "example": "A bridge was built."
        },
        {
          "term": "Perfect passive",
          "meaning": "has/have been + participle",
          "example": "Two lanes have been added."
        },
        {
          "term": "Modal passive",
          "meaning": "will/can/should + be + participle",
          "example": "Waste can be reused."
        },
        {
          "term": "Intransitive verb",
          "meaning": "No ordinary passive in the intransitive use",
          "example": "The temperature rises."
        }
      ],
      "mistakes": [
        {
          "wrong": "The bottles are wash.",
          "right": "The bottles are washed.",
          "reason": "Use the past participle."
        }
      ],
      "source": "https://ieltsonlinetests.com/ielts-grammar/ielts-grammar-101-iot"
    },
    "g-compare": {
      "kind": "grammar",
      "intro": "Compare equivalent quantities; distinguish numerical differences from ratios.",
      "rows": [
        {
          "term": "Comparative",
          "meaning": "-er or more/less + adjective + than",
          "example": "Rail use was higher than bus use."
        },
        {
          "term": "Superlative",
          "meaning": "the + -est / most / least",
          "example": "A recorded the lowest rate."
        },
        {
          "term": "Equality",
          "meaning": "as + adjective + as",
          "example": "A was almost as high as B."
        },
        {
          "term": "Ratio",
          "meaning": "twice/three times as … as",
          "example": "60 is twice as high as 30."
        },
        {
          "term": "Difference",
          "meaning": "higher/lower by an amount",
          "example": "A was 15 percentage points higher."
        },
        {
          "term": "Modifiers",
          "meaning": "much, considerably, slightly + comparative",
          "example": "Costs were slightly lower."
        }
      ],
      "mistakes": [
        {
          "wrong": "More higher than",
          "right": "Higher than",
          "reason": "Do not double the comparative."
        }
      ],
      "source": "https://ieltsonlinetests.com/ielts-grammar/ielts-grammar-101-iot"
    },
    "g-clauses": {
      "kind": "grammar",
      "intro": "A complex sentence combines a main clause and a dependent clause. Choose the connector according to meaning.",
      "rows": [
        {
          "term": "Reason",
          "meaning": "because + clause; because of + noun",
          "example": "Demand fell because prices rose."
        },
        {
          "term": "Concession",
          "meaning": "although/even though + clause",
          "example": "Although fares rose, demand stayed stable."
        },
        {
          "term": "Relative clause",
          "meaning": "who for people; which/that for things",
          "example": "People who commute save time."
        },
        {
          "term": "Non-defining relative",
          "meaning": "Use commas, not that",
          "example": "The library, which opened in 2015, is popular."
        },
        {
          "term": "Noun clause",
          "meaning": "Acts as subject or object",
          "example": "Many believe that education matters."
        },
        {
          "term": "Purpose",
          "meaning": "so that + clause",
          "example": "The material is heated so that it can be shaped."
        }
      ],
      "mistakes": [
        {
          "wrong": "Although prices rose, but demand stayed stable.",
          "right": "Although prices rose, demand stayed stable.",
          "reason": "Do not combine although and but in this pattern."
        }
      ],
      "source": "https://ieltsonlinetests.com/ielts-grammar/ielts-grammar-101-iot"
    },
    "g-condition": {
      "kind": "grammar",
      "intro": "Conditionals connect a condition to a result; modals communicate possibility, advice or obligation.",
      "rows": [
        {
          "term": "Zero",
          "meaning": "If + present, present",
          "example": "If water freezes, it expands."
        },
        {
          "term": "First",
          "meaning": "If + present, will/may + base",
          "example": "If fares fall, demand may rise."
        },
        {
          "term": "Second",
          "meaning": "If + past, would/could + base",
          "example": "If I had time, I would travel."
        },
        {
          "term": "Third",
          "meaning": "If + had + participle, would have + participle",
          "example": "If I had left earlier, I would have caught the train."
        },
        {
          "term": "Modals",
          "meaning": "Core modal + base form",
          "example": "Governments should invest."
        },
        {
          "term": "Certainty",
          "meaning": "May/might indicate possibility",
          "example": "The policy might reduce congestion."
        }
      ],
      "mistakes": [
        {
          "wrong": "People should to exercise.",
          "right": "People should exercise.",
          "reason": "No to after a core modal."
        }
      ],
      "source": "https://ieltsonlinetests.com/ielts-grammar/ielts-grammar-101-iot"
    },
    "g-punctuation": {
      "kind": "grammar",
      "intro": "Punctuation clarifies clauses, lists, possession and logical relationships.",
      "rows": [
        {
          "term": "Full stop",
          "meaning": "Separate complete sentences",
          "example": "Costs rose. Profits fell."
        },
        {
          "term": "Comma",
          "meaning": "After introductory clauses or between list items",
          "example": "Although costs rose, profits stayed stable."
        },
        {
          "term": "Coordination",
          "meaning": "Comma + and/but/so can join main clauses",
          "example": "The route is longer, but it is cheaper."
        },
        {
          "term": "Semicolon",
          "meaning": "Join related independent clauses",
          "example": "The route is longer; it is cheaper."
        },
        {
          "term": "Colon",
          "meaning": "Introduce list or explanation after a main clause",
          "example": "Three factors matter: cost, access and safety."
        },
        {
          "term": "Apostrophe",
          "meaning": "Possession or contraction",
          "example": "The student's answer; students' answers."
        }
      ],
      "mistakes": [
        {
          "wrong": "Costs rose, profits fell.",
          "right": "Costs rose; profits fell.",
          "reason": "A comma alone cannot normally join independent clauses."
        }
      ],
      "source": "https://ieltsonlinetests.com/writing-tips/how-use-commas-correctly-ielts-test"
    },
    "g-parallel": {
      "kind": "grammar",
      "intro": "Keep grammatical forms consistent in lists and comparisons.",
      "rows": [
        {
          "term": "Parallel verbs",
          "meaning": "Use matching verb forms",
          "example": "Reduce waste, save energy and create jobs."
        },
        {
          "term": "Parallel comparison",
          "meaning": "Compare like with like",
          "example": "Rail cost less than air travel."
        },
        {
          "term": "Noun / verb",
          "meaning": "An increase vs increase",
          "example": "There was an increase; sales increased."
        },
        {
          "term": "Adjective / adverb",
          "meaning": "Adjective modifies noun; adverb modifies verb",
          "example": "A sharp rise; rose sharply."
        },
        {
          "term": "Word family",
          "meaning": "Choose correct grammatical form",
          "example": "Decide, decision, decisive, decisively."
        },
        {
          "term": "Correlative pairs",
          "meaning": "Match structures",
          "example": "Both residents and visitors benefit."
        }
      ],
      "mistakes": [
        {
          "wrong": "There was a sharply rise.",
          "right": "There was a sharp rise.",
          "reason": "The noun rise needs an adjective."
        }
      ],
      "source": "https://ieltsonlinetests.com/ielts-grammar/ielts-grammar-101-iot"
    },
    "g-reference": {
      "kind": "grammar",
      "intro": "Pronouns reduce repetition only when their meaning remains clear.",
      "rows": [
        {
          "term": "Subject / object",
          "meaning": "I/we/they vs me/us/them",
          "example": "They interviewed us."
        },
        {
          "term": "Possessive",
          "meaning": "my/their/its before nouns",
          "example": "The city revised its plan."
        },
        {
          "term": "Reflexive",
          "meaning": "-self/-selves refers back to subject",
          "example": "They prepared themselves."
        },
        {
          "term": "Demonstrative",
          "meaning": "this/that singular; these/those plural",
          "example": "These figures are estimates."
        },
        {
          "term": "Indefinite",
          "meaning": "Everyone normally takes singular verb; singular they can refer back",
          "example": "Everyone should check their answers."
        },
        {
          "term": "Clear reference",
          "meaning": "Repeat a short noun phrase if necessary",
          "example": "This decline reduced revenue."
        }
      ],
      "mistakes": [
        {
          "wrong": "The company changed it's policy.",
          "right": "The company changed its policy.",
          "reason": "Its is possessive; it's means it is or it has."
        }
      ],
      "source": "https://ieltsonlinetests.com/ielts-grammar/ielts-grammar-101-iot"
    },
    "g-sentences": {
      "kind": "grammar",
      "intro": "A sentence needs a complete main clause.",
      "rows": [
        {
          "term": "Subject",
          "meaning": "Who or what a clause is about",
          "example": "Students read."
        },
        {
          "term": "Object",
          "meaning": "Receives a transitive action",
          "example": "Students read articles."
        },
        {
          "term": "Simple",
          "meaning": "One independent clause",
          "example": "The figure rose."
        },
        {
          "term": "Compound",
          "meaning": "Two independent clauses",
          "example": "Costs fell, but output rose."
        },
        {
          "term": "Complex",
          "meaning": "Main plus dependent clause",
          "example": "Although costs fell, output rose."
        }
      ],
      "mistakes": [
        {
          "wrong": "Because the system failed.",
          "right": "The service stopped because the system failed.",
          "reason": "Dependent clause needs a main clause."
        }
      ],
      "source": "https://ieltsonlinetests.com/ielts-grammar/ielts-grammar-101-iot"
    },
    "g-nounforms": {
      "kind": "grammar",
      "intro": "Nouns name entities, groups and ideas; their forms affect spelling and agreement.",
      "rows": [
        {
          "term": "Common / proper",
          "meaning": "General label / name",
          "example": "a city; Kathmandu"
        },
        {
          "term": "Concrete / abstract",
          "meaning": "Physical thing / idea",
          "example": "a bridge; freedom"
        },
        {
          "term": "Collective",
          "meaning": "Group as a unit",
          "example": "team, audience"
        },
        {
          "term": "Compound",
          "meaning": "Open, closed, hyphenated",
          "example": "bus stop; rainfall; mother-in-law"
        },
        {
          "term": "Possessive",
          "meaning": "Singular and irregular plural + 's; regular plural + apostrophe",
          "example": "child's; children's; students'"
        }
      ],
      "mistakes": [
        {
          "wrong": "Two analysis",
          "right": "Two analyses",
          "reason": "Analysis has an irregular plural."
        }
      ],
      "source": "https://ieltsonlinetests.com/ielts-grammar/compound-nouns"
    },
    "g-verbforms": {
      "kind": "grammar",
      "intro": "Learn verb complements and auxiliary patterns.",
      "rows": [
        {
          "term": "Transitive / intransitive",
          "meaning": "Takes an object / does not",
          "example": "Raise taxes; prices rise."
        },
        {
          "term": "Linking",
          "meaning": "Connects subject to description",
          "example": "The results seem reliable."
        },
        {
          "term": "Auxiliary",
          "meaning": "be/have/do; aspect, voice, questions",
          "example": "Did sales fall?"
        },
        {
          "term": "Irregular",
          "meaning": "Base – past – participle",
          "example": "rise – rose – risen"
        },
        {
          "term": "Gerund / infinitive",
          "meaning": "-ing or to + base depending on pattern",
          "example": "Enjoy reading; plan to study."
        },
        {
          "term": "Phrasal verbs",
          "meaning": "Verb + particle; learn meaning and order",
          "example": "Turn it off; look after a child."
        }
      ],
      "mistakes": [
        {
          "wrong": "Did prices rose?",
          "right": "Did prices rise?",
          "reason": "Did already marks past."
        }
      ],
      "source": "https://ieltsonlinetests.com/ielts-grammar/ielts-grammar-101-iot"
    },
    "v-trends": {
      "kind": "vocabulary",
      "intro": "Choose direction and intensity from the data rather than exaggerating.",
      "rows": [
        {
          "term": "rise / climb",
          "meaning": "Move upward",
          "example": "Users climbed to 80,000."
        },
        {
          "term": "decline / fall",
          "meaning": "Move downward",
          "example": "Consumption fell by 12%."
        },
        {
          "term": "surge / soar",
          "meaning": "Rise quickly or substantially",
          "example": "Demand surged."
        },
        {
          "term": "plunge",
          "meaning": "Fall sharply",
          "example": "Sales plunged after the peak."
        },
        {
          "term": "fluctuate",
          "meaning": "Move up and down repeatedly",
          "example": "Prices fluctuated between 20 and 25."
        },
        {
          "term": "level off",
          "meaning": "Stop changing",
          "example": "The rate levelled off at 45%."
        },
        {
          "term": "peak",
          "meaning": "Reach highest point",
          "example": "Output peaked at 60."
        }
      ],
      "mistakes": [
        {
          "wrong": "Fluctuated from 10 to 20 (steady rise).",
          "right": "Increased from 10 to 20.",
          "reason": "Fluctuation means repeated variation."
        }
      ],
      "source": "https://ieltsonlinetests.com/ielts-vocabulary/ielts-vocabulary-101-iot"
    },
    "v-paraphrase": {
      "kind": "vocabulary",
      "intro": "Change wording or structure while retaining meaning, time, quantity and certainty.",
      "rows": [
        {
          "term": "proportion / share",
          "meaning": "Part of a whole",
          "example": "The share of homes with broadband."
        },
        {
          "term": "illustrate / depict",
          "meaning": "Present visually",
          "example": "The diagram depicts recycling."
        },
        {
          "term": "approximately / around",
          "meaning": "Approximate value",
          "example": "Approximately one-third chose rail."
        },
        {
          "term": "reduce / ease",
          "meaning": "Make smaller or less severe",
          "example": "Ease congestion."
        },
        {
          "term": "nominalisation",
          "meaning": "Verb to noun structure",
          "example": "Sales rose → There was a rise in sales."
        },
        {
          "term": "active/passive",
          "meaning": "Change emphasis, preserve meaning",
          "example": "The council built a road → A road was built by the council."
        }
      ],
      "mistakes": [
        {
          "wrong": "The proportion → the number",
          "right": "The proportion → the share",
          "reason": "A count and proportion differ."
        }
      ],
      "source": "https://ieltsonlinetests.com/ielts-vocabulary/ielts-vocabulary-101-iot"
    },
    "v-collocation": {
      "kind": "vocabulary",
      "intro": "Learn natural combinations in context, not isolated rare synonyms.",
      "rows": [
        {
          "term": "conduct research",
          "meaning": "Investigate systematically",
          "example": "Universities conduct research."
        },
        {
          "term": "draw a conclusion",
          "meaning": "Reach a judgement",
          "example": "The evidence supports a conclusion."
        },
        {
          "term": "pose a challenge",
          "meaning": "Create difficulty",
          "example": "Housing costs pose a challenge."
        },
        {
          "term": "address an issue",
          "meaning": "Deal with a problem",
          "example": "The city must address congestion."
        },
        {
          "term": "raise awareness",
          "meaning": "Increase public knowledge",
          "example": "Campaigns raise awareness."
        },
        {
          "term": "allocate resources",
          "meaning": "Assign staff, time or funding",
          "example": "Allocate resources to prevention."
        },
        {
          "term": "make a decision",
          "meaning": "Choose an action",
          "example": "The council made a decision."
        }
      ],
      "mistakes": [
        {
          "wrong": "Do a decision.",
          "right": "Make a decision.",
          "reason": "Make is the conventional verb."
        }
      ],
      "source": "https://ieltsonlinetests.com/ielts-vocabulary/ielts-vocabulary-101-iot"
    },
    "v-education": {
      "kind": "vocabulary",
      "intro": "Use precise language for educational access, outcomes and employment.",
      "rows": [
        {
          "term": "vocational training",
          "meaning": "Preparation for an occupation",
          "example": "Vocational training supports employment."
        },
        {
          "term": "transferable skills",
          "meaning": "Skills useful in different roles",
          "example": "Communication is transferable."
        },
        {
          "term": "curriculum",
          "meaning": "Planned course content",
          "example": "The curriculum includes projects."
        },
        {
          "term": "academic attainment",
          "meaning": "Educational achievement",
          "example": "Access can affect attainment."
        },
        {
          "term": "apprenticeship",
          "meaning": "Work-based training with instruction",
          "example": "An apprenticeship combines work and study."
        },
        {
          "term": "career prospects",
          "meaning": "Future employment opportunities",
          "example": "Training improves career prospects."
        },
        {
          "term": "lifelong learning",
          "meaning": "Learning throughout life",
          "example": "Lifelong learning helps workers adapt."
        }
      ],
      "mistakes": [
        {
          "wrong": "A knowledge skill (meaning both).",
          "right": "Knowledge and skills.",
          "reason": "Facts and practical ability differ."
        }
      ],
      "source": "https://ieltsonlinetests.com/ielts-vocabulary/ielts-vocabulary-101-iot"
    },
    "v-environment": {
      "kind": "vocabulary",
      "intro": "Distinguish environmental causes, consequences and solutions.",
      "rows": [
        {
          "term": "renewable energy",
          "meaning": "Energy from replenishing sources",
          "example": "Solar panels generate renewable energy."
        },
        {
          "term": "fossil fuels",
          "meaning": "Coal, oil and gas",
          "example": "Burning fossil fuels releases emissions."
        },
        {
          "term": "carbon footprint",
          "meaning": "Estimated greenhouse gas emissions linked to an activity",
          "example": "Rail travel can reduce a footprint."
        },
        {
          "term": "biodiversity",
          "meaning": "Variety of living organisms",
          "example": "Habitats support biodiversity."
        },
        {
          "term": "energy efficiency",
          "meaning": "Less energy for the same service",
          "example": "Insulation improves efficiency."
        },
        {
          "term": "mitigate",
          "meaning": "Make a harmful effect less severe",
          "example": "Trees help mitigate heat."
        },
        {
          "term": "waste management",
          "meaning": "Collection, treatment and disposal",
          "example": "Better waste management reduces landfill use."
        }
      ],
      "mistakes": [
        {
          "wrong": "Destroy the carbon footprint.",
          "right": "Reduce the carbon footprint.",
          "reason": "Reduce is natural here."
        }
      ],
      "source": "https://ieltsonlinetests.com/speaking-tips/fitness-and-environment-vocabulary"
    },
    "v-technology": {
      "kind": "vocabulary",
      "intro": "Discuss technology through specific effects, skills, access and risks.",
      "rows": [
        {
          "term": "digital literacy",
          "meaning": "Ability to use and evaluate digital tools",
          "example": "Schools should develop digital literacy."
        },
        {
          "term": "digital divide",
          "meaning": "Gap in access or use",
          "example": "Connectivity can narrow the divide."
        },
        {
          "term": "data privacy",
          "meaning": "Appropriate protection and use of personal data",
          "example": "Apps should respect privacy."
        },
        {
          "term": "automation",
          "meaning": "Systems doing tasks with less human input",
          "example": "Automation may change routine jobs."
        },
        {
          "term": "cybersecurity",
          "meaning": "Protection of systems and information",
          "example": "Staff need cybersecurity training."
        },
        {
          "term": "innovation",
          "meaning": "New method or idea put to use",
          "example": "Innovation can improve services."
        },
        {
          "term": "remote collaboration",
          "meaning": "Working together from different places",
          "example": "Tools support remote collaboration."
        }
      ],
      "mistakes": [
        {
          "wrong": "Technology always replaces people.",
          "right": "Automation may replace some tasks.",
          "reason": "Avoid unsupported absolute claims."
        }
      ],
      "source": "https://ieltsonlinetests.com/ielts-vocabulary/ielts-vocabulary-101-iot"
    },
    "v-health": {
      "kind": "vocabulary",
      "intro": "Distinguish prevention, treatment, health access and behaviour.",
      "rows": [
        {
          "term": "sedentary lifestyle",
          "meaning": "Routine with prolonged sitting and little activity",
          "example": "Desk work may contribute to a sedentary lifestyle."
        },
        {
          "term": "balanced diet",
          "meaning": "Suitable variety of nutrients",
          "example": "A balanced diet supports health."
        },
        {
          "term": "preventive measures",
          "meaning": "Actions to reduce risk before harm",
          "example": "Campaigns promote preventive measures."
        },
        {
          "term": "healthcare access",
          "meaning": "Ability to obtain care",
          "example": "Rural areas may have limited access."
        },
        {
          "term": "physical activity",
          "meaning": "Movement using energy",
          "example": "Walking is physical activity."
        },
        {
          "term": "mental well-being",
          "meaning": "Emotional and psychological state",
          "example": "Leisure may support well-being."
        },
        {
          "term": "public health",
          "meaning": "Population health and its protection",
          "example": "Safe water is a public health priority."
        }
      ],
      "mistakes": [
        {
          "wrong": "Do a healthy lifestyle.",
          "right": "Lead a healthy lifestyle.",
          "reason": "Lead or maintain are natural."
        }
      ],
      "source": "https://ieltsonlinetests.com/speaking-tips/fitness-and-environment-vocabulary"
    },
    "v-cities": {
      "kind": "vocabulary",
      "intro": "Distinguish affordability, accessibility and availability of urban services.",
      "rows": [
        {
          "term": "traffic congestion",
          "meaning": "Slow movement caused by too many vehicles",
          "example": "Congestion is worst at peak hours."
        },
        {
          "term": "commuter",
          "meaning": "Regular traveller between home and work or study",
          "example": "Many commuters use buses."
        },
        {
          "term": "accessibility",
          "meaning": "Ease of reaching or using a service",
          "example": "Ramps improve accessibility."
        },
        {
          "term": "affordable housing",
          "meaning": "Housing at manageable cost",
          "example": "The city needs affordable housing."
        },
        {
          "term": "urban sprawl",
          "meaning": "Outward spread of development",
          "example": "Sprawl can lengthen commutes."
        },
        {
          "term": "pedestrian zone",
          "meaning": "Area primarily for people on foot",
          "example": "The centre has a pedestrian zone."
        },
        {
          "term": "residential area",
          "meaning": "Area mainly occupied by homes",
          "example": "A residential area was built east of the river."
        }
      ],
      "mistakes": [
        {
          "wrong": "Accessibility means cheap.",
          "right": "Affordability means manageable cost.",
          "reason": "Access and cost are different."
        }
      ],
      "source": "https://ieltsonlinetests.com/speaking-tips/travel-and-transport-vocabulary"
    },
    "v-linking": {
      "kind": "vocabulary",
      "intro": "Connect ideas according to their logical relationship, not simply to make writing look complex.",
      "rows": [
        {
          "term": "furthermore",
          "meaning": "Addition",
          "example": "The route is affordable. Furthermore, it runs frequently."
        },
        {
          "term": "however / nevertheless",
          "meaning": "Contrast or concession",
          "example": "The service is costly. However, it is reliable."
        },
        {
          "term": "therefore / consequently",
          "meaning": "Result",
          "example": "Demand rose; consequently, prices increased."
        },
        {
          "term": "for instance",
          "meaning": "Illustration",
          "example": "For instance, some cities discount student fares."
        },
        {
          "term": "whereas",
          "meaning": "Contrast inside a sentence",
          "example": "Rail use rose, whereas bus use fell."
        },
        {
          "term": "although / despite",
          "meaning": "Although + clause; despite + noun/-ing",
          "example": "Despite the cost, work continued."
        },
        {
          "term": "overall",
          "meaning": "General pattern or synthesis",
          "example": "Overall, the figures moved in opposite directions."
        }
      ],
      "mistakes": [
        {
          "wrong": "Despite the fares were high.",
          "right": "Although the fares were high.",
          "reason": "Despite does not directly introduce a finite clause."
        }
      ],
      "source": "https://ieltsonlinetests.com/ielts-vocabulary/ielts-vocabulary-101-iot"
    },
    "v-word-learning": {
      "kind": "vocabulary",
      "intro": "Learn a word's meaning, form, collocations and context, then recall it without looking.",
      "rows": [
        {
          "term": "word family",
          "meaning": "Related grammatical forms",
          "example": "analyse, analysis, analytical"
        },
        {
          "term": "synonym",
          "meaning": "Similar meaning in context",
          "example": "assist / help"
        },
        {
          "term": "antonym",
          "meaning": "Opposite meaning",
          "example": "scarce / abundant"
        },
        {
          "term": "register",
          "meaning": "Level of formality",
          "example": "children vs kids"
        },
        {
          "term": "retrieval practice",
          "meaning": "Recall without looking",
          "example": "Cover the definition; say a new sentence."
        }
      ],
      "mistakes": [
        {
          "wrong": "Economic and economical mean the same.",
          "right": "Economic concerns the economy; economical means avoiding waste in many contexts.",
          "reason": "Related forms may differ."
        }
      ],
      "source": "https://ieltsonlinetests.com/reading-tips/how-learn-new-word-effectively"
    },
    "v-people": {
      "kind": "vocabulary",
      "intro": "Describe personal qualities, relationships and events precisely.",
      "rows": [
        {
          "term": "supportive",
          "meaning": "Gives encouragement or help",
          "example": "My teacher was supportive."
        },
        {
          "term": "close-knit",
          "meaning": "Strong relationships in a group",
          "example": "A close-knit neighbourhood."
        },
        {
          "term": "turning point",
          "meaning": "Event changing direction",
          "example": "The project was a turning point."
        },
        {
          "term": "resilient",
          "meaning": "Able to recover from difficulty",
          "example": "She remained resilient."
        },
        {
          "term": "shared interests",
          "meaning": "Activities enjoyed together",
          "example": "We became friends through shared interests."
        },
        {
          "term": "memorable",
          "meaning": "Worth remembering",
          "example": "The trip was memorable."
        }
      ],
      "mistakes": [
        {
          "wrong": "I am memorable of the event.",
          "right": "I remember the event.",
          "reason": "Memorable describes the event."
        }
      ],
      "source": "https://ieltsonlinetests.com/speaking-tips/memories-and-experiences-vocabulary"
    },
    "v-shopping": {
      "kind": "vocabulary",
      "intro": "Distinguish price, value and consumer behaviour.",
      "rows": [
        {
          "term": "impulse purchase",
          "meaning": "Unplanned purchase",
          "example": "I avoid impulse purchases."
        },
        {
          "term": "value for money",
          "meaning": "Usefulness relative to price",
          "example": "The pass offers good value."
        },
        {
          "term": "brand loyalty",
          "meaning": "Preference for a brand",
          "example": "Reliable service builds loyalty."
        },
        {
          "term": "disposable income",
          "meaning": "Income after taxes for spending or saving",
          "example": "Income influences spending."
        },
        {
          "term": "misleading advertising",
          "meaning": "Promotion creating an inaccurate impression",
          "example": "Regulation discourages misleading advertising."
        }
      ],
      "mistakes": [
        {
          "wrong": "Spend money for clothes.",
          "right": "Spend money on clothes.",
          "reason": "Spend money on is natural."
        }
      ],
      "source": "https://ieltsonlinetests.com/speaking-tips/shopping-and-lifestyle-vocabulary"
    },
    "v-research": {
      "kind": "vocabulary",
      "intro": "Describe evidence and study limitations accurately.",
      "rows": [
        {
          "term": "hypothesis",
          "meaning": "Testable proposed explanation",
          "example": "The study tested a hypothesis."
        },
        {
          "term": "methodology",
          "meaning": "Overall research approach",
          "example": "The report explains its methodology."
        },
        {
          "term": "sample size",
          "meaning": "Number of observations",
          "example": "A small sample may limit generalisation."
        },
        {
          "term": "empirical evidence",
          "meaning": "Evidence based on observation or measurement",
          "example": "The claim requires empirical evidence."
        },
        {
          "term": "correlation",
          "meaning": "Statistical association",
          "example": "The data show a correlation."
        },
        {
          "term": "causation",
          "meaning": "One factor produces an effect",
          "example": "Association alone does not prove causation."
        }
      ],
      "mistakes": [
        {
          "wrong": "The correlation proves the cause.",
          "right": "The correlation suggests an association.",
          "reason": "Association is not proof of causation."
        }
      ],
      "source": "https://ieltsonlinetests.com/ielts-vocabulary/ielts-vocabulary-101-iot"
    },
    "v-culture": {
      "kind": "vocabulary",
      "intro": "Use precise language for recreation, heritage and journeys.",
      "rows": [
        {
          "term": "cultural heritage",
          "meaning": "Inherited traditions and sites",
          "example": "Museums preserve heritage."
        },
        {
          "term": "leisure activity",
          "meaning": "Activity done for enjoyment",
          "example": "Reading is a leisure activity."
        },
        {
          "term": "local cuisine",
          "meaning": "Local food traditions",
          "example": "Visitors enjoy local cuisine."
        },
        {
          "term": "itinerary",
          "meaning": "Planned travel schedule",
          "example": "Our itinerary includes museums."
        },
        {
          "term": "destination",
          "meaning": "Place a traveller goes to",
          "example": "The town is a tourist destination."
        },
        {
          "term": "sustainable tourism",
          "meaning": "Tourism that seeks to limit harm and benefit hosts",
          "example": "Visitors should respect habitats."
        }
      ],
      "mistakes": [
        {
          "wrong": "Our destination lists the activities.",
          "right": "Our itinerary lists the activities.",
          "reason": "A destination is a place."
        }
      ],
      "source": "https://ieltsonlinetests.com/ielts-vocabulary/ielts-vocabulary-101-iot"
    }
  },
  "modules": [
    {
      "id": "g-sentences",
      "skill": "Grammar",
      "title": "Sentence parts and types",
      "tip": "A sentence needs a complete main clause.",
      "items": [
        {
          "text": "Costs fell, but output rose. Type?",
          "answer": "compound",
          "options": [
            {
              "value": "compound",
              "label": "compound"
            },
            {
              "value": "simple",
              "label": "simple"
            }
          ],
          "explanation": "Two independent clauses.",
          "max_words": null
        },
        {
          "text": "Although costs fell, output rose. Type?",
          "answer": "complex",
          "options": [
            {
              "value": "simple",
              "label": "simple"
            },
            {
              "value": "complex",
              "label": "complex"
            }
          ],
          "explanation": "Main plus dependent clause.",
          "max_words": null
        },
        {
          "text": "Complete sentence?",
          "answer": "The figure rose.",
          "options": [
            {
              "value": "The figure rose.",
              "label": "The figure rose."
            },
            {
              "value": "Although the figure rose.",
              "label": "Although the figure rose."
            }
          ],
          "explanation": "A complete main clause.",
          "max_words": null
        }
      ]
    },
    {
      "id": "g-nounforms",
      "skill": "Grammar",
      "title": "Noun types and possessives",
      "tip": "Nouns name entities, groups and ideas; their forms affect spelling and agreement.",
      "items": [
        {
          "text": "Plural of analysis?",
          "answer": "analyses",
          "options": [
            {
              "value": "analyses",
              "label": "analyses"
            },
            {
              "value": "analysises",
              "label": "analysises"
            }
          ],
          "explanation": "Irregular plural.",
          "max_words": null
        },
        {
          "text": "Books belonging to several students?",
          "answer": "students' books",
          "options": [
            {
              "value": "student's books",
              "label": "student's books"
            },
            {
              "value": "students' books",
              "label": "students' books"
            }
          ],
          "explanation": "Regular plural possessive.",
          "max_words": null
        },
        {
          "text": "Plural of bus stop?",
          "answer": "bus stops",
          "options": [
            {
              "value": "bus stops",
              "label": "bus stops"
            },
            {
              "value": "buses stop",
              "label": "buses stop"
            }
          ],
          "explanation": "Pluralise the head noun.",
          "max_words": null
        }
      ]
    },
    {
      "id": "g-verbforms",
      "skill": "Grammar",
      "title": "Verb types and non-finite forms",
      "tip": "Learn verb complements and auxiliary patterns.",
      "items": [
        {
          "text": "Prices ___ last year.",
          "answer": "rose",
          "options": [
            {
              "value": "rose",
              "label": "rose"
            },
            {
              "value": "raised",
              "label": "raised"
            }
          ],
          "explanation": "Rise is intransitive.",
          "max_words": null
        },
        {
          "text": "I enjoy ___ languages.",
          "answer": "learning",
          "options": [
            {
              "value": "to learn",
              "label": "to learn"
            },
            {
              "value": "learning",
              "label": "learning"
            }
          ],
          "explanation": "Enjoy takes -ing.",
          "max_words": null
        },
        {
          "text": "Did attendance ___?",
          "answer": "fall",
          "options": [
            {
              "value": "fall",
              "label": "fall"
            },
            {
              "value": "fell",
              "label": "fell"
            }
          ],
          "explanation": "Base form follows did.",
          "max_words": null
        }
      ]
    },
    {
      "id": "v-word-learning",
      "skill": "Vocabulary",
      "title": "Word families and vocabulary learning",
      "tip": "Learn a word's meaning, form, collocations and context, then recall it without looking.",
      "items": [
        {
          "text": "Noun form of analyse?",
          "answer": "analysis",
          "options": [
            {
              "value": "analysis",
              "label": "analysis"
            },
            {
              "value": "analytical",
              "label": "analytical"
            }
          ],
          "explanation": "Analysis is a noun.",
          "max_words": null
        },
        {
          "text": "Opposite of scarce?",
          "answer": "abundant",
          "options": [
            {
              "value": "limited",
              "label": "limited"
            },
            {
              "value": "abundant",
              "label": "abundant"
            }
          ],
          "explanation": "Abundant means plentiful.",
          "max_words": null
        },
        {
          "text": "Natural expression?",
          "answer": "reach a conclusion",
          "options": [
            {
              "value": "reach a conclusion",
              "label": "reach a conclusion"
            },
            {
              "value": "do a conclusion",
              "label": "do a conclusion"
            }
          ],
          "explanation": "Reach is conventional.",
          "max_words": null
        }
      ]
    },
    {
      "id": "v-people",
      "skill": "Vocabulary",
      "title": "People, memories and experiences",
      "tip": "Describe personal qualities, relationships and events precisely.",
      "items": [
        {
          "text": "Event changing your direction?",
          "answer": "turning point",
          "options": [
            {
              "value": "turning point",
              "label": "turning point"
            },
            {
              "value": "routine",
              "label": "routine"
            }
          ],
          "explanation": "Marks important change.",
          "max_words": null
        },
        {
          "text": "Group with strong relationships?",
          "answer": "close-knit",
          "options": [
            {
              "value": "remote",
              "label": "remote"
            },
            {
              "value": "close-knit",
              "label": "close-knit"
            }
          ],
          "explanation": "Describes close relationships.",
          "max_words": null
        },
        {
          "text": "Able to recover after difficulty?",
          "answer": "resilient",
          "options": [
            {
              "value": "resilient",
              "label": "resilient"
            },
            {
              "value": "rigid",
              "label": "rigid"
            }
          ],
          "explanation": "Resilience involves recovery.",
          "max_words": null
        }
      ]
    },
    {
      "id": "v-shopping",
      "skill": "Vocabulary",
      "title": "Shopping and consumer behaviour",
      "tip": "Distinguish price, value and consumer behaviour.",
      "items": [
        {
          "text": "Unplanned purchase?",
          "answer": "impulse purchase",
          "options": [
            {
              "value": "impulse purchase",
              "label": "impulse purchase"
            },
            {
              "value": "income tax",
              "label": "income tax"
            }
          ],
          "explanation": "Not planned.",
          "max_words": null
        },
        {
          "text": "Quality relative to price?",
          "answer": "value for money",
          "options": [
            {
              "value": "market share",
              "label": "market share"
            },
            {
              "value": "value for money",
              "label": "value for money"
            }
          ],
          "explanation": "Value compares benefit and cost.",
          "max_words": null
        },
        {
          "text": "Correct phrase?",
          "answer": "spend money on food",
          "options": [
            {
              "value": "spend money on food",
              "label": "spend money on food"
            },
            {
              "value": "spend money at food",
              "label": "spend money at food"
            }
          ],
          "explanation": "Use on.",
          "max_words": null
        }
      ]
    },
    {
      "id": "v-research",
      "skill": "Vocabulary",
      "title": "Academic research and evidence",
      "tip": "Describe evidence and study limitations accurately.",
      "items": [
        {
          "text": "Evidence from observation?",
          "answer": "empirical evidence",
          "options": [
            {
              "value": "empirical evidence",
              "label": "empirical evidence"
            },
            {
              "value": "personal preference",
              "label": "personal preference"
            }
          ],
          "explanation": "Grounded in observation.",
          "max_words": null
        },
        {
          "text": "Number of participants?",
          "answer": "sample size",
          "options": [
            {
              "value": "methodology",
              "label": "methodology"
            },
            {
              "value": "sample size",
              "label": "sample size"
            }
          ],
          "explanation": "Sample size is a count.",
          "max_words": null
        },
        {
          "text": "Statistical association?",
          "answer": "correlation",
          "options": [
            {
              "value": "correlation",
              "label": "correlation"
            },
            {
              "value": "certainty",
              "label": "certainty"
            }
          ],
          "explanation": "Association between variables.",
          "max_words": null
        }
      ]
    },
    {
      "id": "v-culture",
      "skill": "Vocabulary",
      "title": "Culture, leisure and travel",
      "tip": "Use precise language for recreation, heritage and journeys.",
      "items": [
        {
          "text": "Planned travel schedule?",
          "answer": "itinerary",
          "options": [
            {
              "value": "itinerary",
              "label": "itinerary"
            },
            {
              "value": "destination",
              "label": "destination"
            }
          ],
          "explanation": "Itinerary is the plan.",
          "max_words": null
        },
        {
          "text": "Inherited traditions and sites?",
          "answer": "cultural heritage",
          "options": [
            {
              "value": "digital divide",
              "label": "digital divide"
            },
            {
              "value": "cultural heritage",
              "label": "cultural heritage"
            }
          ],
          "explanation": "Heritage is inherited.",
          "max_words": null
        },
        {
          "text": "Activity for enjoyment in free time?",
          "answer": "leisure activity",
          "options": [
            {
              "value": "leisure activity",
              "label": "leisure activity"
            },
            {
              "value": "research method",
              "label": "research method"
            }
          ],
          "explanation": "Leisure means free time.",
          "max_words": null
        }
      ]
    }
  ]
}''')
THEORY = DATA["theory"]
EXTRA_MODULES = DATA["modules"]
