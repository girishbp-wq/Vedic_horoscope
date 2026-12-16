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
  pick(/const NAK_SIZE[\s\S]*?\nfunction nakshatraOf[\s\S]*?\n}\n/, 'nakshatraOf'),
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
            lons += [a + 1e-7, a - 1e-7]
        for q in range(4):
            lons += [k * nk.NAK_SIZE + q * nk.PADA_SIZE + d for d in (-1e-7, 1e-7)]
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


if __name__ == "__main__":
    unittest.main()
