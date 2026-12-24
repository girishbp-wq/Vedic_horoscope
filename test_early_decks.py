"""Her slides of Sessions 5-22 that the audit of 24 Dec 2026 found missing from the page: the data in the
EARLY-DECKS block of index.html, and where the page shows it."""
import json
import pathlib
import re
import subprocess
import unittest

from test_page_fixes import NODE, needs_browser, run_page

ROOT = pathlib.Path(__file__).resolve().parent
INDEX = ROOT / "index.html"

_GRAB = r"""
const fs = require("fs"); const h = fs.readFileSync(process.argv[1], "utf8");
const out = {};
for (const name of JSON.parse(process.argv[2])) {
  const k = h.search(new RegExp("const " + name + " ?="));
  if (k < 0) { out[name] = null; continue; }
  let i = h.indexOf("=", k) + 1; while (/\s/.test(h[i])) i++;
  const open = h[i], close = open === "[" ? "]" : "}";
  let d = 0, e = i, q = null;
  for (; e < h.length; e++) {
    const c = h[e];
    if (q) { if (c === "\\") { e++; continue; } if (c === q) q = null; continue; }
    if (c === '"' || c === "'" || c === "`") { q = c; continue; }
    if (c === open) d++; else if (c === close) { d--; if (!d) break; }
  }
  out[name] = eval("(" + h.slice(i, e + 1) + ")");
}
console.log(JSON.stringify(out));
"""


def page_consts(*names):
    p = subprocess.run([NODE, "-e", _GRAB, str(INDEX), json.dumps(names)], capture_output=True, text=True, check=True)
    return json.loads(p.stdout)


def block():
    text = INDEX.read_text(encoding="utf-8")
    a, b = text.index("/* EARLY-DECKS-START"), text.index("/* EARLY-DECKS-END */")
    return text[a:b]


DECK_PAGES = {"S16": range(17, 49), "S17": range(2, 43), "S18": range(2, 39), "S19": range(2, 48), "S20": range(2, 19)}


class NakshatraCards(unittest.TestCase):
    """Her 27 nakshatra cards (Sessions 16-20): all twelve fields and the tagline, as on the slides."""

    @classmethod
    def setUpClass(cls):
        cls.c = page_consts("NAKSHATRA_CARD", "NAKSHATRA_INFO", "NAKSHATRA_CARD_DIFFERS")

    def test_every_nakshatra_has_its_card(self):
        card, info = self.c["NAKSHATRA_CARD"], self.c["NAKSHATRA_INFO"]
        self.assertEqual(sorted(card), sorted(info))
        fields = ["tagline", "deity", "symbol", "planet", "purushartha", "gana", "varna", "element", "trimurti",
                  "animal", "bird", "tree", "sound", "src"]
        for name, c in card.items():
            self.assertEqual(list(c), fields, name)
            for f in fields[1:]:
                self.assertTrue(c[f].strip(), (name, f))
            deck, page = c["src"].split(" p.")
            self.assertIn(int(page), DECK_PAGES[deck], name)

    def test_cards_as_on_her_slides(self):
        card = self.c["NAKSHATRA_CARD"]
        self.assertEqual(card["Chitra"], dict(
            tagline="", deity="Vishwakarma", symbol="Bright Jewel or Pearl", planet="Mars", purushartha="Kama",
            gana="Rakshasha (Demon)", varna="Farmer / Servant", element="Agni (Fire)", trimurti="Vishnu (Maintain)",
            animal="Female Tiger", bird="Heron", tree="Bilva, Golden Apple", sound="Pay, Poe, Ra, Rae", src="S18 p.6"))
        self.assertEqual((card["Revati"]["varna"], card["Revati"]["bird"], card["Revati"]["tree"], card["Revati"]["src"]),
                         ("Shudra (Worker)", "Pigeon", "Indian Butter Tree", "S20 p.18"))
        self.assertEqual((card["Mrigashira"]["trimurti"], card["Mrigashira"]["animal"], card["Mrigashira"]["bird"],
                          card["Mrigashira"]["tree"]), ("Vishnu (Maintain)", "Female Serpent", "Hen", "Cutch"))
        self.assertEqual((card["Anuradha"]["element"], card["Anuradha"]["tree"]), ("Agni (Fire)", "Bakula, Nagkesar"))
        planets = {"Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu (North Node)", "Jupiter", "Saturn", "Mercury"}
        self.assertTrue({c["planet"] for c in card.values()} <= planets)
        self.assertEqual({c["purushartha"] for c in card.values()}, {"Dharma", "Artha", "Kama", "Moksha"})

    def test_where_her_card_differs_from_the_workbook(self):
        self.assertEqual(self.c["NAKSHATRA_CARD_DIFFERS"], {
            "Pushya": ["bird"], "Ashlesha": ["tree"], "Hasta": ["tree"], "Purva Phalguni": ["symbol"], "Revati": ["symbol"]})


class NakshatraSlides(unittest.TestCase):
    """Her characteristics pages of each nakshatra (Sessions 16-20), page by page with the deck page."""

    @classmethod
    def setUpClass(cls):
        cls.s = page_consts("NAKSHATRA_SLIDES", "NAKSHATRA_INFO")["NAKSHATRA_SLIDES"]

    def test_every_nakshatra_page_by_page(self):
        self.assertEqual(len(self.s), 27)
        pages = [src for v in self.s.values() for src, _ in v]
        self.assertGreaterEqual(len(pages), 140)
        self.assertEqual(len(pages), len(set(pages)))
        for name, v in self.s.items():
            self.assertGreaterEqual(len(v), 3, name)
            for src, paras in v:
                deck, page = src.split(" p.")
                self.assertIn(int(page), DECK_PAGES[deck], (name, src))
                self.assertTrue(paras, (name, src))
                for p in paras:
                    self.assertIsNone(re.search(r"Characteristics of [A-Za-z ]+ Nakshatra", p), (name, src))  # her page titles
                    self.assertNotIn("  ", p, (name, src))
                    self.assertNotIn(" ,", p, (name, src))
                    self.assertIsNone(re.match(r"of [A-Za-z]+ Nakshatra", p), (name, src))

    def test_her_words(self):
        text = {k: " ".join(p for _, ps in v for p in ps) for k, v in self.s.items()}
        self.assertIn("The natives of this nakshatra don't like to break relationships.", text["Chitra"])
        self.assertIn("It is the birth star of Lord Ram.", text["Punarvasu"])
        self.assertIn("Sage Vashishtha cursed all the 8 Vasus", text["Dhanishta"])          # a picture page, read by OCR
        self.assertIn("Revati natives are also known as dreamers.", text["Revati"])
        bharani = dict(self.s["Bharani"])["S16 p.27"]
        self.assertEqual(bharani[:3], ["Lord: Venus", "Deity: Yama – the god of death", "Caste: Vysya"])


class NakshatraUtilityAndTaraRemedies(unittest.TestCase):
    def test_utility_of_nakshatras(self):
        u = page_consts("NAKSHATRA_UTILITY")["NAKSHATRA_UTILITY"]
        self.assertEqual(len(u), 5)
        for w in ("Janma nakshatra", "muhurtha", "marriage match making", "Name of a child", "vimshottari"):
            self.assertTrue(any(w.lower() in x.lower() for x in u), w)

    def test_her_remedies_for_tara_dosham(self):
        r = page_consts("TARA_DOSHA_REMEDY")["TARA_DOSHA_REMEDY"]
        self.assertEqual([x[0] for x in r], ["Janma", "Vipat", "Pratyak", "Naidhana"])
        d = dict(r)
        self.assertIn("Yellow pumpkin", d["Janma"])
        self.assertIn("Jaggery", d["Vipat"])
        self.assertIn("Salt", d["Pratyak"])
        self.assertIn("sesame seeds and gold", d["Naidhana"])


@needs_browser
class NakshatraOnThePage(unittest.TestCase):
    """The Janma nakshatra section shows the card fields the workbook lacks, her card's word where it differs, her
    pages, and what nakshatras are used for; the Tara Bala tab shows her remedies."""

    @staticmethod
    def read(date):
        return run_page(f"""
            await setBirth('{date}', '10:10');
            await pickCity('Bengaluru');
            await generate();
            await page.evaluate(() => [...document.querySelectorAll('#reportNav button')].find(b => b.textContent === 'Tārā Bala').click());
            return await page.evaluate(() => {{
              const body = document.getElementById('nakshatraBody');
              const rows = {{}};
              for (const tr of body.querySelectorAll('table.nak-spec tr')) rows[tr.cells[0].textContent] = tr.cells[1].textContent;
              const slides = body.querySelector('details.nak-slides');
              return {{rows, heading: [...body.querySelectorAll('h4')].map(h => h.textContent),
                       slides: slides ? slides.textContent : '', slidesOpen: slides ? slides.open : null,
                       utility: [...body.querySelectorAll('ul.nak-utility li')].map(li => li.textContent),
                       tara: document.getElementById('pane-tarabala').innerText}};
            }});
        """)

    @classmethod
    def setUpClass(cls):
        cls.chitra = cls.read("1990-06-04")
        cls.pushya = cls.read("1990-05-01")

    def test_card_fields_the_workbook_lacks(self):
        rows = self.chitra["rows"]
        for field, value in (("Varna", "Farmer / Servant"), ("Element", "Agni (Fire)"), ("Bird", "Heron"),
                             ("Tree", "Bilva, Golden Apple")):
            self.assertIn(value, rows[field])
            self.assertIn("her card, S18 p.6", rows[field])
        self.assertTrue(any("Sessions 16–20" in h for h in self.chitra["heading"]), self.chitra["heading"])

    def test_her_card_beside_a_different_workbook_word(self):
        self.assertIn("Crow", self.pushya["rows"]["Bird"])
        self.assertIn("her card (S17 p.16): Sea Crow", self.pushya["rows"]["Bird"])
        self.assertNotIn("her card", self.pushya["rows"]["Element"])         # Jala / Apah: the same word

    def test_her_pages_closed_until_opened(self):
        self.assertFalse(self.chitra["slidesOpen"])
        for w in ("don't like to break relationships", "S18 p.3", "S18 p.5"):
            self.assertIn(w, self.chitra["slides"])

    def test_what_nakshatras_are_used_for(self):
        self.assertEqual(len(self.chitra["utility"]), 5)
        self.assertTrue(any("marriage match making" in x for x in self.chitra["utility"]))

    def test_tara_dosha_remedies(self):
        t = self.chitra["tara"]
        for w in ("Janma tārā", "Yellow pumpkin", "Vipat tārā", "Jaggery", "Pratyak tārā", "Salt", "Naidhana tārā",
                  "sesame seeds and gold", "S20 p.31"):
            self.assertIn(w, t)


class RashiSunAndSession12Data(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c = page_consts("RASHI_TRAITS_S5", "STHANA_AVASTHA", "SANKRAMANA", "S12_TEAMS", "SAPTA_CHIRANJEEVI_SHLOKA",
                            "PLANET_PROFILE", "RASHI")

    def test_her_ten_traits_of_tula_to_meena(self):
        t = self.c["RASHI_TRAITS_S5"]
        self.assertEqual(list(t), ["Tula", "Vrischika", "Dhanur", "Makara", "Kumbha", "Meena"])
        self.assertEqual([v[0] for v in t.values()], [f"S5 p.{i}" for i in range(2, 8)])
        for name, (_, traits) in t.items():
            self.assertEqual(len(traits), 10, name)
        self.assertEqual(t["Tula"][1][6:9], ["Charming", "Foresight and planning", "Good advice givers"])
        self.assertIn("Big change", t["Meena"][1])
        self.assertEqual({r["sanskrit"] for r in self.c["RASHI"]} >= set(t), True)

    def test_her_avastha_table(self):
        a = self.c["STHANA_AVASTHA"]
        self.assertEqual(a["src"], "S6 p.31")
        self.assertEqual([r[0] for r in a["rows"]], ["exalted", "mtr", "own", "friend", "neutral", "enemy", "debilitated"])
        rows = {r[0]: r for r in a["rows"]}
        self.assertEqual(rows["exalted"][2], "Garvita (proud), Deepta (bright)")
        self.assertEqual(rows["friend"][2], "Mudita (delighted), Shantha (peaceful)")
        self.assertEqual(rows["debilitated"][2], "Deena (distressed), Susupti (sleeping)")
        self.assertEqual([r[4] for r in a["rows"]], ["100%", "75%", "50%", "25%", "12.5%", "0%", "0%"])

    def test_sankramana(self):
        k = self.c["SANKRAMANA"]
        self.assertEqual(len(k["dates"]), 12)
        self.assertEqual(k["dates"][0][:2], ["Makara", "Jan 14th / 15th"])
        self.assertEqual(k["dates"][6][:2], ["Karkataka", "Jul 16th / 17th"])
        self.assertIn("no auspicious events", k["rule"])
        self.assertEqual({d[0] for d in k["dates"]}, {r["sanskrit"] for r in self.c["RASHI"]})

    def test_planets_in_two_teams_and_the_shloka(self):
        t = self.c["S12_TEAMS"]
        self.assertEqual((t["teamA"], t["teamB"], t["between"]), (["Sun", "Moon", "Mars", "Jupiter"], ["Venus", "Saturn"], "Mercury"))
        self.assertEqual(len(t["notes"]), 8)
        self.assertIn("The Moon is the only planet which does not have enemies.", t["notes"])
        self.assertIn("सप्तैते चिरंजीविनः", self.c["SAPTA_CHIRANJEEVI_SHLOKA"]["devanagari"])

    def test_the_suns_diseases_in_the_profile_and_the_rules(self):
        want = "General Health, Vitality; Diseases: Eyesight, Migraine, Heart disease, Sunstroke, Fever"
        self.assertEqual(self.c["PLANET_PROFILE"]["Sun"]["General Health Indicator"], want)
        ref = json.loads((ROOT / "session23_rules.json").read_text(encoding="utf-8"))["reference"]["PLANET_PROFILE"]
        self.assertEqual(ref["Sun"]["General Health Indicator"], want)


@needs_browser
class RashiSunAndSession12OnThePage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = run_page("""
            await setBirth('1990-06-04', '10:10');       // the Moon in Chitra, Tula; the Sun in Vrishaba
            await pickCity('Bengaluru');
            await generate();
            const t = id => document.getElementById(id).innerText;
            const tula = await page.evaluate(() => document.getElementById('moon-narrative').innerText);
            await setBirth('1990-05-01', '10:10');       // the Sun exalted in Mesha
            await generate();
            await page.evaluate(() => [...document.querySelectorAll('#reportNav button')].find(b => b.textContent === 'Muhūrta').click());
            return await page.evaluate(tula => ({
              tula,
              dignity: document.getElementById('dignity-body').innerText,
              classification: document.getElementById('classification-body').innerText,
              jyothirlinga: document.getElementById('jyothirlinga-body').innerText,
              profile: document.getElementById('profile-body').textContent,
              muhurta: document.getElementById('pane-muhurta').innerText}), tula);
        """)

    def test_her_session_5_traits_join_the_workbooks(self):
        for w in ("Charming", "Foresight and planning", "Good advice givers", "S5 p.2", "Diplomatic"):
            self.assertIn(w, self.r["tula"])

    def test_avastha_beside_each_tier(self):
        d = self.r["dignity"]
        self.assertIn("Garvita (proud), Deepta (bright)", d)
        self.assertIn("S6 p.31", d)
        self.assertIn("Susupti (sleeping)", d)

    def test_planets_in_two_teams(self):
        c = self.r["classification"]
        for w in ("Team A", "Sun, Moon, Mars, Jupiter", "Team B", "Venus, Saturn",
                  "The Moon is the only planet which does not have enemies.", "S12 p.3"):
            self.assertIn(w, c)

    def test_the_shloka(self):
        for w in ("सप्तैते चिरंजीविनः", "Saptaitey Chiranjivinaha", "S12 p.21"):
            self.assertIn(w, self.r["jyothirlinga"])

    def test_the_suns_diseases(self):
        self.assertIn("Migraine, Heart disease, Sunstroke", self.r["profile"])

    def test_sankramana_in_the_muhurta_tab(self):
        m = self.r["muhurta"]
        for w in ("Saṅkramaṇa", "no auspicious events", "Makara Saṅkrānti", "Jan 14th / 15th", "Dakṣiṇāyana",
                  "Your birth month: Mesha Māsa", "Māsa", "S6 pp.19–20, 32"):
            self.assertIn(w, m)
        self.assertRegex(m, r"enters [A-Z][a-z]+ on [0-9]{1,2} [A-Z][a-z]{2} 20[0-9]{2}")


class RahuKetuData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c = page_consts("NODE_STORY", "NODE_MORE", "NODE_TRAITS", "NODE_RETRO_NOTE", "SARPA_SYMPTOMS",
                            "RAHU_REMEDIES_S14", "UTILISATION_OF_PLANETS", "RAHU_KAALA_MEMORY")

    def test_the_story_and_more_info(self):
        self.assertEqual(self.c["NODE_STORY"]["src"], "S13 p.3")
        for w in ("Samudra manthana", "Mohini", "Svarabhanu", "Sudarshana Chakra", "Grahana"):
            self.assertIn(w, self.c["NODE_STORY"]["text"])
        m = self.c["NODE_MORE"]
        self.assertEqual((m["rahu"][0], m["ketu"][0]), ("S13 p.16", "S13 p.17"))
        self.assertEqual(len(m["rahu"][1]), 12)
        self.assertEqual(len(m["ketu"][1]), 10)
        self.assertIn("Unani medicine", m["rahu"][1])
        self.assertIn("Ketu represents Siddha medicine", m["ketu"][1])

    def test_her_nine_common_traits_and_her_note(self):
        t = self.c["NODE_TRAITS"]
        self.assertEqual(t["src"], "S13 pp.20–21")
        self.assertEqual(len(t["traits"]), 9)
        self.assertIn("Ketu will not connect to the same planet", t["traits"][4])
        self.assertIn("do not cause harm to retrograde planets", t["traits"][7])
        self.assertIn("tailoring, astrology", t["example"])
        n = self.c["NODE_RETRO_NOTE"]
        self.assertEqual((n["src"], len(n["paras"])), ("S15 p.15", 3))
        self.assertIn("The retrograde planets are not affected by Rahu and Ketu.", n["paras"][0])

    def test_symptoms_remedies_utilisation_and_the_memory_sentence(self):
        self.assertEqual(self.c["SARPA_SYMPTOMS"]["src"], "S15 p.21")
        self.assertEqual(len(self.c["SARPA_SYMPTOMS"]["items"]), 3)
        r = self.c["RAHU_REMEDIES_S14"]
        self.assertEqual(r["src"], "S14 p.20")
        for w in ("Darga", "cigarettes to smokers (only once)", "white LED light", "Om Aim Hreem Kleem Chamundaye Vichche"):
            self.assertTrue(any(w in x for x in r["items"]), w)
        self.assertIn("free will", self.c["UTILISATION_OF_PLANETS"]["text"])
        k = self.c["RAHU_KAALA_MEMORY"]
        self.assertEqual(k["sentence"], "Mother Saw Father Wearing The Turban Suddenly")
        self.assertEqual([x[1] for x in k["parts"]], ["Monday", "Saturday", "Friday", "Wednesday", "Thursday", "Tuesday", "Sunday"])
        self.assertEqual(k["parts"][0], [2, "Monday", "Mother", "7.30 to 9.00 a.m."])


@needs_browser
class RahuKetuOnThePage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = run_page("""
            await setBirth('1990-05-01', '10:10');
            await pickCity('Bengaluru');
            await generate();
            return await page.evaluate(() => ({
              nodes: document.getElementById('nodes-body').innerText,
              ksarpa: document.getElementById('pane-ksarpa').textContent,
              remedies: document.getElementById('pane-remedies').textContent,
              rahukaal: document.getElementById('pane-rahukaal').textContent}));
        """)

    def test_story_more_info_traits_and_note_with_the_nodes(self):
        n = self.r["nodes"]
        for w in ("Svarabhanu", "S13 p.3", "Anything glittering", "Minute nerves in the body are Ketu", "S13 p.17",
                  "Ketu will not connect to the same planet", "S13 pp.20–21",
                  "The retrograde planets are not affected by Rahu and Ketu.", "S15 p.15"):
            self.assertIn(w, n)

    def test_sarpa_dosha_symptoms(self):
        for w in ("Symptoms of Sarpa doṣa", "hair (Ketu)", "S15 p.21"):
            self.assertIn(w, self.r["ksarpa"])

    def test_her_other_rahu_remedies_and_utilisation(self):
        for w in ("white LED light", "cigarettes to smokers", "Chamundaye Vichche", "S14 p.20",
                  "surrender to the planets", "S14 p.22"):
            self.assertIn(w, self.r["remedies"])

    def test_rahu_kaala_memory_sentence(self):
        for w in ("Mother Saw Father Wearing The Turban Suddenly", "S15 p.26", "Turban"):
            self.assertIn(w, self.r["rahukaal"])


class BhavaData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c = page_consts("BHAVA_SLIDES", "BHAVA_KARAKA_SLIDES", "BHAVA_REL_S22", "BHAVA_INFO")

    def test_her_pages_for_each_house(self):
        b = self.c["BHAVA_SLIDES"]
        self.assertEqual(sorted(int(h) for h in b), list(range(1, 13)))
        srcs = [src for v in b.values() for src, _ in v]
        self.assertGreaterEqual(len(srcs), 70)
        self.assertEqual(len(srcs), len(set(srcs)))
        for h, v in b.items():
            for src, paras in v:
                deck, page = src.split(" p.")
                self.assertIn(int(page), range(3, 45) if deck == "S21" else range(6, 44), (h, src))
                self.assertTrue(paras, (h, src))
                for x in paras:
                    self.assertIsNone(re.match(r"(KARAKATWAS|FIRST|SECOND|THIRD|FIFTH|SIXTH|SEVENTH|EIGHTH|NINTH|TENTH|ELEVENTH|TWELFTH) HOUSE", x), (h, src))
        text = {h: " ".join(x for _, ps in v for x in ps) for h, v in b.items()}
        self.assertIn("Second House of horoscope actually shows what is valuable for you in life?", text["2"])   # a picture page
        self.assertIn("Long distance travel in astrology means going beyond 2000 Miles from your birth place.", text["9"])
        self.assertIn("whichever planet goes in 12th house, even exalted, is in the bucket of losses", text["12"])
        self.assertEqual(dict(b["8"])["S22 p.12"][:3], ["The eighth house is called the Ayur Bhava in Vedic astrology.",
                                                          "Unexpected rise or fall in Wealth", "Accidents"])

    def test_her_bhava_karakas(self):
        k = self.c["BHAVA_KARAKA_SLIDES"]
        self.assertEqual(k["s21"]["src"], "S21 p.45")
        self.assertEqual(k["s21"]["karakas"], {"Sun": [1, 9, 10], "Jupiter": [2, 5, 10, 11], "Mars": [3, 6], "Moon": [4],
                                               "Mercury": [4, 10], "Saturn": [6, 8, 10, 12], "Venus": [7]})
        s22 = k["s22"]
        self.assertEqual(s22["2"], ["S22 p.2", [["Jupiter", "dhana kāraka"], ["Mercury", "speech"]]])
        self.assertEqual(s22["4"], ["S22 p.4", [["Moon", "mother"], ["Venus", "house"], ["Mercury", "education"]]])
        self.assertEqual(s22["11"], ["S22 p.37", [["Saturn", "elder sibling"]]])
        self.assertEqual(self.c["BHAVA_REL_S22"], {"9": ["S22 p.25", ["Younger brother's wife", "Wife's younger sibling"]]})


@needs_browser
class BhavaOnThePage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = run_page("""
            await setBirth('1990-05-01', '10:10');
            await pickCity('Bengaluru');
            await generate();
            return await page.evaluate(() => {
              const body = document.getElementById('bhavaBody');
              const first = body.querySelector('table');
              const kar = [...first.querySelectorAll('tbody tr')].map(tr => tr.cells[5].textContent);
              const rel = [...body.querySelectorAll('table')[1].querySelectorAll('tbody tr')].map(tr => tr.cells[1].textContent);
              const slides = [...body.querySelectorAll('details.bhava-slides')];
              return {kar, rel, slides: slides.map(d => d.querySelector('summary').textContent),
                      open: slides.map(d => d.open), text: body.innerText, slideText: slides.map(d => d.textContent)};
            });
        """)

    def test_her_other_karakas_beside_each_house(self):
        k = self.r["kar"]
        self.assertTrue(k[1].startswith("Jupiter"), k[1])
        self.assertIn("also Mercury (speech)", k[1])
        self.assertIn("also Mercury (writing)", k[2])
        self.assertIn("Mercury (education)", k[3])
        for p in ("Sun", "Jupiter", "Mercury"):
            self.assertIn(p, k[9].split("also")[1])
        self.assertIn("Jupiter", k[10].split("also")[1])
        self.assertNotIn("also", k[0])
        self.assertNotIn("also", k[6])

    def test_her_bhava_karaka_list_and_the_9th_relations(self):
        self.assertIn("S21 p.45", self.r["text"])
        self.assertIn("Saturn: 6th, 8th, 10th, 12th", self.r["text"])
        self.assertIn("Younger brother's wife", self.r["rel"][8])
        self.assertIn("S22 p.25", self.r["rel"][8])

    def test_her_pages_per_house_closed(self):
        self.assertEqual(len(self.r["slides"]), 12)
        self.assertFalse(any(self.r["open"]))
        self.assertIn("2nd house", self.r["slides"][1])
        self.assertIn("Second House of horoscope actually shows what is valuable", self.r["slideText"][1])
        self.assertIn("S21 p.18", self.r["slideText"][1])


if __name__ == "__main__":
    unittest.main()
