# Planets in Signs (Navgraha Astrology) — design and plan

**Why.** The second release agreed on 26 Dec 2026, after Planets in Nakshatras. The course's Pre-reads 2 read each graha
in each sign; Pre-reads 1 sort the seven grahas for each Lagna. Approved by the owner the same day.

**What it shows**, in its own section after Planets in Nakshatras, labelled Navgraha Astrology:
1. For the Lagna and each graha: sign, house, theme, strengths, what to take care of and the best use (blank where the
   pre-reads give none: the grahas in Vrishaba).
2. For the seven grahas: helpful, mixed or difficult for this Lagna, with the houses it rules.
3. The sign lord to weigh and the house it is in.

**Rules.** The Lagna table is kept as the pre-reads print it, also where it departs from their own rule that Kendra lords
are neutral (Jupiter for Mithuna and Kanya, the Moon for Makara, the Sun for Kumbha are difficult): the houses are shown,
so the reader can see why. Rahu and Ketu are not in the table: weigh their sign lord. Exaltation and debilitation stay the
site's own. "May show", not predictions; accidents, addiction and scandal are left out or softened. Without a Lagna the
houses and the roles are left out. Her content is untouched. Left out: body parts and professions by sign.

## Approaches
- **S23_ data sheets feeding page, Python and Excel (chosen)**, as Planets in Nakshatras.
- A page-only block: quicker, but the three would not match.

## Plan
1. `navgraha_sign_texts.py` (READINGS 120 rows, ROLES 84 rows); `apply_navgraha_signs`; sheets `S23_SignReadings`
   (Planet, Rashi, Theme, Strengths, TakeCare, BestUse, Source) and `S23_LagnaRoles` (Lagna, Planet, Role, Source).
2. `sign_readings.py`: `sign_readings(rules, lagna, signs)`.
3. Page block `NAVSIGNS` (`navSignReadings`, `renderNavSignsSection`).
4. `S23_Sign_Calc`; `shipped_versions()` gains the release of Planets in Nakshatras.
5. `test_sign_readings.py`: texts, Python, sheets, page and Excel agree; upgrade test; guide; stamp; browser check.
