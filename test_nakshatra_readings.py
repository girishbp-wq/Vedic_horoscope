"""Planets in the nakshatras (Navgraha Astrology): the texts, nakshatra_readings.py, the page and the workbook in step.

    python3 -m unittest -v test_nakshatra_readings

The page's engine runs under node and the workbook is recalculated by LibreOffice; each part skips, loudly, without them.
All charts are invented."""
import datetime
import json
import pathlib
import random
import re
import shutil
import subprocess
import tempfile
import unittest

import apply_teacher_slides as a
import build_session23 as b23
import nakshatra as nk
import nakshatra_readings as nr
import navgraha_nakshatra_texts as t
import varga as vg

ROOT = pathlib.Path(__file__).resolve().parent
INDEX = ROOT / "index.html"
RULES = json.loads((ROOT / "session23_rules.json").read_text(encoding="utf-8"))
NODE = shutil.which("node")
SOFFICE = shutil.which("soffice") or shutil.which("libreoffice")
FULL = ["Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra"]
GRAHAS = list(vg.BODIES[1:])


def chart(lagna, lagna_deg, lons):
    return {"lagna": lagna, "lagna_deg": lagna_deg, "signs": {p: int(x // 30) for p, x in lons.items()},
            "degs": {p: x % 30 for p, x in lons.items()}}


def charts(n, seed=26122026):
    """Random charts, half of them crowded into the first six nakshatras, then points exactly on pada boundaries."""
    rng, out = random.Random(seed), []
    for i in range(n):
        top = 80 if i % 2 else 360
        out.append(chart(rng.randrange(12), rng.uniform(0, 29.99), {p: rng.uniform(0, top) for p in GRAHAS}))
    for s in range(12):
        out.append(chart(s, 10 / 3 * (s % 9), {p: s * 30 + 10 / 3 * ((k + s) % 9) for k, p in enumerate(GRAHAS)}))
    return out


def readings(c):
    return nr.placement_readings(RULES, c["lagna"], c["lagna_deg"], c["signs"], c["degs"])


class Texts(unittest.TestCase):
    def test_a_theme_for_each_nakshatra_in_order(self):
        self.assertEqual([r[1] for r in t.THEMES], [n for n, _ in nk.NAKSHATRAS])
        self.assertEqual([r[0] for r in t.THEMES], list(range(1, 28)))

    def test_the_first_six_are_complete(self):
        want = {(n, k, o) for n in FULL for k, o in
                [("about", "")] + [("pada", i) for i in range(1, 5)] + [("planet", p) for p in vg.BODIES] + [("house", h) for h in range(1, 13)]}
        got = [r[:3] for r in t.READINGS]
        self.assertEqual(len(got), 162)
        self.assertEqual(set(got), want)

    def test_every_row_has_a_text_and_its_source(self):
        for r in list(t.THEMES) + list(t.READINGS):
            self.assertTrue(r[-1].startswith("Navgraha Astrology · "), r)
        for r in t.READINGS:
            self.assertTrue(r[3].endswith("."), r)

    def test_nothing_foretells_death_illness_or_crime(self):
        bad = re.compile(r"\b(death|die|dies|fatal|disease|illness|cancer|accident|divorce|infertil\w*|adopt\w*|crimin\w*|"
                         r"prison|widow\w*|suicid\w*|will|always|never|certain\w*)\b", re.I)
        for r in list(t.THEMES) + list(t.READINGS):
            self.assertIsNone(bad.search(" ".join(map(str, r[2:-1]))), r)

    def test_the_rules_file_holds_them(self):
        got = [tuple(r[k] for k in ("nakshatra", "kind", "of", "may_show", "take_care", "check", "source")) for r in RULES["nakshatra_readings"]]
        self.assertEqual(got, t.READINGS)
        self.assertEqual([(r["no"], r["nakshatra"], r["theme"], r["source"]) for r in RULES["nakshatra_themes"]], t.THEMES)

    def test_her_tables_are_untouched(self):
        import make_session23_xlsx as mx
        before = mx.shipped_versions()[-1]
        after = a.apply_navgraha(before)
        self.assertEqual({k: after[k] for k in before}, before)
        self.assertEqual(set(after) - set(before), {"nakshatra_themes", "nakshatra_readings"})


class PythonEngine(unittest.TestCase):
    def test_a_worked_chart(self):
        lons = dict(zip(GRAHAS, [2, 44, 25, 200, 100, 54, 300, 70, 250]))
        got = {r["point"]: r for r in readings(chart(4, 15, lons))}                 # Simha Lagna
        sun = got["Sun"]                                                            # 2° Mesha: Ashwini 1, Mesha again in D9
        self.assertEqual((sun["nakshatra"], sun["pada"], sun["house"], sun["navamsha"], sun["vargottama"]), ("Ashwini", 1, 9, "Mesha", True))
        self.assertEqual(sun["planet"], ["Leadership in care or service, quick decisions and recognition through helping.", "", ""])
        self.assertEqual(sun["house_text"][0], "Specialised higher study and spiritual healing.")
        self.assertEqual(sun["lords"], "Sign lord Mars: 9th house · Star lord Ketu: 5th house · Navamsha lord Mars: 9th house")
        moon = got["Moon"]                                                          # 14° Vrishabha: Rohini 2, its own star
        self.assertEqual((moon["nakshatra"], moon["pada"], moon["vargottama"]), ("Rohini", 2, True))
        self.assertIn("Star lord Moon: itself", moon["lords"])
        self.assertFalse(got["Mars"]["vargottama"])
        self.assertEqual(got["Lagna"]["house"], 1)

    def test_a_nakshatra_with_only_a_theme(self):
        r = {x["point"]: x for x in readings(chart(0, 5, {p: 350.0 for p in GRAHAS}))}["Venus"]
        self.assertEqual((r["nakshatra"], r["full"], r["about"], r["pada_text"]), ("Revati", False, ["", "", ""], ["", "", ""]))
        self.assertTrue(r["theme"])

    def test_no_lagna_leaves_out_houses_and_the_lagna(self):
        c = chart(0, 0, {p: 15.0 for p in GRAHAS})
        got = nr.placement_readings(RULES, None, None, c["signs"], c["degs"])
        self.assertEqual([r["point"] for r in got], GRAHAS)
        self.assertEqual((got[0]["house"], got[0]["house_text"]), (None, ["", "", ""]))
        self.assertEqual(got[0]["lords"], "Sign lord Mars · Star lord Venus · Navamsha lord Sun: itself")

    def test_vargottama_padas_of_the_first_six(self):
        got = {(n["name"], n["pada"]) for q in range(24) for n in [nk.nakshatra(q * 10 / 3 + 1)]
               if vg.varga_sign(q * 10 / 3 + 1, 9) == vg.varga_sign(q * 10 / 3 + 1, 1)}
        self.assertEqual(got, {("Ashwini", 1), ("Rohini", 2)})


class Sheets(unittest.TestCase):
    def workbook(self):
        import openpyxl
        wb = openpyxl.Workbook()
        b23.write_data_sheets(wb, RULES)
        return wb

    def test_round_trip(self):
        got = b23.read_workbook(self.workbook())
        self.assertEqual(got["nakshatra_readings"], RULES["nakshatra_readings"])
        self.assertEqual(got["nakshatra_themes"], RULES["nakshatra_themes"])

    def test_mistakes_are_named_with_their_row(self):
        wb = self.workbook()
        ws = wb["S23_NakshatraReadings"]
        ws["A2"], ws["B3"], ws["C4"], ws["D5"] = "Aswini", "quarter", 9, None
        ws.append([ws.cell(row=10, column=j).value for j in range(1, 8)])
        wb["S23_NakshatraThemes"]["C2"] = None
        with self.assertRaises(SystemExit) as e:
            b23.read_workbook(wb)
        for x in ("S23_NakshatraReadings row 2: Nakshatra 'Aswini'", "S23_NakshatraReadings row 3: Kind 'quarter'",
                  "S23_NakshatraReadings row 4: Of 9", "S23_NakshatraReadings row 5: MayShow is empty",
                  "S23_NakshatraReadings: 2 rows for", "S23_NakshatraThemes row 2: Theme is empty"):
            self.assertIn(x, str(e.exception))


NODE_HARNESS = r"""
const fs = require('fs'), vm = require('vm');
const html = fs.readFileSync(process.argv[1], 'utf8');
const pick = (re, what) => { const m = html.match(re); if (!m) { console.log(JSON.stringify({error: what + ' not found'})); process.exit(0); } return m[0]; };
const src = [
  pick(/const norm360 = [^\n]*\n/, 'norm360'),
  pick(/const NAKSHATRAS = \[[\s\S]*?\n\];/, 'NAKSHATRAS'),
  pick(/const NAK_SIZE[\s\S]*?\nfunction nakshatraOf[\s\S]*?\n}\n/, 'nakshatraOf'),
  pick(/const RASHI = \[[\s\S]*?\n\];/, 'RASHI'),
  pick(/\/\* VARGA-START[\s\S]*?\/\* VARGA-END \*\//, 'VARGA block'),
  pick(/\/\* SESSION23-DATA-START[\s\S]*?\/\* SESSION23-DATA-END \*\//, 'data block'),
  pick(/\/\* NAVGRAHA-START[\s\S]*?\/\* NAVGRAHA-END \*\//, 'NAVGRAHA block'),
].join('\n');
const ctx = vm.createContext({Math});
ctx.ord = n => n + ({1: 'st', 2: 'nd', 3: 'rd'}[n] || 'th');
vm.runInContext(src, ctx);
ctx.__job = JSON.parse(fs.readFileSync(0, 'utf8'));
if (process.argv[2] === 'html') {
  const el = {innerHTML: ''};
  ctx.document = {getElementById: id => id === 'navgrahaBody' ? el : null};
  ctx._esc = t => String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  ctx.s23Src = t => t ? `[${t}]` : '';
  ctx.GLYPH9 = new Proxy({}, {get: () => '*'});
  console.log(JSON.stringify(ctx.__job.map(c => { ctx.__c = c; vm.runInContext('renderNavgrahaSection(__c.sid, __c.lagna)', ctx); return el.innerHTML; })));
} else console.log(vm.runInContext('JSON.stringify(__job.map(c => navgrahaReadings(c.sid, c.lagna)))', ctx));
"""


def run_node(job, *args):
    p = subprocess.run([NODE, "-e", NODE_HARNESS, str(INDEX), *args], input=json.dumps(job), capture_output=True, text=True,
                       encoding="utf-8", timeout=120)
    assert p.returncode == 0, p.stderr[-800:]
    out = json.loads(p.stdout)
    assert "error" not in out, out
    return out


@unittest.skipUnless(NODE, "node not installed")
class PageEngine(unittest.TestCase):
    def test_equals_python(self):
        cs = charts(300)
        lon = lambda c, p: c["signs"][p] * 30 + c["degs"][p]
        job = [{"sid": {p: lon(c, p) for p in GRAHAS}, "lagna": c["lagna"] * 30 + c["lagna_deg"]} for c in cs]
        job += [dict(j, lagna=None) for j in job[:20]]
        want = [readings(c) for c in cs] + [nr.placement_readings(RULES, None, None, c["signs"], c["degs"]) for c in cs[:20]]
        got = run_node(job)
        self.assertEqual(len(got), len(want))
        for i, (g, w) in enumerate(zip(got, want)):
            self.assertEqual(g, w, i)

    def test_what_the_section_shows(self):
        lons = dict(zip(GRAHAS, [2, 44, 25, 200, 100, 54, 300, 70, 350]))              # the Sun in Ashwini, Ketu in Revati
        full, no_lagna = run_node([{"sid": lons, "lagna": 135}, {"sid": lons, "lagna": None}], "html")
        card = lambda h, p: h.split(f'data-point="{p}"')[1].split('<div class="nav-card"')[0]
        self.assertEqual((full.count('class="nav-card"'), no_lagna.count('class="nav-card"')), (10, 9))
        for h in (full, no_lagna):
            self.assertNotRegex(h, r"undefined|null|NaN")
            self.assertIn("not predictions", h)
            self.assertIn("Navgraha Astrology course", h)
        sun, ketu = card(full, "Sun"), card(full, "Ketu")
        for x in ("Ashwini pada 1", "9th house", "vargottama", "Leadership in care or service", "[Navgraha Astrology · Lecture 1, Ashwini]"):
            self.assertIn(x, sun)
        here = sun.split("Sun here:")[1].split("</li>")[0]
        self.assertNotRegex(here, "Take care|Check")                                    # the lecture gives none for the Sun
        self.assertIn("Safe completion", ketu)
        self.assertNotIn("<li>", ketu)                                                  # theme only: no empty headings
        self.assertNotIn("house", card(no_lagna, "Sun").split("Lords to weigh")[1])

    def test_the_section_and_its_block_are_there_once(self):
        page = INDEX.read_text(encoding="utf-8")
        for x in ("/* NAVGRAHA-START", "/* NAVGRAHA-END */", 'id="navgrahaBody"', "function renderNavgrahaSection("):
            self.assertEqual(page.count(x), 1, x)


@unittest.skipUnless(SOFFICE, "LibreOffice not installed")
class ExcelEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import openpyxl
        import make_session23_xlsx as mx
        from test_session23_cross_impl import _lo_recalc
        cls.mx, cls.tmp = mx, tempfile.TemporaryDirectory()
        tmp = pathlib.Path(cls.tmp.name)
        base = tmp / "base.xlsx"
        mx.build_workbook(base)
        slim = openpyxl.load_workbook(base)                   # the sheets these formulas read; the others only cost time
        needed = {"S23_Chart", "S23_Varga_Calc", "S23_Ref_Calc", "S23_Nakshatra_Calc", "S23_NakshatraThemes", "S23_NakshatraReadings"}
        for name in set(slim.sheetnames) - needed:
            del slim[name]
        slim.save(base)
        cls.cases, paths = charts(6), []
        (tmp / "in").mkdir()
        (tmp / "out").mkdir()
        for i, c in enumerate(cls.cases):
            wb = openpyxl.load_workbook(base)
            mx.set_inputs(wb, dict(c, birth=datetime.datetime(1990, 1, 1)), datetime.datetime(2026, 12, 26))
            f = tmp / "in" / f"n{i:02d}.xlsx"
            wb.save(f)
            paths.append(f)
        _lo_recalc(paths, tmp / "out")
        cls.books = [openpyxl.load_workbook(tmp / "out" / p.name, data_only=True) for p in paths]

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_equals_python(self):
        for i, (c, wb) in enumerate(zip(self.cases, self.books)):
            got = self.mx.nakshatra_from_sheet(wb["S23_Nakshatra_Calc"])
            want = [{k: v for k, v in r.items() if k in got[0]} for r in readings(c)]
            for g, w in zip(got, want):
                self.assertEqual(g, w, i)
            self.assertEqual(len(got), 10)


if __name__ == "__main__":
    unittest.main()
