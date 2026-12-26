"""Planets in the nakshatras, from the Navgraha Astrology course (added 26 Dec 2026 on the owner's request).

  THEMES    one line for each of the 27 nakshatras, Ashwini first, from the course's book on the nakshatras, which itself
            follows Vic DiCara's "27 Stars, 27 Gods".
  READINGS  the first six nakshatras in full, from lectures 1 to 6: (nakshatra, kind, of, may show, take care, check, source).
            kind is about (the nakshatra's principle), pada (of 1-4), planet (of the Lagna or a graha) or house (of 1-12).

Everything here is written in our own words. The lectures offer their meanings as possibilities to weigh with the whole
chart, never as events that must happen, and so do these rows: "may show" is the column's heading, and a cell the lecture
has nothing for is left blank. Nothing here is from Shanthi Madam's classes.

apply_teacher_slides.apply_navgraha() adds both tables to session23_rules.json. A later lecture is one more entry in _FULL.
"""

BOOK = "Navgraha Astrology · 27 nakshatras book, ch. {}"
LECTURE = "Navgraha Astrology · Lecture {}, {}"

_THEMES = [
    ("Ashwini", "Quick help and fresh starts: healing, repair and renewed strength"),
    ("Bharani", "Carrying a responsibility until it is ready; limits that serve a purpose"),
    ("Krittika", "Sorting and purifying: a sharp tool that must be guided by care"),
    ("Rohini", "Steady growth: turning an idea into something real and fruitful"),
    ("Mrigashira", "The search: curiosity that looks for what truly satisfies"),
    ("Ardra", "The storm that clears the air: effort and renewal after upheaval"),
    ("Punarvasu", "Return and second chances: harmony found again in a new form"),
    ("Pushya", "Nourishment and good guidance, given and received"),
    ("Ashlesha", "The embrace: strong bonds that can support or can hold too tightly"),
    ("Magha", "Inheritance and position: honouring those who came before by using it well"),
    ("Purva Phalguni", "Joy, affection and the arts, kept healthy by restraint"),
    ("Uttara Phalguni", "Lasting friendship and promises that are kept"),
    ("Hasta", "Skilled hands guided by an alert mind"),
    ("Chitra", "Design and craftsmanship: beauty joined to exact measurement"),
    ("Swati", "Independence that bends without breaking"),
    ("Vishakha", "One chosen goal, pursued with full energy"),
    ("Anuradha", "Friendship and devotion: a goal pursued out of goodwill"),
    ("Jyeshtha", "Seniority used to protect others; greatness completed by humility"),
    ("Mula", "Going to the root of a matter and letting go of what is not essential"),
    ("Purva Ashadha", "Gentle strength that refreshes, adapts and does not give up"),
    ("Uttara Ashadha", "Lasting success through many talents working together"),
    ("Shravana", "Listening: learning patiently before trying to master"),
    ("Dhanishta", "Rhythm and practical action: many abilities keeping the same beat"),
    ("Shatabhisha", "Looking beneath the surface for hidden causes and for what heals"),
    ("Purva Bhadrapada", "A demanding change: leaving the old for something more meaningful"),
    ("Uttara Bhadrapada", "Calm depth: staying steady while things change"),
    ("Revati", "Safe completion: guiding, feeding and protecting others on the way"),
]
THEMES = [(i, name, theme, BOOK.format(i)) for i, (name, theme) in enumerate(_THEMES, 1)]

_FULL = {}

_FULL["Ashwini"] = dict(
    lecture=1,
    about=("Swift help that gets something working again: starting, rescuing, repairing or replacing, often by an unusual route.",
           "Haste, recklessness, stepping in too much, or starting many things and finishing few.", ""),
    pada=[
        ("Action, speed and hands-on work: sport, machines, emergency work or starting a venture.", "Impatience and needless risks.", ""),
        ("Beauty, comfort and restoring things of value: skin and beauty care, fine vehicles, renovation.", "", ""),
        ("Information and clever technique: research, diagnosis, recovering data, communication and negotiation.", "", ""),
        ("Care and protection: nursing, looking after children or animals, counselling and helping people recover.", "", ""),
    ],
    planet={
        "Lagna": ("A quick, independent way of meeting life, with the urge to begin and to help.", "", ""),
        "Sun": ("Leadership in care or service, quick decisions and recognition through helping.", "", ""),
        "Moon": ("Quick feelings, a caring nature and an interest in healing or rescue.", "", ""),
        "Mars": ("Engineering, surgery, motor sport or emergency work: precise action under time pressure.", "", ""),
        "Mercury": ("Investigation, diagnosis, gathering information and technical invention.", "", ""),
        "Jupiter": ("Medical or specialised teaching, and healing with a spiritual side.", "", ""),
        "Venus": ("Beauty and rejuvenation work, and a liking for fine vehicles.", "", ""),
        "Saturn": ("Rehabilitation, machinery and patient restoring of old things.", "", ""),
        "Rahu": ("Advanced medical technology, aviation and unusual research.", "", ""),
        "Ketu": ("Specialised healing, hidden knowledge and uncommon solutions.", "", ""),
    },
    house=[
        ("Fast action and independent starts.", "", ""),
        ("Income through healing, vehicles or technical services.", "", ""),
        ("Communication, short journeys and close ties with brothers and sisters.", "", ""),
        ("Vehicles, restoring property, or a place of care.", "", ""),
        ("An inventive mind and quick, creative learning.", "", ""),
        ("Medical, technical or emergency service.", "", ""),
        ("A partner or clients linked with care, transport or technical work.", "", ""),
        ("Investigation, repair work and confidential knowledge.", "", ""),
        ("Specialised higher study and spiritual healing.", "", ""),
        ("Work built on speed, healing, rescue or rebuilding.", "", ""),
        ("Gains through innovation and professional contacts.", "", ""),
        ("Hospitals, recovery centres and journeys abroad.", "", ""),
    ])

_FULL["Bharani"] = dict(
    lecture=2,
    about=("Holding something through its difficult stage and releasing it when it is ready: duty, limits, fair judgment and completion.",
           "Overload, resentment, controlling others, or refusing to let go.", ""),
    pada=[
        ("Taking public responsibility: leading a team to a deadline or putting one's own name to the work.",
         "Pride in being right, and rules imposed without asking.", "Sun, Mars and Venus; the 9th and 10th houses"),
        ("Precision and correction: quality checks, editing, records and method.",
         "Perfectionism, criticism and endless adjustment.", "Mercury, Saturn and Mars; the 6th and 10th houses"),
        ("Fair exchange: negotiation, partnership, design and work with clients.",
         "Giving way too long and then quarrelling; overspending.", "Venus, Mercury and Jupiter; the 7th house"),
        ("Deep repair: research, confidential work, recovery and staying power.",
         "Power struggles, or holding on to what is finished.", "Mars, Saturn and Mercury; the 6th, 8th and 10th houses"),
    ],
    planet={
        "Lagna": ("Resilience, a strong sense of personal duty and enterprise built on real value.",
                  "Balancing one's own wishes with give and take.", "Mars, Venus and the Moon"),
        "Sun": ("Stewardship and leadership where rules matter; answering openly for results.",
                "Clashes over authority; finding review hard to accept.", "The 9th and 10th houses"),
        "Moon": ("Caring for others, running a household and helping people through changes.",
                 "Feeling overburdened, or finding it hard to step back.", "The 4th house, the Moon's phase, Venus and Saturn"),
        "Mars": ("Technical work, making things, leading operations and removing what is faulty.",
                 "Haste, being too forceful, and conflict over wants.", "The houses Mars rules, and Venus"),
        "Mercury": ("Contracts, audit, editing, licensing and careful trouble-shooting.",
                    "Arguments over wording; paperwork left unfinished.", "The 2nd, 6th, 7th and 10th houses"),
        "Jupiter": ("Legal or ethical counsel, structured teaching and care of resources.",
                    "Being too strict about morals, or promising more than one can carry.", "The 5th, 6th, 9th and 10th houses"),
        "Venus": ("Creative production, negotiated partnerships and design with commercial value.",
                  "Costly wishes and unequal exchange.", "Mars, and the 2nd, 5th, 7th and 10th houses"),
        "Saturn": ("Long-lasting work, sober responsibility and seeing things through.",
                   "Backlogs, heavy duties and inflexibility.", "Mars, Venus and any cancellation of Saturn's debility"),
        "Rahu": ("Strong ambition, new systems, research and high-pressure commercial work.",
                 "Oversized risks and the pull to bend rules.", "The sign lord Mars, the star lord Venus and planets with Rahu"),
        "Ketu": ("Simplifying, specialised technical work, research and quiet study.",
                 "Leaving too early, or going cold on commitments.", "Mars, Venus and the 8th, 10th and 12th houses"),
    },
    house=[
        ("Self-directed responsibility, initiative and creative enterprise.", "Living only through duty.", "Mars, Venus and the Moon"),
        ("Creating value, family resources, settling accounts and measured speech.", "Costly commitments and hard words.",
         "The 2nd lord, Jupiter and Venus"),
        ("Skill, advocacy, technical communication and practical initiative.", "Friction with colleagues; repeated revisions.",
         "The 3rd lord, Mercury and Mars"),
        ("Looking after property and people at home; renovation.", "Domestic duties and repairs.", "The 4th lord, the Moon and Mars"),
        ("Creative work that ripens slowly, education and research.", "Pressure and perfectionism over results.", "The 5th lord and Jupiter"),
        ("Service, compliance, settling disputes and putting things right.", "Workload and disputes left open.",
         "The 6th lord, Saturn and Mars"),
        ("Contracts, clients and clearly defined commitments.", "Unequal agreements.", "The 7th lord, Venus and the Navamsha"),
        ("Research, restoration, confidential work and shared resources.", "Complicated obligations; the same repair again and again.",
         "The 8th lord, Saturn and Mars"),
        ("Ethics, teaching, mentoring and long-term vision.", "Rigid principles; differences with mentors.",
         "The 9th lord, Jupiter and the Sun"),
        ("Authority, production, operations and delivering on time.", "High accountability and difficult changes of role.",
         "The 10th lord, the Sun and Saturn"),
        ("Returns on finished projects, negotiated gains and useful networks.", "Gains that come with obligations.",
         "The 11th lord, Venus and Jupiter"),
        ("Closing matters, work behind the scenes and controlled spending.", "Unplanned expense; trouble letting go.",
         "The 12th lord, Saturn and Ketu"),
    ])

_FULL["Krittika"] = dict(
    lecture=3,
    about=("Controlled fire: separating what is useful from what is not, refining it, and feeding and protecting others.",
           "Harsh criticism, overcorrection, or rejecting something too soon.", ""),
    pada=[
        ("Purposeful action guided by belief or training: command, coaching and technical education.",
         "Conviction hardening into impatience or moral superiority.", "Jupiter, Mars and the Sun"),
        ("Method and durability: operations, machinery, food production, budgets and standards.",
         "Too much control; heavy work demands.", "Venus and Saturn"),
        ("Systems and teams: quality testing, process redesign, networks and community service.",
         "Impersonal standards that overlook people.", "Mercury and Saturn"),
        ("Compassionate care: feeding, counselling, charity and spiritual practice.",
         "Self-sacrifice without limits; uneven standards.", "Jupiter, the Moon and Venus"),
    ],
    planet={
        "Lagna": ("Direct presence, protective instincts and practical judgment.", "Seeming severe under pressure.",
                  "The Lagna lord, the Sun and the Navamsha"),
        "Sun": ("Disciplined leadership, authority over standards and recognition for decisive action.",
                "Rigidity; disputes with superiors.", "The Sun's dignity; the 9th and 10th houses"),
        "Moon": ("Shared caregiving, food and provisions, and good judgment in the household.",
                 "Emotional criticism; care divided among many.", "The 4th and 5th houses and the Moon's strength"),
        "Mars": ("Precise tools, work with fire or energy, technical protection and command.",
                 "Haste and reactions out of proportion.", "Saturn and Mercury; the 6th, 8th and 10th houses"),
        "Mercury": ("Editing, audit, exact speech, documentation and trouble-shooting.",
                    "Being overcritical, or telling something too early.", "The 2nd, 3rd and 10th houses, and Jupiter"),
        "Jupiter": ("Mentoring, guardianship and the teaching of ethics and standards.",
                    "Rigid moral judgments; taking on too much.", "The 5th and 9th houses, and the Moon"),
        "Venus": ("Food, beauty, selective design, craftsmanship and care through resources.",
                  "Perfectionism in taste or relationships.", "The 2nd, 7th and 10th houses"),
        "Saturn": ("Industrial systems, disciplined procedure, quality standards and lasting responsibility.",
                   "Inflexible rules and heavy workloads.", "The house Saturn is in and those it rules"),
        "Rahu": ("Advanced or unusual technical skill, wide networks and new associations.",
                 "Overreach, fixation or losing sight of oneself.", "The sign lord, the Sun and planets with Rahu"),
        "Ketu": ("Precise pruning, repair, inner discipline and knowing what to discard.",
                 "Withdrawing or cutting off abruptly.", "The sign lord and the house Ketu is in"),
    },
    house=[
        ("A direct manner and a selective approach.", "", "The Lagna lord and the Sun"),
        ("Provisions, precise speech and trade in food.", "", "The Moon, Mercury and Venus"),
        ("Tools, editing and operational skills.", "", "Mars and Mercury"),
        ("Shared caregiving, the family kitchen and upkeep of property.", "", "The Moon and the 4th lord"),
        ("Mentoring, structured training and care of children.", "", "Jupiter and the 5th lord"),
        ("Inspection, medical service and safety procedures.", "", "Mars, Saturn and Mercury"),
        ("Clear standards and negotiated responsibilities in partnership.", "", "Venus and the 7th lord"),
        ("Forensic or repair work, and care with sensitive information.", "", "The 8th lord"),
        ("Ethical judgment, ritual and mentorship.", "", "Jupiter and the Sun"),
        ("Industrial, technical, food, care or managerial work.", "", "The 10th lord"),
        ("Coordinating many contributors and running quality systems.", "", "The 11th lord"),
        ("Hospitals, spiritual service, remedial work or work abroad.", "", "The 12th lord"),
    ])

_FULL["Rohini"] = dict(
    lecture=4,
    about=("What gets steady attention grows: patient cultivation of a home, a skill, a resource or a business.",
           "Overgrowth: possessiveness, favouritism, or using up what sustains one.", ""),
    pada=[
        ("Active cultivation: starting projects, building, clearing ground and competing for customers.",
         "Pushing growth faster than resources allow.", "Mars and its link with the Moon"),
        ("Lasting value: a brand, property, an art or savings built up over time.",
         "Fixed preferences that block change.", "Venus and the house of the lord placed here"),
        ("Growth through exchange: sales, logistics, media, teaching and many clients.",
         "Spreading too thin.", "Mercury and the houses it rules"),
        ("Nurtured growth: home services, food, children's development and recurring needs.",
         "Dependency, or attention unevenly shared.", "The Moon"),
    ],
    planet={
        "Lagna": ("Building durable skills, relationships and comfortable surroundings.",
                  "Fixed preferences; investing too much in comfort.", "Venus and the Moon"),
        "Sun": ("Building up an institution, setting standards and sponsoring talent.",
                "Favouritism, or insisting on credit.", "Venus, Saturn and the 10th and 11th houses"),
        "Moon": ("Emotional security, nurturing, and work serving homes, food or the public.",
                 "Growing dependent on one source of comfort.", "The Moon's phase and the house it rules"),
        "Mars": ("Growth through machinery, land, building and practical initiative.",
                 "Haste and overextension.", "Venus, and the 4th and 10th houses"),
        "Mercury": ("Trade, distribution, stock, customer knowledge and earning from ideas.",
                    "Too many lines at once; promising too much.", "The 2nd, 7th and 11th houses, and Saturn"),
        "Jupiter": ("Cultivating knowledge, students, institutions and family resources.",
                    "Growth without limits straining the budget.", "Venus, the Moon and the 5th and 9th houses"),
        "Venus": ("Refined, desirable things and places: design, jewellery, hospitality, interiors.",
                  "Comfort-seeking and spending on looks.", "The 7th house for relationships, the 10th for work"),
        "Saturn": ("Slow, solid growth: infrastructure, storage, land and long-term care.",
                   "Delays, heavy obligations and rigid sharing of resources.", "Venus, the Moon and Saturn's Navamsha"),
        "Rahu": ("Stronger demand, brand visibility, and new technology or trade.",
                 "Speculative growth and an appetite that is hard to satisfy.", "Venus and the Rahu-Ketu axis"),
        "Ketu": ("A narrow specialist craft, quiet production and simplifying.",
                 "Losing interest in something that still needs care.", "Venus, planets with Ketu, and Rahu opposite"),
    },
    house=[
        ("Cultivating skills, appearance, resources and stability.", "", "Venus, the Moon and the Navamsha"),
        ("Savings, voice, food, family enterprise and valuable goods.", "", "The 2nd lord, and real income and duties"),
        ("Skill development, marketing, transport and sales.", "", "The 3rd lord, Mercury and Mars"),
        ("Home, land, vehicles, food security and caregiving.", "", "The 4th lord, the Moon and Mars"),
        ("Children, education, creative production and growing ideas.", "", "The 5th lord and Jupiter"),
        ("Service, maintenance, nutrition and steady routine work.", "", "The 6th lord, Saturn and Mercury"),
        ("Client relationships, trade in products and shared values.", "", "The 7th lord and the Navamsha"),
        ("Joint assets, renewal, research and care of what is handed down.", "", "The 8th lord, Saturn and Jupiter"),
        ("Mentorship, educational institutions and long-distance trade.", "", "The 9th lord and Jupiter"),
        ("A profession in production, value, resource management or care.", "", "The 10th lord and actual skills"),
        ("Growing an audience, networks, sales and repeated gains.", "", "The 11th lord, Mercury and Saturn"),
        ("Spending, retreat, protected places, storage or resources abroad.", "", "The 12th lord, the Moon and Saturn"),
    ])

_FULL["Mrigashira"] = dict(
    lecture=5,
    about=("A search that ends in satisfaction: noticing signs, comparing, and finding what really answers the need.",
           "Endless comparing, restlessness, or changing the goal each time.", ""),
    pada=[
        ("Choosing and presenting quality: premium products, brands and leading a team's search.",
         "Wanting recognition more than the right fit.", "The Sun, Venus and the 2nd, 5th and 10th houses"),
        ("Technical refinement: testing, classification, measurement and fine craft.",
         "Checking again and again.", "Mercury"),
        ("Exchange and agreement: contacts, pricing, sales, negotiation and design research.",
         "Letting the search depend on others' approval.", "Venus"),
        ("Deep inquiry: technical research, risk analysis and confidential problem-solving.",
         "Fixation, secrecy or a combative approach.", "Mars, and the 6th, 8th and 10th houses"),
    ],
    planet={
        "Lagna": ("An investigative approach: observe, compare, locate, then act.",
                  "Changing aims; unease with uncertainty.", "The Lagna lord, Mars and the Moon"),
        "Sun": ("Leading the search for a reliable solution, with a network of experts.",
                "Clinging to a favourite answer, or wanting credit for it.", "Mars, the sign lord and the 9th and 10th houses"),
        "Moon": ("Sensitive understanding of what people need, and restorative routines.",
                 "Shifting interests; needing constant reassurance.", "The Moon's phase, the sign lord and the 4th house"),
        "Mars": ("Energetic investigation, sourcing and finding the way.",
                 "Impatience, and chasing past the useful point.", "Mercury, Saturn and the houses Mars rules"),
        "Mercury": ("Collecting data, interviewing, sourcing, analysis and technical communication.",
                    "Too many options; messages passed on unchecked.", "Jupiter, Saturn and Mars"),
        "Jupiter": ("Research, teaching, expert guidance and advanced study.",
                    "Overconfidence in a theory that is not yet tested.", "The 5th, 9th and 10th houses, Mars and Mercury"),
        "Venus": ("A search for fine materials, flavours, designs or the right partner.",
                  "Over-comparing and unrealistic preferences.", "The 2nd and 7th houses, and the Moon"),
        "Saturn": ("Systematic observation, repeated tests, logistics and patience.",
                   "Slow decisions; fear of missing a detail.", "The 6th, 10th and 11th houses, and the sign lord"),
        "Rahu": ("New technology, sourcing abroad, unexplored markets and unusual networks.",
                 "Chasing novelty and following misleading leads.", "The sign lord, Mars, Mercury and Jupiter"),
        "Ketu": ("Narrow expertise and drawing out the essential from what is complex.",
                 "Dropping a search abruptly; overlooking practical needs.", "Mars, Jupiter and the 8th and 12th houses"),
    },
    house=[
        ("An exploring outlook and goals that evolve.", "", "The Lagna lord"),
        ("Comparing prices, sourcing, ingredients and collecting.", "", ""),
        ("Interviews, fieldwork, navigation, tools and writing.", "", ""),
        ("Looking for the right home, place of study or emotional security.", "", ""),
        ("Inquiry, prototypes and learning through research.", "", ""),
        ("Testing, trouble-shooting and solving practical problems.", "", ""),
        ("Comparing offers, seeking collaborators and negotiating.", "", ""),
        ("Investigation, weighing risk and confidential information.", "", ""),
        ("Seeking teachers, specialist study and travel for knowledge.", "", ""),
        ("Research, sourcing, technical processes, communication or restorative service.", "", ""),
        ("Finding suppliers, contacts and information.", "Goals that keep changing.", ""),
        ("Remote sourcing, research abroad, rest and the cost of a search.", "", ""),
    ])

_FULL["Ardra"] = dict(
    lecture=6,
    about=("Determined effort at an unstable point: finding the real fault, facing it and building a workable new order.",
           "Reacting out of proportion, dwelling on troubles, or breaking without rebuilding.", ""),
    pada=[
        ("A search for meaning and wider knowledge: research, teaching, law or the environment.",
         "Conviction running ahead of the evidence.", "Jupiter and Mercury; the 5th and 9th houses"),
        ("Method and endurance: engineering, maintenance, audit and long repair work.",
         "Frustration with limits; effort without visible progress.", "Saturn"),
        ("Systems and groups: digital platforms, large organisations and shared research.",
         "Feeling apart from the group; leaning too much on technical fixes.", "Mercury and Saturn; the 3rd and 11th houses"),
        ("Compassion and imagination: healing support, reflective writing and work behind the scenes.",
         "Mixing up intuition and fact.", "Jupiter and Mercury"),
    ],
    planet={
        "Lagna": ("A problem-solving outlook, adaptability and a wish for accurate explanations.",
                  "Identifying with crises; impatience with uncertainty.", "Mercury and the Moon"),
        "Sun": ("Leadership in reform, incident management, oversight or public communication.",
                "Conflict with authority; defensive pride.", "The 9th and 10th houses, and Saturn"),
        "Moon": ("Putting feelings into words, supporting others and adapting to changes at home.",
                 "Dwelling on worries; needs left unspoken.", "The Moon's phase and strength, and the 4th lord"),
        "Mars": ("Engineering, emergency logistics and targeted repair.",
                 "Impatience, needless confrontation and shortcuts.", "Saturn, Mercury and the 3rd, 6th and 10th houses"),
        "Mercury": ("Diagnosis, reporting, software, research and technical trade.",
                    "Rumour, overanalysis and decisions that keep changing.", "Planets with Mercury, combustion and the Navamsha"),
        "Jupiter": ("Technical education, research ethics, arbitration and restorative institutions.",
                    "Conclusions overstated beyond the facts.", "The 5th, 9th and 10th houses"),
        "Venus": ("Negotiation, restoring harmony and creative treatment of difficult themes.",
                  "Unsettled preferences and friction in relationships.", "The 7th lord, and the 2nd, 4th, 7th and 10th houses"),
        "Saturn": ("Maintenance, compliance, infrastructure and disciplined research.",
                   "Long strain, rigidity and a gloomy view.", "Mercury, and the 6th, 8th and 10th houses"),
        "Rahu": ("Advanced technology, networks across borders and inventive problem-solving.",
                 "Obsession, exaggerated claims and growing dissatisfaction.", "Mercury and planets with Rahu"),
        "Ketu": ("Fine fault-finding, focused research, and contemplative or restorative work.",
                 "Withdrawing abruptly or ignoring the context.", "Mercury and Rahu opposite"),
    },
    house=[
        ("Adaptability, a technical turn of mind and a changing way of presenting oneself.", "", "The Lagna lord, the Sun and the Moon"),
        ("Direct speech, technical earnings and rethinking family finances.", "", "The 2nd lord, Jupiter and Mercury"),
        ("Reporting, writing, networks and persistent building of skills.", "", "The 3rd lord, Mars and Mercury"),
        ("Repairs, reorganising or moving home, and open family talk.", "", "The 4th lord, the Moon and Mars"),
        ("Learning by experiment, research and inventive expression.", "", "The 5th lord, Jupiter and Mercury"),
        ("Trouble-shooting, compliance, emergency or medical service.", "", "The 6th lord, Mars and Saturn"),
        ("Technical clients, hard negotiations and expectations reset together.", "", "The 7th lord, Venus and Jupiter"),
        ("Forensic work, insurance claims, investigation and research.", "", "The 8th lord, Saturn and Mercury"),
        ("Critical inquiry, ethics, scientific study and reform.", "", "The 9th lord, Jupiter and the Sun"),
        ("Engineering, diagnostics, communication, operations or reform.", "", "The 10th lord, the Sun, Saturn and Mercury"),
        ("Digital communities, technical teams and revised goals.", "", "The 11th lord, Mercury and Rahu"),
        ("Research behind the scenes, international systems and restorative retreat.", "", "The 12th lord, Saturn and Jupiter"),
    ])


def _rows():
    out = []
    for name, d in _FULL.items():
        src = LECTURE.format(d["lecture"], name)
        out.append((name, "about", "", *d["about"], src))
        out += [(name, "pada", i, *t, src) for i, t in enumerate(d["pada"], 1)]
        out += [(name, "planet", p, *t, src) for p, t in d["planet"].items()]
        out += [(name, "house", i, *t, src) for i, t in enumerate(d["house"], 1)]
    return out


READINGS = _rows()
