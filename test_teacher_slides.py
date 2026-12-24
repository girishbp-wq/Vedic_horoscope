"""The teacher's texts from Sessions 23 (2024 deck) to 27 (python3 -m unittest -v test_teacher_slides)."""
import json
import pathlib
import re
import unittest

import apply_teacher_slides
import bhava_rules as br
import session23_teacher_slides as ts

ROOT = pathlib.Path(__file__).resolve().parent

PLANETS8 = ["Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
DECK = r"(S23-2024|S23|S24|S25|S26|S27)"
SRC = re.compile(rf"^{DECK} pp?\.\d+(-\d+)?(; {DECK} pp?\.\d+(-\d+)?)*$")


class TeacherSlides(unittest.TestCase):
    def test_96_cells_with_page_sources(self):
        self.assertEqual(sorted(ts.GRAHA_IN_BHAVA), sorted((p, h) for p in PLANETS8 for h in range(1, 13)))
        for k, (src, text) in ts.GRAHA_IN_BHAVA.items():
            self.assertRegex(src, SRC, k)
            self.assertTrue(text.strip(), k)

    def test_decks_per_planet(self):
        deck = {"Moon": "S23-2024", "Mars": "S23-2024", "Mercury": "S23-2024", "Jupiter": "S24", "Venus": "S24",
                "Saturn": "S25", "Rahu": "S25", "Ketu": "S25"}
        for (p, h), (src, _) in ts.GRAHA_IN_BHAVA.items():
            self.assertTrue(src.startswith(deck[p] + " "), (p, h, src))

    def test_no_editorial_marks_left(self):
        for text in self._all_texts():
            self.assertNotIn("[", text, text[:80])
            self.assertNotIn(" ,", text, text[:80])
            self.assertNotIn(" .", text, text[:80])

    def test_bhava_nature_rows(self):
        general = [r for r in ts.BHAVA_NATURE if r[0] is None]
        self.assertEqual(sorted(r[1] for r in general), ["benefic", "malefic"])
        self.assertEqual({r[0] for r in ts.BHAVA_NATURE if r[0]}, set(range(1, 13)))
        self.assertEqual(sorted((r[0], r[2]) for r in ts.BHAVA_NATURE if r[2]),
                         [(3, "Saturn"), (4, "Ketu"), (7, "Mars"), (10, "Saturn")])
        for r in ts.BHAVA_NATURE:
            self.assertIn(r[1], ("benefic", "malefic", "any"))
            self.assertRegex(r[4], SRC)
            self.assertNotRegex(r[3], r"^(Jupiter|Mars|Venus|Mercury|Moon) a (benefic|malefic)")   # R11 generalised

    def test_lord_in_rows(self):
        keys = [(r[0], r[1], r[2], r[3]) for r in ts.LORD_IN]
        self.assertEqual(len(keys), len(set(keys)))
        self.assertEqual({(a, b) for a, b, c, x in keys if a == 1 and c == "" and not x}, {(1, h) for h in range(1, 13)})
        self.assertIn((1, 6, "strong", False), keys)
        self.assertIn((1, 6, "weak", False), keys)
        self.assertIn((1, 8, "strong", False), keys)
        self.assertIn((4, 11, "", True), keys)
        for k in ((3, 3), (7, 10), (10, 7)):
            self.assertIn(k + ("", False), keys)
        for r in ts.LORD_IN:
            self.assertRegex(r[5], SRC)

    def test_life_areas(self):
        self.assertEqual([r[0] for r in ts.LIFE_AREAS], list(range(1, 17)))
        by = {r[0]: r for r in ts.LIFE_AREAS}
        self.assertEqual(by[11][3:5], (("Venus",), "Mars"))
        self.assertEqual(by[15][2:4], ((9, 12), ("Rahu",)))
        self.assertEqual(by[16][2:6], ((5, 7), ("Mercury", "Ketu"), "", "PAC"))
        self.assertEqual(by[8][1:4], ("Mother", (4,), ("Moon",)))

    def test_conditions_unique_and_known(self):
        import build_session23 as b23
        keys = [(k, p, h) for k, p, h, _, _ in ts.CONDITIONS]
        self.assertEqual(len(keys), len(set(keys)))
        self.assertTrue({k for k, *_ in ts.CONDITIONS} <= set(b23.CONDITION_KEYS) | {"twelfth_house"})
        # S24 says where a man meets his wife for Venus in these houses only (pp.19-36)
        self.assertEqual(sorted(h for k, p, h, *_ in ts.CONDITIONS if k == "venus_meets_wife"), [3, 4, 5, 6, 8, 9, 10, 11, 12])
        for r in ts.CONDITIONS:
            self.assertRegex(r[4], SRC)

    def test_aspect_meanings(self):
        jup = [(r[2], r[1]) for r in ts.ASPECT_MEANING if r[0] == "Jupiter" and r[2]]
        self.assertEqual(sorted(jup), sorted((h, a) for h in range(1, 13) for a in (5, 7, 9)))
        self.assertIn(("any", None, None), [r[:3] for r in ts.ASPECT_MEANING])

    def test_remedies(self):
        topics = [r[0] for r in ts.REMEDIES]
        self.assertEqual(topics.count("Moon"), 8)
        self.assertEqual(topics.count("Tip"), 3)
        self.assertIn("Mercury", topics)
        self.assertIn("Saturn", topics)

    def _all_texts(self):
        yield from (t for _, t in ts.GRAHA_IN_BHAVA.values())
        for rows, i in ((ts.BHAVA_NATURE, 3), (ts.LORD_IN, 4), (ts.GRAHA_RASHI, 2), (ts.ASPECT_MEANING, 3),
                        (ts.CONDITIONS, 3), (ts.REMEDIES, 1)):
            yield from (r[i] for r in rows)


if __name__ == "__main__":
    unittest.main()


class ExampleAndConditionText(unittest.TestCase):
    """Review fixes: worked-example sentences are labelled; a conditional sentence is not also in its own card's text."""

    def test_s27_example_rows_are_labelled(self):
        for a, b, c, x, text, src in ts.LORD_IN:
            if src.startswith("S27") or "; S27" in src:
                self.assertIn("In her example chart (S27)", text, (a, b, c, x))
        for key, p, h, text, src in ts.CONDITIONS:
            if src.startswith("S27"):
                self.assertIn("In her example chart (S27)", text, key)

    def test_condition_sentence_not_repeated_in_the_same_card(self):
        for key, p, h, text, src in ts.CONDITIONS:
            for (planet, house), (_, cell) in ts.GRAHA_IN_BHAVA.items():
                if (p is None or p == planet) and (h is None or h == house):
                    self.assertNotIn(text, cell, (key, planet, house))


class S28_29Texts(unittest.TestCase):
    """Sessions 28-29 (Round 1): her Chart 3 texts, the degree stages and the S29 tip."""

    LORD_KEYS = [(2, 9, "", False), (3, 9, "", False), (4, 7, "", False), (5, 8, "", False), (6, 6, "", False),
                 (7, 4, "weak", False), (8, 12, "", True), (8, 12, "weak", False), (9, 5, "", False),
                 (10, 4, "weak", False), (11, 6, "", False)]
    SRC = re.compile(r"^(S28|S29) pp?\.\d+(-\d+)?$")
    LABEL = "In her example chart (S28): "
    SPECS = (["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu", "benefic", "malefic"]
             + [f"{n}{'st' if n == 1 else 'nd' if n == 2 else 'rd' if n == 3 else 'th'} lord" for n in range(1, 13)])

    @classmethod
    def setUpClass(cls):
        import session28_29_teacher_texts as t
        cls.t = t

    def test_lord_in_keys(self):
        self.assertEqual(sorted((a, b, c, x) for a, b, c, x, _, _ in self.t.LORD_IN), sorted(self.LORD_KEYS))

    def test_example_label_and_sources(self):
        for row in self.t.LORD_IN:
            self.assertTrue(row[4].startswith(self.LABEL), row)
            self.assertRegex(row[5], self.SRC, row)
        for row in self.t.CHART_READINGS:
            self.assertTrue(row[5].startswith(self.LABEL), row)
            self.assertRegex(row[6], self.SRC, row)
        for row in self.t.DEGREE_STAGES + self.t.REMEDIES:
            self.assertRegex(row[-1], self.SRC, row)

    def test_chart_readings_vocabulary(self):
        keys = []
        for kind, planet, with_, house, cond, text, _ in self.t.CHART_READINGS:
            self.assertIn(kind, ("in", "aspects", "aspects lord", "aspects planet"))
            self.assertIn(planet, self.SPECS)
            self.assertIn(with_, self.SPECS + [""])
            if kind == "aspects planet":                  # Planet aspects the planet named in With
                self.assertIsNone(house)
                self.assertIn(with_, self.SPECS[:9])
            else:
                self.assertIn(house, range(1, 13))
            self.assertIn(cond, ("", "exalted", "debilitated"))
            self.assertTrue(text.strip())
            keys.append((kind, planet, with_, house, cond))
        self.assertEqual(len(keys), len(set(keys)))
        for required in [("aspects", "Jupiter", "", 1, ""), ("aspects", "benefic", "", 1, ""),
                         ("aspects", "malefic", "malefic", 2, ""), ("in", "Mercury", "Ketu", 4, "debilitated"),
                         ("in", "Rahu", "", 10, ""), ("aspects", "Saturn", "", 6, ""),
                         ("aspects lord", "Rahu", "", 11, ""), ("aspects lord", "8th lord", "", 11, "")]:
            self.assertIn(required, keys)

    def test_degree_bands_cover_0_to_30(self):
        bands = sorted((f, to) for f, to, stage, applies, *_ in self.t.DEGREE_STAGES
                       if applies == "any" and stage != "At 0 degree")
        self.assertEqual(bands[0][0], 0)
        self.assertEqual(bands[-1][1], 30)
        for (_, a), (b, _) in zip(bands, bands[1:]):
            self.assertEqual(a, b)
        malefic = sorted((f, to) for f, to, _, applies, *_ in self.t.DEGREE_STAGES if applies == "malefic")
        self.assertEqual(malefic, [(0, 1), (26, 30)])
        self.assertEqual(self.t.MALEFICS_FOR_DEGREES, ("Mars", "Saturn", "Rahu", "Ketu"))

    def test_no_editorial_marks_left(self):
        texts = ([r[4] for r in self.t.LORD_IN] + [r[5] for r in self.t.CHART_READINGS]
                 + [r[5] for r in self.t.DEGREE_STAGES] + [r[1] for r in self.t.REMEDIES])
        for text in texts:
            self.assertNotIn("[", text)
            self.assertNotIn(" ,", text)
            self.assertNotIn(" .", text)


class S25ClassTexts(unittest.TestCase):
    """The class of 29 Oct 2026: Mercury and Jupiter in the 12 bhāvas (recording points, points for a weak or a strong
    planet), her remedies by placement."""

    @classmethod
    def setUpClass(cls):
        import session25_class_texts as t
        cls.t = t

    def check_points(self, table):
        for key, points in table.items():
            self.assertTrue(1 <= len(points) <= 8, key)
            for x in points:
                self.assertEqual(x, x.strip(), key)
                self.assertTrue(x and x[0].isupper() and x.endswith((".", ")")), (key, x))
                self.assertNotIn("\n", x, key)

    def test_points_for_mercury_and_jupiter_in_every_house(self):
        self.assertEqual(sorted(self.t.GRAHA_IN_BHAVA_EXTRA),
                         sorted((p, h) for p in ("Mercury", "Jupiter") for h in range(1, 13)))
        self.check_points(self.t.GRAHA_IN_BHAVA_EXTRA)
        self.assertTrue(self.t.GRAHA_IN_BHAVA_EXTRA[("Mercury", 1)][0].startswith("Mercury is the prince"))
        self.assertTrue(self.t.GRAHA_IN_BHAVA_EXTRA[("Jupiter", 1)][0].startswith("Jupiter is the biggest planet"))

    def test_weak_and_strong_points(self):
        for table in (self.t.IF_WEAK, self.t.IF_STRONG):
            self.assertTrue(set(table) <= set(self.t.GRAHA_IN_BHAVA_EXTRA))
            self.check_points(table)
        self.assertIn("stammer", self.t.IF_WEAK[("Mercury", 2)][0])
        self.assertIn("court case", self.t.IF_STRONG[("Jupiter", 6)][0])

    def test_respect_lines_for_the_six_bhavas_she_named(self):
        has = {h for (p, h), pts in self.t.GRAHA_IN_BHAVA_EXTRA.items()
               if p == "Jupiter" and any(x.startswith("Jupiter's keyword is respect") for x in pts)}
        self.assertEqual(has, {2, 3, 5, 7, 9, 10})

    def test_remedy_rows(self):
        topics = [r[0] for r in self.t.REMEDIES]
        self.assertEqual((topics.count("Mercury"), topics.count("Jupiter"), topics.count("Kuja")), (12, 12, 1))
        self.assertEqual(len(topics), 25)
        self.assertEqual({r[3] for r in self.t.REMEDIES}, {"Class 29 Oct 2026"})
        for topic, text, houses, _ in self.t.REMEDIES:
            self.assertTrue(set(houses) <= set(range(1, 13)), text)
            self.assertEqual(houses, sorted(houses), text)
        by_house = {}
        for topic, _, houses, _ in self.t.REMEDIES:
            for h in houses:
                by_house.setdefault(topic, set()).add(h)
        self.assertEqual(by_house, {"Mercury": {2, 6, 8, 10, 11, 12}, "Jupiter": {8, 9, 10, 11, 12}})
        self.assertEqual([r[2] for r in self.t.REMEDIES if r[0] == "Kuja"], [[]])

    def test_no_editorial_marks_left(self):
        t = self.t
        texts = [x for tab in (t.GRAHA_IN_BHAVA_EXTRA, t.IF_WEAK, t.IF_STRONG) for v in tab.values() for x in v] \
            + [r[1] for r in t.REMEDIES]
        for text in texts:
            for mark in ("[", "TODO", " ,", " .", "  "):
                self.assertNotIn(mark, text, text)


def _check_points(case, table):
    for key, points in table.items():
        case.assertTrue(1 <= len(points) <= 8, key)
        for x in points:
            case.assertEqual(x, x.strip(), key)
            case.assertTrue(x and x[0].isupper() and x.endswith((".", ")")), (key, x))
            case.assertNotIn("\n", x, key)
            for mark in ("[", "TODO", " ,", " .", "  "):
                case.assertNotIn(mark, x, x)


def _check_remedies(case, rows, source):
    for topic, text, houses, src in rows:
        case.assertEqual(src, source, text)
        case.assertTrue(set(houses) <= set(range(1, 13)), text)
        case.assertEqual(houses, sorted(houses), text)
        case.assertTrue(text[0].isupper() and text.endswith("."), text)
        if topic == "Tip":
            case.assertEqual(houses, [], text)


class S26ClassTexts(unittest.TestCase):
    """The class of 4 Nov 2026: Venus and Saturn in the 12 bhāvas, her remedies and answers."""

    @classmethod
    def setUpClass(cls):
        import session26_class_texts as t
        cls.t = t

    def test_points_for_venus_and_saturn_in_every_house(self):
        self.assertEqual(sorted(self.t.GRAHA_IN_BHAVA_EXTRA), sorted((p, h) for p in ("Venus", "Saturn") for h in range(1, 13)))
        _check_points(self, self.t.GRAHA_IN_BHAVA_EXTRA)
        self.assertTrue(self.t.GRAHA_IN_BHAVA_EXTRA[("Venus", 1)][0].startswith("Venus is pleasantness"))
        self.assertTrue(self.t.GRAHA_IN_BHAVA_EXTRA[("Saturn", 1)][0].startswith("Saturn is the karma kāraka"))
        self.assertIn("Upachaya houses (3, 6, 10, 11)", self.t.SATURN_RULE)

    def test_weak_and_strong_points(self):
        for table in (self.t.IF_WEAK, self.t.IF_STRONG):
            self.assertTrue(set(table) <= set(self.t.GRAHA_IN_BHAVA_EXTRA))
            _check_points(self, table)
        self.assertIn("debilitated Saturn in the 4th", self.t.IF_WEAK[("Saturn", 4)][0])
        self.assertIn("exalted Saturn in the 8th", self.t.IF_STRONG[("Saturn", 8)][0])
        self.assertIn("diabetes", self.t.IF_WEAK[("Venus", 2)][0])

    def test_remedy_rows(self):
        _check_remedies(self, self.t.REMEDIES, "Class 4 Nov 2026")
        topics = [r[0] for r in self.t.REMEDIES]
        self.assertEqual((topics.count("Venus"), topics.count("Saturn"), topics.count("Tip")), (12, 3, 1))
        by_house = {}
        for topic, _, houses, _ in self.t.REMEDIES:
            for h in houses:
                by_house.setdefault(topic, set()).add(h)
        self.assertEqual(by_house, {"Venus": {1, 2, 6, 8, 11}, "Saturn": {8}})

    def test_relation_texts(self):
        for text in (self.t.RELATION_FRIENDS, self.t.RELATION_ENEMIES):
            self.assertIn("{a} and {b}", text)
        self.assertIn("smoother", self.t.RELATION_FRIENDS)
        self.assertIn("two contrasting energies", self.t.RELATION_ENEMIES)


class S29ClassTexts(unittest.TestCase):
    """The class of 28 Nov 2026 (Session 29): her bhāva-by-bhāva readings of real charts and her answers."""

    @classmethod
    def setUpClass(cls):
        import session29_class_texts as t
        cls.t = t

    def test_points_add_to_the_points_already_there(self):
        _check_points(self, self.t.GRAHA_IN_BHAVA_EXTRA)
        r = apply_teacher_slides.apply_s29_class(self.before())
        old = {(g["planet"], g["house"]): g for g in self.before()["graha_in_bhava"]}
        for g in r["graha_in_bhava"]:
            key = (g["planet"], g["house"])
            if key in self.t.GRAHA_IN_BHAVA_EXTRA:
                self.assertEqual(g["extra"], old[key]["extra"] + self.t.GRAHA_IN_BHAVA_EXTRA[key], key)
                self.assertTrue(g["source"].endswith("; Class 28 Nov 2026"), key)
            else:
                self.assertEqual(g, old[key])
        self.assertIn("Owns things such as a vehicle but hardly uses them", " ".join(self.t.GRAHA_IN_BHAVA_EXTRA[("Ketu", 4)]))

    def test_lord_in_rows(self):
        keys = [(a, b) for a, b, _ in self.t.LORD_IN]
        self.assertEqual(len(keys), len(set(keys)))
        for a, b, text in self.t.LORD_IN:
            self.assertTrue(1 <= a <= 12 and 1 <= b <= 12, (a, b))
            self.assertTrue(text.startswith(self.t.PREFIX) and text.endswith("."), text)
        before, r = self.before()["bhava_lord_in"], apply_teacher_slides.apply_s29_class(self.before())["bhava_lord_in"]
        key = lambda x: (x["lord_of"], x["sits_in"], x["condition"], x["exchange"])
        self._added_or_extended(before, r, key, [((a, b, "", False), x) for a, b, x in self.t.LORD_IN],
                                lambda a, b, _c, _e, x: dict(lord_of=a, sits_in=b, text=x, status="taught",
                                                     source="Class 28 Nov 2026", condition="", exchange=False))
        extended = {key(x) for x in r if x["source"].endswith("; Class 28 Nov 2026")}
        self.assertEqual(extended, {(1, 12, "", False), (2, 9, "", False), (4, 7, "", False), (6, 6, "", False),
                                    (7, 10, "", False), (9, 5, "", False)})

    def test_aspect_meanings(self):
        rows = self.before()["aspect_meaning"]
        general = {r["planet"] for r in rows if r["aspect"] is None and r["from_house"] is None}
        self.assertEqual(set(self.t.ASPECT_ADD), {("Saturn", None), ("Jupiter", None)})
        self.assertTrue({p for p, _ in self.t.ASPECT_ADD} <= general)
        self.assertFalse({p for p, _, _ in self.t.ASPECT_NEW} & general)
        for text in list(self.t.ASPECT_ADD.values()) + [x for _, _, x in self.t.ASPECT_NEW]:
            self.assertTrue(text.startswith("In class: ") and text.endswith("."), text)
        r = apply_teacher_slides.apply_s29_class(self.before())
        sat = next(x for x in r["aspect_meaning"] if (x["planet"], x["aspect"], x["from_house"]) == ("Saturn", None, None))
        self.assertTrue(sat["text"].endswith(self.t.ASPECT_ADD[("Saturn", None)]))
        self.assertEqual(sat["source"], "S27 p.3; Class 28 Nov 2026")
        mars = [x for x in r["aspect_meaning"] if (x["planet"], x["aspect"]) == ("Mars", None)]
        self.assertEqual([x["source"] for x in mars], ["Class 28 Nov 2026"])

    def test_chart_readings(self):
        kinds = {"in", "aspects", "aspects lord", "aspects planet"}
        planets = set(br.PLANET_ORDER) | {"benefic", "malefic"}
        for kind, planet, with_, house, cond, text in self.t.CHART_READINGS:
            self.assertIn(kind, kinds, text)
            self.assertIn(planet, planets, text)
            self.assertTrue(with_ == "" or with_ in planets, text)
            self.assertEqual(house is None, kind == "aspects planet", text)
            self.assertEqual(cond, "", text)
            self.assertTrue(text.startswith(self.t.PREFIX) and text.endswith("."), text)
        before, r = self.before()["chart_readings"], apply_teacher_slides.apply_s29_class(self.before())["chart_readings"]
        key = lambda x: (x["kind"], x["planet"], x["with"], x["house"], x["condition"])
        self._added_or_extended(before, r, key, [((k, p, w, h, c), x) for k, p, w, h, c, x in self.t.CHART_READINGS],
                                lambda k, p, w, h, c, x: dict(kind=k, planet=p, **{"with": w}, house=h, condition=c,
                                                              text=x, status="taught", source="Class 28 Nov 2026"))
        self.assertEqual({key(x) for x in r if x["source"].endswith("; Class 28 Nov 2026")},
                         {("aspects", "Ketu", "", 3, ""), ("aspects", "Rahu", "", 6, "")})

    def _added_or_extended(self, before, after, key, items, make):
        """Her line extends the row with its key (one row per key on the sheet), or comes as a new row, in order."""
        old = {key(x): x for x in before}
        new = [k for k, _ in items if k not in old]
        self.assertEqual([key(x) for x in after[len(before):]], new)
        self.assertEqual(len(new), len(set(new)))
        got = {key(x): x for x in after}
        for k, text in items:
            if k in old:
                self.assertEqual(got[k]["text"], old[k]["text"] + " " + text, k)
                self.assertEqual(got[k]["source"], old[k]["source"] + "; Class 28 Nov 2026", k)
            else:
                self.assertEqual(got[k], make(*k, text), k)

    def test_relations_and_tips(self):
        pairs = {(g["a"], g["b"]) for g in self.before()["graha_pair"]}
        self.assertTrue(set(self.t.RELATION_ADD) <= pairs)
        r = apply_teacher_slides.apply_s29_class(self.before())
        rel = {(g["a"], g["b"]): g["relation"] for g in r["graha_pair"]}
        self.assertEqual(rel[("Moon", "Rahu")], self.t.RELATION_ADD[("Moon", "Rahu")])       # it had no line
        self.assertTrue(rel[("Sun", "Saturn")].endswith(" " + self.t.RELATION_ADD[("Sun", "Saturn")]))
        _check_remedies(self, self.t.REMEDIES, "Class 28 Nov 2026")
        self.assertEqual({x[0] for x in self.t.REMEDIES}, {"Tip"})
        tips = [x["text"] for x in r["remedies"] if x["source"] == "Class 28 Nov 2026"]
        self.assertEqual(tips, [x[1] for x in self.t.REMEDIES])
        # not taken in: her Q&A answer that a Parivartana removes debilitation (the user's ruling of 20 Nov 2026)
        self.assertFalse([x for x in tips if "debilitat" in x])

    def before(self):
        prev = json.loads((ROOT / "session23_rules.previous.json").read_text(encoding="utf-8"))
        a = apply_teacher_slides
        return a.apply_s28_class(a.apply_s27_class(a.apply_s26_class(a.apply_s25_class(a.apply_s24_class(
            a.apply_s28_29(a.apply(prev)))))))


class S28ClassTexts(unittest.TestCase):
    """The class of 19 Nov 2026: her lord-in-bhāva examples, the aspects explained, the husband's karaka, her answers."""

    @classmethod
    def setUpClass(cls):
        import session28_class_texts as t
        cls.t = t

    def test_lord_in_rows_are_new_keys(self):
        import session23_teacher_slides as ts
        import session28_29_teacher_texts as t28
        old = {(r[0], r[1]) for r in ts.LORD_IN} | {(r[0], r[1]) for r in t28.LORD_IN} | {(2, 7)}
        keys = [(a, b) for a, b, _ in self.t.LORD_IN]
        self.assertEqual(len(keys), len(set(keys)))
        self.assertFalse(set(keys) & old)
        for a, b, text in self.t.LORD_IN:
            self.assertTrue(1 <= a <= 12 and 1 <= b <= 12 and a != b)
            self.assertTrue(text.startswith(f"The {('1st 2nd 3rd ' + ' '.join(f'{n}th' for n in range(4, 13))).split()[a - 1]} lord"), text)

    def test_aspect_additions_explain_her_slides(self):
        import session23_teacher_slides as ts
        slide = {(p, a) for p, a, f, _, _ in ts.ASPECT_MEANING if f is None}
        self.assertEqual(set(self.t.ASPECT_ADD), {("Jupiter", 5), ("Jupiter", 9), ("Saturn", 3), ("Saturn", 10), ("Mars", 4), ("Mars", 8)})
        self.assertTrue(set(self.t.ASPECT_ADD) <= slide)
        self.assertTrue(all(x.startswith("In class: ") and x.endswith(".") for x in self.t.ASPECT_ADD.values()))

    def test_husband_karaka_and_tips(self):
        self.assertEqual(self.t.KARAKA_FEMALE, {11: "Jupiter"})
        _check_remedies(self, self.t.REMEDIES, "Class 19 Nov 2026")
        self.assertEqual({r[0] for r in self.t.REMEDIES}, {"Tip"})
        self.assertEqual(set(self.t.RELATION_ADD), {("Moon", "Saturn"), ("Mars", "Saturn")})

    def test_her_qa_dignity_figures_are_withdrawn(self):
        # the user's ruling of 20 Nov 2026: the earlier sessions' Sthāna Bala stands; her Q&A figures are not shown
        self.assertFalse([r for r in self.t.REMEDIES if "90%" in r[1] or "Mūlatrikoṇa" in r[1]])
        self.assertEqual([r[0] for r in self.t.WITHDRAWN], ["Tip"])
        self.assertIn("Mūlatrikoṇa 90%", self.t.WITHDRAWN[0][1])


class S27ClassTexts(unittest.TestCase):
    """The class of 12 Nov 2026 (class 27): Ketu in the 6th to 12th bhāvas, her remedies and answers."""

    @classmethod
    def setUpClass(cls):
        import session27_class_texts as t
        cls.t = t

    def test_points_for_ketu(self):
        self.assertEqual(sorted(self.t.GRAHA_IN_BHAVA_EXTRA), [("Ketu", h) for h in (1, 5, 6, 7, 8, 9, 10, 11, 12)])
        _check_points(self, self.t.GRAHA_IN_BHAVA_EXTRA)
        self.assertEqual(self.t.GRAHA_IN_BHAVA_EXTRA[("Ketu", 1)], [self.t.KETU_RULE])

    def test_remedy_rows(self):
        _check_remedies(self, self.t.REMEDIES, "Class 12 Nov 2026")
        topics = [r[0] for r in self.t.REMEDIES]
        self.assertEqual((topics.count("Ketu"), topics.count("Rahu"), topics.count("Tip")), (10, 2, 7))
        ketu = {h for t, _, hs, _ in self.t.REMEDIES if t == "Ketu" for h in hs}
        self.assertEqual(ketu, set(range(5, 13)))
        self.assertEqual([hs for t, _, hs, _ in self.t.REMEDIES if t == "Rahu"], [[], [8]])
        self.assertTrue(any("25%" in r[1] for r in self.t.REMEDIES if r[0] == "Tip"))


class S24ClassTexts(unittest.TestCase):
    """The class of 22 Oct 2026: the Moon and Mars in the 12 bhāvas (recording points), her remedies."""

    @classmethod
    def setUpClass(cls):
        import session24_class_texts as t
        cls.t = t

    def test_points_for_moon_and_mars_in_every_house(self):
        self.assertEqual(sorted(self.t.GRAHA_IN_BHAVA_EXTRA),
                         sorted((p, h) for p in ("Moon", "Mars") for h in range(1, 13)))
        for key, points in self.t.GRAHA_IN_BHAVA_EXTRA.items():
            self.assertTrue(1 <= len(points) <= 8, key)
            for x in points:
                self.assertEqual(x, x.strip(), key)
                self.assertTrue(x and x[0].isupper() and x.endswith((".", ")")), (key, x))
                self.assertNotIn("\n", x, key)

    def test_remedy_rows(self):
        topics = [r[0] for r in self.t.REMEDIES]
        self.assertEqual((topics.count("Moon"), topics.count("Mars"), topics.count("Kuja")), (3, 7, 2))
        self.assertEqual(len(topics), 12)
        self.assertEqual({r[2] for r in self.t.REMEDIES}, {"Class 22 Oct 2026"})
        self.assertTrue(any("Hanuman Chālīsā" in r[1] for r in self.t.REMEDIES if r[0] == "Mars"))
        self.assertTrue(any("toor dāl" in r[1] for r in self.t.REMEDIES if r[0] == "Kuja"))

    def test_no_editorial_marks_left(self):
        texts = [x for v in self.t.GRAHA_IN_BHAVA_EXTRA.values() for x in v] + [r[1] for r in self.t.REMEDIES]
        for text in texts:
            for mark in ("[", "TODO", " ,", " .", "  "):
                self.assertNotIn(mark, text, text)


class S30ClassTexts(unittest.TestCase):
    """The class of 10 Dec 2026 (Session 30): her answer on the Ayyappa vow, as a tip after the other tips."""

    @classmethod
    def setUpClass(cls):
        import session30_class_texts as t
        cls.t = t
        prev = json.loads((ROOT / "session23_rules.previous.json").read_text(encoding="utf-8"))
        cls.before = apply_teacher_slides.apply_2024_yogas(apply_teacher_slides.apply_s29_class(
            apply_teacher_slides.apply_s28_class(apply_teacher_slides.apply_s27_class(apply_teacher_slides.apply_s26_class(
                apply_teacher_slides.apply_s25_class(apply_teacher_slides.apply_s24_class(apply_teacher_slides.apply_s28_29(
                    apply_teacher_slides.apply(prev)))))))))
        cls.after = apply_teacher_slides.apply_s30_class(cls.before)

    def test_her_tip_on_the_ayyappa_vow(self):
        self.assertEqual(self.t.SOURCE, "Class 10 Dec 2026")
        (topic, text, houses, source), = self.t.REMEDIES
        self.assertEqual((topic, houses, source), ("Tip", [], "Class 10 Dec 2026"))
        for w in ("Ayyappa", "41 days", "black", "temple"):
            self.assertIn(w, text)
        self.assertTrue(text.endswith("."))

    def test_the_release_adds_the_tip_last_and_changes_nothing_else(self):
        rem = self.after["remedies"]
        self.assertEqual(len(rem), len(self.before["remedies"]) + 1)
        tips = [x for x in rem if x["topic"] == "Tip"]
        self.assertEqual(tips[-1], dict(topic="Tip", text=self.t.REMEDIES[0][1], source="Class 10 Dec 2026", houses=[]))
        self.assertEqual(rem[-1], tips[-1])
        self.assertEqual([x for x in rem if x is not rem[-1]], self.before["remedies"])
        self.assertEqual({k: v for k, v in self.after.items() if k != "remedies"},
                         {k: v for k, v in self.before.items() if k != "remedies"})
        self.assertEqual(list(self.after), list(self.before))
        self.assertEqual(len(self.before["remedies"]), len(apply_teacher_slides.apply_s30_class(self.before)["remedies"]) - 1)


class S21Tip(unittest.TestCase):
    """Her tip of the day from Session 21 (request of 24 Dec 2026): one Tip row after the other tips."""

    def test_the_tip_is_her_two_points(self):
        import session21_tip_texts as t
        (topic, text, houses, source), = t.REMEDIES
        self.assertEqual((topic, houses, source), ("Tip", [], "S21 tip of the day"))
        first, second = text.split("\n")
        for w in ("Receive an item or cash", "Venus in the third house", "will increase in your life"):
            self.assertIn(w, first)
        for w in ("Receive blessings", "Jupiter in the 3rd house", "you will achieve success"):
            self.assertIn(w, second)
        for line in (first, second):
            self.assertTrue(line.endswith("."), line)
            for mark in ("Recieve", " ,", " .", "  "):
                self.assertNotIn(mark, line)

    def test_the_release_adds_the_tip_last_and_changes_nothing_else(self):
        import early_tips_texts as early
        import session21_tip_texts as t
        data = json.loads((ROOT / "session23_rules.json").read_text(encoding="utf-8"))
        later = {s for *_, s in early.REMEDIES}                   # the release after it adds her earlier tips
        data["remedies"] = [r for r in data["remedies"] if r["source"] not in later]
        before = {k: v for k, v in data.items()}
        before["remedies"] = [r for r in data["remedies"] if r["source"] != t.SOURCE]
        after = apply_teacher_slides.apply_s21_tip(before)
        self.assertEqual(after["remedies"], data["remedies"])
        tips = [r for r in after["remedies"] if r["topic"] == "Tip"]
        self.assertEqual(tips[-1], dict(topic="Tip", text=t.REMEDIES[0][1], source=t.SOURCE, houses=[]))
        self.assertEqual(after["remedies"][-1], tips[-1])
        self.assertEqual({k: v for k, v in after.items() if k != "remedies"}, {k: v for k, v in before.items() if k != "remedies"})
        self.assertEqual(len(after["remedies"]), len(before["remedies"]) + 1)


class EarlyTips(unittest.TestCase):
    """Her tips of the day of Sessions 5, 6, 15, 19, 20, 22 and 23 (audit of 24 Dec 2026): seven Tip rows after the
    other tips, in the order of the sessions."""

    SOURCES = ["S5 p.8", "S6 p.33", "S15 p.27", "S19 p.48", "S20 p.33", "S22 p.45", "S23 p.43"]

    def test_seven_tips_with_their_deck_pages(self):
        import early_tips_texts as t
        self.assertEqual([s for *_, s in t.REMEDIES], self.SOURCES)
        for topic, text, houses, source in t.REMEDIES:
            self.assertEqual((topic, houses), ("Tip", []), source)
            for line in text.split("\n"):
                self.assertTrue(line.strip() == line and line, (source, line))
                self.assertTrue(line[-1] in ".:)", (source, line))
                for mark in (" ,", " .", "  ", "continous", "cnnected", "Recieve", "fulfillment"):
                    self.assertNotIn(mark, line, source)

    def test_her_points_are_all_there(self):
        import early_tips_texts as t
        text = {s: x for _, x, _, s in t.REMEDIES}
        want = {
            "S5 p.8": ["husband and wife", "religious books in the bedroom", "black bedsheet",
                       "electronic items under the bed", "Taj Mahal", "reflect in the mirror"],
            "S6 p.33": ["father + confidence + punctuality + health", "Take care of your father",
                        "If you are punctual", "Bheejakshari of the Sun", "Waking up early"],
            "S15 p.27": ["broken items", "signify Ketu", "astrologer, barber, lawyer, tailor or cobbler",
                         "Never invite a sanyasi to your house", "peacock feather", "ill effect of Rahu"],
            "S19 p.48": ["symbol of your janma nakshatra", "very favourable results", "throne"],
            "S20 p.33": ["caduceus", "healing of illness", "Ashwini-born person", "faster healing"],
            "S22 p.45": ["fulfilment of your desires", "watch or a pen to your father or your guru",
                         "bell (gante) to a priest", "11th house is the 3rd from the 9th"],
            "S23 p.43": ["humiliations", "chronic disease", "8th house", "pada pooja", "Sprinkle the water",
                         "padukas", "lotus feet"]}
        for src, words in want.items():
            for w in words:
                self.assertIn(w, text[src], (src, w))

    def test_the_release_adds_them_last_and_changes_nothing_else(self):
        import early_tips_texts as t
        data = json.loads((ROOT / "session23_rules.json").read_text(encoding="utf-8"))
        mine = {s for *_, s in t.REMEDIES}
        before = {k: v for k, v in data.items()}
        before["remedies"] = [r for r in data["remedies"] if r["source"] not in mine]
        after = apply_teacher_slides.apply_early_tips(before)
        self.assertEqual(after["remedies"], data["remedies"])
        self.assertEqual(after["remedies"][-len(t.REMEDIES):],
                         [dict(topic="Tip", text=x, source=s, houses=[]) for _, x, _, s in t.REMEDIES])
        self.assertEqual({k: v for k, v in after.items() if k != "remedies"}, {k: v for k, v in before.items() if k != "remedies"})
        self.assertEqual(len(after["remedies"]), len(before["remedies"]) + len(t.REMEDIES))
        self.assertNotIn("S5 p.8", [r["source"] for r in before["remedies"]])     # `before` untouched


class Yogas2024Texts(unittest.TestCase):
    """Her yogas of 2024 (S29 pp.16-49, S30 pp.2-57) and the tips of S30 and S31, as data."""

    @classmethod
    def setUpClass(cls):
        import yogas_2024_texts as y
        cls.y = y
        prev = json.loads((ROOT / "session23_rules.previous.json").read_text(encoding="utf-8"))
        cls.before = apply_teacher_slides.apply_s29_class(apply_teacher_slides.apply_s28_class(
            apply_teacher_slides.apply_s27_class(apply_teacher_slides.apply_s26_class(apply_teacher_slides.apply_s25_class(
                apply_teacher_slides.apply_s24_class(apply_teacher_slides.apply_s28_29(apply_teacher_slides.apply(prev))))))))
        cls.after = apply_teacher_slides.apply_2024_yogas(cls.before)

    def test_every_yoga_once_in_her_order(self):
        import session31_class_texts as t31
        new = [row[0] for _, row in t31.NEW_YOGAS]                 # the class of 17 Dec 2026 adds two entries
        self.assertEqual([r[0] for r in self.y.YOGAS], [k for k in br.YOGA_KEYS if k not in new])
        self.assertEqual(len(br.YOGA_KEYS), 39)
        five = ["ruchaka", "bhadra", "hamsa", "malavya", "sasa"]
        at = br.YOGA_KEYS.index("pancha_mahapurusha")              # the combined entry, then her five, each its own
        self.assertEqual(list(br.YOGA_KEYS[at:at + 6]), ["pancha_mahapurusha"] + five)
        self.assertEqual(br.YOGA_KEYS[:3], ("gaja_kesari", "budha_aditya", "chandra_mangala"))
        self.assertEqual(br.YOGA_KEYS[-3:], ("anafa", "durudhara", "yoga_karaka"))

    def test_the_combined_pancha_mahapurusha_entry_is_her_s29_pages_38_39(self):
        row = next(r for r in self.y.YOGAS if r[0] == "pancha_mahapurusha")
        key, name, group, definition, results, source = row
        self.assertEqual((name, group, source), ("Pañca Mahāpuruṣa Yoga", "Pañca Mahāpuruṣa", "S29 p.38-39"))
        for w in ("Mars", "Mercury", "Jupiter", "Venus", "Saturn", "own sign", "exaltation", "Kendra", "1st, 4th, 7th",
                  "Graha + Rāśi + Bhāva"):
            self.assertIn(w, definition)
        for w in ("Ruchaka (Mars)", "Bhadra (Mercury)", "Hamsa (Jupiter)", "Mālavya (Venus)", "Śaśa (Saturn)"):
            self.assertIn(w, results)
        self.assertEqual([r[0] for r in self.y.YOGAS if r[2] == group],        # her five stay, each its own entry
                         [key, "ruchaka", "bhadra", "hamsa", "malavya", "sasa"])
        self.assertEqual(self.y.ADDED_10_DEC, ("pancha_mahapurusha",))

    def test_the_release_of_7_dec_is_reproduced_without_the_combined_entry(self):
        first = apply_teacher_slides.apply_2024_yogas(self.before, first_shipped=True)
        self.assertEqual([x["key"] for x in first["yogas"]], [r[0] for r in self.y.YOGAS if r[0] not in self.y.ADDED_10_DEC])
        self.assertEqual(len(first["yogas"]), 36)
        self.assertEqual({k: v for k, v in first.items() if k != "yogas"},
                         {k: v for k, v in self.after.items() if k != "yogas"})
        self.assertEqual(first["yogas"], [x for x in self.after["yogas"] if x["key"] not in self.y.ADDED_10_DEC])

    def test_rows_are_whole_sentences_with_page_sources(self):
        src = re.compile(r"^S(29|30) p\.\d+(-\d+)?$")
        for key, name, group, definition, results, source in self.y.YOGAS:
            self.assertRegex(source, src, key)
            self.assertTrue(name.strip() and group.strip(), key)
            for text in (definition, results):
                self.assertTrue(text.endswith(".") or text.endswith(".)"), (key, text[-30:]))
                self.assertNotIn(" ,", text, key)
                self.assertNotIn(" .", text, key)
        for text, source in self.y.ABOUT:
            self.assertRegex(source, src)
            self.assertTrue(text.endswith("."), text)
        for topic, text, houses, source in self.y.TIPS:
            self.assertEqual((topic, houses), ("Tip", []))
            self.assertRegex(source, r"^S3[01] p\.\d+(-\d+)?$")

    def test_the_release_adds_her_yogas_and_tips_and_changes_nothing_else(self):
        y, r = self.y, self.after
        self.assertEqual(r["yogas"], [dict(key=k, name=n, group=g, definition=d, results=x, source=s)
                                      for k, n, g, d, x, s in y.YOGAS])
        self.assertEqual(r["yoga_about"], [dict(text=t, source=s) for t, s in y.ABOUT])
        keys = list(r)
        self.assertEqual(keys[-4:], ["yoga_about", "yogas", "reference", "meta"])
        tips = [x for x in r["remedies"] if x["topic"] == "Tip"]
        self.assertEqual(tips[-2:], [dict(topic=t, text=x, source=s, houses=h) for t, x, h, s in y.TIPS])
        self.assertEqual(len(r["remedies"]), len(self.before["remedies"]) + len(y.TIPS))
        for k in self.before:
            if k != "remedies":
                self.assertEqual(r[k], self.before[k], k)
        self.assertEqual(apply_teacher_slides.apply_2024_yogas(self.before), r)     # a copy: `before` untouched
        self.assertNotIn("yogas", self.before)

    def test_the_json_is_the_whole_chain(self):
        data = json.loads((ROOT / "session23_rules.json").read_text(encoding="utf-8"))
        chain = apply_teacher_slides.apply_early_tips(apply_teacher_slides.apply_s21_tip(apply_teacher_slides.apply_ruling_19_dec(
            apply_teacher_slides.apply_s31_class(apply_teacher_slides.apply_s30_class(self.after)))))
        for k in ("yogas", "yoga_about", "remedies"):
            self.assertEqual(data[k], chain[k], k)


class S31ClassTexts(unittest.TestCase):
    """The class of 17 Dec 2026 (Session 31): her rule as explained for three yogas, two new entries, her lines on yogas
    in general and three tips."""

    @classmethod
    def setUpClass(cls):
        import session31_class_texts as t
        cls.t = t
        prev = json.loads((ROOT / "session23_rules.previous.json").read_text(encoding="utf-8"))
        cls.before = apply_teacher_slides.apply_s30_class(apply_teacher_slides.apply_2024_yogas(
            apply_teacher_slides.apply_s29_class(apply_teacher_slides.apply_s28_class(apply_teacher_slides.apply_s27_class(
                apply_teacher_slides.apply_s26_class(apply_teacher_slides.apply_s25_class(apply_teacher_slides.apply_s24_class(
                    apply_teacher_slides.apply_s28_29(apply_teacher_slides.apply(prev))))))))))
        cls.after = apply_teacher_slides.apply_s31_class(cls.before)

    def test_the_yogas_are_in_the_engines_order(self):
        self.assertEqual([x["key"] for x in self.after["yogas"]], list(br.YOGA_KEYS))
        keys = [x["key"] for x in self.after["yogas"]]
        self.assertEqual(keys[keys.index("raja"):keys.index("raja") + 5],
                         ["raja", "viparita_raja", "harsha", "sarala", "vimala"])
        self.assertEqual(keys[-1], "yoga_karaka")

    def test_three_rows_take_her_rule_as_she_explained_it(self):
        old = {x["key"]: x for x in self.before["yogas"]}
        new = {x["key"]: x for x in self.after["yogas"]}
        changed = sorted(k for k in old if old[k] != new[k])
        self.assertEqual(changed, sorted(self.t.YOGA_UPDATES))
        for k, fields in self.t.YOGA_UPDATES.items():
            self.assertEqual(new[k], dict(old[k], **fields))
            self.assertEqual(set(fields), {"definition", "source"})
        self.assertIn("all three", new["chandradhi"]["definition"])
        self.assertIn("two ways", new["saraswati"]["definition"])
        self.assertIn("Parivartana", new["neecha_bhanga"]["definition"])
        self.assertTrue(new["neecha_bhanga"]["definition"].startswith(old["neecha_bhanga"]["definition"][:-len(
            " or it is aspected by another debilitated planet.")]))

    def test_her_two_new_entries(self):
        new = {x["key"]: x for x in self.after["yogas"]}
        v, k = new["viparita_raja"], new["yoga_karaka"]
        self.assertEqual((v["name"], v["group"]), ("Viparīta Rāja Yoga", "Viparīta Rāja yogas"))
        for w in ("6th, 8th and 12th", "Harṣa, Sarala and Vimala", "Parivartana", "aspecting"):
            self.assertIn(w, v["definition"])
        self.assertIn("struggle", v["results"])
        self.assertEqual((k["name"], k["group"]), ("Yoga Kāraka", "Rāja yogas"))
        for w in ("Vṛṣabha (Saturn", "Tulā (Saturn", "Karkataka (Mars", "Siṁha (Mars", "Makara (Venus", "Kumbha (Venus"):
            self.assertIn(w, k["definition"])
        self.assertIn("daśā or bhukti", k["results"])

    def test_about_lines_and_tips_come_after_the_others(self):
        self.assertEqual(self.after["yoga_about"][:len(self.before["yoga_about"])], self.before["yoga_about"])
        self.assertEqual(self.after["yoga_about"][len(self.before["yoga_about"]):],
                         [dict(text=t, source=s) for t, s in self.t.ABOUT])
        rem = self.after["remedies"]
        self.assertEqual(len(rem), len(self.before["remedies"]) + len(self.t.REMEDIES))
        self.assertEqual(rem[-len(self.t.REMEDIES):],
                         [dict(topic=a, text=b, source=d, houses=list(c)) for a, b, c, d in self.t.REMEDIES])
        self.assertEqual(rem[:len(self.before["remedies"])], self.before["remedies"])
        self.assertIn("25%", self.t.REMEDIES[0][1])
        self.assertIn("Bhukti lord gives the major result first", self.t.REMEDIES[0][1])

    def test_nothing_else_changes(self):
        for k in self.before:
            if k not in ("yogas", "yoga_about", "remedies"):
                self.assertEqual(self.after[k], self.before[k], k)
        self.assertEqual(list(self.after), list(self.before))
        self.assertEqual(apply_teacher_slides.apply_s31_class(self.before), self.after)   # a copy: `before` untouched
        self.assertEqual(len(self.before["yogas"]), 37)

    def test_the_ruling_of_19_dec_changes_only_vasi(self):
        ruled = apply_teacher_slides.apply_ruling_19_dec(self.after)
        old = {x["key"]: x for x in self.after["yogas"]}
        new = {x["key"]: x for x in ruled["yogas"]}
        self.assertEqual(sorted(k for k in old if old[k] != new[k]), ["vasi"])
        self.assertEqual(new["vasi"], dict(old["vasi"], **self.t.RULING_19_DEC["vasi"]))
        self.assertIn("does not form", new["vasi"]["definition"])
        self.assertEqual({k: v for k, v in ruled.items() if k != "yogas"}, {k: v for k, v in self.after.items() if k != "yogas"})
        self.assertEqual(apply_teacher_slides.apply_ruling_19_dec(self.after), ruled)       # a copy

    def test_whole_sentences(self):
        texts = [f for row in self.t.YOGA_UPDATES.values() for k, f in row.items() if k == "definition"]
        texts += [row["definition"] for row in self.t.RULING_19_DEC.values()]
        texts += [x for _, row in self.t.NEW_YOGAS for x in row[3:5]]
        texts += [t for t, _ in self.t.ABOUT] + [r[1] for r in self.t.REMEDIES]
        for text in texts:
            self.assertTrue(text.endswith("."), text[-30:])
            for mark in (" ,", " .", "  ", "TODO", "["):
                self.assertNotIn(mark, text)
