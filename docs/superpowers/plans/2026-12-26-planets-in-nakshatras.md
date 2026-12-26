# Planets in Nakshatras Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** a nakshatra reading of the Lagna and nine grahas, identical on the page, in Python and in the workbook.

**Architecture:** a texts module is a new release step that fills two tables of session23_rules.json; Python, a NAVGRAHA
block in index.html and a formula sheet S23_Nakshatra_Calc each read those tables. Tests compare the three.

**Tech Stack:** Python 3 + openpyxl, plain JavaScript, Excel formulas, unittest.

**Spec:** docs/superpowers/specs/2026-12-26-planets-in-nakshatras-design.md

## Global Constraints
- Own words, a source on every row; possibilities only; no death, illness or crime; no personal data.
- Excel formulas must work in Excel 2016 and LibreOffice (no dynamic arrays, under 8,192 characters).
- `main` is not pushed until the owner has seen the result and the full suite passes.

## Review Focus
- A nakshatra with only a theme (7-27): the theme shows, no empty headings.
- A point exactly on a pada boundary: all three engines start the next pada.
- No Lagna (birth time unknown): placement and theme still show, without houses.
- A blank TakeCare or Check: nothing is printed for it; Excel shows an empty cell, not 0.
- A workbook installed before this release: `--install` adds the two sheets and keeps the owner's edits.

### Task 1: Texts and release step
- [ ] Failing tests in test_nakshatra_readings.py (row counts, sources, wording), then navgraha_nakshatra_texts.py,
      `apply_teacher_slides.apply_navgraha(rules)`, the two sheets in build_session23.py, `shipped_versions()` + 1.
### Task 2: Python
- [ ] nakshatra_readings.py: `placement_readings(rules, lagna, lagna_deg, signs, degs) -> [dict]`, ten in BODIES order.
### Task 3: Page
- [ ] NAVGRAHA block: `navgrahaReadings(sidereal, lagnaLon)` and `renderNavgrahaSection`, equal to Python on random charts.
### Task 4: Excel
- [ ] S23_Nakshatra_Calc in make_session23_xlsx.py, equal to Python after recalculation.
### Task 5: Release
- [ ] Guide, CLAUDE.md, page stamp, browser check at desktop and phone width, full suite.
