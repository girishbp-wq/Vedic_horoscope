# Yogas (S29, S30 2024) and Muhūrta (S31 2024) Implementation Plan

**Goal:** the yogas of her 2024 decks — S29 (18/09/2024, pp.16-49) and S30 (25/09/2024, pp.2-57) — detected in a
chart in all three engines, and the Muhūrta rules of S31 (26/09/2024) on the page.

**Spec:** the user's request of 7 Dec 2026 ("include logic from these pdfs which were taught by Shanthi Madam in 2024
class") with the three decks. S29's daśā pages (pp.2-15) and its strength page (p.17) are in the app already.

## Global Constraints
- Yoga detection: the three engines agree (Python `bhava_rules.yogas`, the page's `s23Yogas`, `S23_Yoga_Calc`).
- Her texts are data: S23_Yogas (Key, Name, Group, Definition, Results, Source), applied by
  `apply_teacher_slides.apply_2024_yogas()`; `--install` adds the sheet and its rows.
- Muhūrta needs the day's sky, which only the page computes: page only, as the Tārābala and Muhūrta panes already are.
- Sources: "S29 p.N", "S30 p.N", "S31 p.N" (the 2024 decks; not the class of 28 Nov 2026).

## Decisions
- **D1 the result** of each yoga: key, formed, how (lines naming the planets and houses), planets (the planets that
  form it), strength, active, cancel. Strength (her S29 p.17): the planets' Session 29 word — strong if all strong,
  weak if all weak, else mixed. Active (S29 p.17): the running Mahādaśā or Bhukti lord is one of its planets.
- **D2 words.** Benefics = Jupiter, Venus, Mercury, Moon (S26); malefics = Sun, Mars, Saturn, Rahu, Ketu (S29's).
  Own or exalted = Deep Exalted, Exalted, Own (Moolatrikona), Own House; with "friend's" add Friend's House.
  "from X" counts signs from X's sign (X = 1st). Aspect = the app's aspects (nodes 2/5/9 anti-clockwise); "aspect
  each other" = both ways. Exchange = each sits in a sign the other owns. Movable = Mesha, Karka, Tulā, Makara.
- **D3 the rules** (her slides):
  gaja_kesari Jupiter 1/4/7/10 from the Moon · budha_aditya Sun with Mercury · chandra_mangala Moon with Mars, or
  aspecting each other · guru_chandala Jupiter with Rahu, or aspecting each other · maha_bhagya a man born by day
  with Lagna, Sun, Moon in male signs, or a woman born by night with all three in female signs (needs gender and
  birth by day) · shubha_kartari / papa_kartari benefics / malefics in both houses beside a house (every house) ·
  amala Jupiter, Mercury or Venus 10th from the Lagna or the Moon · ruchaka, bhadra, hamsa, malavya, sasa Mars,
  Mercury, Jupiter, Venus, Saturn own or exalted in a Kendra · raja a Kendra lord and a Trikoṇa lord (k in
  1,4,7,10, t in 1,5,9, k≠t, different planets) together, exchanged or aspecting each other · harsha 6L in 8/12 ·
  sarala 8L in 6/12 · vimala 12L in 6/8 · simhasana 1L in the 10th or 10L in the 1st · vasumati Jupiter, Mercury
  and Venus all in 3/6/10/11 · chandradhi Jupiter, Venus or Mercury 6/7/8 from the Moon · lakshmi 9L own, exalted
  or MT in a Kendra or Trikoṇa, and 1L strong · dharma_karmadhipati 9L and 10L (different) together, exchanged, or
  one aspecting the other · saraswati Mercury, Jupiter, Venus each in 1/2/4/5/7/9/10 and Jupiter own, exalted or
  friend's · kemadruma no planet (Sun to Saturn) with the Moon or 2nd or 12th from it; cancelled by the Moon own,
  exalted or friend's, the Moon in a Kendra, Jupiter or Venus aspecting the Moon, a planet (Sun to Saturn) 4/7/10
  from the Moon · sakata Moon 6/8/12 from Jupiter · guru_mangala Jupiter with Mars, or aspecting each other ·
  deha_kashta 1L in 6/8/12, a 6/8/12 lord (not 1L) in the 1st, or a malefic in the 1st with 1L weak ·
  deha_pushti 1L in a movable sign aspected by a benefic · neecha_bhanga per debilitated planet: its dispositor in
  a Kendra; dispositor with or aspecting it; with an exalted planet; the planet exalted in that sign in a Kendra;
  itself in a Kendra; aspected by another debilitated planet · akhanda_samrajya Jupiter lord of the 2nd or 5th, own
  or exalted, 11L in a Kendra from the Moon, neither with or aspected by a malefic · vesi / vasi / ubhayachari
  planets (Mars to Saturn, not Moon or nodes) 2nd / 12th / both from the Sun · sunafa / anafa / durudhara planets
  (Mars to Saturn, not Sun or nodes) 2nd / 12th / both from the Moon (both sides: only the both-sides yoga).
- **D4 birth by day** for Mahā Bhāgya: the page from sunrise and sunset at the birth place; Python a context field;
  Excel an input on S23_Chart.
- **D5 Muhūrta** (page): the day's tithi with her group, lord and uses, her suitable tithis (S31 p.12 and the note),
  kṣaya and vṛddhi tithis, the weekday rating, her notes on stars, Chandrabala and Chandrāṣṭama, Uttarāyaṇa or
  Dakṣiṇāyana. Her tips of S30 and S31 as Tip rows.

### Task 1: data — the yoga texts, S23_Yogas, the release step, install (tests: slides, data, install)
### Task 2: Python `yogas` (tests: bhava_rules, her example charts)
### Task 3: page — `s23Yogas` and the Yogas section (tests: parity, page)
### Task 4: Excel — S23_Yoga_Calc (tests: Excel parity, formula limits)
### Task 5: Muhūrta on the page; tips (tests: page)
### Task 6: guide, stamp, full suite, push; ask before main
