"""Her yogas of 2024: Session 29 (18/09/2024, pp.16-49) and Session 30 (25/09/2024, pp.2-57), and the tips of
Sessions 30 and 31 (S31: 26/09/2024, Muhūrta).

Transcribed from the decks' text and checked against the page images. Edits to her printed text, and nothing else:
spaces before ',' and '.' closed up, misspellings whose meaning is clear corrected (shouid -> should, posses ->
possess, debator -> debater, recieve -> receive, patrs -> parts, peopic -> people, b e -> be), and her example
sentences about one chart left to the slides ("In this chart …"). Her rules for each yoga are code
(bhava_rules.yogas and its twins); these are her words for it.

  YOGAS    (key, name, group, definition, results, source) — the S23_Yogas rows, in her order;
  ADDED_10_DEC  the keys of YOGAS added on 10 Dec 2026 (the combined Pañca Mahāpuruṣa entry, S29 pp.38-39, next to
           her five, which stay their own entries); the release of 7 Dec 2026 shipped the others;
  ABOUT    her lines on yogas in general (S29 pp.16-17), shown above the list;
  TIPS     (topic, text, houses, source) — her tips of S30 and S31, as Tip rows.

apply_teacher_slides.apply_2024_yogas() turns these into session23_rules.json.
"""

S29, S30 = "S29 p.", "S30 p."

ABOUT = [
    ("Yoga is a word used in Sanskrit for a combination of planets, rāśis (signs) and bhāvas (houses). There are good "
     "yogas and bad yogas: good yogas can raise a person to the heights of prosperity, bad yogas put him in the depth "
     "of misfortune. Yogas show the planets' wish to give results according to the person's past karmas.", "S29 p.16"),
    ("The strength of a yoga depends on the strength of its planets: if they are weak and powerless the result is "
     "insignificant; if they are strong it is very significant. A planet is strong in its exaltation, Mūlatrikoṇa, own "
     "or a friend's sign; weak when debilitated, in an enemy's sign, combust, or aspected by malefics.", "S29 p.17"),
    ("Yogas give their results during the daśā–bhukti of the planets that form them.", "S29 p.17"),
]

# (key, name, group, definition, results, source)
YOGAS = [
    ("gaja_kesari", "Gaja Kesari Yoga", "With the Moon",
     "Jupiter in a Kendra from the Moon: the 1st, 4th, 7th or 10th house counted from the Moon.",
     "One of the most auspicious yogas: fame, success, wealth, authority, creativity and spiritual growth; luxuries "
     "and comforts and a high position in the profession; good in the creative arts, a good debater and very "
     "intellectual — sharp intellect and prosperity, and a long life.", S29 + "18-21"),
    ("budha_aditya", "Budha Āditya Yoga", "Two planets",
     "The Sun and Mercury together in the same house (in any house).",
     "Great intelligence, leadership, analytical ability, communication skills, success and fame; such a person is "
     "very lucky and often sees a sudden rise in career, wealth and happiness.", S29 + "22-24"),
    ("chandra_mangala", "Chandra Maṅgala Yoga", "Two planets",
     "The Moon and Mars together, or aspecting each other.",
     "An intense ability to earn money — out of anything, even pebble stones. More than the conjunction, the mutual "
     "aspect of the Moon and Mars is the more powerful, as the energy gets multiplied.", S29 + "25-27"),
    ("guru_chandala", "Guru Chaṇḍāla Yoga", "Two planets",
     "Jupiter with Rāhu, or Jupiter and Rāhu aspecting each other.",
     "Rāhu damages Jupiter's general and specific significations: obstacles in the pursuit of knowledge, loss of "
     "respect; the person may be drawn to immoral, unethical or illegal acts, and the houses Jupiter rules suffer "
     "(ruling the 7th and 10th: marriage and profession). Even an exalted Jupiter becomes weak.", S29 + "28-29"),
    ("maha_bhagya", "Mahā Bhāgya Yoga", "Lagna, Sun and Moon",
     "A man born by day with the Lagna, the Sun and the Moon in male rāśis (Mesha, Mithuna, Simha, Tulā, Dhanus, "
     "Kumbha); or a woman born by night with all three in female rāśis (Vṛṣabha, Karkataka, Kanyā, Vṛścika, Makara, "
     "Mīna).",
     "Great fortune: such a man or woman becomes rich, affluent, influential and intelligent.", S29 + "30-31"),
    ("shubha_kartari", "Śubha Kartari Yoga", "Around a house",
     "Benefic planets on both sides of the Lagna or of any bhāva (in the houses just before and after it).",
     "It strengthens that bhāva; for the Lagna, the person is healthy, robust, intelligent, commanding, rich and "
     "prosperous.", S29 + "32-33"),
    ("papa_kartari", "Pāpa Kartari Yoga", "Around a house",
     "Malefic planets on both sides of the Lagna or of any bhāva.",
     "That bhāva becomes weak; for the Lagna, misery, unhappiness from the wife and children, and defective limbs.",
     S29 + "34-35"),
    ("amala", "Amala Yoga", "From the Lagna or the Moon",
     "A benefic — Jupiter, Mercury or Venus — in the 10th house from the Lagna or from the Moon.",
     "Lucky to get money, wealth and fame during the lifetime.", S29 + "36-37"),
    ("pancha_mahapurusha", "Pañca Mahāpuruṣa Yoga", "Pañca Mahāpuruṣa",
     "Formed by the five Tārā grahas — Mars, Mercury, Jupiter, Venus and Saturn: any of them in its own sign or its "
     "exaltation sign and in a Kendra from the Lagna (the 1st, 4th, 7th or 10th house). Pañca Mahāpuruṣa Yoga = "
     "Graha + Rāśi + Bhāva.",
     "Depending on which planet forms it, the yoga has a specific name — Ruchaka (Mars), Bhadra (Mercury), Hamsa "
     "(Jupiter), Mālavya (Venus) and Śaśa (Saturn) — and the results are different for each planet; each is given as "
     "its own yoga.", S29 + "38-39"),
    ("ruchaka", "Ruchaka Yoga", "Pañca Mahāpuruṣa",
     "Mars in a Kendra (1, 4, 7, 10) in its own sign (Mesha, Vṛścika) or its exaltation sign (Makara).",
     "An amazing physique, soldier-like; wealth, fame and prosperity from a strong Mars-like personality; very brave "
     "and courageous, with lots of physical energy.", S29 + "38-41"),
    ("bhadra", "Bhadra Yoga", "Pañca Mahāpuruṣa",
     "Mercury in a Kendra in its own sign (Mithuna, Kanyā) or its exaltation sign (Kanyā).",
     "Intelligence, a good speaker with an amazing memory, and much wealth; does well in business, marketing, sales, "
     "writing, finance and media; a sharp intellect and a good sense of humour.", S29 + "42-43"),
    ("hamsa", "Hamsa Yoga", "Pañca Mahāpuruṣa",
     "Jupiter in a Kendra in its own sign (Dhanus, Mīna) or its exaltation sign (Karkataka).",
     "Handsome, attractive and tall; love, respect and popularity; famous in religion and spirituality, followed by "
     "many; wealth and fame through business and creative work.", S29 + "44-45"),
    ("malavya", "Mālavya Yoga", "Pañca Mahāpuruṣa",
     "Venus in a Kendra in its own sign (Vṛṣabha, Tulā) or its exaltation sign (Mīna).",
     "Luxuries, beauty, love life, creativity, arts and immense success in business; a life full of comforts, fame at "
     "an international level, and a very loving and supporting wife.", S29 + "46-47"),
    ("sasa", "Śaśa Yoga", "Pañca Mahāpuruṣa",
     "Saturn in a Kendra in its own sign (Makara, Kumbha) or its exaltation sign (Tulā).",
     "Great analytical ability, perseverance and hard work, and the ability to connect with the masses and become an "
     "authority: heads of state, lawyers, judges, political leaders; fortune and success — later in life, after a "
     "lot of hard work.", S29 + "48-49"),
    ("raja", "Rāja Yoga", "Rāja yogas",
     "A Kendra lord (1, 4, 7, 10) and a Trikoṇa lord (1, 5, 9) together in one sign, in each other's sign "
     "(Parivartana), or aspecting each other.",
     "Royal honours: the person becomes a king or like a king.", S30 + "2-5"),
    ("harsha", "Harṣa Yoga (Viparīta Rāja)", "Viparīta Rāja yogas",
     "The 6th lord in the 8th or the 12th house.",
     "A healthy body, great wealth, a good family; very well off, respected and influential in society. (Viparīta "
     "Rāja yogas give a good name, fame and wealth — after a lot of struggle.)", S30 + "6-8"),
    ("sarala", "Sarala Yoga (Viparīta Rāja)", "Viparīta Rāja yogas",
     "The 8th lord in the 6th or the 12th house (the 8th lord in the 8th is not Sarala).",
     "Good character, wisdom, wealth, respect and influence; victory over enemies, and a position of power and "
     "authority.", S30 + "9-11"),
    ("vimala", "Vimala Yoga (Viparīta Rāja)", "Viparīta Rāja yogas",
     "The 12th lord in the 6th or the 8th house.",
     "An independent spirit, good at accumulating wealth and always trying to be happy; power and authority in "
     "society, and good money management.", S30 + "12-13"),
    ("simhasana", "Siṁhāsana Yoga", "Rāja yogas",
     "The Lagna lord in the 10th house, or the 10th lord in the Lagna.",
     "Name, fame, money and a high position of power and authority in the career; popular, even to a celebrity's "
     "level. (A retrograde lord gives it in instalments.)", S30 + "14-16"),
    ("vasumati", "Vasumati Yoga", "Wealth",
     "Jupiter, Mercury and Venus in the 3rd, 6th, 10th or 11th houses from the Lagna.",
     "Immense wealth, prosperity and fortune, depending on the yoga's strength.", S30 + "17-18"),
    ("chandradhi", "Chandrādhi Yoga", "With the Moon",
     "The benefics Jupiter, Venus and Mercury in the 6th, 7th and 8th houses from the Moon, together or singly.",
     "Polite, wise, trustworthy, wealthy and famous; victory over enemies — one of the most auspicious yogas: such a "
     "person is bound to be wealthy.", S30 + "19-20"),
    ("lakshmi", "Lakṣmī Yoga", "Wealth",
     "The 9th lord in its own, exaltation or Mūlatrikoṇa sign and in a Kendra or Trikoṇa from the Lagna, with a strong "
     "Lagna lord.",
     "Handsome, religious and free of disease; a high status, honoured by kings, with immense wealth and comforts.",
     S30 + "21-22"),
    ("dharma_karmadhipati", "Dharma Karmādhipati Yoga", "Rāja yogas",
     "The 9th lord and the 10th lord connected: together (strongest in the 10th), in each other's house, or one "
     "aspecting the other.",
     "Religion or spirituality becomes the person's duty and work: well versed in spiritual texts, giving them new "
     "meaning; travels far to preach and teach. Most powerful in Kendra, Trikoṇa and Upachaya houses.", S30 + "23-26"),
    ("saraswati", "Sarasvatī Yoga", "Learning",
     "Mercury, Jupiter and Venus in Kendras or Trikoṇas or the 2nd house from the Lagna, with Jupiter in its own, "
     "exaltation or a friend's sign.",
     "Highly learned, wise, of a pleasant personality and intellectual; well read, one of the best orators; acquires "
     "knowledge from any source — the house and sign decide the subject. In its daśās it tempts the person to "
     "knowledge and wisdom.", S30 + "27-29"),
    ("kemadruma", "Kemadruma Yoga", "With the Moon",
     "The Moon alone, with no planet in the houses before and after it (Rāhu or Ketu with the Moon does not change "
     "this). Cancelled when the Moon is in its own, exaltation or a friend's sign, the Moon is in a Kendra from the "
     "Lagna, Jupiter or Venus aspects the Moon, or a planet is in a Kendra from the Moon.",
     "The mind has nothing to rely on: a loner, who finds no connection with the people around and likes to be "
     "alone.", S30 + "30-33"),
    ("sakata", "Śakaṭa Yoga", "With the Moon",
     "The Moon in the 6th, 8th or 12th house from Jupiter (not from the Lagna).",
     "Obstacles (6th), ups and downs (8th) or loss (12th) in gaining knowledge and wisdom — or interest in law or "
     "medicine (6th), research (8th), spirituality or psychology (12th); a rich person can become a pauper (Jupiter "
     "is the dhana kāraka). In a strong dignity (own, exaltation or friendly signs) they still give good results.",
     S30 + "34-37"),
    ("guru_mangala", "Guru Maṅgala Yoga", "Two planets",
     "Jupiter and Mars together, or aspecting each other.",
     "Prosperity: the strength and drive of Mars with the intelligence of Jupiter make the person spiritual, "
     "intelligent and cheerful — righteous, often an activist.", S30 + "38-39"),
    ("deha_kashta", "Deha Kaṣṭa Yoga", "Health",
     "The Lagna lord in a duṣthāna (6, 8, 12), or a duṣthāna lord in the Lagna; or malefics in the Lagna with a weak "
     "Lagna lord.",
     "The person suffers disease, or becomes sick.", S30 + "40-41"),
    ("deha_pushti", "Deha Puṣṭi Yoga", "Health",
     "The Lagna lord in a movable (Chara) sign and aspected by a benefic.",
     "Well built and wealthy, happy with every enjoyment: a well-developed body, riches and a life enjoyed.",
     S30 + "42-43"),
    ("neecha_bhanga", "Nīca Bhaṅga Rāja Yoga", "Rāja yogas",
     "A debilitated planet's debilitation is cancelled when: its dispositor is in a Kendra from the Lagna; it is with "
     "its dispositor or aspected by it; it is with an exalted planet; the planet exalted in its sign is in a Kendra "
     "from the Lagna; it is itself in a Kendra from the Lagna; or it is aspected by another debilitated planet.",
     "First the effects of debilitation — humiliation, a fall from position or some trouble — then the cancellation "
     "clears them and gives auspicious results: a meagre start but a remarkable rise.", S30 + "44-46"),
    ("akhanda_samrajya", "Akhaṇḍa Sāmrājya Yoga", "Rāja yogas",
     "Jupiter lord of the 2nd or 5th house and exalted or in its own sign, and the 11th lord in a Kendra from the "
     "Moon, none of them afflicted by malefics.",
     "A very long life and good fortune throughout.", S30 + "47-48"),
    ("vesi", "Veśi Yoga", "From the Sun",
     "Planets other than the Moon, Rāhu and Ketu in the 2nd house from the Sun.",
     "Very fortunate: things fall into the lap easily, free of misfortune; happy and making others happy; virtuous "
     "and ethical, true to one's morals; famous and aristocratic.", S30 + "49-50"),
    ("vasi", "Vāsi Yoga", "From the Sun",
     "Planets other than the Moon, Rāhu and Ketu in the 12th house from the Sun.",
     "Much happiness and pleasure; not upset by small things, or even big ones; prosperous throughout life; liberal "
     "and tolerant, a favourite of the ruling classes.", S30 + "51-52"),
    ("ubhayachari", "Ubhayacarī Yoga", "From the Sun",
     "Planets other than the Moon, Rāhu and Ketu on both sides of the Sun (2nd and 12th from it).",
     "An eloquent speaker whom everyone agrees with; well-proportioned limbs; delighted by everything; impresses "
     "everyone; exceptionally wealthy and famous.", S30 + "53-54"),
    ("sunafa", "Sunaphā Yoga", "From the Moon",
     "A planet other than Rāhu, Ketu and the Sun in the 2nd house from the Moon, without affliction.",
     "Skilled and good at communication, with a persuasive, positive voice; wealth through hard work; a good "
     "motivator with a happy family life; intelligent, attractive, knowledgeable and well mannered, fond of religious "
     "books, healthy and good at sport.", S30 + "55"),
    ("anafa", "Anaphā Yoga", "From the Moon",
     "One or more planets other than Rāhu, Ketu and the Sun in the 12th house from the Moon.",
     "A magnetic, attractive personality; a polite yet influential way of speaking, good in debate and communication; "
     "fame and respect, sound health and finances, happy with life.", S30 + "56"),
    ("durudhara", "Durudharā Yoga", "From the Moon",
     "One or more planets other than Rāhu, Ketu and the Sun in both the 2nd and 12th houses from the Moon, not under "
     "malefic influence.",
     "Intelligent and resourceful, with a pure heart; works hard and earns well; a good name in society and a happy "
     "life with friends and family. The result depends much on the strength of the planets.", S30 + "57"),
]

# (topic, text, houses, source) — S23_Remedies
ADDED_10_DEC = ("pancha_mahapurusha",)

TIPS = [
    ("Tip", "Visit the Chokkanāthaswāmy temple in Domlur (built by the Cholas in the 10th century) to receive its "
            "cosmic energy, which activates the chakras and helps cure chronic, psychosomatic ailments: stand on the "
            "square boxes drawn on the floor and pray or meditate there.", [], "S30 p.58-59"),
    ("Tip", "Chanting the Kubera mantra 108 times daily for 21 days, with faith and devotion, helps clear financial "
            "problems: Om Hreem Shreem Kreem Shreem Kuberāya Aṣṭa Lakṣmi Mama Gṛhe Dhanaṁ Pūraya Pūraya Namaḥ.", [],
     "S31 p.32"),
]
