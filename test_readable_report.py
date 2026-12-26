#!/usr/bin/env python3
"""Your Reading (26 Dec 2026): the plain-language report, on invented charts only (no real person's birth details)."""
import re
import unittest

import bhava_rules as br
import readable_rules as rd
from test_page_fixes import needs_browser, run_page

RULES = br.load_rules()
SIGNS = [r["sanskrit"] for r in RULES["reference"]["RASHI"]]
LEVELS = {"Strongly supported within the selected astrological rules", "Moderately supported", "Mixed indications", "Requires further verification"}


OWNER = ["Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter"]
OWN = {p: {i for i, o in enumerate(OWNER) if o == p} for p in set(OWNER)}
EXALTED = {"Sun": 0, "Moon": 1, "Mars": 9, "Mercury": 5, "Jupiter": 3, "Venus": 11, "Saturn": 6}
SEEN = {"Mars": (4, 7, 8), "Jupiter": (5, 7, 9), "Saturn": (3, 7, 10)}
KENDRA, TRIKONA, DUSTHANA = {1, 4, 7, 10}, {1, 5, 9}, {6, 8, 12}


def varga_sign(n, lon):
    """The divisional sign by the Parāśara rules, written here on its own to check the page's."""
    s, d = int(lon // 30) % 12, lon % 30
    k = int(d * n / 30)
    start = {4: s + 3 * k - k, 7: s if s % 2 == 0 else s + 6, 9: [0, 9, 6, 3][s % 4], 10: s if s % 2 == 0 else s + 8, 20: [0, 8, 4][s % 3]}[n]
    return (start + k) % 12


class Chart:
    """A chart re-derived from its raw signs, to check what the page says against it."""
    def __init__(self, c):
        self.lagna, self.signs, self.sid, self.lon = c["ctx"]["lagna"], c["ctx"]["signs"], c["sid"], c["lagnaLon"]
        self.house = {p: (s - self.lagna) % 12 + 1 for p, s in self.signs.items()}
        self.lord = {h: OWNER[(self.lagna + h - 1) % 12] for h in range(1, 13)}

    def rules(self, p):
        return {h for h, q in self.lord.items() if q == p}

    def sees(self, p, sign):
        return p not in ("Rahu", "Ketu") and (sign - self.signs[p]) % 12 + 1 in SEEN.get(p, (7,))

    def together(self, a, b):
        return self.signs[a] == self.signs[b]

    def sambandha(self, a, b):
        x, y = self.signs[a], self.signs[b]
        return a != b and (x == y or (x in OWN[b] and y in OWN[a]) or (self.sees(a, y) and self.sees(b, x)))

    def strong(self, p):
        return self.signs[p] in OWN[p] | {EXALTED[p]}


def ctx(lagna, **signs):
    return br.context(lagna, signs)


class NewYogaRules(unittest.TestCase):
    """Aries Lagna: Venus rules the 2nd and 7th, Saturn the 10th and 11th, the Sun the 5th, Jupiter the 9th, Mars the 1st."""
    FAR = dict(Sun=0, Moon=1, Mars=2, Mercury=3, Jupiter=4, Venus=5, Saturn=6)

    def test_dhana_by_conjunction(self):
        got = rd.dhana(RULES, ctx(0, **{**self.FAR, "Venus": 4}))
        self.assertIn({"a": "Jupiter", "b": "Venus", "a_rules": [9], "b_rules": [2], "how": ["conjunction"]}, got)

    def test_dhana_needs_a_lord_of_the_second_or_eleventh(self):
        got = rd.dhana(RULES, ctx(0, Sun=0, Jupiter=0, Mars=0, Venus=1, Saturn=3))
        self.assertFalse([d for d in got if {d["a"], d["b"]} <= {"Sun", "Jupiter", "Mars"}])

    def test_a_one_way_aspect_is_not_enough(self):
        # Saturn in Aries aspects Venus in Gemini (3rd); Venus does not aspect back
        self.assertFalse([d for d in rd.dhana(RULES, ctx(0, Saturn=0, Venus=2)) if d["b"] == "Saturn"])

    def test_kinds_of_parivartana(self):
        kind = lambda **s: [(p["houses"], p["kind"]) for p in rd.parivartana(RULES, ctx(0, **s))]
        self.assertEqual(kind(Sun=8, Jupiter=4), [([5, 9], "Mahā")])
        self.assertEqual(kind(Mercury=4, Sun=2), [([3, 5], "Khala")])
        self.assertEqual(kind(Mercury=4, Sun=5), [([5, 6], "Dainya")])
        self.assertEqual(kind(Sun=0, Mars=0), [])


# rrTestInput: the engine's input for an invented birth moment, without the form
MANY = """
const N = 200;
return await page.evaluate(N => {
  const rrSaid = r => [...r.summary.flatMap(p => p.s), ...r.overview.mods, ...r.overview.care, ...(r.overview.now ? [r.overview.now] : []), ...r.closing,
    ...r.areas.flatMap(a => [...a.summary, ...a.strengths, ...a.modifiers, ...a.judge.map(j => ({t: j.name, basis: j.basis})), ...(a.facets ? [...a.facets.web, ...a.facets.rows.flatMap(x => x.s)] : []) ].map(s => ({...s, area: a.key}))),
    ...(r.dasha ? [...r.dasha.maha.summary, ...r.dasha.bhukti.summary, r.dasha.pair, ...r.dasha.rows.map(x => ({t: x.themes, basis: x.basis}))] : [])].map(s => ({t: s.t, basis: s.basis, area: s.area || ''}));
  let seed = 11; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  const out = [];
  for (let i = 0; i < N; i++) {
    const JD = 2433282.5 + rnd() * 24000, lat = rnd() * 60 - 20, lon = rnd() * 160 - 60, sid = computeChart(JD, 'lahiri').sidereal;
    const input = rrInput({sid, lagnaLon: i ? computeLagna(JD, lat, lon, 'lahiri') : 120.1, JD, dob: '1990-01-01', tob: '0:0', ay: 'lahiri', retro: retrogradeSet(JD, 'lahiri'), day_birth: null}, new Date('2026-12-26T06:00:00Z'));
    const r = rrReport(input), t = xs => xs.map(s => s.t), d = r.dasha;
    out.push({ctx: input.ctx, dhana: rrDhana(input.ctx), exchange: rrParivartana(input.ctx), summary: t(r.summary.flatMap(p => p.s)), titles: r.summary.map(p => p.title),
      visible: [...t(r.summary.flatMap(p => p.s)), ...r.overview.themes.map(x => x.text), ...r.areas.flatMap(a => t([...a.summary, ...a.strengths, ...a.modifiers])),
                ...t([...r.overview.mods, ...r.overview.care]), ...r.areas.flatMap(a => a.facets ? t([...a.facets.web, ...a.facets.rows.flatMap(x => x.s)]) : []),
                ...(d ? t([...d.maha.summary, ...d.bhukti.summary, d.pair]) : []), ...t(r.closing)],
      said: rrSaid(r), sid: input.sid, lagnaLon: input.lagnaLon, overview: {themes: r.overview.themes.map(x => [x.key, x.level]), mods: t(r.overview.mods), care: t(r.overview.care), now: !!r.overview.now},
      money: r.areas[1].facets.rows.map(x => ({key: x.key, level: x.level, tier: x.tier, pro: x.pro.length, con: x.con.length})), work: r.areas[2].facets.rows.map(x => [x.key, x.pro.length]), rows: d && d.rows.map(x => ({maha: x.maha, bhukti: x.bhukti, start: x.start, end: x.end, now: x.now, promise: x.promise, up: x.up, down: x.down})),
      whys: r.areas.flatMap(a => [...a.summary, ...a.strengths, ...a.modifiers].map(s => s.why)).concat(r.summary.flatMap(p => p.s.map(s => s.why))),
      planets: r.planets, themes: r.themes, areas: r.areas.map(a => ({key: a.key, level: a.level, total: a.total, judge: a.judge.map(j => j.word), varga: a.varga && a.varga.n, note: a.note, houses: a.evidence.houses})),
      yogas: r.yogas.map(y => ({key: y.key, formed: y.formed, level: y.level, planets: y.planets || [], checks: y.checks, tests: y.tests, whyNot: y.whyNot || '', how: y.how})), engine: Object.fromEntries(s23Yogas(input.ctx).map(y => [y.key, y.formed])),
      html: rrBuildHtml(r, [['Name', '<b>x</b>']]), lagnaDeg: rashiOf(input.lagnaLon).deg, now: d && [d.maha.planet, d.bhukti.planet], next: d && d.next.map(n => [n.start, n.end])});
  }
  return out;
}, N);
"""


@needs_browser
class ManyCharts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.charts = run_page(MANY)

    def test_the_new_rules_are_the_same_in_python(self):
        seen = {"dhana": 0, "exchange": 0}
        for c in self.charts:
            self.assertEqual(rd.dhana(RULES, c["ctx"]), c["dhana"])
            self.assertEqual(rd.parivartana(RULES, c["ctx"]), c["exchange"])
            seen["dhana"] += bool(c["dhana"])
            seen["exchange"] += bool(c["exchange"])
        self.assertTrue(all(0 < n < len(self.charts) for n in seen.values()), seen)

    def test_the_summary_is_500_to_800_words(self):
        n = [len(" ".join(c["summary"]).split()) for c in self.charts]
        self.assertGreaterEqual(min(n), 500)
        self.assertLessEqual(max(n), 800)

    def test_every_chart_gets_its_own_summary(self):
        self.assertEqual(len({" ".join(c["summary"]) for c in self.charts}), len(self.charts))
        leads = [c["themes"][0]["key"] for c in self.charts if c["themes"]]
        self.assertGreaterEqual(len(set(leads)), 10)                      # no theme that everybody gets
        self.assertLess(max(leads.count(k) for k in set(leads)), len(leads) / 3)

    def test_nothing_is_said_twice(self):
        for c in self.charts:
            dup = {s for s in c["visible"] if c["visible"].count(s) > 1}
            self.assertFalse(dup)

    def test_no_broken_text_and_input_is_escaped(self):
        for c in self.charts:
            self.assertIsNone(re.search(r"undefined|NaN|\[object|\bnull\b", c["html"]))
            self.assertNotIn("<b>x</b>", c["html"])
            for s in c["visible"]:
                self.assertRegex(s, r"^[A-ZĀĪŪŚṢ].*[.]$")

    def test_no_kp_no_frightening_or_guaranteed_claims(self):
        bad = re.compile(r"\b(KP|sub.?lords?|cuspal|death|die|dies|fatal|cancer|disease|divorce|infertil\w*|miscarriage|bankrupt\w*|guaranteed|certainly|definitely|percent)\b|%", re.I)
        for c in self.charts:
            for s in c["visible"]:
                self.assertIsNone(bad.search(s), s)

    def test_houses_signs_and_dignities_in_the_evidence_are_the_chart_s(self):
        for c in self.charts:
            lg, sg = c["ctx"]["lagna"], c["ctx"]["signs"]
            for p, x in c["planets"].items():
                self.assertEqual((x["sign"], x["house"]), (sg[p], (sg[p] - lg) % 12 + 1))
            for m in re.finditer(r"(?:The )?(\w+) in (\w+) \(\w+\)(, exalted|, debilitated)?[^,]*, in the (\d+)", " ".join(c["whys"])):
                p = m[1]
                self.assertEqual((SIGNS[sg[p]], str((sg[p] - lg) % 12 + 1)), (m[2], m[4]), m[0])
                if m[3]:
                    self.assertEqual(c["planets"][p]["flag"], m[3][2:])

    def test_every_statement_names_its_basis_and_the_basis_is_true(self):
        # each calculated fact is worked out again here from the raw signs and longitudes
        kinds = {}
        for c in self.charts:
            ch, formed = Chart(c), {y["key"]: y["formed"] for y in c["yogas"]} | {k: v for k, v in c["engine"].items()}
            for s in c["said"]:
                self.assertTrue(s["basis"], s["t"])
                for f in s["basis"]:
                    kinds[f["k"]] = kinds.get(f["k"], 0) + 1
                    p, k = f.get("p"), f["k"]
                    ok = {"in": lambda: ch.house[p] == f["h"], "rules": lambda: f["h"] in ch.rules(p), "with": lambda: p != f["q"] and ch.together(p, f["q"]),
                          "asp": lambda: ch.sees(p, (ch.lagna + f["h"] - 1) % 12) and (f["h"] - ch.house[p]) % 12 + 1 == f["n"],
                          "dig": lambda: ch.strong(p) or c["planets"][p]["flag"] in ("friend", "neutral", "enemy", "debilitated") or c["planets"][p]["top"], "grade": lambda: p in c["planets"],
                          "from": lambda: (ch.signs[p] - ch.signs[f["q"]]) % 12 + 1 == f["n"], "sign": lambda: f["sign"] == (ch.lagna + f["h"] - 1) % 12,
                          "link": lambda: self.linked(ch, f["a"], f["b"]), "yoga": lambda: formed[f["key"]],
                          "varga": lambda: f["sign"] == varga_sign(f["n"], ch.sid[p]) and f["h"] == (f["sign"] - varga_sign(f["n"], ch.lon)) % 12 + 1, "none": lambda: bool(f["t"])}[k]()
                    self.assertTrue(ok, (s["t"], f))
        self.assertGreaterEqual(len(kinds), 11, kinds)

    @staticmethod
    def linked(ch, a, b):
        x, y = ch.lord[a], ch.lord[b]
        return x == y or ch.house[x] == b or ch.house[y] == a or ch.sambandha(x, y)

    def test_dignities_are_the_standard_ones(self):
        for c in self.charts:
            for p, x in c["planets"].items():
                if p in EXALTED:
                    self.assertEqual(x["top"], x["sign"] in OWN[p] | {EXALTED[p]}, p)
                    self.assertEqual(x["flag"] == "debilitated", x["sign"] == (EXALTED[p] + 6) % 12, p)

    def test_no_statement_rests_on_a_node_s_aspect(self):
        for c in self.charts:
            self.assertFalse([s["t"] for s in c["said"] for f in s["basis"] if f["k"] == "node" or (f["k"] == "asp" and f["p"] in ("Rahu", "Ketu"))])
            for x in c["planets"].values():
                self.assertFalse([t for t in x["up"] + x["down"] if t in ("aspected by Rahu", "aspected by Ketu")])

    def test_each_divisional_chart_is_used_only_for_its_own_subject(self):
        want = {"self": 9, "wealth": None, "career": 10, "business": None, "property": 4, "marriage": 9, "children": 7, "spirit": 20, "abroad": None, "health": None}
        for c in self.charts:
            self.assertEqual({a["key"]: a["varga"] for a in c["areas"]}, want)
            for s in c["said"]:
                if s["area"] in want and s["area"] != "wealth":            # money also reads the D4 for assets
                    self.assertLessEqual({f["n"] for f in s["basis"] if f["k"] == "varga"}, {10 if s["area"] == "business" else want[s["area"]]} - {None})   # the form of a business follows the professions

    def test_grades_are_weighed(self):
        for c in self.charts:
            for x in c["planets"].values():
                want = "well" if x["score"] >= 3 else "strained" if x["score"] <= -2 else "mixed"
                if x["eclipsed"]:
                    want = "strained"
                elif x["flag"] == "debilitated" and want == "well" or x["top"] and want == "strained":
                    want = "mixed"
                self.assertEqual(x["grade"], want, x["planet"])

    def test_the_seven_named_yogas_from_their_written_rules(self):
        seen = {}
        for c in self.charts:
            ch = Chart(c)
            H, lord = ch.house, ch.lord
            kendra, trikona = {lord[h] for h in KENDRA}, {lord[h] for h in TRIKONA}
            rich = [lord[h] for h in (1, 2, 5, 9, 11)]
            want = {
                "raja": any(ch.sambandha(a, b) for a in kendra for b in trikona),
                "dhana": any(ch.sambandha(a, b) for a in rich for b in rich if ch.rules(a) & {2, 11} or ch.rules(b) & {2, 11}),
                "budha_aditya": ch.together("Sun", "Mercury"),
                "gaja_kesari": (ch.signs["Jupiter"] - ch.signs["Moon"]) % 3 == 0,
                "saraswati": all(H[p] in KENDRA | TRIKONA | {2} for p in ("Mercury", "Jupiter", "Venus")) and (all(H[p] != 2 for p in ("Mercury", "Jupiter", "Venus")) or ch.strong("Jupiter") or c["planets"]["Jupiter"]["flag"] == "friend"),
                "lakshmi": ch.strong(lord[9]) and H[lord[9]] in KENDRA | TRIKONA and c["planets"][lord[1]]["words"]["session29"] == "strong"}
            got = {y["key"]: y for y in c["yogas"]}
            for k, v in want.items():
                self.assertEqual(got[k]["formed"], v, (k, c["ctx"], got[k]["how"], got[k]["whyNot"]))
                seen[k] = seen.get(k, 0) + v
            if any(H[lord[h]] in DUSTHANA - {h} for h in DUSTHANA):         # each lord in another of the three houses
                self.assertTrue(got["viparita_raja"]["formed"])
            elif got["viparita_raja"]["formed"]:                           # otherwise only through a tie between two of them
                three = [lord[h] for h in DUSTHANA]
                self.assertTrue(any(a != b and (ch.sambandha(a, b) or ch.sees(a, ch.signs[b])) for a in three for b in three) or any(H[lord[h]] in DUSTHANA for h in DUSTHANA))
        self.assertTrue(all(seen.values()), seen)

    def test_one_good_condition_never_makes_a_yoga_strong(self):
        for c in self.charts:
            for y in c["yogas"]:
                if not y["formed"]:
                    self.assertIsNone(y["level"])
                    self.assertFalse(all(k["ok"] for k in y["checks"]), y["key"])
                    continue
                fails = [t for t in y["tests"] if not t["ok"]]
                self.assertGreaterEqual(len(y["tests"]), 4)
                if y["level"] == "strong":
                    self.assertFalse(fails, y["key"])
                if any(t["serious"] for t in fails) or len(fails) > 3:
                    self.assertEqual(y["level"], "mixed", y["key"])

    def test_yogas_are_the_engine_s_and_the_missing_ones_say_why(self):
        for c in self.charts:
            self.assertEqual(len(c["yogas"]), 10)
            for y in c["yogas"]:
                want = {"dhana": bool(c["dhana"]), "parivartana": bool(c["exchange"])}.get(y["key"], c["engine"].get(y["key"]))
                self.assertEqual(y["formed"], want, y["key"])
                self.assertTrue(y["how"] if y["formed"] else y["whyNot"], y["key"])

    def test_support_levels_follow_the_pillars(self):
        seen = set()
        for c in self.charts:
            for t in c["themes"]:
                self.assertGreaterEqual(len(t["for"]), 2)
                self.assertEqual(len(set(t["for"])), len(t["for"]))
                if t["level"] == "strong":
                    self.assertGreaterEqual(t["support"] - t["strain"], 6)
            for a in c["areas"]:
                v = [{"supports": 1, "mixed": 0, "tests": -1}[w] for w in a["judge"]]
                total = 2 * v[0] + sum(v[1:])
                self.assertEqual(total, a["total"])
                seen.add(a["level"])
                if a["level"] == "strong":
                    self.assertTrue(v[0] == 1 and total >= 4 and v[1] >= 0 and v[2] >= 0)
                if a["level"] == "moderate":
                    self.assertGreaterEqual(total, 1)
        self.assertEqual(seen, {"strong", "moderate", "mixed", "verify"})

    def test_strong_is_rare_enough_to_mean_something(self):
        lv = [a["level"] for c in self.charts for a in c["areas"]]
        self.assertLess(lv.count("strong"), len(lv) * .12)
        n = sorted(sum(t["level"] == "strong" for t in c["themes"]) for c in self.charts)
        self.assertLessEqual(n[len(n) // 2], 3)

    def test_the_overview_has_the_agreed_counts(self):
        for c in self.charts:
            o = c["overview"]
            self.assertTrue(5 <= len(o["themes"]) <= 7 and 3 <= len(o["mods"]) <= 5 and 2 <= len(o["care"]) <= 3, o)
            self.assertEqual(o["now"], bool(c["now"]))

    def test_money_is_answered_question_by_question(self):
        keys = ["earning", "accumulation", "retention", "business", "knowledge", "streams", "assets", "timing"]
        for c in self.charts:
            self.assertEqual([m["key"] for m in c["money"]], keys)
            for m in c["money"]:
                if m.get("tier") == "hi":
                    self.assertTrue(m["pro"])
                if m.get("tier") == "lo":
                    self.assertTrue(m["con"])
        for k in keys[:-1]:                                                 # and nobody gets the same answers
            self.assertEqual({m["tier"] for c in self.charts for m in c["money"] if m["key"] == k}, {"hi", "mid", "lo"}, k)

    def test_professions_need_more_than_one_reason_and_differ(self):
        first = [c["work"][0][0] for c in self.charts]
        self.assertGreaterEqual(len(set(first)), 10)
        self.assertLess(max(first.count(k) for k in set(first)), len(first) * .3)
        for c in self.charts:
            for k, n in c["work"]:
                self.assertTrue(k in ("none", "timing") or n >= 2, k)

    def test_the_dasha_table_is_the_present_and_five_to_come(self):
        for c in self.charts:
            if not c["rows"]:
                continue
            r = c["rows"]
            self.assertEqual([x["now"] for x in r], [True] + [False] * (len(r) - 1))
            self.assertLessEqual(len(r), 6)
            self.assertEqual([x["start"] for x in r], sorted(x["start"] for x in r))
            self.assertEqual([r[0]["maha"], r[0]["bhukti"]], c["now"])
            for x in r:
                self.assertRegex(x["promise"], "^(Strong|Conditional|Under strain): ")
                self.assertTrue(x["up"] and x["down"])
        self.assertGreater(sum(len(c["rows"] or []) == 6 for c in self.charts), len(self.charts) * .8)

    def test_worn_phrases_are_gone(self):
        text = "\n".join("\n".join(c["visible"]) for c in self.charts)
        for bad in ("research, shared resources and deep change", "No part of life", "lend direct support", "Several separate factors", "What governs"):
            self.assertNotIn(bad, text)

    def test_a_lagna_at_the_very_edge_of_a_sign_is_not_read_with_confidence(self):
        for c in self.charts:
            if c["lagnaDeg"] < 0.25 or c["lagnaDeg"] > 29.75:
                self.assertEqual({a["level"] for a in c["areas"]}, {"verify"})
            if c["lagnaDeg"] < 1 or c["lagnaDeg"] > 29:
                self.assertIn("within 1° of a sign boundary", c["html"])

    def test_health_and_children_carry_their_notes(self):
        for c in self.charts:
            notes = {a["key"]: a["note"] for a in c["areas"]}
            self.assertIn("not a substitute for professional medical advice", notes["health"])
            self.assertIn("cannot tell whether or when", notes["children"])


PAGE = """
const go = async (dob, tob) => { await setBirth(dob, tob); await pickCity('Pune'); await generate(); };
await go('1994-08-17', '06:35');
const out = await page.evaluate(() => {
  const $ = s => [...document.querySelectorAll(s)], nav = $('#reportNav button');
  return {tab: nav.find(b => b.classList.contains('active')).textContent, first: nav[0].textContent, ids: $('.rr-block').map(b => b.id.slice(3)), heads: $('.rr-block h3').map(h => h.textContent),
    buttons: $('.rr-toggle').length, open: $('.rr-evidence:not([hidden])').length, levels: [...new Set($('.rr-level').map(x => x.textContent))], birth: document.getElementById('rr-birth').textContent,
    tabs: $('.rr-tab').map(b => b.textContent), nav: nav.map(b => b.textContent), labels: $('.rr-toggle').every(b => document.getElementById(b.getAttribute('aria-controls')))};
});
const state = () => page.evaluate(() => ({open: document.querySelectorAll('.rr-evidence:not([hidden])').length, expanded: document.querySelectorAll('.rr-toggle[aria-expanded=true]').length}));
await page.focus('#rr-wealth .rr-toggle'); await page.keyboard.press('Enter');
out.enter = await state(); out.wealth = await page.textContent('#rr-ev-wealth'); out.label = await page.textContent('#rr-wealth .rr-toggle');
await page.keyboard.press('Space'); out.space = await state();
await page.click('[data-rr=open]'); out.all = await state();
const print = id => page.evaluate(id => {
  const all = () => document.querySelectorAll('#rr-body .rr-evidence:not([hidden])').length, r = {before: all()};
  window.print = () => { window.dispatchEvent(new Event('beforeprint')); r.during = all(); r.concise = document.body.classList.contains('rr-print-concise'); window.dispatchEvent(new Event('afterprint')); };
  document.querySelector(id).click(); r.after = all(); r.left = document.body.classList.contains('rr-print-concise'); return r;
}, id);
out.table = await page.evaluate(() => ({rows: document.querySelectorAll('.rr-timeline tbody tr').length, now: document.querySelectorAll('.rr-timeline .rr-now').length}));
out.concise = await print('#btn-print'); await page.click('[data-rr=shut]'); out.full = await print('#btn-print-full'); out.full2 = await print('[data-rr=pdf-full]'); out.concise2 = await print('[data-rr=pdf]');
await page.evaluate(() => document.body.classList.add('rr-print-concise')); await page.emulateMedia({media: 'print'});
out.printed = await page.evaluate(() => [...document.querySelectorAll('#report details.section')].filter(d => getComputedStyle(d).display !== 'none').map(d => d.querySelector('.section-title').textContent));
await page.emulateMedia({media: 'screen'}); await page.evaluate(() => document.body.classList.remove('rr-print-concise')); await page.click('[data-rr=open]');
out.lahiriNote = /ayanāṁśa chosen in the form/.test(await page.textContent('#rr-body'));
await page.setViewportSize({width: 375, height: 812});
out.phone = await page.evaluate(() => ({wide: document.documentElement.scrollWidth, small: [...document.querySelectorAll('#rr-body button')].filter(b => b.getBoundingClientRect().height < 40).length}));
await page.click('[data-rr=shut]'); out.none = await state();
await page.click('.rr-toc a[href="#rr-health"]'); out.focus = await page.evaluate(() => document.activeElement.id);
await page.click('.rr-tab[data-tab="Transit"]'); out.moved = await page.evaluate(() => [document.querySelector('#reportNav .active').textContent, getComputedStyle(document.getElementById('rr-body').closest('details')).display]);
await page.setViewportSize({width: 1280, height: 900});
await page.selectOption('#f-ayanamsa', 'kp'); await go('1994-08-17', '06:35'); out.kp = await page.textContent('#rr-body'); await page.selectOption('#f-ayanamsa', 'lahiri');
await go('1890-03-04', '10:00');
out.old = await page.evaluate(() => ({dasha: document.getElementById('rr-dasha').textContent, next: !!document.getElementById('rr-next'), broken: /undefined|NaN/.test(document.getElementById('rr-body').textContent)}));
await go('2020-03-04', '10:00');
out.young = await page.textContent('#rr-birth');
return out;
"""


@needs_browser
class OnThePage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = run_page(PAGE, clock="2026-12-26T06:00:00Z")

    def test_the_reading_comes_first_and_in_the_agreed_order(self):
        self.assertEqual((self.r["tab"], self.r["first"]), ("Your Reading", "Your Reading"))
        self.assertEqual(self.r["ids"], ["birth", "summary", "themes", "self", "wealth", "career", "business", "property", "marriage", "children",
                                         "spirit", "abroad", "health", "dasha", "yogas", "closing"])
        self.assertIn("17-Aug-1994", self.r["birth"])
        self.assertIn("Lahiri", self.r["birth"])

    def test_the_support_is_worded_and_never_a_number(self):
        self.assertLessEqual(set(self.r["levels"]), LEVELS)

    def test_the_analysis_is_closed_until_asked_for(self):
        self.assertEqual(self.r["open"], 0)
        self.assertGreaterEqual(self.r["buttons"], 14)
        self.assertTrue(self.r["labels"])

    def test_one_button_by_keyboard(self):
        self.assertEqual(self.r["enter"], {"open": 1, "expanded": 1})
        self.assertEqual(self.r["label"], "Hide astrological analysis")
        self.assertEqual(self.r["space"], {"open": 0, "expanded": 0})

    def test_the_evidence_has_every_part(self):
        for part in ("Why the reading says this", "Houses, their lords", "placement, dignity", "Conjunctions, aspects", "Supporting yogas",
                     "Modifying and contradictory", "How the support was judged", "Each answer and what it rests on", "is not used as confirmation", "Daśā periods"):
            self.assertIn(part, self.r["wealth"])

    def test_expand_and_collapse_all(self):
        n = self.r["buttons"]
        self.assertEqual(self.r["all"], {"open": n, "expanded": n})
        self.assertEqual(self.r["none"], {"open": 0, "expanded": 0})

    def test_a_phone_fits_and_has_room_to_tap(self):
        self.assertEqual(self.r["phone"], {"wide": 375, "small": 0})

    def test_links_reach_their_section_and_tab(self):
        self.assertEqual(self.r["focus"], "rr-h-health")
        self.assertLessEqual(set(self.r["tabs"]), set(self.r["nav"]))
        self.assertEqual(self.r["moved"], ["Transit", "none"])

    def test_the_dasha_table(self):
        self.assertEqual(self.r["table"], {"rows": 6, "now": 1})

    def test_the_two_reports(self):
        n = self.r["buttons"]
        self.assertEqual(self.r["concise"], {"before": n, "during": 0, "concise": True, "after": n, "left": False})
        self.assertEqual(self.r["concise2"], {"before": 0, "during": 0, "concise": True, "after": 0, "left": False})
        for k in ("full", "full2"):
            self.assertEqual(self.r[k], {"before": 0, "during": n, "concise": False, "after": 0, "left": False})
        self.assertEqual(self.r["printed"], ["Your Reading"])

    def test_another_ayanamsa_is_pointed_out(self):
        self.assertFalse(self.r["lahiriNote"])
        self.assertRegex(self.r["kp"], r"not Lahiri\. Compared with Lahiri, .*(changes sign|another sign).*daśā.*no KP rule is used in this reading")

    def test_outside_the_dasha_span_and_a_child(self):
        self.assertIn("No daśā is running today", self.r["old"]["dasha"])
        self.assertFalse(self.r["old"]["next"] or self.r["old"]["broken"])
        self.assertIn("young person's chart", self.r["young"])


if __name__ == "__main__":
    unittest.main()
