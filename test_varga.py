"""Unit tests for varga.py, Parāśara's sixteen divisional charts (run: python3 -m unittest -v test_varga).

The expected values are written the classical way (BPHS ch. 6), not copied from varga.py's formulas: the Navāṁśa
by element, the Bhāṁśa and Navāṁśa against the continuous count, and the Triṁśāṁśa by its planets' signs."""
import random
import unittest

import varga as vg

A, TA, GE, CN, LE, VI, LI, SC, SG, CP, AQ, PI = range(12)
ODD = (A, GE, LE, LI, SG, AQ)            # Vedic odd signs: Aries, Gemini, Leo, ...
FIRE, EARTH, AIR, WATER = (A, LE, SG), (TA, VI, CP), (GE, LI, AQ), (CN, SC, PI)
MOVABLE, FIXED, DUAL = (A, CN, LI, CP), (TA, LE, SC, AQ), (GE, VI, SG, PI)


def lon(sign, deg):
    return sign * 30 + deg


def mid(n, p):
    """The middle of part p (of n equal parts) in degrees within the sign."""
    return (p + 0.5) * 30 / n


class TheSixteen(unittest.TestCase):
    def test_sixteen_vargas_in_parashara_order(self):
        self.assertEqual([v["n"] for v in vg.VARGAS], [1, 2, 3, 4, 7, 9, 10, 12, 16, 20, 24, 27, 30, 40, 45, 60])
        self.assertEqual([v["code"] for v in vg.VARGAS], [f"D{v['n']}" for v in vg.VARGAS])
        self.assertEqual(vg.VARGAS[5]["name"], "Navāṁśa")
        self.assertEqual(vg.VARGAS[6]["name"], "Daśāṁśa")
        for v in vg.VARGAS:
            self.assertTrue(v["name"] and v["rule"], v)

    def test_an_unknown_division_is_refused(self):
        for n in (0, 5, 8, 11, 108):
            with self.assertRaises(ValueError):
                vg.varga_sign(10.0, n)


class SpecChecks(unittest.TestCase):
    def test_navamsa_verification_case(self):
        # 0° Aries -> Aries, 3°20' -> Taurus, 6°40' -> Gemini
        self.assertEqual(vg.varga_sign(0.0, 9), A)
        self.assertEqual(vg.varga_sign(3 + 20 / 60, 9), TA)
        self.assertEqual(vg.varga_sign(6 + 40 / 60, 9), GE)

    def test_odd_signs_are_aries_gemini_leo_not_the_odd_indexes(self):
        self.assertEqual([s for s in range(12) if vg.is_odd(s)], list(ODD))
        self.assertEqual(vg.varga_sign(lon(A, 1), 10), A)        # odd: the Daśāṁśa starts from the sign itself
        self.assertEqual(vg.varga_sign(lon(TA, 1), 10), CP)      # even: from the 9th, Capricorn

    def test_rasi_is_the_sign(self):
        for s in range(12):
            for d in (0.0, 12.3, 29.99):
                self.assertEqual(vg.varga_sign(lon(s, d), 1), s)


class EqualParts(unittest.TestCase):
    def parts(self, sign, n):
        return [vg.varga_sign(lon(sign, mid(n, p)), n) for p in range(n)]

    def test_hora_sun_and_moon(self):
        for s in range(12):
            self.assertEqual(self.parts(s, 2), [LE, CN] if s in ODD else [CN, LE], s)

    def test_drekkana_1st_5th_9th(self):
        self.assertEqual(self.parts(A, 3), [A, LE, SG])
        self.assertEqual(self.parts(TA, 3), [TA, VI, CP])
        self.assertEqual(self.parts(PI, 3), [PI, CN, SC])

    def test_chaturthamsa_1st_4th_7th_10th(self):
        self.assertEqual(self.parts(A, 4), [A, CN, LI, CP])
        self.assertEqual(self.parts(VI, 4), [VI, SG, PI, GE])

    def test_saptamsa_odd_from_itself_even_from_the_7th(self):
        for s in range(12):
            first = s if s in ODD else (s + 6) % 12
            self.assertEqual(self.parts(s, 7), [(first + p) % 12 for p in range(7)], s)
        self.assertEqual(self.parts(TA, 7)[0], SC)

    def test_navamsa_by_element(self):
        # BPHS: fire signs from Aries, earth from Capricorn, air from Libra, water from Cancer
        first = {**{s: A for s in FIRE}, **{s: CP for s in EARTH}, **{s: LI for s in AIR}, **{s: CN for s in WATER}}
        for s in range(12):
            self.assertEqual(self.parts(s, 9), [(first[s] + p) % 12 for p in range(9)], s)

    def test_navamsa_and_bhamsa_equal_the_continuous_count(self):
        # these two classical charts happen to run on unbroken through the zodiac: floor(lon * n / 30) mod 12
        rng = random.Random(9)
        for _ in range(3000):
            x = rng.uniform(0, 360)
            for n in (9, 27):
                self.assertEqual(vg.varga_sign(x, n), int(x * n // 30) % 12, (x, n))

    def test_dasamsa_odd_from_itself_even_from_the_9th(self):
        for s in range(12):
            first = s if s in ODD else (s + 8) % 12
            self.assertEqual(self.parts(s, 10), [(first + p) % 12 for p in range(10)], s)

    def test_dvadasamsa_from_the_sign_itself(self):
        self.assertEqual(self.parts(A, 12), list(range(12)))
        self.assertEqual(self.parts(PI, 12)[-1], AQ)

    def test_by_quality(self):
        # D16 and D45: movable Aries, fixed Leo, dual Sagittarius; D20: movable Aries, fixed Sagittarius, dual Leo
        for n, starts in ((16, (A, LE, SG)), (20, (A, SG, LE)), (45, (A, LE, SG))):
            for group, first in zip((MOVABLE, FIXED, DUAL), starts):
                for s in group:
                    self.assertEqual(self.parts(s, n), [(first + p) % 12 for p in range(n)], (n, s))

    def test_by_odd_and_even(self):
        # D24: odd Leo, even Cancer; D40: odd Aries, even Libra
        for n, (odd, even) in ((24, (LE, CN)), (40, (A, LI))):
            for s in range(12):
                first = odd if s in ODD else even
                self.assertEqual(self.parts(s, n), [(first + p) % 12 for p in range(n)], (n, s))

    def test_bhamsa_by_element(self):
        first = {**{s: A for s in FIRE}, **{s: CN for s in EARTH}, **{s: LI for s in AIR}, **{s: CP for s in WATER}}
        for s in range(12):
            self.assertEqual(self.parts(s, 27), [(first[s] + p) % 12 for p in range(27)], s)


class SpecialCharts(unittest.TestCase):
    def test_trimsamsa_odd_signs(self):
        # Mars 5°, Saturn 5°, Jupiter 8°, Mercury 7°, Venus 5°: their odd signs Aries, Aquarius, Sagittarius, Gemini, Libra
        for s in ODD:
            got = [vg.varga_sign(lon(s, d), 30) for d in (0, 4.99, 5, 9.99, 10, 17.99, 18, 24.99, 25, 29.99)]
            self.assertEqual(got, [A, A, AQ, AQ, SG, SG, GE, GE, LI, LI], s)

    def test_trimsamsa_even_signs(self):
        # reversed: Venus 5°, Mercury 7°, Jupiter 8°, Saturn 5°, Mars 5°: their even signs Taurus, Virgo, Pisces, Capricorn, Scorpio
        for s in range(12):
            if s in ODD:
                continue
            got = [vg.varga_sign(lon(s, d), 30) for d in (0, 4.99, 5, 11.99, 12, 19.99, 20, 24.99, 25, 29.99)]
            self.assertEqual(got, [TA, TA, VI, VI, PI, PI, CP, CP, SC, SC], s)

    def test_shashtyamsa_doubled_degree(self):
        for s in range(12):
            self.assertEqual(vg.varga_sign(lon(s, 0.2), 60), s)
            self.assertEqual(vg.varga_sign(lon(s, 0.5), 60), (s + 1) % 12)
            self.assertEqual(vg.varga_sign(lon(s, 5.9), 60), (s + 11) % 12)
            self.assertEqual(vg.varga_sign(lon(s, 6.0), 60), s)               # 2 x 6 = 12, remainder 0
            self.assertEqual(vg.varga_sign(lon(s, 29.75), 60), (s + 11) % 12)  # 59 mod 12 = 11

    def test_shashtyamsa_counts_every_half_degree(self):
        for s in range(12):
            for k in range(60):
                self.assertEqual(vg.varga_sign(lon(s, k / 2 + 0.25), 60), (s + k % 12) % 12, (s, k))


class Boundaries(unittest.TestCase):
    def test_longitudes_are_normalised(self):
        for x in (0.0, 13.7, 211.4, 359.9):
            for n in vg.DIVISIONS:
                self.assertEqual(vg.varga_sign(x + 360, n), vg.varga_sign(x, n), (x, n))
                self.assertEqual(vg.varga_sign(x - 720, n), vg.varga_sign(x, n), (x, n))
        self.assertEqual(vg.varga_sign(360.0, 9), A)
        self.assertEqual(vg.varga_sign(-10.0, 1), PI)

    def test_thirty_degrees_starts_the_next_sign(self):
        self.assertEqual(vg.varga_sign(30.0, 1), TA)
        self.assertEqual(vg.varga_sign(30.0, 9), CP)      # Taurus, fixed: from the 9th
        self.assertEqual(vg.varga_sign(90.0, 9), CN)      # Cancer, movable: itself

    def test_a_point_on_a_division_starts_the_next_part(self):
        for n in (3, 4, 7, 9, 10, 12, 16, 20, 24, 27, 40, 45, 60):
            for p in range(1, n):
                d = p * 30 / n
                self.assertEqual(vg.varga_sign(lon(LE, d), n), vg.varga_sign(lon(LE, d + 1e-6), n), (n, p))
                self.assertNotEqual(vg.varga_sign(lon(LE, d), n), vg.varga_sign(lon(LE, d - 1e-6), n), (n, p))

    def test_the_last_moment_of_a_sign_stays_in_its_last_part(self):
        for n in vg.DIVISIONS:
            self.assertEqual(vg.varga_sign(lon(VI, 29.9999999), n), vg.varga_sign(lon(VI, 29.99), n), n)


class Charts(unittest.TestCase):
    LONS = {"Lagna": 133.3, "Sun": 11.8, "Moon": 346.9, "Mars": 27.2, "Mercury": 12.3, "Jupiter": 122.4,
            "Venus": 356.9, "Saturn": 354.5, "Rahu": 354.5, "Ketu": 174.5}

    def test_signs_and_whole_sign_houses_from_the_varga_lagna(self):
        c = vg.varga_chart(self.LONS, 9)
        self.assertEqual(c["lagna"], vg.varga_sign(133.3, 9))
        for b in vg.BODIES:
            self.assertEqual(c["signs"][b], vg.varga_sign(self.LONS[b], 9), b)
            self.assertEqual(c["houses"][b], (c["signs"][b] - c["lagna"]) % 12 + 1, b)
        self.assertEqual(c["houses"]["Lagna"], 1)

    def test_rasi_chart_is_the_birth_chart(self):
        c = vg.varga_chart(self.LONS, 1)
        self.assertEqual(c["lagna"], LE)
        self.assertEqual(c["signs"]["Moon"], PI)
        self.assertEqual(c["houses"]["Moon"], 8)

    def test_without_a_lagna_there_are_signs_but_no_houses(self):
        lons = {k: v for k, v in self.LONS.items() if k != "Lagna"}
        c = vg.varga_chart(lons, 10)
        self.assertIsNone(c["lagna"])
        self.assertEqual(c["houses"], {})
        self.assertEqual(set(c["signs"]), set(vg.BODIES) - {"Lagna"})

    def test_all_vargas_table(self):
        t = vg.all_vargas(self.LONS)
        self.assertEqual(list(t), [v["code"] for v in vg.VARGAS])
        for v in vg.VARGAS:
            self.assertEqual(t[v["code"]], {b: vg.varga_sign(self.LONS[b], v["n"]) for b in vg.BODIES})


if __name__ == "__main__":
    unittest.main()
