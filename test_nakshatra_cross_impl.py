"""The page's star and sub lords (index.html, NAKSHATRA-KP block) must agree with nakshatra.py.

    python3 -m unittest -v test_nakshatra_cross_impl

The page's nakshatraOf, daśā constants and NAKSHATRA-KP block run under node and are compared with Python; the
Graha Placements table, the Janma Nakṣatra section and the reference table of the 27 nakṣatras are then read in
headless Chromium. Skips, loudly, without node or playwright."""
import json
import os
import pathlib
import random
import re
import shutil
import subprocess
import unittest

import nakshatra as nk
import varga as vg

ROOT = pathlib.Path(__file__).resolve().parent
INDEX = ROOT / "index.html"
NODE, NPM = shutil.which("node"), shutil.which("npm")
RASHI = [r["sanskrit"] for r in json.loads((ROOT / "session23_rules.json").read_text(encoding="utf-8"))["reference"]["RASHI"]]

NODE_HARNESS = r"""
const fs = require('fs'), vm = require('vm');
const html = fs.readFileSync(process.argv[1], 'utf8');
const pick = (re, what) => { const m = html.match(re); if (!m) { console.log(JSON.stringify({error: what + ' not found'})); process.exit(0); } return m[0]; };
const src = [
  pick(/const norm360 = [^\n]*\n/, 'norm360'),
  pick(/const NAKSHATRAS = \[[\s\S]*?\n\];/, 'NAKSHATRAS'),
  pick(/const NAK_SIZE[\s\S]*?\nfunction nakshatraOf[\s\S]*?\n}\n/, 'nakshatraOf'),   // NAK_EPS lies between them
  pick(/const VORDER = [^\n]*\n/, 'VORDER'),
  pick(/const VYEARS = [^\n]*\n/, 'VYEARS'),
  pick(/\/\* NAKSHATRA-KP-START[\s\S]*?\/\* NAKSHATRA-KP-END \*\//, 'NAKSHATRA-KP block'),
].join('\n');
const ctx = vm.createContext({Math});
vm.runInContext(src, ctx);
const job = JSON.parse(fs.readFileSync(0, 'utf8'));
ctx.__job = job;
console.log(vm.runInContext(`JSON.stringify({
  points: __job.lons.map(x => { const n = nakshatraOf(x); return [n.index, n.pada, n.lord, kpSubLord(x)]; }),
  spans: Array.from({length: 27}, (_, k) => nakshatraSpan(k)),
  cum: KP_CUM,
})`, ctx));
"""


def run_engine(lons):
    p = subprocess.run([NODE, "-e", NODE_HARNESS, str(INDEX)], input=json.dumps({"lons": lons}), capture_output=True,
                       text=True, timeout=120)
    assert p.returncode == 0, p.stderr[-800:]
    out = json.loads(p.stdout)
    assert "error" not in out, out
    return out


def test_longitudes():
    rng = random.Random(16_12_2026)
    lons = [rng.uniform(0, 360) for _ in range(3000)] + [0.0, 359.999999, -0.5, 365.0]
    for k in range(27):
        for lord, a, _ in nk.subs(k):
            lons += [a + 1e-7, a, a - 1e-7]                      # a sub's first point and a hair either side
        for q in range(4):
            lons += [k * nk.NAK_SIZE + q * nk.PADA_SIZE + d for d in (-1e-7, 0.0, 1e-7)]
    lons += [s * 30 + q * 10 / 3 for s in range(12) for q in range(9)]     # pada starts as typed: degrees in the sign
    lons += [360 - 1e-10]
    return [x % 360 if x < 0 else x for x in lons]


def dm(x):
    t = round(x * 60)
    return f"{t // 60}°{t % 60:02d}′"


def span_text(k):
    s = nk.span(k)
    a = f"{RASHI[s['from_sign']]} {dm(s['from_deg'])}"
    return f"{a} – {dm(s['to_deg'])}" if s["from_sign"] == s["to_sign"] else f"{a} – {RASHI[s['to_sign']]} {dm(s['to_deg'])}"


@unittest.skipUnless(NODE, "node not installed")
class PageEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lons = test_longitudes()
        cls.out = run_engine(cls.lons)

    def test_the_marker_block_is_there_once(self):
        page = INDEX.read_text(encoding="utf-8")
        self.assertEqual(page.count("/* NAKSHATRA-KP-START"), 1)
        self.assertEqual(page.count("/* NAKSHATRA-KP-END */"), 1)

    def test_nakshatra_pada_star_and_sub_lord_equal_python(self):
        for x, got in zip(self.lons, self.out["points"]):
            n = nk.nakshatra(x)
            self.assertEqual(got, [n["index"], n["pada"], n["lord"], n["sub_lord"]], x)

    def test_spans_and_the_years_table_equal_python(self):
        self.assertEqual(self.out["cum"], nk.CUM)
        for k, s in enumerate(self.out["spans"]):
            w = nk.span(k)
            self.assertEqual((s["fromSign"], s["toSign"]), (w["from_sign"], w["to_sign"]), k)
            self.assertAlmostEqual(s["fromDeg"], w["from_deg"], places=12)
            self.assertAlmostEqual(s["toDeg"], w["to_deg"], places=12)


def _pw():
    if not NPM:
        return None
    root = subprocess.run([NPM, "root", "-g"], capture_output=True, text=True).stdout.strip()
    mod = pathlib.Path(root, "playwright")
    return str(mod) if mod.exists() else None


PW = _pw()

BROWSER_SCRIPT = r"""
const { chromium } = require(process.env.PW_MODULE);
const BIRTHS = [
  {dob:'1990-05-15', tob:'06:30:00', lat:'19.08', lon:'72.88', tz:'5.5'},
  {dob:'1975-11-02', tob:'22:10:00', lat:'13.0',  lon:'77.6',  tz:'5.5'},
];
(async () => {
  const browser = await chromium.launch({headless: true});
  const ctx = await browser.newContext({viewport: {width: 1280, height: 900}});
  await ctx.route('**/*', r => r.request().url().startsWith('file:') ? r.continue() : r.abort());
  const page = await ctx.newPage();
  const jsErrors = [];
  page.on('pageerror', e => jsErrors.push(String(e)));
  await page.goto('file://' + process.argv[1]);
  await page.click('#btn-manual');
  const out = {charts: [], jsErrors};
  for (const [i, b] of BIRTHS.entries()) {
    await page.fill('#f-dob', b.dob);
    await page.fill('#f-tob', b.tob);
    await page.fill('#f-lat', b.lat); await page.press('#f-lat', 'Tab');
    await page.fill('#f-lon', b.lon); await page.press('#f-lon', 'Tab');
    await page.fill('#f-tz', b.tz);
    await page.click('#btn-generate');
    await page.waitForSelector('#report.show');
    out.charts.push(await page.evaluate(() => ({
      sid: currentChart.chart.sidereal, lagnaLon: currentChart.lagnaLon,
      head: [...document.querySelectorAll('#planet-table thead th')].map(th => th.textContent.trim()),
      rows: [...document.querySelectorAll('#planet-table tbody tr')].map(tr => ({body: tr.dataset.body,
        kp: (tr.querySelector('td.pt-kp') || {}).textContent})),
      janma: [...document.querySelectorAll('#nakshatraBody table.rtable tr')].map(tr => [...tr.children].map(c => c.textContent.trim())),
      refHead: [...document.querySelectorAll('#nakshatraBody details table thead th')].map(th => th.textContent.trim()),
      refRows: [...document.querySelectorAll('#nakshatraBody details table tbody tr')].map(tr => [...tr.children].map(c => c.textContent.trim())),
    })));
    if (i === 0) {
      await page.click('#reportNav button:has-text("Planetary Details")');
      await page.setViewportSize({width: 375, height: 800});
      out.phone = await page.evaluate(() => ({vw: window.innerWidth, pageScrollW: document.documentElement.scrollWidth,
        tableRight: Math.round(document.getElementById('planet-table').getBoundingClientRect().right)}));
      await page.setViewportSize({width: 695, height: 1000});
      await page.emulateMedia({media: 'print'});
      out.print = await page.evaluate(() => { const p = document.getElementById('planet-table');
        return {table: p.scrollWidth, room: p.parentElement.clientWidth}; });
      await page.emulateMedia({media: 'screen'});
      await page.setViewportSize({width: 1280, height: 900});
    }
  }
  console.log(JSON.stringify(out));
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
"""


@unittest.skipUnless(NODE and PW, "node and playwright needed for the browser tests")
class BrowserNakshatra(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        env = dict(os.environ, PW_MODULE=PW, PLAYWRIGHT_BROWSERS_PATH="/opt/pw-browsers")
        p = subprocess.run([NODE, "-e", BROWSER_SCRIPT, str(INDEX)], capture_output=True, text=True, timeout=300, env=env)
        assert p.returncode == 0, p.stderr[-1500:]
        cls.out = json.loads(p.stdout.strip().splitlines()[-1])

    def test_no_script_errors(self):
        self.assertEqual(self.out["jsErrors"], [])

    def test_graha_placements_give_the_star_and_sub_lord(self):
        for d in self.out["charts"]:
            self.assertIn("Star · Sub lord", d["head"])
            self.assertEqual(d["head"].index("Star · Sub lord"), d["head"].index("Nakshatra (Pada)") + 1)
            lons = dict(d["sid"], Lagna=d["lagnaLon"])
            self.assertEqual([r["body"] for r in d["rows"]], list(vg.BODIES))
            for r in d["rows"]:
                n = nk.nakshatra(lons[r["body"]])
                self.assertEqual(" ".join(r["kp"].split()), f"{n['lord']} · {n['sub_lord']}", r["body"])

    def test_the_janma_nakshatra_names_the_moons_sub_lord(self):
        for d in self.out["charts"]:
            rows = {r[0]: r[1] for r in d["janma"] if len(r) == 2}
            self.assertEqual(rows["Sub lord (KP)"], nk.nakshatra(d["sid"]["Moon"])["sub_lord"])

    def test_the_reference_table_says_where_each_nakshatra_lies(self):
        d = self.out["charts"][0]
        self.assertEqual(d["refHead"][2:4], ["Lord", "Span"])
        self.assertEqual(len(d["refRows"]), 27)
        for k, row in enumerate(d["refRows"]):
            self.assertEqual(row[3], span_text(k), k)
        self.assertEqual(d["refRows"][2][3], "Mesha 26°40′ – Vrishaba 10°00′")

    def test_the_placements_still_fit_a_phone_and_a4(self):
        ph = self.out["phone"]
        self.assertLessEqual(ph["pageScrollW"], ph["vw"])
        self.assertLessEqual(ph["tableRight"], ph["vw"])
        self.assertLessEqual(self.out["print"]["table"], self.out["print"]["room"])


SOFFICE = shutil.which("soffice") or shutil.which("libreoffice")


def excel_charts():
    """S23_Chart inputs: random degrees, and degrees on a pada or sub-lord division or 1e-7 either side of one."""
    import datetime
    rng = random.Random(1612)
    edges = sorted({(b - 30 * int(b // 30), int(b // 30)) for k in range(27) for _, b, _ in nk.subs(k)[1:]}
                   | {((k * nk.NAK_SIZE + q * nk.PADA_SIZE) % 30, int((k * nk.NAK_SIZE + q * nk.PADA_SIZE) // 30))
                      for k in range(27) for q in range(4)})
    planets = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
    out = []
    for i in range(6):
        def pick():
            if i % 2 == 0:
                return rng.randrange(12), rng.uniform(0, 29.999999)
            d, s = rng.choice(edges)
            return s, min(max(d + rng.choice((-1e-7, 0.0, 0.0, 1e-7)), 0.0), 29.999999)
        lagna, ldeg = pick()
        pos = {p: pick() for p in planets}
        out.append({"lagna": lagna, "lagna_deg": ldeg, "signs": {p: pos[p][0] for p in planets},
                    "degs": {p: pos[p][1] for p in planets}, "birth": datetime.datetime(1980, 1, 1, 12, 0)})
    # every point exactly on a first point, as typed: the Moon at 23°20' Vrishabha begins Mrigashira (Mars's daśā)
    exact = {"Sun": (0, 20.0), "Moon": (1, 70 / 3), "Mars": (1, 0.0), "Mercury": (3, 10 / 3), "Jupiter": (4, 0.0),
             "Venus": (8, 80 / 3), "Saturn": (2, 20.0), "Rahu": (6, 20 / 3), "Ketu": (0, 40 / 3)}
    out.append({"lagna": 5, "lagna_deg": 10.0, "signs": {p: exact[p][0] for p in planets},
                "degs": {p: exact[p][1] for p in planets}, "birth": datetime.datetime(1980, 1, 1, 12, 0)})
    return out


@unittest.skipUnless(SOFFICE, "LibreOffice not installed")
class ExcelNakshatra(unittest.TestCase):
    """S23_Chart, recalculated by LibreOffice: each point's nakshatra, pada, star lord, KP sub lord and D9 equal
    nakshatra.py and varga.py."""

    @classmethod
    def setUpClass(cls):
        import datetime
        import tempfile
        import openpyxl
        import make_session23_xlsx as mx
        from test_session23_cross_impl import _lo_recalc
        cls.mx = mx
        cls.names = [r["sanskrit"] for r in mx._rules()["reference"]["RASHI"]]
        cls.tmp_dir = tempfile.TemporaryDirectory()
        tmp = pathlib.Path(cls.tmp_dir.name)
        base = tmp / "base.xlsx"
        mx.build_workbook(base)
        cls.built = openpyxl.load_workbook(base)
        src, out = tmp / "in", tmp / "out"
        src.mkdir()
        out.mkdir()
        cls.cases, paths = excel_charts(), []
        for i, c in enumerate(cls.cases):
            wb = openpyxl.load_workbook(base)
            mx.set_inputs(wb, c, datetime.datetime(2026, 12, 16, 12, 0))
            f = src / f"n{i}.xlsx"
            wb.save(f)
            paths.append(f)
        _lo_recalc(paths, out)
        books = [openpyxl.load_workbook(out / p.name, data_only=True) for p in paths]
        cls.books = [b[mx.PREFIX + "Chart"] for b in books]
        cls.dasha = [b[mx.PREFIX + "Dasha_Calc"] for b in books]

    @classmethod
    def tearDownClass(cls):
        cls.tmp_dir.cleanup()

    def rows(self):
        mx = self.mx
        return [("Lagna", 3)] + [(p, mx.PLANET_ROW0 + k) for k, p in enumerate(vg.BODIES[1:])]

    def test_the_columns_and_the_years_table(self):
        mx, ws = self.mx, self.built[self.mx.PREFIX + "Chart"]
        head = [ws.cell(row=4, column=mx.NAK_COL0 + j).value for j in range(5)]
        self.assertEqual(head, ["Nakṣatra", "Pada", "Star lord", "Sub lord (KP)", "D9 (Navāṁśa)"])
        ref = self.built[mx.PREFIX + "Ref_Calc"]
        self.assertEqual([ref.cell(row=3 + i, column=mx.REF_KPCUM_COL).value for i in range(18)], nk.CUM)
        for col in (mx.NAK_HELP_COL0, mx.NAK_HELP_COL0 + 1):
            self.assertTrue(ws.column_dimensions[mx.L(col)].hidden)

    def test_every_point_equals_python(self):
        mx = self.mx
        for i, c in enumerate(self.cases):
            ws = self.books[i]
            lons = {p: c["signs"][p] * 30 + c["degs"][p] for p in c["signs"]}
            lons["Lagna"] = c["lagna"] * 30 + c["lagna_deg"]
            for body, r in self.rows():
                n = nk.nakshatra(lons[body])
                got = [ws.cell(row=r, column=mx.NAK_COL0 + j).value for j in range(5)]
                want = [n["name"], n["pada"], n["lord"], n["sub_lord"], self.names[vg.varga_sign(lons[body], 9)]]
                self.assertEqual(got, want, (i, body, lons[body]))

    def test_the_dasha_sheet_takes_the_moons_star_the_same_way(self):
        # S23_Dasha_Calc B3 (nakshatra #) and B5 (part already gone) as bhava_rules.vimshottari counts them
        import bhava_rules as br
        rules = self.mx._rules()
        for i, c in enumerate(self.cases):
            moon = c["signs"]["Moon"] * 30 + c["degs"]["Moon"]
            d = br.vimshottari(rules, moon, c["birth"], c["birth"])
            self.assertEqual(self.dasha[i]["B3"].value, d["nak_index"] - 1, (i, moon))
            idx, part = nk.star_of(moon)
            self.assertAlmostEqual(self.dasha[i]["B5"].value, part / nk.NAK_SIZE, places=9)


if __name__ == "__main__":
    unittest.main()
