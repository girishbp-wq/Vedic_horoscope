#!/usr/bin/env python3
"""The two yoga rules of "Your Reading" that are not from her classes (26 Dec 2026): Dhana Yoga and the kinds of Parivartana.

Both are standard Parāśari rules the owner asked for, and the page labels them so. index.html computes the same between
READABLE-ENGINE-START and READABLE-ENGINE-END (rrDhana, rrParivartana); test_readable_report.py keeps the two identical.
In the workbook they are on S23_StdYoga_Calc (test_standard_yogas.py). The rest of the reading words what the existing engines work out and adds no rule.
"""
import bhava_rules as br

DHANA_HOUSES = (1, 2, 5, 9, 11)


def _aspects(rules, ctx, p, q):
    return any(t == ctx["signs"][q] for _, t in br.aspect_signs(rules, p, ctx["signs"][p]))


def dhana(rules, ctx):
    """The lord of the 2nd or 11th joined with another lord of 1, 2, 5, 9, 11: conjunction, mutual aspect or exchange."""
    lg, sg, rashi = ctx["lagna"], ctx["signs"], rules["reference"]["RASHI"]
    lords = {br.house_lord(rules, lg, h) for h in DHANA_HOUSES}
    holds = {p: [h for h in br.lords_houses(rules, lg, p) if h in DHANA_HOUSES] for p in lords}
    ps = [p for p in br.PLANET_ORDER if p in lords and p in sg]
    out = []
    for i, a in enumerate(ps):
        for b in ps[i + 1:]:
            if not {2, 11} & set(holds[a] + holds[b]):
                continue
            how = [name for name, ok in (
                ("conjunction", sg[a] == sg[b]),
                ("mutual aspect", _aspects(rules, ctx, a, b) and _aspects(rules, ctx, b, a)),
                ("exchange", rashi[sg[a]]["lord"] == b and rashi[sg[b]]["lord"] == a)) if ok]
            if how:
                out.append({"a": a, "b": b, "a_rules": holds[a], "b_rules": holds[b], "how": how})
    return out


def parivartana(rules, ctx):
    """House lords in each other's houses: Dainya with a 6th, 8th or 12th, Khala with the 3rd, Mahā otherwise."""
    lg, sg, out = ctx["lagna"], ctx["signs"], []
    for x in range(1, 13):
        for y in range(x + 1, 13):
            a, b = br.house_lord(rules, lg, x), br.house_lord(rules, lg, y)
            if a == b or a not in sg or b not in sg or br.house_of(lg, sg[a]) != y or br.house_of(lg, sg[b]) != x:
                continue
            kind = "Dainya" if {x, y} & {6, 8, 12} else "Khala" if 3 in (x, y) else "Mahā"
            out.append({"a": a, "b": b, "houses": [x, y], "kind": kind})
    return out
