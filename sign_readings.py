#!/usr/bin/env python3
"""The Lagna and the nine grahas in their signs, and what each graha is to the Lagna (Navgraha Astrology, 26 Dec 2026).

sign_readings() gives, for each point: its sign and house; the theme, the strengths, what to take care of and the best use
of the placement; for the seven grahas the role for this Lagna (helpful, mixed or difficult) with the houses the graha
rules; and the sign lord to weigh. Possibilities to weigh with the whole chart, not predictions.

The texts are the sign_readings and lagna_roles tables of session23_rules.json (S23_SignReadings and S23_LagnaRoles in the
workbook). index.html computes the same between NAVSIGNS-START and NAVSIGNS-END, and make_session23_xlsx.py on
S23_Sign_Calc; test_sign_readings.py keeps the three in step.
"""
import varga as vg
from nakshatra_readings import ordinal


def rules_text(houses):
    """'rules the 7th and 12th houses'."""
    return "rules the " + " and ".join(ordinal(h) for h in houses) + (" houses" if len(houses) > 1 else " house")


def sign_readings(rules, lagna, signs):
    """One dict per point, in varga.BODIES order. `lagna` (0-11) may be None: then no Lagna row, houses or roles."""
    rashi = rules["reference"]["RASHI"]
    texts = {(r["planet"], r["rashi"]): [r["theme"], r["strengths"], r["take_care"], r["best_use"]] for r in rules["sign_readings"]}
    roles = {(r["lagna"], r["planet"]): r["role"] for r in rules["lagna_roles"]}
    at = {**({} if lagna is None else {"Lagna": lagna}), **{p: signs[p] for p in vg.BODIES[1:]}}
    house = lambda s: None if lagna is None else (s - lagna) % 12 + 1
    out = []
    for p, s in at.items():
        lord = rashi[s]["lord"]
        theme, strengths, care, best = texts.get((p, rashi[s]["sanskrit"]), [""] * 4)
        role = "" if lagna is None else roles.get((rashi[lagna]["sanskrit"], p), "")
        owns = sorted(house(i) for i, r in enumerate(rashi) if r["lord"] == p) if role else []
        out.append({"point": p, "house": house(s), "sign": rashi[s]["sanskrit"], "theme": theme, "strengths": strengths,
                    "take_care": care, "best_use": best, "role": role, "rules": rules_text(owns) if owns else "",
                    "lord": f"{lord}: itself" if lord == p else lord if lagna is None else f"{lord}: {ordinal(house(at[lord]))} house"})
    return out
