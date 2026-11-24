# 7 steps: overall verdict in Supports/Pressure, degree stages, remedies, "In short" and "Putting it together"

**Goal:** finish each house of the 7-step view (class of 19 Nov 2026) with what a reader needs to act on it, and stop
Supports/Pressure contradicting the planet's overall strength.

**Spec:** the user's request of 24 Nov 2026 — "Add all points 1 to 4 and also 'Putting it together' paragraph", the
four points being: (1) a short summary line at the end of each house, (2) the degree stage of the lord and the kāraka
in steps 5 and 7, (3) the remedies for the planets involved, (4) Supports wording that names its measure or follows the
overall verdict.

## Global Constraints
- Supports/Pressure are rules: the three engines agree (Python `bhava_rules._summary`, the page's `s23Summary`, the
  Excel LifeArea_Calc / Bhava_Calc summary cells); parity tests.
- The 7-step view is page-only (as shipped on 21 Nov); its additions are page-only too.
- Workbook text is escaped on the page; new blocks work at 375 px and print.

## Decisions
- **D1 Supports/Pressure follow the overall verdict** (the class of 29 Oct 2026, which already holds Session 29's
  reasons): "The {H} lord {L} is strong overall" / "… is weak overall"; "Karaka {K} is strong overall" / "… is weak
  overall"; mixed or depends adds no line, as before; a strong kāraka in a duṣthāna still adds none. Session 29's
  word keeps choosing the lord-in text. The lord and kāraka entries carry `overall` in all engines (Excel: helper
  column 72 from S23_Predict_Calc, lord row column 34, kāraka row column 12).
- **D2 degree stage** of the lord (step 5) and each kāraka (step 7), as the planets in the house show it (S28 p.17).
- **D3 In short:** "{n} supports, {m} pressures" and the balance: more ease than struggle / more struggle and effort
  than ease (a malefic does not deny) / both in equal measure (the stronger planets speak louder) — her tips of the
  class of 19 Nov 2026.
- **D4 Putting it together:** one paragraph from the reading — the planets in the house (benefic: ease and comfort,
  S26 p.2; malefic: struggle and effort, not denial), each aspect in her words (S27 pp.2-4, 18; Ketu detachment and
  Rāhu attachment, class of 12 Nov), the lord (where it takes the house's matters: the Lagna lord's focus, the 3rd
  lord's effort, the 8th as tension; the classes of the house it sits in; its overall strength and company;
  Parivartana), the kāraka(s) (overall strength), and the daśās in which it shows most (tip of 12 Nov).
- **D5 Remedies** for the planets pressing on the house — malefics in it or aspecting it (not on the 11th), the lord
  unless strong overall or when in a duṣthāna, malefics with or aspecting the lord, a kāraka not strong overall:
  her remedies for that planet in its house, her general ones, and Sessions 9-10's; "Kuja" rows stay in the Kuja
  doṣa section. Then her tips: choose what resonates; do a planet's remedies in its daśā–bhukti.

## Review Focus
1. Simha Lagna, Sun exalted in the 9th with Mars: "The 1st lord Sun is weak overall" in Pressure, nothing says it is
   strong.
2. A house with no planet, no aspect, and a kāraka not placed: the paragraph still reads as sentences.
3. A lord in its own house and a Parivartana lord.
4. The 11th: aspects bring gains, so no aspecting planet is listed for remedies.
5. 375 px and print.

### Task 1: Supports/Pressure follow the overall verdict — Python, page, Excel (tests: bhava_rules, parity, Excel)
### Task 2: 7 steps — degree stages, In short, Putting it together, Remedies (tests: page)
### Task 3: Guide, stamp, full suite, push; ask before main
