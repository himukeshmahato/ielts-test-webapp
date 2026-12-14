"""Original listening practice: twenty topic families, four variants each.

All scenarios, numbers, maps and dialogue are independently authored. These are
fictional practice cases, not past papers. Variants share an editorial structure
while changing activities, investigations, map assignments and case-study data.
"""
from html import escape

# Centre, four courses, subject, supplied items, bring, objective, teaching method.
_SERVICES = [
    ("Willow Craft Studio", ("wheel throwing", "surface decoration", "hand-built bowls", "glaze testing"), "pottery", "clay and tools", "apron", "make a usable object without rushing the drying stages", "demonstrates one movement slowly before asking learners to repeat it"),
    ("Eastbank Cycle Workshop", ("puncture repair", "brake adjustment", "touring checks", "wheel maintenance"), "bicycle maintenance", "work stands and spare cables", "gloves", "recognise a small fault before it becomes a roadside breakdown", "uses a cutaway bicycle so everyone can see how the parts move"),
    ("Harbour Language Hub", ("travel conversations", "workplace introductions", "storytelling practice", "pronunciation skills"), "spoken language", "printed activity cards", "notebook", "respond naturally when a conversation takes an unexpected direction", "changes the partners regularly so learners hear more than one speaking style"),
    ("Reedwater Outdoor Centre", ("paddle control", "river navigation", "rescue practice", "journey planning"), "canoeing", "boats and buoyancy aids", "towel", "make safe decisions before setting out rather than relying on speed", "starts each technique on the bank before moving onto sheltered water"),
    ("Northgate Music Rooms", ("rhythm foundations", "ensemble playing", "song arrangement", "stage preparation"), "group music", "practice instruments", "pencil", "listen to other players while maintaining a steady part", "records a short rehearsal and lets the group compare two attempts"),
    ("Orchard Community Kitchen", ("seasonal soups", "bread shaping", "vegetarian lunches", "food preservation"), "practical cooking", "ingredients and kitchen utensils", "container", "plan the preparation so all parts of a meal are ready together", "asks pairs to explain the order of their work before they begin"),
    ("Hilltop Sky Club", ("telescope basics", "lunar observing", "star navigation", "night photography"), "astronomy", "telescopes and reference charts", "jacket", "find a target independently before looking at a detailed photograph", "uses a large indoor model when clouds prevent a clear view outside"),
    ("Market Street Camera School", ("portrait lighting", "street composition", "close-up photography", "image selection"), "photography", "tripods and studio lights", "camera", "explain why one image communicates more clearly than another", "shows an unsuccessful photograph alongside an improved version"),
    ("Greenfield Learning Garden", ("seed sowing", "compost care", "container planting", "winter pruning"), "gardening", "hand tools and growing materials", "boots", "choose a technique to suit the conditions rather than copying a calendar", "works with two contrasting beds so learners can compare the results"),
    ("Westhaven Volunteer School", ("visitor welcome", "event support", "archive sorting", "community interviews"), "volunteering", "training packs and name badges", "notebook", "recognise when to solve a problem and when to ask a supervisor", "uses short role plays based on common questions from visitors"),
    ("Millbridge Textile Room", ("visible mending", "pattern cutting", "natural dyeing", "machine stitching"), "textile work", "fabric samples and sewing equipment", "scissors", "produce a durable finish while keeping wasted material to a minimum", "passes round finished samples that learners can inspect from both sides"),
    ("Coastview Wood School", ("joint making", "box construction", "surface finishing", "furniture repair"), "woodwork", "timber and bench tools", "apron", "measure and check a joint before removing more material", "models the checking process aloud instead of only showing the finished item"),
    ("Brookside Theatre Lab", ("character building", "improvised scenes", "voice projection", "stage movement"), "drama", "scripts and simple props", "water", "react to a partner rather than memorising a single fixed response", "asks a pair to perform the same scene with two different intentions"),
    ("Lakeside Navigation School", ("map symbols", "route planning", "compass skills", "weather decisions"), "outdoor navigation", "maps and compasses", "boots", "explain a route choice using distance and the shape of the land", "sets a short route with more than one reasonable solution"),
    ("Fairview Digital Workshop", ("photo organisation", "spreadsheet basics", "accessible documents", "online presentations"), "digital skills", "laptops and practice files", "notebook", "complete a useful task without remembering every menu name", "asks learners to repeat a process on a fresh example rather than copy clicks"),
    ("Elm Court Print Studio", ("block printing", "screen preparation", "poster layout", "colour registration"), "printmaking", "paper and printing inks", "apron", "spot alignment problems before producing several copies", "prints one deliberately faulty example and discusses how to correct it"),
    ("Southbank Dance Rooms", ("partner timing", "folk sequences", "creative movement", "performance practice"), "dance", "music and practice space", "water", "keep the movement comfortable while responding to a changing rhythm", "teaches a sequence without music before adding the full rhythm"),
    ("Old Wharf Model Club", ("model bridges", "scale scenery", "simple mechanisms", "display design"), "model making", "card and small construction tools", "ruler", "test the strength of a design before adding decorative details", "has learners compare two small prototypes built with the same materials"),
    ("Stonewell Nature School", ("bird identification", "pond observation", "tree recording", "wildlife sketching"), "nature observation", "field guides and magnifiers", "notebook", "describe what is visible before deciding on an identification", "returns to the same observation point to distinguish a pattern from a chance sighting"),
    ("Meadow House Repair Cafe", ("lamp inspection", "zip replacement", "chair restoration", "toy mechanisms"), "household repair", "tools and practice objects", "gloves", "decide whether an object can be repaired safely before taking it apart", "keeps a record of each test so learners can explain their final decision"),
]

# Venue, former use, reason for route change, eight destinations, purpose, exhibit.
_VENUES = [
    ("Larch Valley Discovery Park", "fruit nursery", "visitors could not reach the north end after rain", ("Seed room", "Tool store", "Children's garden", "Bird hide", "Glasshouse", "Workshop", "Cafe", "Information office"), "restoring local apple varieties", "young trees that carry two different varieties on one trunk"),
    ("Iron Quay Heritage Centre", "freight depot", "delivery vehicles and visitors were using the same route", ("Ticket desk", "Signal room", "Engine shed", "Model railway", "Archive", "Learning room", "Cafe", "Repair workshop"), "recording the memories of former railway workers", "a working model whose signals can be changed by visitors"),
    ("Seabrook Marine Centre", "lifeboat station", "a steep section was difficult for wheelchair users", ("Reception", "Shell gallery", "Touch pool", "Lecture room", "Boat exhibit", "Research room", "Cafe", "Observation deck"), "explaining how shore habitats change with the tide", "a wall display showing the same shore at four tide levels"),
    ("Birch Lane Arts Yard", "furniture factory", "old signs sent groups through an active workshop", ("Welcome desk", "Print room", "Textile room", "Sculpture court", "Small theatre", "Gallery", "Cafe", "Materials store"), "bringing artists and first-time visitors together", "unfinished work showing the decisions behind the final pieces"),
    ("Copper Hill Science Gardens", "reservoir compound", "school groups needed a route clear of maintenance equipment", ("Reception", "Water lab", "Weather station", "Energy house", "Sound garden", "Workshop", "Cafe", "Exhibition hall"), "making everyday measurements easier to understand", "two identical model houses with different roof materials"),
    ("Riverside Sports Village", "market garden", "runners and arriving families kept crossing one another", ("Reception", "Equipment desk", "Climbing room", "Training hall", "Cycle store", "First-aid room", "Cafe", "Changing room"), "helping beginners try an unfamiliar activity", "adjustable practice equipment for different age groups"),
    ("Maple Court History Park", "military store", "the surface beside the old entrance had become uneven", ("Ticket office", "Bakery", "Schoolroom", "Weaving room", "Farm display", "Photo archive", "Cafe", "Costume room"), "showing the ordinary routines of earlier residents", "reproductions of household objects visitors can handle"),
    ("Estuary Wetland Reserve", "gravel works", "the busiest path disturbed birds near the nesting pools", ("Visitor office", "North hide", "Reed hide", "Pond lab", "Equipment store", "Education room", "Cafe", "Viewing shelter"), "comparing restored wetlands with older areas", "water-level markers visitors can check on return visits"),
    ("Ashfield Community Farm", "dairy farm", "farm machinery needed a separate access lane", ("Welcome room", "Seed library", "Animal shelter", "Orchard room", "Tool barn", "Teaching kitchen", "Farm shop", "Workshop"), "connecting food production with practical skills", "small growing plots managed by neighbourhood groups"),
    ("Clocktower Design Museum", "post office", "the earlier route made visitors double back repeatedly", ("Reception", "Furniture room", "Packaging room", "Drawing studio", "Material lab", "Temporary gallery", "Cafe", "Study room"), "showing how objects are improved through testing", "early prototypes beside the products they became"),
    ("Pine Ridge Outdoor Campus", "forestry station", "the lower track became too muddy for group arrivals", ("Reception", "Map room", "Boot store", "Climbing shed", "Safety room", "Equipment repair", "Dining room", "Meeting room"), "teaching groups to plan before outdoor activities", "a relief model of the valley with alternative routes"),
    ("Haven Street Film Centre", "bus garage", "the entrance opened onto a busy loading area", ("Ticket desk", "Small cinema", "Editing room", "Sound studio", "Camera room", "Archive", "Cafe", "Workshop"), "exploring work before and after filming", "one short scene with several different soundtracks"),
    ("Watermill Learning Centre", "flour mill", "a damaged bridge could no longer carry large groups", ("Reception", "Wheel room", "Grain store", "Bread kitchen", "River gallery", "Workshop", "Cafe", "Records room"), "tracing connections between a river and a local industry", "a transparent model showing the mill machinery"),
    ("Hillcrest Music Campus", "boarding school", "rehearsal rooms needed a quieter approach route", ("Welcome desk", "Piano room", "Drum studio", "Listening room", "Instrument store", "Small hall", "Cafe", "Recording room"), "helping visitors recognise how an ensemble is organised", "a recording replayed with one instrument removed"),
    ("Quarry Edge Sculpture Park", "stone quarry", "the old path passed too close to loose rock", ("Ticket office", "Stone workshop", "Metal studio", "Drawing room", "Model gallery", "Rest shelter", "Cafe", "Education room"), "showing how artists respond to a landscape", "small models with photographs of the much larger works"),
    ("Beechwood Sustainable Homes Centre", "builders' yard", "demonstrations were blocked by delivery vans", ("Reception", "Roof display", "Window room", "Water room", "Materials lab", "Advice room", "Cafe", "Workshop"), "comparing practical changes householders can make", "transparent wall sections showing the building layers"),
    ("Rosebank Textile Museum", "wool warehouse", "visitors with walking aids found the old ramp too narrow", ("Welcome desk", "Fibre room", "Dye room", "Loom gallery", "Pattern room", "Repair room", "Cafe", "Archive"), "following cloth from raw fibre to a finished item", "the same pattern woven with different threads"),
    ("South Marsh Ecology Station", "pumping station", "the entrance path flooded during high water", ("Reception", "Water lab", "Sample store", "Map room", "Field-equipment room", "Lecture room", "Cafe", "Observation room"), "showing how repeated measurements reveal change", "a series of water samples photographed under the same light"),
    ("Cedar Lane Community Studios", "printing works", "deliveries needed separation from children's sessions", ("Welcome room", "Dance studio", "Radio room", "Pottery room", "Story room", "Computer room", "Cafe", "Exhibition room"), "giving residents somewhere to share skills and stories", "an exhibition made from objects lent by local families"),
    ("Greyhaven Transport Collection", "tram depot", "the old route crossed the demonstration track", ("Ticket office", "Bicycle gallery", "Tram room", "Map archive", "Model workshop", "Engine gallery", "Cafe", "Learning room"), "comparing the needs of passengers and service operators", "timetables showing changes to one route over several decades"),
]

# Study, four distinct interventions, participants, outcome, operational definition,
# confound, substantive observation, proposed next study.
_PROJECTS = [
    ("finding rooms in a university library", ("colour-coded signs", "floor arrows", "a pocket map", "a digital entrance display"), "visitors", "route errors", "the number of wrong turns", "familiarity", "the quieter route was not always the shortest", "a delayed test in an unfamiliar building"),
    ("reducing queues at a campus cafe", ("a collection counter", "a shorter menu board", "advance order slips", "a queue boundary"), "customers", "waiting time", "minutes between joining a queue and receiving an order", "order size", "the busiest period had the greatest variation between customers", "observations on a day with a different menu"),
    ("using shared study rooms", ("booking reminders", "door status displays", "shorter booking slots", "a quiet-session timetable"), "students", "unused bookings", "booked sessions in which nobody arrived", "exam dates", "some people reserved a room as a precaution and never used it", "interviews with people who repeatedly missed a booking"),
    ("improving recycling labels", ("picture labels", "coloured lids", "a room-by-room guide", "a sorting demonstration"), "householders", "sorting errors", "items put in a container intended for another material", "packaging", "confidence in sorting was higher than actual accuracy", "a test using unfamiliar packaging"),
    ("reading bus service information", ("a route strip", "a shelter map", "a delay explanation", "a destination display"), "passengers", "planning accuracy", "journeys planned with the correct change of bus", "local knowledge", "people noticed a sign without understanding its key symbol", "a follow-up with people who had never used the route"),
    ("exploring a museum", ("a themed route", "shorter labels", "a child-height display", "a question trail"), "visitors", "return visits", "returns to an exhibit already seen during the same visit", "group size", "a longer visit did not necessarily include more exhibits", "a comparison between individual visitors and families"),
    ("sharing neighbourhood tools", ("a reminder card", "a condition checklist", "a collection timetable", "a beginner demonstration"), "borrowers", "late returns", "tools returned after the agreed time", "travel distance", "people hesitated to borrow equipment they could not name", "interviews with residents who had never borrowed tools"),
    ("learning vocabulary from recordings", ("spaced listening", "picture prompts", "paired retelling", "self-recorded examples"), "learners", "delayed recall", "target words remembered a week after practice", "prior knowledge", "immediate success did not guarantee recall a week later", "a second test using words from a different topic"),
    ("reducing unnecessary printing", ("a page preview", "a duplex reminder", "an allowance display", "an annotation workshop"), "office workers", "discarded pages", "printed sheets left unused beside the machine", "document length", "people printed less when they could inspect the layout first", "a trial during a period with longer reports"),
    ("using unfamiliar campus spaces", ("a walking tour", "peer directions", "a landmark booklet", "an interactive map"), "new students", "navigation confidence", "confidence ratings before an unaided journey", "previous visits", "several confident students still took inefficient routes", "an unaided navigation task after two weeks"),
    ("planning a community garden", ("a watering rota", "plant labels", "a sign-out board", "a harvest noticeboard"), "garden members", "missed tasks", "agreed jobs unfinished at the end of a week", "weather", "a task was more likely to be finished when one person accepted it", "a trial during a busy growing period"),
    ("reading exhibition captions", ("short sentences", "larger type", "question headings", "a spoken summary"), "readers", "key-point recall", "main ideas recalled without rereading a caption", "reading speed", "a caption could be easy to read but difficult to remember", "a comparison using a less familiar topic"),
    ("organising volunteer shifts", ("a shared calendar", "a reminder message", "a buddy system", "a handover sheet"), "volunteers", "missed handovers", "shift changes without the necessary information", "shift length", "enthusiastic volunteers sometimes accepted too much work", "interviews after the busiest annual event"),
    ("water use in a residence", ("a usage graph", "a tap reminder", "a team challenge", "a leak-reporting card"), "residents", "daily consumption", "litres used per resident per day", "occupancy", "a fall in total use could reflect fewer residents", "a comparison adjusted for overnight occupancy"),
    ("following instructions for a craft task", ("numbered photographs", "a demonstration", "a completed example", "a checklist"), "beginners", "assembly errors", "steps that had to be undone and repeated", "experience", "a polished example did not show the order of work", "a task involving different materials"),
    ("choosing a walking route", ("gradient symbols", "time estimates", "surface photographs", "rest-point markers"), "walkers", "route suitability", "routes matching the walker's stated needs", "fitness", "the shortest route was not always the easiest", "a comparison in wet rather than dry conditions"),
    ("using gallery audio guides", ("shorter tracks", "themed playlists", "visible track numbers", "optional questions"), "listeners", "track completion", "recordings heard to the end", "background noise", "listeners stopped some tracks because their group moved on", "a trial with people visiting alone"),
    ("organising community repair events", ("appointment slots", "fault cards", "a triage desk", "a parts catalogue"), "attendees", "repeat explanations", "times a visitor described the same fault", "fault complexity", "shorter queues did not always mean more repairs", "a comparison between simple and complicated repairs"),
    ("learning to read graphs", ("annotated examples", "matching activities", "spoken descriptions", "error-finding tasks"), "trainees", "interpretation accuracy", "descriptions correctly identifying the main trend", "numeracy", "learners could read individual values but miss the main pattern", "a test using an unfamiliar graph format"),
    ("searching a local-history website", ("topic tags", "a date filter", "a visual timeline", "a plain-language search box"), "users", "search success", "searches that found the requested record without help", "typing speed", "people used everyday descriptions instead of formal archive terms", "interviews with users researching their own family records"),
]

_NAMES = ("Ellis", "Marlow", "Kendall", "Norton", "Sawyer", "Bennett", "Palmer", "Fletcher", "Hollis", "Merritt", "Lennox", "Barlow", "Turner", "Whitfield", "Riley", "Walton", "Keating", "Dawson", "Rowley", "Sutton")
_DAYS = ("Tuesday", "Thursday", "Saturday", "Sunday")
_TIMES = ("9:30", "10:15", "14:00", "18:30")
_SPOKEN_TIMES = ("half past nine in the morning", "quarter past ten in the morning", "two o'clock in the afternoon", "half past six in the evening")


def _completion(text, answer, explanation, limit=2):
    words = "ONE WORD" if limit == 1 else "TWO WORDS"
    # Number words are valid short answers too. Keep aliases narrow and honour
    # the question's word limit: twenty-one is one word; twenty one is two.
    aliases = [str(answer)]
    if type(answer) is int and 0 <= answer <= 99:
        small = ("zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen")
        tens = ("", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety")
        if answer < 20:
            aliases.append(small[answer])
        else:
            decade, unit = divmod(answer, 10)
            written = tens[decade] + ("-" + small[unit] if unit else "")
            aliases.append(written)
            if unit and limit >= 2:
                aliases.append(written.replace("-", " "))
    return {"type": "completion", "text": text + f" Write NO MORE THAN {words} AND/OR A NUMBER.", "answer": "/".join(aliases), "explanation": explanation, "max_words": limit}


def _mcq(text, correct, distractors, explanation, seed):
    options = list(distractors)
    position = seed % 3
    options.insert(position, correct)
    return {"type": "mcq", "text": text, "options": options, "answer": "ABC"[position], "explanation": explanation}


def _line(speaker, text):
    return {"speaker": speaker, "text": text}


def _part_one(book, variant):
    centre, courses, subject, supplied, bring, objective, method = _SERVICES[book - 1]
    course = courses[variant]
    surname = _NAMES[(book + variant * 3) % len(_NAMES)]
    day = _DAYS[(book + variant) % 4]
    ti = (book + variant * 2) % 4
    fee = 28 + book * 2 + variant * 5
    places, deadline = 6 + ((book + variant) % 4) * 2, 3 + variant
    teacher = ("Priya", "Helen", "Owen", "Samira")[(book + variant) % 4]
    caller, advisor = ("Alex", "Ruth") if variant % 2 == 0 else ("Mina", "David")
    reasons = (
        ("gain confidence before practising alone", "I have watched demonstrations, but I stop whenever something does not work exactly as it did in the video. I want enough confidence to practise on my own afterwards", "get a certificate for a job", "enter a competition immediately"),
        ("learn a method to share with a community group", "I help with a small community group. Nobody expects me to become an expert, but I want to learn a reliable method that I can explain to the others", "buy equipment for a business", "train for a professional qualification"),
        ("correct habits developed while learning alone", "I have been experimenting by myself. I can finish a simple task, but I suspect I have developed habits that make it harder than it needs to be", "prepare a lesson for children", "join an advanced competition team"),
        ("return to an activity after a long break", "I tried this years ago and enjoyed it, but I have hardly done any since. I would like a gentle return before committing to a regular programme", "replace a cancelled school course", "meet a requirement for a new job"),
    )
    reason, speech, wrong1, wrong2 = reasons[variant]
    script = [
        _line(advisor, f"Good morning, {centre}. This is {advisor} at the course desk. Are you calling about an existing booking, or would you like help choosing a session?"),
        _line(caller, f"A new booking, please. My first name is {caller}, and my surname is {surname}. I tried the online list last night, but I could not tell which session would suit someone with fairly limited experience."),
        _line(advisor, "I can help. Before I open the form, could you spell your surname? We use it to find a booking if an email does not arrive, and some names sound rather similar over the telephone."),
        _line(caller, f"Of course. It is {' - '.join(surname.upper())}. {surname}. My neighbour recommended your centre because the groups were small enough for everyone to ask questions."),
        _line(advisor, f"That is what we aim for. The programme is about {subject}. There are four sessions, but they are separate introductions, not levels that must be taken in order. I would suggest {course}. The title describes the main activity, and no previous course is required."),
        _line(caller, f"That sounds more useful than {courses[(variant+1)%4]}, which was the one I initially noticed. Let us book {course}. I would rather understand one activity properly than rush through several things. Which day is it?"),
        _line(advisor, f"The next session is on {day}. The leaflet lists a different day, but that was the previous programme. Follow the new confirmation. It begins at {_SPOKEN_TIMES[ti]}. Arriving ten minutes early gives us time to show you where to leave your things."),
        _line(caller, "That should work. I can arrange the rest of my day around it. I also saw two prices and was not sure whether one was only for people who already belonged to the centre."),
        _line(advisor, f"The usual fee is {fee+14} pounds. The introductory rate is {fee} pounds, and that is the total you pay. It includes {supplied}. There is no membership charge, and nobody has to buy equipment from us afterwards."),
        _line(caller, "Good, I would prefer to try it before buying anything. How many people work with the instructor? I find it difficult to follow when everyone is trying to watch the same thing from a distance."),
        _line(advisor, f"We limit this session to {places} participants. That is a firm maximum, even if friends ask to join together. The instructor moves around the group. You will not spend the whole time listening to a talk; everyone practises and can ask questions."),
        _line(caller, "Do I need to bring anything? I have some old equipment at home, but I am not sure it is appropriate, and I would prefer not to carry a heavy bag unnecessarily."),
        _line(advisor, f"The item we ask you to bring is {bring}. We provide specialised equipment and materials. If you want to ask about something at home, a photograph is usually easier to discuss than bringing the whole object."),
        _line(caller, f"That is straightforward. To explain what I hope to get from the session: {speech}. I am not looking for a formal qualification at this stage."),
        _line(advisor, f"Then this is a suitable starting point. The practical aim is to {objective}. Our instructor, {teacher}, {method}. You work through an example yourself, with time to correct it before moving on."),
        _line(caller, "Will the instructor look at what each person has done, or do we compare our results with a picture at the end? I learn most when someone explains the reason for an adjustment."),
        _line(advisor, f"You receive individual comments on your work. {teacher} explains one improvement to practise, rather than just giving a score. There is a printed reminder to take away, but it does not replace that personal discussion."),
        _line(caller, "Excellent. My final question concerns cancellation. My work sometimes changes at short notice, so I need to know the deadline before making a booking."),
        _line(advisor, f"For a full refund, contact us at least {deadline} days before the session. Later than that, we offer a transfer if another date has space, but a refund is no longer guaranteed. The email gives the same deadline."),
        _line(caller, "Thank you. Please reserve the place and send the confirmation. I will check the day, start time and spelling of my name before completing payment."),
        _line(advisor, f"Certainly. I have reserved {course}. The email contains a link to confirm the place, and the reservation stays open until tomorrow evening. We look forward to meeting you."),
    ]
    time_answers = (
        "9:30/9.30/09:30/09.30/9:30am/9.30am/09:30am/09.30am/9:30 am/9.30 am/09:30 am/09.30 am",
        "10:15/10.15/10:15am/10.15am/10:15 am/10.15 am",
        "14:00/14.00/2:00/2.00/02:00/02.00/2:00pm/2.00pm/02:00pm/02.00pm/2:00 pm/2.00 pm/02:00 pm/02.00 pm/2pm/2 pm/two/two pm",
        "18:30/18.30/6:30/6.30/06:30/06.30/6:30pm/6.30pm/06:30pm/06.30pm/6:30 pm/6.30 pm/06:30 pm/06.30 pm",
    )
    questions = [
        _completion("Booking form: the caller's surname is ___.", surname, f"The caller states and spells {surname}.", 1),
        _mcq("Which session does the caller choose?", course, [courses[(variant+1)%4], courses[(variant+2)%4]], f"The caller chooses {course}, after mentioning another session.", book+variant),
        _completion("The new session takes place on ___.", day, f"The advisor confirms {day}; the old leaflet is out of date.", 1),
        _completion("The session begins at ___.", time_answers[ti], f"The start is {_SPOKEN_TIMES[ti]}, not the earlier arrival time."),
        _completion("The introductory fee is £___.", fee, f"The fee is £{fee}; £{fee+14} is the usual rate.", 1),
        _completion("Maximum number of participants: ___.", places, f"The firm maximum is {places}.", 1),
        _completion("The caller is asked to bring ___.", bring, f"The required personal item is {bring}; specialised equipment is provided.", 1),
        _mcq("What is the caller's main reason for attending?", reason, [wrong1, wrong2], f"The caller's stated aim is to {reason}.", book+variant+1),
        _mcq("How will the instructor help each learner?", "By giving individual comments on their work", ["By awarding a formal qualification", "By replacing practice with a recorded lecture"], "Learners receive personal comments and an improvement to practise.", book+variant+2),
        _completion("Full-refund cancellations must be at least ___ days before the session.", deadline, f"The refund deadline is {deadline} days before the session.", 1),
    ]
    return {"title": "Part 1 — Course enquiry", "context": f"You will hear {caller} and {advisor} arranging a {subject} session at {centre}. Questions 1–10 follow the conversation.", "script": script, "questions": questions}

_MAP_DIRECTIONS = {
    "A": "at the far northern end, on the west side of the main path",
    "B": "at the far northern end, on the east side of the main path",
    "C": "on the west side, the second building down from the northern end",
    "D": "on the east side, the second building down from the northern end",
    "E": "on the west side, the second building you reach when walking north from the entrance",
    "F": "on the east side, the second building you reach when walking north from the entrance",
    "G": "immediately on your left when you enter from the south and face north",
    "H": "immediately on your right when you enter from the south and face north",
}


def _map_svg(title):
    pieces = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 680 550" role="img" aria-labelledby="listening-map-title listening-map-description">',
        f'<title id="listening-map-title">{escape(title)}</title>',
        '<desc id="listening-map-description">A site plan with a south entrance and a north to south main path. Four pairs of buildings stand beside the path. From north to south: A and B, C and D, E and F, G and H. The western building in each pair is listed first.</desc>',
        '<rect x="15" y="15" width="650" height="520" rx="12" fill="#f8fafc" stroke="#94a3b8"/>',
        f'<text x="340" y="44" text-anchor="middle" font-size="16" font-weight="600" fill="#0f172a">{escape(title)}</text>',
        '<path d="M340 500V82" stroke="#cbd5e1" stroke-width="34"/>',
        '<text x="340" y="523" text-anchor="middle" font-size="15" fill="#0f172a">SOUTH ENTRANCE</text>',
        '<path d="M638 105V67 M628 79L638 65L648 79" fill="none" stroke="#0f172a" stroke-width="3"/>',
        '<text x="638" y="121" text-anchor="middle" font-size="14" fill="#0f172a">N</text>',
        '<text x="340" y="80" text-anchor="middle" font-size="12" fill="#475569">North end</text>',
        '<text x="340" y="281" text-anchor="middle" font-size="11" fill="#475569" transform="rotate(-90 340 281)">Main path</text>',
    ]
    for index, letter in enumerate("ABCDEFGH"):
        row, side = divmod(index, 2)
        x, y = (68 if side == 0 else 432), 104 + row*92
        edge = x+180 if side == 0 else x
        pieces.append(f'<path d="M340 {y+32}H{edge}" stroke="#cbd5e1" stroke-width="13"/>')
        pieces.append(f'<rect x="{x}" y="{y}" width="180" height="64" rx="5" fill="#e0f2fe" stroke="#0369a1" stroke-width="2"/>')
        pieces.append(f'<text x="{x+90}" y="{y+40}" text-anchor="middle" font-size="25" font-weight="700" fill="#075985">{letter}</text>')
    pieces.append('</svg>')
    return "".join(pieces)


def _part_two(book, variant):
    name, original_use, changed, destinations, purpose, exhibit = _VENUES[(book+variant*3-1) % 20]
    # Multiplication by an odd number permutes all eight map positions.
    step = (1, 3, 5, 7)[variant]
    mapping = {place: "ABCDEFGH"[(index*step+book+variant) % 8] for index, place in enumerate(destinations)}
    minutes = (12, 15, 18, 20)[variant]
    activity_day = ("Wednesday", "Friday", "Saturday", "Sunday")[(book+variant) % 4]
    guide = ("Leila", "Marcus", "Helen", "Tariq")[variant]
    script = [
        _line(guide, f"Welcome to {name}. Before you explore, I will give you a short introduction lasting {minutes} minutes. You can sit on the benches for this, and afterwards you can choose how long to spend in each area. We do not expect everybody to follow a single guided route."),
        _line(guide, f"The site has had several lives. Before it became a visitor centre, it was a {original_use}. We have retained the pattern of separate buildings, although their uses have changed. People sometimes assume the buildings were specially constructed for the present displays, but that is not the case. Photographs in the entrance area show how different the site once looked."),
        _line(guide, f"Our main project this year concerns {purpose}. One feature worth looking out for is {exhibit}. You do not need specialist knowledge to enjoy the displays. Wherever possible, we show the choices people made and what they learned from them, rather than presenting a finished result without any explanation."),
        _line(guide, f"Some returning visitors will notice a new approach path. We changed it because {changed}. The aim was to solve that specific access problem. The site has not become larger, and the buildings have not been renumbered. If you brought an old route leaflet, please put it away and use the plan we have given you today."),
        _line(guide, "Now look at that plan. The entrance is at the bottom, which is the south. A broad path runs straight north, with four buildings on either side. When you face north from the entrance, west is on your left and east is on your right. The letters identify buildings, not the order of a guided tour. You may move between any of them using the short connecting paths."),
    ]
    uses = (
        "This is a useful starting point, because the staff can explain the day's programme and tell you which activities have limited places.",
        "The display here rewards a close look. Do not hurry past the smaller examples; they explain how the larger object was made or used.",
        "You can spend longer here if the subject interests you. The introductory panels are short, with more detailed information available beside them.",
        "This room is not on your answer list, but I mention it because people sometimes confuse its doorway with the neighbouring one.",
        "There is usually a member of the team here to answer questions. If that person is helping a group, you are welcome to look around while you wait.",
        "Some activities here begin at fixed times. Check the notice beside the door before joining a session that has already started.",
        "This is a convenient place to take a break. There is no need to rush back to the entrance between activities.",
        "This final building is open today, although it is sometimes used for staff preparation. The sign on the door always gives the current arrangement.",
    )
    for place, extra in zip(destinations, uses):
        letter = mapping[place]
        script.append(_line(guide, f"The {place.lower()} is {_MAP_DIRECTIONS[letter]}. {extra}"))
    script.extend([
        _line(guide, "A few practical details will help you plan the rest of your visit. Your ticket allows you to leave and return later on the same day. Keep it with you if you go out for lunch. It does not cover another date, and it does not include purchases from the shop. We make this clear because some visitors mistake it for an annual membership."),
        _line(guide, f"A special demonstration takes place every {activity_day}. It is included in admission, but the room has a fixed capacity, so collect a place card before it begins. The demonstration is designed for adults and older children together; you do not have to book a separate family session."),
        _line(guide, "If you become separated from your companions, return to the south entrance. Staff there can help you meet again. Please also tell a member of staff if any part of the route is difficult for you. We can explain an alternative, and your comments help us improve the visit. You are now free to start exploring."),
    ])
    questions = [
        _completion("The introduction will last ___ minutes.", minutes, f"The guide gives {minutes} minutes as the length of the introduction.", 1),
        _mcq("What was the site's earlier use?", original_use, ["a purpose-built visitor centre", "a public hospital"], f"The guide identifies the site's earlier use as a {original_use}.", book+variant),
        _mcq("Why was the approach route changed?", changed[0].upper()+changed[1:], ["The site had doubled in size", "All the buildings had been renumbered"], f"The stated reason is that {changed}.", book+variant+1),
    ]
    for idx in (0, 1, 2, 4, 5):
        place = destinations[idx]
        letter = mapping[place]
        questions.append({"type": "matching", "text": f"Label the plan: {place}. Choose the correct letter, A–H.", "options": [f"{v}. Building {v}" for v in "ABCDEFGH"], "answer": letter, "explanation": f"The {place.lower()} is {_MAP_DIRECTIONS[letter]}, which is building {letter} on the plan."})
    questions.extend([
        _mcq("What does the ticket allow visitors to do?", "Leave and return on the same day", ["Return free on another date", "Take shop items without paying"], "The guide says the ticket permits re-entry on the same day only.", book+variant+2),
        _completion("The special demonstration is held every ___.", activity_day, f"The guide states that demonstrations take place every {activity_day}.", 1),
    ])
    return {
        "title": "Part 2 — Visitor orientation and plan", "context": f"You will hear an orientation talk at {name}. Answer Questions 11–20. Use the site plan for Questions 14–18.",
        "script": script, "questions": questions,
        "diagram_svg": _map_svg(name),
        "diagram_description": "Plan orientation: north is at the top and the entrance is at the south. A main path runs north–south. Four pairs of buildings stand beside it. From north to south the pairs are A/B, C/D, E/F and G/H; the first letter in each pair is on the west (left) side. All buildings connect to the main path.",
    }


def _part_three(book, variant):
    topic, interventions, people, outcome, measure, confound, observation, followup = _PROJECTS[(book+variant*7-1) % 20]
    intervention = interventions[variant]
    sample = 36+book*2+variant*6
    intended = sample+18
    deadline = ("Monday", "Tuesday", "Thursday", "Friday")[(book+variant)%4]
    first, second = (("Maya", "Jonas"), ("Sofia", "Ben"), ("Nadia", "Oliver"), ("Anika", "Leo"))[variant]
    # Each variant has a different recruitment problem, design and interpretation.
    recruitment = (
        ("volunteers already interested in the subject", "We recruited through a specialist mailing list. That was convenient, but it mainly reached people who were already interested in the subject. We cannot pretend they represent everyone who might use the service", "people living far from the study site", "people with professional research experience"),
        ("people available during the daytime", "We collected names only during the day. People who were working at that time could not join, so the group may not represent evening users. The number is respectable, but the timing of recruitment is a limitation", "people working evening shifts", "people who had completed the task before"),
        ("people already familiar with the location", "We asked people who were already at the location. Newcomers were much less likely to see the invitation. We therefore have a group with more local familiarity than the wider population", "people visiting the area for the first time", "people with professional research experience"),
        ("people confident about using an online form", "Our invitation required an online reply. People who were less comfortable with an online form could easily have ignored it. The participants may therefore be more confident with technology than other potential users", "people with professional research experience", "people who preferred paper forms"),
    )[variant]
    recruitment_answer, recruitment_speech, rec_wrong1, rec_wrong2 = recruitment
    design = (
        ("observe the same people before and after the change", "compare a different group without recording their starting point", "ask people to predict their own improvement", "We followed the same people before and after introducing the change. That gives us a record of each person's starting point, although simply repeating an activity can also affect the result"),
        ("compare two groups doing the same task", "allow each participant to choose a different task", "use interviews without any task observations", "We compared two groups doing the same task. One group used our intervention and the other used the existing arrangement. We checked their starting experience rather than assuming that two equally sized groups must be equivalent"),
        ("alternate two arrangements across comparable sessions", "change several features at once in every session", "use one unusually busy session as the entire comparison", "We alternated the new arrangement and the usual arrangement across comparable sessions. We did not change several features at once. Keeping a record of the session conditions helps us notice whether something else changed with the arrangement"),
        ("combine task observations with brief interviews", "replace observed behaviour with confidence ratings alone", "omit anyone whose comments disagree with the counts", "We combined task observations with brief interviews. The observations show what happened, while the interviews may help explain why. Neither source should be used to erase inconvenient evidence from the other"),
    )[variant]
    correct_design, design_wrong1, design_wrong2, design_speech = design
    script = [
        _line(first, f"We need to finalise our presentation on {topic}. I have put the tables together, but I want to make sure our explanation follows the evidence. Why did we settle on {intervention} rather than one of the other possibilities?"),
        _line(second, f"Because it was something the organisation could realistically try with its existing resources. We initially discussed a much larger redesign, but it would have required changes outside our control. {intervention.capitalize()} gave us a practical question that we could investigate within the term."),
        _line(first, f"That should be clear on the first slide. We originally hoped for {intended} {people}, but some could not attend. The number who completed the whole study was {sample}. I have removed the incomplete records from the comparison rather than counting them as if they had finished."),
        _line(second, f"Good. We should explain how that final group was recruited. {recruitment_speech}. That matters more than simply saying the sample was smaller than planned."),
        _line(first, "Agreed. I will put the recruitment limitation beside the description of the group, where people can see it before they read the results. What do we say about our research design? We need to explain it without filling the slide with technical language."),
        _line(second, design_speech),
        _line(first, f"We measured {outcome}, which we defined as {measure}. Keeping that definition fixed helped us compare the observations. At first we were both recording things slightly differently, so we tested the form together and agreed what counted before the main study."),
        _line(second, f"We also recorded {confound}. That could influence the result independently of {intervention}. We did not simply assume it was identical for everyone. It belongs in the methods section, even though it was not the main subject of the project."),
        _line(first, f"One result worth discussing is that {observation}. It is more informative than saying people liked the new arrangement. It also shows why we needed a defined measure rather than relying on a general impression."),
        _line(second, "Yes. We should present that observation as a finding from this group, not a universal rule. The tables show a pattern, but they do not prove that every person would respond in the same way. People may ask us to explain that difference during the questions."),
        _line(first, "I was about to write that the intervention caused all of the improvement. On reflection, that is stronger than our design allows. We cannot separate every possible influence, and it would be misleading to ignore the recruitment problem after mentioning it at the start."),
        _line(second, "Exactly. We can say the results support further testing. They do not justify a claim that the intervention will work equally well everywhere. A careful conclusion is more useful than an impressive sentence that the evidence cannot sustain."),
        _line(first, "The observation period was another limitation. We followed the trial for only two weeks. That tells us about an initial response, but it does not tell us whether people would keep using the arrangement after the novelty had disappeared."),
        _line(second, f"For the next stage I suggest {followup}. That directly addresses a question left open by our results. Buying a more expensive computer would not answer it, and simply adding more pictures to our slides would not improve the research design."),
        _line(first, "That gives us a sensible final slide: what we learned, what remains uncertain, and a specific next study. I will keep the raw numbers beside the chart so nobody has to estimate them from the height of a bar."),
        _line(second, f"And remember that the presentation is now on {deadline}. The timetable was revised after another group changed sessions. We should rehearse once before then, with you explaining the methods and me discussing the results, so we do not repeat one another."),
        _line(first, "Good plan. I will send the revised slides this evening. Please check that the labels match the measurement definition and that every conclusion points back to something we actually observed."),
        _line(second, "I will. Let us also keep a note of the decisions we rejected. If someone asks why we did not use a different method, we can explain the practical reason without pretending that our choice was the only possible one."),
    ]
    questions = [
        _mcq("Why did the students select this intervention?", "It could be tried with resources already available", ["It required a complete redesign of the organisation", "It was guaranteed to produce a positive result"], "They chose a practical intervention within their resources and term, after rejecting a larger redesign.", book+variant),
        _completion("Number who completed the whole study: ___.", sample, f"{sample} completed it; {intended} was the original target.", 1),
        _mcq("Which people may be over-represented in the sample?", recruitment_answer, [rec_wrong1, rec_wrong2], recruitment_speech, book+variant+1),
        _mcq("Which design did the students use?", correct_design, [design_wrong1, design_wrong2], design_speech, book+variant+2),
        _completion("A possible additional influence recorded by the students was ___.", confound, f"They specifically record {confound} as a possible influence separate from the intervention."),
        _mcq("Which observation do the students highlight?", observation[0].upper()+observation[1:], ["Every participant behaved in exactly the same way", "General satisfaction was their only evidence"], f"The stated observation is that {observation}.", book+variant+2),
        _mcq("What do the students decide about their conclusion?", "It should support further testing without making a universal claim", ["It proves the intervention will succeed everywhere", "It should omit the recruitment limitation"], "They reject an overly strong causal claim and say the results support further testing.", book+variant),
        _completion("The observation period lasted only ___ weeks.", "2/two", "The trial was followed for only two weeks.", 1),
        _mcq("What next step do they propose?", followup[0].upper()+followup[1:], ["Buying a more expensive computer", "Adding pictures without changing the study"], f"They propose {followup} to address an unanswered question.", book+variant+1),
        _completion("The presentation is now scheduled for ___.", deadline, f"The revised presentation day is {deadline}.", 1),
    ]
    return {"title": "Part 3 — Research project discussion", "context": f"You will hear {first} and {second} preparing a university presentation about {topic}. Answer Questions 21–30.", "script": script, "questions": questions}

# Topic, four different case settings, and eight evidence-linked lecture notes.
# Each note is (answer, note-completion stem, spoken explanation).
_LECTURES = [
    ("cool roofs", ("a bus depot", "a primary school", "a market hall", "a residential block"), [
        ("reflection", "A light roof increases the ___ of sunlight.", "A light roof can reduce heat entering a building by increasing reflection of incoming sunlight. This is a property of the surface, not a promise that every room below it will remain cool. The result depends on the whole building and its surroundings."),
        ("surface", "The first sensor measures the roof's ___ temperature.", "Our first sensor measures the surface temperature of the roof. It does not measure air inside the room. Those two quantities may change differently, so placing the figures side by side without labels would make the comparison difficult to interpret."),
        ("insulation", "The building's ___ must also be recorded.", "The investigators record insulation as well. A thick insulating layer affects how readily heat passes through the roof. Two coatings could appear to perform differently simply because the buildings beneath them have different construction, rather than because one colour is better."),
        ("shade", "A comparison roof should not be in deep ___.", "The comparison roof needs similar exposure to sunlight. A roof under deep shade would be an unfair comparison with an exposed one. Photographs taken at several times help the team identify shadows that might not be obvious during a single visit."),
        ("dust", "A deposit of ___ can reduce a coating's effectiveness.", "Dust can gradually make a coating less reflective. That means performance on the day of installation is not the entire story. A useful investigation checks how the surface changes and records whether any cleaning takes place between one measurement and the next."),
        ("water", "Cleaning is assessed partly by its use of ___.", "The cleaning method matters too. The team records water consumption instead of treating washing as a cost-free action. A maintenance technique may restore some performance while also using resources, and both sides belong in the assessment of a practical system."),
        ("winter", "Evaluation should include the season of ___.", "A complete evaluation includes winter. Reducing solar heat is not equally desirable at every time of year. We therefore avoid taking a favourable summer afternoon as proof of an annual benefit; the seasonal pattern must be considered separately."),
        ("occupants", "Comfort reports are obtained from building ___.", "The occupants provide another kind of evidence. They can describe which rooms are uncomfortable and when, information a roof sensor cannot supply. Their reports are considered alongside measurements, rather than used to replace them or dismissed because they are subjective."),
    ]),
    ("urban rain gardens", ("a library entrance", "a school courtyard", "a supermarket car park", "a neighbourhood square"), [
        ("runoff", "Water arriving from a hard surface is called ___.", "A rain garden receives runoff from a nearby hard surface after rainfall. The word describes water moving across that surface, rather than rain falling directly onto the planting bed. Understanding where it comes from helps explain both its volume and what it carries."),
        ("depression", "The planted area is a shallow ___.", "The planted area forms a shallow depression. Water can gather there temporarily and then drain away. It is not intended to become a permanent ornamental pond, so the design should be judged by how it behaves after rain rather than whether it always contains water."),
        ("soil", "Before construction, the team tests the ___.", "Before construction the team tests the soil. The rate at which water passes through it affects the design. A familiar-looking patch of ground cannot simply be assumed to drain like another site, especially where previous building work has compacted the material."),
        ("inlet", "The point at which water enters is the ___.", "Water enters through an inlet that can be inspected. Locating it clearly makes maintenance much easier. Without that access, a small blockage can be hidden by healthy-looking plants while water follows an unintended route past the garden."),
        ("sediment", "The small settling area traps ___.", "A settling area close to the entrance traps sediment before it reaches the planting bed. This is material carried with the water, not a special fertiliser. The trap must be checked periodically, because collecting material successfully eventually means there is material to remove."),
        ("roots", "Spaces in the growing material are supported by plant ___.", "Plant roots can help maintain spaces in the growing material. However, choosing attractive plants is not a substitute for testing drainage. The planting scheme and the underlying construction need to work together; one cannot reliably correct every weakness in the other."),
        ("overflow", "Very heavy rain is managed through an ___.", "An overflow provides a planned route when a storm exceeds the garden's capacity. This is a normal design feature rather than evidence that the garden has failed. The important question is where surplus water goes and whether that route creates a problem elsewhere."),
        ("litter", "The entrance must be checked regularly for ___.", "Routine inspections remove litter from the entrance. A discarded bag may block a small opening even though the rest of the garden is functioning properly. Nearby residents can report repeated pooling between visits, extending the observations available to the maintenance team."),
    ]),
    ("food drying", ("an orchard cooperative", "a small herb farm", "a vegetable-growing club", "a community food project"), [
        ("moisture", "Drying removes ___ from food.", "Drying reduces moisture in food. It does not mean that food has become sterile, and a classroom demonstration should not be mistaken for a complete food-safety procedure. Here we are examining the physical process and the measurements needed to compare methods."),
        ("slices", "Fruit is prepared as evenly sized ___.", "Fruit is prepared as slices of similar thickness. Otherwise one piece may be ready while another remains wet in the middle. A fair comparison therefore starts before heating: preparation has to be consistent as well as the setting on the equipment."),
        ("airflow", "The trays must permit adequate ___.", "The trays must permit airflow around the food. Simply warming a solid tray is not the same as carrying moisture away from the exposed surfaces. Crowding pieces together can change the result, even when the temperature setting has not been altered."),
        ("temperature", "A thermometer records the ___.", "A thermometer records temperature near the material. Excessive heating may change colour and texture, so a higher setting is not automatically preferable. The team records actual conditions rather than assuming the number on a control dial is the same everywhere inside the dryer."),
        ("mass", "Repeated weighing records changes in sample ___.", "A sample is weighed repeatedly to record its mass as drying progresses. The investigators use the same procedure each time and note any material lost during handling. Otherwise a dropped piece could be mistaken for moisture that has successfully left the sample."),
        ("humidity", "Higher air ___ can slow the process.", "Drying can slow when humidity in the surrounding air rises. That can happen even when the heater setting remains unchanged. Recording air conditions helps explain why two days of apparently identical work do not always produce the same drying curve."),
        ("cooling", "The stage before packing is ___.", "Cooling takes place before packing. Warm material placed immediately in a closed container can lead to condensation. This final stage is easy to overlook if an investigation concentrates only on how quickly a sample reaches its target mass inside the dryer."),
        ("labels", "Batch information is recorded on ___.", "Labels identify each batch and its drying conditions. Later observations are useful only if they can be linked to the correct process. The study therefore follows samples during storage as well, rather than judging every method solely by how the food looks on its first day."),
    ]),
    ("wildlife crossings", ("a suburban road", "a woodland railway", "a canal-side route", "a rural bypass"), [
        ("barrier", "A transport route may form a ___ to movement.", "A transport route may act as a barrier even when few animals are seen trying to cross it. The absence of visible attempts does not establish that the route has no effect. Animals may avoid an area before reaching the edge of the road."),
        ("habitat", "Researchers first map surrounding ___.", "Researchers map suitable habitat on both sides of the route. A crossing is more useful when it connects places animals can actually use. Choosing its position only from the width of the road would ignore what happens before and after an animal crosses."),
        ("tracks", "Soft ground can show animal ___.", "Soft ground can reveal tracks. These provide one source of evidence about approaching animals, although rain and repeated use may make them difficult to distinguish. The team records ground conditions so missing tracks are not automatically interpreted as an absence of activity."),
        ("cameras", "Time-stamped images are obtained using ___.", "Automatic cameras provide time-stamped images. They allow observations without a person remaining beside the crossing all night. Camera position matters, however: equipment aimed badly may miss a small animal or photograph the same approach without showing whether a crossing was completed."),
        ("fencing", "Animals may be guided towards a crossing by ___.", "Approach fencing can guide animals towards a crossing. It needs inspection because a gap may redirect movement somewhere unintended. A structure that works on its opening day is therefore not the end of the project; the guiding features require continuing attention."),
        ("cover", "Vegetation near an entrance can provide ___.", "Vegetation or other cover may make an entrance less exposed for some small animals. This does not mean every species needs the same arrangement. Design decisions should relate to the intended users instead of applying one attractive landscape treatment everywhere."),
        ("season", "Monitoring must cover more than one ___.", "Use is measured in more than one season. Movement can change during the year, so a quiet fortnight does not necessarily establish that a crossing is in the wrong place. Repeated observations provide a better basis for deciding whether alterations are needed."),
        ("individuals", "Photographs may outnumber the actual ___.", "A hundred photographs need not represent a hundred individuals. One animal may return repeatedly, and a camera may take several pictures of one journey. The analysis distinguishes evidence of use from an unsupported claim about the size of a local population."),
    ]),
    ("seed conservation", ("a mountain meadow project", "a coastal nursery", "a botanic garden", "an agricultural heritage group"), [
        ("diversity", "Collection aims to preserve genetic ___.", "The collection aims to preserve diversity within a plant population. Taking all the seeds from one convenient plant would not achieve that aim. Collectors consider where their samples come from and avoid assuming that a large bag automatically represents a population well."),
        ("maturity", "Seeds are checked for ___ before collection.", "Collectors check maturity. Seeds gathered too early may not survive the later process, while waiting too long can mean the seed has already dispersed. The timing of a visit therefore depends on observation of the plants, not only a fixed calendar date."),
        ("location", "Each batch has a record of its source ___.", "Each batch includes a record of its location. The information connects stored material to the population from which it came. A seed without a reliable origin may still grow, but it is less useful for a conservation decision requiring knowledge of that origin."),
        ("cleaning", "Plant fragments are removed during ___.", "Cleaning separates seeds from surrounding plant fragments. This allows the material to be inspected and reduces confusion during weighing and packing. The method must suit the seed, since treating every species as if it had the same size and toughness can damage a collection."),
        ("drying", "For suitable species, cool storage follows controlled ___.", "For species suited to the method, controlled drying comes before cool storage. Not all seeds tolerate the same treatment. A successful procedure for one plant cannot be applied to another simply because the seeds look similar or were gathered from the same landscape."),
        ("packets", "The collection is divided among small ___.", "Small packets allow part of a collection to be tested without repeatedly opening everything. They also help staff keep batches separate. The packaging is accompanied by records, because a neat storage system is of little value if the labels become disconnected from the material."),
        ("germination", "Viability is checked using ___ tests.", "Periodic germination tests examine how many sampled seeds can still produce seedlings. A seed may look unchanged while its ability to grow has declined. Test results are therefore added to a sequence of records rather than replaced each time by the latest number."),
        ("duplicates", "Security is improved by keeping ___ at another site.", "Keeping duplicates at another site reduces dependence on one building and its equipment. It does not remove the need to protect living habitats. Stored material complements conservation in the landscape, where plants continue interacting with other organisms and changing conditions."),
    ]),
    ("acoustic design in libraries", ("a converted warehouse library", "a school reading room", "a university learning centre", "a mobile-library base"), [
        ("reflection", "Hard surfaces increase sound ___.", "Hard surfaces allow substantial reflection of sound. A room can consequently feel noisy even when relatively few people are talking. Counting the people alone does not explain the experience; the surfaces and the shape of the space influence what a listener hears."),
        ("reverberation", "Sound persisting after its source stops is called ___.", "The persistence of sound after its source has stopped is called reverberation. We can demonstrate it with a short sound and compare how long that sound remains noticeable. The demonstration is a starting point for measurement, not a complete description of how people use the room."),
        ("carpets", "An absorbent floor covering mentioned is ___.", "Carpets can absorb some sound. They do not solve every problem associated with room shape or activity next door. The team compares several changes instead of assuming that one familiar furnishing will make every discussion area suitable for silent work."),
        ("partitions", "Activities can be separated by movable ___.", "Movable partitions can separate activities. Their placement and any gaps affect performance, so a photograph of a partition does not tell us how much difference it makes. The surrounding route matters too, since people must still be able to move through the space."),
        ("background", "Noise without an organised activity is ___ noise.", "The team records background noise when no organised activity is taking place. That establishes what is present before a discussion starts. Fans, doors and movement elsewhere may contribute to a listener's experience and should not all be attributed to the nearest group."),
        ("speech", "In discussion areas, the study checks understanding of ___.", "A useful study checks whether people can understand speech where discussion is intended. A room that is simply quieter is not necessarily better for every purpose. The design must support the activity, which differs between a silent reading corner and a teaching area."),
        ("zones", "Different activities are allocated to separate ___.", "The building is divided into zones. This makes the expected behaviour clearer and recognises that a modern library supports more than one kind of work. Signs help, but they cannot compensate entirely for a layout that places an active workshop beside a quiet desk."),
        ("users", "Subjective disturbance is explored by consulting ___.", "Users describe disturbances that an average sound measurement may conceal. A brief interruption may matter greatly to someone concentrating, even if it changes the daily average very little. Their comments are interpreted with measurements to avoid reducing the problem to a single number."),
    ]),
    ("repairable product design", ("a desk lamp", "a kitchen scale", "a portable radio", "a table fan"), [
        ("access", "Repair requires ___ to the faulty component.", "Repair begins with access to the component that needs attention. Availability of a replacement is not enough if the case cannot be opened without damaging it. Design therefore affects the repairer's work before any decision about a replacement part is made."),
        ("screws", "The example case is held together using ___.", "In the example, screws hold the case together. They allow it to be opened without breaking a permanently bonded edge. The arrangement must still be secure in normal use; ease of opening is one consideration rather than the only design objective."),
        ("labels", "Parts and connections are identified by clear ___.", "Clear labels identify parts and connections. Without them, items that look alike may be confused during reassembly. Good labelling works with the physical design, giving someone a way to check a decision rather than depending on memory of how everything looked before."),
        ("tools", "The study counts the different ___ needed.", "The team counts the tools needed to reach the relevant component. A product requiring an unusual tool at every stage may be difficult to repair outside a specialist setting. This measure is considered alongside the work itself, not treated as a score in isolation."),
        ("modules", "Replaceable groups of components are called ___.", "Replaceable modules may shorten a repair. However, replacing a complete module can discard several working elements. The comparison therefore considers both the convenience of the operation and the amount of material replaced, rather than automatically preferring the quickest procedure."),
        ("instructions", "The repair sequence is explained in the ___.", "Instructions describe the sequence and the checks, not just a picture of the finished product. The reader needs to know what should be confirmed before moving on. Clear wording also distinguishes an optional adjustment from a step essential to correct reassembly."),
        ("testing", "Reassembly is followed by ___.", "Testing follows reassembly. A product that looks complete has not necessarily regained its intended function. The example team uses an agreed checklist so that one repair is not judged successful by appearance while another is subjected to a much more demanding examination."),
        ("spares", "Long-term repair relies on the availability of ___.", "The availability of spares matters over time. A design may be easy to open yet difficult to keep in use if the needed part soon disappears from supply. Repairability is therefore assessed together with durability and support, not as an isolated feature of the case."),
    ]),
    ("mapping urban heat", ("a market district", "a riverside suburb", "a school neighbourhood", "an industrial estate"), [
        ("variation", "A local survey identifies temperature ___ within an area.", "A local survey reveals variation that a single weather station cannot describe. Two nearby streets may offer quite different conditions. The purpose is not to announce one temperature for an entire district but to understand where and when the differences matter."),
        ("shade", "The team records whether each position is in ___.", "Measurements made in direct sun are not simply compared with measurements in shade. The team records the exposure at each position. This makes it possible to distinguish a feature of the location from an accidental difference in the way the instrument was used."),
        ("height", "Air sensors are placed at a consistent ___.", "Air sensors are positioned at a consistent height. The choice relates to the question being investigated, and it is recorded so the survey can be repeated. Moving a sensor to a convenient nearby ledge without noting the change would weaken that comparison."),
        ("routes", "Mobile teams follow repeatable ___.", "Mobile teams follow planned routes. A repeatable route allows observations to be compared later, while the record of stops shows where the team actually went. A tidy line on the final map should not conceal missing sections or diversions caused by road works."),
        ("time", "Every reading is accompanied by its ___.", "The time of each reading is recorded. Temperatures may change while the team moves, so an apparent difference between two places could partly reflect when they were visited. The analysis needs this information before assigning the whole difference to the neighbourhood itself."),
        ("surfaces", "Paved and planted ___ are mapped separately.", "The map distinguishes paved and planted surfaces. It avoids treating all land within a district boundary as uniform. Other details, including buildings and their shadows, help explain why two sites with the same broad land-use label can still produce different observations."),
        ("wind", "A further condition recorded is the ___.", "Wind affects the conditions people experience. It can change comfort even when temperatures at two locations are similar. Recording it broadens the investigation beyond a colourful temperature map and reminds us that a person's experience cannot be represented by one variable alone."),
        ("uncertainty", "The final map makes estimated ___ visible.", "The final map states uncertainty. Not every point between sensors has been measured, and a smooth coloured surface can hide that fact. Residents' reports add useful context, especially for places and times the survey team did not cover, while remaining distinct from instrument readings."),
    ]),
    ("wetland restoration", ("a former drainage field", "an abandoned gravel pit", "a coastal grazing area", "a riverside meadow"), [
        ("water", "Restoration begins by understanding the movement of ___.", "Restoration starts with the movement of water through a site. Adding plants without understanding that movement may leave them in unsuitable conditions. The first investigation therefore considers how the site fills, drains and connects with the surrounding land over time."),
        ("levels", "The survey measures differences in ground ___.", "Researchers measure ground levels. Quite small differences can influence where water gathers, so a site that looks flat to a visitor may contain several distinct conditions. The survey helps the team decide where different management actions might be appropriate."),
        ("drains", "Water may still escape through old ___.", "Old drains may continue to carry water away after active farming has ended. They are not always visible at the surface. Historical plans and field observations can help identify them, reducing the chance that restoration work overlooks a hidden connection."),
        ("sediment", "Historical deposits are examined through tests of ___.", "The team tests sediment as well as the water. Material deposited in the past can influence later conditions, so today's clear water is not the whole story. Samples are labelled by position and depth to preserve the context of each observation."),
        ("vegetation", "Existing plants are recorded in a ___ survey.", "A vegetation survey records what is already present. It helps distinguish existing communities from later changes and avoids treating every plant as the result of the restoration. The starting record is particularly useful when a site responds differently from the team's prediction."),
        ("seasonal", "The design allows for ___ changes.", "The design allows seasonal changes in water level. Holding exactly the same condition throughout the year is not always the objective. The intended pattern depends on the kind of wetland being restored and the evidence about how that system functions."),
        ("invertebrates", "One monitored group of small animals is ___.", "Monitoring invertebrates provides information about the developing food web. Their presence is interpreted alongside other observations instead of being reduced to a simple claim that more of everything must be better. Different communities may indicate different conditions at the same site."),
        ("neighbours", "Effects beyond the boundary are discussed with ___.", "Neighbours need to understand possible changes to access and drainage outside the project boundary. Their knowledge can also reveal events missed during a short survey. Restoration is therefore a continuing process of observation and adjustment, not simply a construction project with an opening date."),
    ]),
    ("community energy monitoring", ("a shared workshop", "a village hall", "a public library", "a student residence"), [
        ("meters", "The first equipment checked is the building's ___.", "The project starts by checking what the installed meters actually measure. A number without that definition may combine uses the team intended to study separately. Understanding the equipment prevents a precise-looking total from being attached to the wrong part of the building."),
        ("baseline", "Several ordinary weeks establish a ___.", "Several ordinary weeks provide a baseline before a change is introduced. An unusually quiet holiday week would be a poor starting point for comparison with a busy term. The record describes the activity as well as the energy total."),
        ("occupancy", "Energy use is interpreted alongside ___.", "Use is interpreted alongside occupancy. An empty building and a crowded one do not provide equivalent conditions. Without this information, a fall in consumption might be credited to a new control when it actually reflected the cancellation of several regular activities."),
        ("heating", "The example separates ___ from other uses.", "The example separates heating from other uses wherever the records allow. This helps the team understand what changed instead of treating the entire bill as one unexplained figure. Where separation is impossible, that limitation is stated rather than filled with a guess."),
        ("intervals", "Peaks become visible with short measurement ___.", "Short measurement intervals reveal peaks hidden inside a monthly total. A brief period of unnecessary operation may be easy to overlook on a bill. Seeing when it occurs gives the team a specific question to investigate with the people using the space."),
        ("timers", "One trial adjusts equipment ___.", "One trial adjusts timers so equipment does not run long before people arrive. The team checks the actual pattern of use before changing anything. A fixed assumption about office hours would be unsuitable for a hall whose groups meet on different evenings."),
        ("comfort", "The project records consumption and user ___.", "The project records comfort as well as consumption. A reduction is not judged successful if it makes the space unsuitable for its intended activity. The objective is useful performance, and that requires listening to users rather than celebrating a lower number on its own."),
        ("weather", "Week-to-week comparisons take account of ___.", "Comparisons between weeks take account of weather. Otherwise an intervention could receive credit for a milder period. The team reports the assumptions in its comparison so readers can understand what the results do and do not establish about the change."),
    ]),
]
_LECTURES += [
    ("river sediment studies", ("an agricultural stream", "an urban tributary", "a woodland river", "a restored channel"), [
        ("particles", "Sediment consists of transported or deposited ___.", "Sediment consists of particles moved by water or deposited when conditions change. A river can carry different kinds of material at the same time. The study begins by identifying what is present rather than treating every cloudy sample as identical."),
        ("size", "Material is classified partly by particle ___.", "Particle size is one useful distinction. Coarse and fine material do not always move or settle in the same way. A description based only on the total weight would hide those differences and might lead to an unsuitable management response."),
        ("flow", "Sample records are compared with river ___.", "Sampling is interpreted alongside flow. The same position in the river can behave differently during a storm. Recording conditions makes the observations comparable and prevents a quiet-day sample from being presented as a description of the entire year."),
        ("banks", "A nearby source of material is eroding ___.", "Material may enter from eroding banks as well as from land farther away. The source influences what action might help. Removing deposited material downstream does not, by itself, explain why fresh material continues to arrive."),
        ("samples", "The team takes several ___ across the channel.", "Several samples are collected across the channel. A single jar may not represent the whole width, particularly where the current varies. Each sample retains its location and time so differences can be investigated rather than averaged away without comment."),
        ("settling", "Particles are compared in a ___ demonstration.", "A classroom demonstration uses settling to show how particles separate at different rates. It is a simplified model. Students should describe what it reveals and what it omits before applying its results to a moving river."),
        ("turbidity", "The term for water cloudiness is ___.", "Turbidity describes water cloudiness. It is an indirect indicator and does not supply a complete description of the sediment. An instrument reading needs interpretation, especially when the material differs from that used to check the instrument."),
        ("calibration", "The instrument is checked through ___.", "Calibration checks the instrument against known samples. This connects its output to something understood. Repeating the check during a long project helps reveal changes in the equipment before those changes are mistaken for a change in the river."),
    ]),
    ("reusable packaging systems", ("a takeaway-container scheme", "a library delivery service", "a produce-box scheme", "a festival cup scheme"), [
        ("cycles", "Assessment covers several ___ of use.", "A reusable item is assessed over several cycles of use. Looking only at manufacture misses what happens afterwards. A sturdy container that is never returned cannot deliver the same service as one that completes many journeys."),
        ("collection", "The system needs a reliable ___ route.", "A reliable collection route brings containers back. It must be convenient enough for people to use, not merely exist in a planning document. The project records where returns happen and where containers tend to leave the system."),
        ("washing", "A repeated process included in the assessment is ___.", "Washing is included in the assessment because it uses resources on each return. It is not treated as an invisible step. The method and the load size both belong in the record of how the system operates."),
        ("damage", "Returned items are inspected for ___.", "Returned items are checked for damage before re-use. Consistent inspection rules matter: otherwise one team may reject items that another team would retain. The record distinguishes loss from deliberate removal because an item no longer meets the requirements."),
        ("stacking", "Space requirements are reduced by efficient ___.", "Good stacking reduces space needed for storage and transport. A container that looks compact when empty may be awkward in a large group. The practical trial examines several containers together rather than one attractive example on a desk."),
        ("labels", "Information appears on removable ___.", "Removable labels carry information for a particular use. They should not make cleaning unnecessarily difficult or confuse the next user. Clear identification also helps staff distinguish different batches without relying on the colour of the container alone."),
        ("losses", "Containers that never return are recorded as ___.", "Containers that never return are recorded as losses. Ignoring them would exaggerate the number of uses achieved. The project investigates reasons for non-return, since a badly placed collection point may be more important than people's stated attitudes."),
        ("distance", "Transport ___ influences system performance.", "Transport distance matters when washing takes place far from the point of use. The whole system is assessed, not just the container. A favourable result in one setting therefore does not automatically transfer to another with a different return journey."),
    ]),
    ("monitoring urban trees", ("a station approach", "a shopping street", "a school boundary", "a housing estate"), [
        ("inventory", "The initial record of all trees is an ___.", "The first step is an inventory. Each tree has a consistent reference number and a recorded position. This makes later observations traceable; a description such as the large tree near the corner becomes confusing when the surroundings change."),
        ("species", "Each tree's ___ is recorded.", "Species is recorded because different trees respond differently to site conditions. Identification that remains uncertain is labelled as uncertain. Guessing to complete a form creates an apparently tidy record that may mislead later analysis."),
        ("canopy", "The spread of branches is described by the ___.", "Canopy measurements describe the spread of branches. Height alone does not show where shade will fall. Using a defined measurement method allows another observer to repeat the survey without having to guess what the first observer meant."),
        ("soil", "Growth can be limited by a restricted volume of ___.", "A restricted soil volume can limit growth even where the space above ground looks generous. The survey records the planting area and nearby hard surfaces. Those details help explain differences between trees of similar age."),
        ("damage", "The survey distinguishes uncertain symptoms from obvious ___.", "The survey separates obvious damage from symptoms whose cause is uncertain. Brown leaves do not, by themselves, identify a particular disease. Photographs and a specialist assessment may be needed before the record is used to recommend action."),
        ("photographs", "Later comparisons are supported by repeated ___.", "Photographs taken from the same position improve comparison. A dramatically different angle may make a tree appear to have changed when it has not. The record therefore notes where the observer stood as well as the date."),
        ("watering", "New trees need an agreed ___ plan.", "New trees may need an agreed watering plan. Occasional help does not necessarily provide consistent care. Naming responsibility and recording what happened makes it easier to distinguish a weakness in the plan from a plan that was never followed."),
        ("replacement", "The long-term plan includes a ___ programme.", "The long-term plan includes replacement. A street should not have to lose all its older trees at once without preparation. This planning is informed by repeated records and local conditions, rather than one age threshold applied without judgement."),
    ]),
    ("digitising local archives", ("a photograph collection", "a community newspaper archive", "a set of interview notes", "a collection of theatre programmes"), [
        ("selection", "The first stage is item ___.", "Digitisation begins with selection. Available time rarely permits every item to be processed immediately, so the reasons for priority are recorded. A popular item may deserve early attention, but popularity is not the only measure of historical value."),
        ("condition", "Before handling an item, staff check its ___.", "An item's condition is checked before handling it. Scanning should not damage the object that the project intends to preserve. Difficult items may require a different method rather than being forced through the quickest available procedure."),
        ("resolution", "Image detail is controlled through ___.", "Image resolution is chosen to preserve useful detail. More data is not automatically more useful if the image remains poorly lit or out of focus. Staff inspect results, instead of assuming a large file must be a good copy."),
        ("metadata", "Searchable descriptions are stored as ___.", "Metadata provides descriptions that make a file understandable and searchable. Without it, thousands of images can become a digital version of an unsorted box. The description distinguishes what is known from what has been inferred."),
        ("names", "Search records include alternative ___.", "Alternative names are recorded because places and organisations may have changed their descriptions. A searcher should not need to know one historical spelling before discovering a relevant item. The original wording is retained alongside the helpful alternative."),
        ("permissions", "Access decisions depend partly on ___.", "Access decisions take account of permissions. Making a digital copy does not mean every item should automatically be displayed openly. The project records the reason for an access restriction so future staff can review it intelligently."),
        ("backups", "Security copies are kept as tested ___.", "Backups provide security only if they can be used. The project tests recovery rather than merely counting copies. Keeping an unreadable copy in another place would create an appearance of protection without providing a reliable recovery route."),
        ("transcription", "Searchable wording may need a ___ of handwriting.", "Handwritten material may require transcription for its wording to be searched. Uncertain words are marked for review, rather than silently invented. Corrections are recorded so the history of a reading remains visible to later researchers."),
    ]),
    ("coastal dune management", ("a busy bathing beach", "a coastal reserve", "a village shoreline", "a seaside campsite"), [
        ("sand", "Dunes contain ___ moved by wind.", "Dunes form from sand moved and deposited by wind. They are part of a changing coastal system. Management should not start from the assumption that every change in their outline is necessarily a failure that must be reversed."),
        ("vegetation", "Material is retained partly by dune ___.", "Vegetation can slow wind near the ground and retain material. The condition of that cover helps explain how an area responds. A photograph of the dune's height alone would leave out an important part of the process."),
        ("trampling", "Plant cover can be damaged by repeated ___.", "Repeated trampling can open gaps even when visitors remove no material. The pattern of access therefore matters. Many small journeys may collectively alter the cover without any one visitor noticing a substantial effect."),
        ("paths", "Access is concentrated on clearly marked ___.", "Marked paths concentrate access. They must also be practical, because an inconvenient official route may be ignored. Observing where people actually walk helps explain why a well-intentioned sign sometimes fails to protect a recovering area."),
        ("fences", "Recovering areas can be protected by temporary ___.", "Temporary fences can protect recovery areas. Explaining their purpose helps visitors understand why a familiar shortcut is unavailable. The structures require inspection, since damaged sections may create a misleading impression of where access is allowed."),
        ("profiles", "Changes in dune shape are recorded through surveyed ___.", "Surveyed profiles show how shape changes. Repeating the survey from known points makes comparison meaningful. A series of photographs remains useful, but it should not be expected to provide every measurement needed for a long-term record."),
        ("storms", "Monitoring includes the effects of major ___.", "Monitoring includes storms. A large amount of change can occur within a short period, so a smooth yearly average may conceal the event that shaped the site. The timing of a visit needs to accompany its measurements."),
        ("recovery", "Initial disturbance may be followed by natural ___.", "An immediate disturbance may be followed by recovery. One visit just after a storm cannot establish the eventual trend. The team therefore plans return observations instead of treating the first dramatic image as the final state of the coast."),
    ]),
    ("measuring indoor daylight", ("a classroom", "a workshop studio", "a reading room", "a shared office"), [
        ("distribution", "The study examines the ___ of light across a room.", "The study examines distribution of light across a room. Brightness beside a window does not describe conditions at a distant desk. A useful investigation begins with how the whole space is used, rather than its most attractive corner."),
        ("orientation", "Sunlight timing depends partly on window ___.", "Window orientation influences when direct sunlight may enter. It is recorded before comparing rooms. Two windows of similar size can produce different daily patterns, so size alone cannot explain the observations."),
        ("glare", "Very bright areas may cause ___.", "Very bright areas can cause glare. More light is therefore not always better for every task. The study considers where a person sits and looks, rather than assuming the average level gives a complete description of comfort."),
        ("grid", "Measurement points are arranged on a ___.", "Measurements are taken on a grid. The arrangement makes the survey repeatable and identifies places where readings are missing. Moving every point to a more convenient surface would make the resulting picture less representative of the intended area."),
        ("blinds", "The survey records the position of the ___.", "The position of blinds is recorded because users may adjust them. A change in a reading could otherwise be attributed to the weather when someone had simply altered the window covering. Observing use helps interpret instrument data."),
        ("cloud", "Indoor readings are accompanied by outdoor ___ conditions.", "Outdoor cloud conditions accompany indoor readings. A room measured on a dull day should not be compared casually with one measured in strong sunshine. The comparison needs a record of what differed outside as well as inside."),
        ("surfaces", "Light can be redistributed by pale ___.", "Pale surfaces can redistribute light. Their effect depends on position and the rest of the room, so repainting is not presented as a universal solution. The team tests the proposed change against the specific problem being investigated."),
        ("tasks", "Required lighting depends on users' ___.", "The suitability of lighting depends on tasks. Reading small print and moving through a doorway do not make identical demands. User comments help establish those demands before the team recommends a design that appears good only on a measurement sheet."),
    ]),
    ("citizen-science observations", ("a butterfly count", "a river-litter survey", "a garden bird record", "a flowering-time project"), [
        ("protocol", "Observation instructions form a clear ___.", "A clear protocol explains what to count and how to record it. Consistency helps combine records from many people. A long list of technical words is less useful than instructions participants can apply reliably in the conditions where they work."),
        ("training", "Participants receive initial ___.", "Brief training introduces common sources of error. It can include examples that look similar but should be recorded differently. The aim is not to turn every volunteer into a specialist, but to make the agreed task understandable and repeatable."),
        ("effort", "Records include the observer's ___ as well as sightings.", "Records include observer effort. A long visit may produce more sightings than a short one, even at the same location. Without knowing how long and how carefully someone looked, counts from different visits can be difficult to compare."),
        ("location", "Each record needs a sufficiently precise ___.", "An observation needs a location precise enough for the project's purpose. Unnecessary detail can create extra work, while vague descriptions may prevent useful comparison. The required precision is explained before people begin submitting records."),
        ("absence", "Seeing no target organisms is recorded as ___.", "An explicit absence record differs from a blank form. A blank may mean nobody visited, whereas an absence reports an observation that found nothing. This distinction is easy to overlook but can change the interpretation of a map."),
        ("photographs", "Unusual sightings may be supported by ___.", "Photographs can support verification of unusual sightings. They also provide a way to discuss an uncertain identification without relying entirely on a verbal description. The project explains what sort of image helps and avoids encouraging disturbance merely to obtain a picture."),
        ("bias", "Uneven attention across places creates geographical ___.", "Accessible places may attract more observers, producing geographical bias. A dense patch of records can therefore reflect interest as well as the phenomenon being studied. The analysis makes that possibility visible instead of treating the map as a complete census."),
        ("validation", "Suspicious entries are checked during ___.", "Validation checks suspicious entries. Any correction retains an explanation, so the history of a record is not lost. Feedback helps participants understand the checks and encourages careful reporting rather than making the process seem like an unexplained rejection."),
    ]),
    ("thermal storage materials", ("a solar-heated workshop", "a greenhouse", "a demonstration house", "a community drying room"), [
        ("storage", "The system keeps heat for later use through ___.", "The purpose is storage: keeping some available heat for a time when the source is weaker. Reaching a high temperature is not the sole objective. The system must be useful when the building needs the heat, rather than only when sunshine is plentiful."),
        ("mass", "A simple approach uses a large ___ of material.", "One approach uses a substantial mass of material that warms and cools gradually. The amount matters, but so does the connection between the material and the space. A large store is of limited use if heat cannot reach the intended location."),
        ("water", "One candidate storage material is ___.", "Water is one candidate because it can hold considerable heat for a given temperature change. Its practical use still requires a suitable container and controls. Selecting a material therefore starts the design process rather than completing it."),
        ("insulation", "Unwanted heat loss is reduced through ___.", "Insulation slows unwanted loss from the container. Where heat goes during storage matters just as much as where it is eventually released. A system can appear warm in the morning while having lost much of its useful energy overnight."),
        ("sensors", "Temperature is measured using several ___.", "Sensors are placed at more than one position. Stored material may not have a uniform temperature, so one convenient measurement can give an incomplete picture. The positions stay fixed during comparisons to avoid creating artificial changes."),
        ("charging", "Adding heat to the store is called ___.", "The period when heat is added is called charging. Its duration and conditions are recorded. Without that information, a store given a long sunny period might be compared unfairly with another that received much less input."),
        ("release", "Useful delivery requires controlled ___.", "The system controls release so heat arrives when useful. Fast delivery is not necessarily preferable to steady delivery. The appropriate pattern depends on the building's activity and on whether the people using it can adjust the controls."),
        ("weight", "A structural consideration is the system's ___.", "Practical design considers weight as well as thermal performance. The store must fit the building and its supporting structure. A successful small demonstration does not remove those requirements when the idea is expanded to a larger installation."),
    ]),
    ("pedestrian movement studies", ("a station concourse", "a public market", "a museum foyer", "a university courtyard"), [
        ("routes", "The first observations record people's actual ___.", "The survey records actual routes, not only paths drawn on a plan. People may use a space in unexpected ways. Observing those choices helps explain where a layout supports movement and where it creates a repeated difficulty."),
        ("density", "People per unit area provide a measure of ___.", "The number of people in a given area provides a measure of density. It does not describe every aspect of movement. Two equally crowded places may feel different if one has clear routes and the other includes people stopping in conflicting directions."),
        ("bottlenecks", "Narrow points restricting flow are called ___.", "Narrow points can create bottlenecks even where the surrounding space is large. The study identifies how people approach and leave them. Simply widening one point may move the difficulty elsewhere if the connected route remains unsuitable."),
        ("observations", "Variation is captured through repeated ___.", "Repeated observations capture quiet and busy periods. A short visit during an unusually calm hour would not establish how the space performs when most people need it. The record includes events likely to change the normal pattern."),
        ("groups", "The study distinguishes individuals from ___.", "People travelling in groups may move differently from those alone. They may wait for one another or occupy space while deciding where to go. Recognising these patterns helps the analysis avoid treating every person as an independent moving point."),
        ("signs", "Route-decision stops may relate to the position of ___.", "The position of signs matters because people often stop while deciding which way to go. A sign can provide correct information but still be badly placed. The study considers whether reading it causes someone to block an important route."),
        ("obstacles", "Temporary items affecting movement are recorded as ___.", "Temporary obstacles are recorded. A delivery trolley or a queue can change movement during a short survey. Leaving those details out could lead the team to recommend permanent building work for a problem caused by a temporary arrangement."),
        ("privacy", "The recording method must respect ___.", "Recording methods respect privacy and collect only the detail needed. The study concerns movement patterns, not personal identities. The final design also considers accessibility rather than judging success solely by the maximum number passing through a doorway."),
    ]),
    ("interpreting lake records", ("a mountain lake", "a former reservoir", "a shallow lowland lake", "a wooded valley lake"), [
        ("layers", "Earlier conditions may be recorded in sediment ___.", "Material on a lake bed may form layers that preserve evidence of earlier conditions. Their order is useful, but it requires careful interpretation. A neat sequence does not automatically provide an exact date or a single explanation for each change."),
        ("core", "The sample preserving a vertical sequence is a ___.", "A narrow core is collected to preserve the sequence. Mixing all the material into one container would lose that information. The team records the sampling position and handling method so later researchers can understand what the sample represents."),
        ("depth", "Each observation is first linked to sample ___.", "Each observation is linked to depth. Depth alone does not establish an exact age because accumulation may change over time. The relationship needs evidence, rather than a simple assumption that every centimetre represents the same number of years."),
        ("pollen", "Past vegetation is investigated through preserved ___.", "Preserved pollen can provide evidence about surrounding vegetation. Its interpretation takes account of how it reached the lake. Finding a particular type is a clue that needs context, not an automatic photograph of the complete former landscape."),
        ("particles", "The team examines the size of mineral ___.", "Mineral particles are examined for size and character. Changes may suggest different ways material entered the water. Several explanations can be considered before the team decides which is best supported by the wider record."),
        ("dating", "A chronology requires independent ___ evidence.", "Independent dating evidence helps build a chronology. The resulting estimates still have limits, which should be reported. Assigning an overly precise year to every observed change would make the presentation look confident without improving its reliability."),
        ("disturbance", "Mixing of layers is a form of ___.", "The team looks for disturbance. Mixing can interrupt a sequence that initially appears orderly. Recognising it prevents an event caused by later movement from being interpreted as if it represented the original conditions at the time of deposition."),
        ("comparison", "A second core supplies a useful ___.", "A second core provides comparison. It helps establish whether a feature is limited to one sampling point. Written records from the surrounding area can add context, while the interpretation distinguishes that supporting material from the evidence inside the sediment."),
    ]),
]


def _part_four(book, variant):
    topic, sites, notes = _LECTURES[(book+variant*5-1) % len(_LECTURES)]
    site = sites[variant]
    units = 14+book*2+variant*3
    weeks = 6+variant*2
    lecturer = ("Dr Shah", "Dr Lewis", "Dr Moreno", "Dr Khan")[variant]
    perspectives = (
        "We will concentrate on establishing a starting point before a change is introduced. A careful starting record makes later comparison possible, whereas a convenient number collected without context can be difficult to use again.",
        "Our emphasis is comparison between approaches. The central challenge is making the conditions sufficiently comparable that a difference in the result can be interpreted sensibly. Equal-looking totals do not necessarily mean the same work was done.",
        "We will focus on maintenance and repeated observations. Initial performance matters, but the way a system changes can be just as important. A practical project needs to consider who will observe that change and what they will do with the information.",
        "Today we consider how evidence is communicated to people making decisions. A result needs clear labels and a statement of its limits. Removing those qualifications may make a presentation shorter, but it can also make the recommendation misleading.",
    )
    script = [
        _line(lecturer, f"Today we are examining {topic}. I will explain eight connected ideas, then describe a small teaching case involving {site}. The case figures are illustrative, but the way we ask questions about them is the same disciplined process we would use with a new investigation."),
        _line(lecturer, perspectives[variant]),
    ]
    transitions = (
        "Let us begin with the basic process. ",
        "That leads to the next distinction. ",
        "A third consideration concerns the way the work is organised. ",
        "Now consider what we need to record. ",
        "There is another practical detail that is easy to miss. ",
        "The next point helps us interpret the observations. ",
        "We also need to think beyond the most convenient measurement. ",
        "Finally, before turning to our case, consider the wider decision. ",
    )
    for prefix, (_, _, explanation) in zip(transitions, notes):
        script.append(_line(lecturer, prefix+explanation))
    script.extend([
        _line(lecturer, f"Now let us apply that reasoning to the teaching case at {site}. The team initially proposed {units+10} observation units. After checking which could be compared fairly, it retained {units} units in the final analysis. The excluded units were documented rather than quietly removed from the description. It is the final number, {units}, that appears in the results table."),
        _line(lecturer, f"The monitoring period lasted {weeks} weeks. There was a separate two-week preparation period, but that was not part of the monitoring record. Separating those stages matters when the team describes how long it actually observed the case. A report that combines preparation with observation would overstate the evidence available."),
        _line(lecturer, "At the end, the students compared their notes with the measurement sheets and identified questions that remained unanswered. They did not try to turn a short teaching exercise into a claim about every possible setting. For your own assignment, explain which observation would make you reconsider a conclusion. That is a useful way to show that a recommendation is connected to evidence rather than merely to an initial preference."),
    ])
    questions = [_completion(stem, answer, explanation, 1) for answer, stem, explanation in notes]
    questions.extend([
        _completion("Teaching case: the final analysis retained ___ observation units.", units, f"The final analysis uses {units} units; {units+10} was the original proposal.", 1),
        _completion("The monitoring period lasted ___ weeks.", weeks, f"Monitoring lasted {weeks} weeks. The two-week preparation period was separate.", 1),
    ])
    return {"title": "Part 4 — Academic lecture", "context": f"You will hear {lecturer} giving a lecture on {topic}. Complete the notes for Questions 31–40. The teaching case is fictional and the numerical findings are illustrative.", "script": script, "questions": questions}


def build_listening_test(book, test_number):
    """Build one complete 40-question test; public identity is stable across runs."""
    if isinstance(book, bool) or isinstance(test_number, bool) or not isinstance(book, int) or not isinstance(test_number, int):
        raise ValueError("Book and test number must be integers")
    if not 1 <= book <= 20 or not 1 <= test_number <= 4:
        raise ValueError("Book must be 1–20 and test number must be 1–4")
    variant = test_number-1
    return {
        "id": 1000+book*10+test_number,
        "title": f"Practice Book {book:02d} · Test {test_number}",
        "book": book,
        "test_number": test_number,
        "content_type": "original_generated_variant",
        "parts": [_part_one(book, variant), _part_two(book, variant), _part_three(book, variant), _part_four(book, variant)],
    }
