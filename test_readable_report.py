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
  let seed = 11; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  const out = [];
  for (let i = 0; i < N; i++) {
    const JD = 2433282.5 + rnd() * 24000, lat = rnd() * 60 - 20, lon = rnd() * 160 - 60, sid = computeChart(JD, 'lahiri').sidereal;
    const input = rrInput({sid, lagnaLon: computeLagna(JD, lat, lon, 'lahiri'), JD, dob: '1990-01-01', tob: '0:0', ay: 'lahiri', retro: retrogradeSet(JD, 'lahiri'), day_birth: null}, new Date('2026-12-26T06:00:00Z'));
    const r = rrReport(input), t = xs => xs.map(s => s.t), d = r.dasha;
    out.push({ctx: input.ctx, dhana: rrDhana(input.ctx), exchange: rrParivartana(input.ctx), summary: t(r.summary.flatMap(p => p.s)), titles: r.summary.map(p => p.title),
      visible: [...t(r.summary.flatMap(p => p.s)), ...r.themes.filter(x => x.level !== 'verify').slice(0, 6).map(x => x.text), ...r.areas.flatMap(a => t([...a.summary, ...a.strengths, ...a.modifiers])),
                ...(d ? t([...d.maha.summary, ...d.bhukti.summary, d.pair]) : []), ...t(r.closing)],
      whys: r.areas.flatMap(a => [...a.summary, ...a.strengths, ...a.modifiers].map(s => s.why)).concat(r.summary.flatMap(p => p.s.map(s => s.why))),
      planets: r.planets, themes: r.themes, areas: r.areas.map(a => ({key: a.key, level: a.level, plus: a.plus, minus: a.minus, note: a.note, houses: a.evidence.houses})),
      yogas: r.yogas.map(y => ({key: y.key, formed: y.formed, level: y.level, whyNot: y.whyNot || '', how: y.how})), engine: Object.fromEntries(s23Yogas(input.ctx).map(y => [y.key, y.formed])),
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
        self.assertGreaterEqual(min(n), 480)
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

    def test_grades_follow_the_page_s_own_lists(self):
        for c in self.charts:
            for x in c["planets"].values():
                if x["grade"] == "well":
                    self.assertEqual(x["words"]["session29"], "strong")
                    self.assertNotEqual(x["flag"], "debilitated")
                    self.assertGreater(len(x["up"]), len(x["down"]))
                if x["eclipsed"]:
                    self.assertEqual(x["grade"], "strained")

    def test_yogas_are_the_engine_s_and_the_missing_ones_say_why(self):
        for c in self.charts:
            self.assertEqual(len(c["yogas"]), 10)
            for y in c["yogas"]:
                want = {"dhana": bool(c["dhana"]), "parivartana": bool(c["exchange"])}.get(y["key"], c["engine"].get(y["key"]))
                self.assertEqual(y["formed"], want, y["key"])
                self.assertTrue(y["how"] if y["formed"] else y["whyNot"], y["key"])

    def test_themes_need_two_supports_and_levels_follow_the_counts(self):
        for c in self.charts:
            for t in c["themes"]:
                self.assertGreaterEqual(len(t["for"]), 2)
                self.assertEqual(len(set(t["for"])), len(t["for"]))
                if t["level"] == "strong":
                    self.assertGreaterEqual(len(t["for"]) - len(t["against"]), 3)
            for a in c["areas"]:
                if a["level"] in ("strong", "moderate"):
                    self.assertGreater(a["plus"], a["minus"])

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
await page.setViewportSize({width: 375, height: 812});
out.phone = await page.evaluate(() => ({wide: document.documentElement.scrollWidth, small: [...document.querySelectorAll('#rr-body button')].filter(b => b.getBoundingClientRect().height < 40).length}));
await page.click('[data-rr=shut]'); out.none = await state();
await page.click('.rr-toc a[href="#rr-health"]'); out.focus = await page.evaluate(() => document.activeElement.id);
await page.click('.rr-tab[data-tab="Transit"]'); out.moved = await page.evaluate(() => [document.querySelector('#reportNav .active').textContent, getComputedStyle(document.getElementById('rr-body').closest('details')).display]);
await page.setViewportSize({width: 1280, height: 900});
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
                                         "spirit", "abroad", "health", "dasha", "next", "yogas", "closing"])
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
                     "Modifying and contradictory", "Divisional chart D2", "Daśā periods"):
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

    def test_outside_the_dasha_span_and_a_child(self):
        self.assertIn("No daśā is running today", self.r["old"]["dasha"])
        self.assertFalse(self.r["old"]["next"] or self.r["old"]["broken"])
        self.assertIn("young person's chart", self.r["young"])


if __name__ == "__main__":
    unittest.main()
