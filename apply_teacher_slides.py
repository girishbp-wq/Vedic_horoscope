#!/usr/bin/env python3
"""Apply the teacher's Session 23 (2024 deck) to 27 texts to the rules shipped before them.

    python apply_teacher_slides.py

Reads session23_rules.previous.json (the rules as shipped before these sessions), adds the rows from
session23_teacher_slides.py (Sessions 23-27), session28_29_teacher_texts.py (Sessions 28-29),
session24_class_texts.py (the class of 22 Oct 2026) and session25_class_texts.py (the class of 29 Oct 2026), the
later classes' modules up to session30_class_texts.py (the class of 10 Dec 2026) and yogas_2024_texts.py, and
writes session23_rules.json and the SESSION23-DATA block of index.html.
On the user's PC the same rows reach the master workbook through `make_session23_xlsx.py --install`.
"""
import copy
import json
import pathlib
import sys

import build_session23 as b23
import session23_teacher_slides as ts
import session24_class_texts as t24
import session25_class_texts as t25
import session26_class_texts as t26
import session27_class_texts as t27
import session28_class_texts as t28c
import session29_class_texts as t29c
import session30_class_texts as t30c
import session31_class_texts as t31c
import session21_tip_texts as t21tip
import early_tips_texts as early
import navgraha_nakshatra_texts as nav
import navgraha_sign_texts as navs
import session28_29_teacher_texts as t28
import yogas_2024_texts as y24

ROOT = pathlib.Path(__file__).resolve().parent
PREVIOUS = ROOT / "session23_rules.previous.json"


def _taught(**row):
    """The row as the workbook build writes it: status just before source (so both paths give the same file)."""
    source = row.pop("source")
    return dict(row, status="taught", source=source)


def apply(previous):
    """A copy of `previous` (a rules dict) with the teacher's rows from session23_teacher_slides applied."""
    rules = copy.deepcopy(previous)
    for row in rules["graha_in_bhava"]:
        cell = ts.GRAHA_IN_BHAVA.get((row["planet"], row["house"]))
        if cell:
            source, text = cell
            row.update(points=[p for p in text.split("\n\n") if p.strip()], extra=[], status="taught", source=source)
    for row in rules["bhava_lord_in"]:
        row.setdefault("condition", "")
        row.setdefault("exchange", False)
    rules["bhava_lord_in"] += [dict(lord_of=a, sits_in=b, text=t, status="taught", source=s, condition=c, exchange=x)
                               for a, b, c, x, t, s in ts.LORD_IN]
    rules["graha_rashi"] += [_taught(planet=p, rashi=n, text=t, source=s) for p, n, t, s in ts.GRAHA_RASHI]
    cr = rules["class_rules"]
    upachaya = next(r for r in cr if r["class"] == "Upachaya" and r["applies"] == "malefic")
    upachaya.update(text=ts.CLASS_RULE_TEXT["upachaya_malefic"][0], slide=ts.CLASS_RULE_TEXT["upachaya_malefic"][1])
    last_dusthana = max(i for i, r in enumerate(cr) if r["class"] == "Dusthana")
    text, slide = ts.CLASS_RULE_TEXT["dusthana_malefic"]
    cr.insert(last_dusthana + 1, {"class": "Dusthana", "applies": "malefic", "exclude_houses": [], "text": text, "slide": slide})
    for planet, source in ts.DIGBALA_TAUGHT.items():
        rules["digbala"][planet].update(status="taught", source=source)
    new = {
        "bhava_nature": [_taught(house=h, nature=n, planet=p, text=t, source=s) for h, n, p, t, s in ts.BHAVA_NATURE],
        "aspect_meaning": [_taught(planet=p, aspect=a, from_house=f, text=t, source=s) for p, a, f, t, s in ts.ASPECT_MEANING],
        "life_areas": [dict(no=n, area=a, houses=list(h), karakas=list(k), karaka_female=kf, link=l, source=s)
                       for n, a, h, k, kf, l, s in ts.LIFE_AREAS],
        "conditions": [_taught(key=k, planet=p, house=h, text=t, source=s) for k, p, h, t, s in ts.CONDITIONS],
        "remedies": [dict(topic=t, text=x, source=s) for t, x, s in ts.REMEDIES],
    }
    out = {}
    for k, v in rules.items():                 # new keys go before `reference` and `meta`, in sheet order
        if k == "reference":
            out.update(new)
        out[k] = v
    out["meta"] = dict(b23.META)
    return out


def apply_s28_29(rules):
    """A copy of `rules` (as apply() returns them) with the Sessions 28-29 rows from session28_29_teacher_texts."""
    rules = copy.deepcopy(rules)
    rules["bhava_lord_in"] += [dict(lord_of=a, sits_in=b, text=x, status="taught", source=s, condition=c, exchange=e)
                               for a, b, c, e, x, s in t28.LORD_IN]
    for r in rules["class_rules"]:
        r["when"] = t28.CLASS_RULE_WHEN.get((r["class"], r["applies"]), "")
    rules["remedies"] += [dict(topic=t, text=x, source=s) for t, x, s in t28.REMEDIES]
    new = {
        "chart_readings": [_taught(kind=k, planet=p, **{"with": w}, house=h, condition=c, text=x, source=s)
                           for k, p, w, h, c, x, s in t28.CHART_READINGS],
        "degree_stages": [{"from": f, "to": to, "stage": st, "applies": a, "after_age": ag, "text": x, "source": s}
                          for f, to, st, a, ag, x, s in t28.DEGREE_STAGES],
    }
    out = {}
    for k, v in rules.items():                 # new keys go before `reference` and `meta`, in sheet order
        if k == "reference":
            out.update(new)
        out[k] = v
    out["meta"] = dict(b23.META)
    return out


def apply_s24_class(rules):
    """A copy of `rules` (as apply_s28_29() returns them) with the class of 22 Oct 2026: the recording points of the
    Moon and Mars in each bhāva, and her remedy rows (the Moon's after the Moon's, then Mars and Kuja)."""
    rules = copy.deepcopy(rules)
    for row in rules["graha_in_bhava"]:
        points = t24.GRAHA_IN_BHAVA_EXTRA.get((row["planet"], row["house"]))
        if points:
            row["extra"] = list(points)
    rem = rules["remedies"]
    after_moon = max(i for i, r in enumerate(rem) if r["topic"] == "Moon") + 1
    new = [dict(topic=t, text=x, source=s) for t, x, s in t24.REMEDIES]
    rem[after_moon:after_moon] = new
    return rules


def apply_s25_class(rules):
    """A copy of `rules` (as apply_s24_class() returns them) with the class of 29 Oct 2026: the recording points of
    Mercury and Jupiter in each bhāva, the points for a weak or a strong planet (every row gains if_weak and
    if_strong), and her remedies by house — every remedy row gains `houses` (the Mars rows 2, 7, 8, 12, the rule the
    code applied until now; the others none), her Mercury and Jupiter rows follow the slides' Mercury row, and her row
    for a child closes the Kuja rows."""
    rules = copy.deepcopy(rules)
    for row in rules["graha_in_bhava"]:
        key = (row["planet"], row["house"])
        if key in t25.GRAHA_IN_BHAVA_EXTRA:
            row["extra"] = list(t25.GRAHA_IN_BHAVA_EXTRA[key])
        row["if_weak"] = list(t25.IF_WEAK.get(key, []))
        row["if_strong"] = list(t25.IF_STRONG.get(key, []))
    rem = rules["remedies"]
    for r in rem:
        r["houses"] = [2, 7, 8, 12] if r["topic"] == "Mars" else []
    new = [dict(topic=t, text=x, source=s, houses=list(h)) for t, x, h, s in t25.REMEDIES]
    kuja_end = max(i for i, r in enumerate(rem) if r["topic"] == "Kuja") + 1
    rem[kuja_end:kuja_end] = [r for r in new if r["topic"] == "Kuja"]
    after_mercury = max(i for i, r in enumerate(rem) if r["topic"] == "Mercury") + 1
    rem[after_mercury:after_mercury] = [r for r in new if r["topic"] != "Kuja"]
    return rules


# S23_Remedies keeps each topic's rows together in this order, the tips last
REMEDY_TOPIC_ORDER = ["Sun", "Moon", "Mars", "Kuja", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu", "Tip"]


def _insert_remedies(rem, rows):
    """Put each new row after the last row of its topic, or of the nearest topic before it in REMEDY_TOPIC_ORDER."""
    for row in rows:
        before = set(REMEDY_TOPIC_ORDER[:REMEDY_TOPIC_ORDER.index(row["topic"]) + 1])
        at = max((i for i, r in enumerate(rem) if r["topic"] in before), default=-1) + 1
        rem.insert(at, row)


def _apply_class(rules, t, source=None):
    """The points of a class module `t` (Extra, and IfWeak / IfStrong where it has them) and its remedy rows (with
    `source` in place of the module's own, to rebuild an earlier release)."""
    for row in rules["graha_in_bhava"]:
        key = (row["planet"], row["house"])
        if key in t.GRAHA_IN_BHAVA_EXTRA:
            row["extra"] = list(t.GRAHA_IN_BHAVA_EXTRA[key])
            if hasattr(t, "IF_WEAK"):
                row["if_weak"] = list(t.IF_WEAK.get(key, []))
                row["if_strong"] = list(t.IF_STRONG.get(key, []))
    _insert_remedies(rules["remedies"], [dict(topic=a, text=b, source=source or d, houses=list(c))
                                         for a, b, c, d in t.REMEDIES])


def relation(rules, a, b):
    """Her answer of 4 Nov 2026 for two planets in one bhāva: friends (each counts the other a natural friend) work
    smoothly, planets of which one counts the other an enemy are two contrasting energies; otherwise, or for a node,
    nothing."""
    fr = rules["reference"]["NATURAL_FRIENDS"]
    if a not in fr or b not in fr:
        return ""
    if b in fr[a]["friend"] and a in fr[b]["friend"]:
        return t26.RELATION_FRIENDS.format(a=a, b=b)
    if b in fr[a]["enemy"] or a in fr[b]["enemy"]:
        return t26.RELATION_ENEMIES.format(a=a, b=b)
    return ""


def apply_s26_class(rules):
    """A copy of `rules` (as apply_s25_class() returns them) with the class of 4 Nov 2026: the recording points of
    Venus and Saturn in each bhāva and her points for a weak or a strong planet, her remedies by house and her answer
    as a tip, and every S23_GrahaPair row's `relation` (her answer on conjunct planets' friendship)."""
    rules = copy.deepcopy(rules)
    _apply_class(rules, t26)
    for row in rules["graha_pair"]:
        row["relation"] = relation(rules, row["a"], row["b"])
    return rules


def apply_s27_class(rules, source=None):
    """A copy of `rules` (as apply_s26_class() returns them) with the class of 12 Nov 2026 (Session 27): Ketu's rule and
    the recording points of Ketu in the 5th to 12th, her Ketu and Rāhu remedies and her answers as tips. `source`
    rebuilds the release of 19 Nov 2026, which labelled the rows "Class 27, Nov 2026" before the date was known."""
    rules = copy.deepcopy(rules)
    _apply_class(rules, t27, source)
    return rules


def apply_s28_class(rules, withdrawn=False):
    """A copy of `rules` (as apply_s27_class() returns them) with the class of 19 Nov 2026 (Session 28): her worked
    lord-in-bhāva examples as new S23_BhavaLordIn rows, her explanation of the Jupiter, Saturn and Mars aspects after
    the slides' lines, Jupiter as the husband's karaka (Parāśara), her line for a malefic in the 4th, her lines on two
    pairs of planets, and her answers as tips. `withdrawn` rebuilds the release of 20 Nov 2026, which also carried
    the tips taken out at the user's ruling (session28_class_texts.WITHDRAWN)."""
    rules = copy.deepcopy(rules)
    t = t28c
    rules["bhava_lord_in"] += [dict(lord_of=a, sits_in=b, text=x, status="taught", source=t.SOURCE, condition="",
                                    exchange=False) for a, b, x in t.LORD_IN]
    for row in rules["aspect_meaning"]:
        add = t.ASPECT_ADD.get((row["planet"], row["aspect"])) if row["from_house"] is None else None
        if add:
            row["text"] += " " + add
            row["source"] += "; " + t.SOURCE
    for row in rules["life_areas"]:
        if row["no"] in t.KARAKA_FEMALE:
            row["karaka_female"] = t.KARAKA_FEMALE[row["no"]]
            row["source"] += "; " + t.SOURCE
    rules["bhava_nature"] += [dict(house=h, nature=n, planet=p, text=x, status="taught", source=t.SOURCE)
                              for h, n, p, x in t.BHAVA_NATURE]
    for row in rules["graha_pair"]:
        add = t.RELATION_ADD.get((row["a"], row["b"]))
        if add:
            row["relation"] = (row["relation"] + " " + add).strip()
    tips = t.REMEDIES[:2] + t.WITHDRAWN + t.REMEDIES[2:] if withdrawn else t.REMEDIES      # in the order first shipped
    _insert_remedies(rules["remedies"], [dict(topic=a, text=b, source=d, houses=list(c)) for a, b, c, d in tips])
    return rules


def _add_or_extend(rows, same, new, source):
    """`new` as a row of its own, or, when a row with its key is there (the sheet keeps one row per key), its text
    after that row's text and `source` after that row's source."""
    old = next((r for r in rows if same(r)), None)
    if old is None:
        rows.append(new)
    else:
        old["text"] += " " + new["text"]
        old["source"] += "; " + source


def apply_s29_class(rules):
    """A copy of `rules` (as apply_s28_class() returns them) with the class of 28 Nov 2026 (Session 29): her points
    for a planet in a bhāva after the points already there, her explanations of lords in bhāvas as new
    S23_BhavaLordIn rows, her meaning of the aspects (after the Saturn and Jupiter rows, and new rows for Mars, Rāhu,
    Ketu, the Moon and Venus), what she read from the charts as new S23_ChartReadings rows, her lines on three pairs
    of planets, and her answers as tips."""
    rules = copy.deepcopy(rules)
    t = t29c
    row = lambda **kw: dict(kw, status="taught", source=t.SOURCE)
    for g in rules["graha_in_bhava"]:
        add = t.GRAHA_IN_BHAVA_EXTRA.get((g["planet"], g["house"]))
        if add:
            g["extra"] = list(g.get("extra", [])) + list(add)
            g["source"] += "; " + t.SOURCE
    for a, b, x in t.LORD_IN:                  # a key the sheet already has (one row per key) takes her line after its own
        _add_or_extend(rules["bhava_lord_in"], lambda r: (r["lord_of"], r["sits_in"], r["condition"], r["exchange"]) ==
                       (a, b, "", False), dict(lord_of=a, sits_in=b, text=x, status="taught", source=t.SOURCE,
                                               condition="", exchange=False), t.SOURCE)
    for m in rules["aspect_meaning"]:
        add = t.ASPECT_ADD.get((m["planet"], m["aspect"])) if m["from_house"] is None else None
        if add:
            m["text"] += " " + add
            m["source"] += "; " + t.SOURCE
    rules["aspect_meaning"] += [row(planet=p, aspect=a, from_house=None, text=x) for p, a, x in t.ASPECT_NEW]
    for k, p, w, h, c, x in t.CHART_READINGS:
        _add_or_extend(rules["chart_readings"], lambda r: (r["kind"], r["planet"], r["with"], r["house"], r["condition"]) ==
                       (k, p, w, h, c), row(kind=k, planet=p, **{"with": w}, house=h, condition=c, text=x), t.SOURCE)
    for g in rules["graha_pair"]:
        add = t.RELATION_ADD.get((g["a"], g["b"]))
        if add:
            g["relation"] = (g["relation"] + " " + add).strip()
    _insert_remedies(rules["remedies"], [dict(topic=a, text=b, source=d, houses=list(c)) for a, b, c, d in t.REMEDIES])
    return rules


def apply_2024_yogas(rules, first_shipped=False):
    """A copy of `rules` (as apply_s29_class() returns them) with her yogas of 2024 (S29 and S30): her lines on yogas
    in general and each yoga's name, definition and results as new tables (S23_Yogas, before `reference`), and the
    tips of S30 and S31 after the other tips. first_shipped gives the release of 7 Dec 2026, before the combined
    Pañca Mahāpuruṣa entry (y24.ADDED_10_DEC)."""
    rules = copy.deepcopy(rules)
    _insert_remedies(rules["remedies"], [dict(topic=t, text=x, source=s, houses=list(h)) for t, x, h, s in y24.TIPS])
    new = {
        "yoga_about": [dict(text=t, source=s) for t, s in y24.ABOUT],
        "yogas": [dict(key=k, name=n, group=g, definition=d, results=x, source=s) for k, n, g, d, x, s in y24.YOGAS
                  if not (first_shipped and k in y24.ADDED_10_DEC)],
    }
    out = {}
    for k, v in rules.items():                 # new keys go before `reference` and `meta`, in sheet order
        if k == "reference":
            out.update(new)
        out[k] = v
    return out


def apply_s30_class(rules):
    """A copy of `rules` (as apply_2024_yogas() returns them) with the class of 10 Dec 2026 (Session 30): her answer
    on the Ayyappa vow as a tip after the other tips. Her other points of the class are code (session30_class_texts)."""
    rules = copy.deepcopy(rules)
    _insert_remedies(rules["remedies"], [dict(topic=t, text=x, source=s, houses=list(h)) for t, x, h, s in t30c.REMEDIES])
    return rules


def apply_s31_class(rules):
    """A copy of `rules` (as apply_s30_class() returns them) with the class of 17 Dec 2026 (Session 31): her rule as
    she explained it for Chandrādhi, Sarasvatī and Nīca Bhaṅga; two new S23_Yogas rows (the Viparīta Rāja entry after
    Rāja Yoga, the Yoga Kāraka last); her lines on yogas in general after the others; her tips after the other tips."""
    rules = copy.deepcopy(rules)
    for row in rules["yogas"]:
        row.update(t31c.YOGA_UPDATES.get(row["key"], {}))
    for after, (k, n, g, d, x, s) in t31c.NEW_YOGAS:
        at = len(rules["yogas"]) if after is None else [r["key"] for r in rules["yogas"]].index(after) + 1
        rules["yogas"].insert(at, dict(key=k, name=n, group=g, definition=d, results=x, source=s))
    rules["yoga_about"] += [dict(text=t, source=s) for t, s in t31c.ABOUT]
    _insert_remedies(rules["remedies"], [dict(topic=t, text=x, source=s, houses=list(h)) for t, x, h, s in t31c.REMEDIES])
    return rules


def apply_ruling_19_dec(rules):
    """A copy of `rules` (as apply_s31_class() returns them) with the user's ruling of 19 Dec 2026: Vāsi Yoga's rule
    says that the Moon, Rāhu or Ketu in the 12th from the Sun keeps it from forming."""
    rules = copy.deepcopy(rules)
    for row in rules["yogas"]:
        row.update(t31c.RULING_19_DEC.get(row["key"], {}))
    return rules


def apply_s21_tip(rules):
    """A copy of `rules` (as apply_ruling_19_dec() returns them) with her tip of the day from Session 21 (request of
    24 Dec 2026), as a Tip row after the other tips."""
    rules = copy.deepcopy(rules)
    _insert_remedies(rules["remedies"], [dict(topic=t, text=x, source=s, houses=list(h)) for t, x, h, s in t21tip.REMEDIES])
    return rules


def apply_early_tips(rules):
    """A copy of `rules` (as apply_s21_tip() returns them) with her tips of the day of Sessions 5, 6, 15, 19, 20, 22 and
    23 that the audit of 24 Dec 2026 found missing, as Tip rows after the other tips, in the order of the sessions."""
    rules = copy.deepcopy(rules)
    _insert_remedies(rules["remedies"], [dict(topic=t, text=x, source=s, houses=list(h)) for t, x, h, s in early.REMEDIES])
    return rules


def apply_navgraha(rules):
    """A copy of `rules` (as apply_early_tips() returns them) with the planets in the nakshatras of the Navgraha Astrology
    course (request of 26 Dec 2026) as two new tables before `reference`: a theme for each of the 27 nakshatras, and the
    full readings of the first six. Not from her classes; none of her rows change."""
    new = {"nakshatra_themes": [dict(no=n, nakshatra=k, theme=x, source=s) for n, k, x, s in nav.THEMES],
           "nakshatra_readings": [dict(nakshatra=n, kind=k, of=o, may_show=m, take_care=c, check=q, source=s)
                                  for n, k, o, m, c, q, s in nav.READINGS]}
    return _before_reference(rules, new)


def _before_reference(rules, new):
    """A copy of `rules` with the tables of `new` before `reference` (at the end when there is none)."""
    out = {}
    for k, v in copy.deepcopy(rules).items():
        if k == "reference":
            out.update(new)
        out[k] = v
    return {**out, **new}


def apply_navgraha_signs(rules):
    """A copy of `rules` (as apply_navgraha() returns them) with the grahas in the twelve signs and what each is to each
    Lagna, from the same course (second release, 26 Dec 2026), as two new tables. None of her rows change."""
    return _before_reference(rules, {
        "sign_readings": [dict(planet=p, rashi=r, theme=t, strengths=s, take_care=c, best_use=b, source=x)
                          for p, r, t, s, c, b, x in navs.READINGS],
        "lagna_roles": [dict(lagna=l, planet=p, role=r, source=x) for l, p, r, x in navs.ROLES]})


def apply_all(previous):
    """Every release step on `previous`, in order: what session23_rules.json holds (bar the reference tables)."""
    return apply_navgraha_signs(apply_navgraha(apply_early_tips(apply_s21_tip(apply_ruling_19_dec(apply_s31_class(apply_s30_class(apply_2024_yogas(apply_s29_class(apply_s28_class(apply_s27_class(
        apply_s26_class(apply_s25_class(apply_s24_class(apply_s28_29(apply(previous))))))))))))))))


def main():
    rules = apply_all(json.loads(PREVIOUS.read_text(encoding="utf-8")))
    if b23.JSON_PATH.exists():                 # the reference tables come from the master workbook: keep the current ones
        rules["reference"] = json.loads(b23.JSON_PATH.read_text(encoding="utf-8"))["reference"]
    b23.JSON_PATH.write_text(json.dumps(rules, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    b23.write_page_block(b23.INDEX, rules)
    print(f"wrote {b23.JSON_PATH.name} and the SESSION23-DATA block of {b23.INDEX.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
