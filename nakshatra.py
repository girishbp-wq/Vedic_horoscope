#!/usr/bin/env python3
"""The nakshatra of a sidereal longitude: its name, pada, star lord and KP sub lord.

27 nakshatras of 13°20' (four padas of 3°20' each) run from 0° Mesha. Their lords follow the Vimshottari daśā order
from Ashwini (Ketu, Venus, Sun, Moon, Mars, Rahu, Jupiter, Saturn, Mercury), three rounds. In Krishnamurti Paddhati
each nakshatra is split again into nine unequal "subs" in the same order, starting from its own star lord, each in
proportion to that lord's daśā years (years / 120 × 13°20'). A point exactly on a division starts the next part
(EPS below), in the page, in bhava_rules.vimshottari and in the workbook alike.

The names, lords and daśā years are the page's (session23_rules.json reference). index.html computes the same between
the NAKSHATRA-KP-START / NAKSHATRA-KP-END markers and make_session23_xlsx.py on S23_Chart; test_nakshatra_cross_impl.py
keeps the three in step.

Usage:  python3 nakshatra.py LONGITUDE
"""
import bisect
import json
import math
import pathlib
import sys

_REF = json.loads((pathlib.Path(__file__).resolve().parent / "session23_rules.json").read_text(encoding="utf-8"))["reference"]
NAKSHATRAS = [tuple(x) for x in _REF["NAKSHATRAS"]]          # (name, star lord), Ashwini first
ORDER = list(_REF["VORDER"])                                 # Ketu, Venus, Sun, Moon, Mars, Rahu, Jupiter, Saturn, Mercury
YEARS = dict(_REF["VYEARS"])
ABBR = {"Ketu": "Ke", "Venus": "Ve", "Sun": "Su", "Moon": "Mo", "Mars": "Ma", "Rahu": "Ra", "Jupiter": "Ju",
        "Saturn": "Sa", "Mercury": "Me"}
NAK_SIZE = 360 / 27                                          # 13°20', as the page writes it
PADA_SIZE = NAK_SIZE / 4                                     # 3°20'
SUB_SCALE = 9                                                # 120 years over 13°20': 9 years a degree
# A point exactly on a division (a nakshatra, pada or sub) belongs to the next part, as 30° belongs to the next sign.
# Floating-point arithmetic lands many such points a hair below (20° Mesha, the start of Bharani pada 3, divides to
# 2.9999999999999996 padas), so every engine adds the same 1e-9° before it counts — as varga.py does.
EPS = 1e-9
# years before each lord, the daśā order twice round: a nakshatra whose star lord is ORDER[i] has its subs
# between CUM[i] and CUM[i + 9]
CUM = [0]
for _p in ORDER + ORDER[:-1]:
    CUM.append(CUM[-1] + YEARS[_p])


def norm360(x):
    x = math.fmod(x, 360)                                    # as the page: x % 360, then + 360 when negative
    return x + 360 if x < 0 else x


def star_of(L):
    """(index 0-26, degrees into it) of a longitude in 0-360, a point on a division starting the next nakshatra;
    a hair below 360° is 0° Ashwini."""
    idx = math.floor((L + EPS) / NAK_SIZE)
    if idx >= 27:
        return 0, 0.0
    return idx, max(0.0, L - idx * NAK_SIZE)


def nakshatra(lon):
    """{index (1-27), name, pada (1-4), lord, sub_lord, deg_in} of a sidereal longitude."""
    idx, deg_in = star_of(norm360(lon))
    pada = min(math.floor((deg_in + EPS) / PADA_SIZE) + 1, 4)
    name, lord = NAKSHATRAS[idx]
    i0 = idx % 9
    pos = min(bisect.bisect_right(CUM, CUM[i0] + (deg_in + EPS) * SUB_SCALE) - 1, i0 + 8)
    return {"index": idx + 1, "name": name, "pada": pada, "lord": lord, "sub_lord": ORDER[pos % 9], "deg_in": deg_in}


def subs(k):
    """[(lord, start, end)] of the nine subs of nakshatra k (0 = Ashwini), in absolute degrees."""
    i0, base = k % 9, k * NAK_SIZE
    return [(ORDER[(i0 + j) % 9], base + (CUM[i0 + j] - CUM[i0]) / SUB_SCALE, base + (CUM[i0 + j + 1] - CUM[i0]) / SUB_SCALE)
            for j in range(9)]


def pada_rows(sign):
    """The nine 3°20' padas of a rasi (0 = Mesha): {name, index, lord, pada, from, to, subs}, degrees in the sign."""
    rows = []
    for q in range(9):
        a, b = sign * 30 + q * PADA_SIZE, sign * 30 + (q + 1) * PADA_SIZE
        n = nakshatra((a + b) / 2)
        sl = [s for s, x, y in subs(n["index"] - 1) if min(b, y) - max(a, x) > 1e-7]
        rows.append({"name": n["name"], "index": n["index"], "lord": n["lord"], "pada": n["pada"],
                     "from": q * PADA_SIZE, "to": (q + 1) * PADA_SIZE, "subs": sl})
    return rows


def rasi_spans(sign):
    """The nakshatras in a rasi: [{name, lord, from, to, padas: (first, last)}], degrees in the sign."""
    out = []
    for r in pada_rows(sign):
        if out and out[-1]["name"] == r["name"]:
            out[-1]["to"], out[-1]["padas"] = r["to"], (out[-1]["padas"][0], r["pada"])
        else:
            out.append({"name": r["name"], "lord": r["lord"], "from": r["from"], "to": r["to"], "padas": (r["pada"], r["pada"])})
    return out


def span(k):
    """Where nakshatra k lies: {from_sign, from_deg, to_sign, to_deg} (signs 0-11; an end on a sign boundary is 30°)."""
    a, b = k * NAK_SIZE, (k + 1) * NAK_SIZE
    fs, ts = math.floor(a / 30 + 1e-9), math.floor(b / 30 - 1e-9)
    return {"from_sign": fs, "from_deg": a - 30 * fs, "to_sign": ts, "to_deg": b - 30 * ts}


def main(argv):
    if len(argv) != 1:
        print(__doc__.strip().splitlines()[-1].strip())
        return 2
    n = nakshatra(float(argv[0]))
    print(f"{n['name']} pada {n['pada']} · star lord {n['lord']} · sub lord {n['sub_lord']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
