# Planets in Nakshatras (Navgraha Astrology) — design

**Why.** The owner has six lectures (Ashwini to Ardra) and a book on the 27 nakshatras from Navgraha Astrology. The page
reads only the Moon's nakshatra; this adds a reading for the Lagna and all nine grahas. Approved 26 Dec 2026, with the
owner's addition of the same day: the workbook and Python carry it too, and all three stay in step.

**What it shows**, for the Lagna and each graha:
1. Placement: nakshatra, pada, star lord, Navamsha sign and its lord, whether vargottama (D1 sign = D9 sign), house.
2. The nakshatra's theme in one line (all 27).
3. For the first six nakshatras a full reading: its principle, then the pada, the planet and the house, each with what it
   may show, what to take care of and what to check (blank where the lecture gives nothing).
4. The lords to weigh: sign lord, star lord and Navamsha lord, with the house each is in.

**Rules.** Possibilities, not predictions; nothing foretells death, illness or crime. Written in our own words, source
credited on every row. Shanthi Madam's content is untouched and the section is labelled Navgraha Astrology. No personal
data. A later lecture is new rows only, no code.

**Not now.** Planets in signs and the Lagna helpful/harmful table (second release); Suka Nadi; the case studies; Rahu's
exaltation (the site's rule stays).

## Approaches
- **S23_ data sheets feeding all three (chosen).** Same route as her yogas: rows in the workbook -> session23_rules.json
  -> page, Python and Excel formulas. One source, editable by the owner, upgraded by `--install`.
- A hand-kept block in index.html, as EARLY-DECKS: quicker, but the workbook and Python would not have it. This was the
  first proposal; the owner's addition rules it out.
- A separate workbook and JSON: isolated, but a second publish step to forget.

## Data
- `nakshatra_themes` / `S23_NakshatraThemes`: No, Nakshatra, Theme, Source (27 rows, all required).
- `nakshatra_readings` / `S23_NakshatraReadings`: Nakshatra, Kind (about / pada / planet / house), Of (blank / 1-4 /
  Lagna or a graha / 1-12), MayShow, TakeCare, Check, Source. One row per (Nakshatra, Kind, Of).
