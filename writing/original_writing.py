"""Eighty independently authored Academic Writing tests.

The collection is deliberately finite and versioned. Numeric datasets, place
names, diagrams and essay tasks are original teaching examples, not observations
about real institutions or adaptations of a published paper. Every test has a
stable ID and an explicitly authored dataset; no random values change on reload.
"""

from copy import deepcopy

TASK1_END = (
    "Summarise the information by selecting and reporting the main features, "
    "and make comparisons where relevant.\n\nWrite at least 150 words."
)
TASK2_END = (
    "Give reasons for your answer and include any relevant examples from your "
    "own knowledge or experience.\n\nWrite at least 250 words."
)

# title, subject, x labels, unit, series (name, values)
_LINES = [
    ("Library visits in three districts", "annual visits to public libraries in three districts from 2004 to 2024", ["2004", "2009", "2014", "2019", "2024"], "Visits (thousands)", [("North", [42, 55, 61, 58, 76]), ("Central", [86, 80, 73, 69, 65]), ("South", [24, 33, 51, 65, 82])]),
    ("Household water use", "average daily household water consumption in three towns between 2000 and 2020", ["2000", "2005", "2010", "2015", "2020"], "Litres per household per day", [("Mereford", [310, 290, 270, 230, 205]), ("Hillport", [220, 230, 225, 215, 200]), ("Eastvale", [180, 200, 230, 245, 240])]),
    ("Evening course enrolments", "enrolments on three types of evening course at an adult learning centre from 2006 to 2022", ["2006", "2010", "2014", "2018", "2022"], "Students", [("Languages", [240, 260, 250, 220, 200]), ("Computing", [110, 180, 240, 310, 350]), ("Crafts", [80, 95, 130, 190, 270])]),
    ("Monthly rail passenger numbers", "the number of passengers using three regional railway routes during six months of one year", ["Jan", "Feb", "Mar", "Apr", "May", "Jun"], "Passengers (thousands)", [("Coast", [35, 38, 46, 70, 86, 110]), ("Valley", [72, 68, 76, 78, 75, 80]), ("Airport", [60, 56, 62, 75, 91, 98])]),
    ("Reused packaging", "the percentage of deliveries using reusable packaging at three retailers between 2012 and 2024", ["2012", "2015", "2018", "2021", "2024"], "Deliveries (%)", [("Retailer A", [8, 15, 28, 46, 67]), ("Retailer B", [34, 37, 40, 49, 55]), ("Retailer C", [12, 26, 44, 42, 48])]),
    ("Museum attendance over a year", "quarterly visitor numbers at three museums in one city in 2023", ["Jan–Mar", "Apr–Jun", "Jul–Sep", "Oct–Dec"], "Visitors (thousands)", [("Science", [48, 59, 92, 70]), ("History", [62, 67, 74, 64]), ("Design", [25, 39, 58, 43])]),
    ("Renewable power capacity", "installed renewable electricity capacity in three regions from 2001 to 2021", ["2001", "2006", "2011", "2016", "2021"], "Capacity (megawatts)", [("Western", [100, 150, 300, 650, 1100]), ("Eastern", [450, 520, 610, 700, 820]), ("Southern", [80, 130, 280, 600, 1050])]),
    ("Bicycle journeys", "average weekday bicycle journeys on three routes in the city of Linton from 2008 to 2024", ["2008", "2012", "2016", "2020", "2024"], "Journeys per weekday", [("Riverside", [300, 500, 850, 1200, 1500]), ("Market Road", [800, 760, 720, 750, 820]), ("University", [450, 650, 900, 1400, 1350])]),
    ("Hotel occupancy", "monthly hotel room occupancy in three destinations from May to October in one year", ["May", "Jun", "Jul", "Aug", "Sep", "Oct"], "Occupied rooms (%)", [("Seaside", [42, 65, 88, 94, 70, 38]), ("City", [74, 76, 80, 78, 82, 79]), ("Mountain", [36, 48, 66, 72, 58, 46])]),
    ("Digital payments at local shops", "the share of purchases paid for digitally in three age groups between 2010 and 2025", ["2010", "2013", "2016", "2019", "2022", "2025"], "Purchases (%)", [("18–34", [18, 28, 44, 63, 81, 89]), ("35–59", [15, 23, 35, 51, 68, 79]), ("60+", [5, 8, 14, 25, 41, 60])]),
    ("Response times at a help centre", "average response times for three channels at a customer help centre over five years", ["2019", "2020", "2021", "2022", "2023"], "Response time (minutes)", [("Telephone", [18, 25, 22, 14, 9]), ("Web chat", [12, 15, 10, 7, 5]), ("In person", [8, 11, 13, 12, 10])]),
    ("Urban tree coverage", "the proportion of urban land covered by trees in three municipalities from 1995 to 2025", ["1995", "2000", "2005", "2010", "2015", "2020", "2025"], "Land area (%)", [("Oakwell", [34, 32, 29, 28, 30, 33, 36]), ("Fairbridge", [12, 14, 17, 20, 24, 28, 31]), ("Ridgeham", [25, 24, 23, 21, 20, 19, 18])]),
    ("Exports of three food products", "the value of exports of three food products from one country between 2005 and 2025", ["2005", "2010", "2015", "2020", "2025"], "Export value (million dollars)", [("Tea", [140, 160, 155, 180, 205]), ("Dried fruit", [60, 95, 125, 175, 240]), ("Rice", [230, 215, 240, 210, 190])]),
    ("Community centre participation", "the number of residents attending three activities at a community centre from 2013 to 2025", ["2013", "2016", "2019", "2022", "2025"], "Participants", [("Swimming", [320, 340, 360, 350, 365]), ("Dance", [90, 120, 170, 235, 310]), ("Indoor games", [240, 220, 200, 190, 180])]),
]

# title, subject, categories, unit, series
_BARS = [
    ("Reasons for visiting a library", "the percentages of library users in two age groups who reported four reasons for visiting in 2024; users could choose more than one reason", ["Borrow books", "Study", "Internet", "Events"], "Users (%)", [("18–34", [46, 72, 38, 24]), ("55+", [78, 18, 22, 52])]),
    ("Home energy use by season", "average household energy use for four purposes in winter and summer in the town of Bracken", ["Heating", "Hot water", "Cooking", "Appliances"], "Energy (kWh per month)", [("Winter", [620, 180, 90, 160]), ("Summer", [40, 140, 85, 190])]),
    ("Apprentices completing courses", "the percentage of apprentices who completed courses in five trades in 2014 and 2024", ["Building", "Electrical", "Cooking", "Plumbing", "Design"], "Completion rate (%)", [("2014", [62, 74, 68, 71, 58]), ("2024", [79, 88, 76, 85, 82])]),
    ("Travel time to work", "average one-way commuting times for four transport modes in two cities in 2022", ["Car", "Bus", "Rail", "Bicycle"], "Minutes", [("Westhaven", [38, 52, 29, 26]), ("Dalehurst", [24, 35, 32, 19])]),
    ("Waste collected for recycling", "the mass of four types of recyclable material collected in one district in 2010 and 2020", ["Paper", "Glass", "Metal", "Plastic"], "Tonnes per year", [("2010", [820, 450, 180, 120]), ("2020", [680, 620, 310, 480])]),
    ("Participation in cultural activities", "the percentages of residents in three age groups who participated in three cultural activities during one year; residents could participate in several activities", ["Live music", "Theatre", "Exhibitions"], "Residents (%)", [("18–29", [62, 28, 35]), ("30–49", [48, 42, 46]), ("50+", [31, 56, 53])]),
    ("Water saved by household devices", "estimated monthly water savings from four devices in small and large households in a fictional trial", ["Tap inserts", "Low-flow shower", "Dual-flush", "Rain tank"], "Litres saved per month", [("2 people", [220, 410, 540, 680]), ("5 people", [500, 960, 1280, 720])]),
    ("Use of school facilities", "the percentages of students using four school facilities at least weekly in 2008 and 2023", ["Library", "Sports hall", "Music room", "Computer lab"], "Students (%)", [("2008", [68, 52, 26, 74]), ("2023", [55, 71, 39, 42])]),
    ("Visitors' accommodation choices", "the percentages of domestic and overseas visitors choosing four accommodation types in a region in 2024", ["Hotel", "Rental flat", "Campsite", "With friends"], "Visitors (%)", [("Domestic", [28, 22, 18, 32]), ("Overseas", [44, 31, 9, 16])]),
    ("Time spent on online activities", "average weekly time spent on four online activities by students and employed adults in 2025", ["Study", "Entertainment", "Shopping", "Social contact"], "Hours per week", [("Students", [12, 15, 3, 10]), ("Employed", [4, 8, 5, 7])]),
    ("Customer satisfaction", "the percentages of customers satisfied with four aspects of two delivery services in 2023", ["Speed", "Price", "Tracking", "Packaging"], "Satisfied customers (%)", [("Parcel A", [82, 61, 88, 73]), ("Parcel B", [69, 84, 72, 91])]),
    ("Park use at different times", "average visitor counts at four city parks on a weekday and a weekend day in May 2024", ["Central", "Riverside", "Hilltop", "Gardens"], "Visitors per day", [("Weekday", [420, 280, 150, 230]), ("Weekend", [760, 680, 510, 460])]),
    ("Food sold through local markets", "the proportions of four food categories sold through local markets in two regions in 2020", ["Vegetables", "Fruit", "Dairy", "Bread"], "Category sales (%)", [("Region A", [58, 46, 22, 35]), ("Region B", [36, 54, 40, 28])]),
    ("Employee training hours", "average annual training hours provided in five departments at a company in 2015 and 2025", ["Sales", "Support", "Production", "Finance", "IT"], "Hours per employee", [("2015", [18, 22, 15, 20, 35]), ("2025", [32, 46, 28, 25, 52])]),
]

# title, subject, labels, first year, shares, second year, shares
_PIES = [
    ("A library's annual budget", "how a library allocated its annual budget in 2007 and 2024", ["Books", "Staff", "Building", "IT", "Events"], "2007", [35, 35, 18, 8, 4], "2024", [22, 34, 16, 18, 10]),
    ("Household electricity by purpose", "the distribution of household electricity consumption in a district in 2000 and 2025", ["Heating", "Lighting", "Cooking", "Devices", "Other"], "2000", [40, 20, 15, 10, 15], "2025", [28, 9, 17, 31, 15]),
    ("Graduates' destinations", "the main activities of graduates six months after leaving an institute in 2012 and 2024", ["Full-time job", "Part-time job", "Study", "Job seeking", "Other"], "2012", [46, 16, 22, 12, 4], "2024", [58, 12, 21, 6, 3]),
    ("Journeys by transport mode", "the shares of all passenger journeys made by five transport modes in the city of Greenford in 2005 and 2025", ["Car", "Bus", "Rail", "Cycle", "Walk"], "2005", [52, 24, 10, 4, 10], "2025", [34, 25, 18, 12, 11]),
    ("The contents of household waste", "the composition by weight of household waste in one town before and after a waste-reduction programme", ["Food", "Paper", "Plastic", "Glass", "Other"], "Before", [42, 24, 16, 10, 8], "After", [28, 20, 26, 14, 12]),
    ("Funding a local arts centre", "the sources of income of a local arts centre in 2010 and 2024", ["Council", "Tickets", "Donations", "Cafe", "Classes"], "2010", [45, 25, 12, 10, 8], "2024", [28, 31, 16, 11, 14]),
    ("Water supply in two regions", "the proportions of public water supplied by five sources in two regions in 2025", ["Reservoir", "River", "Wells", "Recycled", "Imported"], "Upland", [55, 16, 20, 5, 4], "Coastal", [25, 28, 18, 19, 10]),
    ("A school's use of land", "how the grounds of a secondary school were used in 1998 and 2024", ["Buildings", "Sports", "Gardens", "Parking", "Paths"], "1998", [25, 40, 20, 5, 10], "2024", [35, 30, 15, 10, 10]),
    ("Tourists' main reasons for a visit", "the main reasons given by tourists for visiting a region in 2004 and 2024", ["Scenery", "Heritage", "Business", "Family", "Events"], "2004", [40, 24, 18, 12, 6], "2024", [31, 28, 14, 12, 15]),
    ("Online retail sales", "the distribution of an online retailer's sales revenue among five product categories in 2011 and 2025", ["Electronics", "Clothing", "Books", "Home", "Other"], "2011", [38, 22, 24, 10, 6], "2025", [27, 31, 11, 22, 9]),
    ("Time spent by service staff", "the proportion of working time service-centre staff spent on five activities in 2016 and 2024", ["Calls", "Email", "Chat", "Records", "Training"], "2016", [42, 26, 6, 18, 8], "2024", [25, 22, 25, 16, 12]),
    ("Urban land use", "land use in the town of Glenbridge in 1990 and 2025", ["Housing", "Industry", "Shops", "Green space", "Transport"], "1990", [30, 25, 10, 25, 10], "2025", [42, 12, 14, 17, 15]),
    ("Sources of farm income", "the sources of total income for farms in a region in 2005 and 2025", ["Crops", "Livestock", "Tourism", "Energy", "Other"], "2005", [48, 40, 4, 2, 6], "2025", [36, 32, 14, 12, 6]),
]

# title, subject, headers, rows. Every numeric column has an explicit unit.
_TABLES = [
    ("Four public libraries in 2024", "four public libraries in one city in 2024", ["Library", "Members", "Weekly hours", "Loans per year"], [["North", 4200, 48, 76000], ["Central", 8100, 66, 132000], ["East", 2900, 42, 54000], ["West", 5300, 54, 91000]]),
    ("Three home-energy measures", "the cost and estimated annual effects of three energy-saving measures in a model household", ["Measure", "Cost ($)", "Saving ($/year)", "CO2 avoided (kg/year)"], [["Roof insulation", 2400, 320, 760], ["LED lighting", 180, 90, 180], ["Solar panels", 5400, 650, 1200]]),
    ("Completion of adult courses", "enrolment and completion figures for four adult courses at a college in 2024", ["Course", "Enrolled", "Completed (%)", "Weekly hours"], [["Accounting", 240, 84, 6], ["Languages", 360, 76, 4], ["Web design", 180, 91, 8], ["Carpentry", 120, 88, 10]]),
    ("Regional railway routes", "passenger and service information for four railway routes in 2023", ["Route", "Length (km)", "Trains/day", "Passengers/year (million)"], [["Coast", 145, 36, 4.8], ["Valley", 82, 24, 2.1], ["Airport", 26, 96, 8.4], ["Highland", 190, 12, 1.3]]),
    ("Recycling in four towns", "recycling performance in four towns in 2014 and 2024", ["Town", "2014 recycled (%)", "2024 recycled (%)", "2024 waste (kg/person)"], [["Linton", 24, 54, 410], ["Bellmere", 42, 68, 350], ["Ashwick", 18, 47, 460], ["Portvale", 35, 49, 390]]),
    ("Local cultural venues", "attendance and ticket prices at four cultural venues in 2024", ["Venue", "Visits/year", "Adult ticket ($)", "Staff"], [["Museum", 184000, 8, 42], ["Gallery", 96000, 0, 19], ["Theatre", 142000, 24, 65], ["Concert hall", 118000, 32, 48]]),
    ("Water supply services", "household water supply in four districts in 2020", ["District", "Connected homes (%)", "Hours/day", "Charge ($/month)"], [["Central", 98, 24, 29], ["Hillside", 84, 16, 22], ["Riverside", 93, 20, 25], ["Outskirts", 72, 12, 17]]),
    ("School clubs", "membership of four clubs at a secondary school in 2014 and 2024", ["Club", "2014 girls", "2014 boys", "2024 girls", "2024 boys"], [["Robotics", 12, 36, 44, 48], ["Drama", 42, 20, 56, 38], ["Gardening", 18, 22, 34, 30], ["Debating", 25, 28, 39, 41]]),
    ("Visitors to four destinations", "visitor numbers, average length of stay and average daily spending per visitor at four holiday destinations in one year", ["Destination", "Visitors (000s)", "Mean stay (nights)", "Mean spend ($/day)"], [["Lake town", 320, 4.2, 85], ["Coastal resort", 680, 6.1, 112], ["Old city", 540, 2.8, 140], ["Mountain village", 210, 5.3, 76]]),
    ("Online orders", "online ordering statistics for four categories at a retailer in 2024", ["Category", "Orders (000s)", "Return rate (%)", "Delivery (days)"], [["Clothing", 420, 24, 3.1], ["Electronics", 285, 8, 2.4], ["Furniture", 94, 5, 7.2], ["Books", 360, 3, 2.0]]),
    ("Local service satisfaction", "the percentages of residents satisfied with four local services in three districts in 2024", ["Service", "North (%)", "Central (%)", "South (%)"], [["Waste collection", 84, 78, 91], ["Street lighting", 76, 89, 68], ["Public transport", 62, 86, 55], ["Parks", 88, 72, 83]]),
    ("Housing in four neighbourhoods", "average monthly rent, average property floor area and distance from the city centre in four neighbourhoods in 2025", ["Neighbourhood", "Mean rent ($/month)", "Mean floor area (m²)", "Centre (km)"], [["Riverside", 1250, 72, 2.0], ["Old town", 1480, 58, 0.5], ["Meadow", 980, 95, 8.0], ["University", 1120, 64, 3.5]]),
    ("Farm production", "production and resource use on four farms of equal area in one year", ["Farm", "Crop yield (t)", "Water (000 m³)", "Workers"], [["A", 420, 68, 12], ["B", 510, 74, 15], ["C", 460, 52, 11], ["D", 390, 48, 9]]),
]

# Each is a simplified illustrative workflow, not technical operating advice.
_PROCESSES = [
    ("A community seed bank", "the stages in one community seed bank's system for collecting, storing and distributing seeds", ["Growers donate labelled seed samples", "Staff record the plant variety and collection date", "Samples are cleaned and dried", "A small sample is tested for germination", "Seeds are sealed in labelled packets", "Packets are stored in a cool room", "Members request seed packets for planting", "Growers return seeds from the next harvest"]),
    ("Refurbishing a shared bicycle", "how a workshop prepares a used bicycle for a community bicycle-sharing scheme", ["Used bicycles are collected", "Each frame is inspected", "Worn parts are removed", "Reusable parts are cleaned", "New brakes and tyres are fitted", "The bicycle is painted and numbered", "A mechanic checks its operation", "The bicycle enters the sharing scheme"]),
    ("Producing a local podcast", "the stages used by a community group to produce and publish a podcast episode", ["Listeners suggest a topic", "The team researches the subject", "An outline and interview questions are prepared", "Presenters record speech and interviews", "Recordings are edited", "Music and captions are added", "A second editor checks the episode", "The episode is published online"]),
    ("Preparing a museum exhibit", "the procedure followed by a small museum when preparing a new exhibit", ["A theme is selected", "Objects are chosen from storage", "Specialists inspect and clean the objects", "Researchers write short descriptions", "Display cases and lighting are arranged", "Objects and labels are installed", "A trial group visits the display", "The exhibit opens to the public"]),
    ("Reusing fabric offcuts", "a simplified process for turning fabric offcuts into reusable shopping bags", ["Factories send fabric offcuts", "Fabric is sorted by thickness", "Suitable pieces are washed and dried", "Panels and handles are cut", "Panels are stitched together", "Handles are attached", "Finished bags are checked", "Bags are packed for distribution"]),
    ("A rainwater garden system", "the sequence by which an illustrative rainwater garden collects runoff and allows it to enter the ground", ["Rain falls on a building roof", "Gutters collect the roof runoff", "A screen removes leaves", "A pipe carries water to a planted basin", "Water spreads across the basin", "Soil and plant roots retain some water", "Water passes through a gravel layer", "Remaining water soaks into the ground"]),
    ("Preparing a public walking trail", "how a council develops and opens a new public walking trail", ["Residents suggest a route", "Surveyors inspect the proposed route", "Land access is agreed", "A detailed trail plan is approved", "Workers prepare paths and drainage", "Signs and benches are installed", "Safety checks are completed", "The route opens to walkers"]),
    ("Making a printed community newsletter", "the steps a volunteer team follows to make a printed community newsletter", ["Residents submit articles", "An editor selects material", "Writers check names and dates", "Pages are laid out with photographs", "Proof copies are reviewed", "Final pages are sent to a printer", "Printed sheets are folded", "Volunteers distribute copies"]),
    ("A reusable food-container service", "how a reusable takeaway-container service operates", ["Clean containers are delivered to cafes", "A customer pays a refundable deposit", "Food is served in a container", "The customer returns the empty container", "The deposit is refunded", "Containers are collected centrally", "Containers are washed and inspected", "Clean containers return to cafes"]),
    ("Creating a digital archive", "the stages used to create a searchable digital archive of local photographs", ["Owners lend photographs", "Staff record ownership and dates", "Photographs are scanned", "Digital images are checked", "Descriptions and search tags are added", "Files are backed up", "Approved images are added to the website", "Original photographs are returned"]),
    ("Preparing a community theatre show", "the main stages in preparing a community theatre performance", ["A play is selected", "Performers attend auditions", "Roles are assigned", "Actors rehearse scenes", "Sets and costumes are prepared", "Technical rehearsals combine sound and lighting", "A full dress rehearsal is held", "The show opens to an audience"]),
    ("Restoring wooden furniture", "a simplified workshop process for restoring used wooden furniture", ["Used items arrive at the workshop", "Staff assess condition", "Loose sections are dismantled", "Damaged wooden pieces are replaced", "Surfaces are sanded", "Items are reassembled", "A protective finish is applied and dried", "Restored items enter a reuse shop"]),
    ("Managing a book-sharing collection", "how books pass through a neighbourhood book-sharing service", ["Residents donate books", "Volunteers check their condition", "Books receive category labels", "Titles are entered in a catalogue", "Books are placed at collection points", "Readers borrow books", "Readers return them to any collection point", "Returned books are checked and shelved"]),
]

# title, subject, years, six features before/after, access label.
# Items are arranged NW, NE, W, E, SW, SE; a central route runs N–S.
_MAPS = [
    ("Riverside learning centre", "the site of Riverside learning centre in 2000 and after redevelopment in 2025", "2000", "2025", ["Classrooms", "Car park", "Library", "Offices", "Grass field", "Storage"], ["Classrooms", "Science lab", "Library", "Cafe", "Sports hall", "Car park"], "Main path"),
    ("Hillview public park", "Hillview public park in 1995 and in 2025", "1995", "2025", ["Woodland", "Pond", "Car park", "Flower beds", "Open lawn", "Playground"], ["Woodland", "Pond", "Visitor centre", "Cafe", "Playground", "Sports court"], "Park walk"),
    ("A neighbourhood library", "the internal layout of a neighbourhood library in 2010 and following renovation in 2024", "2010", "2024", ["Book stacks", "Book stacks", "Reading room", "Desk", "Store", "Office"], ["Book stacks", "Study room", "Reading room", "Self-service", "Children's area", "Media room"], "Central aisle"),
    ("Meadow campsite", "the layout of Meadow campsite in 2005 and after improvements in 2025", "2005", "2025", ["Tents", "Tents", "Washrooms", "Office", "Open field", "Parking"], ["Cabins", "Tents", "Washrooms", "Reception", "Play area", "Parking"], "Access lane"),
    ("An old station site", "an old railway station site in 1990 and the same site after conversion to a community venue in 2024", "1990", "2024", ["Warehouse", "Engine shed", "Ticket hall", "Platform", "Parking", "Unused land"], ["Art studios", "Food hall", "Entrance hall", "Exhibition", "Parking", "Garden"], "Station walk"),
    ("Harbour visitor area", "a harbour visitor area in 2002 and after a redevelopment in 2025", "2002", "2025", ["Boat storage", "Fish market", "Parking", "Ticket office", "Workshop", "Open space"], ["Museum", "Fish market", "Cycle parking", "Ticket office", "Cafe", "Picnic area"], "Quay road"),
    ("Cedar primary school", "the grounds of Cedar primary school in 2000 and in 2025", "2000", "2025", ["Classrooms", "Classrooms", "Office", "Playground", "Car park", "Grass field"], ["Classrooms", "Library", "Office", "Playground", "Dining hall", "Sports court"], "School path"),
    ("A village shopping area", "a village shopping area in 1998 and following redevelopment in 2024", "1998", "2024", ["Grocer", "Bakery", "Post office", "Workshop", "Car park", "Empty plot"], ["Supermarket", "Bakery", "Post office", "Apartments", "Public square", "Car park"], "High street"),
    ("A youth activity centre", "the arrangement of rooms in a youth activity centre in 2012 and in 2025", "2012", "2025", ["Games room", "Store", "Reception", "Office", "Sports room", "Kitchen"], ["Media studio", "Music room", "Reception", "Study room", "Sports room", "Cafe"], "Main corridor"),
    ("Lakeside recreation site", "Lakeside recreation site in 1996 and after improvements in 2024", "1996", "2024", ["Woodland", "Boat shed", "Car park", "Office", "Grass field", "Picnic area"], ["Woodland", "Boat hire", "Car park", "Cafe", "Sports court", "Picnic area"], "Lake path"),
    ("A community market", "the layout of a community market in 2010 and in 2025", "2010", "2025", ["Vegetables", "Clothing", "Entrance", "Store", "Fish", "Parking"], ["Vegetables", "Crafts", "Entrance", "Food court", "Fish", "Cycle parking"], "Market aisle"),
    ("A neighbourhood service hub", "a neighbourhood service hub in 2008 and after a renovation in 2025", "2008", "2025", ["Council office", "Store", "Reception", "Meeting room", "Car park", "Garden"], ["Advice room", "Health room", "Reception", "Meeting room", "Library", "Garden"], "Access path"),
    ("Westfield sports ground", "Westfield sports ground in 1999 and in 2025", "1999", "2025", ["Tennis courts", "Grass field", "Changing", "Office", "Car park", "Store"], ["Tennis courts", "Indoor hall", "Changing", "Cafe", "Cycle parking", "Fitness room"], "Centre path"),
]

# Four fully authored essay tasks per book. Topics deliberately cover decisions
# at individual, community and policy levels without claiming empirical facts.
_ESSAYS = [
    ("Public libraries", "Some people think public libraries should spend more on quiet study spaces than on lending books. Others believe lending books should remain their main purpose.\n\nDiscuss both views and give your own opinion."),
    ("Reading for pleasure", "Schools should allow students to choose all the books they read for pleasure, rather than provide a recommended reading list.\n\nTo what extent do you agree or disagree?"),
    ("Sharing local knowledge", "In some communities, fewer young people know the stories and history of the area where they live.\n\nWhy might this happen, and what could communities do to address it?"),
    ("Free learning resources", "An increasing amount of educational material is available online without charge.\n\nDo the advantages of this development outweigh the disadvantages?"),
    ("Household energy decisions", "Some people believe governments should reward households that use less energy. Others argue that energy prices alone should encourage people to save.\n\nDiscuss both views and give your own opinion."),
    ("Repairing appliances", "Manufacturers should be required to make household appliances easy to repair, even if this increases the purchase price.\n\nTo what extent do you agree or disagree?"),
    ("Warm homes", "Some households find it difficult to keep their homes comfortably warm without spending a large part of their income.\n\nWhat problems can this create, and what measures could help?"),
    ("Shared facilities", "In some housing developments, residents share facilities such as laundry rooms and workspaces instead of having these in each home.\n\nIs this a positive or negative development?"),
    ("Adult learning", "Some employers offer paid time for workers to attend courses unrelated to their current jobs.\n\nWhat are the advantages and disadvantages of this policy?"),
    ("Assessment at college", "Practical projects should replace written examinations as the main way to assess college students.\n\nTo what extent do you agree or disagree?"),
    ("Choosing a qualification", "Some students choose a course mainly because it may lead to a high salary, while others choose a subject that interests them.\n\nDiscuss both views and give your own opinion."),
    ("Returning to education", "Adults who return to education often need to combine study with family and work responsibilities.\n\nWhat difficulties can this cause, and how could education providers help?"),
    ("Reliable public transport", "When improving public transport, governments should prioritise reliable everyday services over faster journeys between major cities.\n\nTo what extent do you agree or disagree?"),
    ("Charging for road use", "Some cities charge drivers to enter busy central areas.\n\nDo the advantages of this approach outweigh the disadvantages?"),
    ("Long journeys to work", "Many workers are willing to travel a long distance to work rather than move closer to their workplace.\n\nWhy do people make this choice, and is it generally beneficial?"),
    ("Transport planning", "Some people say that residents should have the final say on new transport projects in their area. Others believe these decisions should be made by specialists.\n\nDiscuss both views and give your own opinion."),
    ("Packaging responsibility", "Shops should accept used packaging from the products they sell and arrange for it to be reused or recycled.\n\nTo what extent do you agree or disagree?"),
    ("Waste reduction", "Although many people understand the need to reduce waste, they continue to buy goods they quickly throw away.\n\nWhat are the reasons for this, and what could encourage different behaviour?"),
    ("Second-hand goods", "Buying second-hand products has become an attractive option for some consumers.\n\nWhat are the advantages and disadvantages of buying goods this way?"),
    ("Public environmental campaigns", "Some people believe environmental campaigns are most effective when they focus on individual habits. Others think they should focus on changes by large organisations.\n\nDiscuss both views and give your own opinion."),
    ("Local cultural venues", "Local governments should fund small community arts venues even when these venues attract fewer visitors than major attractions.\n\nTo what extent do you agree or disagree?"),
    ("Learning through museums", "Some people think museums should mainly preserve and display objects. Others think they should provide more interactive activities for visitors.\n\nDiscuss both views and give your own opinion."),
    ("Creative hobbies", "Adults sometimes give up creative hobbies because they feel they are not sufficiently talented.\n\nWhy might this happen, and how can people be encouraged to continue?"),
    ("Digital cultural events", "Concerts, exhibitions and theatre performances can now be experienced online.\n\nDo the benefits of this development outweigh its drawbacks?"),
    ("Paying for water", "Some people believe every household should receive a basic amount of water free of charge, with payment required only for additional use.\n\nTo what extent do you agree or disagree?"),
    ("Protecting shared resources", "A community may need to limit individual choices in order to protect shared resources such as water and green space.\n\nWhat are the advantages and disadvantages of such limits?"),
    ("Public information", "Some people argue that local authorities should publish detailed information about the resources their communities consume. Others doubt that this information changes behaviour.\n\nDiscuss both views and give your own opinion."),
    ("Preparing for shortages", "Communities sometimes respond to resource shortages only after a serious problem occurs.\n\nWhy is preparation difficult, and what could improve it?"),
    ("School facilities", "Schools should keep their sports grounds and libraries open to local residents outside school hours.\n\nTo what extent do you agree or disagree?"),
    ("Working in school groups", "Some teachers ask students to complete most classroom activities in groups. Others prefer students to work individually.\n\nDiscuss both views and give your own opinion."),
    ("Student choice", "Allowing secondary-school students to choose more of their subjects can make education more relevant to them.\n\nDo the advantages of greater choice outweigh the disadvantages?"),
    ("Learning outside classrooms", "Schools sometimes struggle to arrange educational visits and outdoor activities.\n\nWhat may cause these difficulties, and how could they be overcome?"),
    ("Tourism and local life", "Popular destinations should limit the number of visitors at busy times, even if this reduces tourism income.\n\nTo what extent do you agree or disagree?"),
    ("Holiday accommodation", "Some travellers prefer accommodation owned by local residents, while others choose large hotel chains.\n\nDiscuss both preferences and give your own opinion."),
    ("Travelling closer to home", "Taking holidays within one's own country rather than travelling abroad can benefit both travellers and local communities.\n\nDo you think the advantages outweigh the disadvantages?"),
    ("Visitors beyond the main attractions", "Tourists often concentrate in a few well-known places while nearby areas receive very few visitors.\n\nWhy does this happen, and what could encourage a more balanced distribution?"),
    ("Convenient online shopping", "The convenience of shopping online encourages people to buy things they do not need.\n\nTo what extent do you agree or disagree?"),
    ("Local shops", "Some people think local shops deserve public financial support. Others believe shops should survive only if customers choose to use them.\n\nDiscuss both views and give your own opinion."),
    ("Delivery services", "More consumers expect products to be delivered on the same day they order them.\n\nIs this a positive or negative development?"),
    ("Buying less", "People may want to reduce their spending on possessions but find it difficult to change their shopping habits.\n\nWhat makes this difficult, and what practical steps could help?"),
    ("Automated customer service", "Businesses are replacing some human customer-service staff with automated systems.\n\nDo the advantages of this change outweigh the disadvantages?"),
    ("Service quality", "Companies should reward employees for the quality of their work rather than for the number of tasks they complete.\n\nTo what extent do you agree or disagree?"),
    ("Public feedback", "Some people think online customer reviews are the best way to improve services. Others believe direct communication with the provider is more useful.\n\nDiscuss both views and give your own opinion."),
    ("Clear instructions", "Customers sometimes find it difficult to understand the instructions supplied with products and services.\n\nWhat problems can this cause, and how can providers improve the situation?"),
    ("Green space in cities", "When urban land is limited, creating small parks throughout a city is more useful than creating one large park.\n\nTo what extent do you agree or disagree?"),
    ("Living in smaller homes", "Some people choose smaller homes so that they can live closer to work and public facilities.\n\nWhat are the advantages and disadvantages of this choice?"),
    ("Designing neighbourhoods", "Some people believe new neighbourhoods should contain a mix of homes, shops and workplaces. Others prefer these uses to be separated.\n\nDiscuss both views and give your own opinion."),
    ("Neighbours and community", "People living close to one another do not always know their neighbours.\n\nWhy might this be the case, and what could help people build stronger local relationships?"),
    ("Buying local food", "Consumers should give priority to food produced locally, even when food imported from elsewhere is cheaper.\n\nTo what extent do you agree or disagree?"),
    ("Urban food growing", "Unused spaces in cities are sometimes converted into community food gardens.\n\nDo the advantages of this practice outweigh the disadvantages?"),
    ("Food production skills", "Some people believe all children should learn how food is grown and prepared. Others think this is a responsibility for families rather than schools.\n\nDiscuss both views and give your own opinion."),
    ("Food waste at home", "Households may throw away food even when they are trying to save money.\n\nWhy can this happen, and what could help households waste less?"),
    ("Professional development", "Employees should be able to choose the training they receive, rather than having every course selected by their employer.\n\nTo what extent do you agree or disagree?"),
    ("Shorter working weeks", "Some organisations allow staff to work fewer days while keeping the same total weekly hours.\n\nWhat are the advantages and disadvantages of this arrangement?"),
    ("Experience and qualifications", "Some employers place greater value on practical experience than on academic qualifications. Others take the opposite approach.\n\nDiscuss both views and give your own opinion."),
    ("Starting a new job", "New employees may find it difficult to ask questions or seek help at work.\n\nWhat causes this problem, and how can organisations address it?"),
    ("Technology and independence", "Digital tools make people more independent because they can complete more tasks without assistance.\n\nTo what extent do you agree or disagree?"),
    ("Keeping personal information", "Many everyday services require users to create an account and provide personal information.\n\nDo the benefits of this practice outweigh the disadvantages?"),
    ("Teaching digital skills", "Some people think older adults should be offered free lessons in digital skills. Others believe technology should instead be designed so that lessons are unnecessary.\n\nDiscuss both views and give your own opinion."),
    ("Unreliable online information", "People sometimes share online information without checking whether it is accurate.\n\nWhy do they do this, and what could reduce the problem?"),
    ("Public sports facilities", "Governments should spend more on facilities for everyday exercise than on facilities for elite sporting events.\n\nTo what extent do you agree or disagree?"),
    ("Competing with friends", "Some people enjoy taking part in competitive activities with friends, while others prefer activities with no winners or losers.\n\nDiscuss both preferences and give your own opinion."),
    ("Recording personal activity", "Digital devices allow people to record and compare many aspects of their daily activity.\n\nIs this a positive or negative development?"),
    ("Maintaining a routine", "People often begin a new leisure activity enthusiastically but stop after a short time.\n\nWhat may cause this, and what can help people continue?"),
    ("Young people and volunteering", "Secondary-school students should complete a period of community service before they leave school.\n\nTo what extent do you agree or disagree?"),
    ("Helping local causes", "Some people prefer to support charities with money, while others prefer to give their time.\n\nDiscuss both approaches and give your own opinion."),
    ("Community decisions", "Local councils sometimes invite residents to help decide how a portion of public money is spent.\n\nWhat are the advantages and disadvantages of this approach?"),
    ("Sustaining volunteer groups", "Community organisations often depend on a small number of regular volunteers.\n\nWhat problems can this create, and how could more people be encouraged to participate?"),
    ("Preserving old buildings", "An old building should be adapted for a new use rather than kept exactly as it was, if this allows more people to benefit from it.\n\nTo what extent do you agree or disagree?"),
    ("Family traditions", "Some people think maintaining family traditions is very important. Others think each generation should create its own customs.\n\nDiscuss both views and give your own opinion."),
    ("Sharing cultural skills", "Traditional crafts can now be taught to learners around the world through online lessons.\n\nDo the advantages of this development outweigh the disadvantages?"),
    ("Local languages", "Some communities find that young people use their local language less often than older residents do.\n\nWhat might explain this change, and how could use of the language be encouraged?"),
    ("Preparing for future careers", "Education should prepare students to change careers throughout their lives, rather than train them for one occupation.\n\nTo what extent do you agree or disagree?"),
    ("Taking a year out", "Some young adults spend a year working or volunteering before beginning higher education.\n\nWhat are the advantages and disadvantages of this choice?"),
    ("Advice about important decisions", "Some people think young adults should rely mainly on their own judgement when making major decisions. Others think they should seek advice from older people.\n\nDiscuss both views and give your own opinion."),
    ("Planning ahead", "People sometimes give more attention to immediate needs than to long-term goals.\n\nWhy is this so, and what could help people achieve a better balance?"),
    ("Sharing tools and equipment", "Neighbourhoods should establish services that lend tools and equipment to residents instead of expecting every household to buy its own.\n\nTo what extent do you agree or disagree?"),
    ("Learning by making mistakes", "Some people believe that making mistakes is essential for learning. Others think learners benefit more from careful guidance that prevents mistakes.\n\nDiscuss both views and give your own opinion."),
    ("Flexible public buildings", "Public buildings are increasingly designed to serve several purposes, such as education, recreation and meetings.\n\nDo the advantages of this approach outweigh the disadvantages?"),
    ("Making services accessible", "Some public services are difficult to use for people with limited time, money or transport.\n\nWhat effects can this have on a community, and what could make services more accessible?"),
]


def _position_facts(panel):
    places = ("north-west", "north-east", "west", "east", "south-west", "south-east")
    labels = [item["label"] for item in panel["items"] if item["shape"] == "rect"]
    return panel["label"] + ": " + "; ".join(f"{place}: {label}" for place, label in zip(places, labels))


def _make_diagram(index):
    kind = ("line", "bar", "pie", "table", "process", "maps")[index % 6]
    row = index // 6
    reference = "All data and locations in this task are invented practice examples."
    if kind in ("line", "bar"):
        title, subject, labels, unit, series = (_LINES if kind == "line" else _BARS)[row]
        diagram = {"kind": kind, "title": title, "y_label": unit,
                   "series": [{"name": name, "values": values} for name, values in series]}
        diagram["x_labels" if kind == "line" else "categories"] = labels
        intro = f"The {'line graph' if kind == 'line' else 'bar chart'} below shows {subject}."
    elif kind == "pie":
        title, subject, labels, year1, values1, year2, values2 = _PIES[row]
        diagram = {"kind": kind, "title": title, "pies": [
            {"label": year, "slices": [{"name": name, "value": value} for name, value in zip(labels, values)]}
            for year, values in ((year1, values1), (year2, values2))]}
        intro = f"The pie charts below show {subject}. All figures are percentages."
    elif kind == "table":
        title, subject, headers, values = _TABLES[row]
        diagram = {"kind": kind, "title": title, "headers": headers, "rows": values}
        intro = f"The table below gives information about {subject}."
    elif kind == "process":
        title, subject, steps = _PROCESSES[row]
        diagram = {"kind": kind, "title": title, "steps": steps}
        intro = f"The diagram below shows {subject}."
    else:
        title, subject, before, after, labels1, labels2, route = _MAPS[row]
        boxes = [(5, 7, 35, 24), (60, 7, 35, 24), (5, 39, 35, 22),
                 (60, 39, 35, 22), (5, 69, 35, 24), (60, 69, 35, 24)]
        panels = []
        for year, labels in ((before, labels1), (after, labels2)):
            items = [{"shape": "road", "points": [(50, 3), (50, 97)], "label": route}]
            for i, (label, (x, y, w, h)) in enumerate(zip(labels, boxes)):
                items.append({"shape": "rect", "x": x, "y": y, "w": w, "h": h,
                              "label": label, "fill": ["#dbeafe", "#fef3c7", "#dcfce7", "#ede9fe", "#fee2e2", "#e0f2fe"][i]})
            panels.append({"label": year, "items": items})
        diagram = {"kind": kind, "title": title, "panels": panels}
        intro = f"The plans below show {subject}. North is at the top of both plans."
        reference += "\nNorth is at the top. The central north–south route remains in the same position.\n"
        reference += "\n".join(_position_facts(panel) for panel in panels)
        reference += "\nThe diagrams show locations and uses, not exact floor areas."
    return title, intro, deepcopy(diagram), reference


def build_writing_test(book, test_number):
    """Return one stable original mock, for books 1–20 and tests 1–4."""
    if not isinstance(book, int) or not isinstance(test_number, int) or not 1 <= book <= 20 or not 1 <= test_number <= 4:
        raise ValueError("Original writing tests use books 1–20 and tests 1–4.")
    index = (book - 1) * 4 + test_number - 1
    title, intro, diagram, reference = _make_diagram(index)
    essay_title, essay = _ESSAYS[index]
    return {
        "id": 1000 + book * 10 + test_number,
        "book": book,
        "test_number": test_number,
        "original": True,
        "title": f"Practice Book {book:02d} · Test {test_number}",
        "test_type": "academic",
        "content_version": 1,
        "task1": {
            "title": title,
            "prompt": f"You should spend about 20 minutes on this task.\n\n{intro}\n\n{TASK1_END}",
            "diagram": diagram,
            "reference_facts": reference,
        },
        "task2": {
            "title": essay_title,
            "prompt": f"You should spend about 40 minutes on this task.\n\n{essay}\n\n{TASK2_END}",
            "diagram": None,
        },
    }
