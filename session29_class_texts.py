"""The class of 28 Nov 2026 (Session 29): her bhāva-by-bhāva readings of real charts — the S27 chart (4th and 7th),
the Tula-Lagna chart (S27 Chart 2) and her Chart 3 (S28) — then the assignment chart's Lagna, and her answers.

(Not the slide deck named "S29" in some source fields: that is an earlier term's deck on strength and the daśās. The
slides of this class repeat the S27 and S28 decks the app already holds, plus the assignment chart.)

  GRAHA_IN_BHAVA_EXTRA  (planet, house) -> her points in class, added after the points already there (Extra column);
  LORD_IN               (lord_of, sits_in, text): her explanation of a lord in a bhāva, new S23_BhavaLordIn rows;
  ASPECT_ADD            (planet, aspect) -> her explanation, added to that S23_AspectMeaning row;
  ASPECT_NEW            (planet, aspect, text): new S23_AspectMeaning rows (aspect None: the planet's aspects in general);
  CHART_READINGS        (kind, planet, with, house, condition, text): new S23_ChartReadings rows — what she read from a
                        planet in or aspecting a bhāva, or aspecting a planet or a lord, wherever the same holds;
  RELATION_ADD          (a, b) -> her line on that pair, added to the S23_GrahaPair Relation;
  REMEDIES              (topic, text, houses, source): her general answers as tips.

One of her rules is code, in the placement line of a bhāva lord (bhava_rules.placement and its twins): wherever the 8th
lord sits, that bhāva becomes the source of worry and tension (EIGHTH_LORD_RULE).

Not taken in: her answer that a Parivartana removes the effect of debilitation (so a Viparīta Rāja yoga of two
debilitated lords still works) — a Q&A answer on strength, which the user's ruling of 20 Nov 2026 leaves out; and the
yogakāraka as a role — she will teach the yogas in a later class, so her line on it is a tip for now.

apply_teacher_slides.apply_s29_class() turns these into the S23_ rows of session23_rules.json.
"""

SOURCE = "Class 28 Nov 2026"
PREFIX = "In class (28 Nov 2026): "

EIGHTH_LORD_RULE = "Wherever the 8th lord sits, that bhāva becomes the source of worry and tension."

# (planet, house) -> her points, after the points already there
GRAHA_IN_BHAVA_EXTRA = {
    ("Ketu", 1): [
        "Not bothered about appearance — the clothes, or grey hair left uncoloured; simple-minded, detached and "
        "intuitive.",
    ],
    ("Rahu", 1): [
        "Gives a lot of importance to appearance and dresses attractively, but in an unconventional, different style.",
    ],
    ("Sun", 4): [
        "The mother comes from a very good family; she can be dominating.",
    ],
    ("Venus", 4): [
        "The mother is beautiful, good-looking and fair.",
    ],
    ("Ketu", 4): [
        "A malefic in the 4th: no peace of mind at home, and not attached to the family.",
        "Little attachment to studies, with breaks in education.",
        "Owns things such as a vehicle but hardly uses them — it stays parked, under a cover.",
    ],
    ("Jupiter", 3): [
        "A benefic in the 3rd: its matters come easily, without much effort; a good relationship with the younger "
        "siblings.",
        "Good written communication — prefers writing to speaking — with big handwriting.",
    ],
    ("Mars", 5): [
        "The first child is a son (Mars is a male planet), with Mars's anger, aggression and courage.",
        "Mars is the planet of surgery and the 5th is the stomach: a surgery in that region is possible.",
    ],
    ("Sun", 5): [
        "The child is a son (the Sun is a male planet).",
    ],
    ("Venus", 6): [
        "Venus is the hormones: health issues of hormonal imbalance, such as thyroid, and indigestion.",
        "The enemies may be women — the wife, a daughter, or female colleagues at work.",
    ],
    ("Moon", 7): [
        "The spouse is soft-minded, motherly, emotional and sensitive, with a round, fair face.",
        "Wherever the Moon is, the mind is: the mind is always on business and partnership; the planet in the 7th "
        "shows the kind of business — the Moon's are agriculture, food grains and dairy.",
    ],
    ("Rahu", 7): [
        "An unconventional marriage; the spouse may be from another culture, region or country, and dominating.",
    ],
    ("Jupiter", 7): [
        "Jupiter keeps the marriage lasting, despite the differences.",
    ],
    ("Saturn", 9): [
        "A malefic in the 9th: the relationship with the father is not easy; the native puts in a lot of effort to "
        "please him.",
    ],
    ("Moon", 12): [
        "As a benefic the Moon in the 12th still gives fairly good sleep (less so when it is debilitated).",
    ],
}

# (lord_of, sits_in, text) — her explanations in class
LORD_IN = [
    (1, 12, PREFIX + "abroad, travel and time alone; spending is high — on spirituality, expensive things and travel — "
                     "rather than a life of luxury; sleep is good."),
    (2, 5, PREFIX + "money comes through the children, through creativity and intelligence — stocks and shares."),
    (2, 9, PREFIX + "whenever the 2nd lord is connected with the 9th the person has Vāk siddhi — what they say comes "
                    "true; money from the father or from travel; a dharmic family."),
    (4, 7, PREFIX + "peace of mind and happiness come after marriage; or the person gives comfort to the spouse, or "
                    "feels at peace in business, away from home. With the Moon as the 4th lord the mother plays a part "
                    "in the marriage — the spouse may be met through her."),
    (6, 3, PREFIX + "loans come through one's own efforts; the younger sibling may take many loans."),
    (6, 6, PREFIX + "not good — a strong 6th lord gives the 6th's roga, ṛṇa and ripu (disease, debt and enemies) in "
                    "full; yet loans come easily and the person wins competitions; the planet in the 6th shows the "
                    "kind of illness."),
    (7, 10, PREFIX + "the spouse is part of the person's work; they may meet at the workplace."),
    (8, 12, PREFIX + "the worry is always about expenditure — hospital bills, spending on the mother, chronic "
                     "ailments."),
    (9, 5, PREFIX + "luck, and the pūrva puṇya, come through the father."),
]

# (planet, aspect) -> her explanation, after the row's text
ASPECT_ADD = {
    ("Saturn", None): "In class: whatever Saturn aspects takes on its nature — mature, experienced, disciplined and "
                      "hardworking, but slow, maybe dark; what it gives comes slowly but steadily.",
    ("Jupiter", None): "In class: Jupiter's aspect makes things big and sāttvic and brings wisdom and dharma; it "
                       "activates the bhāva and improves it.",
}

# (planet, aspect, text) — new rows; aspect None = the planet's aspects in general
ASPECT_NEW = [
    ("Mars", None, "In class: Mars brings anger, aggression, courage and speed; wherever Mars aspects there can be a "
                   "fall, a cut or a surgery."),
    ("Rahu", None, "In class: Rāhu is desire that is never satisfied, illusion, the unconventional and the foreign: "
                   "what it aspects becomes unconventional, imported or foreign, and its people dominating."),
    ("Ketu", None, "In class: Ketu brings detachment and spirituality, breaks and pauses — and a fault-finding, "
                   "critical nature."),
    ("Moon", None, "In class: the Moon's aspect brings softness and emotion; on the Lagna, a round, fair, good-looking "
                   "face."),
    ("Venus", None, "In class: Venus's aspect brings beauty and luxury."),
]

# (kind, planet, with, house, condition, text) — S23_ChartReadings
CHART_READINGS = [
    ("aspects", "Saturn", "", 1, "", PREFIX + "Saturn aspecting the Lagna makes the person look older than their age — "
                                    "mature, disciplined, hardworking, slow in movement, maybe dark; a malefic's "
                                    "influence on the Lagna brings ups and downs and a lot of hard work."),
    ("aspects", "Moon", "", 1, "", PREFIX + "the Moon aspecting the Lagna gives a round, fair, good-looking face."),
    ("aspects", "Ketu", "", 1, "", PREFIX + "Ketu aspecting the Lagna makes the person a bit religious and spiritual."),
    ("aspects", "Mars", "", 2, "", PREFIX + "Mars aspecting the 2nd: fast, aggressive, rough speech; a liking for "
                                  "spicy, hot food; red eyes in anger; a fall or a cut on the face."),
    ("aspects", "Rahu", "", 2, "", PREFIX + "Rāhu aspecting the 2nd: a loud voice; money by unconventional means; a "
                                  "liking for different cuisines."),
    ("aspects lord", "Saturn", "", 2, "", PREFIX + "Saturn aspecting the 2nd lord: the income comes slowly, but "
                                         "steadily."),
    ("aspects", "Saturn", "", 3, "", PREFIX + "Saturn aspecting the 3rd: the handwriting is not good, and "
                                    "communication is delayed."),
    ("aspects", "Mars", "", 3, "", PREFIX + "Mars aspecting the 3rd: writes fast, and is brave in taking up new "
                                  "ventures."),
    ("aspects", "Ketu", "", 3, "", PREFIX + "Ketu aspecting the 3rd: new ventures do not progress smoothly — there are "
                                  "breaks."),
    ("aspects", "benefic", "", 3, "", PREFIX + "a benefic aspecting the 3rd: good support from the people around."),
    ("aspects", "Venus", "", 4, "", PREFIX + "Venus aspecting the 4th: a luxurious vehicle and a beautiful, designer "
                                   "house."),
    ("aspects", "Jupiter", "", 4, "", PREFIX + "Jupiter aspecting the 4th: a big vehicle and a big house, a sāttvic "
                                     "atmosphere at home, and a wise, knowledgeable, spiritual mother who advises "
                                     "others."),
    ("aspects", "Rahu", "", 4, "", PREFIX + "Rāhu aspecting the 4th: an imported vehicle, imported things in an "
                                  "unconventional house, and a dominating mother, who may go abroad."),
    ("aspects", "benefic", "benefic", 4, "", PREFIX + "two benefics aspecting the 4th give a good, peaceful "
                                                     "atmosphere at home."),
    ("aspects planet", "Saturn", "Moon", None, "", PREFIX + "Saturn aspecting the Moon (the mother's kāraka) gives the "
                                                   "mother its nature — mature, experienced, disciplined, "
                                                   "hardworking, slow; it colours her character, not the native's "
                                                   "relationship with her."),
    ("aspects", "Rahu", "", 6, "", PREFIX + "Rāhu aspecting the 6th: an unconventional workplace and hidden enemies; a "
                                  "malefic's aspect makes the work atmosphere uneasy."),
    ("in", "Moon", "Rahu", 7, "", PREFIX + "the Moon with Rāhu in the 7th: a very dominating spouse with a disturbed "
                                  "mind — fears, tension, imagining things — never satisfied, suspicious and moody; an "
                                  "unconventional marriage, or a spouse from another culture, region or country."),
    ("aspects", "Saturn", "", 7, "", PREFIX + "Saturn aspecting the 7th makes the spouse mature, disciplined and "
                                    "hardworking."),
    ("aspects", "Jupiter", "", 7, "", PREFIX + "Jupiter aspecting the 7th saves the marriage, despite the "
                                     "differences."),
    ("aspects planet", "Saturn", "Venus", None, "", PREFIX + "Saturn aspecting Venus (the spouse's kāraka) makes the "
                                                    "spouse mature and hardworking — little harm, as they are "
                                                    "friends."),
    ("aspects lord", "Moon", "", 11, "", PREFIX + "the Moon aspecting the 11th lord: gains from the mother; emotional "
                                         "friends."),
    ("aspects planet", "Saturn", "Sun", None, "", PREFIX + "Saturn aspecting the Sun (enemies): some disturbance in "
                                                  "health; in a man's chart it troubles the relationship with the "
                                                  "father, not in a woman's."),
]

# (a, b) in planet order -> her line on that pair, after the Relation line
RELATION_ADD = {
    ("Moon", "Rahu"): "In class: the Moon with Rāhu gives a disturbed, unpeaceful mind — fears, tension, imagining "
                      "things that are not there; Rāhu's desire is never satisfied.",
    ("Jupiter", "Rahu"): "In class: Rāhu with Jupiter is Guru Chaṇḍāla yoga — not good.",
    ("Sun", "Saturn"): "In class: in a man's chart they trouble the relationship with the father; not in a woman's.",
}

# (topic, text, houses, source) — S23_Remedies
REMEDIES = [
    ("Tip", "Analyse one bhāva at a time, step by step, with only the points connected to it — otherwise it becomes "
            "confusing; each step gives two or three points. Practise on the charts of people you know.", [], SOURCE),
    ("Tip", "A planet influences a bhāva only by sitting in it or aspecting it (or its lord); a planet with no such "
            "connection brings no influence.", [], SOURCE),
    ("Tip", "A house with no planet: see where its lord sits and which planets are with or aspecting the lord, and take "
            "the karakatwas of its rāśi.", [], SOURCE),
    ("Tip", "Take the rāśi's karakatwas too: a chara rāśi on the Lagna — flexible, active, extrovert, adapting; on the "
            "4th — changes of house and vehicles; a sthira Lagna — stubborn, completes what it is given; Karkataka on "
            "the 4th — a soft, emotional, sensitive family; Tulā — business-minded; Makara — practical, logical, "
            "hardworking; Mithuna on the 7th — an intelligent spouse.", [], SOURCE),
    ("Tip", "The bhāva kāraka changes with the question — for the 4th: the Moon for the mother, Mercury for "
            "education, Venus for vehicles and the house.", [], SOURCE),
    ("Tip", "The planets in a house describe its people: in the 4th the mother, in the 7th the spouse, in the 5th the "
            "first child — a male planet (the Sun, Mars) gives a son.", [], SOURCE),
    ("Tip", "When two planets aspect a house both show: the Moon's fair, round face and Saturn's slowness together.",
     [], SOURCE),
    ("Tip", "Health is read from the Lagna, the 6th, the 8th and the 12th — not the 5th — with the Sun as the Ārogya "
            "kāraka: when the Lagna lord and the Sun are well placed, the person overcomes illness even with a weak "
            "6th.", [], SOURCE),
    ("Tip", "A combust planet keeps its qualities, but they are not visible to the outside world.", [], SOURCE),
    ("Tip", "A retrograde planet is stubborn in its karakatwas and does not accept change; it gives its results in "
            "instalments, not at one go.", [], SOURCE),
    ("Tip", "A yogakāraka — the planet that rules both a Kendra and a Trikoṇa, as Saturn does for Tulā and Vṛṣabha "
            "Lagna — still brings a malefic's struggle, but the person overcomes it; she will teach the yogas in a "
            "later class.", [], SOURCE),
    ("Tip", "The 12th lord with the 7th lord: the spouse may come from a faraway place, and the person spends on the "
            "spouse.", [], SOURCE),
    ("Tip", "The 10th lord with Ketu: changes, breaks and obstacles in the profession — the person keeps changing it.",
     [], SOURCE),
    ("Tip", "Mandi (Md) in a chart is not taken for analysis.", [], SOURCE),
    ("Tip", "Longevity is not to be calculated: that is left to God.", [], SOURCE),
]
