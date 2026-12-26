"""Planets in the signs (Navgraha Astrology): the texts, sign_readings.py, the page and the workbook in step.

    python3 -m unittest -v test_sign_readings

The page's engine runs under node and the workbook is recalculated by LibreOffice; each part skips, loudly, without them.
All charts are invented."""
import datetime
import json
import pathlib
import re
import subprocess
import tempfile
import unittest

import apply_teacher_slides as a
import build_session23 as b23
import navgraha_sign_texts as t
import sign_readings as sr
import varga as vg
from test_page_fixes import needs_browser, run_page
from test_nakshatra_readings import GRAHAS, INDEX, NODE, NODE_HARNESS, RULES, SOFFICE, chart, charts

RASHI = [r["sanskrit"] for r in RULES["reference"]["RASHI"]]
LORDS = [r["lord"] for r in RULES["reference"]["RASHI"]]
FIELDS = ("planet", "rashi", "theme", "strengths", "take_care", "best_use", "source")


def readings(c):
    return sr.sign_readings(RULES, c["lagna"], c["signs"])


class Texts(unittest.TestCase):
    def test_every_point_in_every_sign_and_every_graha_for_every_lagna(self):
        self.assertEqual([r[:2] for r in t.READINGS], [(p, s) for s in RASHI for p in vg.BODIES])
        self.assertEqual([r[:2] for r in t.ROLES], [(s, p) for s in RASHI for p in GRAHAS[:7]])
        self.assertEqual({r[2] for r in t.ROLES}, set(b23.LAGNA_ROLES))
        self.assertEqual((RASHI, t.ROLE_NAMES), (b23.RASHI_SANSKRIT, b23.LAGNA_ROLES))

    def test_only_the_grahas_in_vrishaba_have_no_best_use(self):
        self.assertEqual([r[:2] for r in t.READINGS if not r[5]], [(p, "Vrishaba") for p in GRAHAS])
        for r in t.READINGS:
            self.assertTrue(all(r[2:5]), r)
            self.assertTrue(r[-1].startswith("Navgraha Astrology · Pre-reads 2, p"), r)
            for x in r[2:6]:
                self.assertFalse(x.endswith("."), r)                       # the page adds the full stop
                self.assertTrue(not x or x[0].isupper(), r)

    def test_nothing_foretells_death_illness_or_crime(self):
        bad = re.compile(r"\b(death|die|dies|fatal|disease|illness|cancer|accident\w*|addict\w*|scandal\w*|divorce|crimin\w*|prison|"
                         r"suicid\w*|will (be|have|bring|give|get|become|lead)|always|never|certain\w*)\b", re.I)
        for r in t.READINGS:
            self.assertIsNone(bad.search(" ".join(r[2:6])), r)

    def test_the_lagna_table_agrees_with_the_houses_ruled(self):
        # the course's rule: a trikona lord is helpful, or mixed when it also rules a dusthana; no other lord is helpful
        for lagna, p, role, _ in t.ROLES:
            owns = {(i - RASHI.index(lagna)) % 12 + 1 for i, x in enumerate(LORDS) if x == p}
            if owns & {1, 5, 9}:
                self.assertIn(role, ("helpful", "mixed"), (lagna, p))
                if role == "mixed":
                    self.assertTrue(owns & {6, 8, 12}, (lagna, p))
            else:
                self.assertNotEqual(role, "helpful", (lagna, p))

    def test_the_rules_file_holds_them_and_the_rest_is_untouched(self):
        import make_session23_xlsx as mx
        self.assertEqual([tuple(r[k] for k in FIELDS) for r in RULES["sign_readings"]], t.READINGS)
        self.assertEqual([tuple(r[k] for k in ("lagna", "planet", "role", "source")) for r in RULES["lagna_roles"]], t.ROLES)
        before = mx.shipped_versions()[-1]
        after = a.apply_navgraha_signs(before)
        self.assertEqual({k: after[k] for k in before}, before)
        self.assertEqual(set(after) - set(before), {"sign_readings", "lagna_roles"})


class PythonEngine(unittest.TestCase):
    def test_a_worked_chart(self):
        got = {r["point"]: r for r in readings(chart(1, 5, dict(zip(GRAHAS, [2, 100, 44, 10, 250, 15, 300, 70, 250]))))}   # Vrishaba Lagna
        mars = got["Mars"]
        self.assertEqual((mars["sign"], mars["house"], mars["role"], mars["rules"]), ("Vrishaba", 1, "difficult", "rules the 7th and 12th houses"))
        self.assertEqual((mars["lord"], mars["best_use"]), ("Venus: 12th house", ""))
        self.assertEqual((got["Moon"]["rules"], got["Moon"]["lord"]), ("rules the 3rd house", "Moon: itself"))
        self.assertEqual((got["Saturn"]["role"], got["Saturn"]["rules"]), ("helpful", "rules the 9th and 10th houses"))
        self.assertEqual((got["Rahu"]["role"], got["Rahu"]["rules"], got["Lagna"]["role"]), ("", "", ""))
        self.assertEqual(got["Lagna"]["theme"], "Stability, value, nourishment and comfort")

    def test_no_lagna_leaves_out_houses_and_roles(self):
        got = sr.sign_readings(RULES, None, {p: 0 for p in GRAHAS})
        self.assertEqual([r["point"] for r in got], GRAHAS)
        self.assertEqual({(r["house"], r["role"], r["rules"]) for r in got}, {(None, "", "")})
        self.assertEqual((got[0]["lord"], got[2]["lord"]), ("Mars", "Mars: itself"))


class Sheets(unittest.TestCase):
    def workbook(self):
        import openpyxl
        wb = openpyxl.Workbook()
        b23.write_data_sheets(wb, RULES)
        return wb

    def test_round_trip(self):
        got = b23.read_workbook(self.workbook())
        self.assertEqual((got["sign_readings"], got["lagna_roles"]), (RULES["sign_readings"], RULES["lagna_roles"]))

    def test_mistakes_are_named_with_their_row(self):
        wb = self.workbook()
        wb["S23_SignReadings"]["B2"], wb["S23_SignReadings"]["C3"] = "Aries", None
        wb["S23_LagnaRoles"]["C2"], wb["S23_LagnaRoles"]["B3"] = "good", "Rahu"
        with self.assertRaises(SystemExit) as e:
            b23.read_workbook(wb)
        for x in ("S23_SignReadings row 2: Rashi 'Aries'", "S23_SignReadings row 3: Theme is empty", "no row for Lagna in Mesha",
                  "S23_LagnaRoles row 2: Role 'good'", "S23_LagnaRoles row 3: Planet 'Rahu'", "no row for Moon for Mesha Lagna"):
            self.assertIn(x, str(e.exception))


HARNESS = (NODE_HARNESS.replace(r"pick(/\/\* NAVGRAHA-START[\s\S]*?\/\* NAVGRAHA-END \*\//, 'NAVGRAHA block')",
                                r"pick(/\/\* NAVSIGNS-START[\s\S]*?\/\* NAVSIGNS-END \*\//, 'NAVSIGNS block')")
           .replace("navgrahaBody", "navSignsBody").replace("renderNavgrahaSection", "renderNavSignsSection")
           .replace("navgrahaReadings", "navSignReadings"))


def run_node(job, *args):
    p = subprocess.run([NODE, "-e", HARNESS, str(INDEX), *args], input=json.dumps(job), capture_output=True, text=True,
                       encoding="utf-8", timeout=120)
    assert p.returncode == 0, p.stderr[-800:]
    out = json.loads(p.stdout)
    assert "error" not in out, out
    return out


@unittest.skipUnless(NODE, "node not installed")
class PageEngine(unittest.TestCase):
    def test_equals_python(self):
        cs = charts(300)
        job = [{"sid": {p: c["signs"][p] * 30 + c["degs"][p] for p in GRAHAS}, "lagna": c["lagna"] * 30 + c["lagna_deg"]} for c in cs]
        job += [dict(j, lagna=None) for j in job[:20]]
        want = [readings(c) for c in cs] + [sr.sign_readings(RULES, None, c["signs"]) for c in cs[:20]]
        got = run_node(job)
        self.assertEqual(len(got), len(want))
        for i, (g, w) in enumerate(zip(got, want)):
            self.assertEqual(g, w, i)

    def test_what_the_section_shows(self):
        lons = dict(zip(GRAHAS, [2, 100, 44, 10, 250, 15, 300, 70, 250]))
        full, no_lagna = run_node([{"sid": lons, "lagna": 35}, {"sid": lons, "lagna": None}], "html")
        card = lambda h, p: h.split(f'data-point="{p}"')[1].split('<div class="nav-sign-card"')[0]
        self.assertEqual((full.count('class="nav-sign-card"'), no_lagna.count('class="nav-sign-card"')), (10, 9))
        for h in (full, no_lagna):
            self.assertNotRegex(h, r"undefined|null|NaN|\.\.")
            self.assertIn("not predictions", h)
            self.assertIn("Navgraha Astrology course", h)
        for x in ("For Vrishaba Lagna", "<strong>Helpful:</strong> Mercury, Saturn<", "(depends on placement and strength): Sun, Venus<",
                  "<strong>Difficult:</strong> Moon, Mars, Jupiter<", "Pre-reads 1, p.21"):
            self.assertIn(x, full)
        self.assertIn("difficult (rules the 7th and 12th houses)", card(full, "Mars"))
        self.assertNotIn("Best use", card(full, "Mars"))                            # the pre-reads give none in Vrishaba
        self.assertIn("Best use", card(full, "Sun"))
        self.assertIn("Lesson", card(full, "Lagna"))
        self.assertNotIn("Vrishaba Lagna", card(full, "Rahu"))
        self.assertNotRegex(no_lagna, r"nav-lagna-roles|\d(st|nd|rd|th) house")

    @needs_browser
    def test_it_is_on_the_summary_tab_after_the_planets_in_nakshatras(self):
        got = run_page("""
            await setBirth('1990-01-01', '10:30');
            await pickCity('Mumbai');
            await generate();
            await page.click('#reportNav button:has-text("Summary")');
            return await page.evaluate(() => {
              const sec = id => document.getElementById(id).closest('details'), signs = sec('navSignsBody');
              return {tab: document.querySelector('#reportNav button.active').textContent, shown: signs.offsetParent !== null,
                      after: signs.previousElementSibling === sec('navgrahaBody'),
                      cards: signs.querySelectorAll('.nav-sign-card').length};
            });
        """)
        self.assertEqual(got, {"tab": "Summary", "shown": True, "after": True, "cards": 10})

    def test_the_section_and_its_block_are_there_once(self):
        page = INDEX.read_text(encoding="utf-8")
        for x in ("/* NAVSIGNS-START", "/* NAVSIGNS-END */", 'id="navSignsBody"', "function renderNavSignsSection("):
            self.assertEqual(page.count(x), 1, x)


@unittest.skipUnless(SOFFICE, "LibreOffice not installed")
class ExcelEngine(unittest.TestCase):
    def test_equals_python(self):
        import openpyxl
        import make_session23_xlsx as mx
        from test_session23_cross_impl import _lo_recalc
        with tempfile.TemporaryDirectory() as d:
            tmp = pathlib.Path(d)
            base = tmp / "base.xlsx"
            mx.build_workbook(base)
            slim = openpyxl.load_workbook(base)               # the sheets these formulas read; the others only cost time
            needed = {"S23_Chart", "S23_Varga_Calc", "S23_Ref_Calc", "S23_Sign_Calc", "S23_SignReadings", "S23_LagnaRoles"}
            for name in set(slim.sheetnames) - needed:
                del slim[name]
            slim.save(base)
            cases, paths = charts(6), []                      # 18 charts; the last 12 have each sign as the Lagna
            (tmp / "in").mkdir()
            (tmp / "out").mkdir()
            for i, c in enumerate(cases):
                wb = openpyxl.load_workbook(base)
                mx.set_inputs(wb, dict(c, birth=datetime.datetime(1990, 1, 1)), datetime.datetime(2026, 12, 26))
                paths.append(tmp / "in" / f"n{i:02d}.xlsx")
                wb.save(paths[-1])
            _lo_recalc(paths, tmp / "out")
            for i, (c, p) in enumerate(zip(cases, paths)):
                wb = openpyxl.load_workbook(tmp / "out" / p.name, data_only=True)
                self.assertEqual(mx.signs_from_sheet(wb["S23_Sign_Calc"]), readings(c), i)


if __name__ == "__main__":
    unittest.main()
