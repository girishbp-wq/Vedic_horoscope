#!/usr/bin/env python3
"""Dhana Yoga and the kinds of Parivartana in the workbook (S23_StdYoga_Calc) equal readable_rules.py.

    python3 -m unittest -v test_standard_yogas

The page is compared with the same Python in test_readable_report.py, so the three agree. All charts are invented."""
import datetime
import pathlib
import random
import tempfile
import unittest

import bhava_rules as br
import readable_rules as rd
from test_nakshatra_readings import GRAHAS, RULES, SOFFICE

OWNER = [r["lord"] for r in RULES["reference"]["RASHI"]]
BIRTH, NOW = datetime.datetime(1990, 1, 1), datetime.datetime(2026, 12, 27)


def chart(lagna, signs):
    return {"lagna": lagna, "lagna_deg": 10, "signs": signs, "degs": {p: 12.0 for p in GRAHAS}, "birth": BIRTH}


def charts():
    """Twenty random charts, then every Lagna with two of its lords in each other's signs (the pairs vary)."""
    rng = random.Random(27122026)
    anywhere = lambda: {p: rng.randrange(12) for p in GRAHAS}
    out = [chart(rng.randrange(12), anywhere()) for _ in range(20)]
    for lagna in range(12):
        for step in (1, 4, 5):
            a, b = lagna, (lagna + step + rng.randrange(6)) % 12
            if OWNER[a] == OWNER[b]:
                b = (b + 1) % 12
            out.append(chart(lagna, {**anywhere(), OWNER[a]: b, OWNER[b]: a}))
    # the 3rd and 5th lords, and three exchanges at once, for an Aries Lagna
    out.append(chart(0, {**anywhere(), "Mercury": 4, "Sun": 2}))
    out.append(chart(0, {"Sun": 8, "Jupiter": 4, "Mars": 1, "Venus": 0, "Moon": 9, "Saturn": 3, "Mercury": 6, "Rahu": 5, "Ketu": 11}))
    return out


@unittest.skipUnless(SOFFICE, "LibreOffice is needed for the Excel check")
class ExcelEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import openpyxl
        import make_session23_xlsx as mx
        from test_session23_cross_impl import _lo_recalc
        cls.mx, cls.cases = mx, charts()
        with tempfile.TemporaryDirectory() as d:
            tmp = pathlib.Path(d)
            base = tmp / "base.xlsx"
            mx.build_workbook(base)
            slim = openpyxl.load_workbook(base)                   # the sheets these formulas read; the others only cost time
            for name in set(slim.sheetnames) - {"S23_Chart", "S23_Ref_Calc", "S23_StdYoga_Calc"}:
                del slim[name]
            slim.save(base)
            (tmp / "in").mkdir()
            (tmp / "out").mkdir()
            paths = []
            for i, c in enumerate(cls.cases):
                wb = openpyxl.load_workbook(base)
                mx.set_inputs(wb, c, NOW)
                paths.append(tmp / "in" / f"y{i:02d}.xlsx")
                wb.save(paths[-1])
            _lo_recalc(paths, tmp / "out")
            cls.sheets = []
            for p in paths:
                wb = openpyxl.load_workbook(tmp / "out" / p.name, data_only=True)
                cls.sheets.append(wb["S23_StdYoga_Calc"])

    def each(self):
        for i, (c, ws) in enumerate(zip(self.cases, self.sheets)):
            ctx = br.context(c["lagna"], c["signs"])
            yield i, ws, rd.dhana(RULES, ctx), rd.parivartana(RULES, ctx)

    def test_equals_python(self):
        ways, kinds, none = set(), set(), 0
        for i, ws, dhana, exchange in self.each():
            got = self.mx.std_yogas_from_sheet(ws)
            self.assertEqual(got["dhana"], dhana, i)
            self.assertEqual(got["parivartana"], sorted(exchange, key=lambda x: x["houses"]), i)
            ways |= {h for d in dhana for h in d["how"]}
            kinds |= {x["kind"] for x in exchange}
            none += not dhana
        self.assertEqual(ways, {"conjunction", "mutual aspect", "exchange"})       # every case was met
        self.assertEqual(kinds, {"Dainya", "Khala", "Mahā"})
        self.assertTrue(none)

    def test_the_two_lines_at_the_top(self):
        for i, ws, dhana, exchange in self.each():
            top, second = ws[self.mx.STDY_DHANA_CELL].value, ws[self.mx.STDY_PARI_CELL].value
            self.assertEqual(top, "; ".join(f"{d['a']} and {d['b']} ({', '.join(d['how'])})" for d in dhana) or "Not formed", i)
            for x in exchange:
                self.assertIn(f"{x['a']} and {x['b']}: houses {x['houses'][0]} and {x['houses'][1]} ({x['kind']})", second, i)
            self.assertEqual(len(exchange), 0 if second == "Not formed" else second.count(";") + 1, i)

    def test_it_says_the_rules_are_not_hers(self):
        self.assertIn("not from her classes", self.sheets[0]["A2"].value)


if __name__ == "__main__":
    unittest.main()
