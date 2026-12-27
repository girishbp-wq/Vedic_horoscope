# Session 23 inside the master workbook

The Session 23 rules (the ten bhāva classes, the prediction layers, the daśā roles) live in
`Classification_for_Horoscope_Analysis_v7_1.xlsx`, on sheets whose names start with **`S23_`**.
`publish.bat` rebuilds the page from them exactly as it does for the rest of the workbook.

## Python on the PC
The scripts need Python 3. In a Command Prompt, `python --version` should print `Python 3.…`.
If it prints "Python was not found; run without arguments to install from the Microsoft Store", that is only
a Windows shortcut, not Python:
- if `py --version` prints `Python 3.…`, Python is installed but not on PATH. Type `py` instead of `python`
  in the commands below (`publish.bat` finds `py` by itself);
- otherwise install Python 3 from <https://www.python.org/downloads/>, tick **Add python.exe to PATH** on the
  installer's first screen, then open a new Command Prompt. `publish.bat` installs `openpyxl` the first time;
  to do it by hand run `python -m pip install openpyxl`.

## One-time set-up (on the PC that has the workbook)
1. Pull the latest `main` in GitHub Desktop.
2. Close the workbook in Excel.
3. In the repo folder run `python make_session23_xlsx.py --install`.
   It makes a backup in the `backups` folder (`…v7_1.before-session23-DATE_TIME.xlsx`, a new one every run),
   adds the `S23_` sheets, and leaves every other sheet as it was.
4. Open the workbook in Excel and save once (this stores the calculator's results).

Running `--install` again upgrades the `S23_` data sheets row by row and rebuilds the calculator sheets:
a row still as it was shipped takes the new text, a row **you edited is kept** (and listed under "Kept your edits"),
a shipped row you deleted stays deleted, rows new in the release are added, and rows you added stay where they were.
Running it twice changes nothing. A row listed under "Kept your edits" keeps your wording and so does **not** get the
release's new text — compare it with `session23_rules.json` and copy across what you want, or run `--install
--reset-data` to overwrite every data sheet from `session23_rules.json` (your edits are then only in the backup).

## One-time fixes from the October 2026 audit
1. Pull the latest `main` in GitHub Desktop and close the workbook in Excel.
2. Run `python patch_master_workbook.py` (add `--dry-run` first to see the list without saving).
   It backs the workbook up to `backups\`, then fixes the Analysis, Input and Tithi formulas and the data cells
   the audit found. A cell you changed since is **skipped** and listed — nothing of yours is overwritten.
3. Run `python make_session23_xlsx.py --install` again, so the `S23_` calculator sheets pick up the new
   "Node (no rulership)" label and the stricter sign drop-down (your `S23_` data sheets are kept).
4. Open the workbook in Excel, save once, close it, and run `publish.bat`. The page already carries the
   regenerated data, so this publish should report no changes (or only your own edits).

## Sessions 23 (2024 deck) to 27 — one-time update
1. Pull the latest `main` in GitHub Desktop and close the workbook in Excel.
2. Run `python patch_master_workbook.py`: house tables (hands, buttocks, calves and shins, the maternal grandmother,
   Saturn as a kāraka of the 12th) and the planets' natures (Session 26: the Sun a mild malefic, the Moon and
   Mercury natural benefics) and karakatwas. Cells you changed are skipped and listed.
3. Run `python make_session23_xlsx.py --install`. It upgrades your `S23_` data sheets as described above (the 96
   readings of the Moon, Mars, Mercury, Jupiter, Venus, Saturn, Rāhu and Ketu become the teacher's own text) and adds
   five sheets: `S23_BhavaNature`, `S23_AspectMeaning`, `S23_LifeAreas`, `S23_Conditions`, `S23_Remedies`.
4. Open the workbook in Excel, save once, close it, and run `publish.bat` — it should report no changes.

## Sessions 28-29 — one-time update
1. Pull the latest `main` in GitHub Desktop and close the workbook in Excel.
2. Run `python patch_master_workbook.py`: the 3rd house's wrist, and the planets' Session 28 karakatwas (Mars
   commanding and impatient, Jupiter satwik, Saturn traditional, Rāhu unconventional and dominating, Ketu critic and
   fault-finder, Venus kāraka for relationships, the Moon's emotional disturbance, and the "signifies" lists on
   `Planets`). Cells you changed are skipped and listed.
3. Run `python make_session23_xlsx.py --install`. It adds `S23_ChartReadings` and `S23_DegreeStages`, gives
   `S23_ClassRules` its `When` column (the Session 25 "malefic planets in Dusthana houses" line now shows only for a
   planet that is not weak), adds her Chart 3 lord-in-house rows and the Session 29 tip, and rebuilds the calculator
   sheets (strength, degree stage, her readings, the daśā down to Prāṇa). Rows you edited are kept and listed.
4. Open the workbook in Excel, save once, close it, and run `publish.bat` — it should report no changes.

## Bhāva by bhāva — one-time update
1. Pull the latest `main` in GitHub Desktop and close the workbook in Excel.
2. Run `python make_session23_xlsx.py --install`. No data sheet changes; it rebuilds the calculator sheets and adds
   `S23_Bhava_Calc`.
3. Open the workbook in Excel, save once, close it, and run `publish.bat` — it should report no changes.

## Session 24 class (22 Oct 2026) — one-time update
1. Pull the latest `main` in GitHub Desktop and close the workbook in Excel.
2. Run `python make_session23_xlsx.py --install`. It upgrades your `S23_` data sheets as described above:
   - `S23_GrahaInBhava`: the `Extra` cell of the Moon's and Mars's 24 rows gets the points she made in class
     (shown as "From the recording", like the Sun's). A row you edited is kept and listed.
   - `S23_Remedies`: three Moon rows (for an emotional mind), seven `Mars` rows and two `Kuja` rows are added.
   It also rebuilds the calculator sheets: `S23_Predict_Calc` and `S23_Bhava_Calc` gain a **Remedies** column.
3. Open the workbook in Excel, save once, close it, and run `publish.bat` — it should report no changes.

Her `Mars` remedies show for Mars in the 2nd, 7th, 8th or 12th house from the Lagna: on the Mars card (both views of
the Prediction), on `S23_Predict_Calc` and `S23_Bhava_Calc`, and in "Remedies to strengthen a graha". The two `Kuja`
rows ("For Kuja doṣa: …") show, with the `Mars` rows, only in the page's Kuja Doṣa section, and only when the doṣa is
present and not cancelled — so the card never lists a Kuja remedy for a doṣa the section has cancelled ("Remedies to
strengthen a graha" lists them under their own name, Kuja doṣa). Every row shows its source. A row you add on
`S23_Remedies` with topic `Mars` shows in all of these, one with topic `Kuja` with the Kuja rows, each with your source.
(Since the class of 29 Oct, below, a `Mars` row needs its Houses filled to show on the card.)

## Session 25 class (29 Oct 2026) — one-time update
1. Pull the latest `main` in GitHub Desktop and close the workbook in Excel.
2. Run `python make_session23_xlsx.py --install`. It upgrades your `S23_` data sheets as described above:
   - `S23_GrahaInBhava` gains two columns, **IfWeak** and **IfStrong** (one point per line, like `Extra`). Mercury's and
     Jupiter's 24 rows get the points she made in class: in `Extra` the points that hold whatever the planet's
     strength (Jupiter's "respect" line in the 2nd, 3rd, 5th, 7th, 9th and 10th), in `IfWeak` and `IfStrong` the
     ones for a weak or a strong planet. A row you edited is kept and listed.
   - `S23_Remedies` gains a **Houses** column: a comma list such as `2, 7, 8, 12`; blank means a general remedy.
     The `Mars` rows get `2, 7, 8, 12` — also a `Mars` row you edited or added before this release, which is what
     the page did for them. Her Mercury and Jupiter remedies by house, a general Mercury remedy and a `Kuja` row for
     a child are added.

   It also rebuilds the calculator sheets: `S23_Predict_Calc` gains **Overall strength**, **Stronger**, **Weaker**
   and **Her points by strength**, and its Remedies column now goes by Houses; `S23_Bhava_Calc` gains the same four.
3. Open the workbook in Excel, save once, close it, and run `publish.bat` — it should report no changes.

How the page and the calculator read them:
- **Remedies by house.** A remedy row shows on a planet's card (both views of the Prediction, `S23_Predict_Calc`
  and `S23_Bhava_Calc`) when its Topic is that planet and its Houses include the planet's house from the Lagna. A
  row with blank Houses is a general remedy: it shows only in "Remedies to strengthen a graha", where every row says
  the houses it is for. A row you add with topic `Venus` and Houses `6` shows for Venus in the 6th.
- **Strength.** The card shows two lines. **Strength (S29)** is the Session 29 word, unchanged; it still chooses
  Session 29's own texts (the lord-in-house rows, the class rule for a planet that is not weak, the life-area
  kārakas). **Overall, with the class of 29 Oct** adds her class: a planet is weak outright when the Session 29 word
  is weak or it sits with Saturn, Mars or Ketu; otherwise it is made stronger by a good sign (exalted,
  Mūlatrikoṇa, own or a friend's), by a Kendra or Trikoṇa, by a benefic with it (Jupiter, Venus, Mercury, the Moon)
  or aspecting it, and weaker by a duṣthāna (6, 8, 12) or a malefic's aspect (Sun, Mars, Saturn, Rāhu, Ketu) —
  strong, weak, mixed (both) or depends (neither). The line lists what made it so. For the Moon its pakṣa counts
  too (since 2 Nov 2026): waxing (Shukla Pakṣa) makes it stronger, waning (Kṛṣṇa Pakṣa) weaker.
- **Her points by strength.** `IfWeak` shows under "As Mercury is weak:" when the overall word is weak, `IfStrong`
  under "As Mercury is strong:" when it is strong; when it is mixed or depends both show, under "If Mercury is
  strong:" and "If Mercury is weak:".

## Classes of 4 and 12 Nov 2026 — one-time update
1. Pull the latest `main` in GitHub Desktop and close the workbook in Excel.
2. Run `python make_session23_xlsx.py --install`. It upgrades your `S23_` data sheets as described above:
   - `S23_GrahaInBhava`: Venus's and Saturn's 24 rows get her class points (`Extra`) and her points for a weak or a
     strong planet (`IfWeak`, `IfStrong`); Ketu's rows get her rule (the 1st) and her points for the 5th to 12th. A
     row you edited is kept and listed.
   - `S23_Remedies`: her Venus remedies (1st, 2nd, 6th, 8th, 11th), Saturn remedies (8th), Ketu remedies (general and
     5th to 12th), Rāhu remedies (general and 8th), and her answers as `Tip` rows.
   - `S23_GrahaPair` gains a **Relation** column: her line for two planets in one bhāva — friends "work together …
     easier and smoother", planets that are not friends are "two contrasting energies … some stress". It is filled
     from the natural friendships (Rāhu and Ketu have none, so their rows stay blank); you can edit it.

   It also rebuilds the calculator sheets: `S23_Bhava_Calc` shows the Relation of each pair of planets in the house.
3. Open the workbook in Excel, save once, close it, and run `publish.bat` — it should report no changes.

Two of her answers are rules, on the page, in Python and on the calculator:
- **Upachaya for malefics.** "For all the malefic planets, the Upachaya houses are good. 3, 6, 10, 11." A malefic
  (Saturn, Mars, Rāhu, Ketu, and the Sun as a mild malefic) in the 3rd, 6th, 10th or 11th now counts as stronger in
  the overall strength ("a malefic in an Upachaya (the 6th)"). The 6th is a duṣthāna too, so a malefic there is
  usually mixed.
- **Friends or not.** A conjunction shows the pair's Relation line under its reading.

The recording of the class of 12 Nov (Session 27) starts in the middle of Ketu in the 6th, so Rāhu and Ketu in the
1st to 5th are not in it; their slide text is on the cards as before. If you installed the release of 19 Nov, which
labelled that class's rows "Class 27, Nov 2026", `--install` gives them the date.

## Class of 19 Nov 2026 — one-time update
1. Pull the latest `main` in GitHub Desktop and close the workbook in Excel.
2. Run `python make_session23_xlsx.py --install`. It upgrades your `S23_` data sheets as described above:
   - `S23_BhavaLordIn`: nine rows from her worked examples of a lord in a bhāva (2nd lord in the 11th, 3rd lord in
     the 2nd, 5th and 10th, 4th, 7th and 10th lords in the 8th, 5th lord in the 11th, 12th lord in the 7th).
   - `S23_AspectMeaning`: her explanation in class follows the slides' line for Jupiter's 5th and 9th, Saturn's 3rd
     and 10th, and Mars's 4th and 8th aspects.
   - `S23_LifeAreas`: Marriage and Spouse takes **Jupiter** as the husband's karaka for a woman's chart (Parāśara,
     which the course follows; she noted that the Nāḍī system takes Mars). Kuja doṣa still reads Mars for both.
   - `S23_BhavaNature`: her line for a malefic in the 4th (time near water gives peace of mind).
   - `S23_GrahaPair`: her lines on the Moon with Saturn (melancholy) and Mars with Saturn (slow and fast pulling
     against each other) follow their Relation.
   - `S23_Remedies`: her answers as `Tip` rows.

   It also rebuilds the calculator sheets. A row you edited is kept and listed.
3. Open the workbook in Excel, save once, close it, and run `publish.bat` — it should report no changes.

Three of her rules are now part of every bhāva lord's placement line (the page, Python and the calculator):
- wherever the **Lagna lord** sits, that bhāva becomes important in the person's life — their focus goes there;
- wherever the **3rd lord** sits, in that area of life the person puts in effort;
- a lord in the **8th** makes its own bhāva "the source of tension" (the 7th lord in the 8th: the marriage).

The slides she used, "MASTER COPY - Session 28", are the Session 26 and 27 decks, which the app already holds.

## Supports and Pressure by the overall strength (24 Nov 2026) — one-time update
Supports and Pressure used to call a house's lord or kāraka "strong" or "weak" by Session 29's word alone, while the
planet's box shows its **overall** strength (the class of 29 Oct 2026). They could disagree: an exalted Sun with Mars
read "The 1st lord Sun is strong" under Supports and "weak" overall. Both lists now use the overall verdict — "The 1st
lord Sun is weak overall", "Karaka Sun is strong overall"; a mixed or "depends" verdict adds no line, as before.
Session 29's word still chooses which of her lord-in texts is shown. The page, Python and the calculator agree.

1. Pull the latest `main` in GitHub Desktop and close the workbook in Excel.
2. Run `python make_session23_xlsx.py --install`. No `S23_` data row changes; it rebuilds the calculator sheets, which
   gain a helper column "Overall (class 29 Oct)" on `S23_LifeArea_Calc` and `S23_Bhava_Calc`.
3. Open the workbook in Excel, save once, close it, and run `publish.bat` — it should report no changes.

## Class of 28 Nov 2026 — one-time update
In this class (Session 29) she read real charts bhāva by bhāva — the S27 chart's 4th and 7th, the Tula-Lagna chart
(S27 Chart 2) and her Chart 3 (S28) — then the assignment chart's Lagna. Her slides repeat the S27 and S28 decks the app
already holds; what is new is what she said.

1. Pull the latest `main` in GitHub Desktop and close the workbook in Excel.
2. Run `python make_session23_xlsx.py --install`. It upgrades your `S23_` data sheets:
   - `S23_GrahaInBhava`: her points after the points already there (Extra) for Ketu and Rāhu in the 1st, the Sun,
     Venus and Ketu in the 4th, Jupiter in the 3rd, Mars and the Sun in the 5th, Venus in the 6th, the Moon, Rāhu
     and Jupiter in the 7th, Saturn in the 9th and the Moon in the 12th;
   - `S23_BhavaLordIn`: her explanation of the 2nd lord in the 5th, the 6th lord in the 3rd and the 8th lord in the
     12th as new rows, and after the slides' text for the Lagna lord in the 12th, the 2nd lord in the 9th (Vāk
     siddhi), the 4th lord in the 7th, the 6th lord in the 6th, the 7th lord in the 10th and the 9th lord in the 5th;
   - `S23_AspectMeaning`: her meaning after Saturn's and Jupiter's aspects in general, and new rows for the aspects of
     Mars (a fall, a cut or a surgery), Rāhu, Ketu, the Moon and Venus;
   - `S23_ChartReadings`: 20 new readings of a planet in or aspecting a bhāva, a lord or a planet (Saturn, the Moon
     and Ketu on the Lagna; Mars and Rāhu on the 2nd; the handwriting from the 3rd; Venus, Jupiter and Rāhu on the
     4th; the Moon with Rāhu in the 7th; Saturn on the Moon, on Venus and on the Sun …), and her words after two;
   - `S23_GrahaPair`: her lines on the Moon with Rāhu, Jupiter with Rāhu (Guru Chaṇḍāla yoga) and the Sun with
     Saturn;
   - `S23_Remedies`: her answers as `Tip` rows — one bhāva at a time; a planet influences a house only by sitting in
     it or aspecting it; a house with no planet; the rāśi's karakatwas; the bhāva kāraka changes with the question;
     health from the 1st, 6th, 8th and 12th; a combust and a retrograde planet; the yogakāraka; Mandi; longevity.

   It also rebuilds the calculator sheets. A row you edited is kept and listed.
3. Open the workbook in Excel, save once, close it, and run `publish.bat` — it should report no changes.

One of her rules is now part of every bhāva lord's placement line (the page, Python and the calculator): wherever the
**8th lord** sits, that bhāva becomes the source of worry and tension (her Chart 3: the 8th lord in the 12th —
worry about expenditure). On the page her readings sit with her S28 example readings, under "Her example charts".

Not taken in: her answer that a Parivartana removes the effect of debilitation (a Q&A answer on strength, which your
ruling of 20 Nov 2026 leaves out), and the yogakāraka as a role in the Daśā section — she will teach the yogas in a
later class, so her line is a tip for now.

## Love marriage check (3 Dec 2026) — one-time update
Life areas → **Love marriage** now opens with a **Love marriage check**: each of her conditions marked met or not
met, with what the chart shows —
- **the 5th and the 7th linked (PAC)** — her main rule (S27 p.13): a lord in the other's house, an exchange, the
  lords together, or a lord aspecting the other house or lord;
- **Mercury and Ketu combined** (S27 p.13): together, or one aspecting the other;
- **Venus in the 7th** (class of 4 Nov 2026: "an early or a love marriage");

then **related signs in her texts** that hold: Venus's points when they speak of love (in the 8th, "a secret love
affair is possible"), Rāhu's or Ketu's points in the 7th on a spouse from another caste, culture or country, Rāhu
aspecting the 7th or with or aspecting its lord (her meaning of 28 Nov), the Lagna lord in the 5th (her rule of
19 Nov: the focus goes there), and a running daśā whose lords sit in or rule the 5th and the 7th (her tip of 12 Nov);
and one line: indicated by her main rule, or which of her other conditions hold, or none. The page, Python and the
calculator agree (`S23_LifeArea_Calc`, rows 202-232).

1. Pull the latest `main` in GitHub Desktop and close the workbook in Excel.
2. Run `python make_session23_xlsx.py --install`. No `S23_` data row changes; it rebuilds the calculator sheets.
3. Open the workbook in Excel, save once, close it, and run `publish.bat` — it should report no changes.

## Her yogas and Muhūrta of 2024 (7 Dec 2026) — one-time update
From her 2024 decks: the yogas of S29 (18/09/2024, pp.16-49) and S30 (25/09/2024, pp.2-57), and the Muhūrta of S31
(26/09/2024). S29's daśā pages and its strength page were in the app already.

**Yogas.** The report has a new **Yogas** tab (after Predictive & Remedies). It shows a card for each of her yogas
that the chart has: how it forms (which planets, in which houses), her rule and results, its **strength** (her S29
p.17: strong when its planets are strong, weak when they are weak, else mixed), **active now** when the running
Mahādaśā or Bhukti lord is one of its planets, and for Kemadruma what cancels it (S30 p.33). The others are listed
below, folded; the classical yoga list from before her classes stays at the end, folded too. Her 36 yogas: Gaja
Kesari, Budha Āditya, Chandra Maṅgala, Guru Chaṇḍāla, Mahā Bhāgya, Śubha and Pāpa Kartari, Amala, the five
Mahāpuruṣa (Ruchaka, Bhadra, Hamsa, Mālavya, Śaśa), Rāja, the three Viparīta Rāja (Harṣa, Sarala, Vimala), Simhāsana,
Vasumati, Chandrādhi, Lakṣmī, Dharma–Karmādhipati, Saraswatī, Kemadruma, Śakaṭa, Guru Maṅgala, Deha Kaṣṭa, Deha
Puṣṭi, Nīcha Bhaṅga, Akhaṇḍa Sāmrājya, and from the Sun and the Moon Veśi, Vāsi, Ubhayachari, Sunaphā, Anaphā and
Durudharā. Mahā Bhāgya needs the gender and whether the birth was by day: the page works that out from the sunrise
and sunset at the birth place. The page, Python (`bhava_rules.yogas`) and the calculator agree.

**Muhūrta** (page only — it needs the day's sky, which only the page computes, like the Tārā Bala and Muhūrta panes
before it). The Muhūrta pane now checks the day and place picked as the current location, read at sunrise: the tithi
with her group (Nanda, Bhadra, Jaya, Rikta, Poorna), its lord and uses and whether it suits a muhūrta; a **Kṣaya** or
**Vṛddhi** tithi (her examples of 4 Jan and 14 May 2021 come out as she gives them); the vāra (Wednesday to Friday
auspicious, Monday average); her notes on the day's star; Tārā bala; **Chandra bala** and **Chandrāṣṭama** from your
Janma Rāśi; and Uttarāyaṇa or Dakṣiṇāyana. Her rules follow in a folded "Her Muhūrta rules (S31, 26/09/2024)".

1. Pull the latest `main` in GitHub Desktop and close the workbook in Excel.
2. Run `python make_session23_xlsx.py --install`. It adds:
   - a new data sheet `S23_Yogas` (Key, Name, Group, Definition, Results, Source): a row per yoga — keep the Key as it
     is; edit the Name, Definition or Results and the page and calculator show your text — and her lines on yogas in
     general as `about` rows;
   - two `Tip` rows in `S23_Remedies`: the Chokkanāthaswāmy temple (S30 pp.58-59) and the Kubera mantra (S31 p.32);
   - a new calculator sheet `S23_Yoga_Calc`: for each yoga whether the chart has it, its planets, strength, whether
     it is active now and what cancels Kemadruma, next to her rule and results (the page also names the houses);
   - on `S23_Chart`, **Born by day? (yes / no / blank)** in B22, for Mahā Bhāgya Yoga.

   It also rebuilds the other calculator sheets. A row you edited is kept and listed.
3. Open the workbook in Excel, save once, close it, and run `publish.bat` — it should report no changes.

## Pañca Mahāpuruṣa Yoga as one entry (10 Dec 2026) — one-time update
Her S29 pp.38-39 as an entry of its own, **Pañca Mahāpuruṣa Yoga**, just before her five (Ruchaka, Bhadra, Hamsa,
Mālavya, Śaśa), which stay separate entries as before. It forms when any of the five forms — Mars, Mercury, Jupiter,
Venus or Saturn in its own or exaltation sign and in a Kendra from the Lagna (Graha + Rāśi + Bhāva) — and its card
names each one that forms, e.g. "Ruchaka Yoga: Mars in Makara (exaltation) in the 10th, a Kendra." Its strength is
strong when each of those planets is strong, weak when each is weak, else mixed; one of the five aspecting another
still counts against it (each is its own yoga — unlike Rāja Yoga, where two of its planets aspecting each other is
the yoga), so it reads the same as the five. When none forms it is listed under "Not in this chart" with the five.

1. Pull the latest `main` in GitHub Desktop and close the workbook in Excel.
2. Run `python make_session23_xlsx.py --install`. It adds one row to `S23_Yogas` (Key `pancha_mahapurusha`), before
   Ruchaka, and rebuilds `S23_Yoga_Calc` with a row for it. A row you edited is kept and listed.
3. Open the workbook in Excel, save once, close it, and run `publish.bat`.

## Her class of 10 Dec 2026 (Session 30) — one-time update
Her points from the class, in the page, Python and the workbook:
- **Mercury's combustion does not weaken it** — it is usually with the Sun. Mercury within 5° of the Sun is still
  listed as combust (the Combustion section says why it is the exception), but its Session 29 strength word no longer
  counts it (`S23_Predict_Calc`, and so its yogas: Budha Āditya with a close Mercury now reads by Mercury's sign).
- **A malefic with a yoga's planet reduces the yoga** — the Sun, Mars, Saturn or Ketu in the same sign as one of its
  planets turns that planet's "strong" into "mixed", and the card names it ("Jupiter is with Ketu."): her Hamsa with
  Ketu and Śaśa with the Sun. A malefic that forms the yoga itself does not count (Chandra Maṅgala's Mars), nor the
  Sun with Mercury; Rāhu already makes a planet weak (Session 29). It counts for the yogas only.
- **Her remedies**, on the card of each yoga that has them: for Pāpa Kartari, per hemmed house, strengthen the planets
  in it or its lord, and in the daśā or bhukti of a malefic on either side pray to Lord Śiva (Saturn), Lord
  Subrahmaṇya (Mars) or Goddess Durgā (Rāhu); Rāhu with a planet of the yoga — pray to Goddess Durgā; a weak Moon in
  the yoga — meditate, or chant Om Namaḥ Śivāya. She named no deity for the Sun or Ketu.
- **Kuja Doṣa is cancelled by Parivartana** — Mars in a sign whose lord sits in Mesha or Vṛścika (Mars's signs), so
  the two exchange signs. Her table's rules keep their numbers (1–6); this is **rule 7**, on the page's Kuja Doṣa
  section and on `Analysis` (row 92, with rules 2 and 4, and the verdict in B94).
- **A tip**: the Ayyappa vow (41 days of sādhana in black) is the one exception to not wearing black at a temple.

1. Pull the latest `main` in GitHub Desktop and close the workbook in Excel.
2. Run `python patch_master_workbook.py`: the Kuja Doṣa cells A92, B92, C92 and B94 of `Analysis` take rule 7 (cells
   fixed in October are updated too). A cell you changed is skipped and listed.
3. Run `python make_session23_xlsx.py --install`. It adds the Ayyappa `Tip` row to `S23_Remedies` (after the other
   tips) and rebuilds the calculator sheets: `S23_Yoga_Calc` gains **A malefic with it** and **Remedies** after
   "Kemadruma cancelled by" (her rule, results and source move two columns right) and a per-house Pāpa Kartari table
   below the per-graha table. A row you edited is kept and listed.
4. Open the workbook in Excel, save once, close it, and run `publish.bat` — it should report no changes.

## Daśā tables at every level (11 Dec 2026) — one-time update
The daśā can now be opened and closed at every level, on the page and in the workbook:
- **On the page** (Daśā–Bhukti): **Open to today** opens the running Bhukti down to today's Prāṇa; **Expand all to**
  Bhukti, Pratyantara or Sookshma opens every Mahādaśā to that level; **Collapse all** leaves the nine Mahādaśās.
  Each Mahādaśā has its own ▾ / ▸, and ⇊ on a row opens every level below it down to Prāṇa (Prāṇa for all 120
  years would be 59,049 rows, so it opens from a row or along today's path).
- **In the workbook**, a new calculator sheet **`S23_DashaTree_Calc`** lists every Mahādaśā, Bhukti, Pratyantara and
  Sookshma (7,380 rows) with its start, end, years and a "◀ now" mark on the running ones. The levels are Excel
  outline groups: the buttons **1 2 3 4** at the top left show the Mahādaśās, then their Bhuktis, Pratyantaras and
  Sookshmas, and **+ / −** beside a row opens or closes that one period. It opens at the Bhuktis. The Prāṇas of the
  running Sookshma stay on `S23_Dasha_Calc`.
- **In Python**, `dasha_tree(rules, dasha, depth)` lists the same periods in the same order (depth 1 Mahādaśā …
  5 Prāṇa; 4 by default).

1. Pull the latest `main` in GitHub Desktop and close the workbook in Excel.
2. Run `python make_session23_xlsx.py --install`. It rebuilds the calculator sheets and adds `S23_DashaTree_Calc`
   after `S23_Dasha_Calc`; no data sheet changes.
3. Open the workbook in Excel, save once, close it, and run `publish.bat` — it should report no changes.

## Troublesome daśās (13 Dec 2026) — one-time update
Counting the birth star as 1 (as Tārā Bala does), the **3rd, 5th and 7th stars** are the tārās Vipat (danger), Pratyak
(obstacles) and Vadha (destruction); the native struggles in the daśās of their lords. The stars' lords follow the daśā
order, so they are always the lords of the 3rd, 5th and 7th Mahādaśās from birth.
- **On the page** (Daśā–Bhukti), a section **Troublesome daśās — the 3rd, 5th and 7th stars** lists the three stars, their
  lords and the dates of those lords' Mahādaśās, then **Troublesome Bhuktis — the next 30 years**: every Bhukti of those
  lords, highlighted (*both*) when its Mahādaśā lord is one of them too. It needs only the Moon, not the Lagna. In the
  daśā tables a pink chip (*3rd star · Vipat* and so on) marks each Mahādaśā and Bhukti of those lords.
- **In the workbook**, `S23_Dasha_Calc` shows the three stars and their lords in D2:G5; column F of the Mahādaśā table and
  columns H–I of the Bhukti table mark the troublesome periods (pink when both lords are troublesome).
- **In Python**, `tara_lords(rules, nak_index)` gives the three stars and `tara_periods(rules, dasha, now, years=30)` the
  Bhuktis.

If you have not yet done the update of 11 Dec above, one `--install` covers both:
1. Pull the latest `main` in GitHub Desktop and close the workbook in Excel.
2. Run `python make_session23_xlsx.py --install`. It rebuilds the calculator sheets; no data sheet changes.
3. Open the workbook in Excel, save once, close it, and run `publish.bat` — it should report no changes.

## Divisional charts (15 Dec 2026) — one-time update
Parāśara's sixteen divisional charts (Ṣoḍaśavarga, Brihat Parashara Hora Shastra ch. 6): D1 Rāśi, D2 Horā, D3 Drekkāṇa,
D4 Chaturthāṁśa, D7 Saptāṁśa, D9 Navāṁśa, D10 Daśāṁśa, D12 Dvādaśāṁśa, D16 Ṣoḍaśāṁśa, D20 Viṁśāṁśa, D24
Chaturviṁśāṁśa, D27 Bhāṁśa, D30 Triṁśāṁśa, D40 Khavedāṁśa, D45 Akṣavedāṁśa and D60 Ṣaṣṭyāṁśa. Each splits a sign into N
parts and maps the part a graha (or the Lagna) is in to a sign; a point exactly on a division starts the next part
(3°20′ Aries is in the Taurus Navāṁśa). A varga gives a sign, not a degree; houses are whole signs from the varga's Lagna.
- **On the page**, a new top tab **Divisional Charts** (after Charts) opens on the Navāṁśa: sixteen buttons D1 … D60, the
  rule of the chosen chart, the chart itself (South or North Indian, the same switch as the Rāśi chart) and a table of
  all sixteen vargas for the Lagna and the nine grahas. Without a birth time there is no Lagna: the table lists the
  grahas and the charts are not drawn. The Lagna moves about 1° every 4 minutes, so the Navāṁśa Lagna changes about
  every 13 minutes of birth time and the Ṣaṣṭyāṁśa Lagna about every 2 — read the finer vargas only with a well-checked
  time.
- **In the workbook**, `S23_Chart` has a new input, **the Lagna's degree in C3** (yellow, 0 to under 30), next to the
  Lagna's sign; it is used only by the divisional charts. A new calculator sheet `S23_Varga_Calc` shows the sixteen
  vargas of the Lagna and the nine grahas (C4:R14), and the twelve houses of the chart picked in B2 (D9 to start).
- **In Python**, `varga.py`: `varga_sign(longitude, n)`, `varga_chart(longitudes, n)` and `all_vargas(longitudes)`;
  `python varga.py 123.5` prints the sixteen signs of a longitude.

To update:
1. Pull the latest `main` in GitHub Desktop and close the workbook in Excel.
2. Run `python make_session23_xlsx.py --install`. It rebuilds the calculator sheets (S23_Chart included, so enter your
   chart again, now with the Lagna's degree in C3); no data sheet changes.
3. Open the workbook in Excel, save once, close it, and run `publish.bat` — it should report no changes.

## Planet profiles, star lords and sub lords (16 Dec 2026) — one-time update
- **The Sun's kārakatwas** from her slides (PPT 1 to 30, pp. 120–122) — portfolio King, tatwa Agni, guna Sathwa, varna
  Kshatriya, colour Orange / Red, metal Copper, grain Wheat, gem Ruby, devatha Lord Shiva, taste Pungent, flower Lotus,
  direction East, letters (the vowels), education, season, gender, shape, pārāyaṇa, plants, months of pregnancy,
  spices, household articles, animals, places and his beejākṣari; the 1st son joins his relations.
- **Rahu and Ketu** in the Planet Profile: the cells that read "(later session)" or were empty now carry what the
  workbook's own Node Comparison (Session 13) and her p. 261 give — grandparents, profession, body parts, doṣa,
  diseases, nature (natural malefics, chāyā grahas), avatar, birthday, gothra, consort, number, portfolio, tatwa, guna,
  colour, metal, grain, gem, deity, taste, aspect, direction, gender, pārāyaṇa, household articles, animals, places,
  beejākṣari. What a node does not have (deep degrees, soul/mind/body, reputation) reads "— (chāyā graha)"; Ketu's
  vehicle, not stated in Session 13, stays as it is. On the page, the Graha Attributes table now has Ketu's gothra
  (Jaimini), avatar (Matsya) and birthday.
- **Star lord and sub lord (KP).** Graha Placements gains a **Star · Sub lord** column; the Janma Nakṣatra table gives
  the Moon's sub lord; the reference table of the 27 nakṣatras says where each lies (for example Krittika: Mesha
  26°40′ – Vrishaba 10°00′). Each nakṣatra's nine subs run in the daśā order from its own star lord, each in
  proportion to that lord's years (years ÷ 120 × 13°20′). Sub lords are a Krishnamurti Paddhati idea, not in her
  sessions 1–30.
- **In the workbook**, `S23_Chart` columns **I–M** show the nakṣatra, pada, star lord, sub lord and Navāṁśa (D9) of the
  Lagna (row 3) and the nine grahas; `S23_Ref_Calc` holds the daśā years the sub lords are counted from.
- **In Python**, `nakshatra.py`: `nakshatra(longitude)` gives the name, pada, star lord and sub lord;
  `python nakshatra.py 128.5` prints them.
- **A point exactly on a division** (the first point of a nakṣatra, pada or sub) now belongs to that part on the page,
  in Python and in the workbook (`S23_Chart` and `S23_Dasha_Calc`), as for the vargas. Before, rounding put many of
  them in the part before: 20°00′ Mesha read Bharani pada 2 (it is pada 3), 0°00′ Vrishabha Krittika pada 1 (pada 2),
  and a Moon typed at 23°20′ Vrishabha read Rohini, so the daśā began with the Moon's instead of Mars's.

To update — **in this order**, so that the publish keeps the Sun's and the nodes' new profiles:
1. Pull the latest `main` in GitHub Desktop and close the workbook in Excel.
2. Run `python patch_master_workbook.py`. It copies the workbook to `backups` first and fills only cells that are still
   empty or read "(later session)"; a cell you have written yourself is listed as "skipped" and left alone.
3. Run `python make_session23_xlsx.py --install` (it rebuilds the calculator sheets, `S23_Chart` included — enter your
   chart again).
4. Open the workbook in Excel, save once, close it, and run `publish.bat`. If publish runs before step 2, it rebuilds
   the page's planet profiles from the unpatched workbook and the Sun's and the nodes' new entries disappear from the
   site until the patch is run.

## Her class of 17 Dec 2026 (Session 31) — one-time update
Her last class: the yogas of her 2024 Session 30 deck again, and the Yoga Kāraka. The deck's pages are pictures; their
text was read by OCR and checked against the transcript. In the page, Python and the workbook:
- **Chandrādhi Yoga needs all three benefics** — Jupiter, Venus and Mercury each in the 6th, 7th or 8th from the
  Moon (her answer to a student's chart: one or two of them there do not form it).
- **Sarasvatī Yoga, her two ways** — all three in Kendras or Trikoṇas (Jupiter's sign then decides only how strong it
  is); or with the 2nd house among their places, when Jupiter is in its own, exaltation or a friend's sign.
- **Viparīta Rāja Yoga as one entry**, before her three: the 6th, 8th and 12th lords connected in any way — one in
  another's house (Harṣa, Sarala, Vimala), two together, in each other's signs, or one aspecting the other.
- **Nīca Bhaṅga by Parivartana** — a debilitated planet and its dispositor in each other's signs (her charts: Mercury
  with Jupiter, Mars with the Moon).
- **Yoga Kāraka**, a new entry: the lord of a Kendra (4th, 7th, 10th) and a Trikoṇa (5th, 9th) — only Vṛṣabha and Tulā
  (Saturn), Karkataka and Siṁha (Mars), Makara and Kumbha (Venus) have one; it is active in its daśā or bhukti.
- **A retrograde planet gives the yoga's results in instalments** — a new line on the card (`Retrograde` column on
  `S23_Yoga_Calc`, from the Retrograde column of `S23_Chart`; not for Rāhu and Ketu, always retrograde).
- On the cards: **Dharma Karmādhipati** with both lords in the 10th is its most powerful form; **Deha Kaṣṭa** names
  the malefics aspecting the Lagna (her chart: a strong Deha Kaṣṭa); her **remedy for a Kemadruma that is not
  cancelled** — Abhiṣeka to Lord Śiva, or chant Om Namaḥ Śivāya; and **Śakaṭa's use** — the Moon 6th from Jupiter for
  medicine or law, 8th for research, 12th for spirituality or psychology.
- **Her lines on yogas**: read a yoga in three steps (formed? how strong? when does it act?); a retrograde planet's
  instalments; turning a negative yoga to use. **Her tips**: in transit a combination acts only for a while — the
  Bhukti lord gives the major result first, then the Mahādaśā lord, then the transit (also on the Transit tab); the
  twelve squares at the Chokkanāthaswāmy temple; marriage matching — show the charts to a good astrologer.
- **Transit, Tārā Bala, Rāhu Kaalam and Muhūrta are main tabs** of the report now, after Yogas; Predictive & Remedies
  keeps Rahu/Ketu Combos, Kaala Sarpa, Remedies and Ashtakavarga.

To update:
1. Pull the latest `main` in GitHub Desktop and close the workbook in Excel.
2. Run `python make_session23_xlsx.py --install`. It adds two rows to `S23_Yogas` (`viparita_raja` after `raja`,
   `yoga_karaka` last), three lines on yogas in general and three `Tip` rows to `S23_Remedies`, takes her new rule for
   Chandrādhi, Sarasvatī and Nīca Bhaṅga, and rebuilds the calculator sheets (`S23_Yoga_Calc` gains the
   **Retrograde** column after "A malefic with it"; `S23_Chart` too — enter your chart again). A row you edited is kept
   and listed.
3. Open the workbook in Excel, save once, close it, and run `publish.bat`. If you publish before step 2, publish stops
   with "no row for the yoga viparita_raja" (and yoga_karaka) and nothing is changed — run step 2, then publish.

## Vāsi Yoga (ruling of 19 Dec 2026) — one-time update
Vāsi Yoga no longer forms when the **Moon, Rāhu or Ketu** is in the 12th house from the Sun, even with another planet
there — her words "the Moon, Rāhu and Ketu should not occupy" it, read strictly, for Vāsi only. Veśi and Ubhayacarī stay
as they were (her chart of 17 Dec 2026: Ketu beside the Sun still forms Ubhayacarī, reduced). The page, Python and
`S23_Yoga_Calc` agree; `S23_Yogas` gives the new rule.

To update: pull, close the workbook, run `python make_session23_xlsx.py --install` (it updates the Vāsi row of
`S23_Yogas` — a row you edited is kept and listed — and rebuilds the calculator sheets), save in Excel, close, and run
`publish.bat`.

## `--install` keeps your chart (19 Dec 2026)
From now on `python make_session23_xlsx.py --install` keeps the chart typed on `S23_Chart` — the Lagna and its degree,
each graha's sign, degree and Retrograde mark, Born, Now (if you froze it), Gender and Born by day — and puts it back
after it rebuilds the calculator sheets; it prints "S23_Chart: your chart was kept". A value the sheet does not accept
(a sign that is not one of the drop-down names, a degree of 30 or more) is left out and named, and the sample value
stands there: type yours again. The steps above that say "enter your chart again" were written before this — it is
no longer needed.

## Her Session 21 tip (24 Dec 2026) — one-time update
Her tip of the day from Session 21 — receive an item or cash from a person with Venus in the 3rd house (it increases
in your life), and blessings from a person with Jupiter in the 3rd (you will achieve success) — is the last of the
**Tips of the day** in the Mantras tab, with the source "S21 tip of the day".

To update: pull, close the workbook, run `python make_session23_xlsx.py --install` (it adds the `Tip` row to
`S23_Remedies`, after the other tips, and keeps your chart on `S23_Chart`), save in Excel, close, and run `publish.bat`.

## Her earlier sessions' slides (audit of 24 Dec 2026) — one-time update
The audit of the decks of Sessions 5–26 found what the page lacked from Sessions 5–23. Every item names its deck page.
- **Tips of the day:** her seven tips the page did not have follow the other tips in the Mantras tab: S5 p.8
  (husband and wife), S6 p.33 (the Sun), S15 p.27 (Ketu), S19 p.48 (your nakṣatra's symbol), S20 p.33 (healing), S22
  p.45 (desires) and S23 p.43 (pāda pūjā). They are `Tip` rows of `S23_Remedies`.
- **Nakṣatras (Sessions 16–20):** her 27 nakṣatra cards fill the fields of the Janma nakṣatra's Full specification
  that the workbook's Nakshatra Detail leaves empty (Varna, Element, Bird and Tree for Chitra to Revati, and others),
  tagged "her card"; where her card's word differs from the workbook's (Pushya's bird, Ashlesha's and Hasta's trees,
  Purva Phalguni's and Revati's symbols) hers is shown beside it. Her characteristics pages, page by page, are in
  "Her slides on …" under it, with what the nakṣatra is used for (S16 p.10).
- **Tārā Bala tab:** her remedy for each bad tārā (S20 p.31).
- **Rāśis, the Sun, Session 12:** her Session 5 traits of Tulā to Mīna in the Lagna and Janma Rāśi descriptions; the
  avasthā of each Sthāna Bala tier (S6 p.31); Saṅkramaṇa in the Muhūrta tab — her rule, the solar month now and at
  birth, the Sun's next entry and her dates (S6 pp.19–20, 32); the Sun's diseases in the Planet Profile (S6 p.10);
  the planets in two teams (S12 p.3) and the Sapta Chiranjeevi śloka (S12 p.21).
- **Rāhu and Ketu:** with the Rāhu/Ketu comparison, her story, "More info", her nine common traits and her note on
  retrograde planets (S13, S15 p.15); Sarpa doṣa symptoms in Kaala Sarpa (S15 p.21); Utilisation of planets and her
  other Rāhu remedies in Remedies (S14 pp.20, 22); her sentence for Rāhu Kāla in the Rāhu Kaalam tab (S15 p.26).
- **Bhāvas:** beside each house's kāraka, her other kārakas from the Session 22 tables and S21 p.45 (the analysis
  keeps the workbook's); the 9th's two relations (S22 p.25); and her pages on each bhāva (S21–S22) in closed panels.

All but the tips and the Sun's diseases are in the `EARLY-DECKS` block of `index.html`, which `publish.bat` does not
rebuild: nothing in the workbook is needed for them, and nothing of the workbook is changed by them (the page fills
only what the workbook leaves empty and shows her word beside the workbook's where they differ).

To update: pull, close the workbook, run `python make_session23_xlsx.py --install` (it adds the seven `Tip` rows and
keeps your chart), then `python patch_master_workbook.py` (it adds the Sun's diseases to the Sun's General Health
Indicator in Planet Profile; without it `publish.bat` would rebuild the Sun's profile without them), save in Excel,
close, and run `publish.bat`.

## The "Data Validation extension" warning
`publish.bat` and `--install` read the workbook with openpyxl, which cannot read a drop-down whose list sits on another
sheet (Excel saves those in a newer form) and prints "Data Validation extension is not supported and will be removed".
Since 20 Nov 2026 the `S23_` drop-downs list cells on their own sheet (hidden columns `S23_Chart!H` and
`S23_LifeArea_Calc!BW`), so after the next `--install`, then a save in Excel, they no longer cause it.

If `publish.bat` still prints the warning after that, one of your own sheets has such a drop-down. `publish.bat` only
reads, so nothing is lost there, but `--install` saves the workbook and would drop that drop-down: check your sheets
after an install, and copy it back from the copy in `backups\` if it went.

## Every day
Edit a text or rule on an `S23_` data sheet, save, close Excel, double-click `publish.bat`.
It checks that the folder is on `main` and pulls it, runs `scripts\build_data.py`, then `build_session23.py`
(which rewrites `session23_rules.json` and the `SESSION23-DATA` block of `index.html`), commits only those two
files and pushes. If a push failed earlier, running it again pushes the waiting commit.
When the rebuilt page differs from the one on GitHub, the build date the page shows ("build 2026-10-11 · …")
is set to today with the note "workbook update"; a publish with no changes leaves it as it was.

`build_session23.py` checks every `S23_` cell the page relies on (planet and class names, house numbers 1–12,
statuses, one row per graha × house and per graha pair). If something is wrong it lists each problem with its
sheet and row, for example `S23_GrahaInBhava row 50: Planet 'Saturnn' is not one of Sun, Moon, …`, and
publishes nothing — fix those cells, save, and run `publish.bat` again.

## Her sentences that state a dignity
Six of her Session 28 sentences say a planet is exalted or debilitated. They show only when that is true in the chart
being read (built into the page, Python and the calculator; the rows' wording can still be edited):

| Row | Shows only when |
|---|---|
| `S23_ChartReadings`: aspects · 1st lord · House 1 ("…the bhava karaka Sun … is exalted…") | the 1st lord aspects the 1st **and** the Sun is exalted |
| `S23_BhavaLordIn`: 9 → 5 (Condition blank) | the 9th lord is exalted |
| `S23_BhavaLordIn`: 8 ↔ 12 (Exchange yes) | the 12th lord is debilitated |
| `S23_BhavaLordIn`: 7 → 4, 8 → 12, 10 → 4 (Condition weak) | that lord is debilitated |

Exalted includes Deep Exalted; debilitated includes Deep Debilitated. The rule finds its row by the key cells shown
(Kind, Planet, With, House, Condition; LordOf, SitsIn, Condition, Exchange): change one of those and the rule no
longer applies to that row. The Parivartana row is the exception: like the row itself, its rule is found by the two
houses (8 and 12, either order) with Exchange = yes, whatever its Condition.

## Bhāva by bhāva
The page's Prediction section opens on **By bhāva**, read the way Session 28 reads her Chart 3: a table of the
planets (rāśi, degree, house, dignity, digbala, strength), a row of the twelve houses to jump to, and one panel per
house — its classes and what each means (with the Badhaka sthāna and its lord), what it signifies, what supports it
and what presses on it, then **Layer 1 · Graha + Bhāva** (the planets in it and the planets aspecting it),
**Layer 2 · Bhāva + Bhāva** (its lord and where the lord sits), **Layer 3 · Graha + Rāśi** (its sign and each
planet in that sign), **Layer 4 · Graha + Graha** (planets meeting there, aspects onto them, the lord's company), its
kāraka(s) and the life areas that read it. Every planet carries a box with its house classes, roles, dignity,
digbala and strength. **By layer** shows the four layers for every planet, as before. Nothing in the texts changed;
they are the same rows, arranged by house.

**7 steps** (her steps of the class of 19 Nov 2026): pick a house from the row of twelve, and its reading follows her
order — 1 identify the bhāva (classes, significations, people, body), 2 the planets in it (and any meeting there),
3 the rāśi of the bhāva (its line, and each planet in that rāśi), 4 the planets aspecting it, 5 where its lord sits
(Kendra, Trikoṇa, Duṣthāna or Bādhaka, with her lord-in text), 6 the planets with or aspecting the lord, 7 the bhāva
kāraka and its strength — then Supports and Pressure. It is the same reading as By bhāva, in her order, one house at
a time; the page remembers the house picked when the chart is redrawn. Steps 5 and 7 also show the degree stage of the
lord and the kāraka (S28 p.17). Each house ends with:
- **In short** — how many supports and pressures, and the balance: more ease than struggle, more struggle and effort
  than ease (a malefic brings struggle; it does not deny), or both in equal measure (the stronger planets speak louder);
- **Putting it together** — one paragraph in her terms: what the planets in it bring, what each aspect brings (Jupiter's
  growth, blessings and luck, Saturn's effort, focus and responsibility, Mars's protection and change, Ketu's
  detachment, Rāhu's attachment), where the lord takes the house's matters (the Lagna lord's focus, the 3rd lord's
  effort, the 8th as tension) and how strong it is overall, its company, a Parivartana, the kāraka's strength, and the
  daśās in which it shows most;
- **Remedies** — for the planets pressing on the house (malefics in it or aspecting it, though not on the 11th; the
  lord unless strong overall or when it sits in a duṣthāna; malefics with or aspecting the lord; a kāraka not strong
  overall): her remedies for that planet in its house, her general ones and those of Sessions 9-10, then her tips.
  A planet with none in her lists is named.

Only the page has this view: on the workbook, `S23_Bhava_Calc` with the house in **B2** holds the same facts.

`S23_Bhava_Calc` does the same for the house picked in **B2** (1–12):
- rows 3–16: the house's rāśi, names, significations, people, body, sign line, kārakas, Supports, Pressure and
  classes;
- the class table: each class of the house with its other names, its meaning (the first sentence of its `Nature`
  on `S23_Classes`) and, for the Badhaka house, the Badhaka note;
- the planet table: for every planet its house and that house's classes, roles, dignity and what it means, digbala,
  strength and why, class rules, the Graha + Rāśi text and its Layer 1 texts (from `S23_Predict_Calc`);
- the house block (Layers 1–2 and the lord's company, built the same way as on `S23_LifeArea_Calc`), the kārakas,
  the conjunctions and the aspects onto the planets in the house (Layer 4), and the life areas that read it.

Like the other calculator sheets it shows the first 4 of her sentences ("(more on the page)" after them), the dignity
without its small note and no source references; the page shows everything.

## Planets in nakshatras — Navgraha Astrology (26 Dec 2026)
The page has a new section, **Planets in Nakṣatras**, after Janma Nakṣatra: the Lagna and each graha with its nakshatra,
pada, Navamsha (and whether it is vargottama), the nakshatra's theme, and the lords to weigh with the house each is in.
For Ashwini, Bharani, Krittika, Rohini, Mrigashira and Ardra it adds what the nakshatra, the pada, the planet and the
house may show, with what to take care of and what to check. It comes from the Navgraha Astrology lectures, in our own
words, and is kept apart from the class teachings.

**To get it into your workbook:** pull `main`, close the workbook, run `py make_session23_xlsx.py --install`, open the
workbook in Excel, save it once and close it. Do this before the next `publish`: until the two new sheets are there,
publish stops and says they are missing. Your edits and the chart on `S23_Chart` stay.

- `S23_NakshatraThemes` — the one-line theme of each of the 27 nakshatras.
- `S23_NakshatraReadings` — the full readings. `Kind` is `about`, `pada`, `planet` or `house`; `Of` is the pada (1–4), the
  graha or `Lagna`, or the house (1–12), and is blank for `about`. `TakeCare` and `Check` may be blank.
- `S23_Nakshatra_Calc` — the readings for the chart on `S23_Chart`, one row for the Lagna and each graha.

**To add a later nakshatra** add its 27 rows (1 about, 4 pada, 10 planet, 12 house) to `S23_NakshatraReadings` and
publish. The page, Python and Excel all pick them up; no code changes.

## Planets in signs — Navgraha Astrology (26 Dec 2026)
A second section from the same course, **Planets in Signs**, after Planets in Nakṣatras: for the Lagna and each graha its
sign and house, the theme, strengths, what to take care of and the best use (the course gives no best use for the grahas in
Vṛṣabha), and the sign lord to weigh. For your Lagna it sorts the seven grahas as helpful, mixed or difficult, with the
houses each rules. That table is kept as the course prints it; it leaves out Rahu and Ketu.

**To get it into your workbook:** the same steps as for Planets in nakshatras above. If you have not done those yet, one
`py make_session23_xlsx.py --install` brings both. Do it before the next `publish`.

- `S23_SignReadings` — one row for the Lagna and each graha in each sign (120 rows). Only `BestUse` may be blank.
- `S23_LagnaRoles` — `helpful`, `mixed` or `difficult` for each Lagna and graha (84 rows).
- `S23_Sign_Calc` — the readings for the chart on `S23_Chart`.

## Dhana Yoga and the kinds of Parivartana (27 Dec 2026)
The two standard yoga rules of the page's **Your Reading** tab are now in the workbook too, on a new sheet `S23_StdYoga_Calc`. The top
two lines say what the chart on `S23_Chart` has; the table below shows each pair of planets and why. They are not from her classes, so
they stay apart from her yogas on `S23_Yoga_Calc`. The sheet shows what is formed, not how strong it is; the page weighs that.

**To get it into your workbook:** pull `main`, close the workbook, run `py make_session23_xlsx.py --install`, then open the workbook,
save once and close. No text on the page changes.

## The sheets
| Sheet | What it is |
|---|---|
| `S23_README` | short notes |
| `S23_Classes`, `S23_ClassRules`, `S23_Badhaka` | the ten classes, their houses and the effect texts (keep `S23_ClassRules` grouped in class order; `When` = blank, or `not weak` to show the line only for a planet that is not weak) |
| `S23_DignityEffect`, `S23_Digbala` | what each dignity means; the houses of directional strength |
| `S23_DashaRoleText` | Maraka / Badhaka / Dusthana / Trishadaya wording |
| `S23_GrahaInBhava` | 108 graha × house readings; `Status` = taught / curated / blend / standard |
| `S23_GrahaPair`, `S23_BhavaLordIn`, `S23_GrahaRashi` | conjunction/aspect texts, the lord of one house in another (`Condition` strong / weak, `Exchange` yes for a Parivartana) and the teacher's worked examples |
| `S23_BhavaNature` | Session 26: a benefic or malefic in each house (blank House or Planet = any) |
| `S23_AspectMeaning` | what an aspect means (Session 24: Jupiter from each house; Session 27: Jupiter, Saturn, Mars; the default) |
| `S23_LifeAreas` | the Ready Reckoner (Session 27): 16 areas, their houses (at most two) and kārakas (at most two) |
| `S23_Conditions` | sentences that hold only for some charts; `Key` is one of a fixed list (the calculator and the page evaluate it) |
| `S23_Remedies` | the teacher's remedies and tips of the day; `Topic` is a planet, `Kuja` (added for Kuja doṣa) or `Tip` |
| `S23_ChartReadings` | Session 28: her Chart 3 sentences. `Kind` is `in` (Planet in House, With in the same sign), `aspects` (Planet aspects House, With too), `aspects lord` (Planet aspects the lord of House) or `aspects planet` (Planet aspects the planet in With; House blank). Planet / With: a planet, `benefic`, `malefic` or `Nth lord` (`8th lord`); `Condition` blank, `exalted` or `debilitated` |
| `S23_Yogas` | her yogas of 2024 (S29, S30) and of her class of 17 Dec 2026 (Viparīta Rāja, Yoga Kāraka): `Key` (keep it as it is; `about` = her lines on yogas in general), Name, Group, Definition, Results, Source |
| `S23_DegreeStages` | Session 28: the degree bands (From up to, not including, To), her sentence for each, `Applies` = `any` or `malefic` (Mars, Saturn, Rāhu, Ketu), `AfterAge` = the age from which the planet gives its results |
| `S23_NakshatraThemes`, `S23_NakshatraReadings` | Navgraha Astrology: the theme of each nakshatra, and the full readings of the first six (read by `S23_Nakshatra_Calc`) |
| `S23_SignReadings`, `S23_LagnaRoles` | Navgraha Astrology: the grahas in the twelve signs, and what each is to each Lagna (read by `S23_Sign_Calc`) |
| `S23_Chart` + `S23_*_Calc` + `S23_Ref_Calc` | the live calculator: set the Lagna, signs, degrees, Gender, Retrograde and Born by day on `S23_Chart`; pick an area of life in B2 of `S23_LifeArea_Calc`, or a house in B2 of `S23_Bhava_Calc`. `S23_Predict_Calc` shows each planet's strength (strong / weak / mixed / depends, and why), degree stage, the first 4 of her Chart 3 sentences that hold (the page shows them all) and her Mars remedies; `S23_Dasha_Calc` the running Pratyantara, Sookshma and Prāṇa, and the troublesome 3rd, 5th and 7th stars with the periods of their lords; `S23_DashaTree_Calc` every period down to Sookshma, opened and closed with Excel's outline buttons; `S23_Yoga_Calc` her yogas of 2024 in the chart; `S23_Varga_Calc` the sixteen divisional charts (Lagna's degree in C3 of `S23_Chart`; the chart to list by house in B2); `S23_Chart` columns I–M each point's nakṣatra, pada, star lord, KP sub lord and D9 |

## Python
`bhava_rules.py` reads `session23_rules.json` (generated by the publish step). Its main functions are `classification_tables`, `badhaka`,
`planet_roles`, `graha_bhava`, `bhava_bhava`, `graha_rashi`, `graha_graha`, `vimshottari`, `watch_periods`, and for
Sessions 24-27 `context`, `chart_conditions`, `aspect_meaning`, `life_area` and `life_areas`, and for Sessions 28-29
`strength_detail`, `chart_readings`, `degree_stage`, `sub_periods`, `dasha_chain`, `dasha_tree` (every period to a level), `tara_lords` and `tara_periods` (the troublesome daśās), and for the bhāva-by-bhāva
view `planet_facts` and `bhava_reading`, and for the class of 22 Oct 2026 `planet_remedies` (her Mars remedies), and for her 2024 decks `yogas`.
`varga.py` gives Parāśara's sixteen divisional charts: `varga_sign`, `varga_chart` and `all_vargas`; `nakshatra.py` the
nakṣatra, pada, star lord and KP sub lord of a longitude; `nakshatra_readings.placement_readings` the Navgraha Astrology
readings of the Lagna and the grahas, and `sign_readings.sign_readings` those of their signs.

## A standalone copy
`python make_session23_xlsx.py --export Session23_Rules.xlsx` writes a separate workbook with the same sheets
(handy for sharing); the master stays the source of truth.

## Checks
`python -m unittest test_session23_data test_teacher_slides test_bhava_rules test_teacher_charts test_session23_cross_impl test_varga test_varga_cross_impl test_nakshatra test_nakshatra_cross_impl test_nakshatra_readings test_sign_readings test_standard_yogas test_patch_master_workbook`
— compares Python, the page and the Excel formulas on random charts and on the teacher's own example charts.

## Your Reading (26 December 2026)
The page opens on a new first tab, **Your Reading**: a plain-language report of the chart, with the astrology behind each part under
"View astrological analysis". It is worked out on the page from the calculations already there. The workbook needs no change and there
is nothing to install: pull `main` in GitHub Desktop. `publish` leaves this tab alone. Two of its yogas, Dhana and Parivartana, are standard
rules and not from her classes; they are on the page, in `readable_rules.py` and, since 27 December, on `S23_StdYoga_Calc`.

### Refined (26 December 2026)
Again nothing to install: pull `main`. New on the tab: "Strengths and challenges" after the summary, money and career answered question by question, each
yoga with its conditions and tests of strength, and a daśā table. The aspects of Rāhu and Ketu that she teaches stay everywhere else on the page; in this
reading they are noted and not weighed. The header has two buttons: **Concise report (PDF)**, about 13 pages, and **Complete technical report (PDF)**, about 200.
If the form is set to another ayanāṁśa than Lahiri, the reading says what that changes.
