#!/usr/bin/env python3
"""Session 23 engine: bhava classifications, readings, daśā linking and prediction layers.

Signs are 0-based everywhere here (Mesha = 0 … Meena = 11), houses 1-12 counted from the Lagna sign.
The rules come from session23_rules.json (built from Session23_Rules.xlsx by build_session23.py);
its `reference` block is a copy of the tables in index.html, so nothing is kept twice by hand.

The same logic exists as JavaScript in index.html (s23* functions) and as formulas in the Excel
calculator; test_session23_cross_impl.py keeps all three identical.
"""
import datetime
import json
import math
import pathlib

PLANET_ORDER = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
CLASS_ORDER = ["Kendra", "Trikona", "Panapara", "Apoklima", "Upachaya", "Apachaya", "Maraka",
               "Dusthana", "Badhaka", "Trishadaya"]

_DEFAULT_JSON = pathlib.Path(__file__).resolve().parent / "session23_rules.json"


def load_rules(path=None):
    return json.loads(pathlib.Path(path or _DEFAULT_JSON).read_text(encoding="utf-8"))


# ---------------------------------------------------------------- houses, lords, occupants
def house_sign(lagna, house):
    """0-based sign of `house` (1-12) for a chart whose Lagna is in sign `lagna`."""
    return (lagna + house - 1) % 12


def house_lord(rules, lagna, house):
    return rules["reference"]["RASHI"][house_sign(lagna, house)]["lord"]


def house_of(lagna, sign):
    """House (1-12) that `sign` occupies."""
    return (sign - lagna) % 12 + 1


def occupants(lagna, signs):
    """{house: [planets]} for houses 1-12, planets in Sun…Ketu order."""
    out = {h: [] for h in range(1, 13)}
    for p in PLANET_ORDER:
        if p in signs:
            out[house_of(lagna, signs[p])].append(p)
    return out


# ---------------------------------------------------------------- classes
def badhaka_house(rules, lagna):
    return rules["badhaka"][rules["reference"]["RASHI"][lagna]["mode"]]


def class_houses(rules, name, lagna):
    """Houses of a class; Badhaka depends on the Lagna's mode (Chara / Sthira / Dwisabhava)."""
    if name == "Badhaka":
        return [badhaka_house(rules, lagna)]
    return next(c["houses"] for c in rules["classes"] if c["name"] == name)


def _row(rules, lagna, signs, occ, house):
    lord = house_lord(rules, lagna, house)
    return {"house": house, "sign": house_sign(lagna, house), "planets": occ[house], "lord": lord,
            "lord_house": house_of(lagna, signs[lord]) if lord in signs else None}


def classification_tables(rules, lagna, signs):
    """{class: [rows]} in the slides' format — house, sign, planets in it, lord, house the lord sits in."""
    occ = occupants(lagna, signs)
    return {name: [_row(rules, lagna, signs, occ, h) for h in class_houses(rules, name, lagna)]
            for name in CLASS_ORDER}


def house_class_matrix(rules, lagna):
    """12 rows {house, sign, classes} — which of the 10 classes each house belongs to."""
    memberships = {name: class_houses(rules, name, lagna) for name in CLASS_ORDER}
    return [{"house": h, "sign": house_sign(lagna, h),
             "classes": [n for n in CLASS_ORDER if h in memberships[n]]} for h in range(1, 13)]


def badhaka(rules, lagna, signs):
    """Badhakasthana for the Lagna: {mode, house, sign, lord, occupants}."""
    house = badhaka_house(rules, lagna)
    return {"mode": rules["reference"]["RASHI"][lagna]["mode"], "house": house, "sign": house_sign(lagna, house), "lord": house_lord(rules, lagna, house),
            "occupants": occupants(lagna, signs)[house]}


# ---------------------------------------------------------------- nature, class readings, roles
ROLE_ORDER = ["Maraka lord", "Maraka occupant", "Badhakadhipati", "Badhaka occupant",
              "Dusthana lord", "Trishadaya lord"]
BENEFICS = ("Jupiter", "Venus", "Mercury", "Moon")     # Session 26: natural benefics
MILD_MALEFIC = "Sun"                                   # Session 26: a mild malefic


def moon_waxing(sun_lon, moon_lon):
    """True in Shukla paksha: tithi 1-15 (the page's computeTithi)."""
    sep = (moon_lon - sun_lon) % 360
    return math.floor(sep / 12) + 1 <= 15            # Math.floor(sep / 12), as the page


def nature(planet):
    """Session 26: Jupiter, Venus, Mercury and the Moon are natural benefics; Saturn, Mars, Rahu and Ketu natural
    malefics; the Sun a mild malefic. The Moon's paksha changes its strength (moon_strength), not its nature."""
    if planet in BENEFICS:
        return "benefic"
    return "mild malefic" if planet == MILD_MALEFIC else "malefic"


def nature_class(planet):
    """The rule class a planet's nature selects: a mild malefic takes the malefic rules."""
    return "benefic" if planet in BENEFICS else "malefic"


def moon_strength(waxing):
    if waxing is None:
        return ""
    return "Shukla (waxing) — stronger" if waxing else "Krishna (waning) — weaker"


def _mild(planet, applies, text):
    return "(mild) " + text if planet == MILD_MALEFIC and applies == "malefic" else text


def class_readings(rules, lagna, signs, ctx=None):
    """One entry per placed planet: {planet, house, classes, texts} from the ClassRules sheet.
    The Sun takes the malefic rules, each marked "(mild) ". A rule with When 'not weak' (the S25 Dusthana line) is
    kept only for a planet that is not weak (spec §6.2.5)."""
    ctx = ctx or context(lagna, signs)
    out = []
    for p in PLANET_ORDER:
        if p not in signs:
            continue
        house = house_of(lagna, signs[p])
        kind = nature_class(p)
        classes = [c for c in CLASS_ORDER if house in class_houses(rules, c, lagna)]
        texts = [_mild(p, r["applies"], r["text"]) for c in classes for r in rules["class_rules"]
                 if r["class"] == c and r["applies"] in ("any", kind) and house not in r["exclude_houses"]
                 and not (r.get("when") == "not weak" and strength(rules, ctx, p) == "weak")]
        out.append({"planet": p, "house": house, "classes": classes, "texts": texts})
    return out


def planet_roles(rules, lagna, signs):
    """{planet: [roles]} — the six daśā-relevant roles, in ROLE_ORDER. Rahu and Ketu get occupant roles only."""
    bad = badhaka_house(rules, lagna)
    lords = lambda houses: {house_lord(rules, lagna, h) for h in houses}
    occ = occupants(lagna, signs)
    roles = {}
    for p in PLANET_ORDER:
        mine = []
        if p in lords((2, 7)):
            mine.append("Maraka lord")
        if p in occ[2] + occ[7]:
            mine.append("Maraka occupant")
        if p in lords((bad,)):
            mine.append("Badhakadhipati")
        if p in occ[bad]:
            mine.append("Badhaka occupant")
        if p in lords((6, 8, 12)):
            mine.append("Dusthana lord")
        if p in lords((3, 6, 11)):
            mine.append("Trishadaya lord")
        roles[p] = mine
    return roles


# ---------------------------------------------------------------- dignity (port of the page's planetDignity)
def _relation(ref, planet, lord):
    nf = ref["NATURAL_FRIENDS"].get(planet)
    if not nf or planet == lord:
        return None
    if lord in nf["friend"]:
        return "friend"
    if lord in nf["enemy"]:
        return "enemy"
    return "neutral"


# Rāhu and Ketu own no rāśi; outside their exaltation/debilitation they carry no sthāna-bala tier.
NODE_LABEL = "Node (no rulership)"
NODE_NOTE = "a node owns no rāśi — it gives the results of the sign's lord"


def dignity(rules, planet, sign, deg=None):
    """{label, flag, bala, note} — identical to planetDignity(planet, sign + 1, deg) in index.html."""
    ref = rules["reference"]
    n = sign + 1
    d = ref["RASHI_DIGNITY"][str(n)]
    dd = ref["DIGNITY_DEG"].get(planet)
    own = ref["PLANET_OWN_HOUSES"].get(planet, [])
    is_mt_sign = bool(dd) and n == dd["mtR"]
    in_mt_range = is_mt_sign and (deg is None or dd["mt"][0] <= deg <= dd["mt"][1])
    near = lambda target: deg is not None and abs(deg - target) <= 1.0

    def out(label, flag, bala, note):
        return {"label": label, "flag": flag, "bala": bala, "note": note}

    if planet in d["exalted"]:
        # Moon and Mercury are exalted in their own MT sign: exaltation holds only to the deep degree
        overlaps_mt = is_mt_sign and deg is not None and deg > dd["exD"]
        if not overlaps_mt:
            if dd and n == dd["exR"] and near(dd["exD"]):
                return out("Deep Exalted", "exalted", 100, f"deep exaltation {dd['exD']}°")
            return out("Exalted", "exalted", 100, f"exaltation sign · deep {dd['exD']}°" if dd else "")
    if planet in d["debilitated"]:
        if dd and n == dd["deR"] and near(dd["deD"]):
            return out("Deep Debilitated", "debilitated", 0, f"deep debilitation {dd['deD']}°")
        return out("Debilitated", "debilitated", 0, f"debilitation sign · deep {dd['deD']}°" if dd else "")
    if planet in ("Rahu", "Ketu"):
        return out(NODE_LABEL, "node", None, NODE_NOTE)
    if in_mt_range:
        return out("Own (Moolatrikona)", "mtr", 75, f"MT {dd['mt'][0]}–{dd['mt'][1]}°" if dd else "")
    if n in own:
        note = f"Own {dd['mt'][1]}–30° · MT {dd['mt'][0]}–{dd['mt'][1]}°" if is_mt_sign and dd else "own sign"
        return out("Own House", "own", 50, note)
    rel = _relation(ref, planet, d["lord"])
    if rel == "friend":
        return out("Friend's House", "friend", 25, f"lord {d['lord']} — friend")
    if rel == "neutral":
        return out("Neutral House", "neutral", 12.5, f"lord {d['lord']} — neutral")
    if rel == "enemy":
        return out("Enemy's House", "enemy", 0, f"lord {d['lord']} — enemy")
    return out("—", "neutral", None, "")


def digbala(rules, planet, house):
    """'strong' in the planet's directional-strength house, 'lost' in the opposite one, else None."""
    row = rules["digbala"].get(planet)
    if not row:
        return None
    return "strong" if house == row["strong"] else "lost" if house == row["lost"] else None


# ---------------------------------------------------------------- chart context and strength (Sessions 24-27)
GENDERS = ("Male", "Female")
MALE_PLANETS = ("Sun", "Mars", "Jupiter")
STRONG_LABELS = ("Deep Exalted", "Exalted", "Own (Moolatrikona)", "Own House", "Friend's House")
WEAK_LABELS = ("Deep Debilitated", "Debilitated", "Enemy's House")
MODE_WORD = {"Chara": "movable", "Sthira": "fixed", "Dwisabhava": "dual"}


def context(lagna, signs, degs=None, waxing=None, retro=None, gender=None, age=None, maha=None, bhukti=None,
            day_birth=None):
    """Everything the Sessions 24-27 rules read from a chart. `gender` other than Male/Female counts as not given;
    `age` (years), `maha` and `bhukti` (running daśā lords) may be None when the birth time is not known; `day_birth`
    (born between sunrise and sunset: Mahā Bhāgya Yoga) is None when it is not known."""
    return {"lagna": lagna, "signs": dict(signs), "degs": dict(degs or {}), "waxing": waxing, "retro": dict(retro or {}),
            "gender": gender if gender in GENDERS else None, "age": age, "maha": maha, "bhukti": bhukti,
            "day_birth": day_birth if day_birth in (True, False) else None}


def dasha_now(rules, moon_lon, birth, now):
    """Age in years and the running Mahādaśā and Bhukti lords (None outside the 120-year span)."""
    d = vimshottari(rules, moon_lon, birth, now)
    run = d["running"]
    return {"age": (now - birth).total_seconds() / (_YEAR_DAYS * 86400),
            "maha": d["cur_maha"]["lord"] if run else None, "bhukti": d["cur_bhukti"]["lord"] if run else None}


def combust(rules, ctx, planet):
    """Within COMBUST_ORB degrees of the Sun in the same sign (the rule graha_graha uses); False without degrees."""
    ref, sg, dg = rules["reference"], ctx["signs"], ctx["degs"]
    if planet not in ref["COMBUST_PLANETS"] or planet not in sg or "Sun" not in sg or sg[planet] != sg["Sun"]:
        return False
    if dg.get(planet) is None or dg.get("Sun") is None:
        return False
    return abs(dg[planet] - dg["Sun"]) <= ref["COMBUST_ORB"]


def afflicted(rules, ctx, planet):
    """R5: debilitated, in an enemy's sign, or combust."""
    d = dignity(rules, planet, ctx["signs"][planet], ctx["degs"].get(planet))
    return d["flag"] in ("debilitated", "enemy") or combust(rules, ctx, planet)


def aspect_signs(rules, planet, sign):
    """[(aspect counted forward, sign it falls on)] for a planet in `sign`."""
    return [(h, (sign + h - 1) % 12) for h in rules["reference"]["SPECIAL_ASPECTS"][planet]]


def aspects_on(rules, ctx, sign):
    """Placed planets whose aspect falls on `sign`: [{by, house_aspect}] in planet order."""
    sg = ctx["signs"]
    return [{"by": p, "house_aspect": h} for p in PLANET_ORDER if p in sg
            for h, t in aspect_signs(rules, p, sg[p]) if t == sign]


def teacher_count(planet, h):
    """The teacher's count of an aspect: Rahu and Ketu count anti-clockwise (forward 12, 9, 5 = her 2nd, 5th, 9th)."""
    return (13 - h) % 12 + 1 if planet in ("Rahu", "Ketu") else h


def aspect_meaning(rules, planet, h, from_house=None):
    """What an aspect means (S24, S27): the planet's reading for this aspect from its house, then for this aspect,
    then for its aspects in general; when the teacher gives none, 'to see, to influence' (S27 p.18).
    `h` is counted forward; Rahu and Ketu rows use her anti-clockwise count."""
    c = teacher_count(planet, h)
    rows = rules["aspect_meaning"]
    find = lambda pl, a, f: next((r for r in rows if (r["planet"], r["aspect"], r["from_house"]) == (pl, a, f)), None)
    found = [r for r in ((find(planet, c, from_house) if from_house else None), find(planet, c, None), find(planet, None, None)) if r]
    if not found:
        found = [r for r in (find("any", None, None),) if r]
    return [{"text": r["text"], "status": r["status"], "source": r["source"]} for r in found]


def _meanings(rules, planet, h, from_house):
    return [m["text"] for m in aspect_meaning(rules, planet, h, from_house)]


STRENGTH_MALEFICS = ("Sun", "Mars", "Saturn", "Rahu", "Ketu")     # the Sun counts as a mild malefic (R10)


def strength_detail(rules, ctx, planet):
    """Session 29 (pp.17, 29; spec D1, S1, S2): {word, reasons}.
    weak — debilitated, in an enemy's sign, combust, or with Rahu (a sign of weakness wins over a good sign);
    strong — exalted, Moolatrikona, own or friend's sign, and no malefic aspects it;
    mixed — such a sign, but a malefic aspects it (each named);
    depends — otherwise. Rahu and Ketu follow their exaltation and debilitation signs; elsewhere they depend on
    the sign's lord ("Node (no rulership)"). Rahu is never "with Rahu" itself. Mercury's combustion does not weaken
    it: it is usually with the Sun (class of 10 Dec 2026); the combust fact itself stays (combust())."""
    sg = ctx["signs"]
    sign = sg[planet]
    label = dignity(rules, planet, sign, ctx["degs"].get(planet))["label"]
    weak = ([label] if label in WEAK_LABELS else []) \
        + (["combust"] if planet != "Mercury" and combust(rules, ctx, planet) else []) \
        + (["with Rahu"] if planet != "Rahu" and sg.get("Rahu") == sign else [])
    if weak:
        return {"word": "weak", "reasons": weak}
    if label in STRONG_LABELS:
        mal = [f"aspected by {a['by']}" for a in aspects_on(rules, ctx, sign) if a["by"] in STRENGTH_MALEFICS and a["by"] != planet]
        return {"word": "mixed", "reasons": mal} if mal else {"word": "strong", "reasons": [label]}
    return {"word": "depends", "reasons": [label]}


def strength(rules, ctx, planet):
    """The strength word of strength_detail(): strong, weak, mixed or depends."""
    return strength_detail(rules, ctx, planet)["word"]


PAKSHA_PHRASE = {True: "waxing (Shukla Pakṣa)", False: "waning (Kṛṣṇa Pakṣa)"}   # the Moon's, in strength_overall
WITH_MALEFICS = ("Saturn", "Mars", "Ketu")      # class of 29 Oct 2026: with these (or Rahu, S29) a planet is weak


def _house_strength_phrase(rules, lagna, house):
    kendra, trikona = house in class_houses(rules, "Kendra", lagna), house in class_houses(rules, "Trikona", lagna)
    if kendra and trikona:
        return f"in the {ordinal(house)} (Kendra and Trikoṇa)"
    if kendra or trikona:
        return f"in a {'Kendra' if kendra else 'Trikoṇa'} (the {ordinal(house)})"
    return ""


def strength_overall(rules, ctx, planet):
    """Session 29's strength with the factors of the class of 29 Oct 2026, as {word, stronger, weaker}. Her answer: a
    planet is strong in its own, exalted, Mūlatrikoṇa or friend's sign, in a Kendra or Trikoṇa, or with or aspected
    by a benefic; weak in an enemy's sign or debilitated, or with Saturn, Mars, Rāhu or Ketu; weaker in a duṣthāna.
    Weak outright: Session 29's weakness (debilitated, enemy's sign, combust, with Rāhu) or with Saturn, Mars or Ketu;
    otherwise strong with only stronger factors, mixed with both, weak with only weaker ones (a duṣthāna, a malefic's
    aspect), depends with none (a neutral sign, nothing else). Session 29's own word (strength_detail) still chooses
    Session 29's texts: her deck gives "strong" texts for a lord in a duṣthāna, which the house factor would hide.
    The Moon's pakṣa (Sessions 12, 26; the user's ruling of 2 Nov 2026) follows the sign: waxing is stronger, waning
    weaker, nothing when it is not known. Her answer of 4 Nov 2026, "for all the malefic planets, the Upachaya houses
    are good", makes a malefic (the Sun a mild one) in the 3rd, 6th, 10th or 11th stronger."""
    lagna, sg = ctx["lagna"], ctx["signs"]
    sign, house = sg[planet], house_of(lagna, sg[planet])
    s29 = strength_detail(rules, ctx, planet)
    label = dignity(rules, planet, sign, ctx["degs"].get(planet))["label"]
    stronger = [label] if label in STRONG_LABELS else []
    weaker = list(s29["reasons"]) if s29["word"] == "weak" else []
    if planet == "Moon" and ctx["waxing"] is not None:
        (stronger if ctx["waxing"] else weaker).append(PAKSHA_PHRASE[ctx["waxing"]])
    phrase = _house_strength_phrase(rules, lagna, house)
    stronger += [phrase] if phrase else []
    if nature_class(planet) == "malefic" and house in class_houses(rules, "Upachaya", lagna):
        stronger.append(f"a malefic in an Upachaya (the {ordinal(house)})")     # class of 4 Nov 2026
    company = [p for p in PLANET_ORDER if p != planet and sg.get(p) == sign]
    stronger += [f"with {p}" for p in company if p in BENEFICS]
    outright = [f"with {p}" for p in company if p in WITH_MALEFICS]
    weaker += outright
    if house in class_houses(rules, "Dusthana", lagna):
        weaker.append(f"in a duṣthāna (the {ordinal(house)})")
    for a in aspects_on(rules, ctx, sign):
        if a["by"] != planet:
            if a["by"] in BENEFICS:
                stronger.append(f"aspected by {a['by']}")
            elif a["by"] in STRENGTH_MALEFICS:
                weaker.append(f"aspected by {a['by']}")
    if s29["word"] == "weak" or outright:
        word = "weak"
    else:
        word = "mixed" if stronger and weaker else "strong" if stronger else "weak" if weaker else "depends"
    return {"word": word, "stronger": stronger, "weaker": weaker}


def strength_points(rules, ctx, planet):
    """Her points for a weak or a strong planet in its house (class of 29 Oct 2026: S23_GrahaInBhava IfWeak and
    IfStrong), by the overall strength: weak — the IfWeak points; strong — the IfStrong points; mixed or depends —
    both, the strong ones first (as Session 29 shows its rows). [{"when": "weak" | "strong", "text"}]."""
    house = house_of(ctx["lagna"], ctx["signs"][planet])
    cell = next(x for x in rules["graha_in_bhava"] if x["planet"] == planet and x["house"] == house)
    word = strength_overall(rules, ctx, planet)["word"]
    return ([{"when": "strong", "text": t} for t in cell.get("if_strong", []) if word != "weak"]
            + [{"when": "weak", "text": t} for t in cell.get("if_weak", []) if word != "strong"])


def lords_houses(rules, lagna, planet):
    return [h for h in range(1, 13) if house_lord(rules, lagna, h) == planet]


def ruled_phrase(houses):
    """'(rules the 9th)', '(rules the 5th and 12th)', '(rules the 1st, 4th and 7th)'; '' for a planet ruling none."""
    if not houses:
        return ""
    names = [ordinal(h) for h in houses]
    return "(rules the " + (names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]) + ")"


def resolve_planets(rules, ctx, spec):
    """The placed planets a ChartReadings Planet/With cell names: a planet, every benefic/malefic, or 'Nth lord'."""
    sg = ctx["signs"]
    if spec in ("benefic", "malefic"):
        return [p for p in PLANET_ORDER if p in sg and nature_class(p) == spec]
    if spec.endswith(" lord"):
        lord = house_lord(rules, ctx["lagna"], int(spec[:-7]))
        return [lord] if lord in sg else []
    return [spec] if spec in sg else []


def _aspects_sign(rules, sg, p, sign):
    return any(t == sign for _, t in aspect_signs(rules, p, sg[p]))


# Her sentences that state a planet's dignity show only when it holds (spec 2026-10-13, built into the code by the
# user's choice). Keyed by her row's key cells; who = a planet, "Nth lord", or "lord" (the lord of the row's LordOf).
READING_CLAIMS = {("aspects", "1st lord", "", 1, ""): ("Sun", "exalted")}               # S28 p.2: "Sun … is exalted"
LORD_IN_CLAIMS = {(9, 5, "", False): ("lord", "exalted"),                               # S28 p.12
                  (8, 12, "", True): ("12th lord", "debilitated"),                      # S28 p.16, the Parivartana:
                  # keyed (smaller house, larger house, "", True) — it follows the house pair, whatever its Condition
                  (7, 4, "weak", False): ("lord", "debilitated"),                       # S28 pp.9-10
                  (8, 12, "weak", False): ("lord", "debilitated"),                      # S28 p.11
                  (10, 4, "weak", False): ("lord", "debilitated")}                      # S28 p.13


def claim_holds(rules, ctx, claim, lord_of=None):
    """True when `claim` = (who, flag) holds for the chart (or there is none). A planet not placed fails."""
    if claim is None:
        return True
    who, flag = claim
    if who == "lord":
        who = house_lord(rules, ctx["lagna"], lord_of)
    elif who.endswith(" lord"):
        who = house_lord(rules, ctx["lagna"], int(who[:-7]))
    sg = ctx["signs"]
    return who in sg and dignity(rules, who, sg[who], ctx["degs"].get(who))["flag"] == flag


def chart_readings(rules, ctx):
    """Her Chart 3 sentences (S23_ChartReadings) that hold for this chart, in sheet order (spec §6.4):
    [{kind, house, on, with, text, status, source}]. `on` = the planets the Planet cell matched, `with` = the planets
    the With cell matched (a different planet each time); for a malefic+malefic row, `on` holds both."""
    lagna, sg = ctx["lagna"], ctx["signs"]
    flag = lambda p: dignity(rules, p, sg[p], ctx["degs"].get(p))["flag"]
    out = []
    for r in rules.get("chart_readings", []):
        if not claim_holds(rules, ctx, READING_CLAIMS.get((r["kind"], r["planet"], r["with"], r["house"], r["condition"]))):
            continue
        kind = r["kind"]
        cands = [p for p in resolve_planets(rules, ctx, r["planet"]) if not r["condition"] or flag(p) == r["condition"]]
        partners = resolve_planets(rules, ctx, r["with"]) if r["with"] else None
        on, with_ = [], []
        if kind == "aspects planet":
            target = r["with"]
            if target in sg:
                on, with_ = [p for p in cands if p != target and _aspects_sign(rules, sg, p, sg[target])], [target]
        elif kind == "aspects lord":
            lord = house_lord(rules, lagna, r["house"])
            if lord in sg:
                on = [p for p in cands if p != lord and _aspects_sign(rules, sg, p, sg[lord])]
        else:
            sign = house_sign(lagna, r["house"])
            hits = (lambda p: sg[p] == sign) if kind == "in" else (lambda p: _aspects_sign(rules, sg, p, sign))
            on = [p for p in cands if hits(p)]
            if partners is not None:
                together = (lambda p, q: sg[p] == sg[q]) if kind == "in" else (lambda p, q: hits(q))
                pairs = [(p, q) for p in on for q in partners if q != p and together(p, q)]
                if r["planet"] == r["with"]:                      # e.g. two malefics aspecting the 2nd
                    on = sorted({x for pq in pairs for x in pq}, key=PLANET_ORDER.index)
                else:
                    on = [p for p in on if any(pp == p for pp, _ in pairs)]
                    with_ = [q for q in partners if any(qq == q for _, qq in pairs)]
                if not pairs:
                    on = []
        if on:
            out.append({"kind": kind, "house": r["house"], "on": on, "with": with_, "text": r["text"],
                        "status": r["status"], "source": r["source"]})
    return out


def _aspect_items(rules, ctx, house):
    """The planets aspecting `house`, each with its aspect, the houses it rules (S28 p.14) and her meanings."""
    lagna, sg = ctx["lagna"], ctx["signs"]
    mine = [x for x in chart_readings(rules, ctx) if x["kind"] == "aspects" and x["house"] == house]
    # a reading is listed once, with the first planet it names
    return [{"by": a["by"], "aspect": aspect_name(a["by"], a["house_aspect"]), "rules": lords_houses(rules, lagna, a["by"]),
             "meanings": _meanings(rules, a["by"], a["house_aspect"], house_of(lagna, sg[a["by"]])),
             "readings": [x["text"] for x in mine if x["on"][0] == a["by"]]}
            for a in aspects_on(rules, ctx, house_sign(lagna, house))]


def sign_line(rules, sign):
    """S27 pp.9-10: the sign's mode, element and direction; a dual sign repeats the matter, an earth sign means property."""
    r = rules["reference"]["RASHI"][sign]
    text = f"{r['sanskrit']} is a {MODE_WORD[r['mode']]} ({r['mode']}) sign, {r['tatwa']} tatwa, {r['direction']}."
    if r["mode"] == "Dwisabhava":
        text += " A dual sign: the matter is continuous or repeated."
    if r["tatwa"] == "Prithvi":
        text += " An earth (Prithvi) sign: it concerns property."
    return text


def is_male_sign(rules, sign):
    return rules["reference"]["RASHI"][sign]["oddEven"].startswith("Odd")


# ---------------------------------------------------------------- conditional readings (spec §6.6)
# The fixed keys of the S23_Conditions sheet, in the order the readings are listed.
CONDITION_KEYS = ("saturn_matures", "saturn_retro_1", "saturn_afflicted_10_young", "saturn_mars_12", "saturn_afflicted_6",
                  "saturn_afflicted_12", "jupiter_md_8", "jupiter_md_11", "venus_dasha_9", "rahu_md_9",
                  "twelfth_hidden_talent", "upachaya_30s", "ketu_12_purpose", "venus_afflicted", "venus_good",
                  "venus_mercury_5", "seventh_lord_12", "mercury_foreign_language", "moon_dual_10", "venus_meets_wife",
                  "jupiter_husband", "first_child_male")
SATURN_MATURES_AGE, KETU_PURPOSE_AGE = 36, 35          # R6; S25 p.41


def _condition_row(rules, key, planet, house):
    """The S23_Conditions row for this key: planet and house both matching first, then house, then planet, then any."""
    best, score = None, -1
    for r in rules["conditions"]:
        if r["key"] != key or r["planet"] not in (None, planet) or r["house"] not in (None, house):
            continue
        s = (r["house"] is not None) * 2 + (r["planet"] is not None)
        if s > score:
            best, score = r, s
    return best


def _young(age, limit):
    return age is None or age < limit


def chart_conditions(rules, ctx):
    """The conditional sentences that hold for this chart: [{key, planet, house, text, status, source, active}].

    `active` is True/False for a daśā-linked sentence when the running daśā is known, else None."""
    sg, lagna, maha, bhukti = ctx["signs"], ctx["lagna"], ctx["maha"], ctx["bhukti"]
    house = lambda p: house_of(lagna, sg[p]) if p in sg else None
    placed = [p for p in PLANET_ORDER if p in sg]
    lord = lambda h: house_lord(rules, lagna, h)
    found = []                                                   # (key, planet, house, active)

    def add(key, planet, h, active=None):
        found.append((key, planet, h, active))

    def dasha(test):
        return None if maha is None else bool(test)

    sat = house("Saturn")
    if sat in (1, 2, 3, 5, 7, 10) and _young(ctx["age"], SATURN_MATURES_AGE):
        add("saturn_matures", "Saturn", sat)
    if sat == 1 and ctx["retro"].get("Saturn"):
        add("saturn_retro_1", "Saturn", 1)
    if sat == 10 and afflicted(rules, ctx, "Saturn") and _young(ctx["age"], SATURN_MATURES_AGE):
        add("saturn_afflicted_10_young", "Saturn", 10)
    if sat == 12 and house("Mars") == 12:
        add("saturn_mars_12", "Saturn", 12)
    for h, key in ((6, "saturn_afflicted_6"), (12, "saturn_afflicted_12")):
        if sat == h and afflicted(rules, ctx, "Saturn"):
            add(key, "Saturn", h)
    for h, key in ((8, "jupiter_md_8"), (11, "jupiter_md_11")):
        if house("Jupiter") == h:
            add(key, "Jupiter", h, dasha(maha == "Jupiter"))
    if house("Venus") == 9:
        add("venus_dasha_9", "Venus", 9, dasha("Venus" in (maha, bhukti)))
    if house("Rahu") == 9:
        add("rahu_md_9", "Rahu", 9, dasha(maha == "Rahu"))
    for p in placed:
        if house(p) == 12:
            add("twelfth_hidden_talent", p, 12, dasha(p in (maha, bhukti)))
    for p in placed:
        if house(p) in (3, 6, 10, 11):
            add("upachaya_30s", p, house(p))
    if house("Ketu") == 12 and _young(ctx["age"], KETU_PURPOSE_AGE):
        add("ketu_12_purpose", "Ketu", 12)
    ven = house("Venus")
    if ven in (2, 8, 11):
        add("venus_afflicted" if afflicted(rules, ctx, "Venus") else "venus_good", "Venus", ven)
    if ven == 5 and house("Mercury") == 5:
        add("venus_mercury_5", "Venus", 5)
    l7 = lord(7)
    if house(l7) == 12:
        add("seventh_lord_12", l7, 12)
    l12 = lord(12)
    if house("Mercury") == 2 and (sg.get("Rahu") == sg["Mercury"] or (l12 != "Mercury" and sg.get(l12) == sg["Mercury"])):
        add("mercury_foreign_language", "Mercury", 2)
    if house("Moon") == 10 and rules["reference"]["RASHI"][sg["Moon"]]["mode"] == "Dwisabhava":
        add("moon_dual_10", "Moon", 10)
    if ctx["gender"] == "Male" and ven is not None:
        add("venus_meets_wife", "Venus", ven)
    if ctx["gender"] == "Female" and house("Jupiter") is not None:
        add("jupiter_husband", "Jupiter", house("Jupiter"))
    l5, fifth = lord(5), house_sign(lagna, 5)
    if (is_male_sign(rules, fifth) and any(house(p) == 5 for p in MALE_PLANETS) and l5 in sg
            and is_male_sign(rules, sg[l5])):
        add("first_child_male", l5, 5)
    out = []
    for key, planet, h, active in sorted(found, key=lambda f: CONDITION_KEYS.index(f[0])):
        row = _condition_row(rules, key, planet, h)
        if row:
            out.append({"key": key, "planet": planet, "house": h, "text": row["text"], "status": row["status"],
                        "source": row["source"], "active": active})
    return out


# ---------------------------------------------------------------- Vimshottari daśā and role linking
_YEAR_DAYS = 365.25            # same civil-year length as buildDasha() in index.html
_NAK_SIZE = 360 / 27
_NAK_EPS = 1e-9                # a Moon exactly on a nakshatra's first point is in it (nakshatra.EPS; the page's nakshatraOf)


def vimshottari(rules, moon_lon, birth, now):
    """Port of buildDasha(): nine Mahādaśās with nine Bhuktis each, from the Moon's nakṣatra at birth.

    Like the page, a `now` outside the 120-year span falls back to the first Mahādaśā / Bhukti, with
    running = False so callers can say that no period is running."""
    ref = rules["reference"]
    order, years = ref["VORDER"], ref["VYEARS"]
    lon = moon_lon % 360
    idx = math.floor((lon + _NAK_EPS) / _NAK_SIZE)    # as the page's nakshatraOf: 23°20' Vrishabha is Mrigashira
    part = max(0.0, lon - idx * _NAK_SIZE)
    if idx >= 27:                                         # a hair below 360° is 0° Ashwini
        idx, part = 0, 0.0
    nak_lord = ref["NAKSHATRAS"][idx][1]
    frac = part / _NAK_SIZE
    add = lambda dt, y: dt + datetime.timedelta(days=y * _YEAR_DAYS)
    start = add(birth, -frac * years[nak_lord])            # virtual start of the Mahādaśā running at birth
    first = order.index(nak_lord)
    timeline = []
    for i in range(9):
        lord = order[(first + i) % 9]
        end = add(start, years[lord])
        x, bhuktis, li = start, [], order.index(lord)
        for j in range(9):
            sub = order[(li + j) % 9]
            be = add(x, years[lord] * years[sub] / 120)
            bhuktis.append({"lord": sub, "start": x, "end": be, "cur": x <= now < be})
            x = be
        timeline.append({"lord": lord, "years": years[lord], "start": start, "end": end,
                         "cur": start <= now < end, "bhuktis": bhuktis})
        start = end
    cur_maha = next((t for t in timeline if t["cur"]), timeline[0])
    cur_bhukti = next((b for b in cur_maha["bhuktis"] if b["cur"]), cur_maha["bhuktis"][0])
    return {"nak_index": idx + 1, "nak_lord": nak_lord, "birth": birth, "timeline": timeline,
            "cur_maha": cur_maha, "cur_bhukti": cur_bhukti, "running": any(t["cur"] for t in timeline),
            "span_start": timeline[0]["start"], "span_end": timeline[8]["end"]}


DASHA_LEVELS = ("Mahādaśā", "Bhukti", "Pratyantara", "Sookshma", "Prāṇa")


def sub_periods(rules, lord, start, years):
    """S29 pp.5, 11: the nine periods inside a period of `years` ruled by `lord`, in the daśā order from `lord`,
    each `years × its years / 120` long. The last one ends exactly where the parent ends."""
    ref = rules["reference"]
    order, ys = ref["VORDER"], ref["VYEARS"]
    add = lambda dt, y: dt + datetime.timedelta(days=y * _YEAR_DAYS)
    out, x, li = [], start, order.index(lord)
    for j in range(9):
        sub = order[(li + j) % 9]
        y = years * ys[sub] / 120
        end = add(start, years) if j == 8 else add(x, y)
        out.append({"lord": sub, "start": x, "end": end, "years": y})
        x = end
    return out


def dasha_tree(rules, dasha, depth=4):
    """Every period down to `depth` levels (1 Mahādaśā … 5 Prāṇa), in reading order: each Mahādaśā, then its first
    Bhukti, that Bhukti's Pratyantaras (each followed by its own periods), the next Bhukti, … The rows are
    {level, name, lord, path, start, end, years}; `path` is the lords from the Mahādaśā down. The Mahādaśās and
    Bhuktis are the timeline's, the deeper periods sub_periods(). Down to Sookshma by default (7,380 rows, as
    S23_DashaTree_Calc); Prāṇa for all 120 years adds 59,049."""
    ys, out = rules["reference"]["VYEARS"], []

    def walk(lord, start, end, years, level, path):
        out.append({"level": level, "name": DASHA_LEVELS[level], "lord": lord, "path": path,
                    "start": start, "end": end, "years": years})
        if level + 1 < depth:
            for k in sub_periods(rules, lord, start, years):
                walk(k["lord"], k["start"], k["end"], k["years"], level + 1, path + [k["lord"]])

    for t in dasha["timeline"]:
        out.append({"level": 0, "name": DASHA_LEVELS[0], "lord": t["lord"], "path": [t["lord"]],
                    "start": t["start"], "end": t["end"], "years": t["years"]})
        if depth > 1:
            for b in t["bhuktis"]:
                walk(b["lord"], b["start"], b["end"], t["years"] * ys[b["lord"]] / 120, 1, [t["lord"], b["lord"]])
    return out


def dasha_chain(rules, dasha, now):
    """The running Mahādaśā, Bhukti, Pratyantara, Sookshma and Prāṇa: [{level, lord, start, end}]; [] outside the span."""
    m = next((t for t in dasha["timeline"] if t["start"] <= now < t["end"]), None)
    if m is None:
        return []
    ys = rules["reference"]["VYEARS"]
    b = next((x for x in m["bhuktis"] if x["start"] <= now < x["end"]), m["bhuktis"][-1])
    chain = [{"level": DASHA_LEVELS[0], "lord": m["lord"], "start": m["start"], "end": m["end"]},
             {"level": DASHA_LEVELS[1], "lord": b["lord"], "start": b["start"], "end": b["end"]}]
    lord, start, years = b["lord"], b["start"], ys[m["lord"]] * ys[b["lord"]] / 120
    for level in DASHA_LEVELS[2:]:
        kids = sub_periods(rules, lord, start, years)
        k = next((k for k in kids if k["start"] <= now < k["end"]), kids[-1])
        chain.append({"level": level, "lord": k["lord"], "start": k["start"], "end": k["end"]})
        lord, start, years = k["lord"], k["start"], k["years"]
    return chain


def _applicable_roles(roles, as_maha):
    """Trishadaya is taught as an effect of the Mahādaśā, so a Bhukti lord does not carry it."""
    return [r for r in roles if as_maha or r != "Trishadaya lord"]


def _role_texts(rules, roles):
    return [rules["dasha_role_text"][r]["text"] for r in roles]


def running_roles(rules, dasha, roles):
    """The running Mahādaśā and Bhukti lords with their roles and the slides' wording for each role."""
    out = {}
    for key, period, as_maha in (("maha", dasha["cur_maha"], True), ("bhukti", dasha["cur_bhukti"], False)):
        mine = _applicable_roles(roles[period["lord"]], as_maha)
        out[key] = {"lord": period["lord"], "roles": mine, "text": _role_texts(rules, mine)}
    return out


def watch_periods(rules, dasha, roles, now, years=10):
    """Bhuktis within `years` of `now` whose Mahādaśā or Bhukti lord holds one of the six roles.

    kind is 'caution' when any caution role is present, 'favourable' when Trishadaya is the only one."""
    window_end = now + datetime.timedelta(days=years * _YEAR_DAYS)
    out = []
    for t in dasha["timeline"]:
        for b in t["bhuktis"]:
            if not (b["end"] > now and b["start"] < window_end):
                continue
            mine = set(_applicable_roles(roles[t["lord"]], True)) | set(_applicable_roles(roles[b["lord"]], False))
            ordered = [r for r in ROLE_ORDER if r in mine]
            if not ordered:
                continue
            kinds = {rules["dasha_role_text"][r]["kind"] for r in ordered}
            out.append({"start": b["start"], "end": b["end"], "maha": t["lord"], "bhukti": b["lord"],
                        "roles": ordered, "kind": "caution" if "caution" in kinds else "favourable"})
    return sorted(out, key=lambda w: w["start"])


# The troublesome daśās (request of 13 Dec 2026): counting the birth star as 1, as the page's Tārā Bala does, the 3rd,
# 5th and 7th stars are the tārās Vipat, Pratyak and Vadha; the native struggles in the daśās of their lords.
TARA_TROUBLE = (("Vipat", 3, "danger"), ("Pratyak", 5, "obstacles"), ("Vadha", 7, "destruction"))


def tara_lords(rules, nak_index):
    """The 3rd, 5th and 7th stars from the birth star `nak_index` (1–27, as vimshottari() gives it), each
    {count, tara, meaning, nakshatra, lord}. The stars' lords follow the daśā order, so they are always the lords of
    the 3rd, 5th and 7th Mahādaśās from birth."""
    naks = rules["reference"]["NAKSHATRAS"]
    out = []
    for tara, count, meaning in TARA_TROUBLE:
        name, lord = naks[(nak_index - 1 + count - 1) % 27]
        out.append({"count": count, "tara": tara, "meaning": meaning, "nakshatra": name, "lord": lord})
    return out


def tara_periods(rules, dasha, now, years=30):
    """The Bhuktis within `years` of `now` whose lord is one of tara_lords(), in date order, each
    {start, end, maha, bhukti, tara (the Bhukti lord's), both (its Mahādaśā lord is one too)}."""
    tara = {t["lord"]: t["tara"] for t in tara_lords(rules, dasha["nak_index"])}
    window_end = now + datetime.timedelta(days=years * _YEAR_DAYS)
    return [{"start": b["start"], "end": b["end"], "maha": t["lord"], "bhukti": b["lord"], "tara": tara[b["lord"]],
             "both": t["lord"] in tara}
            for t in dasha["timeline"] for b in t["bhuktis"]
            if b["lord"] in tara and b["end"] > now and b["start"] < window_end]


# ---------------------------------------------------------------- prediction layers
def aspect_name(planet, h):
    """The name of a planet's aspect on the house h counted forward. Rahu and Ketu count anti-clockwise
    (teacher: 2nd, 5th, 9th), which lands on forward houses 12, 9, 5 — as aspectOrd() on the page."""
    if planet in ("Rahu", "Ketu"):
        return f"{ordinal((13 - h) % 12 + 1)} (anti-clockwise)"
    return ordinal(h)


def ordinal(n):
    if 10 <= n % 100 <= 20:
        return f"{n}th"
    return f"{n}{ {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th') }"


def _clean(text):
    return text.strip().rstrip(".")


def _pair_row(rules, a, b):
    a, b = sorted((a, b), key=PLANET_ORDER.index)
    return next(x for x in rules["graha_pair"] if (x["a"], x["b"]) == (a, b))


def _dignity_texts(rules, d):
    eff = rules["dignity_effect"].get(d["label"])
    if not eff:
        return "", None
    return f"{d['label']}: {eff['text']}", eff["status"]


def bhava_nature_lines(rules, planet, house):
    """Session 26 lines for a planet of this nature in this house: the general line, the house's lines, then lines
    for this planet itself (R11). The Sun, a mild malefic, takes the malefic lines marked "(mild) " (R10); lines for any
    planet stay as written."""
    kind = nature_class(planet)
    rows = [r for r in rules["bhava_nature"] if r["nature"] in (kind, "any") and r["house"] in (None, house)
            and r["planet"] in (None, planet)]
    group = lambda r: 0 if r["house"] is None else 1 if r["planet"] is None else 2
    return [{"text": _mild(planet, r["nature"], r["text"]), "status": r["status"], "source": r["source"]}
            for r in sorted(rows, key=group)]


DEGREE_MALEFICS = ("Mars", "Saturn", "Rahu", "Ketu")     # S28 p.17 names these (not the Sun)


def degree_stage(rules, planet, deg, age=None):
    """S28 p.17: the planet's stage by its degree in the sign — {stage, lines, age_note}; None without a degree.
    Her malefic sentence is added for Mars, Saturn, Rahu and Ketu at 0-1° or 26-30°. Nothing else depends on it."""
    if deg is None:
        return None
    rows = [r for r in rules.get("degree_stages", []) if r["from"] <= deg < r["to"]
            and (r["applies"] == "any" or planet in DEGREE_MALEFICS)]
    rows.sort(key=lambda r: r["applies"] != "any")               # her stage lines first, then the malefic line
    if not rows:
        return None
    after = max((r["after_age"] for r in rows if r["after_age"] is not None), default=None)
    note = ""
    if after is not None and age is not None:
        a = int(age)
        note = f"Age {a}: past {after}, so it now gives its results." if age >= after else f"Age {a}: results from about {after}."
    stage = next((r["stage"] for r in rows if r["applies"] == "any"), rows[0]["stage"])
    return {"stage": stage, "lines": [r["text"] for r in rows], "age_note": note}


def twelfth_line(rules, house):
    """The 12th-house line (S23-2024 p.19, S24 p.13, S25 p.29), shown right after the dignity line."""
    if house != 12:
        return ""
    return next((r["text"] for r in rules["conditions"] if r["key"] == "twelfth_house"), "")


def planet_remedies(rules, planet, house):
    """Her remedies for this planet in this house (S23_Remedies), each {text, source}: the rows of its topic whose
    Houses include the house — the Mars rows 2, 7, 8, 12 (class of 22 Oct 2026), Mercury's and Jupiter's by house
    (class of 29 Oct). A row with no Houses is a general remedy, never on a card. The "Kuja" rows are not here: they
    show in the page's Kuja Doṣa section, which knows whether the doṣa is cancelled (user's ruling, 23 Oct 2026)."""
    return [{"text": r["text"], "source": r["source"]} for r in rules["remedies"]
            if r["topic"] == planet and house in r.get("houses", [])]


def graha_bhava(rules, lagna, signs, planet, deg, waxing, ctx=None):
    """Layer 1: the planet's cell text for its house, dignity line, digbala line and class readings.
    `ctx` (context()) gives the whole chart; without it only this planet's degree is known."""
    ctx = ctx or context(lagna, signs, {planet: deg} if deg is not None else {}, waxing)
    house = house_of(lagna, signs[planet])
    cell = next(x for x in rules["graha_in_bhava"] if x["planet"] == planet and x["house"] == house)
    dig = dignity(rules, planet, signs[planet], deg)
    dignity_line, dignity_status = _dignity_texts(rules, dig)
    reading = next(r for r in class_readings(rules, lagna, signs, ctx) if r["planet"] == planet)
    dg = digbala(rules, planet, house)
    row = rules["digbala"].get(planet)
    if dg == "strong":
        digbala_line = f"{planet} gains directional strength (digbala) in the {ordinal(house)} house."
    elif dg == "lost":
        digbala_line = (f"{planet} loses directional strength (digbala) in the {ordinal(house)} house, "
                        f"opposite its strongest house, the {ordinal(row['strong'])}.")
    else:
        digbala_line = ""
    return {"planet": planet, "house": house, "nature": nature(planet),
            "moon_strength": moon_strength(waxing) if planet == "Moon" else "",
            "status": cell["status"], "source": cell["source"], "points": cell["points"],
            "extra": cell["extra"], "dignity": dig, "dignity_line": dignity_line, "dignity_status": dignity_status,
            "twelfth_line": twelfth_line(rules, house), "nature_lines": bhava_nature_lines(rules, planet, house),
            "remedies": planet_remedies(rules, planet, house),
            "overall": strength_overall(rules, ctx, planet), "strength_points": strength_points(rules, ctx, planet),
            "digbala_line": digbala_line, "digbala_status": row["status"] if dg else None,
            "classes": reading["classes"], "class_texts": reading["texts"],
            "degree_stage": degree_stage(rules, planet, deg, ctx["age"]),
            "readings": [x["text"] for x in chart_readings(rules, ctx)
                         if (x["kind"] == "in" and planet in x["on"]) or (x["kind"] == "aspects planet" and planet in x["with"])]}


def _short_name(nm):
    return nm.split(" · ")[0].split(" (")[0]


PLACEMENT_CLASSES = ("Kendra", "Trikona", "Dusthana", "Badhaka")
# class of 19 Nov 2026: where the Lagna lord and the 3rd lord sit
LAGNA_LORD_RULE = ("Wherever the Lagna lord sits, that bhāva becomes important in the person's life: their focus and "
                   "attention go there.")
THIRD_LORD_RULE = "Wherever the 3rd lord sits, in that area of life the person puts in effort."
EIGHTH_LORD_RULE = "Wherever the 8th lord sits, that bhāva becomes the source of worry and tension."   # 28 Nov 2026


def placement(rules, lagna, lord_of, sits_in):
    """S27 p.6: the classes of the house the lord sits in, and the sentence for them. A lord in the 6th, 8th or 12th
    is 'a difficult placement'. The class of 19 Nov 2026 adds three rules: wherever the Lagna lord sits the person's
    focus goes, wherever the 3rd lord sits the person puts in effort, and a lord in the 8th makes its own bhāva the
    source of tension. The class of 28 Nov 2026 adds: wherever the 8th lord sits, that bhāva becomes the source of
    worry and tension."""
    if lord_of == sits_in:
        return [], "The lord sits in its own bhava, so the matters of this house are protected and strengthened."
    classes = [c for c in PLACEMENT_CLASSES if sits_in in class_houses(rules, c, lagna)]
    line = f"Placed in the {ordinal(sits_in)} house" + (f", a {' and '.join(classes)} bhava" if classes else "") + "."
    texts = [r["text"] for c in ("Kendra", "Trikona") if c in classes for r in rules["class_rules"]
             if r["class"] == c and r["applies"] == "any" and sits_in not in r["exclude_houses"]]
    if texts:
        line += " " + " ".join(texts)
    if sits_in in (6, 8, 12):
        line += " A difficult placement."
    if lord_of == 1:
        line += " " + LAGNA_LORD_RULE
    if lord_of == 3:
        line += " " + THIRD_LORD_RULE
    if lord_of == 8:
        line += " " + EIGHTH_LORD_RULE
    if sits_in == 8:
        line += f" The 8th is tension, problems and suffering: the matters of the {ordinal(lord_of)} house become the source of tension."
    return classes, line


def _dictum(rules, ctx, house):
    """S27 p.11: a lord aspecting its own house fortifies that house — unless the lord is debilitated (S28 p.13:
    the debilitated 10th lord aspects the 10th, yet the profession suffers; spec §6.2.1, S3)."""
    lord = house_lord(rules, ctx["lagna"], house)
    target = house_sign(ctx["lagna"], house)
    if lord in ctx["signs"] and dignity(rules, lord, ctx["signs"][lord], ctx["degs"].get(lord))["flag"] == "debilitated":
        return ""
    if lord in ctx["signs"] and any(t == target for _, t in aspect_signs(rules, lord, ctx["signs"][lord])):
        return f"The lord aspects its own house, so the {ordinal(house)} house is strong."
    return ""


def with_lord(rules, ctx, lord):
    """S27 p.16: planets conjoined with the lord, then planets aspecting it, each with the houses it rules and her
    Chart 3 sentences for a planet aspecting a lord of this planet's houses (S28 p.15)."""
    sg = ctx["signs"]
    mine = [x for x in chart_readings(rules, ctx)
            if x["kind"] == "aspects lord" and house_lord(rules, ctx["lagna"], x["house"]) == lord]
    out = [{"planet": p, "how": "with", "aspect": "", "rules": lords_houses(rules, ctx["lagna"], p), "meanings": [],
            "readings": []} for p in PLANET_ORDER if p != lord and p in sg and sg[p] == sg[lord]]
    out += [{"planet": a["by"], "how": "aspect", "aspect": aspect_name(a["by"], a["house_aspect"]),
             "rules": lords_houses(rules, ctx["lagna"], a["by"]),
             "meanings": _meanings(rules, a["by"], a["house_aspect"], house_of(ctx["lagna"], sg[a["by"]])),
             "readings": [x["text"] for x in mine if a["by"] in x["on"]]}
            for a in aspects_on(rules, ctx, sg[lord]) if a["by"] != lord]
    return out


def _blend(rules, lagna, x, y, sign):
    info = rules["reference"]["BHAVA_INFO"]
    a, b = info[str(x)], info[str(y)]
    return (f"The lord of the {ordinal(x)} house ({_short_name(a['nm'])}) is placed in the {ordinal(y)} house "
            f"({_short_name(b['nm'])}), in {rules['reference']['RASHI'][sign]['sanskrit']}. Blend their karakatwas — "
            f"{ordinal(x)} house: {_clean(a['sig'])}. {ordinal(y)} house: {_clean(b['sig'])}. "
            f"People: {a['rel']} with {b['rel']}. Body: {a['body']} with {b['body']}.")


def _exchange_blend(rules, x, y):
    info = rules["reference"]["BHAVA_INFO"]
    return (f"Parivartana: the lords of the {ordinal(x)} and {ordinal(y)} houses have exchanged signs. Blend the two "
            f"houses — {ordinal(x)} house: {_clean(info[str(x)]['sig'])}. {ordinal(y)} house: {_clean(info[str(y)]['sig'])}.")


def _taught_rows(rules, ctx, x, y, strength_word):
    """Her rows for the lord of x in y: the general row, then the strong and/or weak row chosen by its strength —
    each only if the dignity it states holds (LORD_IN_CLAIMS)."""
    rows = [r for r in rules["bhava_lord_in"] if (r["lord_of"], r["sits_in"]) == (x, y) and not r["exchange"]
            and claim_holds(rules, ctx, LORD_IN_CLAIMS.get((x, y, r["condition"], False)), x)]
    pick = {"strong": ("strong",), "weak": ("weak",), "mixed": ("strong", "weak"), "depends": ("strong", "weak")}[strength_word]
    return [r for r in rows if r["condition"] == ""] + [r for c in pick for r in rows if r["condition"] == c]


def bhava_bhava(rules, ctx):
    """Layer 2 (Sessions 23, 26, 27): for each house X, its lord in house Y and sign S — the teacher's text (with her
    strong/weak lines chosen by R3) or a blend of both houses, the sign line, the placement, the dictum and the planets
    with or aspecting the lord. A Parivartana pair gives one entry, under the smaller house."""
    lagna, sg = ctx["lagna"], ctx["signs"]
    lord_of = {h: house_lord(rules, lagna, h) for h in range(1, 13)}
    sits = {h: house_of(lagna, sg[lord_of[h]]) for h in range(1, 13) if lord_of[h] in sg}
    out = []
    for x in range(1, 13):
        if x not in sits:                                     # a partial chart: this lord's sign is not known
            continue
        lord, y = lord_of[x], sits[x]
        swap = (y if y != x and sits.get(y) == x and lord_of[y] != lord else None)
        if swap is not None and swap < x:
            continue                                          # shown with the smaller house of the pair
        strength_word = strength(rules, ctx, lord)
        if swap is not None:
            # a Parivartana row is found by its two houses (either order, any Condition), and so is its rule
            row = next((r for r in rules["bhava_lord_in"] if r["exchange"] and {r["lord_of"], r["sits_in"]} == {x, y}
                        and claim_holds(rules, ctx, LORD_IN_CLAIMS.get((min(x, y), max(x, y), "", True)), min(x, y))), None)
            # her Parivartana text first (if any), then her readings for either direction (each lord judged by its
            # strength) — on her Chart 3 both the 8↔12 line and her 8→12 line show (spec §9.1)
            chosen = ([row] if row else []) + _taught_rows(rules, ctx, x, y, strength_word) \
                + _taught_rows(rules, ctx, y, x, strength(rules, ctx, lord_of[y]))
            if chosen:
                text, status, source = "\n\n".join(r["text"] for r in chosen), chosen[0]["status"], chosen[0]["source"]
            else:
                text, status, source = _exchange_blend(rules, x, y), "blend", ""
            dictum = " ".join(d for d in (_dictum(rules, ctx, x), _dictum(rules, ctx, y)) if d)
        else:
            chosen = _taught_rows(rules, ctx, x, y, strength_word)
            if chosen:
                text, status, source = "\n\n".join(r["text"] for r in chosen), chosen[0]["status"], chosen[0]["source"]
            else:
                text, status, source = _blend(rules, lagna, x, y, sg[lord]), "blend", ""
            dictum = _dictum(rules, ctx, x)
        classes, line = placement(rules, lagna, x, y)
        house_aspects = [dict(house=h, **a) for h in ((x, swap) if swap else (x,)) for a in _aspect_items(rules, ctx, h)]
        out.append({"lord_of": x, "lord": lord, "sits_in": y, "sign": sg[lord], "text": text, "status": status,
                    "source": source, "sign_line": sign_line(rules, sg[lord]), "placement": classes, "placement_line": line,
                    "strength": strength_word, "dictum": dictum, "with_lord": with_lord(rules, ctx, lord), "exchange": swap,
                    "house_aspects": house_aspects})
    return out


# ---------------------------------------------------------------- Life areas (S27 pp.5-16)
def _karakas(rules, ctx, row):
    """The area's karakas; for a row with a female karaka (Marriage) the form's gender chooses (R4)."""
    sg, female = ctx["signs"], row["karaka_female"]
    planets, note = list(row["karakas"]), ""
    if female:
        if ctx["gender"] == "Female":
            planets = [female]
            r = _condition_row(rules, "jupiter_husband", "Jupiter", None)
            note = r["text"] if r else ""
        elif ctx["gender"] == "Male":
            v = planets[0]
            r = _condition_row(rules, "venus_meets_wife", v, house_of(ctx["lagna"], sg[v])) if v in sg else None
            note = r["text"] if r else ""
        else:
            note = f"For a woman's chart the husband's karaka is {female}."
    out = []
    for k in planets:
        if k not in sg:
            continue
        out.append({"planet": k, "house": house_of(ctx["lagna"], sg[k]), "sign": sg[k],
                    "rashi": rules["reference"]["RASHI"][sg[k]]["sanskrit"],
                    "dignity": dignity(rules, k, sg[k], ctx["degs"].get(k))["label"], "combust": combust(rules, ctx, k),
                    "retro": bool(ctx["retro"].get(k)), "strength": strength(rules, ctx, k),
                    "overall": strength_overall(rules, ctx, k)["word"], "note": note,
                    "malefic_aspects": [a["by"] for a in aspects_on(rules, ctx, sg[k])
                                        if a["by"] in STRENGTH_MALEFICS and a["by"] != k]})
    return out


def _aspects(rules, ctx, planet_a, planet_b):
    """Aspect names of planet_a's aspects that fall on planet_b's sign."""
    sg = ctx["signs"]
    return [aspect_name(planet_a, h) for h, t in aspect_signs(rules, planet_a, sg[planet_a]) if t == sg[planet_b]]


def pac_links(rules, ctx, a, b):
    """S27 pp.17-20: Position, Aspect, Conjunction links between houses a and b through their lords."""
    lagna, sg = ctx["lagna"], ctx["signs"]
    la, lb = house_lord(rules, lagna, a), house_lord(rules, lagna, b)
    A, B = ordinal(a), ordinal(b)
    at = lambda p: house_of(lagna, sg[p]) if p in sg else None
    hits = lambda p, h: p in sg and any(t == house_sign(lagna, h) for _, t in aspect_signs(rules, p, sg[p]))
    out = []
    if at(la) == b:
        out.append(f"{A} lord in the {B}")
    if at(lb) == a:
        out.append(f"{B} lord in the {A}")
    if at(la) == b and at(lb) == a and la != lb:
        out.append(f"Exchange between the {A} and {B} lords")
    if la != lb and la in sg and lb in sg and sg[la] == sg[lb]:
        out.append(f"The {A} and {B} lords are together")
    if hits(la, b):
        out.append(f"The {A} lord aspects the {B} house")
    if hits(lb, a):
        out.append(f"The {B} lord aspects the {A} house")
    if la != lb and la in sg and lb in sg:
        if _aspects(rules, ctx, la, lb):
            out.append(f"The {A} lord aspects the {B} lord")
        if _aspects(rules, ctx, lb, la):
            out.append(f"The {B} lord aspects the {A} lord")
    return out


def planet_link(rules, ctx, p, q):
    """A conjunction or mutual aspect between two planets (S27 p.13: 'Mer and Ketu Combo')."""
    sg = ctx["signs"]
    if p not in sg or q not in sg:
        return []
    out = []
    if sg[p] == sg[q]:
        out.append(f"{p} and {q} are together in the {ordinal(house_of(ctx['lagna'], sg[p]))}")
    for x, y in ((p, q), (q, p)):
        out += [f"{x} aspects {y} ({name} aspect)" for name in _aspects(rules, ctx, x, y)]
    return out


def _bhava_step(rules, ctx, h, layer2):
    lagna, sg = ctx["lagna"], ctx["signs"]
    sign = house_sign(lagna, h)
    occ = []
    for p in occupants(lagna, sg)[h]:
        g = graha_bhava(rules, lagna, sg, p, ctx["degs"].get(p), ctx["waxing"], ctx=ctx)
        occ.append({"planet": p, "nature": nature(p), "text": "\n\n".join(g["points"]), "status": g["status"],
                    "nature_lines": [x["text"] for x in g["nature_lines"]],
                    "debilitated": g["dignity"]["flag"] == "debilitated"})
    aspecting = _aspect_items(rules, ctx, h)
    lord_p, lord, company = house_lord(rules, lagna, h), None, []
    if lord_p in sg:
        y = house_of(lagna, sg[lord_p])
        entry = next(e for e in layer2 if e["lord_of"] == h or e["exchange"] == h)
        lord = {"planet": lord_p, "house": y, "sign": sg[lord_p], "rashi": rules["reference"]["RASHI"][sg[lord_p]]["sanskrit"],
                "placement_line": placement(rules, lagna, h, y)[1],
                "dignity": dignity(rules, lord_p, sg[lord_p], ctx["degs"].get(lord_p))["label"],
                "strength": strength(rules, ctx, lord_p), "overall": strength_overall(rules, ctx, lord_p)["word"],
                "text": entry["text"], "status": entry["status"], "dictum": _dictum(rules, ctx, h)}
        company = with_lord(rules, ctx, lord_p)
    return {"house": h, "sign": sign, "rashi": rules["reference"]["RASHI"][sign]["sanskrit"],
            "sign_line": sign_line(rules, sign), "occupants": occ, "aspecting": aspecting, "lord": lord,
            "with_lord": company}


def _summary(bhavas, karakas, pac, link):
    """Step 7: what supports the area and what puts it under pressure — two lists, no score."""
    good, bad = [], []
    benefic = lambda p: nature_class(p) == "benefic"
    for b in bhavas:
        H = ordinal(b["house"])
        for o in b["occupants"]:
            if benefic(o["planet"]) and o["debilitated"]:      # S28 p.6: "though it is a benefic it is weak and debilitated"
                bad.append(f"{o['planet']} (benefic, debilitated) in the {H}")
            else:
                (good if benefic(o["planet"]) else bad).append(f"{o['planet']} ({nature(o['planet'])}) in the {H}")
        for a in b["aspecting"]:
            if b["house"] == 11:                                # S28 p.14: aspects on the 11th bring gains from the houses ruled
                good.append(" ".join(x for x in (f"{a['by']} aspects the 11th", ruled_phrase(a["rules"])) if x))
            else:
                (good if benefic(a["by"]) else bad).append(f"{a['by']} ({nature(a['by'])}) aspects the {H}")
        lord = b["lord"]
        if lord:
            L = lord["planet"]
            # request of 24 Nov 2026: judged by the overall verdict (class of 29 Oct), as the planet's facts show it;
            # Session 29's word (strength) still chooses the lord-in text
            if lord["overall"] == "strong":
                good.append(f"The {H} lord {L} is strong overall")
            elif lord["overall"] == "weak":
                bad.append(f"The {H} lord {L} is weak overall")
            if lord["dictum"]:
                good.append(f"The {H} lord {L} aspects its own house")
            if lord["house"] in (6, 8, 12):
                bad.append(f"The {H} lord {L} is in the {ordinal(lord['house'])}, a difficult placement")
            for w in b["with_lord"]:
                what = "is with" if w["how"] == "with" else "aspects"
                (good if benefic(w["planet"]) else bad).append(f"{w['planet']} ({nature(w['planet'])}) {what} the {H} lord")
    for k in karakas:
        if k["house"] in (6, 8, 12):                            # S28 p.10: the karaka in the 6th, the house of quarrels
            bad.append(f"Karaka {k['planet']} is in the {ordinal(k['house'])}")
        bad += [f"Karaka {k['planet']} is aspected by {m}" for m in k["malefic_aspects"]]
        if k["overall"] == "strong" and k["house"] not in (6, 8, 12):     # §6.2.3: otherwise a strong karaka supports
            good.append(f"Karaka {k['planet']} is strong overall")
        elif k["overall"] == "weak":
            bad.append(f"Karaka {k['planet']} is weak overall")
    good += [f"PAC link: {x}" for x in pac or []] + list(link or [])
    return good, bad


def life_area(rules, ctx, no):
    """Session 27's 7-step method for one Ready Reckoner area: the house(s), occupants, aspects, the lord, its company,
    the karaka(s), and what supports or presses on it. Love marriage adds the PAC link between the 5th and 7th and the
    Mercury-Ketu combination."""
    row = next(r for r in rules["life_areas"] if r["no"] == no)
    layer2 = bhava_bhava(rules, ctx)
    bhavas = [_bhava_step(rules, ctx, h, layer2) for h in row["houses"]]
    karakas = _karakas(rules, ctx, row)
    pac = link = None
    if row["link"] == "PAC" and len(row["houses"]) == 2:
        pac = pac_links(rules, ctx, *row["houses"])
        link = planet_link(rules, ctx, *row["karakas"][:2]) if len(row["karakas"]) >= 2 else []
    supports, pressure = _summary(bhavas, karakas, pac, link)
    return {"no": no, "area": row["area"], "houses": list(row["houses"]), "link": row["link"], "source": row["source"],
            "bhavas": bhavas, "karakas": karakas, "pac": pac, "planet_link": link, "supports": supports, "pressure": pressure,
            "love_check": love_check(rules, ctx, row) if pac is not None else None}


# The love-marriage check (request of 3 Dec 2026): her conditions, each met or not, and her related lines that hold
LOVE_WORDS = ("love affair", "love marriage", "love life", "falls in love")      # a Venus line that speaks of love
CASTE_WORDS = ("caste", "culture", "region", "country")                         # a node's 7th-house line on the spouse
LOVE_LINES = 8                                                                   # lines read from an Extra cell
VENUS_7TH_SOURCE, LAGNA_LORD_SOURCE, DASHA_TIP_SOURCE = "Class 4 Nov 2026", "Class 19 Nov 2026", "Class 12 Nov 2026"
DASHA_TIP = "Her tip: a planet's effect is stronger in its daśā."


def _extra_lines(rules, planet, house, words):
    """The lines of her Extra points for `planet` in `house` that contain one of `words` (any case), with the row's
    source. Spaces are tidied as Excel's TRIM does, and only the first LOVE_LINES lines are read, as on the sheet."""
    row = next((g for g in rules["graha_in_bhava"] if (g["planet"], g["house"]) == (planet, house)), None)
    if row is None:
        return [], ""
    lines = [" ".join(w for w in x.split(" ") if w) for x in row.get("extra", [])[:LOVE_LINES]]
    return [x for x in lines if any(w in x.lower() for w in words)], row["source"]


def love_check(rules, ctx, row):
    """Love marriage (S27 p.13): her three conditions — the two houses linked (PAC), the two karakas combined, Venus in
    the 7th (class of 4 Nov 2026) — each with whether it holds and what the chart shows; her related lines that hold
    (Venus's line on love, a node's line on a spouse from another caste or culture, Rahu on the 7th or its lord, the
    Lagna lord in the 5th, a running daśā that joins the two houses); and a one-line verdict."""
    lagna, sg = ctx["lagna"], ctx["signs"]
    a, b = row["houses"]
    A, B = ordinal(a), ordinal(b)
    at = lambda p: house_of(lagna, sg[p]) if p in sg else None
    la, lb = house_lord(rules, lagna, a), house_lord(rules, lagna, b)
    pac = pac_links(rules, ctx, a, b)
    if pac:
        d1 = "; ".join(pac)
    elif la in sg and lb in sg:
        d1 = (f"The {A} lord {la} sits in the {ordinal(at(la))} and the {B} lord {lb} in the {ordinal(at(lb))}; "
              "no position, aspect or conjunction links them.")
    else:
        d1 = "The lords' signs are not known."
    p, q = (list(row["karakas"]) + ["", ""])[:2]
    link = planet_link(rules, ctx, p, q) if p and q else []
    if link:
        d2 = "; ".join(link)
    elif p in sg and q in sg:
        d2 = f"{p} sits in the {ordinal(at(p))} and {q} in the {ordinal(at(q))}; neither is with or aspects the other."
    else:
        d2 = f"{p}'s or {q}'s sign is not known."
    hv = at("Venus")
    d3 = f"Venus sits in the {ordinal(hv)}." if hv else "Venus's sign is not known."
    conditions = [dict(name=f"The {A} and the {B} linked (PAC)", met=bool(pac), detail=d1, source=row["source"]),
                  dict(name=f"{p} and {q} combined", met=bool(link), detail=d2, source=row["source"]),
                  dict(name=f"Venus in the {B}", met=hv == b, detail=d3, source=VENUS_7TH_SOURCE)]
    related = []
    if hv and hv != b:
        lines, src = _extra_lines(rules, "Venus", hv, LOVE_WORDS)
        related += [dict(text=f"Venus in the {ordinal(hv)}: {x}", source=src) for x in lines]
    for n in ("Rahu", "Ketu"):
        if at(n) == b:
            lines, src = _extra_lines(rules, n, b, CASTE_WORDS)
            related += [dict(text=f"{n} in the {B}: {x}", source=src) for x in lines]
    if "Rahu" in sg and at("Rahu") != b:
        hows = [f"aspects the {B}"] if _aspects_sign(rules, sg, "Rahu", house_sign(lagna, b)) else []
        if lb in sg and lb != "Rahu":
            if sg[lb] == sg["Rahu"]:
                hows.append(f"is with the {B} lord")
            elif _aspects_sign(rules, sg, "Rahu", sg[lb]):
                hows.append(f"aspects the {B} lord")
        m = next((x for x in rules["aspect_meaning"] if (x["planet"], x["aspect"], x["from_house"]) == ("Rahu", None, None)), None)
        if hows and m:
            related.append(dict(text=f"Rahu {' and '.join(hows)}. " + m["text"].replace("In class: ", ""), source=m["source"]))
    l1 = house_lord(rules, lagna, 1)
    if at(l1) == a:
        related.append(dict(text=f"The Lagna lord {l1} sits in the {A}, the house of love and romance: {LAGNA_LORD_RULE}",
                            source=LAGNA_LORD_SOURCE))
    maha, bhukti = ctx.get("maha"), ctx.get("bhukti")
    if maha and bhukti:
        tied = lambda x, h: at(x) == h or house_lord(rules, lagna, h) == x
        why = lambda x: [w for h in (a, b) for w, ok in ((f"in the {ordinal(h)}", at(x) == h),
                                                        (f"lord of the {ordinal(h)}", house_lord(rules, lagna, h) == x)) if ok]
        fmt = lambda x: x + (f" ({', '.join(why(x))})" if why(x) else "")
        if any(tied(x, a) and tied(y, b) for x, y in ((maha, bhukti), (bhukti, maha), (maha, maha), (bhukti, bhukti))):
            related.append(dict(text=f"The running daśā joins the {A} and the {B}: {fmt(maha)} – {fmt(bhukti)}. {DASHA_TIP}",
                                source=DASHA_TIP_SOURCE))
    if pac:
        verdict = f"Indicated by her main rule: the {A} and the {B} are linked."
    elif any(c["met"] for c in conditions[1:]):
        verdict = (f"Her main rule (the {A} and the {B} linked) does not hold; "
                   + "; ".join(c["name"] for c in conditions[1:] if c["met"]) + ".")
    else:
        verdict = "Her conditions for a love marriage do not hold."
    return {"conditions": conditions, "related": related, "verdict": verdict}


def life_areas(rules, ctx):
    return [life_area(rules, ctx, r["no"]) for r in rules["life_areas"]]


# ---------------------------------------------------------------- the Prediction read bhāva by bhāva (spec 2026-10-13)
DIGBALA_NODE_TEXT = "none — a node has no directional strength"


def first_sentence(text):
    """A class's meaning: its Nature up to and including the first ". ", or the whole text."""
    i = text.find(". ")
    return text if i < 0 else text[:i + 1]


def planet_facts(rules, ctx, planet):
    """The facts box of a planet: its house and that house's classes, roles, dignity, digbala and strength."""
    lagna, sg = ctx["lagna"], ctx["signs"]
    if planet not in sg:
        return None
    deg = ctx["degs"].get(planet)
    house = house_of(lagna, sg[planet])
    g = graha_bhava(rules, lagna, sg, planet, deg, ctx["waxing"], ctx=ctx)
    eff = rules["dignity_effect"].get(g["dignity"]["label"])
    row = rules["digbala"].get(planet)
    dg = digbala(rules, planet, house)
    if not row:
        text = DIGBALA_NODE_TEXT
    elif dg:
        text = g["digbala_line"]
    else:
        text = f"neither — strongest in the {ordinal(row['strong'])}, weakest in the {ordinal(row['lost'])}"
    return {"planet": planet, "sign": sg[planet], "rashi": rules["reference"]["RASHI"][sg[planet]]["sanskrit"], "deg": deg,
            "house": house, "retro": bool(ctx["retro"].get(planet)), "nature": nature(planet),
            "classes": house_class_matrix(rules, lagna)[house - 1]["classes"],
            "roles": planet_roles(rules, lagna, sg).get(planet, []), "dignity": g["dignity"],
            "dignity_effect": eff["text"] if eff else "", "dignity_status": g["dignity_status"],
            "digbala": (dg or "") if row else None, "digbala_text": text, "digbala_status": g["digbala_status"],
            "strength": strength_detail(rules, ctx, planet), "overall": g["overall"], "class_texts": g["class_texts"]}


def bhava_reading(rules, ctx, house, layer2=None):
    """One house with everything that bears on it, as Session 28 reads a chart: its classes, the four layers, its
    karaka(s), what supports it and what presses on it, and the life areas that read it."""
    lagna, sg = ctx["lagna"], ctx["signs"]
    layer2 = bhava_bhava(rules, ctx) if layer2 is None else layer2
    ref = rules["reference"]
    info = ref["BHAVA_INFO"][str(house)]
    sign = house_sign(lagna, house)
    names = house_class_matrix(rules, lagna)[house - 1]["classes"]
    bad = badhaka(rules, lagna, sg)
    by_name = {c["name"]: c for c in rules["classes"]}
    classes = []
    for n in names:
        c = by_name[n]
        note = ""
        if n == "Badhaka":
            note = (f"For a {MODE_WORD[bad['mode']]} ({bad['mode']}) Lagna the {ordinal(house)} is the Badhaka sthāna; "
                    f"its lord {bad['lord']} is the Badhakādhipati.")
        classes.append({"name": n, "other_names": c["other_names"], "meaning": first_sentence(c["nature"]), "note": note})
    gr = {x["planet"]: x for x in graha_rashi(rules, lagna, sg, ctx["degs"])}
    conds = chart_conditions(rules, ctx)
    occ = []
    for p in occupants(lagna, sg)[house]:
        g = graha_bhava(rules, lagna, sg, p, ctx["degs"].get(p), ctx["waxing"], ctx=ctx)
        x = gr[p]
        occ.append({"planet": p, "nature": nature(p), "facts": planet_facts(rules, ctx, p),
                          "text": "\n\n".join(g["points"]), "status": g["status"], "source": g["source"], "extra": g["extra"],
                          "moon_strength": g["moon_strength"], "nature_lines": g["nature_lines"],
                          "twelfth_line": g["twelfth_line"], "degree_stage": g["degree_stage"],
                          "conditions": [c for c in conds if c["planet"] == p], "readings": g["readings"],
                          "remedies": g["remedies"], "strength_points": g["strength_points"],
                          "graha_rashi": {k: x[k] for k in ("text", "status", "tatwa", "direction", "varna", "mode")},
                          "dignity_line": g["dignity_line"], "dignity_status": g["dignity_status"]})
    lord_p, lord, company = house_lord(rules, lagna, house), None, []
    if lord_p in sg:
        y = house_of(lagna, sg[lord_p])
        entry = next(e for e in layer2 if e["lord_of"] == house or e["exchange"] == house)
        other = (entry["lord_of"] if entry["exchange"] == house else entry["exchange"]) if entry["exchange"] else None
        lord = {"planet": lord_p, "facts": planet_facts(rules, ctx, lord_p), "house": y, "sign": sg[lord_p],
                "rashi": ref["RASHI"][sg[lord_p]]["sanskrit"], "exchange": other,
                "placement_line": placement(rules, lagna, house, y)[1], "text": entry["text"], "status": entry["status"],
                "source": entry["source"], "dictum": _dictum(rules, ctx, house)}
        company = with_lord(rules, ctx, lord_p)
    gg = graha_graha(rules, lagna, sg, ctx["degs"])
    karakas = _karakas(rules, ctx, {"karakas": list(info["karaka"]), "karaka_female": ""})
    supports, pressure = _summary([_bhava_step(rules, ctx, house, layer2)], karakas, None, None)
    return {"house": house, "sign": sign, "rashi": ref["RASHI"][sign]["sanskrit"], "name": _short_name(info["nm"]),
            "full_name": info["nm"], "significations": _clean(info["sig"]), "people": info["rel"], "body": info["body"],
            "classes": classes, "sign_line": sign_line(rules, sign), "supports": supports, "pressure": pressure,
            "occupants": occ, "aspecting": _aspect_items(rules, ctx, house), "lord": lord,
            "conjunctions": [c for c in gg["conjunctions"] if c["house"] == house],
            "planet_aspects": [a for a in gg["aspects"] if a["house"] == house], "lord_company": company,
            "karakas": [dict(k, facts=planet_facts(rules, ctx, k["planet"])) for k in karakas],
            "life_areas": [{"no": r["no"], "area": r["area"]} for r in rules["life_areas"] if house in r["houses"]]}


def graha_rashi(rules, lagna, signs, degs):
    """Layer 3: each planet in its rāśi — tatwa, direction, varna, mode — with the dignity strength line."""
    out = []
    for p in PLANET_ORDER:
        if p not in signs:
            continue
        r = rules["reference"]["RASHI"][signs[p]]
        dig = dignity(rules, p, signs[p], degs.get(p))
        strength_line, _ = _dignity_texts(rules, dig)
        taught = next((x for x in rules["graha_rashi"] if (x["planet"], x["rashi"]) == (p, signs[p] + 1)), None)
        if taught:
            text, status = taught["text"], taught["status"]
        else:
            text = (f"{p} in {r['sanskrit']} ({r['english']}): {r['tatwa']} tatwa, {r['direction']} direction, "
                    f"{r['varna']} varna, {r['mode']} rāśi. The rāśi's traits: {', '.join(r['traits'])}. {strength_line}")
            status = "blend"
        out.append({"planet": p, "sign": signs[p], "rashi": r["sanskrit"], "english": r["english"],
                    "house": house_of(lagna, signs[p]), "tatwa": r["tatwa"], "direction": r["direction"],
                    "varna": r["varna"], "mode": r["mode"], "dignity": dig["label"], "strength_line": strength_line,
                    "text": text, "status": status})
    return out


def graha_graha(rules, lagna, signs, degs=None):
    """Layer 4: conjunctions (same rāśi) and special aspects between planets.

    `degs` (planet -> degree in its sign) is optional; without it the combustion flag of a Sun conjunction is None."""
    ref = rules["reference"]
    combustible = set(ref["COMBUST_PLANETS"])
    placed = [p for p in PLANET_ORDER if p in signs]
    conjunctions = []
    for i, a in enumerate(placed):
        for b in placed[i + 1:]:
            if signs[a] != signs[b]:
                continue
            row = _pair_row(rules, a, b)
            combust, note = False, ""
            if a == "Sun" and b in combustible:
                if degs and degs.get(a) is not None and degs.get(b) is not None:
                    combust = abs(degs[a] - degs[b]) <= ref["COMBUST_ORB"]
                    if combust:
                        effect = ref["PLANET_PROFILE"][b]["Combustion Effect"]
                        note = f"{b} is within {ref['COMBUST_ORB']}° of the Sun (combust): {effect}."
                else:
                    combust = None
            conjunctions.append({"a": a, "b": b, "house": house_of(lagna, signs[a]), "text": row["conjunction"],
                                 "status": row["status"], "combust": combust, "combust_note": note,
                                 "relation": row.get("relation", "")})
    aspects = []
    for p in placed:
        for h in ref["SPECIAL_ASPECTS"][p]:
            target = (signs[p] + h - 1) % 12
            for q in placed:
                if q == p or signs[q] != target:
                    continue
                row = _pair_row(rules, p, q)
                k = ref["KARAKATWAS"]
                text = (f"{p}'s {aspect_name(p, h)} aspect falls on {q}: {p}'s qualities ({k[p]['qualities']}) colour what "
                        f"{q} signifies ({k[q]['signifies']}).")
                if row["aspect"].strip():
                    text += " " + row["aspect"]
                aspects.append({"by": p, "to": q, "house_aspect": h, "house": house_of(lagna, signs[q]),
                                "text": text, "status": row["status"] if row["aspect"].strip() else "blend",
                                "jupiter_flag": p == "Jupiter",
                                "meanings": _meanings(rules, p, h, house_of(lagna, signs[p]))})
    return {"conjunctions": conjunctions, "aspects": aspects}


def five_step(rules, lagna, signs, house):
    """The slide-25 checklist for one bhava: the bhava, its lord's position, occupants, aspects onto it, karakas."""
    info = rules["reference"]["BHAVA_INFO"][str(house)]
    sign = house_sign(lagna, house)
    lord = house_lord(rules, lagna, house)
    aspecting = [{"by": p, "house_aspect": h, "aspect": aspect_name(p, h),
                  "meanings": _meanings(rules, p, h, house_of(lagna, signs[p]))} for p in PLANET_ORDER if p in signs
                 for h in rules["reference"]["SPECIAL_ASPECTS"][p] if (signs[p] + h - 1) % 12 == sign]
    return {"house": house, "name": info["nm"], "significations": info["sig"], "sign": sign, "lord": lord,
            "lord_house": house_of(lagna, signs[lord]) if lord in signs else None,
            "occupants": occupants(lagna, signs)[house], "aspecting": aspecting,
            "karakas": [{"planet": k, "house": house_of(lagna, signs[k])} for k in info["karaka"] if k in signs]}


# ---------------------------------------------------------------- yogas (her 2024 decks: S29 pp.16-49, S30 pp.2-57)
# The yogas the engines detect, in her order (S23_Yogas holds her name, definition and results for each key). Her class
# of 17 Dec 2026 (Session 31) adds the combined Viparīta Rāja entry, before her three, and the Yoga Kāraka, last.
YOGA_KEYS = ("gaja_kesari", "budha_aditya", "chandra_mangala", "guru_chandala", "maha_bhagya", "shubha_kartari",
             "papa_kartari", "amala", "pancha_mahapurusha", "ruchaka", "bhadra", "hamsa", "malavya", "sasa", "raja",
             "viparita_raja", "harsha", "sarala", "vimala", "simhasana", "vasumati", "chandradhi", "lakshmi",
             "dharma_karmadhipati", "saraswati", "kemadruma", "sakata", "guru_mangala", "deha_kashta", "deha_pushti",
             "neecha_bhanga", "akhanda_samrajya", "vesi", "vasi", "ubhayachari", "sunafa", "anafa", "durudhara",
             "yoga_karaka")
YOGA_ABOUT_KEY = "about"            # an S23_Yogas row with her lines on yogas in general
# Pañca Mahāpuruṣa (S29 pp.38-49): (key, planet, name) of her five; the combined entry is formed by any of them
PANCHA_MAHAPURUSHA = (("ruchaka", "Mars", "Ruchaka Yoga"), ("bhadra", "Mercury", "Bhadra Yoga"),
                      ("hamsa", "Jupiter", "Hamsa Yoga"), ("malavya", "Venus", "Mālavya Yoga"),
                      ("sasa", "Saturn", "Śaśa Yoga"))
KENDRA_HOUSES, TRIKONA_HOUSES, DUSTHANA_HOUSES = (1, 4, 7, 10), (1, 5, 9), (6, 8, 12)
OWN_OR_EXALTED = ("Deep Exalted", "Exalted", "Own (Moolatrikona)", "Own House")
YOGA_DIGNITY_WORD = {"Deep Exalted": "deep exaltation", "Exalted": "exaltation", "Own (Moolatrikona)": "Mūlatrikoṇa",
                     "Own House": "own sign", "Friend's House": "a friend's sign"}
SEVEN_GRAHAS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")
FLANK_GRAHAS = ("Mars", "Mercury", "Jupiter", "Venus", "Saturn")      # Veśi … Durudharā: not the Sun, Moon or nodes


def _nm(p):
    """A planet as a sentence names it: the Sun, the Moon, Mars …"""
    return f"the {p}" if p in ("Sun", "Moon") else p


def _cap(text):
    return text[:1].upper() + text[1:]


def _and(names):
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def _sorted_planets(planets):
    return [p for p in PLANET_ORDER if p in set(planets)]


YOGA_WITH_MALEFICS = ("Sun", "Mars", "Saturn", "Ketu")   # with a yoga's planet they reduce it (class of 10 Dec 2026)
YOGA_DEITY = {"Mars": "Lord Subrahmaṇya", "Saturn": "Lord Śiva", "Rahu": "Goddess Durgā"}    # class of 10 Dec 2026
YOGA_WEAK_MOON = "The Moon is weak: make it strong — meditate, or chant Om Namaḥ Śivāya."
# class of 17 Dec 2026 (Session 31)
VIPARITA = (("harsha", 6, (8, 12), "Harṣa Yoga"), ("sarala", 8, (6, 12), "Sarala Yoga"),
            ("vimala", 12, (6, 8), "Vimala Yoga"))             # the 6th, 8th or 12th lord in another duṣthāna (S30 pp.6-13)
YOGA_KARAKA_KENDRAS, YOGA_KARAKA_TRIKONAS = (4, 7, 10), (5, 9)  # the 1st does not count: only six Lagnas have one
YOGA_KEMADRUMA_REMEDY = ("Kemadruma is not cancelled: make the Moon strong — do Abhiṣeka to Lord Śiva, or chant "
                         "Om Namaḥ Śivāya.")
SAKATA_USE = {6: "learning medicine or the law", 8: "research", 12: "spiritual studies or psychology"}   # S30 p.36, class of 17 Dec 2026
NODES = ("Rahu", "Ketu")
VASI_BARRED = ("Moon", "Rahu", "Ketu")     # ruling of 19 Dec 2026: any of them in the 12th from the Sun — no Vāsi


def yogas(rules, ctx):
    """Her yogas of 2024 (S29 pp.18-49, S30 pp.2-57) in a chart, one result per key of YOGA_KEYS, in that order:
    {key, formed, how, planets, strength, active, cancel}. `how` names the planets and houses that form it (a line
    for each house, pair or planet where it forms more than once); `planets` are the planets that form it; strength
    (S29 p.17) is strong when each of them is strong (Session 29's word), weak when each is weak, else mixed — a
    malefic's aspect that is part of the yoga (a planet of the yoga aspecting another, as in her Chandra Maṅgala
    example, S29 p.27) does not count against it, except in the combined Pañca Mahāpuruṣa entry, whose five are
    each their own yoga; active (S29 p.17: a yoga gives its results in the daśā of its planets) when the running
    Mahādaśā or Bhukti lord is one of them; `cancel` lists what cancels Kemadruma Yoga (S30 p.33). A planet that is
    not in the chart forms nothing.
    Her class of 10 Dec 2026 adds two fields. `with`: a malefic (the Sun, Mars, Saturn or Ketu) in the sign of one of
    its planets reduces the yoga — a strong planet counts as mixed — unless it is one of the yoga's own planets, or it
    is the Sun with Mercury (they are usually together); Rāhu already makes a planet weak (S29). `remedies`: for Pāpa
    Kartari, strengthen the planet in the hemmed house, or its lord, and in the daśā or bhukti of a malefic on either
    side pray to its deity (Saturn: Lord Śiva, Mars: Lord Subrahmaṇya, Rāhu: Goddess Durgā); Rāhu with a planet of
    the yoga — pray to Goddess Durgā; a weak Moon in the yoga — meditate, or chant Om Namaḥ Śivāya.
    Her class of 17 Dec 2026 (Session 31): Chandrādhi needs all three benefics; Sarasvatī forms in her two ways (all
    three in Kendras or Trikoṇas; or with the 2nd among their houses and Jupiter in its own, exaltation or a friend's
    sign); Viparīta Rāja Yoga is any connection of the 6th, 8th and 12th lords (one in another's house — Harṣa,
    Sarala, Vimala — together, exchanged or aspecting); a debilitated planet in Parivartana with its dispositor is
    cancelled; the Yoga Kāraka (the lord of the 4th, 7th or 10th and of the 5th or 9th) is an entry of its own.
    `retro`: a retrograde planet of the yoga (not the nodes) gives the results in instalments. `remedies` adds her
    answer for a Kemadruma that is not cancelled (Abhiṣeka to Lord Śiva, in place of the weak-Moon line) and the use
    of Śakaṭa by the Moon's place from Jupiter (S30 p.36). Ruling of 19 Dec 2026: Vāsi Yoga does not form when the
    Moon, Rāhu or Ketu is in the 12th from the Sun (her words: they should not occupy it); Veśi and Ubhayacarī stay as
    they were (her chart of 17 Dec 2026: Ketu beside the Sun reduces Ubhayacarī)."""
    lagna, sg = ctx["lagna"], ctx["signs"]
    ref = rules["reference"]
    has = lambda *ps: all(p in sg for p in ps)
    hs = lambda p: house_of(lagna, sg[p])
    frm = lambda x, p: (sg[p] - sg[x]) % 12 + 1                         # p counted from x (x's sign = 1st)
    asp = lambda p, q: _aspects_sign(rules, sg, p, sg[q])               # p's aspect falls on q's sign
    lord = lambda h: house_lord(rules, lagna, h)
    sk = lambda sign: ref["RASHI"][sign]["sanskrit"]
    label = lambda p: dignity(rules, p, sg[p], ctx["degs"].get(p))["label"]
    in_house = lambda h: [p for p in PLANET_ORDER if p in sg and hs(p) == h]
    owns = lambda p, sign: ref["RASHI"][sign]["lord"] == p
    found, papa = {}, []

    def add(key, how, planets, cancel=None):
        if how:
            found[key] = (how, planets, cancel or [])

    def pair(key, a, b):                                                # together, or aspecting each other
        if not has(a, b):
            return
        if sg[a] == sg[b]:
            add(key, [f"{_cap(_nm(a))} and {_nm(b)} are together in the {ordinal(hs(a))}."], [a, b])
        elif asp(a, b) and asp(b, a):
            add(key, [f"{_cap(_nm(a))} and {_nm(b)} aspect each other."], [a, b])

    def links(a, b, both):
        """How two lords are joined: together, in each other's signs, aspecting each other (both) or one another."""
        out = []
        if sg[a] == sg[b]:
            out.append(f"together in the {ordinal(hs(a))}")
        if owns(a, sg[b]) and owns(b, sg[a]):
            out.append("in each other's signs (Parivartana)")
        if both:
            if asp(a, b) and asp(b, a):
                out.append("aspecting each other")
        else:
            out += [f"{_nm(x)} aspects {_nm(y)}" for x, y in ((a, b), (b, a)) if asp(x, y)]
        return out

    if has("Moon", "Jupiter"):                                          # S29 p.18
        n = frm("Moon", "Jupiter")
        if n in KENDRA_HOUSES:
            add("gaja_kesari", ["Jupiter is with the Moon." if n == 1 else f"Jupiter is in the {ordinal(n)} from the Moon."],
                ["Moon", "Jupiter"])
    if has("Sun", "Mercury") and sg["Sun"] == sg["Mercury"]:            # S29 p.22
        add("budha_aditya", [f"The Sun and Mercury are together in the {ordinal(hs('Sun'))}."], ["Sun", "Mercury"])
    pair("chandra_mangala", "Moon", "Mars")                             # S29 p.25
    pair("guru_chandala", "Jupiter", "Rahu")                            # S29 p.28
    if has("Sun", "Moon") and ctx.get("gender") and ctx.get("day_birth") is not None:     # S29 p.30
        male = [is_male_sign(rules, x) for x in (lagna, sg["Sun"], sg["Moon"])]
        if ctx["gender"] == "Male" and ctx["day_birth"] and all(male):
            add("maha_bhagya", ["A man born by day with the Lagna, the Sun and the Moon in male signs."], ["Sun", "Moon"])
        if ctx["gender"] == "Female" and not ctx["day_birth"] and not any(male):
            add("maha_bhagya", ["A woman born by night with the Lagna, the Sun and the Moon in female signs."], ["Sun", "Moon"])
    for key, group in (("shubha_kartari", BENEFICS), ("papa_kartari", STRENGTH_MALEFICS)):   # S29 pp.32-35
        how, planets = [], []
        for h in range(1, 13):
            before, after = (h + 10) % 12 + 1, h % 12 + 1
            b = [p for p in in_house(before) if p in group]
            a = [p for p in in_house(after) if p in group]
            if b and a:
                how.append(f"On the {ordinal(h)}: {_and([_nm(p) for p in b])} in the {ordinal(before)} and "
                           f"{_and([_nm(p) for p in a])} in the {ordinal(after)}.")
                planets += b + a
                if key == "papa_kartari":                               # class of 10 Dec 2026
                    others, its = [_nm(p) for p in in_house(h) if p != lord(h)], f"its lord, {_nm(lord(h))}"
                    papa.append(f"On the {ordinal(h)}: strengthen " + (f"{_and(others)} in it, or {its}" if others else its)
                                + "".join(f"; in the daśā or bhukti of {p}, pray to {YOGA_DEITY[p]}"
                                          for p in PLANET_ORDER if p in YOGA_DEITY and p in b + a) + ".")
        add(key, how, planets)
    how, planets = [], []                                               # S29 p.36
    for p in ("Mercury", "Jupiter", "Venus"):
        if p in sg and hs(p) == 10:
            how.append(f"{p} is in the 10th house.")
            planets.append(p)
    if "Moon" in sg:
        for p in ("Mercury", "Jupiter", "Venus"):
            if p in sg and frm("Moon", p) == 10:
                how.append(f"{p} is in the 10th from the Moon.")
                planets.append(p)
    add("amala", how, planets)
    how, planets = [], []
    for key, p, name in PANCHA_MAHAPURUSHA:                             # S29 pp.38-49
        if p in sg and hs(p) in KENDRA_HOUSES and label(p) in OWN_OR_EXALTED:
            line = f"{p} in {sk(sg[p])} ({YOGA_DIGNITY_WORD[label(p)]}) in the {ordinal(hs(p))}, a Kendra."
            add(key, [line], [p])
            how.append(f"{name}: {line}")
            planets.append(p)
    add("pancha_mahapurusha", how, planets)                             # S29 pp.38-39: any of the five
    kendra_lords = {lord(h) for h in KENDRA_HOUSES}                      # S30 pp.2-5
    trikona_lords = {lord(h) for h in TRIKONA_HOUSES}
    how, planets = [], []
    for i, a in enumerate(PLANET_ORDER):
        for b in PLANET_ORDER[i + 1:]:
            if not has(a, b) or not ((a in kendra_lords and b in trikona_lords) or (b in kendra_lords and a in trikona_lords)):
                continue
            joined = links(a, b, both=True)
            if joined:
                how.append(f"{_cap(_nm(a))} {ruled_phrase(lords_houses(rules, lagna, a))} and {_nm(b)} "
                           f"{ruled_phrase(lords_houses(rules, lagna, b))}: {', '.join(joined)}.")
                planets += [a, b]
    add("raja", how, planets)
    how, planets = [], []
    for key, h, places, name in VIPARITA:                              # S30 pp.6-13
        p = lord(h)
        if p in sg and hs(p) in places:
            line = f"The {ordinal(h)} lord {p} is in the {ordinal(hs(p))}."
            add(key, [line], [p])
            how.append(f"{name}: {line}")
            planets.append(p)
    for i, h1 in enumerate(DUSTHANA_HOUSES):                            # class of 17 Dec 2026 (p.5): connected lords
        for h2 in DUSTHANA_HOUSES[i + 1:]:
            a, b = lord(h1), lord(h2)
            joined = links(a, b, both=False) if has(a, b) and a != b else []
            if joined:
                how.append(f"The {ordinal(h1)} lord {a} and the {ordinal(h2)} lord {b}: {', '.join(joined)}.")
                planets += [a, b]
    add("viparita_raja", how, planets)
    how, planets = [], []                                               # S30 p.14
    for h, at in ((1, 10), (10, 1)):
        p = lord(h)
        if p in sg and hs(p) == at:
            how.append(f"The {ordinal(h)} lord {p} is in the {ordinal(at)}.")
            planets.append(p)
    add("simhasana", how, planets)
    three = ("Mercury", "Jupiter", "Venus")
    places = lambda ps: _and([f"{p} in the {ordinal(hs(p))}" for p in ps])
    if has(*three) and all(hs(p) in (3, 6, 10, 11) for p in three):     # S30 p.17
        add("vasumati", [places(three) + "."], list(three))
    if has("Moon", *three) and all(frm("Moon", p) in (6, 7, 8) for p in three):    # S30 p.19, class of 17 Dec 2026
        add("chandradhi", [f"{p} is in the {ordinal(frm('Moon', p))} from the Moon." for p in three], list(three))
    l9, l1 = lord(9), lord(1)                                           # S30 p.21
    if has(l9, l1) and label(l9) in OWN_OR_EXALTED and hs(l9) in KENDRA_HOUSES + TRIKONA_HOUSES \
            and strength(rules, ctx, l1) == "strong":
        add("lakshmi", [f"The 9th lord {l9} is in {sk(sg[l9])} ({YOGA_DIGNITY_WORD[label(l9)]}) in the "
                        f"{ordinal(hs(l9))}, and the 1st lord {l1} is strong."], [l9, l1])
    l10 = lord(10)                                                      # S30 p.23
    if has(l9, l10) and l9 != l10:
        joined = links(l9, l10, both=False)
        if joined:
            top = ["Both are in the 10th: its most powerful form."] if sg[l9] == sg[l10] and hs(l9) == 10 else []
            add("dharma_karmadhipati", [f"The 9th lord {l9} and the 10th lord {l10}: {', '.join(joined)}."] + top, [l9, l10])
    kt = KENDRA_HOUSES + TRIKONA_HOUSES                                 # S30 p.27; her two ways, class of 17 Dec 2026
    if has(*three) and all(hs(p) in kt for p in three):
        add("saraswati", [f"{places(three)}, all in Kendras or Trikoṇas."], list(three))
    elif has(*three) and all(hs(p) in kt + (2,) for p in three) and label("Jupiter") in OWN_OR_EXALTED + ("Friend's House",):
        add("saraswati", [f"{places(three)}; Jupiter in {sk(sg['Jupiter'])} ({YOGA_DIGNITY_WORD[label('Jupiter')]})."],
            list(three))
    if "Moon" in sg:                                                    # S30 pp.30-33
        others = [p for p in SEVEN_GRAHAS if p != "Moon" and p in sg]
        if not any(frm("Moon", p) in (12, 1, 2) for p in others):
            cancel = []
            if label("Moon") in OWN_OR_EXALTED + ("Friend's House",):
                cancel.append(f"The Moon is in {sk(sg['Moon'])} ({YOGA_DIGNITY_WORD[label('Moon')]}).")
            if hs("Moon") in KENDRA_HOUSES:
                cancel.append(f"The Moon is in a Kendra (the {ordinal(hs('Moon'))}).")
            cancel += [f"{p} aspects the Moon." for p in ("Jupiter", "Venus") if p in sg and asp(p, "Moon")]
            cancel += [f"{_cap(_nm(p))} is in the {ordinal(frm('Moon', p))} from the Moon." for p in others
                       if frm("Moon", p) in (4, 7, 10)]
            add("kemadruma", ["No planet is with the Moon or in the 2nd or 12th from it."], ["Moon"], cancel)
    if has("Moon", "Jupiter") and frm("Jupiter", "Moon") in (6, 8, 12):  # S30 p.34
        add("sakata", [f"The Moon is in the {ordinal(frm('Jupiter', 'Moon'))} from Jupiter."], ["Moon", "Jupiter"])
    pair("guru_mangala", "Jupiter", "Mars")                             # S30 p.38
    if l1 in sg:                                                        # S30 p.40
        how, planets = [], []
        if hs(l1) in DUSTHANA_HOUSES:
            how.append(f"The 1st lord {l1} is in the {ordinal(hs(l1))} (a duṣthāna).")
            planets.append(l1)
        for h in DUSTHANA_HOUSES:
            p = lord(h)
            if p != l1 and p in sg and hs(p) == 1:
                how.append(f"The {ordinal(h)} lord {p} is in the 1st.")
                planets.append(p)
        bad = [p for p in in_house(1) if p in STRENGTH_MALEFICS and p != l1]
        if bad and strength(rules, ctx, l1) == "weak":
            how.append(f"{_cap(_and([_nm(p) for p in bad]))} {'is' if len(bad) == 1 else 'are'} in the 1st and the 1st "
                       f"lord {l1} is weak.")
            planets += [l1] + bad
        if how:                                                         # her chart, class of 17 Dec 2026 (p.37)
            on = [m for m in STRENGTH_MALEFICS if m in sg and m != l1 and sg[m] != lagna and _aspects_sign(rules, sg, m, lagna)]
            if on:
                how.append(f"{_cap(_and([_nm(m) for m in on]))} {'aspects' if len(on) == 1 else 'aspect'} the Lagna as "
                           f"well: a strong Deha Kaṣṭa.")
        add("deha_kashta", how, planets)
        good = [p for p in BENEFICS if p != l1 and p in sg and asp(p, l1)]
        if ref["RASHI"][sg[l1]]["mode"] == "Chara" and good:           # S30 p.42
            add("deha_pushti", [f"The 1st lord {l1} is in {sk(sg[l1])}, a movable sign, aspected by "
                                f"{_and([_nm(p) for p in _sorted_planets(good)])}."], [l1] + good)
    how, planets = [], []                                               # S30 pp.44-46
    flag = lambda p: dignity(rules, p, sg[p], ctx["degs"].get(p))["flag"]
    low = [p for p in PLANET_ORDER if p in sg and flag(p) == "debilitated"]
    for p in low:
        sign = sg[p]
        d = ref["RASHI"][sign]["lord"]
        why = []
        if d in sg and d != p:
            if hs(d) in KENDRA_HOUSES:
                why.append(f"its dispositor {_nm(d)} is in a Kendra (the {ordinal(hs(d))})")
            if sg[d] == sign:
                why.append(f"its dispositor {_nm(d)} is with it")
            elif asp(d, p):
                why.append(f"its dispositor {_nm(d)} aspects it")
            if owns(p, sg[d]):                                          # her charts, class of 17 Dec 2026 (pp.44-46)
                why.append(f"it and its dispositor {_nm(d)} are in each other's signs (Parivartana)")
        why += [f"{_nm(q)} is exalted with it" for q in PLANET_ORDER if q != p and q in sg and sg[q] == sign
                and flag(q) == "exalted"]
        why += [f"{_nm(q)}, exalted in {sk(sign)}, is in a Kendra (the {ordinal(hs(q))})"
                for q in ref["RASHI_DIGNITY"][str(sign + 1)]["exalted"] if q != p and q in sg and hs(q) in KENDRA_HOUSES]
        if hs(p) in KENDRA_HOUSES:
            why.append(f"it is in a Kendra (the {ordinal(hs(p))})")
        why += [f"the debilitated {_nm(q)} aspects it" for q in low if q != p and asp(q, p)]
        if why:
            how.append(f"{_cap(_nm(p))} is debilitated in {sk(sign)}; cancelled: {'; '.join(why)}.")
            planets.append(p)
    add("neecha_bhanga", how, planets)
    l11 = lord(11)                                                      # S30 p.47
    jl = [h for h in (2, 5) if lord(h) == "Jupiter"]
    if jl and has("Jupiter", "Moon", l11) and label("Jupiter") in OWN_OR_EXALTED and frm("Moon", l11) in KENDRA_HOUSES:
        hurt = lambda x: any(q in sg and q != x and (sg[q] == sg[x] or asp(q, x)) for q in STRENGTH_MALEFICS)
        if not hurt("Jupiter") and not hurt(l11):
            add("akhanda_samrajya", [f"Jupiter (lord of the {_and([ordinal(h) for h in jl])}) is in {sk(sg['Jupiter'])} "
                                     f"({YOGA_DIGNITY_WORD[label('Jupiter')]}), the 11th lord {l11} is in the "
                                     f"{ordinal(frm('Moon', l11))} from the Moon, and no malefic is with or aspects them."],
                ["Jupiter", l11])
    for x, keys in (("Sun", ("vesi", "vasi", "ubhayachari")), ("Moon", ("sunafa", "anafa", "durudhara"))):   # S30 pp.49-57
        if x not in sg:
            continue
        second = [p for p in FLANK_GRAHAS if p in sg and frm(x, p) == 2]
        twelfth = [p for p in FLANK_GRAHAS if p in sg and frm(x, p) == 12]
        if second and twelfth:
            add(keys[2], [f"{_and(second)} in the 2nd and {_and(twelfth)} in the 12th from {_nm(x)}."], [x] + second + twelfth)
        elif second or twelfth:
            ps, n, key = (second, 2, keys[0]) if second else (twelfth, 12, keys[1])
            if key == "vasi" and any(p in sg and frm(x, p) == 12 for p in VASI_BARRED):
                continue                                                # ruling of 19 Dec 2026
            add(key, [f"{_and(ps)} {'is' if len(ps) == 1 else 'are'} in the {ordinal(n)} from {_nm(x)}."], [x] + ps)
    for p in SEVEN_GRAHAS:                                              # class of 17 Dec 2026 (pp.60-65)
        owned = lords_houses(rules, lagna, p)
        k = [h for h in owned if h in YOGA_KARAKA_KENDRAS]
        t = [h for h in owned if h in YOGA_KARAKA_TRIKONAS]
        if k and t and p in sg:
            add("yoga_karaka", [f"{_cap(_nm(p))} rules the {ordinal(k[0])} (a Kendra) and the {ordinal(t[0])} (a Trikoṇa)."], [p])

    running = {ctx.get("maha"), ctx.get("bhukti")} - {None}
    out = []
    for key in YOGA_KEYS:
        if key not in found:
            out.append({"key": key, "formed": False, "how": [], "planets": [], "strength": None, "active": False,
                        "cancel": [], "with": [], "remedies": [], "retro": []})
            continue
        how, planets, cancel = found[key]
        planets = _sorted_planets(planets)
        # the five Mahāpuruṣa yogas are each their own: one of them aspecting another still counts against it
        mates = [] if key == "pancha_mahapurusha" else planets
        words, together = [], []
        for p in planets:
            s29 = strength_detail(rules, ctx, p)
            word = s29["word"]
            if word == "mixed" and all(r.startswith("aspected by ") and r[12:] in mates for r in s29["reasons"]):
                word = "strong"                                         # only the yoga's own planets aspect it
            ms = [m for m in YOGA_WITH_MALEFICS if m != p and m not in mates and sg.get(m) == sg[p]
                  and not (p == "Mercury" and m == "Sun")]
            if ms:                                                      # class of 10 Dec 2026
                together.append(f"{_cap(_nm(p))} is with {_and([_nm(m) for m in ms])}.")
                word = "mixed" if word == "strong" else word
            words.append(word)
        word = "strong" if all(w == "strong" for w in words) else "weak" if all(w == "weak" for w in words) else "mixed"
        remedies = list(papa) if key == "papa_kartari" else []
        kema = key == "kemadruma" and not cancel                        # her answer, class of 17 Dec 2026
        if kema:
            remedies.append(YOGA_KEMADRUMA_REMEDY)
        if key == "sakata":
            n = frm("Jupiter", "Moon")
            remedies.append(f"The Moon is in the {ordinal(n)} from Jupiter: turn it to use in {SAKATA_USE[n]}.")
        rahu = [] if "Rahu" in planets or "Rahu" not in sg else [p for p in planets if sg[p] == sg["Rahu"]]
        if rahu:
            remedies.append(f"Rahu is with {_and([_nm(p) for p in rahu])}: pray to {YOGA_DEITY['Rahu']}.")
        if "Moon" in planets and words[planets.index("Moon")] == "weak" and not kema:
            remedies.append(YOGA_WEAK_MOON)
        retro = [f"{_cap(_nm(p))} is retrograde: the results come in instalments, not at one go." for p in planets
                 if p not in NODES and ctx["retro"].get(p)]                # class of 17 Dec 2026 (p.15)
        out.append({"key": key, "formed": True, "how": how, "planets": planets, "strength": word,
                    "active": bool(running & set(planets)), "cancel": cancel, "with": together, "remedies": remedies,
                    "retro": retro})
    return out
