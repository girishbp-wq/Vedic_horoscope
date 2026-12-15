#!/usr/bin/env python3
"""Parāśara's sixteen divisional charts (Ṣoḍaśavarga), as Brihat Parashara Hora Shastra ch. 6 gives them.

One idea runs through them: split each 30° sign into N parts, find the part a planet (or the Lagna) is in, and map
that part to a sign by the chart's own starting rule. The varga Lagna's sign is the 1st house of that chart and the
houses are counted as whole signs from it. A varga gives a sign, not a degree.

Signs are numbered 0 = Aries ... 11 = Pisces. In Vedic terms the odd signs are Aries, Gemini, Leo, Libra,
Sagittarius and Aquarius, which are the EVEN indexes here (is_odd). The Horā (D2) and the Triṁśāṁśa (D30) do not
count parts in sequence; the Triṁśāṁśa's parts are unequal (5°, 5°, 8°, 7°, 5°).

index.html carries the same code between the VARGA-START and VARGA-END markers, and make_session23_xlsx.py builds
S23_Varga_Calc from the same rules; test_varga_cross_impl.py keeps the three in step.

Usage:  python3 varga.py LONGITUDE [N]     (sidereal longitude in degrees; N = 9 for the Navāṁśa, all 16 if left out)
"""
import math
import sys

SIGNS = ("Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra",
         "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces")
BODIES = ("Lagna", "Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu")

VARGAS = tuple(dict(n=n, code=f"D{n}", name=name, rule=rule) for n, name, rule in (
    (1, "Rāśi", "The sign itself."),
    (2, "Horā", "Odd sign: Leo (the Sun's horā) for 0°–15°, then Cancer (the Moon's). Even sign: Cancer, then Leo."),
    (3, "Drekkāṇa", "10° each: the sign itself, then the 5th, then the 9th from it."),
    (4, "Chaturthāṁśa", "7°30′ each: the sign itself, then the 4th, 7th and 10th from it."),
    (7, "Saptāṁśa", "Odd sign: count from the sign itself. Even sign: from the 7th."),
    (9, "Navāṁśa", "3°20′ each. Movable sign: count from itself. Fixed: from the 9th. Dual: from the 5th."),
    (10, "Daśāṁśa", "3° each. Odd sign: count from itself. Even sign: from the 9th."),
    (12, "Dvādaśāṁśa", "2°30′ each, counted from the sign itself."),
    (16, "Ṣoḍaśāṁśa", "Movable sign: count from Aries. Fixed: from Leo. Dual: from Sagittarius."),
    (20, "Viṁśāṁśa", "Movable sign: count from Aries. Fixed: from Sagittarius. Dual: from Leo."),
    (24, "Chaturviṁśāṁśa", "Odd sign: count from Leo. Even sign: from Cancer."),
    (27, "Saptaviṁśāṁśa (Bhāṁśa)", "Fire sign: count from Aries. Earth: from Cancer. Air: from Libra. Water: from Capricorn."),
    (30, "Triṁśāṁśa", "Unequal parts. Odd sign: 0°–5° Aries, 5°–10° Aquarius, 10°–18° Sagittarius, 18°–25° Gemini, "
                      "25°–30° Libra. Even sign: 0°–5° Taurus, 5°–12° Virgo, 12°–20° Pisces, 20°–25° Capricorn, 25°–30° Scorpio."),
    (40, "Khavedāṁśa", "Odd sign: count from Aries. Even sign: from Libra."),
    (45, "Akṣavedāṁśa", "Movable sign: count from Aries. Fixed: from Leo. Dual: from Sagittarius."),
    (60, "Ṣaṣṭyāṁśa", "Double the degrees in the sign, drop the fraction, divide by 12; count the remainder on from the sign itself."),
))
DIVISIONS = tuple(v["n"] for v in VARGAS)

# A point exactly on a division belongs to the next part (as 30° belongs to the next sign). Floating-point
# arithmetic can land a hair below such a point (3°20′ is not exact in binary), so every engine adds the same
# 1e-9° (about 4 millionths of an arc-second) before it counts parts.
EPS = 1e-9

TRIMSAMSA = {  # (end of the part in degrees, sign) — Mars, Saturn, Jupiter, Mercury, Venus in odd signs; reversed in even
    "odd": ((5, 0), (10, 10), (18, 8), (25, 2), (30, 6)),
    "even": ((5, 1), (12, 5), (20, 11), (25, 9), (30, 7)),
}


def is_odd(s):
    """Vedic odd sign (Aries, Gemini, Leo, ...): an even index with Aries = 0."""
    return s % 2 == 0


def by_quality(s, movable, fixed, dual):
    return (movable, fixed, dual)[s % 3]


def split(lon):
    """(sign 0-11, degrees within the sign) of a longitude, normalised to 0-360."""
    lon = lon % 360.0
    q = math.floor(lon / 30.0)
    return int(q) % 12, lon - 30.0 * q


def part(d, n):
    return min(int(math.floor((d + EPS) * n / 30.0)), n - 1)


def trimsamsa(s, d):
    x = d + EPS
    for end, sign in TRIMSAMSA["odd" if is_odd(s) else "even"]:
        if x < end:
            return sign
    return TRIMSAMSA["odd" if is_odd(s) else "even"][-1][1]


def start(s, n):
    """The sign the first part of sign s maps to, for the vargas that count parts one sign at a time."""
    if n in (1, 12, 60):
        return s
    if n == 7:
        return s if is_odd(s) else s + 6
    if n == 9:
        return by_quality(s, s, s + 8, s + 4)
    if n == 10:
        return s if is_odd(s) else s + 8
    if n in (16, 45):
        return by_quality(s, 0, 4, 8)
    if n == 20:
        return by_quality(s, 0, 8, 4)
    if n == 24:
        return 4 if is_odd(s) else 3
    if n == 27:
        return (0, 3, 6, 9)[s % 4]           # fire, earth, air, water
    if n == 40:
        return 0 if is_odd(s) else 6
    raise ValueError(f"D{n} is not one of the sixteen Parashari vargas")


def varga_sign(lon, n):
    """Sign (0-11) of a sidereal longitude in the D-n chart."""
    if n not in DIVISIONS:
        raise ValueError(f"D{n} is not one of the sixteen Parashari vargas")
    s, d = split(lon)
    if n == 1:
        return s
    if n == 30:
        return trimsamsa(s, d)
    p = part(d, n)
    if n == 2:
        return (4 if p == 0 else 3) if is_odd(s) else (3 if p == 0 else 4)
    if n == 3:
        return (s + 4 * p) % 12
    if n == 4:
        return (s + 3 * p) % 12
    if n == 60:
        return (s + p % 12) % 12
    return (start(s, n) + p) % 12


def varga_chart(lons, n):
    """{lagna, signs, houses} of the D-n chart. lons maps "Lagna" (optional) and the grahas to sidereal longitudes.
    Houses are whole signs from the varga Lagna; without a Lagna there are no houses."""
    signs = {b: varga_sign(lons[b], n) for b in BODIES if b in lons}
    lagna = signs.get("Lagna")
    houses = {} if lagna is None else {b: (s - lagna) % 12 + 1 for b, s in signs.items()}
    return {"lagna": lagna, "signs": signs, "houses": houses}


def all_vargas(lons):
    """{code: {body: sign}} for the sixteen vargas."""
    return {v["code"]: {b: varga_sign(lons[b], v["n"]) for b in BODIES if b in lons} for v in VARGAS}


def main(argv):
    if not argv or len(argv) > 2:
        print(__doc__.strip().splitlines()[-1].strip())
        return 2
    x = float(argv[0])
    for v in VARGAS:
        if len(argv) == 1 or v["n"] == int(argv[1]):
            print(f"{v['code']:>4}  {v['name']:<24} {SIGNS[varga_sign(x, v['n'])]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
