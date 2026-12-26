"""Cross-implementation tests for Session 23: the page's JavaScript vs bhava_rules.py.

python3 -m unittest -v test_session23_cross_impl
The JS runs in headless Chromium against the real index.html (all network blocked); results are compared to
the Python engine on random charts by canonical-JSON fingerprint, and a mismatch is reported with the first
differing path."""
import datetime as _dt
import json
import os
import pathlib
import random
import re
import shutil
import subprocess
import sys
import unittest

import bhava_rules as br
import session29_class_texts as t29

ROOT = pathlib.Path(__file__).resolve().parent
INDEX = ROOT / "index.html"
JSON_PATH = ROOT / "session23_rules.json"
RULES = br.load_rules()
NODE, NPM = shutil.which("node"), shutil.which("npm")


def _pw():
    if not (NODE and NPM):
        return None
    root = subprocess.run([NPM, "root", "-g"], capture_output=True, text=True).stdout.strip()
    p = pathlib.Path(root) / "playwright"
    return str(p) if p.exists() and os.path.isdir(os.environ.get("PLAYWRIGHT_BROWSERS_PATH", "/opt/pw-browsers")) else None


PW = _pw()

# --------------------------------------------------------------------------------------- canonical form
def _js_numbers(o):
    """JSON.stringify writes 15.0 as 15: integral floats become ints so both sides serialise alike."""
    if isinstance(o, float) and o.is_integer():
        return int(o)
    if isinstance(o, dict):
        return {k: _js_numbers(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_js_numbers(v) for v in o]
    return o


def canon(o):
    return json.dumps(_js_numbers(o), sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def fingerprint(o):
    s = canon(o)
    h = 0x811C9DC5
    b = s.encode("utf-16-le")
    for i in range(0, len(b), 2):
        h = ((h ^ (b[i] | (b[i + 1] << 8))) * 0x01000193) & 0xFFFFFFFF
    return [len(s), h]


NODE_RUNNER = r"""
const { chromium } = require(process.env.PW_MODULE);
(async () => {
  const job = JSON.parse(require('fs').readFileSync(process.argv[2], 'utf8'));
  const b = await chromium.launch({headless: true});
  const ctx = await b.newContext({timezoneId: 'UTC'});
  await ctx.route('**/*', r => r.request().url().startsWith('file:') ? r.continue() : r.abort());
  const p = await ctx.newPage();
  const errors = [];
  p.on('pageerror', e => errors.push(String(e)));
  await p.goto('file://' + job.index);
  const out = await p.evaluate(new Function('job', job.body), job.arg);
  console.log(JSON.stringify({out, errors}));
  await b.close();
})();
"""


def run_page(body, arg, tmp):
    """Run JS `body` (a function body receiving `job`) on the loaded page; returns the JSON-able result."""
    job = tmp / "job.json"
    runner = tmp / "runner.js"
    job.write_text(json.dumps({"index": str(INDEX), "body": body, "arg": arg}), encoding="utf-8")
    runner.write_text(NODE_RUNNER, encoding="utf-8")
    env = dict(os.environ, PW_MODULE=PW, PLAYWRIGHT_BROWSERS_PATH="/opt/pw-browsers")
    p = subprocess.run([NODE, str(runner), str(job)], capture_output=True, text=True, timeout=600, env=env)
    if p.returncode != 0:
        raise AssertionError(p.stderr[-1500:])
    res = json.loads(p.stdout.strip().splitlines()[-1])
    if res["errors"]:
        raise AssertionError("page errors: " + "; ".join(res["errors"]))
    return res["out"]


JS_CANON = r"""
function canon(v){
  if (Array.isArray(v)) return '[' + v.map(canon).join(',') + ']';
  if (v === undefined) return '"__undefined__"';
  if (v && typeof v === 'object') return '{' + Object.keys(v).sort().map(k => JSON.stringify(k) + ':' + canon(v[k])).join(',') + '}';
  return JSON.stringify(v);
}
function fp(v){ const s = canon(v); let h = 0x811c9dc5; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0; } return [s.length, h]; }
const PL = ["Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn","Rahu","Ketu"];
function layers(c){
  const lg = c.lagna + 1, pbr = {}; for (const p of PL) pbr[p] = c.signs[p] + 1;
  return {
    tables: s23ClassificationTables(lg, pbr), matrix: s23HouseClassMatrix(lg), badhaka: s23Badhaka(lg, pbr),
    roles: s23Roles(lg, pbr), readings: s23ClassReadings(lg, pbr),
    graha_bhava: PL.map(p => s23GrahaBhava(lg, pbr, p, c.degs[p], c.waxing)),
    bhava_bhava: s23BhavaBhava(ctxOf(c, lg, pbr)), graha_rashi: s23GrahaRashi(lg, pbr, c.degs),
    graha_graha: s23GrahaGraha(lg, pbr, c.degs),
    five_step: [1,2,3,4,5,6,7,8,9,10,11,12].map(h => s23FiveStep(lg, pbr, h)),
    ...extra(c, lg, pbr),
  };
}
function ctxOf(c, lg, pbr){
  return s23Ctx(lg, pbr, c.degs, c.waxing, {retro: c.retro, gender: c.gender, age: c.age, maha: c.maha, bhukti: c.bhukti,
    day_birth: c.day_birth});
}
function extra(c, lg, pbr){
  const ctx = ctxOf(c, lg, pbr), placed = PL.filter(p => ctx.signs[p] !== undefined);
  return {
    context: ctx,
    helpers: Object.fromEntries(placed.map(p => [p, {combust: s23Combust(ctx, p), afflicted: s23Afflicted(ctx, p),
      strength: s23Strength(ctx, p), lords_houses: s23LordsHouses(ctx.lagna, p),
      aspects_on: s23AspectsOn(ctx, ctx.signs[p])}])),
    sign_lines: [0,1,2,3,4,5,6,7,8,9,10,11].map(s23SignLine),
    male_signs: [0,1,2,3,4,5,6,7,8,9,10,11].map(s23IsMaleSign),
    conditions: s23ChartConditions(ctx), condition_keys: S23_CONDITION_KEYS,
    life_areas: s23LifeAreas(ctx),
    strength_detail: Object.fromEntries(placed.map(p => [p, s23StrengthDetail(ctx, p)])),
    strength_overall: Object.fromEntries(placed.map(p => [p, s23StrengthOverall(ctx, p)])),
    strength_points: Object.fromEntries(placed.map(p => [p, s23StrengthPoints(ctx, p)])),
    chart_readings: s23ChartReadings(ctx),
    degree_stages: Object.fromEntries(placed.map(p => [p, s23DegreeStage(p, c.degs[p], ctx.age)])),
    yogas: s23Yogas(ctx), yoga_keys: S23_YOGA_KEYS,
  };
}
"""


def python_layers(c):
    lg, sg, degs, w = c["lagna"], c["signs"], c["degs"], c["waxing"]
    return {
        "tables": br.classification_tables(RULES, lg, sg), "matrix": br.house_class_matrix(RULES, lg),
        "badhaka": br.badhaka(RULES, lg, sg), "roles": br.planet_roles(RULES, lg, sg),
        "readings": br.class_readings(RULES, lg, sg),
        "graha_bhava": [br.graha_bhava(RULES, lg, sg, p, degs[p], w) for p in br.PLANET_ORDER],
        "bhava_bhava": br.bhava_bhava(RULES, ctx_of(c)), "graha_rashi": br.graha_rashi(RULES, lg, sg, degs),
        "graha_graha": br.graha_graha(RULES, lg, sg, degs),
        "five_step": [br.five_step(RULES, lg, sg, h) for h in range(1, 13)],
        **python_extra(c),
    }


def ctx_of(c):
    return br.context(c["lagna"], c["signs"], c["degs"], c["waxing"], c.get("retro"), c.get("gender"), c.get("age"),
                      c.get("maha"), c.get("bhukti"), c.get("day_birth"))


def python_extra(c):
    ctx = ctx_of(c)
    placed = [p for p in br.PLANET_ORDER if p in ctx["signs"]]
    return {
        "context": ctx,
        "helpers": {p: {"combust": br.combust(RULES, ctx, p), "afflicted": br.afflicted(RULES, ctx, p),
                        "strength": br.strength(RULES, ctx, p), "lords_houses": br.lords_houses(RULES, ctx["lagna"], p),
                        "aspects_on": br.aspects_on(RULES, ctx, ctx["signs"][p])} for p in placed},
        "sign_lines": [br.sign_line(RULES, s) for s in range(12)],
        "male_signs": [br.is_male_sign(RULES, s) for s in range(12)],
        "conditions": br.chart_conditions(RULES, ctx), "condition_keys": list(br.CONDITION_KEYS),
        "life_areas": br.life_areas(RULES, ctx),
        "strength_detail": {p: br.strength_detail(RULES, ctx, p) for p in placed},
        "strength_overall": {p: br.strength_overall(RULES, ctx, p) for p in placed},
        "strength_points": {p: br.strength_points(RULES, ctx, p) for p in placed},
        "chart_readings": br.chart_readings(RULES, ctx),
        "degree_stages": {p: br.degree_stage(RULES, p, c["degs"].get(p), ctx["age"]) for p in placed},
        "yogas": br.yogas(RULES, ctx), "yoga_keys": list(br.YOGA_KEYS),
    }


def random_charts(n, seed):
    rnd = random.Random(seed)
    day = random.Random(seed + 1)                  # birth by day: its own stream, so the charts stay as they were
    charts = []
    for _ in range(n):
        pool = rnd.sample(range(12), rnd.choice([3, 5, 12]))
        signs = {p: rnd.choice(pool) for p in br.PLANET_ORDER}
        charts.append({"lagna": rnd.randrange(12), "signs": signs, "waxing": rnd.random() < 0.5,
                       "degs": {p: round(rnd.uniform(0, 29.99), 2) for p in br.PLANET_ORDER},
                       "retro": {p: rnd.random() < 0.3 for p in br.PLANET_ORDER},
                       "gender": rnd.choice([None, "Male", "Female", "Other"]),
                       "age": rnd.choice([None, round(rnd.uniform(5, 80), 2)]),
                       "maha": rnd.choice([None] + br.PLANET_ORDER), "bhukti": rnd.choice([None] + br.PLANET_ORDER),
                       "day_birth": day.choice([None, True, False])})
    return charts


def first_difference(a, b, path="$"):
    if type(a) != type(b) and not (isinstance(a, (int, float)) and isinstance(b, (int, float))):
        return f"{path}: type {type(a).__name__} vs {type(b).__name__}"
    if isinstance(a, dict):
        if set(a) != set(b):
            return f"{path}: keys {sorted(set(a) ^ set(b))}"
        for k in a:
            d = first_difference(a[k], b[k], f"{path}.{k}")
            if d:
                return d
    elif isinstance(a, list):
        if len(a) != len(b):
            return f"{path}: length {len(a)} vs {len(b)}"
        for i, (x, y) in enumerate(zip(a, b)):
            d = first_difference(x, y, f"{path}[{i}]")
            if d:
                return d
    elif a != b:
        return f"{path}: {a!r} vs {b!r}"
    return None


SRC = INDEX.read_text(encoding="utf-8")


class PageBlocks(unittest.TestCase):
    def test_block_markers_once(self):
        marks = ["/* SESSION23-DATA-START", "/* SESSION23-DATA-END", "/* SESSION23-ENGINE-START", "/* SESSION23-ENGINE-END"]
        pos = []
        for m in marks:
            self.assertEqual(SRC.count(m), 1, m)
            pos.append(SRC.index(m))
        self.assertEqual(pos, sorted(pos))
        self.assertLess(pos[-1], SRC.index("function renderPredictive(){"))
        self.assertGreater(pos[0], SRC.index("/* ASHTAKAVARGA-END */"))

    def test_page_data_block_is_current(self):
        import build_session23 as b23
        a = SRC.index(b23.DATA_START)
        z = SRC.index(b23.DATA_END) + len(b23.DATA_END) + 1
        self.assertEqual(SRC[a:z], b23.page_data_block(json.loads(JSON_PATH.read_text(encoding="utf-8"))),
                         "run python3 build_session23.py to refresh the page's data block")

    def test_no_duplicate_function_declarations_added(self):
        names = re.findall(r"^\s*function\s+([A-Za-z0-9_$]+)\s*\(", SRC, re.M)
        dup = sorted({n for n in names if names.count(n) > 1})
        # two renderClassificationSection declarations pre-date this work
        self.assertEqual([n for n in dup if n != "renderClassificationSection"], [])
        engine = SRC[SRC.index("/* SESSION23-ENGINE-START"):SRC.index("/* SESSION23-ENGINE-END")]
        mine = re.findall(r"function\s+([A-Za-z0-9_$]+)\s*\(", engine)
        self.assertTrue(mine and all(n.startswith("s23") for n in mine), mine)
        before = SRC[:SRC.index("/* SESSION23-ENGINE-START")] + SRC[SRC.index("/* SESSION23-ENGINE-END"):]
        self.assertEqual([n for n in mine if re.search(r"function\s+" + n + r"\s*\(", before)], [])


@unittest.skipUnless(PW, "playwright + chromium needed")
class JsEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import tempfile
        cls.tmp_dir = tempfile.TemporaryDirectory()
        cls.tmp = pathlib.Path(cls.tmp_dir.name)

    @classmethod
    def tearDownClass(cls):
        cls.tmp_dir.cleanup()

    def test_generated_data_equals_json(self):
        rules = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        want = {k: v for k, v in rules.items() if k not in ("reference", "meta")}
        got = run_page("return S23;", None, self.tmp)
        self.assertIsNone(first_difference(want, got))

    def test_js_equals_python_on_2000_random_charts(self):
        charts = random_charts(2000, 2310)
        body = JS_CANON + "return job.map(c => { const r = layers(c); const o = {}; for (const k in r) o[k] = fp(r[k]); return o; });"
        got = run_page(body, charts, self.tmp)
        bad = []
        for i, (c, g) in enumerate(zip(charts, got)):
            mine = python_layers(c)
            for k, v in mine.items():
                if fingerprint(v) != g[k]:
                    bad.append((i, k))
        if bad:
            i, k = bad[0]
            full = run_page(JS_CANON + "return layers(job);", charts[i], self.tmp)[k]
            self.fail(f"{len(bad)} mismatches; first: chart {i} layer {k}: "
                      f"{first_difference(python_layers(charts[i])[k], full)}")

    def test_partial_chart_new_layers_equal_python(self):
        # a chart whose Moon or nodes are not known (no birth time for the Moon's sign, a missing entry …)
        charts = random_charts(300, 4242)
        for i, c in enumerate(charts):
            for p in (("Rahu", "Ketu"), ("Moon",), ("Moon", "Rahu", "Ketu"))[i % 3]:
                c["signs"].pop(p)
        body = JS_CANON + """return job.map(c => {
            const lg = c.lagna + 1, pbr = {};
            for (const p of PL) if (c.signs[p] !== undefined) pbr[p] = c.signs[p] + 1;
            const ctx = ctxOf(c, lg, pbr);
            return {bhava_bhava: fp(s23BhavaBhava(ctx)), conditions: fp(s23ChartConditions(ctx)), life_areas: fp(s23LifeAreas(ctx))};
        });"""
        got = run_page(body, charts, self.tmp)
        bad = []
        for i, (c, g) in enumerate(zip(charts, got)):
            ctx = ctx_of(c)
            mine = {"bhava_bhava": br.bhava_bhava(RULES, ctx), "conditions": br.chart_conditions(RULES, ctx),
                    "life_areas": br.life_areas(RULES, ctx)}
            bad += [(i, k) for k, v in mine.items() if fingerprint(v) != g[k]]
        self.assertEqual(bad, [])

    def test_partial_chart_round1_equal_python(self):
        charts = random_charts(300, 2811)
        for i, c in enumerate(charts):
            for p in (("Rahu", "Ketu"), ("Moon",), ("Sun", "Moon", "Rahu", "Ketu"))[i % 3]:
                c["signs"].pop(p)
            if i % 2:
                c["degs"] = {}                                     # no degrees at all
        body = JS_CANON + """return job.map(c => {
            const lg = c.lagna + 1, pbr = {};
            for (const p of PL) if (c.signs[p] !== undefined) pbr[p] = c.signs[p] + 1;
            const ctx = ctxOf(c, lg, pbr), placed = PL.filter(p => ctx.signs[p] !== undefined);
            return {strength: fp(Object.fromEntries(placed.map(p => [p, s23StrengthDetail(ctx, p)]))),
                    overall: fp(Object.fromEntries(placed.map(p => [p, s23StrengthOverall(ctx, p)]))),
                    points: fp(Object.fromEntries(placed.map(p => [p, s23StrengthPoints(ctx, p)]))),
                    readings: fp(s23ChartReadings(ctx)), bhava_bhava: fp(s23BhavaBhava(ctx)),
                    degrees: fp(Object.fromEntries(placed.map(p => [p, s23DegreeStage(p, c.degs[p], ctx.age)]))),
                    life_areas: fp(s23LifeAreas(ctx))};
        });"""
        got = run_page(body, charts, self.tmp)
        bad = []
        for i, (c, g) in enumerate(zip(charts, got)):
            ctx = ctx_of(c)
            placed = [p for p in br.PLANET_ORDER if p in ctx["signs"]]
            mine = {"strength": {p: br.strength_detail(RULES, ctx, p) for p in placed},
                    "overall": {p: br.strength_overall(RULES, ctx, p) for p in placed},
                    "points": {p: br.strength_points(RULES, ctx, p) for p in placed},
                    "readings": br.chart_readings(RULES, ctx), "bhava_bhava": br.bhava_bhava(RULES, ctx),
                    "degrees": {p: br.degree_stage(RULES, p, c["degs"].get(p), ctx["age"]) for p in placed},
                    "life_areas": br.life_areas(RULES, ctx)}
            bad += [(i, k) for k, v in mine.items() if fingerprint(v) != g[k]]
        self.assertEqual(bad, [])

    def test_remedies_follow_the_houses_column(self):
        """Class of 29 Oct (D3): a planet's card lists the rows of its topic whose Houses include its house; a row the
        user adds (Venus, Houses 6) shows on Venus in the 6th only, as in Python."""
        mine = {"topic": "Venus", "text": "My own Venus remedy.", "source": "me", "houses": [6]}
        rules = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        rules["remedies"].append(mine)
        keys = [(p, h) for p in br.PLANET_ORDER for h in range(1, 13)]
        got = run_page("S23.remedies.push(job.row); return job.keys.map(([p, h]) => s23PlanetRemedies(p, h));",
                       {"row": mine, "keys": keys}, self.tmp)
        self.assertEqual(got, [br.planet_remedies(rules, p, h) for p, h in keys])
        self.assertIn({"text": mine["text"], "source": "me"}, got[keys.index(("Venus", 6))])
        self.assertTrue(got[keys.index(("Mercury", 2))])                  # her Mercury-in-the-2nd rows

    def test_dignity_claims_equal_python(self):
        """Her dignity sentences (spec 2026-10-13): the page's rules equal Python's, and the probe charts read the same."""
        import test_bhava_rules as tb
        import test_teacher_charts as tc
        rules = run_page("return {reading: S23_READING_CLAIMS, lordIn: S23_LORD_IN_CLAIMS};", None, self.tmp)
        self.assertEqual({(r["kind"], r["planet"], r["with"], r["house"], r["condition"]): (r["who"], r["flag"])
                          for r in rules["reading"]}, br.READING_CLAIMS)
        self.assertEqual({(r["lord_of"], r["sits_in"], r["condition"], r["exchange"]): (r["who"], r["flag"])
                          for r in rules["lordIn"]}, br.LORD_IN_CLAIMS)
        c3 = tc.CHARTS["S28_CHART_3"]
        probes = [(0, tb.PROBE_M1), (0, tb.PROBE_M2), (6, tb.PROBE_T1), (8, dict(c3["signs"], Sun=1)),
                  (8, {p: s for p, s in c3["signs"].items() if p != "Sun"}), (8, c3["signs"])]
        charts = [{"lagna": lg, "signs": dict(sg), "degs": {p: 15.0 for p in sg}, "waxing": None} for lg, sg in probes]
        body = JS_CANON + """return job.map(c => {
            const lg = c.lagna + 1, pbr = {};
            for (const p of PL) if (c.signs[p] !== undefined) pbr[p] = c.signs[p] + 1;
            const ctx = ctxOf(c, lg, pbr);
            return {readings: fp(s23ChartReadings(ctx)), bhava_bhava: fp(s23BhavaBhava(ctx)), life_areas: fp(s23LifeAreas(ctx))};
        });"""
        got = run_page(body, charts, self.tmp)
        for i, (c, g) in enumerate(zip(charts, got)):
            ctx = ctx_of(c)
            mine = {"readings": br.chart_readings(RULES, ctx), "bhava_bhava": br.bhava_bhava(RULES, ctx),
                    "life_areas": br.life_areas(RULES, ctx)}
            self.assertEqual([k for k, v in mine.items() if fingerprint(v) != g[k]], [], i)

    def test_edited_parivartana_row_equal_python(self):
        """The Parivartana rule follows the house pair, whatever the row's Condition or order — page = Python."""
        import copy
        import test_bhava_rules as tb
        chart = {"lagna": 0, "signs": dict(tb.PROBE_M2), "degs": {p: 15.0 for p in tb.PROBE_M2}, "waxing": None}
        for edit in ({"condition": "weak"}, {"lord_of": 12, "sits_in": 8}):
            body = JS_CANON + """const row = S23.bhava_lord_in.find(r => r.exchange && [8, 12].includes(r.lord_of) && [8, 12].includes(r.sits_in));
                Object.assign(row, EDIT);
                return job.map(c => {
                  const lg = c.lagna + 1, pbr = {};
                  for (const p of PL) if (c.signs[p] !== undefined) pbr[p] = c.signs[p] + 1;
                  return fp(s23BhavaBhava(ctxOf(c, lg, pbr)));
                });""".replace("EDIT", json.dumps(edit))
            got = run_page(body, [chart], self.tmp)[0]
            rules = copy.deepcopy(RULES)
            next(r for r in rules["bhava_lord_in"] if r["exchange"] and {r["lord_of"], r["sits_in"]} == {8, 12}).update(edit)
            self.assertEqual(fingerprint(br.bhava_bhava(rules, ctx_of(chart))), got, edit)

    BHAVA_JS = JS_CANON + """
        const BV = c => {
          const lg = c.lagna + 1, pbr = {};
          for (const p of PL) if (c.signs[p] !== undefined) pbr[p] = c.signs[p] + 1;
          const ctx = ctxOf(c, lg, pbr), layer2 = s23BhavaBhava(ctx);
          return {facts: Object.fromEntries(PL.filter(p => ctx.signs[p] !== undefined).map(p => [p, s23PlanetFacts(ctx, p)])),
                  bhava: [1,2,3,4,5,6,7,8,9,10,11,12].map(h => s23BhavaReading(ctx, h, layer2))};
        };"""

    @staticmethod
    def python_bhava(c):
        ctx = ctx_of(c)
        layer2 = br.bhava_bhava(RULES, ctx)
        return {"facts": {p: br.planet_facts(RULES, ctx, p) for p in br.PLANET_ORDER if p in ctx["signs"]},
                "bhava": [br.bhava_reading(RULES, ctx, h, layer2) for h in range(1, 13)]}

    def assert_bhava_equal(self, charts):
        got = run_page(self.BHAVA_JS + "return job.map(c => fp(BV(c)));", charts, self.tmp)
        bad = [i for i, (c, g) in enumerate(zip(charts, got)) if fingerprint(self.python_bhava(c)) != g]
        if bad:
            full = run_page(self.BHAVA_JS + "return BV(job);", charts[bad[0]], self.tmp)
            self.fail(f"{len(bad)} of {len(charts)} charts differ; first: chart {bad[0]}: "
                      f"{first_difference(self.python_bhava(charts[bad[0]]), full)}")

    def test_bhava_reading_equals_python_on_random_charts(self):
        """The Prediction read bhāva by bhāva (spec 2026-10-13): page = Python on 2,000 random charts."""
        self.assert_bhava_equal(random_charts(2000, 1968))

    def test_partial_chart_bhava_equal_python(self):
        charts = random_charts(300, 2812)
        for i, c in enumerate(charts):
            for p in (("Rahu", "Ketu"), ("Moon",), ("Sun", "Moon", "Rahu", "Ketu"))[i % 3]:
                c["signs"].pop(p)
            if i % 2:
                c["degs"] = {}                                     # no degrees at all
        self.assert_bhava_equal(charts)

    def test_simha_and_chart_3_equal_python(self):
        import test_bhava_rules as tb
        import test_teacher_charts as tc
        extra = {"gender": "Male", "age": 40.5, "maha": "Saturn", "bhukti": "Venus"}
        simha = dict(lagna=4, signs=dict(tb.SIMHA_SIGNS), degs=dict(tb.SIMHA_DEGS), waxing=True,
                     retro={"Rahu": True, "Ketu": True}, **extra)
        c3 = tc.CHARTS["S28_CHART_3"]
        chart3 = dict(lagna=c3["lagna"], signs=dict(c3["signs"]), degs=dict(c3["degs"]), waxing=False,
                      retro=dict(c3["retro"]), **extra)
        for c in (simha, chart3):
            full = run_page(self.BHAVA_JS + "return BV(job);", c, self.tmp)
            self.assertIsNone(first_difference(self.python_bhava(c), full))
            self.assertEqual(len(full["bhava"]), 12)

    def test_dasha_chain_parity(self):
        import calendar
        rnd = random.Random(29)
        cases = [(240 + 13 + 36 / 60 + 37 / 3600, "1982-06-08", "12:00:00", "2024-09-18T12:00:00")]
        for _ in range(60):
            y, m, d = rnd.randint(1930, 2020), rnd.randint(1, 12), rnd.randint(1, 28)
            hh, mm = rnd.randint(0, 23), rnd.randint(0, 59)
            now = _dt.datetime(y, m, d) + _dt.timedelta(days=rnd.uniform(-20, 140 * 365.25))
            cases.append((rnd.uniform(0, 360), f"{y:04d}-{m:02d}-{d:02d}", f"{hh:02d}:{mm:02d}:00",
                          now.strftime("%Y-%m-%dT%H:%M:%S")))
        body = """return job.map(([moon, dob, tob, now]) => {
            const D = buildDasha(moon, dob, tob), t = new Date(now + 'Z');
            return s23DashaChain(D, t).map(c => [c.level, c.lord, c.start.getTime() / 1000, c.end.getTime() / 1000]);
        });"""
        got = run_page(body, cases, self.tmp)
        epoch = lambda dt: calendar.timegm(dt.timetuple()) + dt.microsecond / 1e6
        for (moon, dob, tob, now), js in zip(cases, got):
            birth = _dt.datetime.fromisoformat(f"{dob}T{tob}")
            n = _dt.datetime.fromisoformat(now)
            py = br.dasha_chain(RULES, br.vimshottari(RULES, moon, birth, n), n)
            self.assertEqual([c[:2] for c in js], [[c["level"], c["lord"]] for c in py], (moon, dob, tob, now))
            for (a, b), c in zip([(x[2], x[3]) for x in js], py):
                self.assertAlmostEqual(a, epoch(c["start"]), delta=0.01)
                self.assertAlmostEqual(b, epoch(c["end"]), delta=0.01)

    def test_moon_waxing_matches_python_and_the_page_tithi(self):
        rnd = random.Random(7)
        pairs = [[rnd.uniform(0, 360), rnd.uniform(0, 360)] for _ in range(3000)]
        pairs += [[10.0, 10.0], [0.0, 180.0], [0.0, 179.999], [100.0, 99.0], [350.0, 170.0], [350.0, 169.9]]
        body = "return job.map(([s, m]) => [s23MoonWaxing(s, m), computeTithi(s, m).tithiNum <= 15]);"
        got = run_page(body, pairs, self.tmp)
        for (s, m), (js, tithi) in zip(pairs, got):
            self.assertEqual((js, tithi), (br.moon_waxing(s, m),) * 2, (s, m))

    def test_oracle_chart_in_the_page(self):
        c = {"lagna": 4, "signs": {"Moon": 6, "Ketu": 7, "Saturn": 9, "Jupiter": 10, "Mars": 3, "Sun": 2,
                                   "Venus": 2, "Mercury": 1, "Rahu": 1},
             "waxing": True, "degs": {p: 12.5 for p in br.PLANET_ORDER}}
        got = run_page(JS_CANON + "const r = layers(job); return {roles: r.roles, asp: r.graha_graha.aspects.map(a => [a.by, a.to, a.house_aspect])};",
                       c, self.tmp)
        self.assertEqual(got["roles"]["Saturn"], ["Maraka lord", "Dusthana lord", "Trishadaya lord"])
        self.assertEqual(len(got["asp"]), 12)


BROWSER_SCRIPT = r"""
const { chromium } = require(process.env.PW_MODULE);
const indexUrl = 'file://' + process.argv[2];
const shots = process.env.S23_ARTIFACT_DIR || '';
const BIRTHS = [
  {dob:'1990-05-15', tob:'06:30:00', lat:'19.08',  lon:'72.88',  tz:'5.5'},
  {dob:'1975-11-02', tob:'22:10:00', lat:'13.0',   lon:'77.6',   tz:'5.5'},
  {dob:'2001-02-28', tob:'13:45:00', lat:'51.5',   lon:'-0.12',  tz:'0'},
];
const EXTRACT = () => {
  const $ = (s, r = document) => [...r.querySelectorAll(s)];
  const norm = s => s.replace(/\s+/g, ' ').trim();
  const classes = {};
  $('#s23-classes-body table.s23-table[data-class]').forEach(t => {
    classes[t.dataset.class] = $('tbody tr[data-house]', t).map(tr => ({
      house: +tr.dataset.house, sign: +tr.dataset.sign, lord: tr.dataset.lord,
      lord_house: tr.dataset.lordHouse === '' ? null : +tr.dataset.lordHouse,
      skt: tr.querySelector('.s23-skt').textContent, abbr: tr.querySelector('.s23-abbr').textContent,
      planets: $('.s23-pl', tr).map(x => x.dataset.p), text: norm(tr.innerText)}));
  });
  const m = document.getElementById('s23-matrix');
  const bad = document.getElementById('s23-badhaka');
  const predict = document.getElementById('s23-predict-body');
  return {
    sid: currentChart.chart.sidereal, lagna: currentChart.lagnaRashi.n,
    classes, titles: $('#report details.section .section-title').map(x => x.textContent),
    classHeadings: $('#s23-classes-body .s23-class-block .s23-class-head').map(x => norm(x.innerText)),
    matrixHead: m ? $('thead th[data-class]', m).map(th => th.dataset.class) : null,
    matrix: m ? $('tbody tr[data-house]', m).map(tr => ({house: +tr.dataset.house,
              classes: $('td[data-class]', tr).filter(td => td.dataset.in === '1').map(td => td.dataset.class),
              cells: $('td[data-class]', tr).length})) : null,
    badhaka: bad ? {mode: bad.dataset.mode, house: +bad.dataset.house, sign: +bad.dataset.sign, lord: bad.dataset.lord,
                    occupants: bad.dataset.occupants ? bad.dataset.occupants.split(',') : [], text: norm(bad.innerText)} : null,
    readings: $('#s23-readings tbody tr[data-planet]').map(tr => ({planet: tr.dataset.planet, house: +tr.dataset.house,
              nature: tr.dataset.nature, classes: tr.dataset.classes ? tr.dataset.classes.split(',') : [],
              texts: $('li', tr).map(li => norm(li.innerText))})),
    fivestep: $('#s23-fivestep tbody tr[data-house]').map(tr => ({house: +tr.dataset.house, lord: tr.dataset.lord,
              lord_house: +tr.dataset.lordHouse, occupants: tr.dataset.occupants ? tr.dataset.occupants.split(',') : [],
              aspecting: tr.dataset.aspecting ? tr.dataset.aspecting.split(',') : [], karakas: tr.dataset.karakas ? tr.dataset.karakas.split(',') : []})),
    gb: $('#s23-predict-body .s23-gb').map(c => ({planet: c.dataset.planet, house: +c.dataset.house, status: c.dataset.status,
              dig: norm(c.querySelector('.s23-dig').textContent), digLine: norm((c.querySelector('.s23-dig-line') || {textContent: ''}).textContent),
              digbala: norm((c.querySelector('.s23-digbala-line') || {textContent: ''}).textContent),
              points: $('.s23-points > li', c).map(li => norm(li.innerText)),
              extra: $('.s23-extra > li', c).map(li => norm(li.innerText)),
              classTexts: $('.s23-class-texts > li', c).map(li => norm(li.innerText)),
              tags: $('.s23-tag', c).map(x => x.textContent)})),
    bb: $('#s23-bb tbody tr[data-lord-of]').map(tr => ({lord_of: +tr.dataset.lordOf, sits_in: +tr.dataset.sits, lord: tr.dataset.lord,
              status: tr.dataset.status, text: norm(tr.querySelector('.s23-text').textContent), tags: $('.s23-tag', tr).map(x => x.textContent),
              exchange: +(tr.dataset.exchange || 0), dictum: tr.dataset.dictum === '1',
              signLine: norm(tr.querySelector('.s23-sign-line').textContent), placement: norm(tr.querySelector('.s23-placement').textContent)})),
    gr: $('#s23-gr tbody tr[data-planet]').map(tr => ({planet: tr.dataset.planet, sign: +tr.dataset.sign, status: tr.dataset.status,
              tatwa: tr.dataset.tatwa, direction: tr.dataset.direction, varna: tr.dataset.varna, mode: tr.dataset.mode,
              dignity: tr.dataset.dignity, text: norm(tr.nextElementSibling.textContent), tags: $('.s23-tag', tr).map(x => x.textContent)})),
    conj: $('#s23-conj > li').map(li => ({a: li.dataset.a, b: li.dataset.b, house: +li.dataset.house, status: li.dataset.status,
              combust: li.dataset.combust, text: norm(li.querySelector('.s23-text').textContent),
              note: norm((li.querySelector('.s23-combust') || {textContent: ''}).textContent)})),
    asp: $('#s23-asp > li').map(li => ({by: li.dataset.by, to: li.dataset.to, h: +li.dataset.h, status: li.dataset.status,
              text: norm(li.querySelector('.s23-text').textContent), jup: !!li.querySelector('.s23-jup'),
              meanings: $('.s23-meanings li', li).map(x => norm(x.textContent))})),
    predictText: predict ? predict.innerText : '',
    classesText: document.getElementById('s23-classes-body').innerText,
  };
};
(async () => {
  const browser = await chromium.launch({headless: true});
  const ctx = await browser.newContext({viewport: {width: 1280, height: 900}});
  const blocked = [];
  await ctx.route('**/*', r => r.request().url().startsWith('file:') ? r.continue()
                                : (blocked.push(r.request().url()), r.abort()));
  const page = await ctx.newPage();
  const jsErrors = [];
  page.on('pageerror', e => jsErrors.push(String(e)));
  await page.goto(indexUrl);
  await page.click('#btn-manual');
  const out = {charts: [], jsErrors, blocked: null};
  for (const [i, b] of BIRTHS.entries()) {
    await page.fill('#f-dob', b.dob);
    await page.fill('#f-tob', b.tob);
    await page.fill('#f-lat', b.lat); await page.press('#f-lat', 'Tab');
    await page.fill('#f-lon', b.lon); await page.press('#f-lon', 'Tab');
    await page.fill('#f-tz', b.tz);
    await page.click('#btn-generate');
    await page.waitForSelector('#report.show');
    await page.click('#reportNav button:has-text("Bhāvas")');
    await page.click('.s23-view-btn[data-view="layer"]');      // these checks read the By-layer view (spec 2026-10-13-bhava-by-bhava)
    const d = await page.evaluate(EXTRACT);
    d.nav = await page.evaluate(() => {
      const grp = [...document.querySelectorAll('#reportNav button')].map(b => b.textContent);
      const mine = [...document.querySelectorAll('#report details.section')].filter(s => /Bhāva Analysis/.test(s.querySelector('.section-title').textContent))
        .map(s => ({title: s.querySelector('.section-title').textContent, grp: s.dataset.grp, shown: getComputedStyle(s).display !== 'none'}));
      return {grp, mine};
    });
    out.charts.push(d);
    if (i === 0) {
      await page.click('#reportNav button:has-text("Planetary")');
      out.hiddenElsewhere = await page.evaluate(() => [...document.querySelectorAll('#report details.section')]
        .filter(s => /Bhāva Analysis/.test(s.querySelector('.section-title').textContent)).map(s => getComputedStyle(s).display));
      await page.click('#reportNav button:has-text("Bhāvas")');
      out.crowded = await page.evaluate(() => {
        // every planet in one rāśi (Karka, 100°) with Rahu/Ketu in the same sign: all tables must still render
        const sid = {}; for (const p of S23_PLANETS) sid[p] = 100 + S23_PLANETS.indexOf(p) * 0.1;
        renderS23Sections(sid, 4);     // Lagna Karka: every planet in the 1st house
        const q = document.querySelector('#s23-classes-body table[data-class="Kendra"]');
        return {tables: document.querySelectorAll('#s23-classes-body table, #s23-predict-body table').length,
                kendraPlanets: [...q.querySelectorAll('.s23-pl')].map(x => x.dataset.p),
                cards: document.querySelectorAll('#s23-predict-body .s23-gb').length,
                conj: document.querySelectorAll('#s23-conj > li[data-a]').length,
                text: document.getElementById('s23-predict-body').innerText.length}; });
      await page.evaluate(() => renderS23Sections(currentChart.chart.sidereal, currentChart.lagnaRashi.n));
      out.noLagna = await page.evaluate(() => { renderS23Sections(currentChart.chart.sidereal, 0);
        return {classes: document.getElementById('s23-classes-body').innerText, predict: document.getElementById('s23-predict-body').innerText,
                tables: document.querySelectorAll('#s23-classes-body table, #s23-predict-body table').length}; });
      await page.evaluate(() => renderS23Sections(currentChart.chart.sidereal, currentChart.lagnaRashi.n));
      out.layout = {};
      if (shots) await page.locator('#s23-classes-body').screenshot({path: shots + '/s23_classes_desktop.png'});
      if (shots) await page.locator('#s23-predict-body').screenshot({path: shots + '/s23_predict_desktop.png'});
      await page.setViewportSize({width: 375, height: 800});
      out.layout.phone = await page.evaluate(() => ({vw: window.innerWidth, pageScrollW: document.documentElement.scrollWidth,
        wrappers: [...document.querySelectorAll('#s23-classes-body .table-scroll, #s23-predict-body .table-scroll')].map(w => {
          const tb = w.querySelector('table');
          return {w: Math.round(w.getBoundingClientRect().width), id: tb.id || tb.dataset.class || '',
                  scrolls: w.scrollWidth > w.clientWidth || tb.scrollWidth > tb.clientWidth}; })}));
      if (shots) await page.locator('#s23-classes-body').screenshot({path: shots + '/s23_classes_phone.png'});
      await page.setViewportSize({width: 1280, height: 900});
      await page.emulateMedia({media: 'print'});
      out.layout.print = await page.evaluate(() => {
        const sections = [...document.querySelectorAll('#report details.section')].filter(s => /Bhāva Analysis/.test(s.querySelector('.section-title').textContent));
        const skt = document.querySelector('#s23-classes-body .s23-skt'), abbr = document.querySelector('#s23-classes-body .s23-abbr');
        return {display: sections.map(s => getComputedStyle(s).display), skt: getComputedStyle(skt).display, abbr: getComputedStyle(abbr).display};
      });
      await page.setViewportSize({width: 695, height: 1000});
      out.layout.printA4 = await page.evaluate(() =>
        [...document.querySelectorAll('#s23-classes-body .table-scroll, #s23-predict-body .table-scroll')].map(w => {
          const t = w.querySelector('table');
          return {id: t.id || t.dataset.class || '', wrapClient: w.clientWidth, wrapScroll: w.scrollWidth, tableScroll: t.scrollWidth,
                  headers: [...t.querySelectorAll('thead th')].map(th => ({txt: th.innerText.replace(/\s+/g, ' ').trim(), cw: th.clientWidth,
                    sw: (() => { const r = document.createRange(); r.selectNodeContents(th); return Math.ceil(r.getBoundingClientRect().width); })()}))};
        }));
      await page.setViewportSize({width: 1280, height: 900});
      if (shots) await page.pdf({path: shots + '/s23_print.pdf', format: 'A4', printBackground: true});
      await page.emulateMedia({media: 'screen'});
    }
  }
  out.blocked = blocked;
  console.log(JSON.stringify(out));
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
"""


def _norm(s):
    return " ".join(str(s).split())


def page_chart(d):
    sid = d["sid"]
    signs = {p: int((sid[p] % 360) // 30) for p in br.PLANET_ORDER}
    degs = {p: (sid[p] % 360) - 30 * signs[p] for p in br.PLANET_ORDER}
    return d["lagna"] - 1, signs, degs, br.moon_waxing(sid["Sun"], sid["Moon"])


@unittest.skipUnless(PW, "playwright + chromium needed")
class BrowserSession23(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        env = dict(os.environ, PW_MODULE=PW, PLAYWRIGHT_BROWSERS_PATH="/opt/pw-browsers")
        import tempfile
        cls.tmp_dir = tempfile.TemporaryDirectory()
        script = pathlib.Path(cls.tmp_dir.name) / "browser.js"
        script.write_text(BROWSER_SCRIPT, encoding="utf-8")
        p = subprocess.run([NODE, str(script), str(INDEX)], capture_output=True, text=True, timeout=600, env=env)
        if p.returncode != 0:
            raise AssertionError(p.stderr[-2000:])
        cls.out = json.loads(p.stdout.strip().splitlines()[-1])

    @classmethod
    def tearDownClass(cls):
        cls.tmp_dir.cleanup()

    def test_no_js_errors_and_no_network(self):
        self.assertEqual(self.out["jsErrors"], [])
        # the page's own font and sheet-logger requests are blocked; the new sections must not add any host
        import urllib.parse
        hosts = {urllib.parse.urlparse(u).netloc for u in self.out["blocked"]}
        self.assertLessEqual(hosts, {"fonts.googleapis.com", "script.google.com"})

    def test_sections_sit_in_the_bhavas_group(self):
        for d in self.out["charts"]:
            self.assertEqual([m["title"] for m in d["nav"]["mine"]],
                             ["Bhāva Analysis — the 12 Houses", "Bhāva Analysis — The 10 Bhāva Classes",
                              "Bhāva Analysis — Prediction Layers"])
            bhavas = str(d["nav"]["grp"].index("Bhāvas (Houses)"))       # its place in the top navigation
            self.assertTrue(all(m["shown"] and m["grp"] == bhavas for m in d["nav"]["mine"]), d["nav"])
        self.assertEqual(self.out["hiddenElsewhere"], ["none", "none", "none"])

    def test_ten_class_tables_equal_python(self):
        for d in self.out["charts"]:
            lg, signs, degs, w = page_chart(d)
            want = br.classification_tables(RULES, lg, signs)
            self.assertEqual(list(d["classes"]), br.CLASS_ORDER)
            for name, rows in want.items():
                got = d["classes"][name]
                self.assertEqual([(r["house"], r["sign"], r["planets"], r["lord"], r["lord_house"]) for r in got],
                                 [(r["house"], r["sign"], r["planets"], r["lord"], r["lord_house"]) for r in rows], name)
                for r in got:
                    self.assertEqual(r["skt"], RULES["reference"]["RASHI"][r["sign"]]["sanskrit"])
                    self.assertEqual(r["abbr"], RULES["reference"]["RASHI"][r["sign"]]["english"][:3])
            self.assertEqual(len(d["classHeadings"]), 10)
            self.assertIn("Apachaya", d["classHeadings"][5])
            self.assertIn("1, 2, 4, 7, 8", d["classHeadings"][5])

    def test_matrix_has_12_rows_10_classes(self):
        for d in self.out["charts"]:
            lg, *_ = page_chart(d)
            self.assertEqual(d["matrixHead"], br.CLASS_ORDER)
            self.assertEqual(len(d["matrix"]), 12)
            self.assertTrue(all(r["cells"] == 10 for r in d["matrix"]))
            self.assertEqual([(r["house"], r["classes"]) for r in d["matrix"]],
                             [(r["house"], r["classes"]) for r in br.house_class_matrix(RULES, lg)])

    def test_badhaka_block(self):
        for d in self.out["charts"]:
            lg, signs, degs, w = page_chart(d)
            want = br.badhaka(RULES, lg, signs)
            b = d["badhaka"]
            self.assertEqual((b["mode"], b["house"], b["sign"], b["lord"], b["occupants"]),
                             (want["mode"], want["house"], want["sign"], want["lord"], want["occupants"]))
            self.assertIn("a sign, not the horoscope", b["text"])

    def test_readings_and_five_step_equal_python(self):
        for d in self.out["charts"]:
            lg, signs, degs, w = page_chart(d)
            want = br.class_readings(RULES, lg, signs)
            self.assertEqual([(r["planet"], r["house"], r["classes"], [_norm(x) for x in r["texts"]]) for r in want],
                             [(r["planet"], r["house"], r["classes"], r["texts"]) for r in d["readings"]])
            for r in d["readings"]:
                self.assertEqual(r["nature"], br.nature(r["planet"]))
            for h, got in zip(range(1, 13), d["fivestep"]):
                f = br.five_step(RULES, lg, signs, h)
                self.assertEqual((got["house"], got["lord"], got["lord_house"], got["occupants"]),
                                 (h, f["lord"], f["lord_house"], f["occupants"]))
                self.assertEqual(got["aspecting"], [f"{a['by']}:{a['house_aspect']}" for a in f["aspecting"]])
                self.assertEqual(got["karakas"], [f"{k['planet']}:{k['house']}" for k in f["karakas"]])

    def test_prediction_layers_equal_python_and_show_status_tags(self):
        for d in self.out["charts"]:
            lg, signs, degs, w = page_chart(d)
            for g, p in zip(d["gb"], br.PLANET_ORDER):
                want = br.graha_bhava(RULES, lg, signs, p, degs[p], w)
                self.assertEqual((g["planet"], g["house"], g["status"]), (p, want["house"], want["status"]))
                self.assertEqual(g["dig"], want["dignity"]["label"])
                self.assertEqual(g["digLine"], _norm(want["dignity_line"]))
                self.assertEqual(g["digbala"], _norm(want["digbala_line"]))
                self.assertEqual(g["points"], [_norm(x) for x in want["points"]])
                self.assertEqual(g["extra"], [_norm(x) for x in want["extra"]])
                self.assertEqual(g["classTexts"], [_norm(x) for x in want["class_texts"]])
                self.assertIn(want["status"], g["tags"])
            bb = br.bhava_bhava(RULES, br.context(lg, signs, degs))
            self.assertEqual(len(d["bb"]), len(bb))
            for r, want in zip(d["bb"], bb):
                self.assertEqual((r["lord_of"], r["sits_in"], r["lord"], r["status"], r["text"], r["exchange"], r["dictum"]),
                                 (want["lord_of"], want["sits_in"], want["lord"], want["status"], _norm(want["text"]),
                                  want["exchange"] or 0, bool(want["dictum"])))
                self.assertEqual(r["signLine"], _norm(want["sign_line"]))
                self.assertEqual(r["placement"], _norm(want["placement_line"]))
                self.assertIn(want["status"], r["tags"])
            for r, want in zip(d["gr"], br.graha_rashi(RULES, lg, signs, degs)):
                self.assertEqual((r["planet"], r["sign"], r["status"], r["tatwa"], r["direction"], r["varna"], r["mode"], r["dignity"], r["text"]),
                                 (want["planet"], want["sign"], want["status"], want["tatwa"], want["direction"], want["varna"],
                                  want["mode"], want["dignity"], _norm(want["text"])))
            gg = br.graha_graha(RULES, lg, signs, degs)
            self.assertEqual([(c["a"], c["b"], c["house"], c["status"], _norm(c["text"])) for c in gg["conjunctions"]],
                             [(c["a"], c["b"], c["house"], c["status"], c["text"]) for c in d["conj"]])
            self.assertEqual([c["note"] for c in d["conj"]], [_norm(c["combust_note"]) for c in gg["conjunctions"]])
            self.assertEqual([(a["by"], a["to"], a["house_aspect"], a["status"], _norm(a["text"]), a["jupiter_flag"],
                              [_norm(m) for m in a["meanings"]]) for a in gg["aspects"]],
                             [(a["by"], a["to"], a["h"], a["status"], a["text"], a["jup"], a["meanings"]) for a in d["asp"]])
            self.assertIn("taught", d["predictText"].lower())      # the legend explains the tags
            self.assertIn("curated", d["predictText"].lower())

    def test_crowded_chart_still_renders(self):
        c = self.out["crowded"]
        self.assertEqual(c["tables"], 16)                      # matrix, ten classes, readings, five-step, bhava+bhava, graha+rashi, planets
        self.assertEqual(c["cards"], 9)
        self.assertEqual(c["conj"], 36)                      # nine planets in one sign: every pair is a conjunction
        self.assertEqual(c["kendraPlanets"], br.PLANET_ORDER)  # Lagna 4 is Karka, so all nine sit in the 1st, a Kendra
        self.assertGreater(c["text"], 5000)

    def test_sections_explain_missing_lagna(self):
        n = self.out["noLagna"]
        self.assertEqual(n["tables"], 0)
        self.assertIn("Lagna", n["classes"])
        self.assertIn("Lagna", n["predict"])

    def test_phone_tables_scroll_in_their_box(self):
        ph = self.out["layout"]["phone"]
        self.assertLessEqual(ph["pageScrollW"], ph["vw"] + 1, "the page itself must not scroll sideways")
        self.assertTrue(ph["wrappers"])
        for w in ph["wrappers"]:
            self.assertLessEqual(w["w"], ph["vw"], w)
        self.assertTrue(next(w for w in ph["wrappers"] if w["id"] == "s23-matrix")["scrolls"])

    def test_print_fits_a4_without_clipped_headers(self):
        pr = self.out["layout"]["print"]
        self.assertNotIn("none", pr["display"])
        self.assertEqual((pr["skt"], pr["abbr"]), ("none", "inline"))
        wraps = self.out["layout"]["printA4"]
        self.assertTrue(wraps)
        for w in wraps:
            self.assertLessEqual(w["wrapScroll"], w["wrapClient"] + 1, w)
            self.assertLessEqual(w["tableScroll"], w["wrapClient"] + 1, w)
            for h in w["headers"]:
                self.assertLessEqual(h["sw"], h["cw"] + 1, (w["id"], h))


DASHA_SCRIPT = r"""
const { chromium } = require(process.env.PW_MODULE);
const indexUrl = 'file://' + process.argv[2];
const shots = process.env.S23_ARTIFACT_DIR || '';
const NOW = '2026-10-08T12:00:00Z';
const BIRTHS = [
  {dob:'1990-05-15', tob:'06:30:00', lat:'19.08',  lon:'72.88',  tz:'5.5'},
  {dob:'1975-11-02', tob:'22:10:00', lat:'13.0',   lon:'77.6',   tz:'5.5'},
  {dob:'2001-02-28', tob:'13:45:00', lat:'51.5',   lon:'-0.12',  tz:'0'},
];
const EXTRACT = () => {
  const $ = (s, r = document) => [...r.querySelectorAll(s)];
  const norm = s => s.replace(/\s+/g, ' ').trim();
  const body = document.getElementById('s23-dasha-body');
  const run = body.querySelector('.s23-running');
  const part = k => { const e = run && run.querySelector('.s23-run-' + k);
    return e ? {lord: e.dataset.lord, roles: $('.s23-role', e).map(c => c.dataset.role), text: $('.s23-run-text li', e).map(li => norm(li.innerText))} : null; };
  return {
    sid: currentChart.chart.sidereal, lagna: currentChart.lagnaRashi.n, dob: currentChart.dob, tob: currentChart.tob,
    nav: $('#reportNav button').map(b => b.textContent),
    sectionTitles: $('#report details.section .section-title').map(x => x.textContent),
    dashaSection: (() => { const s = body.closest('details'); return {grp: s.dataset.grp, shown: getComputedStyle(s).display !== 'none', title: s.querySelector('.section-title').textContent}; })(),
    predictiveTabs: $('#reportTabs .rtab').map(b => b.dataset.tab), activeTab: $('#reportTabs .rtab.active').map(b => b.dataset.tab),
    panes: $('#report .rpane').map(p => ({id: p.id, display: getComputedStyle(p).display})),
    oldPane: !!document.getElementById('pane-dasha'),
    heads: $('#report h4.pane-h').filter(h => /Vimśottarī Daśā/.test(h.textContent)).length,
    running: run ? {maha: part('maha'), bhukti: part('bhukti'), dataMaha: run.dataset.maha, dataBhukti: run.dataset.bhukti} : null,
    roles: $('#s23-roles tbody tr[data-planet]').map(tr => ({planet: tr.dataset.planet, roles: tr.dataset.roles ? tr.dataset.roles.split(',') : [],
              owns: tr.dataset.owns ? tr.dataset.owns.split(',').map(Number) : [], in: +tr.dataset.in})),
    watch: $('#s23-watch tbody tr[data-maha]').map(tr => ({maha: tr.dataset.maha, bhukti: tr.dataset.bhukti, kind: tr.dataset.kind,
              start: +tr.dataset.start, end: +tr.dataset.end, roles: tr.dataset.roles.split(',')})),
    blocks: $('#s23-dasha-body .maha-block').map(b => ({maha: b.dataset.maha, headRoles: $('.maha-head .s23-role', b).map(c => c.dataset.role),
              rows: $('tbody tr[data-bhukti]', b).map(tr => ({bhukti: tr.dataset.bhukti, now: tr.classList.contains('now'),
                                                              roles: $('.s23-role', tr).map(c => c.dataset.role)}))})),
    tara: $('#s23-tara tbody tr[data-count]').map(tr => ({count: +tr.dataset.count, tara: tr.dataset.tara, nakshatra: tr.dataset.nak,
              lord: tr.dataset.lord, start: +tr.dataset.start, end: +tr.dataset.end, cells: $('td', tr).map(td => norm(td.innerText))})),
    taraPeriods: $('#s23-tara-periods tbody tr[data-maha]').map(tr => ({maha: tr.dataset.maha, bhukti: tr.dataset.bhukti, tara: tr.dataset.tara,
              both: tr.dataset.both === 'yes', bothClass: tr.classList.contains('both'), start: +tr.dataset.start, end: +tr.dataset.end})),
    taraChips: $('#s23-dasha-body .maha-block').map(b => ({head: $('.maha-head .s23-tara', b).map(c => c.dataset.tara),
              rows: $('tbody tr[data-bhukti]', b).map(tr => $('.s23-tara', tr).map(c => c.dataset.tara))})),
    text: body.innerText,
  };
};
(async () => {
  const browser = await chromium.launch({headless: true});
  const ctx = await browser.newContext({viewport: {width: 1280, height: 900}, timezoneId: 'UTC'});
  const blocked = [];
  await ctx.route('**/*', r => r.request().url().startsWith('file:') ? r.continue()
                                : (blocked.push(r.request().url()), r.abort()));
  const page = await ctx.newPage();
  const jsErrors = [];
  page.on('pageerror', e => jsErrors.push(String(e)));
  await page.clock.install({time: new Date(NOW)});
  await page.goto(indexUrl);
  await page.click('#btn-manual');
  const out = {charts: [], jsErrors, now: NOW};
  for (const [i, b] of BIRTHS.entries()) {
    await page.fill('#f-dob', b.dob);
    await page.fill('#f-tob', b.tob);
    await page.fill('#f-lat', b.lat); await page.press('#f-lat', 'Tab');
    await page.fill('#f-lon', b.lon); await page.press('#f-lon', 'Tab');
    await page.fill('#f-tz', b.tz);
    await page.click('#btn-generate');
    await page.waitForSelector('#report.show');
    await page.click('#reportNav button:has-text("Daśā")');
    const d = await page.evaluate(EXTRACT);
    d.tz = parseFloat(b.tz);
    out.charts.push(d);
    if (i === 0) {
      if (shots) await page.locator('#s23-dasha-body').screenshot({path: shots + '/s23_dasha_desktop.png'});
      out.predictiveHiddenOnDasha = await page.evaluate(() => [...document.querySelectorAll('#report details.section')]
        .filter(s => /Predictive/.test(s.querySelector('.section-title').textContent)).map(s => getComputedStyle(s).display));
      await page.click('#reportNav button:has-text("Predictive")');
      out.predictiveShown = await page.evaluate(() => ({
        dasha: getComputedStyle(document.getElementById('s23-dasha-body').closest('details')).display,
        combos: getComputedStyle(document.getElementById('pane-combos')).display,
        active: [...document.querySelectorAll('#reportTabs .rtab.active')].map(b => b.dataset.tab)}));
      await page.emulateMedia({media: 'print'});
      out.print = await page.evaluate(() => ({dasha: getComputedStyle(document.getElementById('s23-dasha-body').closest('details')).display,
        heads: [...document.querySelectorAll('#report h4.pane-h')].filter(h => /Vimśottarī Daśā/.test(h.textContent)).length}));
      await page.setViewportSize({width: 375, height: 800});
      out.phone = await page.evaluate(() => ({vw: window.innerWidth, pageScrollW: document.documentElement.scrollWidth}));
      await page.setViewportSize({width: 1280, height: 900});
      if (shots) await page.pdf({path: shots + '/s23_dasha_print.pdf', format: 'A4', printBackground: true});
      await page.emulateMedia({media: 'screen'});
      out.noLagna = await page.evaluate(() => { renderS23Dasha(buildDasha(currentChart.chart.sidereal.Moon, currentChart.dob, currentChart.tob), null, new Date());
        return document.getElementById('s23-dasha-body').innerText; });
      await page.evaluate(() => renderPredictive());
      out.runPart = await page.evaluate(() => ({
        onlyMahaRole: document.createElement('div').appendChild(Object.assign(document.createElement('div'), {innerHTML: s23RunPart("bhukti", "Bhukti", {lord: "Venus", roles: [], text: []}, ["Trishadaya lord"])})).innerText,
        noRole: document.createElement('div').appendChild(Object.assign(document.createElement('div'), {innerHTML: s23RunPart("bhukti", "Bhukti", {lord: "Sun", roles: [], text: []}, [])})).innerText}));
    }
  }
  out.blocked = blocked;
  console.log(JSON.stringify(out));
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
"""


def _ms_naive(d):
    return d.replace(tzinfo=__import__("datetime").timezone.utc).timestamp() * 1000


@unittest.skipUnless(PW, "playwright + chromium needed")
class BrowserDasha(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        env = dict(os.environ, PW_MODULE=PW, PLAYWRIGHT_BROWSERS_PATH="/opt/pw-browsers")
        import tempfile
        cls.tmp_dir = tempfile.TemporaryDirectory()
        script = pathlib.Path(cls.tmp_dir.name) / "dasha.js"
        script.write_text(DASHA_SCRIPT, encoding="utf-8")
        p = subprocess.run([NODE, str(script), str(INDEX)], capture_output=True, text=True, timeout=600, env=env)
        if p.returncode != 0:
            raise AssertionError(p.stderr[-2000:])
        cls.out = json.loads(p.stdout.strip().splitlines()[-1])
        import datetime
        cls.now = datetime.datetime(2026, 10, 8, 12, 0, 0)

    @classmethod
    def tearDownClass(cls):
        cls.tmp_dir.cleanup()

    def python_dasha(self, d):
        import datetime
        lg, signs, degs, w = page_chart(d)
        y, m, dd = map(int, d["dob"].split("-"))
        hh, mm, ss = (list(map(int, d["tob"].split(":"))) + [0, 0, 0])[:3]
        # the page dates the daśā from the birth instant in UT (local clock time minus the UTC offset)
        birth = datetime.datetime(y, m, dd, hh, mm, ss) - datetime.timedelta(hours=d["tz"])
        dasha = br.vimshottari(RULES, d["sid"]["Moon"], birth, self.now)
        return lg, signs, dasha, br.planet_roles(RULES, lg, signs)

    def test_no_js_errors(self):
        self.assertEqual(self.out["jsErrors"], [])

    def test_top_level_nav_has_dasha_button(self):
        for d in self.out["charts"]:
            self.assertIn("Daśā–Bhukti", d["nav"])
            # Daśā–Bhukti, then Life areas (Session 27), then Predictive & Remedies
            self.assertEqual(d["nav"].index("Daśā–Bhukti") + 2, d["nav"].index("Predictive & Remedies"))
            self.assertEqual(d["nav"][d["nav"].index("Daśā–Bhukti") + 1], "Life areas")
            self.assertEqual(d["dashaSection"]["title"], "Daśā–Bhukti — Vimśottarī")
            self.assertTrue(d["dashaSection"]["shown"])
        self.assertEqual(self.out["predictiveHiddenOnDasha"], ["none"])

    def test_pill_removed_and_dasha_printed_once(self):
        for d in self.out["charts"]:
            self.assertNotIn("dasha", d["predictiveTabs"])
            self.assertFalse(d["oldPane"])
            self.assertEqual(d["heads"], 1)
            self.assertEqual(d["predictiveTabs"][0], "combos")        # Transit is a main tab (17 Dec 2026)
            self.assertEqual(d["activeTab"], ["combos"])
        self.assertEqual(self.out["print"], {"dasha": "block", "heads": 1})
        ps = self.out["predictiveShown"]
        self.assertEqual((ps["dasha"], ps["combos"], ps["active"]), ("none", "block", ["combos"]))
        self.assertLessEqual(self.out["phone"]["pageScrollW"], self.out["phone"]["vw"] + 1)

    def test_running_pair_matches_python(self):
        for d in self.out["charts"]:
            lg, signs, dasha, roles = self.python_dasha(d)
            want = br.running_roles(RULES, dasha, roles)
            run = d["running"]
            self.assertEqual((run["dataMaha"], run["dataBhukti"]), (dasha["cur_maha"]["lord"], dasha["cur_bhukti"]["lord"]))
            for k in ("maha", "bhukti"):
                self.assertEqual(run[k]["lord"], want[k]["lord"])
                self.assertEqual(run[k]["roles"], want[k]["roles"])
                self.assertEqual(run[k]["text"], [_norm(x) for x in want[k]["text"]])

    def test_roles_table_equals_python(self):
        for d in self.out["charts"]:
            lg, signs, dasha, roles = self.python_dasha(d)
            self.assertEqual([r["planet"] for r in d["roles"]], br.PLANET_ORDER)
            for r in d["roles"]:
                self.assertEqual(r["roles"], roles[r["planet"]])
                self.assertEqual(r["owns"], [h for h in range(1, 13) if br.house_lord(RULES, lg, h) == r["planet"]])
                self.assertEqual(r["in"], br.house_of(lg, signs[r["planet"]]))

    def test_watch_periods_equal_python(self):
        for d in self.out["charts"]:
            lg, signs, dasha, roles = self.python_dasha(d)
            want = br.watch_periods(RULES, dasha, roles, self.now, years=10)
            self.assertEqual(len(d["watch"]), len(want))
            for g, w in zip(d["watch"], want):
                self.assertEqual((g["maha"], g["bhukti"], g["kind"], g["roles"]), (w["maha"], w["bhukti"], w["kind"], w["roles"]))
                self.assertAlmostEqual(g["start"], _ms_naive(w["start"]), delta=1000)
                self.assertAlmostEqual(g["end"], _ms_naive(w["end"]), delta=1000)

    def test_role_chips_on_bhukti_rows(self):
        for d in self.out["charts"]:
            lg, signs, dasha, roles = self.python_dasha(d)
            self.assertEqual([b["maha"] for b in d["blocks"]], [t["lord"] for t in dasha["timeline"]])
            for b, t in zip(d["blocks"], dasha["timeline"]):
                self.assertEqual(b["headRoles"], roles[t["lord"]])
                self.assertEqual([r["bhukti"] for r in b["rows"]], [x["lord"] for x in t["bhuktis"]])
                for r in b["rows"]:
                    self.assertEqual(r["roles"], br._applicable_roles(roles[r["bhukti"]], False))
            current = [(b["maha"], r["bhukti"]) for b in d["blocks"] for r in b["rows"] if r["now"]]
            self.assertEqual(current, [(dasha["cur_maha"]["lord"], dasha["cur_bhukti"]["lord"])])

    def test_troublesome_stars_equal_python(self):
        # request of 13 Dec 2026: the 3rd, 5th and 7th stars from the birth star and the Mahādaśās of their lords
        for d in self.out["charts"]:
            lg, signs, dasha, roles = self.python_dasha(d)
            want = br.tara_lords(RULES, dasha["nak_index"])
            self.assertEqual([(g["count"], g["tara"], g["nakshatra"], g["lord"]) for g in d["tara"]],
                             [(w["count"], w["tara"], w["nakshatra"], w["lord"]) for w in want])
            for g, k in zip(d["tara"], (2, 4, 6)):                 # always the 3rd, 5th and 7th Mahādaśās
                t = dasha["timeline"][k]
                self.assertEqual(t["lord"], g["lord"])
                self.assertAlmostEqual(g["start"], _ms_naive(t["start"]), delta=1000)
                self.assertAlmostEqual(g["end"], _ms_naive(t["end"]), delta=1000)
            for g, w in zip(d["tara"], want):
                self.assertIn(w["meaning"], g["cells"][2])

    def test_troublesome_bhuktis_equal_python(self):
        for d in self.out["charts"]:
            lg, signs, dasha, roles = self.python_dasha(d)
            want = br.tara_periods(RULES, dasha, self.now, 30)
            self.assertTrue(want)
            self.assertEqual([(g["maha"], g["bhukti"], g["tara"], g["both"], g["bothClass"]) for g in d["taraPeriods"]],
                             [(w["maha"], w["bhukti"], w["tara"], w["both"], w["both"]) for w in want])
            for g, w in zip(d["taraPeriods"], want):
                self.assertAlmostEqual(g["start"], _ms_naive(w["start"]), delta=1000)
                self.assertAlmostEqual(g["end"], _ms_naive(w["end"]), delta=1000)

    def test_troublesome_chips_in_the_tables(self):
        for d in self.out["charts"]:
            lg, signs, dasha, roles = self.python_dasha(d)
            tara = {t["lord"]: t["tara"] for t in br.tara_lords(RULES, dasha["nak_index"])}
            chip = lambda lord: [tara[lord]] if lord in tara else []
            self.assertEqual([b["head"] for b in d["taraChips"]], [chip(t["lord"]) for t in dasha["timeline"]])
            self.assertEqual([b["rows"] for b in d["taraChips"]],
                             [[chip(x["lord"]) for x in t["bhuktis"]] for t in dasha["timeline"]])

    def test_troublesome_section_needs_no_lagna(self):
        self.assertIn("Troublesome daśās", self.out["noLagna"])
        self.assertIn("Troublesome Bhuktis", self.out["noLagna"])
        for d in self.out["charts"]:
            self.assertIn("counted as 1", d["text"])

    def test_indicative_wording_present(self):
        for d in self.out["charts"]:
            self.assertIn("indicative", d["text"].lower())
            self.assertNotRegex(d["text"].lower(), r"will die|certainly|definitely")
        for d in self.out["charts"]:
            self.assertIn("before the time of death is promised", d["text"])      # the role legend quotes the slide

    def test_running_bhukti_whose_only_role_is_mahadasha_only_is_explained(self):
        p = self.out["runPart"]
        self.assertIn("Trishadaya", p["onlyMahaRole"])
        self.assertIn("Mahādaśā only", p["onlyMahaRole"])
        self.assertNotIn("holds none of the six roles", p["onlyMahaRole"])
        self.assertIn("holds none of the six roles", p["noRole"])

    def test_missing_lagna_still_shows_the_daśā_with_a_note(self):
        self.assertIn("Lagna", self.out["noLagna"])
        self.assertIn("Mahādaśā", self.out["noLagna"])


# ------------------------------------------------------------------------------------------ Excel calculator
SOFFICE = shutil.which("soffice") or shutil.which("libreoffice")
try:
    import openpyxl
except ImportError:  # pragma: no cover
    openpyxl = None

CALC_NOW = None


def _lo_recalc(paths, outdir):
    import tempfile
    profile = tempfile.mkdtemp(prefix="lo_profile_")
    try:
        subprocess.run([SOFFICE, f"-env:UserInstallation={pathlib.Path(profile).resolve().as_uri()}", "--headless",
                        "--convert-to", "xlsx", "--outdir", str(outdir), *map(str, paths)],
                       check=True, capture_output=True, timeout=900)
    finally:
        shutil.rmtree(profile, ignore_errors=True)


def _waxing_of(c):
    lon = lambda p: c["signs"][p] * 30 + c["degs"][p]
    return br.moon_waxing(lon("Sun"), lon("Moon"))


def calc_charts(n, seed):
    import datetime
    rnd = random.Random(seed)
    out = []
    for c in random_charts(n, seed):
        c["birth"] = datetime.datetime(rnd.randint(1940, 2010), rnd.randint(1, 12), rnd.randint(1, 28),
                                       rnd.randint(0, 23), rnd.randint(0, 59), 0)
        c["waxing"] = _waxing_of(c)       # the sheet derives it from the Sun and Moon longitudes
        out.append(c)
    return out


def condition_charts():
    """The teacher's worked charts plus charts that make the rarer conditional readings hold."""
    import datetime
    import test_teacher_charts as tc
    out = []
    for name in ("S23_2024_A", "S23_2024_B", "S23_2024_C", "S23_2024_D", "S27_CHART_2"):
        c = dict(tc.CHARTS[name], birth=datetime.datetime(1995, 3, 10, 8, 30), gender="Female")
        out.append(c)
    base = {p: 7 for p in br.PLANET_ORDER}                                  # Simha Lagna; all in Vrischika (4th) …
    out.append({"lagna": 4, "signs": dict(base, Saturn=4, Rahu=1, Ketu=7), "degs": {p: 12.0 for p in br.PLANET_ORDER},
                "retro": {"Saturn": True, "Rahu": True, "Ketu": True}, "birth": datetime.datetime(2001, 6, 1, 4, 0), "gender": "Male"})
    out.append({"lagna": 4, "signs": dict(base, Saturn=1, Sun=1, Rahu=2, Ketu=8), "degs": dict({p: 12.0 for p in br.PLANET_ORDER}, Saturn=10.0),
                "retro": {}, "birth": datetime.datetime(2002, 2, 2, 2, 0), "gender": None})   # Saturn combust in the 10th, young
    for c in out:
        c["waxing"] = _waxing_of(c)
    return out


def round1_charts():
    """Her Chart 3 (S28) and charts that put planets at 0 degree, in the Infant band and in the old band, for a young
    and an older native (Sessions 28-29)."""
    import datetime
    import test_teacher_charts as tc
    out = [dict(tc.CHARTS["S28_CHART_3"], birth=datetime.datetime(1985, 6, 15, 10, 0), gender="Male")]
    degs = {"Sun": 0.0, "Moon": 0.01, "Mars": 0.5, "Mercury": 26.0, "Jupiter": 5.999, "Venus": 6.0, "Saturn": 29.999,
            "Rahu": 26.5, "Ketu": 26.5}
    for lagna, birth in ((3, datetime.datetime(2000, 3, 3, 3, 0)), (9, datetime.datetime(1996, 9, 9, 9, 0))):
        signs = {"Sun": 9, "Moon": 3, "Mars": 6, "Mercury": 9, "Jupiter": 0, "Venus": 9, "Saturn": 2, "Rahu": 9, "Ketu": 3}
        out.append({"lagna": lagna, "signs": signs, "degs": degs, "retro": {}, "birth": birth, "gender": None})
    for c in out:
        c["waxing"] = _waxing_of(c)
    return out


def dignity_boundary_charts(n=36):
    """Every planet placed at sign/degree values that straddle the exaltation, debilitation and MT boundaries."""
    import datetime
    ref = RULES["reference"]
    charts = []
    for k in range(n):
        signs, degs = {}, {}
        for i, p in enumerate(br.PLANET_ORDER):
            dd = ref["DIGNITY_DEG"].get(p)
            pool = [0.0, 0.5, 14.99, 29.99]
            if dd:
                pool += [dd["exD"], dd["exD"] - 1, dd["exD"] + 1, dd["exD"] - 1.01, dd["exD"] + 1.01,
                         dd["deD"], dd["deD"] - 1, dd["deD"] + 1, dd["mt"][0], dd["mt"][1], dd["mt"][1] + 0.01,
                         max(dd["mt"][0] - 0.01, 0)]
            degs[p] = round(min(pool[(k * 5 + i * 3) % len(pool)], 29.99), 2)     # a degree in a sign is below 30
            home = [dd["exR"], dd["deR"], dd["mtR"]][k % 3] - 1 if dd else (k + i) % 12
            signs[p] = home if (k // 3 + i) % 2 == 0 else (home + k // 3 + i) % 12
        c = {"lagna": k % 12, "signs": signs, "degs": degs, "birth": datetime.datetime(1990, 1, 1)}
        c["waxing"] = _waxing_of(c)
        charts.append(c)
    return charts


@unittest.skipUnless(SOFFICE and openpyxl, "LibreOffice and openpyxl are needed for the Excel check")
class ExcelSession23(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import datetime
        import tempfile
        import make_session23_xlsx as mx
        cls.mx = mx
        cls.tmp_dir = tempfile.TemporaryDirectory()
        tmp = pathlib.Path(cls.tmp_dir.name)
        cls.now = datetime.datetime(2026, 10, 8, 12, 0, 0)
        base = tmp / "base.xlsx"
        mx.build_workbook(base)
        cls.charts = calc_charts(24, 77) + dignity_boundary_charts() + condition_charts() + round1_charts()
        src = tmp / "in"
        src.mkdir()
        paths = []
        for i, c in enumerate(cls.charts):
            wb = openpyxl.load_workbook(base)
            mx.set_inputs(wb, c, cls.now)
            f = src / f"chart{i:02d}.xlsx"
            wb.save(f)
            paths.append(f)
        out = tmp / "out"
        out.mkdir()
        _lo_recalc(paths, out)
        cls.books = [openpyxl.load_workbook(out / p.name, data_only=True) for p in paths]

    @classmethod
    def tearDownClass(cls):
        cls.tmp_dir.cleanup()

    def each(self, count=None):
        for i, (c, wb) in enumerate(zip(self.charts, self.books)):
            if count is None or i < count:
                yield i, c, wb

    def ctx_of(self, c):
        d = br.dasha_now(RULES, c["signs"]["Moon"] * 30 + c["degs"]["Moon"], c["birth"], self.now)
        return br.context(c["lagna"], c["signs"], c["degs"], c["waxing"], c.get("retro"), c.get("gender"),
                          d["age"], d["maha"], d["bhukti"])

    def test_class_tables_equal_python(self):
        mx = self.mx
        for i, c, wb in self.each(24):
            ws = wb[mx.PREFIX + "Classes_Calc"]
            want = br.classification_tables(RULES, c["lagna"], c["signs"])
            for name in br.CLASS_ORDER:
                rows = [r for r in range(mx.CLASS_ROW0, mx.CLASS_ROW0 + mx.CLASS_ROWS) if ws.cell(row=r, column=1).value == name]
                got = [(ws.cell(row=r, column=2).value, ws.cell(row=r, column=3).value,
                        ws.cell(row=r, column=4).value or "", ws.cell(row=r, column=5).value, ws.cell(row=r, column=6).value) for r in rows]
                exp = [(r["house"], RULES["reference"]["RASHI"][r["sign"]]["sanskrit"], ", ".join(r["planets"]), r["lord"], r["lord_house"])
                       for r in want[name]]
                self.assertEqual(got, exp, (i, name))

    def test_matrix_and_badhaka_equal_python(self):
        mx = self.mx
        for i, c, wb in self.each(24):
            ws = wb[mx.PREFIX + "Classes_Calc"]
            want = br.house_class_matrix(RULES, c["lagna"])
            got = [[ws.cell(row=mx.MATRIX_ROW0 + 1 + h, column=3 + k).value for k in range(10)] for h in range(12)]
            self.assertEqual(got, [[1 if n in r["classes"] else 0 for n in br.CLASS_ORDER] for r in want], i)
            self.assertEqual([ws.cell(row=mx.MATRIX_ROW0 + 1 + h, column=13).value or "" for h in range(12)],
                             [", ".join(r["classes"]) for r in want], i)
            b = br.badhaka(RULES, c["lagna"], c["signs"])
            self.assertEqual((ws.cell(row=mx.BADHAKA_ROW, column=2).value, ws.cell(row=mx.BADHAKA_ROW, column=3).value,
                              ws.cell(row=mx.BADHAKA_ROW, column=4).value, ws.cell(row=mx.BADHAKA_ROW, column=5).value,
                              ws.cell(row=mx.BADHAKA_ROW, column=6).value or ""),
                             (b["mode"], b["house"], RULES["reference"]["RASHI"][b["sign"]]["sanskrit"], b["lord"], ", ".join(b["occupants"])), i)

    def test_roles_equal_python(self):
        mx = self.mx
        for i, c, wb in self.each(24):
            ws = wb[mx.PREFIX + "Roles_Calc"]
            want = br.planet_roles(RULES, c["lagna"], c["signs"])
            for k, p in enumerate(br.PLANET_ORDER):
                r = mx.ROLES_ROW0 + k
                self.assertEqual(ws.cell(row=r, column=1).value, p)
                flags = [ws.cell(row=r, column=2 + j).value for j in range(6)]
                self.assertEqual(flags, [1 if role in want[p] else 0 for role in br.ROLE_ORDER], (i, p))
                self.assertEqual(ws.cell(row=r, column=8).value or "", ", ".join(want[p]), (i, p))

    def test_graha_bhava_text_equals_python(self):
        mx = self.mx
        for i, c, wb in self.each(24):
            ws = wb[mx.PREFIX + "Predict_Calc"]
            ctx = self.ctx_of(c)
            for k, p in enumerate(br.PLANET_ORDER):
                r = mx.PREDICT_ROW0 + k
                want = br.graha_bhava(RULES, c["lagna"], c["signs"], p, c["degs"][p], c["waxing"], ctx=ctx)
                got = {name: ws.cell(row=r, column=col).value for name, col in mx.PREDICT_COLS.items()}
                self.assertEqual(got["planet"], p)
                self.assertEqual(got["house"], want["house"], (i, p))
                self.assertEqual(got["nature"], br.nature(p), (i, p))
                self.assertEqual(got["status"], want["status"], (i, p))
                self.assertEqual(got["points"], "\n\n".join(want["points"]), (i, p))
                self.assertEqual(got["extra"] or "", "\n".join(want["extra"]), (i, p))
                self.assertEqual(got["dignity"], want["dignity"]["label"], (i, p))
                self.assertEqual(got["dignity_line"] or "", want["dignity_line"], (i, p))
                self.assertEqual(got["digbala_line"] or "", want["digbala_line"], (i, p))
                self.assertEqual(got["classes"] or "", ", ".join(want["classes"]), (i, p))
                self.assertEqual(got["class_texts"] or "", "\n".join(want["class_texts"]), (i, p))

    def test_remedies_column_equals_python(self):
        """Her remedies by house (classes of 22 and 29 Oct 2026) on S23_Predict_Calc, in sheet order: the rows of the
        planet's topic whose Houses include its house."""
        mx = self.mx
        seen, planets = set(), set()
        for i, c, wb in self.each():
            ws = wb[mx.PREFIX + "Predict_Calc"]
            for k, p in enumerate(br.PLANET_ORDER):
                r = mx.PREDICT_ROW0 + k
                g = br.graha_bhava(RULES, c["lagna"], c["signs"], p, c["degs"][p], c["waxing"])
                self.assertEqual(ws.cell(row=r, column=mx.PREDICT_COLS["remedies"]).value or "",
                                 "\n".join(x["text"] for x in g["remedies"]), (i, p))
                if g["remedies"]:
                    seen.add(g["house"])
                    planets.add(p)
        self.assertIn(7, seen)                                   # the 7th (no Kuja rows on the card) …
        self.assertTrue(seen & {2, 8, 12}, seen)                 # … and the other houses were exercised
        self.assertTrue({"Mars", "Mercury", "Jupiter", "Venus"} <= planets, planets)   # and the classes of November

    def test_overall_strength_columns_equal_python(self):
        """The class of 29 Oct 2026 on S23_Predict_Calc: the overall word, what makes the planet stronger and weaker,
        and her points for it in this house under the word that chose them."""
        mx = self.mx
        words, labels = set(), set()
        for i, c, wb in self.each():
            ws = wb[mx.PREFIX + "Predict_Calc"]
            ctx = self.ctx_of(c)
            for k, p in enumerate(br.PLANET_ORDER):
                r = mx.PREDICT_ROW0 + k
                got = {n: ws.cell(row=r, column=mx.PREDICT_COLS[n]).value or ""
                       for n in ("overall", "stronger", "weaker", "strength_points")}
                o, pts = br.strength_overall(RULES, ctx, p), br.strength_points(RULES, ctx, p)
                want = {"overall": o["word"], "stronger": ", ".join(o["stronger"]), "weaker": ", ".join(o["weaker"]),
                        "strength_points": mx.strength_points_text(p, o["word"], pts)}
                self.assertEqual(got, want, (i, p))
                words.add(o["word"])
                labels |= {ln for ln in want["strength_points"].split("\n") if ln.endswith(" is weak:") or ln.endswith(" is strong:")}
        self.assertEqual(words, {"strong", "weak", "mixed", "depends"})
        self.assertTrue({x.split()[0] for x in labels} == {"As", "If"}, labels)

    def test_new_layer_one_lines_equal_python(self):
        mx = self.mx
        new = ("moon_strength", "nature_lines", "twelfth_line", "conditions", "active")
        for i, c, wb in self.each():
            ws = wb[mx.PREFIX + "Predict_Calc"]
            d = br.dasha_now(RULES, c["signs"]["Moon"] * 30 + c["degs"]["Moon"], c["birth"], self.now)
            ctx = br.context(c["lagna"], c["signs"], c["degs"], c["waxing"], c.get("retro"), c.get("gender"),
                             d["age"], d["maha"], d["bhukti"])
            conds = br.chart_conditions(RULES, ctx)
            for k, p in enumerate(br.PLANET_ORDER):
                r = mx.PREDICT_ROW0 + k
                g = br.graha_bhava(RULES, c["lagna"], c["signs"], p, c["degs"][p], c["waxing"])
                got = {name: ws.cell(row=r, column=mx.PREDICT_COLS[name]).value or "" for name in new}
                want = {"moon_strength": g["moon_strength"], "nature_lines": "\n".join(x["text"] for x in g["nature_lines"]),
                        "twelfth_line": g["twelfth_line"],
                        "conditions": "\n".join(x["text"] for x in conds if x["planet"] == p),
                        "active": ", ".join(x["key"] for x in conds if x["planet"] == p and x["active"])}
                self.assertEqual(got, want, (i, p))

    def test_round1_predict_columns(self):
        """Sessions 28-29 on S23_Predict_Calc: strength word and reasons, degree stage and age note, her Chart 3
        sentences (the first 4; a fifth adds "(more on the page)") and the class texts filtered by When."""
        mx = self.mx
        words, notes, readings, filtered = set(), set(), 0, 0
        dusthana_malefic = next(r["text"] for r in RULES["class_rules"] if r.get("when") == "not weak")
        for i, c, wb in self.each():
            ws = wb[mx.PREFIX + "Predict_Calc"]
            ctx = self.ctx_of(c)
            for k, p in enumerate(br.PLANET_ORDER):
                r = mx.PREDICT_ROW0 + k
                got = {n: ws.cell(row=r, column=mx.PREDICT_COLS[n]).value or ""
                       for n in ("strength", "reasons", "degree_stage", "age_note", "readings", "class_texts")}
                sd = br.strength_detail(RULES, ctx, p)
                ds = br.degree_stage(RULES, p, c["degs"][p], ctx["age"])
                g = br.graha_bhava(RULES, c["lagna"], c["signs"], p, c["degs"][p], c["waxing"], ctx=ctx)
                shown = g["readings"][:4] + (["(more on the page)"] if len(g["readings"]) > 4 else [])
                want = {"strength": sd["word"], "reasons": ", ".join(sd["reasons"]),
                        "degree_stage": " ".join(ds["lines"]) if ds else "", "age_note": ds["age_note"] if ds else "",
                        "readings": "\n\n".join(shown), "class_texts": "\n".join(g["class_texts"])}
                self.assertEqual(got, want, (i, p))
                words.add(sd["word"])
                notes |= {x for x in ("past 32, so", "results from about 32") if x in want["age_note"]}
                readings += bool(g["readings"])
                house = br.house_of(c["lagna"], c["signs"][p])
                filtered += (house in (6, 8, 12) and br.nature_class(p) == "malefic" and sd["word"] == "weak"
                             and dusthana_malefic not in want["class_texts"])
        self.assertEqual(words, {"strong", "weak", "mixed", "depends"})
        self.assertEqual(notes, {"past 32, so", "results from about 32"})
        self.assertGreater(readings, 5)
        self.assertGreater(filtered, 0, "no weak malefic in a Dusthana: the When filter was not exercised")

    def test_dignity_labels_equal_python(self):
        mx = self.mx
        seen = set()
        for i, c, wb in self.each():
            ws = wb[mx.PREFIX + "Predict_Calc"]
            for k, p in enumerate(br.PLANET_ORDER):
                got = ws.cell(row=mx.PREDICT_ROW0 + k, column=mx.PREDICT_COLS["dignity"]).value
                want = br.dignity(RULES, p, c["signs"][p], c["degs"][p])["label"]
                self.assertEqual(got, want, (i, p, c["signs"][p], c["degs"][p]))
                seen.add(want)
        self.assertTrue({"Deep Exalted", "Exalted", "Deep Debilitated", "Debilitated", "Own (Moolatrikona)", "Own House",
                         "Friend's House", "Enemy's House"} <= seen, seen)

    def test_dasha_dates_equal_python(self):
        mx = self.mx
        for i, c, wb in self.each(24):
            ws = wb[mx.PREFIX + "Dasha_Calc"]
            moon_lon = c["signs"]["Moon"] * 30 + c["degs"]["Moon"]
            d = br.vimshottari(RULES, moon_lon, c["birth"], self.now)
            rows = [(t["lord"], b["lord"], b["start"], b["end"]) for t in d["timeline"] for b in t["bhuktis"]]
            for k, (maha, bhukti, start, end) in enumerate(rows):
                r = mx.DASHA_ROW0 + k
                self.assertEqual((ws.cell(row=r, column=3).value, ws.cell(row=r, column=4).value), (maha, bhukti), (i, k))
                for col, want in ((5, start), (6, end)):
                    got = ws.cell(row=r, column=col).value
                    self.assertLess(abs((got - want).total_seconds()), 2, (i, k, col, got, want))
            self.assertEqual((ws.cell(row=mx.DASHA_CUR_ROW, column=2).value, ws.cell(row=mx.DASHA_CUR_ROW + 1, column=2).value),
                             (d["cur_maha"]["lord"], d["cur_bhukti"]["lord"]), i)

    def test_workbook_keeps_the_data_sheets_and_row_labels(self):
        mx = self.mx
        wb = self.books[0]
        for n in ("README", "Classes", "ClassRules", "Badhaka", "DignityEffect", "Digbala", "DashaRoleText",
                  "GrahaInBhava", "GrahaPair", "BhavaLordIn", "GrahaRashi", "Chart", "Classes_Calc", "Roles_Calc",
                  "Dasha_Calc", "Predict_Calc", "Ref_Calc"):
            self.assertIn(mx.PREFIX + n, wb.sheetnames)
        self.assertEqual([wb[mx.PREFIX + "Roles_Calc"].cell(row=2, column=2 + j).value for j in range(6)], br.ROLE_ORDER)
        self.assertEqual([wb[mx.PREFIX + "Classes_Calc"].cell(row=mx.MATRIX_ROW0, column=3 + k).value for k in range(10)], br.CLASS_ORDER)
        self.assertEqual(wb[mx.PREFIX + "GrahaInBhava"].cell(row=1, column=3).value, "Points")
        for k, p in enumerate(br.PLANET_ORDER):
            self.assertEqual(wb[mx.PREFIX + "Chart"].cell(row=mx.PLANET_ROW0 + k, column=1).value, p)


@unittest.skipUnless(SOFFICE and openpyxl, "LibreOffice and openpyxl are needed for the Excel check")
class ExcelLifeAreas(unittest.TestCase):
    """S23_LifeArea_Calc, recalculated by LibreOffice, equals bhava_rules.life_area for every area."""

    @classmethod
    def setUpClass(cls):
        import datetime
        import tempfile
        import make_session23_xlsx as mx
        import test_teacher_charts as tc
        cls.mx = mx
        cls.tmp_dir = tempfile.TemporaryDirectory()
        tmp = pathlib.Path(cls.tmp_dir.name)
        cls.now = datetime.datetime(2026, 10, 8, 12, 0, 0)
        charts = [dict(tc.CHARTS["S23_2024_C"], birth=datetime.datetime(1980, 1, 1, 6, 0), gender=None),
                  dict(tc.CHARTS["S27_CHART_2"], birth=datetime.datetime(1972, 5, 9, 14, 0), gender="Male")]
        for c, g in zip(calc_charts(3, 515), ("Female", "Male", None)):
            charts.append(dict(c, gender=g))
        # lords exchanging signs where the teacher has a reading for one direction (Mesha Lagna):
        # 1st<->6th (Mars in Kanya, Mercury in Mesha; her strong and weak lines) and 1st<->4th (Mars in Karkataka, Moon in Mesha)
        degs = {p: 12.0 for p in br.PLANET_ORDER}
        swap16 = {"Sun": 10, "Moon": 7, "Mars": 5, "Mercury": 0, "Jupiter": 8, "Venus": 11, "Saturn": 2, "Rahu": 1, "Ketu": 7}
        swap14 = {"Sun": 10, "Moon": 0, "Mars": 3, "Mercury": 11, "Jupiter": 8, "Venus": 9, "Saturn": 2, "Rahu": 4, "Ketu": 10}
        probes = [dict(lagna=0, signs=sg, degs=degs, retro={}, birth=datetime.datetime(1985, 7, 7, 7, 0), gender=None,
                       areas=(1, 5, 8, 10)) for sg in (swap16, swap14)]
        charts += probes
        # her Chart 3 (S28): health, education (a debilitated benefic in the 4th), marriage (karaka Venus in the 6th,
        # aspected by Saturn and Rahu), elder sibling (aspects on the 11th, readings on the 11th and its lord)
        charts.append(dict(tc.CHARTS["S28_CHART_3"], birth=datetime.datetime(1985, 6, 15, 10, 0), gender="Male",
                           areas=(1, 6, 11, 14, 15)))                   # 15: the 12th lord in the 8↔12 Parivartana
        # Vrishabha Lagna, Venus strong in Tula (the 6th) with no malefic aspect: the karaka is pressure only (§6.2.3)
        venus6 = {"Sun": 5, "Moon": 2, "Mars": 5, "Mercury": 5, "Jupiter": 10, "Venus": 6, "Saturn": 8, "Rahu": 3, "Ketu": 9}
        charts.append(dict(lagna=1, signs=venus6, degs=dict(degs, Venus=10.0), retro={}, birth=datetime.datetime(1990, 2, 2, 2, 0),
                           gender=None, areas=(11,)))
        # her dignity sentences (spec 2026-10-13): placements that match while the dignity she states does not
        import test_bhava_rules as tb
        for lagna, sg, areas in ((0, tb.PROBE_M1, (11, 12, 13)), (0, tb.PROBE_M2, (15,)), (6, tb.PROBE_T1, (15,))):
            charts.append(dict(lagna=lagna, signs=sg, degs=degs, retro={}, birth=datetime.datetime(1991, 3, 3, 3, 0),
                               gender=None, areas=areas, claims=True))
        charts.append(dict(tc.CHARTS["S28_CHART_3"], signs=dict(tc.CHARTS["S28_CHART_3"]["signs"], Sun=1),
                           birth=datetime.datetime(1985, 6, 15, 10, 0), gender="Male", areas=(1,), claims=True))
        # the love-marriage check (3 Dec 2026), on invented charts: no 5th-7th link but Venus's love line, Rahu on the
        # 7th and its lord, the Lagna lord in the 5th and a daśā (Jupiter–Sun) that joins them; and a 5th-7th exchange
        # with Ketu in the 7th
        charts.append(dict(lagna=11, signs=tb.LOVE_NO_PAC, degs=degs, retro={}, birth=datetime.datetime(1982, 3, 3, 3, 0),
                           gender="Male", areas=(16,)))
        charts.append(dict(lagna=0, signs=tb.LOVE_EXCHANGE, degs=degs, retro={}, birth=datetime.datetime(1982, 3, 3, 3, 0),
                           gender="Female", areas=(16,)))
        # the Parivartana row edited in the workbook (Condition weak): its rule still follows the house pair
        charts.append(dict(lagna=0, signs=tb.PROBE_M2, degs=degs, retro={}, birth=datetime.datetime(1991, 3, 3, 3, 0),
                           gender=None, areas=(15,), claims=True, edit={"condition": "weak"}))
        for c in charts:
            c["waxing"] = _waxing_of(c)
        base = tmp / "base.xlsx"
        mx.build_workbook(base)
        src, cls.out = tmp / "in", tmp / "out"
        src.mkdir()
        cls.out.mkdir()
        areas = [r["area"] for r in RULES["life_areas"]]
        paths, cls.cases = [], []
        for i, c in enumerate(charts):
            for no, area in enumerate(areas, 1):
                if no not in c.get("areas", range(1, 17)):
                    continue
                wb = openpyxl.load_workbook(base)
                mx.set_inputs(wb, c, cls.now)
                wb[mx.PREFIX + "LifeArea_Calc"][mx.AREA_CELL] = area
                if c.get("edit"):
                    ws = wb[mx.PREFIX + "BhavaLordIn"]
                    r = next(i for i in range(2, ws.max_row + 1) if ws.cell(row=i, column=7).value == "yes"
                             and {ws.cell(row=i, column=1).value, ws.cell(row=i, column=2).value} == {8, 12})
                    ws.cell(row=r, column=6, value=c["edit"]["condition"])
                f = src / f"c{i}_a{no:02d}.xlsx"
                wb.save(f)
                paths.append(f)
                cls.cases.append((c, no, f.name))
        _lo_recalc(paths, cls.out)

    @classmethod
    def tearDownClass(cls):
        cls.tmp_dir.cleanup()

    def test_every_area_equals_python(self):
        for c, no, name in self.cases:
            if c.get("edit"):
                continue
            wb = openpyxl.load_workbook(self.out / name, data_only=True)
            got = self.mx.life_area_from_sheet(wb[self.mx.PREFIX + "LifeArea_Calc"])
            d = br.dasha_now(RULES, c["signs"]["Moon"] * 30 + c["degs"]["Moon"], c["birth"], self.now)
            ctx = br.context(c["lagna"], c["signs"], c["degs"], c["waxing"], c.get("retro"), c.get("gender"),
                             d["age"], d["maha"], d["bhukti"])
            want = br.life_area(RULES, ctx, no)
            self.assertIsNone(first_difference(want, got), name)

    def test_round1_summary(self):
        """Sessions 28-29 in the Step 7 summary (spec §6.2.2-4): her Chart 3 lines, and every probe chart's two lists."""
        import test_teacher_charts as tc
        checked = 0
        for c, no, name in self.cases:
            if c.get("edit"):
                continue
            wb = openpyxl.load_workbook(self.out / name, data_only=True)
            got = self.mx.life_area_from_sheet(wb[self.mx.PREFIX + "LifeArea_Calc"])
            d = br.dasha_now(RULES, c["signs"]["Moon"] * 30 + c["degs"]["Moon"], c["birth"], self.now)
            ctx = br.context(c["lagna"], c["signs"], c["degs"], c["waxing"], c.get("retro"), c.get("gender"),
                             d["age"], d["maha"], d["bhukti"])
            want = br.life_area(RULES, ctx, no)
            self.assertEqual((got["supports"], got["pressure"]), (want["supports"], want["pressure"]), name)
            if c["signs"] == tc.CHARTS["S28_CHART_3"]["signs"]:
                checked += 1
                lines = {6: ("pressure", "Mercury (benefic, debilitated) in the 4th"),
                         15: ("pressure", "The 12th lord Mars is weak overall"),
                         11: ("pressure", "Karaka Venus is aspected by Rahu"),
                         14: ("supports", "Mars aspects the 11th (rules the 5th and 12th)"),
                         1: ("supports", "The 1st lord Jupiter aspects its own house")}
                side, line = lines[no]
                self.assertIn(line, got[side], name)
                if no == 14:
                    step = got["bhavas"][0]
                    self.assertTrue(any(x["readings"] for x in step["aspecting"]), name)
                    self.assertTrue(any(x["readings"] for x in step["with_lord"]), name)
        self.assertEqual(checked, 5)


    def test_love_check_reaches_every_part(self):
        import test_bhava_rules as tb
        seen = []
        for c, no, name in self.cases:
            if no != 16 or c["signs"] not in (tb.LOVE_NO_PAC, tb.LOVE_EXCHANGE):
                continue
            wb = openpyxl.load_workbook(self.out / name, data_only=True)
            got = self.mx.life_area_from_sheet(wb[self.mx.PREFIX + "LifeArea_Calc"])["love_check"]
            seen.append(([x["met"] for x in got["conditions"]], [x["text"].split(":")[0].split(".")[0] for x in got["related"]]))
        self.assertEqual(seen, [([False, True, False], ["Venus in the 8th", "Rahu aspects the 7th and is with the 7th lord",
                                                      "The Lagna lord Jupiter sits in the 5th, the house of love and romance",
                                                      "The running daśā joins the 5th and the 7th"]),
                                ([True, False, False], ["Venus in the 5th", "Venus in the 5th", "Ketu in the 7th",
                                                      "Rahu aspects the 7th lord"])])

    def test_dignity_claims_in_excel(self):
        """Her sentences that state a dignity show in Excel only when it holds, as in Python (spec 2026-10-13)."""
        hidden = ("7 th lord Mercury is debilitated", "9 th lord Sun is exalted", "10 th lord Mercury is debilitated",
                  "12 th lord Mars is debilitated", "bhava karaka Sun")
        seen = 0
        for c, no, name in self.cases:
            got = self.mx.life_area_from_sheet(openpyxl.load_workbook(self.out / name, data_only=True)[self.mx.PREFIX + "LifeArea_Calc"])
            blob = json.dumps(got, ensure_ascii=False)
            if c.get("claims"):
                seen += 1
                self.assertEqual([x for x in hidden if x in blob], [], name)
                rules = RULES
                if c.get("edit"):
                    import copy
                    rules = copy.deepcopy(RULES)
                    next(r for r in rules["bhava_lord_in"] if r["exchange"] and {r["lord_of"], r["sits_in"]} == {8, 12}).update(c["edit"])
                d = br.dasha_now(rules, c["signs"]["Moon"] * 30 + c["degs"]["Moon"], c["birth"], self.now)
                ctx = br.context(c["lagna"], c["signs"], c["degs"], c["waxing"], c.get("retro"), c.get("gender"),
                                 d["age"], d["maha"], d["bhukti"])
                self.assertIsNone(first_difference(br.life_area(rules, ctx, no), got), name)
                if c["lagna"] == 6:                                  # Tula: her 8th lord line stays
                    self.assertIn("8th Lord Moon is debilitated", blob, name)
            elif c["signs"].get("Sun") == 0 and no == 1:             # her Chart 3: the Sun Deep Exalted at 10° Mesha
                self.assertIn("bhava karaka Sun", blob, name)
        self.assertEqual(seen, 7)


@unittest.skipUnless(SOFFICE and openpyxl, "LibreOffice and openpyxl are needed for the Excel checks")
class ExcelUserRemedyRow(unittest.TestCase):
    """Remedy rows the user adds on S23_Remedies reach S23_Predict_Calc and S23_Bhava_Calc by their Houses, as on the
    page: a Mars row for the 8th, a Venus row for the 6th (and a Venus row for the 5th, which does not show)."""

    def test_added_rows_show_for_their_houses(self):
        import datetime
        import tempfile
        import make_session23_xlsx as mx
        import test_bhava_rules as tb
        with tempfile.TemporaryDirectory() as d:
            tmp = pathlib.Path(d)
            base = tmp / "base.xlsx"
            mx.build_workbook(base)
            wb = openpyxl.load_workbook(base)
            ws = wb[mx.PREFIX + "Remedies"]
            for n in range(80):                                            # a long list: the row lands past row 100
                ws.append(["Tip", f"Tip {n}.", "me"])
            ws.append(["Mars ", "My own Mars remedy.", "me", "8"])         # a stray space, as Python's reader tolerates
            ws.append(["Venus", "My own Venus remedy.", "me", 6])            # a number, as Excel stores a typed 6
            ws.append(["Venus", "My Venus remedy for the 5th.", "me", "5, 11"])
            signs = dict(tb.SIMHA_SIGNS, Mars=11, Venus=9)                 # Meena = the 8th, Makara = the 6th from Simha
            c = dict(lagna=4, signs=signs, degs=dict(tb.SIMHA_DEGS), retro={"Rahu": True, "Ketu": True},
                     birth=datetime.datetime(1968, 4, 25, 8, 57), gender=None, waxing=True)
            mx.set_inputs(wb, c, datetime.datetime(2026, 10, 8, 12, 0, 0))
            src, out = tmp / "in", tmp / "out"
            src.mkdir()
            out.mkdir()
            for h in (6, 8):
                wb[mx.PREFIX + "Bhava_Calc"][mx.BHAVA_CELL] = h
                wb.save(src / f"c{h}.xlsx")
            _lo_recalc([src / "c6.xlsx", src / "c8.xlsx"], out)
            want = {"Mars": [x["text"] for x in RULES["remedies"] if x["topic"] == "Mars"] + ["My own Mars remedy."],
                    "Venus": [x["text"] for x in RULES["remedies"] if x["topic"] == "Venus" and 6 in x["houses"]]
                    + ["My own Venus remedy."]}                                  # hers for the 6th (4 Nov 2026), then mine
            for p, h in (("Mars", 8), ("Venus", 6)):
                got = openpyxl.load_workbook(out / f"c{h}.xlsx", data_only=True)
                r = mx.PREDICT_ROW0 + br.PLANET_ORDER.index(p)
                self.assertEqual(got[mx.PREFIX + "Predict_Calc"].cell(row=r, column=mx.PREDICT_COLS["remedies"]).value,
                                 "\n".join(want[p]))
                occ = next(o for o in mx.bhava_from_sheet(got[mx.PREFIX + "Bhava_Calc"])["occupants"] if o["planet"] == p)
                self.assertEqual(occ["remedies"], "\n".join(want[p]))


_UNO_EDIT = r"""
import json, socket, subprocess, sys, tempfile, time
import uno
from com.sun.star.beans import PropertyValue
src, plan = sys.argv[1], json.loads(sys.argv[2])
prof = tempfile.mkdtemp()
s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
office = subprocess.Popen([sys.argv[3], "-env:UserInstallation=file://" + prof, "--headless", "--invisible", "--norestore",
                           "--accept=socket,host=127.0.0.1,port=%d;urp;" % port], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    local = uno.getComponentContext()
    resolver = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
    for _ in range(90):
        try:
            ctx = resolver.resolve("uno:socket,host=127.0.0.1,port=%d;urp;StarOffice.ComponentContext" % port)
            break
        except Exception:
            time.sleep(1)
    desktop = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
    hidden = PropertyValue(); hidden.Name, hidden.Value = "Hidden", True
    out = []
    for edit in plan["edits"]:
        doc = desktop.loadComponentFromURL(uno.systemPathToFileUrl(src), "_blank", 0, (hidden,))
        rem = doc.Sheets.getByName("S23_Remedies")
        if edit["op"] == "insert":
            rem.Rows.insertByIndex(edit["row"] - 1, 1)
            for j, v in enumerate(edit["values"]):
                rem.getCellByPosition(j, edit["row"] - 1).setString(v)
        else:
            rem.Rows.removeByIndex(edit["row"] - 1, 1)
        doc.calculateAll()
        out.append(doc.Sheets.getByName("S23_Predict_Calc").getCellByPosition(plan["col"] - 1, plan["row"] - 1).getString())
        doc.close(True)
    print(json.dumps(out))
finally:
    office.terminate()
"""


class ExcelRemedySheetEdits(unittest.TestCase):
    """Inserting or deleting rows on S23_Remedies the way a user does in Excel (references shift) keeps the
    Remedies column equal to the page: an inserted Mars row is picked up, a deleted Tip or Moon row changes nothing."""

    def test_insert_and_delete_rows(self):
        import datetime
        import tempfile
        import make_session23_xlsx as mx
        import test_bhava_rules as tb
        try:
            import uno  # noqa: F401
        except ImportError:
            self.skipTest("LibreOffice's Python bridge (uno) is not available")
        with tempfile.TemporaryDirectory() as d:
            path = pathlib.Path(d, "w.xlsx")
            mx.build_workbook(path)
            wb = openpyxl.load_workbook(path)
            c = dict(lagna=4, signs=dict(tb.SIMHA_SIGNS, Mars=11), degs=dict(tb.SIMHA_DEGS), retro={"Rahu": True, "Ketu": True},
                     birth=datetime.datetime(1968, 4, 25, 8, 57), gender=None, waxing=True)      # Mars in Meena, the 8th
            mx.set_inputs(wb, c, datetime.datetime(2026, 10, 8, 12, 0, 0))
            wb.save(path)
            topics = [r["topic"] for r in RULES["remedies"]]
            mars = [r["text"] for r in RULES["remedies"] if r["topic"] == "Mars"]
            second_mars = 2 + topics.index("Mars") + 1                       # the sheet row of the second Mars row
            plan = {"row": mx.PREDICT_ROW0 + br.PLANET_ORDER.index("Mars"), "col": mx.PREDICT_COLS["remedies"],
                    "edits": [{"op": "insert", "row": second_mars, "values": ["Mars", "My inserted Mars remedy.", "me", "2, 7, 8, 12"]},
                              {"op": "delete", "row": 2 + len(topics) - 1},                    # the last Tip
                              {"op": "delete", "row": 2}]}                                     # the first Moon row
            done = subprocess.run([sys.executable, "-c", _UNO_EDIT, str(path), json.dumps(plan), SOFFICE],
                                  capture_output=True, text=True, timeout=600)
            self.assertEqual(done.returncode, 0, done.stderr[-2000:])
            inserted, no_tip, no_moon = json.loads(done.stdout.strip().splitlines()[-1])
            self.assertEqual(inserted, "\n".join(mars[:1] + ["My inserted Mars remedy."] + mars[1:]))
            self.assertEqual((no_tip, no_moon), ("\n".join(mars), "\n".join(mars)))


class ExcelBhava(unittest.TestCase):
    """S23_Bhava_Calc, recalculated by LibreOffice, shows what bhava_rules.bhava_reading reads for the house in B2
    (spec 2026-10-13-bhava-by-bhava §5; what the sheet shows: make_session23_xlsx.bhava_sheet_view)."""

    @classmethod
    def setUpClass(cls):
        import datetime
        import tempfile
        import make_session23_xlsx as mx
        import test_bhava_rules as tb
        import test_teacher_charts as tc
        cls.mx = mx
        cls.tmp_dir = tempfile.TemporaryDirectory()
        tmp = pathlib.Path(cls.tmp_dir.name)
        cls.now = datetime.datetime(2026, 10, 8, 12, 0, 0)
        every = tuple(range(1, 13))
        degs = {p: 12.0 for p in br.PLANET_ORDER}
        swap16 = {"Sun": 10, "Moon": 7, "Mars": 5, "Mercury": 0, "Jupiter": 8, "Venus": 11, "Saturn": 2, "Rahu": 1, "Ketu": 7}
        swap14 = {"Sun": 10, "Moon": 0, "Mars": 3, "Mercury": 11, "Jupiter": 8, "Venus": 9, "Saturn": 2, "Rahu": 4, "Ketu": 10}
        charts = [dict(lagna=4, signs=dict(tb.SIMHA_SIGNS), degs=dict(tb.SIMHA_DEGS), retro={"Rahu": True, "Ketu": True},
                       birth=datetime.datetime(1968, 4, 25, 8, 57), gender=None, houses=every, name="simha"),
                  dict(tc.CHARTS["S28_CHART_3"], birth=datetime.datetime(1985, 6, 15, 10, 0), gender="Male", houses=every, name="chart3")]
        charts += [dict(c, gender=g, houses=every) for c, g in zip(calc_charts(2, 919), ("Female", None))]
        charts += [dict(lagna=0, signs=sg, degs=degs, retro={}, birth=datetime.datetime(1985, 7, 7, 7, 0), gender=None,
                        houses=(1, 4, 6)) for sg in (swap16, swap14)]
        charts.append(dict(lagna=0, signs=dict(tb.PROBE_M2), degs=degs, retro={}, birth=datetime.datetime(1991, 3, 3, 3, 0),
                           gender=None, houses=(8, 12)))
        for c in charts:
            c["waxing"] = _waxing_of(c)
        base = tmp / "base.xlsx"
        mx.build_workbook(base)
        src, cls.out = tmp / "in", tmp / "out"
        src.mkdir()
        cls.out.mkdir()
        paths, cls.cases = [], []
        for i, c in enumerate(charts):
            for h in c["houses"]:
                wb = openpyxl.load_workbook(base)
                mx.set_inputs(wb, c, cls.now)
                wb[mx.PREFIX + "Bhava_Calc"][mx.BHAVA_CELL] = h
                f = src / f"c{i}_h{h:02d}.xlsx"
                wb.save(f)
                paths.append(f)
                cls.cases.append((c, h, f.name))
        _lo_recalc(paths, cls.out)

    @classmethod
    def tearDownClass(cls):
        cls.tmp_dir.cleanup()

    def read(self, name):
        wb = openpyxl.load_workbook(self.out / name, data_only=True)
        return self.mx.bhava_from_sheet(wb[self.mx.PREFIX + "Bhava_Calc"])

    def want(self, c, h):
        d = br.dasha_now(RULES, c["signs"]["Moon"] * 30 + c["degs"]["Moon"], c["birth"], self.now)
        ctx = br.context(c["lagna"], c["signs"], c["degs"], c["waxing"], c.get("retro"), c.get("gender"),
                         d["age"], d["maha"], d["bhukti"])
        return self.mx.bhava_sheet_view(br.bhava_reading(RULES, ctx, h))

    def test_every_house_equals_python(self):
        for c, h, name in self.cases:
            self.assertIsNone(first_difference(self.want(c, h), self.read(name)), name)

    def test_the_ninth_house_of_simha(self):
        name = next(n for c, h, n in self.cases if c.get("name") == "simha" and h == 9)
        got = self.read(name)
        self.assertEqual([c["name"] for c in got["classes"]], ["Trikona", "Apoklima", "Badhaka"])
        self.assertEqual(got["classes"][2]["note"],
                         "For a fixed (Sthira) Lagna the 9th is the Badhaka sthāna; its lord Mars is the Badhakādhipati.")
        self.assertEqual([o["planet"] for o in got["occupants"]], ["Sun", "Mars", "Mercury"])
        self.assertEqual((got["lord"]["planet"], got["lord"]["exchange"]), ("Mars", None))
        self.assertEqual([k["planet"] for k in got["karakas"]], ["Sun", "Jupiter"])
        self.assertEqual([(x["a"], x["b"]) for x in got["conjunctions"]], [("Sun", "Mars"), ("Sun", "Mercury"), ("Mars", "Mercury")])
        self.assertTrue(got["conjunctions"][1]["combust_note"].startswith("Mercury is within 5° of the Sun (combust)"))
        self.assertEqual([(x["by"], x["to"]) for x in got["planet_aspects"]],
                         [("Jupiter", "Sun"), ("Jupiter", "Mars"), ("Jupiter", "Mercury")])
        self.assertEqual(got["life_areas"], [{"no": 12, "area": "Father"}, {"no": 15, "area": "Foreign travel"}])
        jup = got["karakas"][1]["facts"]
        self.assertEqual((jup["digbala"], jup["digbala_text"]), ("strong", "Jupiter gains directional strength (digbala) in the 1st house."))

    def test_overall_and_strength_points_on_the_sheet(self):
        words = set()
        for c, h, name in self.cases:
            got = self.read(name)
            d = br.dasha_now(RULES, c["signs"]["Moon"] * 30 + c["degs"]["Moon"], c["birth"], self.now)
            ctx = br.context(c["lagna"], c["signs"], c["degs"], c["waxing"], c.get("retro"), c.get("gender"),
                             d["age"], d["maha"], d["bhukti"])
            want = br.bhava_reading(RULES, ctx, h)
            self.assertEqual(len(got["occupants"]), len(want["occupants"]), name)
            for g, o in zip(got["occupants"], want["occupants"]):
                ov = o["facts"]["overall"]
                self.assertEqual((g["facts"]["overall"], g["facts"]["stronger"], g["facts"]["weaker"]),
                                 (ov["word"], ov["stronger"], ov["weaker"]), (name, o["planet"]))
                self.assertEqual(g["strength_points"], self.mx.strength_points_text(o["planet"], ov["word"], o["strength_points"]),
                                 (name, o["planet"]))
                words.add(ov["word"])
        self.assertTrue({"weak", "mixed"} <= words, words)

    def test_parivartana_shows_on_both_houses(self):
        got = {h: self.read(n) for c, h, n in self.cases if c.get("name") == "chart3" and h in (4, 7, 8, 12)}
        self.assertEqual({h: g["lord"]["exchange"] for h, g in got.items()}, {4: 7, 7: 4, 8: 12, 12: 8})
        self.assertEqual(got[8]["lord"]["text"], got[12]["lord"]["text"])
        self.assertIn("12 th lord Mars is debilitated", got[12]["lord"]["text"])


@unittest.skipUnless(SOFFICE and openpyxl, "LibreOffice and openpyxl are needed for the Excel check")
class ExcelDasha(unittest.TestCase):
    """S23_Dasha_Calc, recalculated by LibreOffice: the running Pratyantara, Sookshma and Prana and the nine
    Pratyantaras of the running Bhukti equal bhava_rules.dasha_chain / sub_periods (S29)."""

    @classmethod
    def setUpClass(cls):
        import datetime
        import tempfile
        import make_session23_xlsx as mx
        import test_teacher_charts as tc
        cls.mx = mx
        cls.tmp_dir = tempfile.TemporaryDirectory()
        tmp = pathlib.Path(cls.tmp_dir.name)
        a = tc.S29_CHART_A
        sign = int(a["moon_lon"] // 30)
        moon_a = dict(calc_charts(1, 5)[0])
        moon_a["signs"] = dict(moon_a["signs"], Moon=sign)
        moon_a["degs"] = dict(moon_a["degs"], Moon=a["moon_lon"] - 30 * sign)
        moon_a["birth"] = a["birth"]
        cls.cases = [(moon_a, datetime.datetime(2024, 9, 18, 12, 0))]
        cls.cases += [(c, datetime.datetime(2026, 10, 8, 12, 0)) for c in calc_charts(3, 909)]
        future = dict(calc_charts(1, 31)[0], birth=datetime.datetime(2100, 1, 1))
        cls.cases.append((future, datetime.datetime(2026, 10, 8, 12, 0)))          # before the span: nothing runs
        base = tmp / "base.xlsx"
        mx.build_workbook(base)
        src, out = tmp / "in", tmp / "out"
        src.mkdir()
        out.mkdir()
        paths = []
        for i, (c, now) in enumerate(cls.cases):
            wb = openpyxl.load_workbook(base)
            mx.set_inputs(wb, c, now)
            f = src / f"d{i}.xlsx"
            wb.save(f)
            paths.append(f)
        _lo_recalc(paths, out)
        cls.books = [openpyxl.load_workbook(out / p.name, data_only=True) for p in paths]

    @classmethod
    def tearDownClass(cls):
        cls.tmp_dir.cleanup()

    def assertClose(self, got, want, where):
        self.assertIsNotNone(got, where)
        self.assertLess(abs((got - want).total_seconds()), 1, (where, got, want))

    def test_chain_and_pratyantaras(self):
        mx = self.mx
        ran = 0
        for i, ((c, now), wb) in enumerate(zip(self.cases, self.books)):
            ws = wb[mx.PREFIX + "Dasha_Calc"]
            d = br.vimshottari(RULES, c["signs"]["Moon"] * 30 + c["degs"]["Moon"], c["birth"], now)
            chain = br.dasha_chain(RULES, d, now)
            rows = [ws.cell(row=mx.DASHA_CHAIN_ROW0 + j, column=1).value for j in range(5)]
            self.assertEqual(rows, list(br.DASHA_LEVELS), i)
            if not chain:
                self.assertEqual([ws.cell(row=mx.DASHA_CHAIN_ROW0 + j, column=2).value or "" for j in range(5)], [""] * 5, i)
                self.assertEqual([ws.cell(row=mx.DASHA_PRAT_ROW0 + j, column=2).value or "" for j in range(9)], [""] * 9, i)
                continue
            ran += 1
            for j, x in enumerate(chain):
                r = mx.DASHA_CHAIN_ROW0 + j
                self.assertEqual(ws.cell(row=r, column=2).value, x["lord"], (i, j))
                self.assertClose(ws.cell(row=r, column=3).value, x["start"], (i, j, "start"))
                self.assertClose(ws.cell(row=r, column=4).value, x["end"], (i, j, "end"))
            ys = RULES["reference"]["VYEARS"]
            kids = br.sub_periods(RULES, chain[1]["lord"], chain[1]["start"], ys[chain[0]["lord"]] * ys[chain[1]["lord"]] / 120)
            for j, k in enumerate(kids):
                r = mx.DASHA_PRAT_ROW0 + j
                self.assertEqual(ws.cell(row=r, column=2).value, k["lord"], (i, j))
                self.assertClose(ws.cell(row=r, column=3).value, k["start"], (i, j, "prat start"))
                self.assertClose(ws.cell(row=r, column=4).value, k["end"], (i, j, "prat end"))
        self.assertEqual(ran, 4)
        a = self.books[0][mx.PREFIX + "Dasha_Calc"]
        self.assertEqual([a.cell(row=mx.DASHA_CHAIN_ROW0 + j, column=2).value for j in range(2)], ["Mars", "Moon"])

    def test_troublesome_stars_equal_python(self):
        # request of 13 Dec 2026: the 3rd, 5th and 7th stars from the birth star, their lords, and the Mahādaśās and
        # Bhuktis those lords rule (bhava_rules.tara_lords)
        mx = self.mx
        for i, ((c, now), wb) in enumerate(zip(self.cases, self.books)):
            ws = wb[mx.PREFIX + "Dasha_Calc"]
            d = br.vimshottari(RULES, c["signs"]["Moon"] * 30 + c["degs"]["Moon"], c["birth"], now)
            want = br.tara_lords(RULES, d["nak_index"])
            r0, c0 = mx.DASHA_TARA_ROW0, mx.DASHA_TARA_COL0
            self.assertEqual([ws.cell(row=r0 - 1, column=c0 + j).value for j in range(4)],
                             ["Troublesome tārā", "Star from the birth star", "Nakṣatra", "Lord"])
            self.assertEqual([tuple(ws.cell(row=r0 + k, column=c0 + j).value for j in range(4)) for k in range(3)],
                             [(w["tara"], w["count"], w["nakshatra"], w["lord"]) for w in want], i)
            tara = {w["lord"]: w["tara"] for w in want}
            self.assertEqual(ws.cell(row=12, column=mx.DASHA_MAHA_TARA_COL).value, "Troublesome star")
            self.assertEqual([ws.cell(row=13 + k, column=mx.DASHA_MAHA_TARA_COL).value or "" for k in range(9)],
                             [tara.get(t["lord"], "") for t in d["timeline"]], i)
            rows = [(t["lord"], b["lord"]) for t in d["timeline"] for b in t["bhuktis"]]
            col = mx.DASHA_BHUKTI_TARA_COL
            self.assertEqual([ws.cell(row=mx.DASHA_ROW0 - 1, column=col + j).value for j in range(2)],
                             ["Bhukti lord's troublesome star", "Both troublesome?"])
            self.assertEqual([ws.cell(row=mx.DASHA_ROW0 + k, column=col).value or "" for k in range(81)],
                             [tara.get(b, "") for m, b in rows], i)
            self.assertEqual([ws.cell(row=mx.DASHA_ROW0 + k, column=col + 1).value for k in range(81)],
                             [int(m in tara and b in tara) for m, b in rows], i)

    def test_tree_equals_python(self):
        """S23_DashaTree_Calc (11 Dec 2026): every Mahādaśā, Bhukti, Pratyantara and Sookshma equals
        bhava_rules.dasha_tree, and the rows marked running are the running chain down to Sookshma."""
        mx, cols = self.mx, self.mx.TREE_COLS
        for i, ((c, now), wb) in enumerate(zip(self.cases, self.books)):
            ws = wb[mx.PREFIX + "DashaTree_Calc"]
            d = br.vimshottari(RULES, c["signs"]["Moon"] * 30 + c["degs"]["Moon"], c["birth"], now)
            tree = br.dasha_tree(RULES, d, 4)
            self.assertEqual(ws.max_row, mx.TREE_ROW0 + len(tree) - 1, i)
            marked = []
            for k, t in enumerate(tree):
                r = mx.TREE_ROW0 + k
                where = (i, r, t["path"])
                self.assertEqual(ws.cell(row=r, column=cols["level"]).value, t["name"], where)
                self.assertEqual(ws.cell(row=r, column=cols["lord"]).value, t["lord"], where)
                self.assertEqual(ws.cell(row=r, column=cols["path"]).value, " – ".join(t["path"]), where)
                self.assertClose(ws.cell(row=r, column=cols["start"]).value, t["start"], where)
                self.assertClose(ws.cell(row=r, column=cols["end"]).value, t["end"], where)
                self.assertAlmostEqual(ws.cell(row=r, column=cols["years"]).value, t["years"], places=9, msg=where)
                if ws.cell(row=r, column=cols["now"]).value:
                    marked.append(t["path"])
            chain = [x["lord"] for x in br.dasha_chain(RULES, d, now)]
            self.assertEqual(marked, [chain[:k + 1] for k in range(4)] if chain else [], i)


class ExcelDashaTreeLayout(unittest.TestCase):
    """S23_DashaTree_Calc opens and closes like the page (11 Dec 2026): Excel row outline levels 1-3 under each
    Mahādaśā, the summary row above its periods, the Mahādaśās and Bhuktis showing at first."""

    def test_outline(self):
        import tempfile
        import make_session23_xlsx as mx
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp, "b.xlsx")
            mx.build_workbook(path)
            ws = openpyxl.load_workbook(path)[mx.PREFIX + "DashaTree_Calc"]
        self.assertIn(mx.PREFIX + "DashaTree_Calc", mx.CALC_SHEETS)
        d = br.vimshottari(RULES, 123.4, _dt.datetime(1990, 5, 15, 1), _dt.datetime(1990, 5, 15, 1))
        tree = br.dasha_tree(RULES, d, 4)
        self.assertEqual(len(tree), 7380)
        levels = [ws.row_dimensions[mx.TREE_ROW0 + k].outlineLevel or 0 for k in range(len(tree))]
        self.assertEqual(levels, [t["level"] for t in tree])
        hidden = [bool(ws.row_dimensions[mx.TREE_ROW0 + k].hidden) for k in range(len(tree))]
        self.assertEqual(hidden, [t["level"] >= 2 for t in tree])
        self.assertFalse(ws.sheet_properties.outlinePr.summaryBelow)
        self.assertEqual(ws.sheet_format.outlineLevelRow, 3)
        self.assertEqual([ws.cell(row=mx.TREE_ROW0 - 1, column=c).value for c in sorted(mx.TREE_COLS.values())],
                         ["Level", "Lord", "Mahādaśā – Bhukti – Pratyantara – Sookshma", "Starts", "Ends", "Years",
                          "Running now"])
        self.assertIn("1 2 3 4", ws["A2"].value)
        self.assertEqual(ws.freeze_panes, f"A{mx.TREE_ROW0}")


def yoga_charts():
    """Charts for the Excel yoga checks: her examples (S29 p.30 Mahā Bhāgya, a man by day and a woman by night), the
    many-yoga chart of test_bhava_rules, its chart where Ruchaka and Śaśa spoil each other, and random charts picked
    so that between them every yoga forms with each strength it can have, is active now, and Kemadruma comes with
    and without a cancellation."""
    import datetime
    import test_bhava_rules as tb
    now = datetime.datetime(2026, 10, 8, 12, 0)
    degs = {p: 12.0 for p in br.PLANET_ORDER}
    charts = [dict(lagna=0, signs=tb.YOGA_A, degs=degs, retro={}, birth=datetime.datetime(1975, 4, 4, 4, 0),
                   gender="Male", day_birth=True),
              dict(lagna=0, signs=dict(tb.YOGA_A, Sun=10, Moon=6), degs=degs, retro={},
                   birth=datetime.datetime(1964, 1, 9, 13, 0), gender="Male", day_birth=True),
              dict(lagna=1, signs=dict(tb.YOGA_A, Sun=3, Moon=7), degs=degs, retro={},
                   birth=datetime.datetime(1988, 7, 21, 23, 0), gender="Female", day_birth=False),
              dict(lagna=0, signs=tb.YOGA_B, degs=degs, retro={}, birth=datetime.datetime(1981, 2, 14, 9, 0))]
    for c in charts:
        c["waxing"] = _waxing_of(c)
    pool, feats = calc_charts(2500, 2412), []
    for c in pool:
        ctx = yoga_context(c, now)
        f = set()
        for y in br.yogas(RULES, ctx):
            if y["formed"]:
                f |= {(y["key"], y["strength"])} | ({(y["key"], "active")} if y["active"] else set())
                if y["key"] == "kemadruma":
                    f.add(("cancelled", bool(y["cancel"])))
                f |= yoga_note_kinds(y)
        feats.append(f)
    have = set()
    while True:
        i = max(range(len(pool)), key=lambda i: len(feats[i] - have))
        if not feats[i] - have:
            return charts, now
        charts.append(pool[i])
        have |= feats[i]


def yoga_note_kinds(y):
    """The kinds of line a formed yoga's `with` and `remedies` hold (class of 10 Dec 2026), so the chosen charts
    show each: a malefic with one of its planets (one or more, in the combined Pañca Mahāpuruṣa entry or not), and a
    Pāpa Kartari line (no other planet in the house, one, or more; each deity), Rāhu with its planets, a weak Moon."""
    out = {("with", " and " in w, y["key"] == "pancha_mahapurusha") for w in y["with"]}
    for r in y["remedies"]:
        if r.startswith("On the "):
            others = r.split(": strengthen ", 1)[1].split(" in it, or its lord")
            out.add(("papa", 0 if len(others) == 1 else 1 + (" and " in others[0])))
            out |= {("deity", d) for d in br.YOGA_DEITY.values() if d in r}
        elif r.startswith("Rahu is with "):
            out.add(("rahu", " and " in r))
        elif r == br.YOGA_KEMADRUMA_REMEDY:                         # class of 17 Dec 2026
            out.add(("kema",))
        elif r.startswith("The Moon is in the ") and " from Jupiter: " in r:
            out.add(("sakata", r.split()[5]))
        else:
            out.add(("moon",))
    out |= {("retro", y["key"] == "pancha_mahapurusha") for _ in y.get("retro", [])}
    return out


def yoga_context(c, now):
    d = br.dasha_now(RULES, c["signs"]["Moon"] * 30 + c["degs"]["Moon"], c["birth"], now)
    return br.context(c["lagna"], c["signs"], c["degs"], c["waxing"], c.get("retro"), c.get("gender"), d["age"],
                      d["maha"], d["bhukti"], c.get("day_birth"))


@unittest.skipUnless(SOFFICE and openpyxl, "LibreOffice and openpyxl are needed for the Excel checks")
class ExcelYogas(unittest.TestCase):
    """S23_Yoga_Calc, recalculated by LibreOffice, equals bhava_rules.yogas for each of her yogas of 2024: whether it
    forms, its planets, strength, whether it is active now and what cancels Kemadruma (the page and Python also say
    which houses — the `how` lines)."""

    @classmethod
    def setUpClass(cls):
        import tempfile
        import make_session23_xlsx as mx
        cls.mx = mx
        cls.tmp_dir = tempfile.TemporaryDirectory()
        tmp = pathlib.Path(cls.tmp_dir.name)
        cls.charts, cls.now = yoga_charts()
        base = tmp / "base.xlsx"
        mx.build_workbook(base)
        src, out = tmp / "in", tmp / "out"
        src.mkdir()
        out.mkdir()
        paths = []
        for i, c in enumerate(cls.charts):
            wb = openpyxl.load_workbook(base)
            mx.set_inputs(wb, c, cls.now)
            f = src / f"y{i}.xlsx"
            wb.save(f)
            paths.append(f)
        _lo_recalc(paths, out)
        cls.books = [openpyxl.load_workbook(out / p.name, data_only=True) for p in paths]

    @classmethod
    def tearDownClass(cls):
        cls.tmp_dir.cleanup()

    def test_every_yoga_equals_python(self):
        seen, kinds = set(), set()
        for i, (c, wb) in enumerate(zip(self.charts, self.books)):
            got = self.mx.yogas_from_sheet(wb[self.mx.PREFIX + "Yoga_Calc"])
            want = [{k: v for k, v in y.items() if k != "how"} for y in br.yogas(RULES, yoga_context(c, self.now))]
            self.assertIsNone(first_difference(want, got), (i, c))
            seen |= {(y["key"], y["strength"]) for y in want if y["formed"]}
            kinds |= {k for y in want if y["formed"] for k in yoga_note_kinds(y)}
        self.assertEqual({k for k, _ in seen}, set(br.YOGA_KEYS))
        self.assertGreater(len(seen), 80)
        self.assertTrue({("papa", 0), ("papa", 1), ("papa", 2), ("rahu", False), ("rahu", True), ("moon",),
                         ("with", False, False), ("with", True, False), ("with", False, True), ("kema",),
                         ("sakata", "6th"), ("sakata", "8th"), ("sakata", "12th"), ("retro", False), ("retro", True)}
                        <= kinds, kinds)
        self.assertEqual({k[1] for k in kinds if k[0] == "deity"}, set(br.YOGA_DEITY.values()))

    def test_her_examples(self):
        f = lambda i: {y["key"]: y for y in self.mx.yogas_from_sheet(self.books[i][self.mx.PREFIX + "Yoga_Calc"])}
        a = f(0)
        self.assertEqual(a["raja"]["planets"], ["Sun", "Moon", "Mars", "Jupiter", "Saturn"])
        self.assertEqual(a["papa_kartari"]["planets"], ["Sun", "Saturn", "Rahu", "Ketu"])
        self.assertEqual(a["deha_pushti"]["planets"], ["Moon", "Mars", "Jupiter"])
        self.assertFalse(a["maha_bhagya"]["formed"])
        self.assertTrue(f(1)["maha_bhagya"]["formed"])                  # a man by day: Mesha, Kumbha, Tula
        self.assertTrue(f(2)["maha_bhagya"]["formed"])                  # a woman by night: Vrishaba, Karkataka, Vrischika
        self.assertEqual(a["papa_kartari"]["remedies"], [                # class of 10 Dec 2026
            "On the 2nd: strengthen its lord, Venus.",
            "On the 8th: strengthen its lord, Mars; in the daśā or bhukti of Saturn, pray to Lord Śiva; in the daśā or "
            "bhukti of Rahu, pray to Goddess Durgā."])

    def test_her_texts_next_to_each_yoga(self):
        ws = self.books[0][self.mx.PREFIX + "Yoga_Calc"]
        by_key = {y["key"]: y for y in RULES["yogas"]}
        rows = range(self.mx.YOGA_ROW0, self.mx.YOGA_ROW0 + len(br.YOGA_KEYS))
        c = self.mx.YOGA_COLS
        self.assertEqual([ws.cell(row=r, column=c["key"]).value for r in rows], list(br.YOGA_KEYS))
        for r in rows:
            y = by_key[ws.cell(row=r, column=c["key"]).value]
            self.assertEqual([ws.cell(row=r, column=c[k]).value for k in ("name", "group", "definition", "results", "source")],
                             [y["name"], y["group"], y["definition"], y["results"], y["source"]])


@unittest.skipUnless(openpyxl, "openpyxl is needed for the workbook checks")
class ExcelFormulaLimits(unittest.TestCase):
    """Every calculator formula runs in Excel 2007: no newer functions, at most 8,192 characters."""

    def test_drop_downs_list_cells_on_their_own_sheet(self):
        # a list drop-down that points at another sheet is saved by Excel in a form openpyxl cannot read, which made
        # publish.bat warn "Data Validation extension is not supported" (user's ruling of 20 Nov 2026, option D)
        import tempfile
        import make_session23_xlsx as mx
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp, "b.xlsx")
            mx.build_workbook(path)
            wb = openpyxl.load_workbook(path)
            lists = {}
            for name in mx.CALC_SHEETS:
                for dv in wb[name].data_validations.dataValidation:
                    if dv.type == "list":
                        self.assertNotIn("!", dv.formula1, (name, str(dv.sqref)))
                        lists[(name, str(dv.sqref))] = dv.formula1
            chart = wb[mx.PREFIX + "Chart"]
            rng = lists[(mx.PREFIX + "Chart", f"B3 B{mx.PLANET_ROW0}:B{mx.PLANET_ROW0 + 8}")].lstrip("=").replace("$", "")
            cells = [c for row in chart[rng] for c in row]
            self.assertEqual([c.value for c in cells], [f"=S23_Ref_Calc!$B${3 + i}" for i in range(12)])
            self.assertTrue(chart.column_dimensions[cells[0].column_letter].hidden)
            area = wb[mx.PREFIX + "LifeArea_Calc"]
            rng = lists[(mx.PREFIX + "LifeArea_Calc", mx.AREA_CELL)].lstrip("=").replace("$", "")
            cells = [c for row in area[rng] for c in row]
            n = len(RULES["life_areas"])
            self.assertEqual([c.value for c in cells], [f'=S23_LifeAreas!$B${2 + i}&""' for i in range(n)])
            self.assertTrue(area.column_dimensions[cells[0].column_letter].hidden)

    def test_formula_lengths(self):
        import re
        import tempfile
        import make_session23_xlsx as mx
        newer = re.compile(r"(?<![A-Z.])(TEXTJOIN|IFS|LET|CONCAT|XLOOKUP|SWITCH|MAXIFS|MINIFS|FILTER|UNIQUE|SEQUENCE|IFNA)\(")
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp, "b.xlsx")
            mx.build_workbook(path)
            wb = openpyxl.load_workbook(path)
            count = 0
            for name in mx.CALC_SHEETS:
                for row in wb[name].iter_rows():
                    for cell in row:
                        if isinstance(cell.value, str) and cell.value.startswith("="):
                            count += 1
                            self.assertLessEqual(len(cell.value), 8192, (name, cell.coordinate))
                            self.assertIsNone(newer.search(cell.value), (name, cell.coordinate))
            self.assertGreater(count, 3000)


# What the class of 28 Nov 2026 adds to and updates in the data sheets (checked in S29Counts): 3 lord-in rows,
# 5 aspect meanings, 20 readings and 15 tips are new; 14 graha-in-bhāva rows, 6 lord-in rows, 2 aspect meanings,
# 2 readings and 3 pairs take her words.
S29_ADDED, S29_UPDATED = 43, 27
# Her yogas of 2024 come as a new sheet (S23_Yogas); the tips of S30 and S31 are the rows they add to S23_Remedies.
Y24_ADDED = 2
S30_ADDED = 1                  # the class of 10 Dec 2026: her tip on the Ayyappa vow
# The class of 17 Dec 2026 (Session 31): three tips (S23_Remedies); in S23_Yogas two new yogas and three lines on yogas
# in general, and three yogas take her rule as she explained it.
S31_TIPS, S31_YOGA_ADDED, S31_YOGA_UPDATED = 3, 5, 3
VASI_UPDATED = 1               # the ruling of 19 Dec 2026: Vāsi Yoga's rule in S23_Yogas
S21_TIP = 1                    # her Session 21 tip of the day (24 Dec 2026), a Tip row in S23_Remedies
SIGN_SHEETS = ["S23_SignReadings", "S23_LagnaRoles"]            # the planets in signs (26 Dec 2026)
NAV_SHEETS = ["S23_NakshatraThemes", "S23_NakshatraReadings"] + SIGN_SHEETS   # and in nakshatras (the same day)
EARLY_TIPS = 7                 # her tips of the day of Sessions 5-23 (audit of 24 Dec 2026), Tip rows in S23_Remedies


class S29Counts(unittest.TestCase):
    def test_the_counts_are_the_rows_that_differ(self):
        import apply_teacher_slides as a
        prev = json.loads((ROOT / "session23_rules.previous.json").read_text(encoding="utf-8"))
        s28 = a.apply_s28_class(a.apply_s27_class(a.apply_s26_class(a.apply_s25_class(a.apply_s24_class(
            a.apply_s28_29(a.apply(prev)))))))
        s29 = a.apply_s29_class(s28)
        tables = [k for k, v in s29.items() if isinstance(v, list)]
        added = sum(len(s29[k]) - len(s28[k]) for k in tables)
        updated = sum(x != y for k in tables for x, y in zip(s28[k], s29[k]))
        self.assertEqual((added, updated), (S29_ADDED, S29_UPDATED))


def write_release(wb, rules):
    """The S23_ data sheets as the release that shipped `rules` wrote them: a release before her yogas of 2024 had no
    S23_Yogas sheet."""
    import build_session23 as b23
    b23.write_data_sheets(wb, rules)
    if "yogas" not in rules:
        del wb["S23_Yogas"]
    if "nakshatra_themes" not in rules:                      # before the planets in nakshatras (26 Dec 2026)
        for name in NAV_SHEETS[:2]:
            del wb[name]
    if "sign_readings" not in rules:                         # before the planets in signs (26 Dec 2026)
        for name in SIGN_SHEETS:
            del wb[name]


@unittest.skipUnless(openpyxl, "openpyxl is needed for the workbook checks")
class MasterWorkbookInstall(unittest.TestCase):
    """`make_session23_xlsx.py --install` adds the S23_ sheets to the master workbook and touches nothing else."""

    @staticmethod
    def make_master(path):
        from openpyxl.formatting.rule import CellIsRule
        from openpyxl.styles import PatternFill
        from openpyxl.worksheet.datavalidation import DataValidation
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Input"
        ws["A1"], ws["B1"], ws["C1"] = "Name", 21, "=B1*2"
        ws.merge_cells("E1:F2")
        ws["E1"] = "merged"
        dv = DataValidation(type="list", formula1='"a,b"')
        ws.add_data_validation(dv)
        dv.add("A3")
        ws.conditional_formatting.add("B1", CellIsRule(operator="greaterThan", formula=["5"], fill=PatternFill("solid", fgColor="FFFF00")))
        ws.column_dimensions["A"].width = 33
        wb.create_sheet("Reference Data")["A1"] = "House"
        wb.save(path)

    def setUp(self):
        import tempfile
        import make_session23_xlsx as mx
        self.mx = mx
        self.tmp = tempfile.TemporaryDirectory()
        self.master = pathlib.Path(self.tmp.name, "Classification_for_Horoscope_Analysis_v7_1.xlsx")
        self.make_master(self.master)
        self.original = self.master.read_bytes()

    def tearDown(self):
        self.tmp.cleanup()

    def _typed_chart(self):
        import datetime
        return dict(lagna=7, lagna_deg=3.25, signs={"Sun": 10, "Moon": 2, "Mars": 0, "Mercury": 9, "Jupiter": 5,
                                                    "Venus": 11, "Saturn": 6, "Rahu": 4, "Ketu": 10},
                    degs={"Sun": 1.5, "Moon": 29.75, "Mars": 0.0, "Mercury": 12.0, "Jupiter": 7.125, "Venus": 18.5,
                          "Saturn": 22.0, "Rahu": 9.0, "Ketu": 9.0},
                    retro={"Saturn": True, "Rahu": True, "Ketu": True}, gender="Female", day_birth=False,
                    birth=datetime.datetime(1979, 3, 2, 21, 5))

    def test_install_keeps_the_chart_typed_on_s23_chart(self):
        # request of 19 Dec 2026: an install rebuilds the calculator sheets but keeps the chart on S23_Chart
        import datetime
        first = self.mx.install_in_master(self.master)
        self.assertEqual(first["chart"], {"kept": 0, "skipped": []})          # no chart yet: the sample stays
        wb = openpyxl.load_workbook(self.master)
        c, now = self._typed_chart(), datetime.datetime(2026, 12, 19, 9, 30)
        self.mx.set_inputs(wb, c, now)                                          # "Now" frozen by hand
        wb.save(self.master)
        done = self.mx.install_in_master(self.master)
        self.assertEqual(done["chart"]["skipped"], [])
        self.assertEqual(done["chart"]["kept"], 2 + 9 * 3 + 4)
        ws = openpyxl.load_workbook(self.master)[self.mx.PREFIX + "Chart"]
        names = [r["sanskrit"] for r in RULES["reference"]["RASHI"]]
        self.assertEqual((ws[self.mx.LAGNA_CELL].value, ws[self.mx.LAGNA_DEG_CELL].value), (names[7], 3.25))
        for k, p in enumerate(br.PLANET_ORDER):
            r = self.mx.PLANET_ROW0 + k
            self.assertEqual((ws.cell(row=r, column=2).value, ws.cell(row=r, column=3).value), (names[c["signs"][p]], c["degs"][p]), p)
            self.assertEqual(ws.cell(row=r, column=self.mx.RETRO_COL).value, "yes" if p in c["retro"] else None, p)
        self.assertEqual((ws[self.mx.BIRTH_CELL].value, ws[self.mx.NOW_CELL].value), (c["birth"], now))
        self.assertEqual((ws[self.mx.GENDER_CELL].value, ws[self.mx.DAY_CELL].value), ("Female", "no"))
        self.assertEqual(ws[self.mx.MOON_LON_CELL].value, f"=D{self.mx.PLANET_ROW0 + 1}*30+C{self.mx.PLANET_ROW0 + 1}")

    def test_install_leaves_out_a_chart_value_the_sheet_does_not_accept(self):
        self.mx.install_in_master(self.master)
        wb = openpyxl.load_workbook(self.master)
        self.mx.set_inputs(wb, self._typed_chart(), "=NOW()")
        ws = wb[self.mx.PREFIX + "Chart"]
        ws[self.mx.LAGNA_CELL] = "Leo"                                          # not a drop-down name
        ws.cell(row=self.mx.PLANET_ROW0, column=3, value=45)                    # not a degree within a sign
        wb.save(self.master)
        done = self.mx.install_in_master(self.master)
        self.assertEqual(done["chart"]["skipped"], ["B3 ('Leo')", f"C{self.mx.PLANET_ROW0} (45)"])
        ws = openpyxl.load_workbook(self.master)[self.mx.PREFIX + "Chart"]
        self.assertEqual((ws[self.mx.LAGNA_CELL].value, ws.cell(row=self.mx.PLANET_ROW0, column=3).value), ("Simha", 15))
        self.assertEqual(ws[self.mx.NOW_CELL].value, "=NOW()")
        self.assertEqual(ws[self.mx.GENDER_CELL].value, "Female")

    def test_install_adds_the_sheets_keeps_a_backup_and_leaves_other_sheets_alone(self):
        done = self.mx.install_in_master(self.master)
        self.assertEqual(done["backup"].read_bytes(), self.original)
        self.assertTrue(done["wrote_data"])
        wb = openpyxl.load_workbook(self.master)
        self.assertEqual(wb.sheetnames[:2], ["Input", "Reference Data"])
        for n in ("README", "Chart", "Classes_Calc", "Roles_Calc", "Dasha_Calc", "Predict_Calc", "Ref_Calc", "Classes",
                  "ClassRules", "Badhaka", "DignityEffect", "Digbala", "DashaRoleText", "GrahaInBhava", "GrahaPair",
                  "BhavaLordIn", "GrahaRashi"):
            self.assertIn("S23_" + n, wb.sheetnames)
        old = openpyxl.load_workbook(done["backup"])
        for ws in old.worksheets:
            new = wb[ws.title]
            self.assertEqual([[c.value for c in row] for row in ws.iter_rows()], [[c.value for c in row] for row in new.iter_rows()])
            self.assertEqual(sorted(map(str, ws.merged_cells.ranges)), sorted(map(str, new.merged_cells.ranges)))
            self.assertEqual(len(ws.data_validations.dataValidation), len(new.data_validations.dataValidation))
            self.assertEqual(len(ws.conditional_formatting), len(new.conditional_formatting))
            self.assertEqual({k: v.width for k, v in ws.column_dimensions.items()}, {k: v.width for k, v in new.column_dimensions.items()})

    def test_the_installed_data_sheets_read_back_as_the_committed_rules(self):
        self.mx.install_in_master(self.master)
        got = b23_read(self.master)
        self.assertEqual(got, {k: v for k, v in RULES_JSON().items() if k not in ("reference", "meta")})

    def test_reinstall_keeps_your_edits_unless_you_reset(self):
        self.mx.install_in_master(self.master)
        wb = openpyxl.load_workbook(self.master)
        ws = wb["S23_GrahaInBhava"]
        row = next(r for r in range(2, ws.max_row + 1) if ws.cell(row=r, column=1).value == "Moon" and ws.cell(row=r, column=2).value == 1)
        ws.cell(row=row, column=3).value = "My own reading of the Moon in the 1st."
        wb.save(self.master)
        done = self.mx.install_in_master(self.master)
        self.assertFalse(done["wrote_data"])
        self.assertEqual(openpyxl.load_workbook(self.master)["S23_GrahaInBhava"].cell(row=row, column=3).value, "My own reading of the Moon in the 1st.")
        self.assertEqual(b23_read(self.master)["graha_in_bhava"][row - 2]["points"], ["My own reading of the Moon in the 1st."])
        self.mx.install_in_master(self.master, reset_data=True)
        self.assertNotEqual(openpyxl.load_workbook(self.master)["S23_GrahaInBhava"].cell(row=row, column=3).value, "My own reading of the Moon in the 1st.")

    def test_every_install_keeps_its_own_backup_in_the_backups_folder(self):
        first = self.mx.install_in_master(self.master)
        wb = openpyxl.load_workbook(self.master)
        wb["S23_GrahaInBhava"].cell(row=3, column=3).value = "An edit made before --reset-data."
        wb.save(self.master)
        edited = self.master.read_bytes()
        second = self.mx.install_in_master(self.master, reset_data=True)          # same day, seconds later
        self.assertNotEqual(first["backup"], second["backup"])
        for done in (first, second):
            self.assertEqual(done["backup"].parent, self.master.parent / "backups")
            self.assertRegex(done["backup"].name, r"^Classification_for_Horoscope_Analysis_v7_1\.before-session23-\d{4}-\d{2}-\d{2}_\d{6}(-\d+)?\.xlsx$")
        self.assertEqual(first["backup"].read_bytes(), self.original)
        self.assertEqual(second["backup"].read_bytes(), edited)                    # the edit survives in its backup
        import build_session23 as b23
        self.assertEqual(b23.find_master(self.master.parent), self.master)         # backups never look like the master

    # ---- upgrading a workbook that has the previous release's S23_ sheets
    def install_previous_release(self):
        """The master as the previous release left it: its ten data sheets, the old 5-column BhavaLordIn."""
        import build_session23 as b23
        prev = json.loads((ROOT / "session23_rules.previous.json").read_text(encoding="utf-8"))
        fake = dict(prev, bhava_nature=[], aspect_meaning=[], life_areas=[], conditions=[], remedies=[],
                    bhava_lord_in=[dict(r, condition="", exchange=False) for r in prev["bhava_lord_in"]])
        wb = openpyxl.load_workbook(self.master)
        write_release(wb, fake)
        for n in ("BhavaNature", "AspectMeaning", "LifeAreas", "Conditions", "Remedies"):
            del wb["S23_" + n]
        wb["S23_BhavaLordIn"].delete_cols(6, 2)
        wb.save(self.master)
        return prev

    def rows_of(self, ws):
        return [[c.value for c in r] for r in ws.iter_rows(min_row=2) if any(c.value not in (None, "") for c in r)]

    def test_upgrade_replaces_untouched_rows(self):
        import build_session23 as b23
        self.install_previous_release()
        done = self.mx.install_in_master(self.master)
        self.assertFalse(done["wrote_data"])
        up = done["upgrade"]
        self.assertEqual((up["kept"], up["deleted"]), ([], []))
        self.assertEqual(sorted(up["new_sheets"]), sorted("S23_" + n for n in ("BhavaNature", "AspectMeaning", "LifeAreas", "Conditions", "Remedies",
                                                                     "Yogas", "NakshatraThemes", "NakshatraReadings", "SignReadings", "LagnaRoles")))
        self.assertGreater(up["updated"], 90)
        want = {k: v for k, v in RULES.items() if k not in ("reference", "meta")}
        self.assertEqual(b23.read_workbook(self.master), want)
        again = self.mx.install_in_master(self.master)["upgrade"]                  # a second run changes nothing
        self.assertEqual((again["updated"], again["added"], again["kept"], again["new_sheets"]), (0, 0, [], []))
        self.assertEqual(b23.read_workbook(self.master), want)

    def install_s28_29_release(self):
        """The master as the Sessions 28-29 release left it (every data sheet, no Session 24 class rows)."""
        import apply_teacher_slides as a
        import build_session23 as b23
        prev = json.loads((ROOT / "session23_rules.previous.json").read_text(encoding="utf-8"))
        wb = openpyxl.load_workbook(self.master)
        write_release(wb, a.apply_s28_29(a.apply(prev)))
        wb["S23_GrahaInBhava"].delete_cols(7, 2)                        # the columns of the class of 29 Oct 2026
        wb["S23_Remedies"].delete_cols(4)
        wb.save(self.master)

    def test_upgrade_from_s28_29_release_brings_the_class_rows(self):
        import build_session23 as b23
        import session24_class_texts as t
        self.install_s28_29_release()
        wb = openpyxl.load_workbook(self.master)
        ws = wb["S23_GrahaInBhava"]
        moon1 = next(i for i in range(2, ws.max_row + 1) if (ws.cell(row=i, column=1).value, ws.cell(row=i, column=2).value) == ("Moon", 1))
        ws.cell(row=moon1, column=4, value="My own note from the class.")
        wb.save(self.master)
        up = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual(up["kept"], [("S23_GrahaInBhava", ("Moon", 1))])
        # the five classes' rows, then the class of 28 Nov 2026's: its new rows, and the 17 rows it changes that the
        # earlier classes had not (the others they had changed already)
        self.assertEqual((up["updated"], up["added"], up["deleted"]), (102 + 17, 87 + S29_ADDED + Y24_ADDED + S30_ADDED + S31_TIPS + S21_TIP + EARLY_TIPS, []))
        got = b23.read_workbook(self.master)
        want = {k: v for k, v in RULES.items() if k not in ("reference", "meta")}
        self.assertEqual(got["remedies"], want["remedies"])
        for row in got["graha_in_bhava"]:
            key = (row["planet"], row["house"])
            if key == ("Moon", 1):
                self.assertEqual(row["extra"], ["My own note from the class."])
            elif key in t.GRAHA_IN_BHAVA_EXTRA:                              # then the class of 28 Nov's points
                self.assertEqual(row["extra"], t.GRAHA_IN_BHAVA_EXTRA[key] + t29.GRAHA_IN_BHAVA_EXTRA.get(key, []), key)

    def install_s24_release(self):
        """The master as the class-of-22-Oct release left it: every data sheet, but GrahaInBhava without IfWeak and
        IfStrong, and Remedies without Houses."""
        import apply_teacher_slides as a
        import build_session23 as b23
        prev = json.loads((ROOT / "session23_rules.previous.json").read_text(encoding="utf-8"))
        wb = openpyxl.load_workbook(self.master)
        write_release(wb, a.apply_s24_class(a.apply_s28_29(a.apply(prev))))
        wb["S23_GrahaInBhava"].delete_cols(7, 2)
        wb["S23_Remedies"].delete_cols(4)
        wb.save(self.master)

    def test_upgrade_from_s24_release_brings_the_29_oct_class(self):
        import build_session23 as b23
        import session25_class_texts as t
        self.install_s24_release()
        self.assertEqual(len(self.mx.shipped_versions()), 18)
        wb = openpyxl.load_workbook(self.master)
        ws = wb["S23_Remedies"]
        mars = next(i for i in range(2, ws.max_row + 1) if ws.cell(row=i, column=1).value == "Mars")
        hers = ws.cell(row=mars, column=2).value
        ws.cell(row=mars, column=2, value="My own wording of her Mars remedy.")
        wb.save(self.master)
        up = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual(up["kept"], [("S23_Remedies", ("Mars", "My own wording of her Mars remedy.", 0))])
        self.assertEqual((up["added"], up["deleted"]),                         # 25 + November's 50 + 28 Nov's
                         (75 + S29_ADDED + Y24_ADDED + S30_ADDED + S31_TIPS + S21_TIP + EARLY_TIPS, [("S23_Remedies", ("Mars", hers, 0))]))
        wb = openpyxl.load_workbook(self.master)
        self.assertEqual([c.value for c in wb["S23_GrahaInBhava"][1]][6:8], ["IfWeak", "IfStrong"])
        self.assertEqual(wb["S23_Remedies"].cell(row=1, column=4).value, "Houses")
        got = b23.read_workbook(self.master)
        mine = next(r for r in got["remedies"] if r["text"] == "My own wording of her Mars remedy.")
        self.assertEqual(mine["houses"], [2, 7, 8, 12])                   # still shown for Mars in the 2nd, 7th, 8th, 12th
        want = {k: v for k, v in RULES.items() if k not in ("reference", "meta")}
        self.assertEqual(got["graha_in_bhava"], want["graha_in_bhava"])
        self.assertEqual([r for r in got["remedies"] if r is not mine], [r for r in want["remedies"] if r["text"] != hers])
        for row in got["graha_in_bhava"]:
            key = (row["planet"], row["house"])
            if key in t.GRAHA_IN_BHAVA_EXTRA:                                # then the class of 28 Nov's points
                self.assertEqual((row["extra"], row["if_weak"]),
                                 (t.GRAHA_IN_BHAVA_EXTRA[key] + t29.GRAHA_IN_BHAVA_EXTRA.get(key, []), t.IF_WEAK.get(key, [])))
        again = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual((again["updated"], again["added"]), (0, 0))

    def install_s25_release(self):
        """The master as the class-of-29-Oct release left it: every data sheet, but GrahaPair without Relation."""
        import apply_teacher_slides as a
        import build_session23 as b23
        prev = json.loads((ROOT / "session23_rules.previous.json").read_text(encoding="utf-8"))
        wb = openpyxl.load_workbook(self.master)
        write_release(wb, a.apply_s25_class(a.apply_s24_class(a.apply_s28_29(a.apply(prev)))))
        wb["S23_GrahaPair"].delete_cols(7)
        wb.save(self.master)

    def test_upgrade_from_s25_release_brings_the_classes_of_november(self):
        import build_session23 as b23
        import session26_class_texts as t26
        import session27_class_texts as t27
        self.install_s25_release()
        self.assertEqual(len(self.mx.shipped_versions()), 18)
        wb = openpyxl.load_workbook(self.master)
        ws = wb["S23_GrahaPair"]
        vs = next(i for i in range(2, ws.max_row + 1) if (ws.cell(row=i, column=1).value, ws.cell(row=i, column=2).value)
                  == ("Venus", "Saturn"))
        ws.cell(row=vs, column=3, value="My own note on Venus with Saturn.")
        wb.save(self.master)
        up = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual(up["kept"], [("S23_GrahaPair", ("Venus", "Saturn"))])
        import session28_class_texts as t28c
        self.assertEqual(up["added"], len(t26.REMEDIES) + len(t27.REMEDIES)
                         + len(t28c.LORD_IN) + len(t28c.BHAVA_NATURE) + len(t28c.REMEDIES) + S29_ADDED + Y24_ADDED + S30_ADDED + S31_TIPS + S21_TIP + EARLY_TIPS)
        wb = openpyxl.load_workbook(self.master)
        self.assertEqual(wb["S23_GrahaPair"].cell(row=1, column=7).value, "Relation")
        got = b23.read_workbook(self.master)
        mine = next(r for r in got["graha_pair"] if (r["a"], r["b"]) == ("Venus", "Saturn"))
        self.assertEqual((mine["conjunction"], mine["relation"]),                  # the edit kept; the new column filled
                         ("My own note on Venus with Saturn.", t26.RELATION_FRIENDS.format(a="Venus", b="Saturn")))
        want = {k: v for k, v in RULES.items() if k not in ("reference", "meta")}
        self.assertEqual(got["graha_in_bhava"], want["graha_in_bhava"])
        self.assertEqual(got["remedies"], want["remedies"])
        self.assertEqual([r for r in got["graha_pair"] if r is not mine],
                         [r for r in want["graha_pair"] if (r["a"], r["b"]) != ("Venus", "Saturn")])
        again = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual((again["updated"], again["added"]), (0, 0))

    def test_upgrade_from_the_release_that_had_no_date_for_class_27(self):
        # the release of 19 Nov 2026 labelled class 27's rows "Class 27, Nov 2026"; the class was on 12 Nov 2026
        import apply_teacher_slides as a
        import build_session23 as b23
        import session27_class_texts as t27
        prev = json.loads((ROOT / "session23_rules.previous.json").read_text(encoding="utf-8"))
        s25 = a.apply_s25_class(a.apply_s24_class(a.apply_s28_29(a.apply(prev))))
        wb = openpyxl.load_workbook(self.master)
        write_release(wb, a.apply_s27_class(a.apply_s26_class(s25), source="Class 27, Nov 2026"))
        wb.save(self.master)
        self.assertEqual(len(self.mx.shipped_versions()), 18)
        up = self.mx.install_in_master(self.master)["upgrade"]
        import session28_class_texts as t28c
        new = len(t28c.LORD_IN) + len(t28c.BHAVA_NATURE) + len(t28c.REMEDIES) + S29_ADDED + Y24_ADDED + S30_ADDED + S31_TIPS + S21_TIP + EARLY_TIPS
        self.assertEqual((up["kept"], up["added"]), ([], new))                  # the classes of 19 and 28 Nov's rows
        self.assertEqual(up["updated"], len(t27.REMEDIES) + len(t28c.ASPECT_ADD) + len(t28c.KARAKA_FEMALE)
                         + len(t28c.RELATION_ADD) + S29_UPDATED)                   # class 27 takes its date
        got = b23.read_workbook(self.master)
        self.assertEqual(got["remedies"], RULES["remedies"])
        self.assertNotIn("Class 27, Nov 2026", {r["source"] for r in got["remedies"]})

    def test_upgrade_from_the_12_nov_release_brings_the_class_of_19_nov(self):
        import apply_teacher_slides as a
        import build_session23 as b23
        import session28_class_texts as t28c
        prev = json.loads((ROOT / "session23_rules.previous.json").read_text(encoding="utf-8"))
        s27 = a.apply_s27_class(a.apply_s26_class(a.apply_s25_class(a.apply_s24_class(a.apply_s28_29(a.apply(prev))))))
        wb = openpyxl.load_workbook(self.master)
        write_release(wb, s27)
        ws = wb["S23_AspectMeaning"]
        r = next(i for i in range(2, ws.max_row + 1) if (ws.cell(row=i, column=1).value, ws.cell(row=i, column=2).value) == ("Mars", 8))
        ws.cell(row=r, column=4, value="My own note on Mars's 8th aspect.")
        wb.save(self.master)
        up = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual(up["kept"], [("S23_AspectMeaning", ("Mars", 8, ""))])
        self.assertEqual(up["added"], len(t28c.LORD_IN) + len(t28c.BHAVA_NATURE) + len(t28c.REMEDIES) + S29_ADDED + Y24_ADDED + S30_ADDED + S31_TIPS + S21_TIP + EARLY_TIPS)
        self.assertEqual(up["updated"], len(t28c.ASPECT_ADD) - 1 + len(t28c.KARAKA_FEMALE) + len(t28c.RELATION_ADD)
                         + S29_UPDATED)                                    # the class of 28 Nov changes other rows
        got = b23.read_workbook(self.master)
        want = {k: v for k, v in RULES.items() if k not in ("reference", "meta")}
        for k in ("bhava_lord_in", "life_areas", "bhava_nature", "remedies", "graha_pair"):
            self.assertEqual(got[k], want[k], k)
        mars8 = next(x for x in got["aspect_meaning"] if (x["planet"], x["aspect"], x["from_house"]) == ("Mars", 8, None))
        self.assertEqual(mars8["text"], "My own note on Mars's 8th aspect.")          # kept as edited
        again = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual((again["updated"], again["added"]), (0, 0))

    def test_upgrade_withdraws_her_qa_dignity_tip(self):
        # the release of 20 Nov 2026 carried a tip with her Q&A figures (Mūlatrikoṇa 90%, own house 75%); the user ruled
        # that the earlier sessions' Sthāna Bala stands, so --install takes the tip out
        import apply_teacher_slides as a
        import build_session23 as b23
        import session28_class_texts as t28c
        prev = json.loads((ROOT / "session23_rules.previous.json").read_text(encoding="utf-8"))
        s27 = a.apply_s27_class(a.apply_s26_class(a.apply_s25_class(a.apply_s24_class(a.apply_s28_29(a.apply(prev))))))
        wb = openpyxl.load_workbook(self.master)
        write_release(wb, a.apply_s28_class(s27, withdrawn=True))
        wb.save(self.master)
        self.assertEqual(len(self.mx.shipped_versions()), 18)
        up = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual((up["kept"], up["added"], up["updated"]), ([], S29_ADDED + Y24_ADDED + S30_ADDED + S31_TIPS + S21_TIP + EARLY_TIPS, S29_UPDATED))   # and the class of 28 Nov
        got = b23.read_workbook(self.master)
        self.assertEqual(got["remedies"], RULES["remedies"])
        self.assertNotIn(t28c.WITHDRAWN[0][1], [r["text"] for r in got["remedies"]])

    def test_upgrade_from_the_21_nov_release_brings_the_class_of_28_nov(self):
        import apply_teacher_slides as a
        import build_session23 as b23
        import session29_class_texts as t
        prev = json.loads((ROOT / "session23_rules.previous.json").read_text(encoding="utf-8"))
        s28 = a.apply_s28_class(a.apply_s27_class(a.apply_s26_class(a.apply_s25_class(a.apply_s24_class(
            a.apply_s28_29(a.apply(prev)))))))
        self.assertEqual(self.mx.shipped_versions()[-10], s28)
        wb = openpyxl.load_workbook(self.master)
        write_release(wb, s28)
        ws = wb["S23_GrahaInBhava"]
        r = next(i for i in range(2, ws.max_row + 1) if (ws.cell(row=i, column=1).value, ws.cell(row=i, column=2).value) == ("Ketu", 4))
        ws.cell(row=r, column=4, value="My own note on Ketu in the 4th.")
        wb.save(self.master)
        up = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual(up["kept"], [("S23_GrahaInBhava", ("Ketu", 4))])
        self.assertEqual((up["added"], up["updated"]), (S29_ADDED + Y24_ADDED + S30_ADDED + S31_TIPS + S21_TIP + EARLY_TIPS, S29_UPDATED - 1))    # her Ketu-in-the-4th points wait
        got = b23.read_workbook(self.master)
        want = {k: v for k, v in RULES.items() if k not in ("reference", "meta")}
        for k in ("bhava_lord_in", "aspect_meaning", "chart_readings", "graha_pair", "remedies"):
            self.assertEqual(got[k], want[k], k)
        mine = next(x for x in got["graha_in_bhava"] if (x["planet"], x["house"]) == ("Ketu", 4))
        self.assertEqual(mine["extra"], ["My own note on Ketu in the 4th."])                  # kept as edited
        self.assertEqual([x for x in got["graha_in_bhava"] if x is not mine],
                         [x for x in want["graha_in_bhava"] if (x["planet"], x["house"]) != ("Ketu", 4)])
        self.assertIn(t.EIGHTH_LORD_RULE, open(ROOT / "make_session23_xlsx.py", encoding="utf-8").read() + br.EIGHTH_LORD_RULE)
        again = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual((again["updated"], again["added"]), (0, 0))

    def test_upgrade_from_the_28_nov_release_brings_her_yogas(self):
        import apply_teacher_slides as a
        import build_session23 as b23
        import yogas_2024_texts as y
        s29 = self.mx.shipped_versions()[-9]
        self.assertNotIn("yogas", s29)
        wb = openpyxl.load_workbook(self.master)
        write_release(wb, s29)                               # the release of 3 Dec 2026 had no S23_Yogas sheet
        wb.save(self.master)
        up = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual((up["new_sheets"], up["added"], up["updated"], up["kept"]), (["S23_Yogas"] + NAV_SHEETS, Y24_ADDED + S30_ADDED + S31_TIPS + S21_TIP + EARLY_TIPS, 0, []))
        self.assertEqual(Y24_ADDED, len(y.TIPS))
        want = {k: v for k, v in RULES.items() if k not in ("reference", "meta")}
        self.assertEqual(b23.read_workbook(self.master), want)
        # a yoga the user re-words keeps the user's words at the next install
        wb = openpyxl.load_workbook(self.master)
        ws = wb["S23_Yogas"]
        r = next(i for i in range(2, ws.max_row + 1) if ws.cell(row=i, column=1).value == "hamsa")
        ws.cell(row=r, column=5, value="My own note on Hamsa Yoga.")
        wb.save(self.master)
        again = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual((again["updated"], again["added"], again["kept"]), (0, 0, [("S23_Yogas", "hamsa")]))
        self.assertEqual(next(x for x in b23.read_workbook(self.master)["yogas"] if x["key"] == "hamsa")["results"],
                         "My own note on Hamsa Yoga.")

    def test_upgrade_from_the_7_dec_release_adds_the_combined_pancha_mahapurusha(self):
        import apply_teacher_slides as a
        import build_session23 as b23
        s29, dec7 = self.mx.shipped_versions()[-9:-7]
        self.assertEqual(dec7, a.apply_2024_yogas(s29, first_shipped=True))
        self.assertNotIn("pancha_mahapurusha", [x["key"] for x in dec7["yogas"]])
        wb = openpyxl.load_workbook(self.master)
        write_release(wb, dec7)
        wb.save(self.master)
        up = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual((up["new_sheets"], up["added"], up["updated"], up["kept"], up["deleted"]),
                         (NAV_SHEETS, 1 + S30_ADDED + S31_TIPS + S21_TIP + EARLY_TIPS + S31_YOGA_ADDED, S31_YOGA_UPDATED + VASI_UPDATED, [], []))
        want = {k: v for k, v in RULES.items() if k not in ("reference", "meta")}
        self.assertEqual(b23.read_workbook(self.master), want)                   # in her order: before Ruchaka
        keys = [x["key"] for x in b23.read_workbook(self.master)["yogas"]]
        self.assertEqual(keys.index("pancha_mahapurusha") + 1, keys.index("ruchaka"))
        again = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual((again["updated"], again["added"], again["deleted"]), (0, 0, []))

    def test_upgrade_from_the_10_dec_release_adds_her_ayyappa_tip(self):
        import apply_teacher_slides as a
        import build_session23 as b23
        import session30_class_texts as t
        s29, dec10 = self.mx.shipped_versions()[-9], self.mx.shipped_versions()[-7]
        self.assertEqual(dec10, a.apply_2024_yogas(s29))
        wb = openpyxl.load_workbook(self.master)
        write_release(wb, dec10)
        wb.save(self.master)
        up = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual((up["new_sheets"], up["added"], up["updated"], up["kept"], up["deleted"]),
                         (NAV_SHEETS, S30_ADDED + S31_TIPS + S21_TIP + EARLY_TIPS + S31_YOGA_ADDED, S31_YOGA_UPDATED + VASI_UPDATED, [], []))
        self.assertEqual(S30_ADDED, len(t.REMEDIES))
        want = {k: v for k, v in RULES.items() if k not in ("reference", "meta")}
        got = b23.read_workbook(self.master)
        self.assertEqual(got, want)
        tips = [r["text"] for r in got["remedies"] if r["topic"] == "Tip"]
        self.assertEqual(tips[-1 - S31_TIPS - S21_TIP - EARLY_TIPS], t.REMEDIES[0][1])         # after the other tips, before the later ones
        again = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual((again["updated"], again["added"], again["deleted"]), (0, 0, []))

    def test_upgrade_from_the_10_dec_class_release_brings_the_class_of_17_dec(self):
        import apply_teacher_slides as a
        import build_session23 as b23
        import session31_class_texts as t
        last = self.mx.shipped_versions()[-6]
        self.assertEqual(last, a.apply_s30_class(a.apply_2024_yogas(self.mx.shipped_versions()[-9])))
        self.assertEqual((S31_TIPS, S31_YOGA_ADDED, S31_YOGA_UPDATED),
                         (len(t.REMEDIES), len(t.NEW_YOGAS) + len(t.ABOUT), len(t.YOGA_UPDATES)))
        wb = openpyxl.load_workbook(self.master)
        write_release(wb, last)
        ws = wb["S23_Yogas"]                                 # a yoga the user re-worded keeps the user's words
        r = next(i for i in range(2, ws.max_row + 1) if ws.cell(row=i, column=1).value == "saraswati")
        ws.cell(row=r, column=4, value="My own rule for Sarasvatī Yoga.")
        wb.save(self.master)
        up = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual((up["new_sheets"], up["added"], up["updated"], up["kept"], up["deleted"]),
                         (NAV_SHEETS, S31_TIPS + S21_TIP + EARLY_TIPS + S31_YOGA_ADDED, S31_YOGA_UPDATED - 1 + VASI_UPDATED, [("S23_Yogas", "saraswati")], []))
        got = b23.read_workbook(self.master)
        want = {k: v for k, v in RULES.items() if k not in ("reference", "meta")}
        self.assertEqual({k: v for k, v in got.items() if k != "yogas"}, {k: v for k, v in want.items() if k != "yogas"})
        self.assertEqual([x["key"] for x in got["yogas"]], list(br.YOGA_KEYS))      # the two new ones in her order
        mine = next(x for x in got["yogas"] if x["key"] == "saraswati")
        self.assertEqual(mine["definition"], "My own rule for Sarasvatī Yoga.")
        self.assertEqual([x for x in got["yogas"] if x is not mine], [x for x in want["yogas"] if x["key"] != "saraswati"])
        again = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual((again["updated"], again["added"], again["deleted"]), (0, 0, []))

    def test_upgrade_from_the_17_dec_release_brings_the_vasi_ruling(self):
        import apply_teacher_slides as a
        import build_session23 as b23
        import session31_class_texts as t
        dec17 = self.mx.shipped_versions()[-5]
        self.assertEqual(dec17, a.apply_s31_class(self.mx.shipped_versions()[-6]))
        self.assertEqual(VASI_UPDATED, len(t.RULING_19_DEC))
        wb = openpyxl.load_workbook(self.master)
        write_release(wb, dec17)
        wb.save(self.master)
        up = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual((up["new_sheets"], up["added"], up["updated"], up["kept"], up["deleted"]), (NAV_SHEETS, S21_TIP + EARLY_TIPS, VASI_UPDATED, [], []))
        want = {k: v for k, v in RULES.items() if k not in ("reference", "meta")}
        got = b23.read_workbook(self.master)
        self.assertEqual(got, want)
        self.assertIn("does not form", next(x for x in got["yogas"] if x["key"] == "vasi")["definition"])
        again = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual((again["updated"], again["added"], again["deleted"]), (0, 0, []))

    def test_upgrade_from_the_19_dec_release_brings_her_session_21_tip(self):
        import apply_teacher_slides as a
        import build_session23 as b23
        import session21_tip_texts as t
        dec19 = self.mx.shipped_versions()[-4]
        self.assertEqual(dec19, a.apply_ruling_19_dec(self.mx.shipped_versions()[-5]))
        self.assertEqual(S21_TIP, len(t.REMEDIES))
        wb = openpyxl.load_workbook(self.master)
        write_release(wb, dec19)
        wb.save(self.master)
        up = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual((up["new_sheets"], up["added"], up["updated"], up["kept"], up["deleted"]), (NAV_SHEETS, S21_TIP + EARLY_TIPS, 0, [], []))
        want = {k: v for k, v in RULES.items() if k not in ("reference", "meta")}
        got = b23.read_workbook(self.master)
        self.assertEqual(got, want)
        tips = [r for r in got["remedies"] if r["topic"] == "Tip"]
        self.assertEqual((tips[-1 - EARLY_TIPS]["text"], tips[-1 - EARLY_TIPS]["source"]), (t.REMEDIES[0][1], "S21 tip of the day"))
        again = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual((again["updated"], again["added"], again["deleted"]), (0, 0, []))

    def test_upgrade_from_the_24_dec_release_brings_her_early_tips(self):
        import apply_teacher_slides as a
        import build_session23 as b23
        import early_tips_texts as t
        dec24 = self.mx.shipped_versions()[-3]
        self.assertEqual(dec24, a.apply_s21_tip(self.mx.shipped_versions()[-4]))
        self.assertEqual(EARLY_TIPS, len(t.REMEDIES))
        wb = openpyxl.load_workbook(self.master)
        write_release(wb, dec24)
        wb.save(self.master)
        up = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual((up["new_sheets"], up["added"], up["updated"], up["kept"], up["deleted"]), (NAV_SHEETS, EARLY_TIPS, 0, [], []))
        want = {k: v for k, v in RULES.items() if k not in ("reference", "meta")}
        got = b23.read_workbook(self.master)
        self.assertEqual(got, want)
        tips = [r for r in got["remedies"] if r["topic"] == "Tip"]
        self.assertEqual([(r["text"], r["source"]) for r in tips[-EARLY_TIPS:]], [(x, s) for _, x, _, s in t.REMEDIES])
        again = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual((again["updated"], again["added"], again["deleted"]), (0, 0, []))

    def test_upgrade_from_the_early_tips_release_brings_the_planets_in_nakshatras(self):
        import apply_teacher_slides as a
        import build_session23 as b23
        dec26 = self.mx.shipped_versions()[-2]
        self.assertEqual(dec26, a.apply_early_tips(self.mx.shipped_versions()[-3]))
        wb = openpyxl.load_workbook(self.master)
        write_release(wb, dec26)
        wb["S23_GrahaInBhava"]["C2"] = "my own words"                              # the owner's edit stays
        wb.save(self.master)
        up = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual((up["new_sheets"], up["added"], up["updated"], up["deleted"]), (NAV_SHEETS, 0, 0, []))
        got = b23.read_workbook(self.master)
        self.assertEqual(got["graha_in_bhava"][0]["points"], ["my own words"])
        for k in ("nakshatra_themes", "nakshatra_readings"):
            self.assertEqual(got[k], RULES[k], k)
        wb = openpyxl.load_workbook(self.master)
        self.assertIn("S23_Nakshatra_Calc", wb.sheetnames)
        wb["S23_NakshatraReadings"]["D2"] = "my reading"
        wb.save(self.master)
        again = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual((again["new_sheets"], again["updated"], again["added"], again["deleted"]), ([], 0, 0, []))
        self.assertIn(("S23_NakshatraReadings", ("Ashwini", "about", "")), again["kept"])
        self.assertEqual(b23.read_workbook(self.master)["nakshatra_readings"][0]["may_show"], "my reading")

    def test_upgrade_from_the_nakshatras_release_brings_the_planets_in_signs(self):
        import apply_teacher_slides as a
        import build_session23 as b23
        last = self.mx.shipped_versions()[-1]
        self.assertEqual(last, a.apply_navgraha(self.mx.shipped_versions()[-2]))
        wb = openpyxl.load_workbook(self.master)
        write_release(wb, last)
        wb["S23_NakshatraReadings"]["D2"] = "my reading"                          # the owner's edit stays
        wb.save(self.master)
        up = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual((up["new_sheets"], up["added"], up["updated"], up["deleted"]), (SIGN_SHEETS, 0, 0, []))
        self.assertEqual(up["kept"], [("S23_NakshatraReadings", ("Ashwini", "about", ""))])
        got = b23.read_workbook(self.master)
        for k in ("sign_readings", "lagna_roles"):
            self.assertEqual(got[k], RULES[k], k)
        wb = openpyxl.load_workbook(self.master)
        self.assertIn("S23_Sign_Calc", wb.sheetnames)
        wb["S23_LagnaRoles"]["C2"] = "mixed"
        wb.save(self.master)
        again = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual((again["new_sheets"], again["updated"], again["added"], again["deleted"]), ([], 0, 0, []))
        self.assertIn(("S23_LagnaRoles", ("Mesha", "Sun")), again["kept"])
        self.assertEqual(b23.read_workbook(self.master)["lagna_roles"][0]["role"], "mixed")

    def test_user_remedy_rows_do_not_hide_her_new_rows(self):
        # her rows join existing topics (the Moon) and a topic the user may already use (Mars): a row the user added
        # must not take the place of one of hers
        import build_session23 as b23
        self.install_s28_29_release()
        wb = openpyxl.load_workbook(self.master)
        ws = wb["S23_Remedies"]
        last_moon = max(i for i in range(2, ws.max_row + 1) if ws.cell(row=i, column=1).value == "Moon")
        ws.insert_rows(last_moon + 1)
        for j, v in enumerate(["Moon", "My own Moon remedy.", "me"], 1):
            ws.cell(row=last_moon + 1, column=j, value=v)
        ws.append(["Mars", "My own Mars remedy.", "me"])
        wb.save(self.master)
        up = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual((up["updated"], up["added"]), (103 + 17, 87 + S29_ADDED + Y24_ADDED + S30_ADDED + S31_TIPS + S21_TIP + EARLY_TIPS))   # as from the S28-29 release, above
        self.assertEqual(sorted(k[1] for sheet, k in up["kept"] if sheet == "S23_Remedies"),
                         ["My own Mars remedy.", "My own Moon remedy."])
        got = [(r["topic"], r["text"]) for r in b23.read_workbook(self.master)["remedies"]]
        hers = [(r["topic"], r["text"]) for r in RULES["remedies"]]
        self.assertEqual([x for x in got if x not in (("Moon", "My own Moon remedy."), ("Mars", "My own Mars remedy."))], hers)
        self.assertEqual(got.index(("Moon", "My own Moon remedy.")), 8)          # still right after the Moon rows it followed
        s29_tip = next((r["topic"], r["text"]) for r in RULES["remedies"] if r["source"] == "S29 p.50")
        self.assertEqual(got.index(("Mars", "My own Mars remedy.")), got.index(s29_tip) + 1)   # still after the row it followed
        again = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual((again["updated"], again["added"]), (0, 0))

    def test_edited_row_is_kept_and_listed(self):
        import build_session23 as b23
        self.install_previous_release()
        wb = openpyxl.load_workbook(self.master)
        ws = wb["S23_GrahaInBhava"]
        r = next(i for i in range(2, ws.max_row + 1) if (ws.cell(row=i, column=1).value, ws.cell(row=i, column=2).value) == ("Moon", 1))
        ws.cell(row=r, column=3, value="My own note on the Moon in the 1st.")
        wb.save(self.master)
        up = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual(up["kept"], [("S23_GrahaInBhava", ("Moon", 1))])
        got = b23.read_workbook(self.master)
        moon1 = next(x for x in got["graha_in_bhava"] if (x["planet"], x["house"]) == ("Moon", 1))
        self.assertEqual(moon1["points"], ["My own note on the Moon in the 1st."])
        moon2 = next(x for x in got["graha_in_bhava"] if (x["planet"], x["house"]) == ("Moon", 2))
        self.assertEqual(moon2["status"], "taught")                               # the untouched rows did change

    def test_deleted_row_stays_deleted(self):
        import build_session23 as b23
        self.install_previous_release()
        wb = openpyxl.load_workbook(self.master)
        wb["S23_GrahaRashi"].delete_rows(2)                                       # the Sun in Mesha (Session 23)
        wb.save(self.master)
        up = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual(up["deleted"], [("S23_GrahaRashi", ("Sun", 1))])
        rows = b23.read_workbook(self.master)["graha_rashi"]
        self.assertNotIn(("Sun", 1), [(x["planet"], x["rashi"]) for x in rows])
        self.assertIn(("Moon", 7), [(x["planet"], x["rashi"]) for x in rows])     # this release's rows still arrive

    def test_user_added_class_rule_keeps_its_group(self):
        import build_session23 as b23
        self.install_previous_release()
        wb = openpyxl.load_workbook(self.master)
        ws = wb["S23_ClassRules"]
        last_kendra = max(i for i in range(2, ws.max_row + 1) if ws.cell(row=i, column=1).value == "Kendra")
        ws.insert_rows(last_kendra + 1)
        for j, v in enumerate(["Kendra", "any", "", "My extra Kendra note.", "class notes"], 1):
            ws.cell(row=last_kendra + 1, column=j, value=v)
        wb.save(self.master)
        up = self.mx.install_in_master(self.master)["upgrade"]
        self.assertIn(("S23_ClassRules", ("Kendra", "any", 1)), up["kept"])
        rules = b23.read_workbook(self.master)["class_rules"]                      # grouping still validates
        texts = [r["text"] for r in rules]
        i = texts.index("My extra Kendra note.")
        self.assertEqual((rules[i - 1]["class"], rules[i + 1]["class"]), ("Kendra", "Trikona"))

    def test_user_row_after_a_dropped_shipped_row_keeps_its_group(self):
        # a later release drops a shipped Kendra row; the user's own row that followed it must stay among the Kendra rows
        import copy
        import build_session23 as b23
        new = {k: v for k, v in RULES.items() if k != "reference"}
        old = copy.deepcopy(new)
        last_kendra = max(i for i, r in enumerate(old["class_rules"]) if r["class"] == "Kendra")
        old["class_rules"].insert(last_kendra + 1, {"class": "Kendra", "applies": "any", "exclude_houses": [],
                                                    "text": "A shipped line dropped later.", "slide": "4"})
        wb = openpyxl.Workbook()
        write_release(wb, old)
        ws = wb["S23_ClassRules"]
        mine = last_kendra + 4                                               # sheet row just after the shipped extra line
        ws.insert_rows(mine)
        for j, v in enumerate(["Kendra", "any", "", "My own Kendra line.", ""], 1):
            ws.cell(row=mine, column=j, value=v)
        report = self.mx.upgrade_data_sheets(wb, new, old)
        self.assertIn(("S23_ClassRules", ("Kendra", "any", 2)), report["kept"])
        x = pathlib.Path(self.tmp.name, "dropped.xlsx")
        wb.save(x)
        rules = b23.read_workbook(x)["class_rules"]                         # grouping still validates
        texts = [r["text"] for r in rules]
        self.assertNotIn("A shipped line dropped later.", texts)
        i = texts.index("My own Kendra line.")
        self.assertEqual((rules[i - 1]["class"], rules[i + 1]["class"]), ("Kendra", "Trikona"))

    def install_s23_27_release(self):
        """The master as the Sessions 23-27 release left it: no ChartReadings / DegreeStages sheets, ClassRules without When."""
        import apply_teacher_slides as ats
        import build_session23 as b23
        prev = json.loads((ROOT / "session23_rules.previous.json").read_text(encoding="utf-8"))
        s2327 = ats.apply(prev)
        self.assertNotIn("chart_readings", s2327)
        wb = openpyxl.load_workbook(self.master)
        write_release(wb, s2327)
        for n in ("ChartReadings", "DegreeStages"):
            if "S23_" + n in wb.sheetnames:
                del wb["S23_" + n]
        wb["S23_ClassRules"].delete_cols(6)
        wb.save(self.master)
        return s2327

    def test_round1_upgrade_from_s23_27_workbook(self):
        import build_session23 as b23
        self.install_s23_27_release()
        up = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual((up["kept"], up["deleted"]), ([], []))                    # unedited S23-27 rows are not "yours"
        self.assertEqual(sorted(up["new_sheets"]), sorted(["S23_ChartReadings", "S23_DegreeStages", "S23_Yogas"] + NAV_SHEETS))
        self.assertGreater(up["added"], 10)                                       # her S28 lord rows, the S29 tip
        ws = openpyxl.load_workbook(self.master)["S23_ClassRules"]
        self.assertEqual([c.value for c in ws[1]], b23.SHEETS["S23_ClassRules"])  # the old header gains When
        want = {k: v for k, v in RULES.items() if k not in ("reference", "meta")}
        self.assertEqual(b23.read_workbook(self.master), want)
        again = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual((again["updated"], again["added"], again["kept"], again["new_sheets"]), (0, 0, [], []))

    def test_edited_dusthana_row_kept(self):
        import build_session23 as b23
        self.install_s23_27_release()
        wb = openpyxl.load_workbook(self.master)
        ws = wb["S23_ClassRules"]
        r = next(i for i in range(2, ws.max_row + 1)
                 if (ws.cell(row=i, column=1).value, ws.cell(row=i, column=2).value) == ("Dusthana", "malefic"))
        ws.cell(row=r, column=4, value="My own Dusthana line.")
        wb.save(self.master)
        up = self.mx.install_in_master(self.master)["upgrade"]
        self.assertEqual(up["kept"], [("S23_ClassRules", ("Dusthana", "malefic", 0))])
        rows = b23.read_workbook(self.master)["class_rules"]
        mine = next(x for x in rows if (x["class"], x["applies"]) == ("Dusthana", "malefic"))
        self.assertEqual(mine["text"], "My own Dusthana line.")
        self.assertEqual(mine["when"], "not weak")              # a column the old sheet lacked comes from the release
        self.assertIn("S23_ChartReadings", openpyxl.load_workbook(self.master).sheetnames)

    def test_old_bhava_lord_in_header_upgraded(self):
        import build_session23 as b23
        self.install_previous_release()
        self.mx.install_in_master(self.master)
        ws = openpyxl.load_workbook(self.master)["S23_BhavaLordIn"]
        self.assertEqual([c.value for c in ws[1]], b23.SHEETS["S23_BhavaLordIn"])

    def test_backup_made_before_upgrade(self):
        self.install_previous_release()
        before = self.master.read_bytes()
        done = self.mx.install_in_master(self.master)
        self.assertEqual(done["backup"].read_bytes(), before)

    def test_sign_inputs_only_accept_a_sign_from_the_list(self):
        self.mx.install_in_master(self.master)
        lists = [d for d in openpyxl.load_workbook(self.master)["S23_Chart"].data_validations.dataValidation if d.type == "list"]
        signs = [d for d in lists if "B3" in str(d.sqref)]
        self.assertEqual(len(signs), 1)
        self.assertTrue(signs[0].showErrorMessage)          # a typed 'Vrishabha' is refused, not silently accepted
        others = sorted(str(d.sqref) for d in lists if d is not signs[0])
        self.assertEqual(others, sorted([self.mx.GENDER_CELL, self.mx.DAY_CELL,
                                         f"F{self.mx.PLANET_ROW0}:F{self.mx.PLANET_ROW0 + 8}"]))
        self.assertTrue(all(d.showErrorMessage for d in lists))

    def test_degree_inputs_only_accept_a_degree_within_the_sign(self):
        self.mx.install_in_master(self.master)
        dvs = [d for d in openpyxl.load_workbook(self.master)["S23_Chart"].data_validations.dataValidation if d.type == "decimal"]
        self.assertEqual(len(dvs), 1)
        self.assertIn(f"C{self.mx.PLANET_ROW0}:C{self.mx.PLANET_ROW0 + 8}", str(dvs[0].sqref))
        self.assertEqual((float(dvs[0].formula1), float(dvs[0].formula2)), (0.0, 29.999999))
        self.assertEqual(dvs[0].showErrorMessage, True)

    @unittest.skipUnless(SOFFICE, "LibreOffice is needed to recalculate the installed calculator")
    def test_installed_calculator_gives_the_slide_chart_roles(self):
        import tempfile
        mx = self.mx
        mx.install_in_master(self.master)
        with tempfile.TemporaryDirectory() as out:
            _lo_recalc([self.master], out)
            wb = openpyxl.load_workbook(pathlib.Path(out, self.master.name), data_only=True)
        want = br.planet_roles(RULES, 4, {"Moon": 6, "Ketu": 7, "Saturn": 9, "Jupiter": 10, "Mars": 3, "Sun": 2,
                                          "Venus": 2, "Mercury": 1, "Rahu": 1})
        got = {p: wb["S23_Roles_Calc"].cell(row=mx.ROLES_ROW0 + k, column=8).value or "" for k, p in enumerate(br.PLANET_ORDER)}
        self.assertEqual(got, {p: ", ".join(want[p]) for p in br.PLANET_ORDER})
        self.assertEqual(wb["Input"]["C1"].value, 42)                   # the master's own formulas still calculate


def b23_read(path):
    import build_session23 as b23
    return b23.read_workbook(path)


def RULES_JSON():
    return json.loads(JSON_PATH.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
