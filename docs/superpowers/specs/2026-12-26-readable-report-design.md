# The readable report ("Your Reading")

**Asked for (26 Dec 2026):** turn the detailed calculation report into a personalised reading in plain language: an executive summary, life areas,
yogas, the running daśā, and the astrology behind every statement one click away. No KP, no new calculations, no paid service, nothing lost.

## Approach
Considered: (a) longer texts inside each existing section, (b) a separate page, (c) **a new first tab that reads the existing engines**.
(c) is chosen: the calculations stay as they are, every old section stays reachable, and one place holds the synthesis.

## Parts (`index.html`, hand-maintained, publish never touches them)
- `READABLE-ENGINE`: no DOM. `rrReport(input)` takes the chart the page already computed and returns a model. It calls `s23Ctx`,
  `s23StrengthDetail`, `s23StrengthOverall`, `s23AspectsOn`, `s23PacLinks`, `s23Yogas`, `detectParivartana`, `planetDignity`, `vargaChart`, `buildDasha`.
- `READABLE-RENDER`: turns the model into HTML, and wires the buttons.
- Every statement is `{t, why}`: the sentence shown and the astrology it came from. The "View astrological analysis" panel lists the `why`.

## How a planet is graded
Only from what the page already says: Session 29's word (dignity) and the lists of her class of 29 Oct 2026 (what strengthens, what weakens).
- **well**: Session 29 says strong, and more strengthens than weakens.
- **strained**: more weakens than strengthens, and the planet is not exalted or in its own sign.
- **mixed**: everything else. A debilitated planet is never "well"; a planet eclipsed by Rāhu is strained.

## Themes and wording of support
Each theme (leadership, teaching, research ...) has a list of independent chart conditions, for and against. What is said follows the count:
"Strongly supported within the selected astrological rules", "Moderately supported", "Mixed indications", "Requires further verification". No percentages.

## New yoga rules
Two yogas the owner asked for are not in her classes: **Dhana** (the 2nd or 11th lord joined with another of the lords of 1, 2, 5, 9, 11 by
conjunction, mutual aspect or exchange) and the three kinds of **Parivartana** (Mahā, Khala, Dainya). They are marked as standard rules, not hers,
and have a Python twin, `readable_rules.py` (`test_readable_report.py` keeps the two identical). They have no Excel sheet yet.

## Inconsistencies found in the existing page (left as they are)
1. **Two strength verdicts.** An exalted planet in a Trikoṇa can be "strong" by Session 29 and "weak overall" by the class of 29 Oct (one malefic
   with it is enough). Both are hers. The reading weighs both lists instead of choosing one.
2. **Combustion at a sign boundary.** `isCombust` measures along the zodiac; `s23Combust` also needs the same sign. A planet 2° from the Sun across a
   boundary is combust in the Combustion section and not in the predictions. The reading follows the predictions.
3. **Mercury with the Sun.** The classical yoga note calls Budha-Āditya weakened when Mercury is within 5°; her class of 10 Dec 2026 says combustion does
   not count against Mercury. The reading reports her verdict and mentions closeness as a modifying factor.

## Safeguards
No death, no disease names, no guarantee of children, marriage, money. Health is wellness only, with the medical note. Birth details never leave the page.
