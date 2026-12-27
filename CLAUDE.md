# Working on this repository

A Vedic horoscope page (`index.html`, published by GitHub Pages from `main`) built on the course of her classes
(Jyothish Acharya A. N. Shanthi, "Śānti Madam"). Read this before changing anything.

## How it is built
- **Three engines, kept identical by tests.** The rules run three times over: Python (`bhava_rules.py` and its
  friends), the page's JavaScript (`index.html`), and the Excel calculator sheets that `make_session23_xlsx.py`
  writes into the owner's workbook. A rule changes in all three, with its test, or not at all.
- **The master workbook lives only on the owner's PC** (`Classification_for_Horoscope_Analysis_v7_1.xlsx`).
  `publish.bat` runs `scripts/build_data.py` (on the PC, not in the repository), which rewrites the blocks of
  `index.html` marked "auto-generated from the Classification workbook" (`DATA`, `NAKSHATRA`, `BHAVA`,
  `PLANET-PROFILE`, `NODE-COMPARISON`, `FACE-MAPPING`, ...). A hand edit inside one of those blocks is lost at the next
  publish unless `patch_master_workbook.py` makes the same change in the workbook (see the Sun's patches there).
  Hand-maintained blocks that publish never touches: `EARLY-DECKS`, `SESSION23-ENGINE`, `SESSION23-RENDER`,
  `VARGA`, `ASHTAKAVARGA`, `NAKSHATRA-KP`, `NAVGRAHA`, `NAVSIGNS`, `READABLE-ENGINE`, `READABLE-RENDER`.
- **Her classes from Session 23 on** are one texts module per class (`session2*_class_texts.py`,
  `session3*_class_texts.py`, `yogas_2024_texts.py`, `early_tips_texts.py`, ...), every row with its source
  ("S24 p.38", "Class 17 Dec 2026"). Each is a release step in `apply_teacher_slides.apply_all`;
  `python3 apply_teacher_slides.py` writes `session23_rules.json` and the `SESSION23-DATA` block. Add every new
  release to `make_session23_xlsx.shipped_versions()` (so `--install` upgrades older workbooks) and update the counts
  in `test_session23_cross_impl.py` (`MasterWorkbookInstall`).
- **Her earlier slides (Sessions 5-22)** that the workbook lacks are in the `EARLY-DECKS` block: nakshatra cards
  and pages, bhava pages and karakas, Rahu/Ketu, Sankramana and others (`test_early_decks.py`). The page shows them
  beside the workbook's data and never overrides it. `docs/early-decks-audit.md` is the audit behind them.
- **Planets in nakshatras** come from another course (Navgraha Astrology), not her classes: `navgraha_nakshatra_texts.py`
  (own words, a source on every row) -> `S23_NakshatraThemes` / `S23_NakshatraReadings` -> `nakshatra_readings.py`, the
  page's hand-maintained `NAVGRAHA` block and `S23_Nakshatra_Calc` (`test_nakshatra_readings.py`). **Planets in signs** and the
  Lagna's helpful / mixed / difficult grahas are from the same course: `navgraha_sign_texts.py` -> `S23_SignReadings` /
  `S23_LagnaRoles` -> `sign_readings.py`, the `NAVSIGNS` block and `S23_Sign_Calc` (`test_sign_readings.py`). Keep both
  labelled apart.
- **Your Reading** (the first tab) is the plain-language report: `READABLE-ENGINE` relates and words what the other engines work
  out, `READABLE-RENDER` shows it (`docs/superpowers/specs/2026-12-26-readable-report-design.md`, `test_readable_report.py`). It is on
  the page only, except its two rules. It adds two standard yoga rules that are not hers, Dhana and the kinds of Parivartana, with a Python twin in
  `readable_rules.py` and the sheet `S23_StdYoga_Calc` (`test_standard_yogas.py`). Every sentence is `{t, basis, why}` made by `rrSay` from calculated facts; a new sentence needs its `basis`, and the tests re-derive
  it. Nothing rests on a node's aspect; levels are weighed (`docs/superpowers/specs/2026-12-26-reading-refinement-design.md`). No KP, no guarantees, no
  frightening or medical claims.
- **The guide for the owner** is `docs/session23-master-workbook.md`: every change the owner must act on gets a
  section there with the steps.

## Rules agreed with the owner
- Develop on a `claude/...` branch. Push `main` (`git push origin HEAD:main`, fast-forward) only when the owner asks;
  a request to put work on the website counts as asking. Push `main` only after the full suite passes, gated:
  ```
  python3 -m unittest discover -s . -p 'test_*.py' > LOG 2>&1; echo "EXIT $?" >> LOG; if tail -1 LOG | grep -q "EXIT 0"; then git fetch -q origin main && git merge-base --is-ancestor origin/main HEAD && git push origin HEAD:main >> LOG 2>&1 && echo "PUSHED MAIN" >> LOG; else echo "NOT PUSHED" >> LOG; fi
  ```
  It takes about 50 minutes; run it in the background. Then check the deploy:
  `gh api repos/girishbp-wq/Vedic_horoscope/commits/<sha>/check-runs` (build, deploy and report-build-status all
  success). The site's own host may be blocked from a cloud session; the deployments API names the live commit.
- No pull request unless asked.
- **No personal data in the repository**: the owner's own chart, birth details and life events stay out of it; tests
  use invented charts.
- **What she taught is kept**: what she said in class and in her slides or PDFs is retained; what came up only in the
  question-and-answer part about Sthana Bala is ignored (the owner's ruling). Her slides are often pictures: read
  them (OCR, or the image itself) and cite the deck page ("S16 p.22").
- Before each release: `python3 build_session23.py --stamp "what changed"` (the build line the page shows).
- Test first for every change; page behaviour is tested in a real browser (`test_page_fixes.run_page`).

## The owner's steps on the PC (Windows; the folder is in OneDrive)
1. Pull `main` in GitHub Desktop.
2. Close the workbook.
3. `py make_session23_xlsx.py --install` - adds the new rows of the `S23_` sheets and keeps the chart on `S23_Chart`.
4. `py patch_master_workbook.py` - only when a release patches workbook cells (it says "already fixed" otherwise).
5. Open the workbook in Excel, save once, close.
6. `publish` (`publish.bat`) - rebuilds the page from the workbook and pushes `main`; "No changes to publish" means
   the workbook already matches the site.
