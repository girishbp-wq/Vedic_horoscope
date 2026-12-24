#!/usr/bin/env python3
"""One-time fixes for the master workbook from the October 2026 audit.

    python patch_master_workbook.py [--workbook FILE] [--dry-run]

Close the workbook in Excel first. The script copies it to the backups folder, then changes each
listed cell only if the cell still holds exactly what the audit found there. A cell you have
changed since is left alone and reported as "skipped", so nothing of yours is overwritten. Running
it again is safe: cells already fixed are reported as such. Afterwards open the workbook in Excel
and save once, so the new formulas' results are stored with it.

What it fixes:
  Analysis   Chara/Sthira/Dwisabhava and element counts (B64:B71); the Kuja Dosha checks and
             verdict with the teacher's rule numbers (A90:A93, B90, C90, B92, C92, B94, D84), and rule 7,
             Mars in Parivartana (A92, B92, C92, B94; class of 10 Dec 2026 — cells already fixed in
             October are updated too); the Vysya
             Moon text (C37); a deep-debilitated Moon (B80); "House" with a blank Lagna (B46)
  Input      #VALUE! in the house column with a blank Lagna (D13:D21), deep exaltation and
             debilitation within 1 degree as on the page (G13:G19), Rahu/Ketu outside exaltation
             or debilitation shown as "Node (no rulership)" (G20:G21), the degree header (E11)
  Tithi      tithi 15 is Purnima and 30 Amavasya (C18, C33); the first tithi spans 0-12 deg (C36)
  Data       Kala Purusha body parts for Karkataka-Tula exactly as the teacher's table on Sheet1
             (Reference Data T5:T8); Mercury's letters are the retroflex Ta-varga; Mercury and
             Venus go round the zodiac in about a year; Bharani's yoni is male and its varna
             Mleccha (Revati is the female elephant); Rohini's purushartha is Moksha; Mercury's
             Moolatrikona starts at 15 deg; Makara (not Vrischika) is Chara; "0-20" Moolatrikona;
             the Shukla/Krishna rule in Planet Characteristics; the Nakshatras lord header.
  Sessions 23 (2024 deck) - 27
             Bhava Info: the 3rd rules the hands, the 9th the buttocks, the 11th the calves and shins, the 7th is also the
             maternal grandmother, Saturn is a karaka of the 12th; Planet Profile / Planet Characteristics: the Sun a
             mild malefic, the Moon and Mercury natural benefics (Session 26); Mars brothers and male friends, athlete;
             Mercury astrology and marketing; Planets: the Moon's food, travel and change of place, Mercury's astrology,
             marketing and hobbies.
  Sessions 28-29
             Bhava Info: the 3rd rules the wrist; Planet Profile / Planet Characteristics: Mars commanding and impatient,
             Jupiter satwik, Saturn traditional, Rahu unconventional and dominating, Ketu critic and fault-finder, Venus
             karaka for relationships, the Moon's emotional disturbance leading to disease; Planets: each planet's
             Session 28 karakatwas (government, red eyes and spicy food, advice and big handwriting, hormonal imbalance,
             chronic disease, outsiders and cuisines, litigation and small things).
  Planet Profile (16 Dec 2026)
             the Sun's karakatwas from her slides (PPT 1 to 30, pp. 120-122: portfolio, tatwa, guna, varna, colour,
             metal, grain, gem, devatha, taste, aspect, flower, direction, letters, education, season, gender, shape,
             parayana, plants, months of pregnancy, spices, household articles, animals, places, beejakshari; the 1st
             son among his relations); Rahu and Ketu's cells that read "(later session)" or are empty, from the
             workbook's own Node Comparison (Session 13) and her classification (p. 261, natural malefics) — a value a
             node does not have (deep degrees, soul/mind/body, reputation) reads "— (chāyā graha)".
  Planet Profile (24 Dec 2026)
             the Sun's diseases from her Session 6 slide (p. 10: eyesight, migraine, heart disease, sunstroke, fever)
             after "General Health, Vitality" (the audit of the earlier decks).
"""
import pathlib
import sys

from openpyxl import load_workbook

import build_session23 as b23
from make_session23_xlsx import backup_master


class Patch:
    """Set sheet!cell to `new` if it holds `old` (or any of `old` when it is a tuple of the cell's known earlier
    states, e.g. before and after an earlier release's patch). With part=True, `old` -> `new` is a substring
    replacement (every occurrence) inside the cell's text."""

    def __init__(self, sheet, cell, old, new, why, part=False):
        self.olds = old if isinstance(old, tuple) else (old,)
        self.sheet, self.cell, self.old, self.new, self.why, self.part = sheet, cell, self.olds[0], new, why, part


def _text(v):
    return getattr(v, "text", v)          # an array formula's text


P = []

# ---- Analysis: counts by modality and element. INDEX(...) with an array of rows returns only the
#      first item in Excel, so the saved counts were 9/0/0. COUNTIFS on the zodiac numbers works everywhere.
_COUNT_OLD = ("=IF(Input!C13=\"\",\"\",SUMPRODUCT((Input!C13:C21<>\"\")*1*(INDEX('Reference Data'!{col}$2:{col}$13,"
              "IF(Input!C13:C21=\"\",1,Input!C13:C21))=\"{val}\")))")
_COUNT_NEW = ("=IF(Input!C13=\"\",\"\",SUMPRODUCT(COUNTIFS('Reference Data'!$A$2:$A$13,Input!C13:C21,"
              "'Reference Data'!${col}$2:${col}$13,\"{val}\")))")
for row, col, val in ((64, "E", "Chara"), (65, "E", "Sthira"), (66, "E", "Dwisabhava"), (68, "F", "Agni"),
                      (69, "F", "Prithvi"), (70, "F", "Vayu"), (71, "F", "Jala")):
    P.append(Patch("Analysis", f"B{row}", _COUNT_OLD.format(col=col, val=val), _COUNT_NEW.format(col=col, val=val),
                   f"count of planets in {val} signs"))

P.append(Patch("Analysis", "C37", 'IF(B37="Vaishya",', 'IF(OR(B37="Vaishya",B37="Vysya"),',
               "the data spells the varna Vysya", part=True))
P.append(Patch("Analysis", "B80", 'Input!G14="⬇ Debilitated"', 'ISNUMBER(SEARCH("Debilitated",Input!G14))',
               "a deep-debilitated Moon also needs the remedy", part=True))
P.append(Patch("Analysis", "B46", '=IF(Input!C14="","","House "&Input!D14)', '=IF(Input!D14="","","House "&Input!D14)',
               "no half-filled 'House' while the Lagna is blank"))

# ---- Analysis: Kuja Dosha (teacher's rules, Planet Characteristics rows 113-119)
P.append(Patch("Analysis", "D84",
               '=IF(B84="","",IF(OR(B84=7,B84=8),"HIGH (7th/8th from Lagna)",IF(OR(B84=2,B84=4,B84=12),"Moderate","—")))',
               '=IF(B84="","",IF(OR(B84=7,B84=8),"Severe (7th/8th from Lagna)",IF(OR(B84=2,B84=4,B84=12),'
               '"Strong (Lagna gives the strongest impact)","—")))',
               "Lagna is the strongest reference point, as on the page"))
P.append(Patch("Analysis", "B90",
               '=IF(Input!G15="","",IF(OR(ISNUMBER(SEARCH("Exalted",Input!G15)),ISNUMBER(SEARCH("Own House",Input!G15)),'
               'ISNUMBER(SEARCH("Moola",Input!G15))),"✅ Cancelled","❌ Not Met"))',
               '=IF(Input!G15="","",IF(OR(ISNUMBER(SEARCH("Exalted",Input!G15)),ISNUMBER(SEARCH("Own House",Input!G15)),'
               'ISNUMBER(SEARCH("Moola",Input!G15)),Input!C15=5,Input!C15=9,Input!C15=12),"✅ Cancelled","❌ Not Met"))',
               "rule 1 includes a friend's house: Simha, Dhanus, Meena"))
P.append(Patch("Analysis", "C90", '=IF(Input!G15="","","Mars Dignity: "&Input!G15)',
               '=IF(Input!G15="","","Mars Dignity: "&Input!G15&IF(OR(Input!C15=5,Input!C15=9,Input!C15=12),'
               '" — a friend\'s house",""))',
               "say when the friend's-house rule applies"))
_SAT = "MOD(Input!C15-Input!C19,12)+1"                                  # Mars counted from Saturn
_NAK = "MIN(27,INT(((Input!C14-1)*30+Input!E14)*3/40)+1)"               # Moon's nakshatra, 1-27
_EXEMPT = "{1,5,7,8,9,12,15,17,22,26,27}"
# ISNUMBER(...) is FALSE (not an error) when a sign or the Moon's degree is blank, so each rule stands alone.
_R2 = f"ISNUMBER(MATCH({_SAT},{{1,3,7,10}},0))"                           # rule 2: Saturn conjoins/aspects Mars
_R4 = f"ISNUMBER(MATCH({_NAK},{_EXEMPT},0))"                              # rule 4: exempt birth nakshatra
_OK = '"✅ Cancelled"'
# rule 7 (class of 10 Dec 2026): Mars in Parivartana — the lord of Mars's sign sits in Mesha or Vrischika (Input rows
# 13-19: the Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn)
_LORD_ROW = {1: 15, 2: 18, 3: 16, 4: 14, 5: 13, 6: 16, 7: 18, 8: 15, 9: 17, 10: 19, 11: 19, 12: 17}
_R7 = "OR(" + ",".join(f"AND(Input!C15={s},OR(Input!C{r}=1,Input!C{r}=8))" for s, r in _LORD_ROW.items() if r != 15) + ")"
# The rows carry the teacher's rule numbers (Planet Characteristics rows 114-119), as the page does.
P.append(Patch("Analysis", "A90", "1. Mars in own house, exaltation, or friend's house",
               "Rule 1: Mars in its own house, exaltation or a friend's house", "the teacher's rule numbers"))
P.append(Patch("Analysis", "A91", "2. Karkataka or Simha Lagna (no Kuja Dosha)",
               "Rule 3: Karkataka or Simha Lagna (no Kuja Dosha)", "the teacher's rule numbers"))
_A92_S29 = ("Rules 2 and 4: Saturn conjoins or aspects Mars, or an exempt birth nakshatra (rule 5, a Mangalik "
            "partner: check at matching)")
P.append(Patch("Analysis", "A92", ("3. Other cancellation factors (manual check)", _A92_S29),
               "Rules 2, 4 and 7: Saturn conjoins or aspects Mars, an exempt birth nakshatra, or Mars in Parivartana "
               "(exchange of signs, class of 10 Dec 2026) (rule 5, a Mangalik partner: check at matching)",
               "rules 2, 4 and 7 are worked out"))
P.append(Patch("Analysis", "A93", "4. Native is older than 28 years", "Rule 6: Native aged 28 or more (reduces the dosha)",
               "the teacher's rule numbers"))
_B92_S29 = (f'=IF(Input!C15="","",IF(OR({_R2},{_R4}),{_OK},IF(OR(Input!C14="",Input!E14=""),'
            f'"ℹ Needs the Moon\'s degree","❌ Not Met")))')
P.append(Patch("Analysis", "B92", ("ℹ Check manually", _B92_S29),
               f'=IF(Input!C15="","",IF(OR({_R2},{_R4},{_R7}),{_OK},IF(OR(Input!C14="",Input!E14=""),'
               f'"ℹ Needs the Moon\'s degree","❌ Not Met")))',
               "Saturn conjunction/aspect, the birth nakshatra and Parivartana"))
_C92_RULES_2_4 = (
    f'"Rule 2 — Saturn "&IF(Input!C19="","sign not entered",'
    f'"in "&Input!B19&": "&IF({_SAT}=1,"conjoins Mars ✅",IF({_R2},"casts its "&IF({_SAT}=3,"3rd",{_SAT}&"th")'
    f'&" aspect on Mars ✅","no conjunction or aspect on Mars")))&". Rule 4 — birth nakshatra: "&'
    f'IF(OR(Input!C14="",Input!E14=""),"enter the Moon\'s sign and degree",INDEX(Nakshatras!$B$5:$B$31,{_NAK})&'
    f'IF({_R4}," — exempt ✅"," — not exempt"))&". Exempt: Ashwini, Mrigashira, Punarvasu, Pushya, Ashlesha, '
    f'Uttara (Phalguni), Swati, Anuradha, Shravana, Uttara Bhadra, Revathi.')
_C92_S29 = (f'=IF(Input!C15="","Needs the Mars sign.",{_C92_RULES_2_4} Rule 5: a marriage between two '
            f'Mangaliks also cancels it — check at matching.")')
P.append(Patch("Analysis", "C92",
               ("Also cancelled if: (a) Mars conjoined/aspected by Saturn; (b) Born in Ashwini, Mrigashira, Punarvasu, Pushya, "
                "Ashlesha, Uttara, Swati, Anuradha, Shravana, Uttara Bhadra, or Revathi nakshatra; (c) Marriage between two "
                "Mangalik individuals.", _C92_S29),
               f'=IF(Input!C15="","Needs the Mars sign.",{_C92_RULES_2_4} Rule 7 — Parivartana: "&IF({_R7},'
               f'"Mars and the lord of its sign exchange signs ✅","Mars and the lord of its sign do not exchange signs")&'
               f'". Rule 5: a marriage between two Mangaliks also cancels it — check at matching.")',
               "explain rules 2, 4 and 7 for this chart"))
_LIST_S29 = (f'MID(IF(B90={_OK},", 1","")&IF({_R2},", 2","")&IF(B91={_OK},", 3","")&IF({_R4},", 4",""),3,20)')
_LIST = (f'MID(IF(B90={_OK},", 1","")&IF({_R2},", 2","")&IF(B91={_OK},", 3","")&IF({_R4},", 4","")&IF({_R7},", 7",""),3,20)')
_B94 = lambda lst, rules: (
    f'=IF(B84="","",IF(AND(LEFT(C84,1)<>"⚠",LEFT(C85,1)<>"⚠",LEFT(C86,1)<>"⚠"),"✅ No Kuja Dosha from any '
    f'reference point.",IF(OR(B90={_OK},B91={_OK},B92={_OK}),"✅ Kuja Dosha present but CANCELLED by rule"&'
    f'IF(LEN({lst})>1,"s","")&" "&{lst}&".","⚠ Kuja Dosha present and not cancelled by rules {rules}."&'
    f'IF(B93="✅ Reduced"," Being 28 or older, its intensity is also reduced (rule 6).","")&'
    f'IF(LEFT(B92,1)="ℹ"," Enter the Moon\'s degree to check rule 4 (birth nakshatra).","")&'
    f'" At marriage matching, check rule 5 (a Mangalik partner cancels it).")))')
P.append(Patch("Analysis", "B94",
               ('=IF(OR(B84="",B85="",B86=""),"",IF(OR(B90="✅ Cancelled",B91="✅ Cancelled"),"✅ Kuja Dosha CANCELLED '
                '(auto-detected). Verify manual cancellation factors as well.",IF(AND(LEFT(C84,1)="—",LEFT(C85,1)="—",'
                'LEFT(C86,1)="—"),"✅ No Kuja Dosha from any reference point.",IF(B93="✅ Reduced","⚠ Kuja Dosha PRESENT but '
                'REDUCED (native over 28). Verify other manual cancellations.","⚠ Kuja Dosha PRESENT. Severity depends on source '
                '(Lagna strongest). Verify manual cancellation factors (Saturn aspect, nakshatra, partner status)."))))',
                _B94(_LIST_S29, "1–4")),
               _B94(_LIST, "1–4 or 7"),
               "'no dosha' is decided before any cancellation; the verdict names the teacher's rules, as the page does"))

# ---- Input: house numbers with a blank Lagna; deep degrees within 1 deg (the page's tolerance); nodes
for r in range(13, 22):
    P.append(Patch("Input", f"D{r}", f'=IF(C{r}="","",MOD(C{r}-$C$12,12)+1)', f'=IF(OR(C{r}="",$C$12=""),"",MOD(C{r}-$C$12,12)+1)',
                   "no #VALUE! while the Lagna is blank"))
_DEEP = {13: [("ROUND(E13,0)=10", "ABS(E13-10)<=1")],
         14: [("AND(C14=2,ROUND(E14,0)=3)", "AND(C14=2,E14>=2,E14<=3)"), ("AND(C14=8,ROUND(E14,0)=3)", "AND(C14=8,ABS(E14-3)<=1)")],
         15: [("ROUND(E15,0)=28", "ABS(E15-28)<=1")],
         16: [("AND(C16=6,ROUND(E16,0)=15)", "AND(C16=6,E16>=14,E16<=15)"), ("AND(C16=12,ROUND(E16,0)=15)", "AND(C16=12,ABS(E16-15)<=1)")],
         17: [("ROUND(E17,0)=5", "ABS(E17-5)<=1")],
         18: [("ROUND(E18,0)=27", "ABS(E18-27)<=1")],
         19: [("ROUND(E19,0)=20", "ABS(E19-20)<=1")]}
for r, pairs in _DEEP.items():
    for old, new in pairs:
        P.append(Patch("Input", f"G{r}", old, new, "deep exaltation/debilitation within 1 degree, as on the page "
                       "(for the Moon and Mercury only up to the exact degree, where Moolatrikona begins)", part=True))
for r in (20, 21):
    P.append(Patch("Input", f"G{r}", '"⬇ Debilitated","—")))', '"⬇ Debilitated","Node (no rulership)")))',
                   "Rahu and Ketu own no sign", part=True))
P.append(Patch("Input", "E11", "Degree (0-30)", "Degree (decimal 0–30; 11°15′ = 11.25)",
               "degrees are decimals, not degrees.minutes"))

# ---- Tithi
P.append(Patch("Tithi", "C18", "Purnima / Amavasya", "Purnima", "tithi 15 is Purnima"))
P.append(Patch("Tithi", "C33", "Purnima / Amavasya", "Amavasya", "tithi 30 is Amavasya"))
P.append(Patch("Tithi", "C36", "When the Moon is 12 degrees ahead of the Sun, the first tithi begins;",
               "The first tithi (Pratipada) runs while the Moon is 0 to 12 degrees ahead of the Sun;",
               "Pratipada is 0–12 degrees", part=True))

# ---- Data: teacher's table and the workbook's own sheets
for cell, old, new in (("T5", "Chest, Lungs, Breasts, Ribcage, Stomach (upper)", "Heart, Lungs"),
                       ("T6", "Heart, Spine, Upper back, Bones, Eyes (Sun's karaka)", "Stomach, Womb"),
                       ("T7", "Stomach (lower), Intestines, Digestive system, Abdomen, Navel", "Hip, Intestine"),
                       ("T8", "Lower abdomen, Kidneys, Lumbar region, Lower back, Skin", "Kidneys")):
    P.append(Patch("Reference Data", cell, old, new, "Kala Purusha body part as in the teacher's table (Sheet1)"))
_TA_OLD, _TA_NEW = "त थ द ध न (Ta, Tha, Da, Dha, Na)", "ट ठ ड ढ ण (Ṭa, Ṭha, Ḍa, Ḍha, Ṇa)"
P.append(Patch("Planet Characteristics", "E60", _TA_OLD, _TA_NEW, "Mercury's letters are the Ta-varga (Jupiter has the ta-varga)"))
P.append(Patch("Planet Profile", "AS8", _TA_OLD, _TA_NEW, "Mercury's letters are the Ta-varga (Jupiter has the ta-varga)"))
for sheet, cell in (("Planet Characteristics", "E14"), ("Planet Profile", "G8")):
    P.append(Patch(sheet, cell, "~288 days", "~1 year (moves with the Sun)", "Mercury goes round the zodiac in about a year"))
for sheet, cell in (("Planet Characteristics", "G14"), ("Planet Profile", "G10")):
    P.append(Patch(sheet, cell, "~324 days", "~1 year (moves with the Sun)", "Venus goes round the zodiac in about a year"))
P.append(Patch("Planet Characteristics", "C84",
               "Count houses from Sun's rashi to Moon's rashi. If Moon falls in houses 1–7 from Sun → Shukla Paksha (waxing). "
               "If Moon falls in houses 8–12 from Sun → Krishna Paksha (waning).",
               "Take the Moon's distance ahead of the Sun: 0°–180° → Shukla Paksha (waxing), 180°–360° → Krishna Paksha "
               "(waning) — the tithi (Tithi sheet). Counting signs from the Sun's rashi to the Moon's is only a rough guide "
               "and is wrong near the edges: Sun 20° Mesha with Moon 5° Mesha is Krishna Chaturdashi.",
               "paksha from the Sun–Moon distance"))
P.append(Patch("Nakshatra Detail", "H6", "Female", "Male", "Bharani is the male elephant (Revati is the female)"))
P.append(Patch("Nakshatra Detail", "D6", "Vaishya", "Mleccha", "Bharani's varna"))
P.append(Patch("Nakshatra Detail", "C8", None, "Moksha", "Rohini's purushartha"))
P.append(Patch("Planet Dignity", "I7", "16°–20° Kanya (Mercury)", "15°–20° Kanya (Mercury)",
               "Mercury's Moolatrikona is 15°–20° (Planet Characteristics, Planets)"))
P.append(Patch("Explanations", "B15", "Tula , Vrischika )", "Tula , Makara )", "Makara is the fourth Chara sign", part=True))
P.append(Patch("Guide & Explanations", "B208", "(since 0–0 is Moola Trikona)", "(since 0–20 is Moola Trikona)",
               "Simha's Moolatrikona is 0–20 degrees", part=True))
P.append(Patch("Nakshatras", "C4", "Pada lord", "Nakshatra lord", "the column holds the nakshatra's lord"))


# ---- Sessions 23 (2024 deck) to 27: house tables and planet natures (whole-cell edits, so a re-run never doubles them)
_S24_27 = [
    ("Bhava Info", "C7", "Neck, shoulders, throat, ears, arms, oesophagus", "Neck, shoulders, throat, ears, arms, oesophagus, hands",
     "S24 p.18: the 3rd house rules the hands"),
    ("Bhava Info", "C13", "Thighs", "Thighs, buttocks", "S24 p.31: the 9th house rules the buttocks and thighs"),
    ("Bhava Info", "C15", "Legs; left ear", "Legs, calves, shins; left ear", "S24: the 11th house rules the calves and shins"),
    ("Bhava Info", "E11", "Spouse, 2nd child, business partner, clients, the public",
     "Spouse, 2nd child, business partner, clients, the public, maternal grandmother", "S24/S25: the 7th is also the maternal grandmother"),
    ("Bhava Info", "D16", "Ketu", "Ketu, Saturn", "S25: Saturn is also a karaka of the 12th"),
]
for sheet, sun, moon, merc in (("Planet Profile", "X5", "X6", "X8"), ("Planet Characteristics", "B35", "C35", "E35")):
    _S24_27 += [
        (sheet, sun, "Separative planet; causes combustion to nearby planets",
         "Mild malefic (S26); separative planet; causes combustion to nearby planets", "S26 p.2: the Sun is a mild malefic"),
        (sheet, moon, "Benefic (when waxing/strong); feminine; water element; rules Karkataka",
         "Natural benefic (S26); waxing = stronger; feminine; water element; rules Karkataka", "S26 p.2: the Moon is a natural benefic"),
        (sheet, merc, "Neutral planet — takes the nature of the planet it associates with; Rajasic; karaka of communication and intellect",
         "Natural benefic (S26); Rajasic; karaka of communication and intellect", "S26 p.2: Mercury is a natural benefic"),
    ]
for sheet, rel, mars_job, merc_job in (("Planet Profile", "Q7", "R7", "R8"), ("Planet Characteristics", "D28", "D29", "E29")):
    _S24_27 += [
        (sheet, rel, "Younger Brother", "Younger Brother; brothers and male friends", "S23-2024 p.22: Mars, brothers and male friends"),
        (sheet, mars_job, "Commander in Chief; Dentist, Surgeon, Mechanic, Army, Security, Police, Fire engine dept, Supervisor, Engineer",
         "Commander in Chief; Dentist, Surgeon, Mechanic, Army, Security, Police, Fire engine dept, Supervisor, Engineer, Athlete",
         "S23-2024 p.20: Mars, the athlete"),
        (sheet, merc_job, "Prince (Portfolio); Teacher, Writer, Author, Broker, Publisher, Public speaker, Journalist, Trader, Ambassador, Accountant, Book seller",
         "Prince (Portfolio); Teacher, Writer, Author, Broker, Publisher, Public speaker, Journalist, Trader, Ambassador, Accountant, Book seller, Astrologer, Marketing",
         "S23-2024 pp.40, 44: Mercury, karaka of astrology; marketing"),
    ]
_S24_27 += [
    ("Planets", "D6", "the mother, the mind and emotions", "the mother, the mind and emotions, food, travel and change of place",
     "S23-2024 p.2: the Moon's karakatwas"),
    ("Planets", "D8", "speech, intellect, education and business", "speech, intellect, education and business; astrology, marketing and hobbies",
     "S23-2024 pp.40, 44: Mercury's karakatwas"),
]
for sheet, cell, old, new, why in _S24_27:
    P.append(Patch(sheet, cell, old, new, why))


# ---- Sessions 28-29 (spec §5.1): appended to the cells as the Sessions 23-27 patches left them
_S28_29 = [("Bhava Info", "C7", "Neck, shoulders, throat, ears, arms, oesophagus, hands",
            "Neck, shoulders, throat, ears, arms, oesophagus, hands, wrist", "S28 p.5: the 3rd house, the wrist area")]
_MARS_TRAITS = ("Courageous, Aggressive, Energetic / Action-oriented, Adventurous, Hasty & Quick / Dynamic, Impulsive, Faithful, "
                "Egoistic / Arrogant, Stubborn / Dominating, Quarrelsome, Anger, Retaliating")
_SATURN_TRAITS = "If strong: patient, disciplined, hardworking, philosophical. If weak: lazy, melancholic, inferiority complex"
_JUPITER_TRAITS = "Wise, Knowledgeable, Benevolent, Optimistic, Respectable, Generous, Spiritual, Just, Expansive"
_VENUS_PEOPLE = "Spouse / Wife (Kalatra Karaka), Daughter, Daughter-in-law, Aunt"
_MOON_HEALTH = "Mental health, fluids, immunity; Diseases: Cold, Cough, Phlegm, Mental disorders, Sinus, Swellings"
for sheet, cells in (("Planet Profile", ("T7", "T9", "T11", "T12", "T13", "Q10", "W6")),
                     ("Planet Characteristics", ("D31", "F31", "H31", "I31", "J31", "G28", "C34"))):
    mars, jup, sat, rahu, ketu, venus, moon = cells
    _S28_29 += [
        (sheet, mars, _MARS_TRAITS, _MARS_TRAITS + ", Commanding, Impatient", "S28 pp.5, 11: Mars, commanding and impatient"),
        (sheet, jup, _JUPITER_TRAITS, _JUPITER_TRAITS + ", Satwik", "S28 p.2: Jupiter, satwik"),
        (sheet, sat, _SATURN_TRAITS, _SATURN_TRAITS + "; traditional", "S28 p.12: Saturn, traditional"),
        (sheet, rahu, "(later session)", "Unconventional, Dominating", "S28 p.10: Rahu, unconventional and dominating"),
        (sheet, ketu, "(later session)", "Critic, Fault-finder", "S28 pp.9, 11: Ketu, critic and fault-finder"),
        (sheet, venus, _VENUS_PEOPLE, _VENUS_PEOPLE + "; karaka for relationships", "S28 p.10: Venus, karaka for relationships"),
        (sheet, moon, _MOON_HEALTH, _MOON_HEALTH + "; emotional disturbance leading to disease",
         "S28 p.8: the Moon, emotional disturbance leading to disease"),
    ]
for cell, old, add, why in (
        ("D5", "the father, the soul, health and status", "government and administration", "S28 pp.7, 12, 14: the Sun, government, administrator"),
        ("D6", "the mother, the mind and emotions, food, travel and change of place", "emotional disturbance leading to disease",
         "S28 p.8: the Moon, emotional disturbance leading to disease"),
        ("D7", "the younger co-born (sibling), courage, land and property", "red eyes, spicy and hot food", "S28 p.3: Mars, red eyes, spicy food"),
        ("D9", "children, wealth, the guru and dharma", "advice, a good friend circle, big handwriting",
         "S28 pp.5, 9, 14: Jupiter, advice, friend circle, handwriting"),
        ("D10", "the spouse, marriage, vehicles and the arts", "relationships, the daughter, hormonal imbalance",
         "S28 pp.8, 10: Venus, relationships, daughter, hormonal imbalance"),
        ("D11", "longevity, profession, servants and the elderly", "delay, chronic disease, tradition",
         "S28 pp.5, 8, 12: Saturn, delay, chronic disease, traditional"),
        ("D12", "foreign matters, sudden gains and illusion", "foreign sources and outsiders, different cuisines, wide eyes",
         "S28 pp.3, 15: Rahu, outsiders, cuisines, wide eyes"),
        ("D13", "moksha, mysticism and past-life karma", "criticism and fault-finding, litigation, small things",
         "S28 pp.6, 9, 11: Ketu, critic, litigation, small"),
        ("C7", "energy, courage and aggression", "commanding and impatient", "S28 pp.5, 11: Mars, commanding and impatient"),
        ("C9", "wisdom, nobility, expansion and good fortune", "satwik", "S28 p.2: Jupiter, satwik"),
        ("C12", "obsession, amplification and unconventionality", "dominating", "S28 p.10: Rahu, dominating"),
        ("C13", "detachment, spirituality and sudden severance", "critical and fault-finding", "S28 pp.9, 11: Ketu, critic, fault-finder")):
    _S28_29.append(("Planets", cell, old, f"{old}; {add}", why))
for sheet, cell, old, new, why in _S28_29:
    earlier = next((x for x in P if (x.sheet, x.cell) == (sheet, cell) and not x.part), None)
    if earlier is not None and earlier.new == old:
        # one patch per cell: from the audit's value or the Sessions 23-27 value straight to this release's
        earlier.olds, earlier.new, earlier.why = earlier.olds + (old,), new, f"{earlier.why}; {why}"
    else:
        P.append(Patch(sheet, cell, old, new, why))

# ---- Planet Profile (request of 16 Dec 2026): the Sun's karakatwas from her slides (PPT 1 to 30, pp. 120-122) and
#      Rahu / Ketu from Session 13's Node Comparison and her classification (p. 261: natural malefics, chaya grahas).
#      The planets run down column A (Sun in row 5 ... Ketu in row 13) and the fields across, in the order the page's
#      PLANET_PROFILE holds them (build_data.py writes them in column order): Sanskrit Name in B ... Beejakshari in BE.
PROFILE_FIELDS = [
    "Sanskrit Name", "Symbol", "English Name", "Inner / Outer", "Days per Rashi", "Time for Full Zodiac",
    "Direction of Motion", "Aspects (Drishti)", "Exaltation Rashi", "Deep Exaltation Degree", "Debilitation Rashi",
    "Deep Debilitation Degree", "Moola Trikona Range", "Own House (Swakshetra)", "Soul / Mind / Body", "Relationships",
    "Profession / Status", "Reputation", "Personality Traits", "Body Parts Ruled", "Constitution (Tridosha)",
    "General Health Indicator", "Nature", "Dasha Avatara", "Birthday (Tithi)", "Gothra", "Consorts / Wives",
    "Vehicle (Vahana)", "Numerology Number", "Combustion Effect", "Portfolio", "Tatwa (Element)", "Triguna", "Varna",
    "Color", "Metal", "Nava Dhanya", "Navarathna (Gemstone)", "Devatha", "Taste", "Drishti / Aspect", "Flower",
    "Direction", "Letters", "Education", "Season (Ritu)", "Gender", "Shape", "Parayana", "Plants",
    "Months of Pregnancy", "Spices", "Household Articles", "Animals", "Places", "Beejakshari Mantra"]
PROFILE_PLANETS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
PROFILE_ROW0 = 5


def profile_cell(planet, field):
    from openpyxl.utils import get_column_letter
    return f"{get_column_letter(PROFILE_FIELDS.index(field) + 2)}{PROFILE_ROW0 + PROFILE_PLANETS.index(planet)}"


def profile_field_of(cell):
    from openpyxl.utils.cell import column_index_from_string, coordinate_from_string
    col, row = coordinate_from_string(cell)
    return PROFILE_PLANETS[row - PROFILE_ROW0], PROFILE_FIELDS[column_index_from_string(col) - 2]


SUN_SLIDES = {                                   # her "KARAKATWAS OF SUN" slides, PPT 1 to 30 pp. 120-122
    "Portfolio": "King", "Tatwa (Element)": "Agni (Fire)", "Triguna": "Sathwa", "Varna": "Kshatriya",
    "Color": "Orange / Red", "Metal": "Copper", "Nava Dhanya": "Wheat", "Navarathna (Gemstone)": "Ruby",
    "Devatha": "Lord Shiva", "Taste": "Pungent", "Drishti / Aspect": "7th house", "Flower": "Lotus", "Direction": "East",
    "Letters": "अ आ इ ई उ ऊ ए ऐ ओ औ (Vowels / Swaras: a, ā, i, ī, u, ū, e, ai, o, au)",
    "Education": "Political science, Medicine, MBA", "Season (Ritu)": "Grishma (Summer)", "Gender": "Male",
    "Shape": "Circular", "Parayana": "Aditya Hrudayam", "Plants": "Wheat crops, Bilwa tree, Rudraksha",
    "Months of Pregnancy": "4th month & last month", "Spices": "Saffron, Pepper, Cloves, Cinnamon, Ginger",
    "Household Articles": "Lamp, Windows", "Animals": "Lion, Bull, Tiger",
    "Places": "Shiva temples, Courtyards, Open fields", "Beejakshari Mantra": "Om Haam Heem Houm Sah Suryaya Namah"}
NODE_NONE = "— (chāyā graha)"                     # the user's ruling: a node has no such value
NODE_ASPECT = "2nd, 5th and 9th in anti-clockwise direction"
NODE_FIELDS = {                                  # the workbook's own Node Comparison (Session 13) and p. 261
    "Rahu": {
        "Aspects (Drishti)": NODE_ASPECT, "Deep Exaltation Degree": NODE_NONE, "Deep Debilitation Degree": NODE_NONE,
        "Soul / Mind / Body": NODE_NONE, "Relationships": "Paternal grandfather / ancestors",
        "Profession / Status": "Photographers, scientists, black magicians, exports", "Reputation": NODE_NONE,
        "Body Parts Ruled": "Large intestine, mouth, lips, rectum", "Constitution (Tridosha)": "Vātha",
        "General Health Indicator": "Diseases: Leprosy, suicide, body pains, sudden death, murder, accidents, "
                                    "homosexuality, snake bite",
        "Nature": "Natural malefic (Papa graha); chāyā graha (shadow planet); Shanivat Rahu — behaves like Saturn",
        "Dasha Avatara": "Varāha (Boar)", "Birthday (Tithi)": "Pārthiva Saṁvatsara, Bhādrapada Māsa, Śukla Pūrṇamī",
        "Gothra": "Pyteenasa", "Consorts / Wives": "Siṁhī", "Vehicle (Vahana)": "Black Lion", "Numerology Number": "4",
        "Combustion Effect": "— (a chāyā graha is not combust)",
        "Portfolio": "Outsiders / foreigners / low-caste people", "Tatwa (Element)": "Vāyu tatwa (Shanivat Rahu)",
        "Triguna": "Tāmasika", "Color": "Black or ash colour", "Metal": "Graphite (black lead)",
        "Nava Dhanya": "Urad dal", "Navarathna (Gemstone)": "Gomedha (hessonite)", "Devatha": "Goddess Durga",
        "Taste": "Sour", "Drishti / Aspect": NODE_ASPECT, "Direction": "South-West", "Gender": "Female",
        "Parayana": "Durga Kavacham", "Household Articles": "Big vessels, TV, umbrella, electronic items",
        "Animals": "Snakes, lizard, reptiles, owl, bees",
        "Places": "Snake holes, ant hills, graveyards, tombs, caves, Durga temple, mosque, gurudwaras",
        "Beejakshari Mantra": "Om Bhraam Bhreem Bhroum Sah Rahave Namah"},
    "Ketu": {
        "Aspects (Drishti)": NODE_ASPECT, "Deep Exaltation Degree": NODE_NONE, "Deep Debilitation Degree": NODE_NONE,
        "Soul / Mind / Body": NODE_NONE, "Relationships": "Maternal grandfather",
        "Profession / Status": "Doctors, priests, astrologers, healers, tailors, lawyers, saints", "Reputation": NODE_NONE,
        "Body Parts Ruled": "Small intestine, anus, nail, hair, moustache, penis", "Constitution (Tridosha)": "Pitha",
        "General Health Indicator": "Diseases: Small pox, itches and sores, piles, cancer, viral fever",
        "Nature": "Natural malefic (Papa graha); chāyā graha (shadow planet); Kujavat Ketu — behaves like Mars",
        "Dasha Avatara": "Matsya (Fish)", "Birthday (Tithi)": "Keelaka Saṁvatsara, Mārgaśira Māsa, Amāvāsyā",
        "Gothra": "Jaimini", "Consorts / Wives": "Chitralekhā", "Numerology Number": "7",
        "Combustion Effect": "— (a chāyā graha is not combust)",
        "Portfolio": "Outsiders / sanyāsis", "Tatwa (Element)": "Agni tatwa (Kujavat Ketu)", "Triguna": "Tāmasika",
        "Color": "Multi-coloured", "Metal": "Mica", "Nava Dhanya": "Horse gram",
        "Navarathna (Gemstone)": "Cat's eye (vaidurya)", "Devatha": "Lord Gaṇeśa", "Taste": "Sour",
        "Drishti / Aspect": NODE_ASPECT, "Direction": "North-East", "Gender": "Male", "Parayana": "Gaṇeśa Stotram",
        "Household Articles": "Rope, chain, thread, swing, wire, sewing machine, cradle",
        "Animals": "Serpents, dogs, rats, squirrel, fish, cuckoo",
        "Places": "Tunnels, Vināyaka temple, Buddhist temples, churches, Jain temples, pūjā room",
        "Beejakshari Mantra": "Om Sraam Sreem Sroum Sah Ketave Namah"}}
# the node fields that still read "(later session)"; the others (Portfolio onwards) are empty
NODE_LATER = {"Aspects (Drishti)", "Deep Exaltation Degree", "Deep Debilitation Degree", "Soul / Mind / Body",
              "Relationships", "Profession / Status", "Reputation", "Body Parts Ruled", "Constitution (Tridosha)",
              "General Health Indicator", "Nature", "Dasha Avatara", "Birthday (Tithi)", "Gothra", "Consorts / Wives",
              "Vehicle (Vahana)", "Numerology Number", "Combustion Effect"}
PROFILE_PATCHES = [Patch("Planet Profile", profile_cell("Sun", f), None, v, f"pp. 120-122: the Sun's {f}")
                   for f, v in SUN_SLIDES.items()]
PROFILE_PATCHES.append(Patch("Planet Profile", profile_cell("Sun", "Relationships"), "Father, Father-in-law",
                             "Father, Father-in-law, 1st son", "p. 120: the Sun, also the 1st son"))
PROFILE_PATCHES.append(Patch("Planet Profile", profile_cell("Sun", "General Health Indicator"), "General Health, Vitality",
                             "General Health, Vitality; Diseases: Eyesight, Migraine, Heart disease, Sunstroke, Fever",
                             "S6 p. 10: the Sun's diseases (audit of 24 Dec 2026)"))
for _node, _fields in NODE_FIELDS.items():
    for _f, _v in _fields.items():
        PROFILE_PATCHES.append(Patch("Planet Profile", profile_cell(_node, _f), "(later session)" if _f in NODE_LATER else None,
                                     _v, f"Session 13 / p. 261: {_node}'s {_f}"))
P += PROFILE_PATCHES

PATCHES = P


def apply_patches(wb, patches=PATCHES):
    """Apply to an open workbook; returns [(status, patch, current_text)] with status in
    'fixed', 'already fixed', 'skipped' (the cell holds something else), 'no sheet'."""
    out = []
    for p in patches:
        if p.sheet not in wb.sheetnames:
            out.append(("no sheet", p, None))
            continue
        cell = wb[p.sheet][p.cell]
        cur = _text(cell.value)
        if p.part:
            text = "" if cur is None else str(cur)
            if p.old in text:
                cell.value = text.replace(p.old, p.new)
                out.append(("fixed", p, cur))
            elif p.new in text:
                out.append(("already fixed", p, cur))
            else:
                out.append(("skipped", p, cur))
        elif cur in p.olds or (p.old is None and cur in (None, "")):
            cell.value = p.new
            out.append(("fixed", p, cur))
        elif cur == p.new:
            out.append(("already fixed", p, cur))
        else:
            out.append(("skipped", p, cur))
    return out


def patch_master(path, dry_run=False):
    """Back up and patch the workbook at `path`; returns (backup or None, results)."""
    path = pathlib.Path(path)
    wb = load_workbook(path)
    results = apply_patches(wb)
    backup = None
    if not dry_run and any(s == "fixed" for s, _, _ in results):
        backup = backup_master(path, "before-audit-fixes")
        wb.save(path)
    return backup, results


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    for stream in (sys.stdout, sys.stderr):      # never crash on a character the console's code page lacks
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass
    if "-h" in argv or "--help" in argv:
        print(__doc__)
        return 0
    path = argv[argv.index("--workbook") + 1] if "--workbook" in argv else b23.find_master()
    if not path or not pathlib.Path(path).exists():
        raise SystemExit("No Classification_for_Horoscope_Analysis_*.xlsx workbook found next to this script.")
    dry = "--dry-run" in argv
    backup, results = patch_master(path, dry_run=dry)
    counts = {}
    for status, p, cur in results:
        counts[status] = counts.get(status, 0) + 1
        line = f"{status:13s} {p.sheet}!{p.cell} — {p.why}"
        if status == "skipped":
            line += f"\n              (left as it is: the cell no longer holds what the audit found — now {str(cur)[:80]!r})"
        print(line)
    print()
    print(", ".join(f"{n} {s}" for s, n in counts.items()))
    if dry:
        print("Dry run: nothing was saved.")
    elif backup:
        print(f"Backup: {backup}")
        print("Open the workbook in Excel and save once, so the new formulas' results are stored with it.")
    else:
        print("Nothing to change.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
