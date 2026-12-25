# Audit: the 16 earlier-session decks against the website

> **Status, 24 Dec 2026: every item below has been added to the page** (main at 60b4e22; see "Her earlier sessions'
> slides" in `session23-master-workbook.md`). Two things differ from section 5 below. The nakshatra fields, the rasi
> traits and the bhava karakas went into the page's `EARLY-DECKS` block rather than the workbook: it survives
> `publish.bat`, and the workbook's Nakshatra Detail columns could not be confirmed from here. Only the Sun's diseases
> needed a workbook patch (`patch_master_workbook.py`, Planet Profile W5). And one correction to section 3 G: the page
> already gave her Janma tara remedy (pumpkin, leafy vegetable) as a general note; her Vipat, Pratyak and Naidhana
> remedies were the ones missing.

**Date:** 24 Dec 2026. **Site checked:** main at d427e72 (the live site).

**Decks checked:** Sessions 5, 6, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 25 and 26. That is 539 pages.

## 1. How the check was done

1. **Text.** I took the text from every page. 136 pages are pictures with little or no text, so I read them with OCR. The 27 nakṣatra cards were read field by field.
2. **Automatic match.** I matched every bullet and sentence (3,163 items) against the site:
   - `index.html`;
   - `session23_rules.json`;
   - the class-text files.
3. **Manual review.** Wherever an item did not match, I searched the site by topic. The site often uses different words from the slide, so an item counts as missing only if its content is not on the site.
4. **What is left out of this list:**
   - title slides;
   - revision quizzes (S12 pp.14–19);
   - teaching aids: the "railway station" picture of rāśis and planets (S06 p.2), the Divya Chakshu sign numbering and the linear and angular measures (S16 pp.12–13).

## 2. Result per session

| Session (date) | Topic | On the site? | Missing |
|---|---|---|---|
| S05 (7 May) | Rāśi traits, Tulā → Mīna | Mostly | 11 of 60 traits; tip of the day |
| S06 (14 May) | The Sun, opposite rāśis, combustion, Sthāna Bala | Mostly | Avasthā names in Sthāna Bala; Saṅkramaṇa; the Sun's diseases; tip |
| S12 (18 Jul) | Friendships, classification, retrograde, Jyotirliṅgas, birthday | Mostly | Team A/B observations; Sapta Chiranjīvī śloka text |
| S13 (23 Jul) | Rāhu and Ketu | Mostly | Svarbhānu story; "More info" pages; 3 of 9 common traits |
| S14 (31 Jul) | Rāhu combinations, remedies, face map | Mostly | "Utilisation of planets"; 3 general Rāhu remedies |
| S15 (6 Aug) | Ketu combinations, remedies, Kāla Sarpa, Rāhu Kāla | Mostly | Sarpa doṣa symptoms; Rāhu Kāla memory sentence; tip |
| S16–S20 (13 Aug–10 Sep) | The 27 nakṣatras, Abhijit, groups, Tārā Bala | **Partly** | 63 nakṣatra-card fields; characteristics shortened; Utility of nakṣatras; 3 of 4 Tārā doṣa remedies; 2 tips |
| S21–S22 (24 Sep, 1 Oct) | Lagna and the 12 bhāvas | Mostly (shortened) | Several Bhāva kārakas; 2 relations of the 9th; tip of S22 |
| S23 (8 Oct) | Classes of bhāvas, the Sun in the 12 houses | Yes | Tip only |
| S25 (29 Oct) | Mercury and Jupiter in the 12 houses | Yes | — |
| S26 (4 Nov) | Venus and Saturn in the 12 houses | Yes | — |

## 3. What is missing, in detail

### A. Tips of the day: 7 of the 9 in these decks are missing

The S12 birthday tip is on the site (Predictive & Remedies → "Jyothirlingas & Birthday Observance"). The S21 tip was added today. These seven are missing:

| Deck, page | Tip |
|---|---|
| S05 p.8 | For a good relationship between husband and wife: never keep religious books in the bedroom; never use a black bedsheet; never keep electronic items under the bed; don't keep a picture of the Taj Mahal; the bed should never reflect in a mirror. |
| S06 p.33 | Sun = father + confidence + punctuality + health. Take care of your father: it improves your confidence. Being punctual makes the Sun strong. Chant the Sun's bījākṣarī for health. Waking up early makes the Sun strong. |
| S15 p.27 | Never keep broken items in the house (Ketu). Never quarrel with an astrologer, barber, lawyer, tailor or cobbler (all Ketu). Never invite a sanyāsi home: go to them and serve them. Keep a peacock feather to reduce Ketu's ill effects. |
| S19 p.48 | To enhance your luck, carry a picture of your janma nakṣatra's symbol (e.g. Maghā → a throne). |
| S20 p.33 | Looking at this picture (Aśvinī) helps healing; taking medicine from the hands of an Aśvinī-born person speeds recovery. |
| S22 p.45 | For fulfilment of desires: gift a watch or a pen to your father or guru; gift a bell to a temple priest (11th = 3rd from the 9th). |
| S23 p.43 | For continuous humiliation, disrespect, disappointment or chronic disease (8th-house matters in force): do pāda pūjā to your father or a guru/sanyāsi and sprinkle the water on your head; donate pādukās to a guru/sanyāsi. |

### B. Nakṣatra cards (S16–S20): 63 fields missing

Each card has 12 fields: Deity, Symbol, Planet, Purushartha, Gana, Varna, Element, TriMurthi, Animal, Bird, Tree and Sound.

- **On the site for all 27:** Deity, Symbol, Planet, Gana and Sound (the naming syllables). Purushartha is on the site for all 27; Animal for 26 (all but Mṛgaśirā).
- **Complete or nearly complete:** the cards for Aśvinī to Hasta (the first 13).
- **Mostly missing:** Varna, Element, Bird and Tree for Citrā to Revatī.

| Nakṣatra (deck, page) | Missing on the site | Slide value (OCR) |
|---|---|---|
| Ashwini (S16 p.22) | Tree | Tree: Poison Nut Tree |
| Bharani (S16 p.29) | Trimurti | read from the slide |
| Rohini (S16 p.41) | Varna, Trimurti | read from the slide |
| Mrigashira (S16 p.48) | Trimurti, Animal (yoni), Bird, Tree | read from the slide |
| Ardra (S17 p.6) | Bird | Black Andril |
| Ashlesha (S17 p.21) | Bird | Spotted Owlet |
| Chitra (S18 p.6) | Varna, Element, Bird, Tree | Farmer/Servant; Agni (Fire); Heron; Bilva (Golden Apple) |
| Swati (S18 p.12) | Varna, Element, Bird, Tree | Butcher; Agni (Fire); Pigeon; Queen's Flower, Arjun |
| Vishakha (S18 p.17) | Element, Bird, Tree | Agni (Fire); Red-tailed Hawk; Nagkesar or Wood Apple |
| Anuradha (S18 p.23) | Varna, Element, Bird, Tree | read from the slide |
| Jyeshtha (S18 p.30) | Varna, Element | Farmer (Servant); Vayu (Air) |
| Mula (S18 p.38) | Varna, Element, Bird, Tree | Butcher; Vayu (Air); Red Vulture; Salai, Black Dammar |
| Purva Ashadha (S19 p.9) | Varna, Element, Bird, Tree | Brahmin (Priest); Vayu (Air); Stork; Phanus/Jackfruit |
| Uttara Ashadha (S19 p.16) | Varna, Element, Bird, Tree | Kshatriya (Warrior); Vayu (Air); Stork; Phanus/Jackfruit |
| Shravana (S19 p.24) | Varna, Element, Bird, Tree | Mleccha (Outcaste); Vayu (Air); Sarus Crane; Swallow Wort (Milkweed) |
| Dhanishta (S19 p.32) | Varna, Element, Bird, Tree | Farmer (Servant); Aakash (Ether); Peacock; Shamee (Indian Mesquite) |
| Shatabhisha (S19 p.40) | Varna, Element, Bird, Tree | Butcher; Aakash (Ether); Raven; Kadamba |
| Purva Bhadrapada (S19 p.47) | Varna, Element, Bird, Tree | Brahmin (Priest); Aakash (Ether); Avocet; Pichamanda, Mango |
| Uttara Bhadrapada (S20 p.10) | Varna, Element, Bird, Tree | Kshatriya (Warrior); Aakash (Ether); Kottan (Owl); Neem |
| Revati (S20 p.18) | Varna, Element, Bird, Tree | read from the slide |

Where the site and a card both have a field, three values differ:

| Nakṣatra | Field | Card | Site |
|---|---|---|---|
| Puṣya | Bird | Sea Crow | Crow |
| Āśleṣā | Tree | Alexandrian Laurel | Nagakesar (champak) |
| Hasta | Tree | Hog Plum, Jaai | Jasmine (Jaai) |

Other differences are only spelling, for example "Apah (Water)" on the cards and "Jala (Water)" on the site.

**Characteristics.** Each nakṣatra has 4 to 7 pages of characteristics in the decks. The site gives one paragraph per nakṣatra (about 350 characters), so most of the detail is not on the site.

### C. Rāśi traits (S05): 11 of 60 missing

| Rāśi | Missing traits |
|---|---|
| Tulā | Charming; Foresight and planning; Good advice givers |
| Vṛścika | Penetrating gaze; Fears & phobias |
| Dhanus | Good nature; Idealistic |
| Makara | Systematical; Stress |
| Kumbha | Original thinking |
| Mīna | Big change |

### D. The Sun, Sthāna Bala and Saṅkramaṇa (S06)

- **Avasthā names (p.31).** The site shows the percentages (100 / 75 / 50 / 25 / 12.5 / 0) but not the avasthā names:
  - Exalted: Garvita (proud);
  - Moolatrikona: Deepta (bright);
  - Own house: Swastha (content);
  - Friend's house: Mudita (delighted);
  - Neutral house: Shantha (peaceful);
  - Enemy's house: Dukhita (sad);
  - Debilitated: Deena (distressed);
  - Suṣupti (sleeping) also appears on the slide; the OCR does not show which row it belongs to, so read it from p.31.

  This is her PDF, so it falls under your ruling to retain it.
- **Saṅkramaṇa (pp.19–20, 32).** These parts are missing:
  - the day the Sun enters a new rāśi is Saṅkramaṇa, and no auspicious event (marriage, upanayana, nāmakaraṇa) is fixed on it;
  - the solar month takes the Sun's rāśi (e.g. Vṛṣabha Māsa);
  - the approximate dates of the Sun's ingress into each rāśi.

  Uttarāyaṇa and Dakṣiṇāyana are already on the site.
- **The Sun's diseases (p.10).** "Eyesight, migraine, heart disease, sunstroke, fever" is missing. The rest of the Sun's kārakatvas on pp.9–11 are on the site.

### E. Friendships and other Session 12 items

- **Team A/B observations (p.3):**
  - the Moon is the only planet with no enemies;
  - Jupiter is nobody's enemy;
  - the Sun and Venus are mutual enemies;
  - father–son pairs: Sun → Saturn, Moon → Mercury.
- **Sapta Chiranjīvī śloka (p.21).** The seven names are on the site, but the śloka text is not.

### F. Rāhu, Ketu and Kāla Sarpa (S13–S15)

1. **Svarbhānu story (S13 p.3).** How Rāhu and Ketu came to be: the Samudra manthana, Mohini and Svarbhānu.
2. **"More info on Rāhu and Ketu" (S13 pp.16–17):**
   - Rāhu: anything glittering or artificial; noisy worship; money-lending; tantric pūjā; diseases found by X-ray or scan; sudden wealth; Unani medicine.
   - Ketu: minute nerves; diseases found with a tube (endoscopy); darbe; the court; stitching and weaving places (Ketu = net); Siddha medicine; virakti; silent pūjā, yoga and meditation.
3. **Common traits (S13 p.21, S15 p.15).** These three are missing:
   - if Rāhu connects to a planet, Ketu does not connect to the same planet;
   - Rāhu and Ketu do no harm if work related to the connected planet's kārakatvas is done;
   - retrograde planets are not harmed by Rāhu or Ketu.
4. **General Rāhu remedies (S14 p.20).** Three are missing:
   - visit a dargah once;
   - donate cigarettes to smokers, only once;
   - donate a white LED light to poor people.
5. **"Utilisation of planets" (S14 p.22).** If you surrender to the planets according to their kārakatvas, they do no harm; the chart is an indication, which free will can change; do parihāras for the troubling planet.
6. **Symptoms of Sarpa doṣa (S15 p.21).** Hair in your food (Ketu) while eating (Rāhu); going to the toilet while eating: Rāhu and Ketu activities done at the same time.
7. **Easy way to remember Rāhu Kāla (S15 p.26).** "Mother Saw Father Wearing The Turban Suddenly", and the day divided into 8 parts. The site works Rāhu Kāla out but does not give the memory sentence.

### G. Nakṣatras: other missing items (S16, S20)

- **Utility of nakṣatras (S16 p.10).** Muhūrta and Tārā Bala, marriage matching, naming a child, and Vimśottarī daśā all come from the janma nakṣatra.
- **Remedies for Tārā doṣa (S20 p.31).** The site gives only Vipat's remedy (jaggery, yellow pumpkin, leafy vegetable). These are missing:
  - Janma: śāka dāna;
  - Pratyak: salt dāna;
  - Naidhana: avoid; if it cannot be avoided, donate sesame with gold.

### H. Bhāvas (S21–S22)

**Bhāva kārakas.** The site's Bhāvas tab lists 1–2 kārakas per house. It is missing:

| House | Kāraka missing on the site | Source |
|---|---|---|
| 2nd | Mercury (speech) | S22 table |
| 3rd | Mercury (writing) | S22 table |
| 4th | Mercury (education) | S21 p.45 and S22 |
| 10th | Sun, Jupiter, Mercury | S21 p.45 |
| 11th | Jupiter | S21 p.45 |

**Relations of the 9th.** "Younger brother's wife" and "wife's younger sibling" (S22 p.25) are missing.

**The rest.** The numbered lists for each house (S21 pp.11–44, S22 pp.6–43) appear on the site as one summary line per house. Most points are covered there, but in shorter form.

### I. Sessions 23, 25 and 26

Complete, apart from the S23 tip above.

## 4. How these were missed

1. **Sessions 5–22 were never processed page by page.** Their content reached the site only through your master workbook (`Classification_for_Horoscope_Analysis_v7_1.xlsx`). On your PC, `scripts/build_data.py` writes these blocks of `index.html` from the workbook:

   | Block in `index.html` | Content |
   |---|---|
   | `DATA` | the rāśis and their traits |
   | `NAKSHATRA` | the cards and characteristics |
   | `BHAVA` | Bhava Info |
   | `PLANET-PROFILE` | Planet Profile |
   | `NODE-COMPARISON` | Rāhu and Ketu |
   | `FACE-MAPPING` | Face Mapping |

   The site therefore shows exactly what the workbook rows hold, and those rows were a shortened copy of the slides:
   - 7–9 traits where the slide has 10;
   - one paragraph where the slides have 4–7 pages;
   - one or two kārakas per bhāva.

   A cell left empty in the workbook (Tree and Bird for Citrā → Revatī) or a column that doesn't exist (avasthā names) never reached the site.
2. **Tips of the day had nowhere to go before November.** The "Tip" rows came in with the Session 23 module, and from then on each new deck's tip was added. Nobody went back through the earlier decks; this is why the S21 tip was missing until today.
3. **From Session 23 on, the work was done page by page.** Each deck and class transcript has its own texts file, with the source page on every row and tests that count the rows. That is why S23, S25 and S26 are complete.
4. **There was no deck-to-site check.** Gaps stayed silent. Earlier checks were made only when a question came up:
   - dignities and Sthāna Bala from "PPT 1 to 30";
   - the Sun's kārakatvas and Session 13's Rāhu/Ketu on 16 Dec;
   - the S21 tip today.
5. **Picture-only slides.** The nakṣatra cards, the Rāhu Kāla memory sentence and the Sarpa doṣa symptoms are images. They have no text to copy, so they were not transcribed.

## 5. How the gaps can be closed

| Items | Route |
|---|---|
| Tips (A) | Tip rows in `S23_Remedies`, the same way as the S21 tip today (a new step in the release chain; `--install` puts them in your workbook) |
| Nakṣatra fields (B), rāśi traits (C), Bhāva kārakas (H) | These blocks come from your workbook, so they must go into the workbook, or `publish.bat` would overwrite them. Use `patch_master_workbook.py`, as for the Planet Profile on 16 Dec. |
| Avasthā names, Saṅkramaṇa, Rāhu/Ketu notes, Tārā doṣa remedies, Rāhu Kāla sentence, Sarpa doṣa symptoms, Utility of nakṣatras, Session 12 observations (D–G) | Hand-written page sections, outside the generated blocks, so they can be added directly, with page tests |

**Sessions not attached** (1–4 and 7–11) could not be audited. Sessions 24 and 27–31 were processed page by page when they were taught.
