"""The class of 17 Dec 2026 (Session 31, her last): Rāja yogas and the other yogas of her 2024 deck again, and the
concept of the Yoga Kāraka. The deck's 66 pages are pictures; their text was read by OCR and checked against the
transcript of the class.

Her slides repeat her 2024 Session 30 deck (yogas_2024_texts), which the engines already follow. What the class
adds, as data:
  YOGA_UPDATES  {key: {field: text}} — her rule as she explained it in this class, for Chandrādhi (the position of
                all three benefics is seen: her answer to a student's chart), Sarasvatī (her two ways) and Nīca
                Bhaṅga (her charts cancel a debilitation by Parivartana with the dispositor; and her observation that
                where a planet is exalted another is debilitated);
  NEW_YOGAS     (after_key, row) — two new S23_Yogas rows: Viparīta Rāja Yoga as one entry (p.5: the 6th, 8th and
                12th lords connected in any way), before her three, and the Yoga Kāraka (pp.60-65), last;
  ABOUT         her lines on yogas in general: the three steps, a retrograde planet's instalments, a negative yoga;
  REMEDIES      (topic, text, houses, source): tips after the other tips — transit and the daśā, the temple in
                Domlur, marriage matching.

The rules themselves are code, in bhava_rules.yogas and its twins (the page and S23_Yoga_Calc): Chandrādhi needs all
three benefics; Sarasvatī's two ways; the Viparīta Rāja entry; Parivartana in Nīca Bhaṅga; the Yoga Kāraka; a
retrograde planet's instalments; Dharma Karmādhipati both in the 10th, its most powerful form; malefics aspecting
the Lagna in Deha Kaṣṭa; her remedy for a Kemadruma that is not cancelled (Abhiṣeka to Lord Śiva, or Om Namaḥ
Śivāya) and the use of Śakaṭa.

apply_teacher_slides.apply_s31_class() turns these into session23_rules.json.

  RULING_19_DEC  the user's ruling of 19 Dec 2026 on her words for Vāsi Yoga ("the Moon, Rāhu and Ketu should not
                 occupy" the 12th from the Sun): with any of them there it does not form — Vāsi only; Veśi and
                 Ubhayacarī stay as they were (apply_teacher_slides.apply_ruling_19_dec).
"""

SOURCE = "Class 17 Dec 2026"

YOGA_UPDATES = {
    "chandradhi": dict(
        definition="All three benefics — Jupiter, Venus and Mercury — in the 6th, 7th or 8th house from the Moon, together "
                   "in one house or spread over them; the position of all three is seen, and one or two of them there "
                   "do not form it.",
        source="S30 p.19-20; Class 17 Dec 2026"),
    "saraswati": dict(
        definition="Her two ways: Mercury, Jupiter and Venus all in Kendras or Trikoṇas from the Lagna; or all in "
                   "Kendras, Trikoṇas or the 2nd house from the Lagna, some of them in the 2nd, with Jupiter in its "
                   "own, exaltation or a friend's sign.",
        source="S30 p.27-29; Class 17 Dec 2026"),
    "neecha_bhanga": dict(
        definition="A debilitated planet's debilitation is cancelled when: its dispositor is in a Kendra from the Lagna; "
                   "it is with its dispositor or aspected by it; it is with an exalted planet; the planet exalted in its "
                   "sign is in a Kendra from the Lagna; it is itself in a Kendra from the Lagna; it is aspected by "
                   "another debilitated planet; or, as in her charts, it and its dispositor are in each other's signs "
                   "(Parivartana), each coming back to its own house. Where one planet is exalted another is "
                   "debilitated — in Mesha the Sun and Saturn, in Mīna Venus and Mercury — except in Vṛṣabha and "
                   "Vṛścika.",
        source="S30 p.44-46; Class 17 Dec 2026 p.43-46"),
}

# (after_key, (key, name, group, definition, results, source)); after_key None = last
NEW_YOGAS = [
    ("raja", ("viparita_raja", "Viparīta Rāja Yoga", "Viparīta Rāja yogas",
              "The lords of the 6th, 8th and 12th houses (the duṣthānas) connected with one another: one of them in "
              "another of these houses (Harṣa, Sarala and Vimala yogas), two of them together, in each other's signs "
              "(Parivartana), or one aspecting the other. Only their lords count, not the planets placed in these houses.",
              "Two negatives make a positive: a very good name and fame and abundant wealth — but success comes after a "
              "lot of struggle and hard work in life, as the yoga is given by the lords of the duṣthānas.",
              "Class 17 Dec 2026 p.5, 10")),
    (None, ("yoga_karaka", "Yoga Kāraka", "Rāja yogas",
            "A planet that owns both a Kendra (the 4th, 7th or 10th) and a Trikoṇa (the 5th or 9th) for the Lagna is a "
            "Yoga Kāraka by itself: it needs no other planet to give Rāja Yoga results. Only six Lagnas have one — "
            "Vṛṣabha (Saturn: the 9th and 10th), Tulā (Saturn: the 4th and 5th), Karkataka (Mars: the 5th and 10th), "
            "Siṁha (Mars: the 4th and 9th), Makara (Venus: the 5th and 10th) and Kumbha (Venus: the 4th and 9th) — and "
            "only Saturn, Mars and Venus can be one.",
            "It joins the effort of a Kendra (action and manifestation) to the blessings of a Trikoṇa (fortune and pūrva "
            "puṇya): for Karkataka Lagna, Mars brings growth and achievements in the profession, leadership, "
            "recognition and authority, and success through intelligence. Its good results come in its daśā or bhukti.",
            "Class 17 Dec 2026 p.60-65")),
]

RULING_19_DEC = {
    "vasi": dict(
        definition="Planets other than the Moon, Rāhu and Ketu in the 12th house from the Sun — and none of the Moon, "
                   "Rāhu and Ketu there: with any of them in that house it does not form.",
        source="S30 p.51-52; Class 17 Dec 2026; ruling of 19 Dec 2026"),
}

ABOUT = [
    ("Read a yoga in three steps: first see whether it is formed; then how strong it is — well-placed planets make it "
     "strong, planets badly placed or with malefics reduce it; then when it acts — in the daśā or bhukti of a planet "
     "that forms it.", SOURCE),
    ("A retrograde planet in a yoga gives the results in instalments — in bits and pieces over a period of time — not "
     "at one go.", SOURCE + " p.15"),
    ("When a negative yoga forms, see whether it is cancelled; every combination can give many results, and how to "
     "turn a negative one to use is in the person's hands.", SOURCE),
]

REMEDIES = [
    ("Tip", "Combinations of planets act in transit too, but only for a while and with about 25% of the result. The "
            "running Bhukti lord gives the major result first, then the Mahādaśā lord, then the transiting planet.",
     [], SOURCE),
    ("Tip", "At the Chokkanāthaswāmy temple in Domlur about twelve squares are drawn around the temple: stand in each "
            "square for a few seconds with your eyes closed, meditating, to tune in to its cosmic energy. The idol is "
            "a Śāligrāma.", [], SOURCE),
    ("Tip", "Marriage matching is a separate, complicated subject with many rules, and two lives depend on it: do not "
            "do it yourself — show the charts to a good astrologer.", [], SOURCE),
]
