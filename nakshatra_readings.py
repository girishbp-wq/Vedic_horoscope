#!/usr/bin/env python3
"""The Lagna and the nine grahas in their nakshatras, read from the Navgraha Astrology tables (26 Dec 2026).

placement_readings() gives, for each point: where it is (nakshatra, pada, star lord, Navamsha, vargottama, house), the
nakshatra's theme, and for a nakshatra with full readings what its principle, pada, planet and house may show, what to
take care of and what to check; then the lords to weigh, with the house each is in. These are possibilities to weigh with
the whole chart, not predictions.

The texts are the nakshatra_themes and nakshatra_readings tables of session23_rules.json (S23_NakshatraThemes and
S23_NakshatraReadings in the workbook). index.html computes the same between NAVGRAHA-START and NAVGRAHA-END, and
make_session23_xlsx.py on S23_Nakshatra_Calc; test_nakshatra_readings.py keeps the three in step.
"""
import nakshatra as nk
import varga as vg

BLANK = ["", "", ""]


def ordinal(n):
    return f"{n}{ {1: 'st', 2: 'nd', 3: 'rd'}.get(n, 'th')}"


def lords_text(point, lords, houses):
    """'Sign lord Venus: 10th house · Star lord Moon: itself · …'; without a Lagna the houses are left out."""
    def one(role, p):
        if p == point:
            return f"{role} lord {p}: itself"
        return f"{role} lord {p}: {ordinal(houses[p])} house" if houses else f"{role} lord {p}"
    return " · ".join(one(r, p) for r, p in zip(("Sign", "Star", "Navamsha"), lords))


def placement_readings(rules, lagna, lagna_deg, signs, degs):
    """One dict per point, in varga.BODIES order. `lagna` (0-11) may be None: then no Lagna row and no houses."""
    rashi = rules["reference"]["RASHI"]
    themes = {r["nakshatra"]: r["theme"] for r in rules["nakshatra_themes"]}
    rows = {(r["nakshatra"], r["kind"], r["of"]): [r["may_show"], r["take_care"], r["check"]] for r in rules["nakshatra_readings"]}
    lons = {} if lagna is None else {"Lagna": lagna * 30 + (lagna_deg or 0)}
    lons.update({p: signs[p] * 30 + degs[p] for p in vg.BODIES[1:]})
    houses = {} if lagna is None else {p: (vg.varga_sign(x, 1) - lagna) % 12 + 1 for p, x in lons.items()}
    out = []
    for p, x in lons.items():
        n, d1, d9 = nk.nakshatra(x), vg.varga_sign(x, 1), vg.varga_sign(x, 9)
        get = lambda kind, of: list(rows.get((n["name"], kind, of), BLANK))
        out.append({"point": p, "house": houses.get(p), "nakshatra": n["name"], "pada": n["pada"], "star_lord": n["lord"],
                    "navamsha": rashi[d9]["sanskrit"], "navamsha_lord": rashi[d9]["lord"], "vargottama": d1 == d9,
                    "theme": themes.get(n["name"], ""), "full": (n["name"], "about", "") in rows,
                    "about": get("about", ""), "pada_text": get("pada", n["pada"]), "planet": get("planet", p),
                    "house_text": get("house", houses.get(p)),
                    "lords": lords_text(p, (rashi[d1]["lord"], n["lord"], rashi[d9]["lord"]), houses)})
    return out
