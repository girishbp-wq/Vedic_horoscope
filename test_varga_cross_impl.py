"""The divisional charts on the page (index.html) and in Excel (S23_Varga_Calc) must agree with varga.py.

    python3 -m unittest -v test_varga_cross_impl

The page's code between the VARGA-START / VARGA-END markers runs under node and is compared with Python; the
Divisional Charts tab is then driven in headless Chromium. Skips, loudly, without node or playwright."""
import json
import os
import pathlib
import random
import re
import shutil
import subprocess
import unittest

import varga as vg

ROOT = pathlib.Path(__file__).resolve().parent
INDEX = ROOT / "index.html"
NODE, NPM = shutil.which("node"), shutil.which("npm")

NODE_HARNESS = r"""
const fs = require('fs'), vm = require('vm');
const html = fs.readFileSync(process.argv[1], 'utf8');
const m = html.match(/\/\* VARGA-START[^\n]*\n([\s\S]*?)\/\* VARGA-END \*\//);
if (!m) { console.log(JSON.stringify({error: 'markers not found'})); process.exit(0); }
const ctx = vm.createContext({});
vm.runInContext(m[1], ctx);
const job = JSON.parse(fs.readFileSync(0, 'utf8'));
ctx.__job = job;
const out = vm.runInContext(`({
  vargas: VARGAS, bodies: VARGA_BODIES, signs: VARGA_SIGNS,
  signs_of: __job.lons.map(x => VARGAS.map(v => vargaSign(x, v.n))),
  charts: __job.charts.map(c => VARGAS.map(v => vargaChart(c, v.n))),
  all: __job.charts.map(c => vargaAll(c)),
  errors: [0, 5, 8, 11, 108].map(n => { try { vargaSign(10, n); return null; } catch (e) { return String(e.message); } }),
})`, ctx);
console.log(JSON.stringify(out));
"""


def run_engine(lons, charts):
    p = subprocess.run([NODE, "-e", NODE_HARNESS, str(INDEX)], input=json.dumps({"lons": lons, "charts": charts}),
                       capture_output=True, text=True, timeout=120)
    if p.returncode != 0:
        raise AssertionError(f"node failed: {p.stderr}")
    out = json.loads(p.stdout)
    if "error" in out:
        raise AssertionError(out["error"])
    return out


def test_longitudes():
    rng = random.Random(16)
    xs = [rng.uniform(0, 360) for _ in range(3000)]
    for s in range(12):                                     # every division point of every chart, and either side
        for n in vg.DIVISIONS:
            cuts = [5, 10, 12, 18, 20, 25] if n == 30 else [p * 30 / n for p in range(n)]
            for d in cuts:
                xs += [s * 30 + d, s * 30 + d + 1e-7, s * 30 + d - 1e-7]
    xs += [0.0, 360.0, 720.25, -10.0, -0.0001, 359.9999999, 29.9999999]
    return xs


def chart_lons(rng, lagna=True):
    c = {b: rng.uniform(0, 360) for b in vg.BODIES}
    c["Ketu"] = (c["Rahu"] + 180) % 360
    if not lagna:
        del c["Lagna"]
    return c


@unittest.skipUnless(NODE, "node is not installed — page engine check skipped")
class PageEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng = random.Random(60)
        cls.lons = test_longitudes()
        cls.charts = [chart_lons(rng) for _ in range(40)] + [chart_lons(rng, lagna=False)]
        cls.out = run_engine(cls.lons, cls.charts)

    def test_markers_exist_exactly_once(self):
        html = INDEX.read_text(encoding="utf-8")
        self.assertEqual(html.count("/* VARGA-START"), 1)
        self.assertEqual(html.count("/* VARGA-END */"), 1)

    def test_the_sixteen_vargas_and_their_rules_are_python_s(self):
        self.assertEqual(self.out["vargas"], [dict(v) for v in vg.VARGAS])
        self.assertEqual(self.out["bodies"], list(vg.BODIES))
        self.assertEqual(self.out["signs"], list(vg.SIGNS))

    def test_every_sign_equals_python(self):
        for x, got in zip(self.lons, self.out["signs_of"]):
            self.assertEqual(got, [vg.varga_sign(x, n) for n in vg.DIVISIONS], x)

    def test_charts_and_houses_equal_python(self):
        for c, got, table in zip(self.charts, self.out["charts"], self.out["all"]):
            for v, g in zip(vg.VARGAS, got):
                want = vg.varga_chart(c, v["n"])
                self.assertEqual(g["lagna"], want["lagna"])
                self.assertEqual(g["signs"], want["signs"])
                self.assertEqual({k: int(h) for k, h in g["houses"].items()}, want["houses"])
            self.assertEqual(table, vg.all_vargas(c))

    def test_an_unknown_division_is_refused(self):
        self.assertTrue(all(self.out["errors"]), self.out["errors"])


class PageWiring(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = INDEX.read_text(encoding="utf-8")

    def test_a_section_follows_the_rasi_chakra(self):
        titles = re.findall(r'<span class="section-title">([^<]*)</span>', self.html)
        i = next(k for k, t in enumerate(titles) if t.startswith("Rāśi Chakra"))
        self.assertTrue(titles[i + 1].startswith("Divisional Charts"), titles[i + 1])
        self.assertIn('id="varga-body"', self.html)

    def test_the_top_navigation_has_a_divisional_charts_tab_after_charts(self):
        groups = re.search(r"const GROUPS=\[(.*?)\n    \];", self.html, re.S).group(1)
        names = re.findall(r'\["([^"]+)",\[', groups)
        self.assertEqual(names[names.index("Charts") + 1], "Divisional Charts")

    def test_generate_renders_the_section(self):
        self.assertRegex(self.html, r"renderVargaSection\(chart\.sidereal, lagnaLon\);")


def _pw():
    if not (NODE and NPM):
        return None
    root = subprocess.run([NPM, "root", "-g"], capture_output=True, text=True).stdout.strip()
    p = pathlib.Path(root) / "playwright"
    return str(p) if p.exists() and os.path.isdir(os.environ.get("PLAYWRIGHT_BROWSERS_PATH", "/opt/pw-browsers")) else None


PW = _pw()

BROWSER_SCRIPT = r"""
const { chromium } = require(process.env.PW_MODULE);
const BIRTHS = [
  {dob:'1990-05-15', tob:'06:30:00', lat:'19.08', lon:'72.88', tz:'5.5'},
  {dob:'1975-11-02', tob:'22:10:00', lat:'13.0',  lon:'77.6',  tz:'5.5'},
  {dob:'2001-02-28', tob:'13:45:00', lat:'51.5',  lon:'-0.12', tz:'0'},
];
const SHOW = [9, 10, 30, 60, 1, 2];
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
  const read = () => page.evaluate(() => {
    const body = document.getElementById('varga-body');
    const south = [...document.querySelectorAll('#vargaSouth .south-cell:not(.center)')].filter(c => c.querySelector('.sc-rashi-en'))
      .map(c => ({sign: c.querySelector('.sc-rashi-en').textContent.trim(), lagna: c.classList.contains('lagna-cell'),
                  house: c.querySelector('.sc-house-num').textContent.trim(),
                  planets: [...c.querySelectorAll('.sc-planet')].map(p => p.textContent.trim())}));
    return {
      tabs: [...body.querySelectorAll('.varga-tab')].map(b => ({n: +b.dataset.n, text: b.textContent.trim(), active: b.classList.contains('active')})),
      south, centre: (document.querySelector('#vargaSouth .south-cell.center') || {}).textContent || '',
      legend: [...document.querySelectorAll('#vargaLegend .legend-row')].map(r => r.textContent.replace(/\s+/g, ' ').trim()),
      northTexts: [...document.querySelectorAll('#vargaWheel text')].map(t => t.textContent.trim()),
      rule: (document.getElementById('varga-rule') || {}).textContent || '',
      onCols: [...document.querySelectorAll('#varga-table th.on')].map(th => +th.dataset.n),
    };
  });
  for (const [i, b] of BIRTHS.entries()) {
    await page.fill('#f-dob', b.dob);
    await page.fill('#f-tob', b.tob);
    await page.fill('#f-lat', b.lat); await page.press('#f-lat', 'Tab');
    await page.fill('#f-lon', b.lon); await page.press('#f-lon', 'Tab');
    await page.fill('#f-tz', b.tz);
    await page.click('#btn-generate');
    await page.waitForSelector('#report.show');
    await page.click('#reportNav button:has-text("Divisional Charts")');
    const d = await page.evaluate(() => ({
      nav: [...document.querySelectorAll('#reportNav button')].map(b => b.textContent),
      shown: [...document.querySelectorAll('#report details.section')].filter(s => getComputedStyle(s).display !== 'none')
        .map(s => s.querySelector('.section-title').textContent),
      sid: currentChart.chart.sidereal, lagnaLon: currentChart.lagnaLon,
      table: [...document.querySelectorAll('#varga-table tbody tr')].map(tr => ({body: tr.dataset.body,
        cells: [...tr.querySelectorAll('td[data-n]')].map(td => ({n: +td.dataset.n, sign: +td.dataset.sign, text: td.textContent.trim()}))})),
      head: [...document.querySelectorAll('#varga-table thead th')].map(th => th.textContent.trim()),
      placements: {
        head: [...document.querySelectorAll('#planet-table thead th')].map(th => th.textContent.trim()),
        rows: [...document.querySelectorAll('#planet-table tbody tr')].map(tr => ({body: tr.dataset.body,
          house: (tr.querySelector('td.pt-house') || {}).textContent, d9: +(tr.querySelector('td.pt-d9') || {dataset: {}}).dataset.sign,
          d9text: (tr.querySelector('td.pt-d9') || {}).textContent, nak: (tr.querySelector('td.pt-nak') || {}).textContent})),
      },
    }));
    d.first = await read();
    d.views = {};
    for (const n of SHOW) {
      await page.click(`#varga-body .varga-tab[data-n="${n}"]`);
      d.views[n] = await read();
    }
    out.charts.push(d);
    if (i === 0) {
      // the chart style follows one switch everywhere
      await page.click('#vargaStyleTabs .chart-tab[data-view="north"]');
      out.northFromVarga = await page.evaluate(() => [document.getElementById('dualChartWrap').dataset.view,
        document.getElementById('vargaChartWrap').dataset.view]);
      await page.click('#reportNav button:has-text("Charts")');
      await page.click('#chartTabs .chart-tab[data-view="south"]');
      out.southFromMain = await page.evaluate(() => [document.getElementById('dualChartWrap').dataset.view,
        document.getElementById('vargaChartWrap').dataset.view,
        [...document.querySelectorAll('#vargaStyleTabs .chart-tab.active')].map(b => b.dataset.view)]);
      // the birth chart itself is untouched by the varga charts
      out.mainCentre = await page.evaluate(() => document.querySelector('#chartSouth .south-cell.center').textContent);
      out.mainLegend = await page.evaluate(() => document.querySelectorAll('#chartLegend .legend-row').length);
      await page.click('#reportNav button:has-text("Divisional Charts")');
      // phone
      await page.setViewportSize({width: 375, height: 800});
      out.phone = await page.evaluate(() => {
        const w = document.querySelector('#varga-body .table-scroll'), t = w.querySelector('table');
        const c = document.querySelector('#vargaSouth .south-chart').getBoundingClientRect();
        return {vw: window.innerWidth, pageScrollW: document.documentElement.scrollWidth,
                wrapW: Math.round(w.getBoundingClientRect().width), scrolls: t.scrollWidth > w.clientWidth,
                chartRight: Math.round(c.right)};
      });
      await page.click('#reportNav button:has-text("Planetary Details")');
      out.phonePlacements = await page.evaluate(() => {
        const t = document.getElementById('planet-table');
        return {vw: window.innerWidth, pageScrollW: document.documentElement.scrollWidth,
                tableRight: Math.round(t.getBoundingClientRect().right)};
      });
      await page.click('#reportNav button:has-text("Divisional Charts")');
      await page.setViewportSize({width: 695, height: 1000});
      await page.emulateMedia({media: 'print'});
      out.print = await page.evaluate(() => {
        const w = document.querySelector('#varga-body .table-scroll'), t = w.querySelector('table');
        return {tabs: getComputedStyle(document.querySelector('#varga-body .varga-tabs')).display,
                style: getComputedStyle(document.getElementById('vargaStyleTabs')).display,
                section: getComputedStyle(document.getElementById('varga-body').closest('details')).display,
                wrapClient: w.clientWidth, tableScroll: t.scrollWidth,
                placements: (() => { const p = document.getElementById('planet-table');
                  return {table: p.scrollWidth, room: p.parentElement.clientWidth}; })()};
      });
      await page.emulateMedia({media: 'screen'});
      await page.setViewportSize({width: 1280, height: 900});
      out.noLagna = await page.evaluate(() => {
        renderVargaSection(currentChart.chart.sidereal, null);
        const b = document.getElementById('varga-body');
        const r = {text: b.innerText, rows: [...b.querySelectorAll('#varga-table tbody tr')].map(tr => tr.dataset.body),
                   south: b.querySelectorAll('#vargaSouth .south-cell').length};
        renderVargaSection(currentChart.chart.sidereal, currentChart.lagnaLon);
        return r;
      });
    }
  }
  console.log(JSON.stringify(out));
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
"""

ABBR = [s[:3] for s in vg.SIGNS]
PLANET_ABBR = {"Sun": "Su", "Moon": "Mo", "Mars": "Ma", "Mercury": "Me", "Jupiter": "Ju", "Venus": "Ve", "Saturn": "Sa",
               "Rahu": "Ra", "Ketu": "Ke"}


@unittest.skipUnless(PW, "playwright + chromium not available — browser test skipped")
class BrowserVargaTab(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        env = dict(os.environ, PW_MODULE=PW)
        env.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/opt/pw-browsers")
        p = subprocess.run([NODE, "-e", BROWSER_SCRIPT, str(INDEX)], capture_output=True, text=True, timeout=300, env=env)
        if p.returncode != 0:
            raise AssertionError(f"browser run failed:\n{p.stderr[-2000:]}")
        cls.out = json.loads(p.stdout.strip().splitlines()[-1])

    @staticmethod
    def lons(d):
        c = {b: d["sid"][b] for b in vg.BODIES if b != "Lagna"}
        c["Lagna"] = d["lagnaLon"]
        return c

    def test_no_javascript_errors(self):
        self.assertEqual(self.out["jsErrors"], [])

    def test_the_tab_follows_charts_and_shows_only_the_divisional_section(self):
        for d in self.out["charts"]:
            self.assertEqual(d["nav"][d["nav"].index("Charts") + 1], "Divisional Charts")
            self.assertEqual(len(d["shown"]), 1)
            self.assertTrue(d["shown"][0].startswith("Divisional Charts"), d["shown"])

    def test_sixteen_varga_tabs_with_the_navamsa_open_first(self):
        tabs = self.out["charts"][0]["first"]["tabs"]
        self.assertEqual([t["n"] for t in tabs], list(vg.DIVISIONS))
        self.assertEqual([t["n"] for t in tabs if t["active"]], [9])
        for t, v in zip(tabs, vg.VARGAS):
            self.assertTrue(t["text"].startswith(v["code"]), t)
            self.assertIn(v["name"].split(" ")[0], t["text"])

    def test_table_of_all_sixteen_equals_python(self):
        for d in self.out["charts"]:
            want = vg.all_vargas(self.lons(d))
            self.assertEqual([r["body"] for r in d["table"]], list(vg.BODIES))
            self.assertEqual(d["head"][1:], [v["code"] for v in vg.VARGAS])
            for row in d["table"]:
                self.assertEqual([c["n"] for c in row["cells"]], list(vg.DIVISIONS))
                for c in row["cells"]:
                    s = want[f"D{c['n']}"][row["body"]]
                    self.assertEqual(c["sign"], s, (row["body"], c["n"]))
                    self.assertEqual(c["text"], ABBR[s], (row["body"], c["n"]))

    def test_each_chart_shown_equals_python(self):
        for d in self.out["charts"]:
            for n, view in d["views"].items():
                n = int(n)
                want = vg.varga_chart(self.lons(d), n)
                self.assertEqual([t["n"] for t in view["tabs"] if t["active"]], [n])
                self.assertEqual(view["onCols"], [n])
                self.assertIn(f"D{n}", view["centre"])
                lagna = [c["sign"] for c in view["south"] if c["lagna"]]
                self.assertEqual(lagna, [vg.SIGNS[want["lagna"]]], n)
                for cell in view["south"]:
                    s = vg.SIGNS.index(cell["sign"])
                    self.assertEqual(cell["house"], f"H{(s - want['lagna']) % 12 + 1}")
                    here = sorted(PLANET_ABBR[b] for b, x in want["signs"].items() if b != "Lagna" and x == s)
                    self.assertEqual(sorted(cell["planets"]), here, (n, cell))
                # the North chart's legend: house by house, the sign and its planets
                self.assertEqual(len(view["legend"]), 12)
                for h, row in enumerate(view["legend"], start=1):
                    sign = vg.SIGNS[(want["lagna"] + h - 1) % 12]
                    self.assertTrue(row.startswith(f"H{h} "), row)
                    self.assertIn(f"({sign})", row)
                self.assertIn(f"D{n}", view["rule"])

    def test_no_degrees_in_a_varga_chart(self):
        for d in self.out["charts"]:
            for view in d["views"].values():
                for cell in view["south"]:
                    for p in cell["planets"]:
                        self.assertNotIn("°", p)
                self.assertFalse([t for t in view["northTexts"] if "°" in t])

    def test_one_style_switch_for_both_sections(self):
        self.assertEqual(self.out["northFromVarga"], ["north", "north"])
        self.assertEqual(self.out["southFromMain"], ["south", "south", ["south"]])

    def test_the_birth_chart_is_left_as_it_was(self):
        self.assertIn("Rāśi Chakra", self.out["mainCentre"])
        self.assertEqual(self.out["mainLegend"], 12)

    def test_phone_page_does_not_scroll_sideways(self):
        ph = self.out["phone"]
        self.assertLessEqual(ph["pageScrollW"], ph["vw"])
        self.assertLessEqual(ph["wrapW"], ph["vw"])
        self.assertLessEqual(ph["chartRight"], ph["vw"])

    def test_print_drops_the_buttons_and_fits_the_table_on_a4(self):
        pr = self.out["print"]
        self.assertEqual(pr["tabs"], "none")
        self.assertEqual(pr["style"], "none")
        self.assertNotEqual(pr["section"], "none")
        self.assertLessEqual(pr["tableScroll"], pr["wrapClient"])

    def test_graha_placements_show_the_navamsa_sign_of_each_point(self):
        for d in self.out["charts"]:
            pl = d["placements"]
            self.assertEqual(pl["head"][-2:], ["D9 (Navāṁśa)", "Dignity · Sthana Bala"])
            self.assertEqual([r["body"] for r in pl["rows"]], list(vg.BODIES))
            lons = dict(d["sid"], Lagna=d["lagnaLon"])
            for r in pl["rows"]:
                s = vg.varga_sign(lons[r["body"]], 9)
                self.assertEqual(r["d9"], s, r["body"])
                self.assertIn(f"({vg.SIGNS[s]})", r["d9text"])

    def test_graha_placements_give_the_house_as_a_bare_number(self):
        for d in self.out["charts"]:
            lagna = int(d["lagnaLon"] // 30)
            for r in d["placements"]["rows"]:
                lon = d["lagnaLon"] if r["body"] == "Lagna" else d["sid"][r["body"]]
                self.assertEqual(r["house"].strip(), str((int(lon // 30) - lagna) % 12 + 1), r["body"])

    def test_graha_placements_give_the_nakshatra_and_its_pada_number(self):
        names = [n for n, _ in json.loads((ROOT / "session23_rules.json").read_text(encoding="utf-8"))["reference"]["NAKSHATRAS"]]
        self.assertIn("Nakshatra (Pada)", self.out["charts"][0]["placements"]["head"])
        for d in self.out["charts"]:
            lons = dict(d["sid"], Lagna=d["lagnaLon"])
            for r in d["placements"]["rows"]:
                lon = lons[r["body"]] % 360
                k = int(lon // (360 / 27))
                pada = int((lon - k * (360 / 27)) // (360 / 27 / 4)) + 1
                self.assertEqual(" ".join((r["nak"] or "").split()), f"{names[k]} ({pada})", r["body"])

    def test_graha_placements_fit_a_phone_and_a4(self):
        ph = self.out["phonePlacements"]
        self.assertLessEqual(ph["pageScrollW"], ph["vw"])
        self.assertLessEqual(ph["tableRight"], ph["vw"])
        pr = self.out["print"]["placements"]
        self.assertLessEqual(pr["table"], pr["room"])

    def test_without_a_lagna_the_table_lists_the_grahas_and_says_why(self):
        nl = self.out["noLagna"]
        self.assertEqual(nl["rows"], list(vg.BODIES[1:]))
        self.assertEqual(nl["south"], 0)
        self.assertIn("Lagna", nl["text"])


SOFFICE = shutil.which("soffice") or shutil.which("libreoffice")
# the degrees in a sign where some varga changes sign (and a hair either side): the cases most likely to split engines
EDGES = sorted({round(30 * k / n, 12) for n in vg.DIVISIONS for k in range(1, n)} | {5.0, 10.0, 12.0, 18.0, 20.0, 25.0})
EXCEL_CODES = ["D9", "D10", "D30", "D60", "D1", "D2", "D27", "D45"]


def excel_charts():
    """Inputs for S23_Chart (signs 0-11, degrees in the sign), one per chosen varga in EXCEL_CODES: half random degrees,
    half degrees on a division or 1e-7 either side of one; the last chart leaves the Lagna's degree empty."""
    import datetime
    rng = random.Random(2026_12_15)
    out = []
    for i, code in enumerate(EXCEL_CODES):
        def deg():
            if i % 2 == 0:
                return rng.uniform(0, 29.999999)
            return min(max(rng.choice(EDGES) + rng.choice((-1e-7, 0.0, 0.0, 1e-7)), 0.0), 29.999999)
        planets = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
        out.append({"code": code, "lagna": rng.randrange(12), "lagna_deg": deg(),
                    "signs": {p: rng.randrange(12) for p in planets}, "degs": {p: deg() for p in planets},
                    "birth": datetime.datetime(1980, 1, 1, 12, 0)})
    out[-1]["lagna_deg"] = None
    return out


def excel_lons(c):
    lons = {p: c["signs"][p] * 30 + c["degs"][p] for p in c["signs"]}
    lons["Lagna"] = c["lagna"] * 30 + (c["lagna_deg"] or 0)
    return lons


@unittest.skipUnless(SOFFICE, "LibreOffice not installed")
class ExcelVarga(unittest.TestCase):
    """S23_Varga_Calc, recalculated by LibreOffice: the sixteen vargas of the Lagna and the nine grahas, and the houses
    of the chart picked in B2, equal varga.py — on random degrees and on the division points themselves."""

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
            mx.set_inputs(wb, c, datetime.datetime(2026, 12, 15, 12, 0))
            wb[mx.PREFIX + "Varga_Calc"][mx.VARGA_CODE_CELL] = c["code"]
            f = src / f"v{i}.xlsx"
            wb.save(f)
            paths.append(f)
        _lo_recalc(paths, out)
        cls.books = [openpyxl.load_workbook(out / p.name, data_only=True) for p in paths]

    @classmethod
    def tearDownClass(cls):
        cls.tmp_dir.cleanup()

    def sheet(self, i):
        return self.books[i][self.mx.PREFIX + "Varga_Calc"]

    def test_the_sheet_is_a_calculator_sheet_with_the_sixteen_codes_and_a_drop_down(self):
        mx = self.mx
        self.assertIn(mx.PREFIX + "Varga_Calc", mx.CALC_SHEETS)
        ws = self.built[mx.PREFIX + "Varga_Calc"]
        head = [ws.cell(row=mx.VARGA_ROW0 - 1, column=mx.VARGA_COL0 + j).value for j in range(16)]
        self.assertEqual(head, [v["code"] for v in vg.VARGAS])
        self.assertEqual([ws.cell(row=mx.VARGA_ROW0 + k, column=1).value for k in range(10)], list(vg.BODIES))
        self.assertEqual(ws[mx.VARGA_CODE_CELL].value, "D9")
        lists = [dv for dv in ws.data_validations.dataValidation if dv.type == "list"]
        self.assertEqual([str(dv.sqref) for dv in lists], [mx.VARGA_CODE_CELL])
        first, last = L_(mx.VARGA_COL0), L_(mx.VARGA_COL0 + 15)
        self.assertEqual(lists[0].formula1, f"=${first}${mx.VARGA_ROW0 - 1}:${last}${mx.VARGA_ROW0 - 1}")
        ref = [[ws.cell(row=mx.VARGA_REF_ROW0 + k, column=j).value for j in (1, 2, 3)] for k in range(16)]
        self.assertEqual(ref, [[v["code"], v["name"], v["rule"]] for v in vg.VARGAS])

    def test_the_chart_sheet_takes_the_lagna_degree(self):
        mx = self.mx
        ws = self.built[mx.PREFIX + "Chart"]
        self.assertEqual(mx.LAGNA_DEG_CELL, "C3")
        self.assertEqual(ws[mx.LAGNA_DEG_CELL].value, 15)
        self.assertEqual(ws[mx.LAGNA_DEG_CELL].fill.fgColor.rgb[-6:], "FFF3D6")
        decimals = [str(dv.sqref) for dv in ws.data_validations.dataValidation if dv.type == "decimal"]
        self.assertTrue(any(mx.LAGNA_DEG_CELL in s.split() for s in decimals), decimals)

    def test_every_varga_sign_equals_python(self):
        mx = self.mx
        for i, c in enumerate(self.cases):
            ws, want = self.sheet(i), vg.all_vargas(excel_lons(c))
            for k, b in enumerate(vg.BODIES):
                r = mx.VARGA_ROW0 + k
                self.assertAlmostEqual(ws.cell(row=r, column=2).value, excel_lons(c)[b], places=9)
                for j, v in enumerate(vg.VARGAS):
                    got = ws.cell(row=r, column=mx.VARGA_COL0 + j).value
                    self.assertEqual(got, self.names[want[v["code"]][b]],
                                     (i, b, v["code"], excel_lons(c)[b]))

    def test_the_chosen_chart_and_its_houses_equal_python(self):
        mx = self.mx
        for i, c in enumerate(self.cases):
            ws = self.sheet(i)
            n = int(c["code"][1:])
            ch = vg.varga_chart(excel_lons(c), n)
            v = vg.VARGAS[vg.DIVISIONS.index(n)]
            self.assertEqual(ws[mx.VARGA_CODE_CELL].value, c["code"])
            self.assertIn(v["name"], ws.cell(row=2, column=3).value)
            self.assertIn(v["rule"], ws.cell(row=2, column=3).value)
            for k, b in enumerate(vg.BODIES):
                r = mx.VARGA_ROW0 + k
                self.assertEqual(ws.cell(row=r, column=mx.VARGA_COL0 + 16).value, self.names[ch["signs"][b]], (i, b))
                self.assertEqual(ws.cell(row=r, column=mx.VARGA_COL0 + 17).value, ch["houses"][b], (i, b))
            for h in range(1, 13):
                r = mx.VARGA_HOUSE_ROW0 + h - 1
                grahas = ", ".join(b for b in vg.BODIES[1:] if ch["houses"][b] == h)
                row = [ws.cell(row=r, column=j).value for j in (1, 2, 3)]
                self.assertEqual(row[:2], [h, self.names[(ch["lagna"] + h - 1) % 12]], (i, h))
                self.assertEqual(row[2] or "", grahas, (i, h))

    def test_an_empty_lagna_degree_is_flagged(self):
        notes = [self.sheet(i).cell(row=3, column=1).value or "" for i in range(len(self.cases))]
        self.assertTrue(all(n == "" for n in notes[:-1]), notes)
        self.assertIn("C3", notes[-1])


def L_(col):
    from openpyxl.utils import get_column_letter
    return get_column_letter(col)


if __name__ == "__main__":
    unittest.main()
