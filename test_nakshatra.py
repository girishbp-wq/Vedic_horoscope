"""nakshatra.py: the nakshatra, pada, star lord and KP sub lord of a longitude.

    python3 -m unittest -v test_nakshatra
"""
import json
import pathlib
import unittest

import nakshatra as nk

REF = json.loads((pathlib.Path(__file__).resolve().parent / "session23_rules.json").read_text(encoding="utf-8"))["reference"]


class Nakshatra(unittest.TestCase):
    def test_the_27_nakshatras_and_their_lords_are_the_pages(self):
        self.assertEqual([[n, l] for n, l in nk.NAKSHATRAS], REF["NAKSHATRAS"])
        self.assertEqual(nk.ORDER, REF["VORDER"])
        self.assertEqual(nk.YEARS, REF["VYEARS"])

    def test_star_lords_run_in_the_dasha_order_from_ashwini(self):
        for k in range(27):
            self.assertEqual(nk.NAKSHATRAS[k][1], nk.ORDER[k % 9])

    def test_spans_and_padas(self):
        self.assertEqual(nk.nakshatra(0)["name"], "Ashwini")
        self.assertEqual((nk.nakshatra(0)["pada"], nk.nakshatra(0)["index"]), (1, 1))
        self.assertEqual(nk.nakshatra(10 / 3 + 1e-9)["pada"], 2)               # 3°20' starts pada 2
        self.assertEqual(nk.nakshatra(40 / 3 + 1e-9)["name"], "Bharani")        # 13°20' starts Bharani
        self.assertEqual(nk.nakshatra(26 + 2 / 3 + 1e-9)["name"], "Krittika")   # 26°40' Mesha
        self.assertEqual(nk.nakshatra(30 + 5)["name"], "Krittika")              # Krittika runs to 10° Vrishabha
        last = nk.nakshatra(359.9999)
        self.assertEqual((last["name"], last["pada"], last["lord"]), ("Revati", 4, "Mercury"))
        self.assertEqual(nk.nakshatra(-1)["name"], "Revati")                    # normalised like the page

    def test_the_sub_lords_divide_a_nakshatra_by_the_dasha_years(self):
        for k in range(27):
            subs = nk.subs(k)
            self.assertEqual(subs[0][0], nk.ORDER[k % 9])                       # the first sub is the star lord
            self.assertEqual([s for s, _, _ in subs], [nk.ORDER[(k + j) % 9] for j in range(9)])
            self.assertAlmostEqual(subs[0][1], k * nk.NAK_SIZE)
            self.assertAlmostEqual(subs[-1][2], (k + 1) * nk.NAK_SIZE)
            for lord, a, b in subs:
                self.assertAlmostEqual(b - a, nk.YEARS[lord] / 120 * nk.NAK_SIZE)

    def test_the_worked_example(self):
        # 8°08' Mesha: Ashwini pada 3, star lord Ketu; the subs run Ke to 0°47', Ve to 3°00', Su to 3°40', Mo to 4°47',
        # Ma to 5°33', Ra to 7°33', Ju to 9°20' — so the sub lord is Jupiter
        n = nk.nakshatra(8 + 8 / 60)
        self.assertEqual((n["name"], n["pada"], n["lord"], n["sub_lord"]), ("Ashwini", 3, "Ketu", "Jupiter"))
        self.assertEqual(nk.nakshatra(0.5)["sub_lord"], "Ketu")
        self.assertEqual(nk.nakshatra(2.0)["sub_lord"], "Venus")
        self.assertEqual(nk.nakshatra(3.5)["sub_lord"], "Sun")

    def test_a_point_on_a_sub_division_starts_the_next_sub(self):
        for k in (0, 5, 13, 26):
            for lord, a, b in nk.subs(k)[1:]:
                self.assertEqual(nk.nakshatra(a + 1e-7)["sub_lord"], lord)
                self.assertNotEqual(nk.nakshatra(a - 1e-7)["sub_lord"], lord)

    def test_a_point_exactly_on_a_division_starts_the_next_part(self):
        # as for the vargas: a pada, nakshatra or sub begins at its first point (float error put many in the one before)
        for k in range(27):
            for q in range(4):
                n = nk.nakshatra(k * nk.NAK_SIZE + q * nk.PADA_SIZE)
                self.assertEqual((n["index"], n["pada"]), (k + 1, q + 1), (k, q))
            for lord, a, _ in nk.subs(k):
                self.assertEqual(nk.nakshatra(a)["sub_lord"], lord, (k, lord))
        for s in range(12):                       # as typed: degrees in the sign
            for q in range(9):
                n = nk.nakshatra(s * 30 + q * 10 / 3)
                k, p = divmod(s * 9 + q, 4)               # the pada that starts here
                self.assertEqual((n["index"], n["pada"]), (k + 1, p + 1), (s, q))
        self.assertEqual((nk.nakshatra(20.0)["name"], nk.nakshatra(20.0)["pada"]), ("Bharani", 3))
        self.assertEqual((nk.nakshatra(30.0)["name"], nk.nakshatra(30.0)["pada"]), ("Krittika", 2))
        m = nk.nakshatra(30 + 70 / 3)                                           # 23°20' Vrishabha
        self.assertEqual((m["name"], m["pada"], m["deg_in"]), ("Mrigashira", 1, 0.0))
        self.assertEqual(nk.nakshatra(3.3333333333)["pada"], 2)                 # 3°20' typed to ten places
        w = nk.nakshatra(360 - 1e-10)                                           # a hair before 360° is 0°
        self.assertEqual((w["name"], w["pada"], w["deg_in"]), ("Ashwini", 1, 0.0))

    def test_the_cumulative_years_table_the_workbook_uses(self):
        self.assertEqual(nk.CUM[:10], [0, 7, 27, 33, 43, 50, 68, 84, 103, 120])
        self.assertEqual(len(nk.CUM), 18)
        self.assertEqual(nk.CUM[17], 120 + 103)

    def test_the_nakshatras_of_each_rasi(self):
        mesha = nk.rasi_spans(0)
        self.assertEqual([(s["name"], s["lord"], s["padas"]) for s in mesha],
                         [("Ashwini", "Ketu", (1, 4)), ("Bharani", "Venus", (1, 4)), ("Krittika", "Sun", (1, 1))])
        self.assertAlmostEqual(mesha[2]["from"], 80 / 3)
        self.assertAlmostEqual(mesha[2]["to"], 30)
        meena = nk.rasi_spans(11)
        self.assertEqual([(s["name"], s["padas"]) for s in meena],
                         [("Purva Bhadrapada", (4, 4)), ("Uttara Bhadrapada", (1, 4)), ("Revati", (1, 4))])
        self.assertEqual(sum(len(nk.rasi_spans(s)) for s in range(12)), 36)     # 27 + 9 split across two signs

    def test_where_each_nakshatra_lies(self):
        self.assertEqual(nk.span(0), {"from_sign": 0, "from_deg": 0.0, "to_sign": 0, "to_deg": 40 / 3})
        k = nk.span(2)                                                          # Krittika: 26°40' Mesha to 10° Vrishabha
        self.assertEqual((k["from_sign"], k["to_sign"]), (0, 1))
        self.assertAlmostEqual(k["from_deg"], 80 / 3)
        self.assertAlmostEqual(k["to_deg"], 10)
        r = nk.span(26)
        self.assertEqual((r["from_sign"], r["to_sign"]), (11, 11))
        self.assertAlmostEqual(r["to_deg"], 30)


# The 3°20' rows of the user's chart "Stars, starlords and sublords thru southern chart" for Meena, Mesha, Simha and
# Dhanus: (nakshatra, star lord, sub lords). The chart reads "Mo Ma Ke" at 16°40'-20° of Mesha, Simha and Dhanus; the
# subs there are Mo Ma Ra (Ketu's sub is at the end of those Venus nakshatras, 25°53'-26°40').
CHART = {
    11: ["PuBhdP Ju: Mo Ma Ra", "UBhdP Sa: Sa Me", "UBhdP Sa: Me Ke Ve", "UBhdP Sa: Ve Su Mo Ma Ra", "UBhdP Sa: Ra Ju",
         "Revati Me: Me Ke Ve", "Revati Me: Ve Su Mo", "Revati Me: Ma Ra Ju", "Revati Me: Ju Sa"],
    0: ["Aswini Ke: Ke Ve Su", "Aswini Ke: Su Mo Ma Ra", "Aswini Ke: Ra Ju Sa", "Aswini Ke: Sa Me", "Bharani Ve: Ve Su Mo",
        "Bharani Ve: Mo Ma Ra", "Bharani Ve: Ra Ju Sa", "Bharani Ve: Sa Me Ke", "Krittika Su: Su Mo Ma Ra"],
    4: ["Magha Ke: Ke Ve Su", "Magha Ke: Su Mo Ma Ra", "Magha Ke: Ra Ju Sa", "Magha Ke: Sa Me", "PPhal Ve: Ve Su Mo",
        "PPhal Ve: Mo Ma Ra", "PPhal Ve: Ra Ju Sa", "PPhal Ve: Sa Me Ke", "UPhal Su: Su Mo Ma Ra"],
    8: ["Moola Ke: Ke Ve Su", "Moola Ke: Su Mo Ma Ra", "Moola Ke: Ra Ju Sa", "Moola Ke: Sa Me", "PShada Ve: Ve Su Mo",
        "PShada Ve: Mo Ma Ra", "PShada Ve: Ra Ju Sa", "PShada Ve: Sa Me Ke", "UShada Su: Su Mo Ma Ra"],
}


class UsersChart(unittest.TestCase):
    def test_the_sub_lords_in_each_pada(self):
        for sign, rows in CHART.items():
            for q, row in enumerate(rows):
                head, subs = row.split(": ")
                want_lord = head.split()[-1]
                got = nk.pada_rows(sign)[q]
                self.assertEqual(nk.ABBR[got["lord"]], want_lord, (sign, q))
                self.assertEqual(" ".join(nk.ABBR[s] for s in got["subs"]), subs, (sign, q))
                self.assertAlmostEqual(got["from"], q * 10 / 3)


if __name__ == "__main__":
    unittest.main()
