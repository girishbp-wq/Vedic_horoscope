#!/usr/bin/env python3
"""The Session 23 calculator sheets, and how they get into the master workbook.

    python3 make_session23_xlsx.py --install              # add or upgrade the S23_ sheets in Classification_for_Horoscope_Analysis_v7_1.xlsx
    python3 make_session23_xlsx.py --install --reset-data # ... and overwrite the S23_ data sheets from session23_rules.json
    python3 make_session23_xlsx.py --export [FILE]        # a standalone workbook (default Session23_Rules.xlsx)

--install keeps a backup of the master (backups/…before-session23-DATE_TIME.xlsx), then writes the data sheets if
there are none, or upgrades them row by row: a row still as an earlier release shipped it takes the new text, a row
you edited is kept and listed, a shipped row you deleted stays deleted, new rows and sheets are added. It always
rebuilds the calculator sheets.
Rows kept as you edited them do not get the release's new text; --reset-data overwrites every data sheet instead.

Calculator sheets (all formulas — change the signs on S23_Chart and everything recalculates):

  S23_Chart         inputs: Lagna and its degree, the nine grahas' signs, degrees and retrograde flags, birth date-time,
                    "now", gender, born by day
  S23_Classes_Calc  the ten class tables (house, rāśi, planets, lord, where the lord sits), the house x class matrix,
                    the Badhaka block and the twelve house lords
  S23_Roles_Calc    Maraka / Badhaka / Dusthana / Trishadaya roles of the nine grahas
  S23_Dasha_Calc    Vimśottarī: nine Mahādaśās and 81 Bhuktis from the Moon's longitude, the running pair, and
                    (Session 29) the running Pratyantara, Sookshma and Prāṇa with the nine periods inside each level
  S23_DashaTree_Calc every Mahādaśā, Bhukti, Pratyantara and Sookshma (7,380 rows), grouped so that Excel's outline
                    buttons 1 2 3 4 and + / − open and close the levels, as the page's daśā tables (11 Dec 2026)
  S23_Predict_Calc  graha + bhāva: house, nature, the cell text, dignity, digbala, classes and class-rule texts,
                    the Session 26 lines, the 12th-house line and the conditional readings (with "active now");
                    Sessions 28-29: strength (strong / weak / mixed / depends) and why, the degree stage and age note,
                    and the first 4 of her Chart 3 sentences that hold (S23_ChartReadings; the page shows them all)
  S23_LifeArea_Calc Session 27's 7 steps for the area of life picked in B2 (Ready Reckoner), with the Session 28
                    summary rules, the houses each aspecting planet rules and her readings on the house and its lord
  S23_Bhava_Calc    the Prediction read bhāva by bhāva for the house picked in B2: its classes and their meanings, the
                    four layers (Graha + Bhāva, Bhāva + Bhāva, Graha + Rāśi, Graha + Graha), the dignity, digbala and
                    strength of every planet, its kārakas, supports and pressure, and the life areas that read it
  S23_Yoga_Calc     her yogas of 2024 (S29, S30): for each, whether the chart has it, its planets, strength and
                    whether it is active in the running daśā, what cancels Kemadruma, and her rule and results
                    (S23_Yogas)
  S23_Varga_Calc    Parāśara's sixteen divisional charts (D1 … D60, varga.py) of the Lagna and the nine grahas, and the
                    twelve houses of the chart picked in B2 (15 Dec 2026)
  S23_Nakshatra_Calc the Lagna and the nine grahas in their nakshatras (Navgraha Astrology, nakshatra_readings.py): theme,
                    principle, pada, planet and house readings, and the lords to weigh (26 Dec 2026)
  S23_Sign_Calc     the Lagna and the nine grahas in their signs (Navgraha Astrology, sign_readings.py): theme, strengths,
                    what to take care of, best use, the role for this Lagna, and the sign lord (26 Dec 2026)
  S23_StdYoga_Calc  two standard yoga rules that are not from her classes (readable_rules.py): Dhana Yoga, and the kinds of
                    Parivartana, for each pair of the seven sign lords (27 Dec 2026)
  S23_Ref_Calc      lookup tables copied from the page (rāśi table, dignity degrees and grid, daśā constants)

The text rows are looked up in the S23_ data sheets (GrahaInBhava, ClassRules, DignityEffect, Digbala, ChartReadings,
DegreeStages, …), so editing a curated text there changes the calculator at once.  Python (bhava_rules.py) and the page (index.html) are tested
against these formulas in test_session23_cross_impl.py.
"""
import datetime
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter as L
from openpyxl.formatting.rule import FormulaRule
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.properties import Outline

import build_session23 as b23
import bhava_rules as br
import readable_rules as rd
import varga as vg

ROOT = pathlib.Path(__file__).resolve().parent
PREFIX = b23.PREFIX
JSON_PATH = ROOT / "session23_rules.json"
CALC_NAMES = ["Chart", "Classes_Calc", "Roles_Calc", "Dasha_Calc", "DashaTree_Calc", "Predict_Calc", "LifeArea_Calc", "Bhava_Calc", "Yoga_Calc",
              "Varga_Calc", "Nakshatra_Calc", "Sign_Calc", "StdYoga_Calc", "Ref_Calc"]
CALC_SHEETS = [PREFIX + n for n in CALC_NAMES]

# ---- layout contract (used by the tests) -------------------------------------------------------
LAGNA_CELL, PLANET_ROW0 = "B3", 5            # Chart: Lagna sign; planets in rows 5-13 (name, sign, degree, sign #, house)
LAGNA_DEG_CELL = "C3"                        # Chart: the Lagna's degree in its sign (used by the divisional charts)
NAK_COL0, NAK_HELP_COL0 = 9, 14              # Chart: nakṣatra, pada, star lord, KP sub lord, D9 in I:M (Lagna row 3, grahas
                                             #   rows 5-13); hidden helpers in N:O (nakṣatra # 0-26, degree in it)
MOON_LON_CELL, SUN_LON_CELL, WAXING_CELL = "B15", "B16", "B17"
BIRTH_CELL, NOW_CELL = "B18", "B19"
GENDER_CELL, AGE_CELL = "B20", "B21"          # Chart: Male / Female / blank; age in years at "Now"
DAY_CELL = "B22"                             # Chart: born by day? yes / no / blank (Mahā Bhāgya Yoga)
RETRO_COL = 6                                # Chart: column F, "yes" for a retrograde planet (rows 5-13)
SIGN_LIST_COL = 8                            # Chart: hidden column H, rows 3-14 — the signs for the drop-downs
AREA_LIST_COL = 75                           # LifeArea_Calc: hidden column BW, from row 2 — the areas for the drop-down
DASHA_RUNNING_CELL = "B11"                   # Dasha_Calc: TRUE when "Now" falls inside the 120-year span
CLASS_ROW0, CLASS_ROWS = 4, 33               # Classes_Calc: class tables (header row 3)
BADHAKA_ROW = 40                             # B mode, C house, D rāśi, E lord, F occupants (header row 39)
MATRIX_ROW0 = 44                             # header row; houses 1-12 in the next twelve rows
HOUSELORD_ROW0 = 61                          # twelve rows: house, rāśi, lord (header row 57)
ROLES_ROW0 = 3                               # Roles_Calc (header row 2)
DASHA_ROW0, DASHA_CUR_ROW = 24, 8            # Dasha_Calc: 81 Bhukti rows; running Mahādaśā in B8, Bhukti in B9
DASHA_CHAIN_ROW0 = 108                       # Dasha_Calc: running Mahādaśā … Prāṇa (level, lord, start, end, years)
DASHA_PRAT_ROW0 = 116                        # Dasha_Calc: the 9 Pratyantaras of the running Bhukti (then the Sookshmas
DASHA_SUB_STEP = 12                          #   of the running Pratyantara and the Prāṇas of the running Sookshma, 12 rows apart)
DASHA_TARA_ROW0, DASHA_TARA_COL0 = 3, 4      # Dasha_Calc: the troublesome 3rd, 5th and 7th stars in D3:G5 (tārā, count, nakṣatra, lord)
DASHA_MAHA_TARA_COL = 6                      # Dasha_Calc: the Mahādaśā lord's troublesome star (F13:F21)
DASHA_BHUKTI_TARA_COL = 8                    # Dasha_Calc: the Bhukti lord's troublesome star (H), both lords troublesome (I)
VARGA_CODE_CELL = "B2"                       # Varga_Calc: the chart whose houses are listed (D1 … D60, a drop-down)
VARGA_ROW0, VARGA_COL0 = 5, 3                # Varga_Calc: Lagna then the nine grahas in rows 5-14; D1 … D60 in C:R
                                             #   (codes in row 4), then the chart picked in B2 (S) and the house in it (T)
VARGA_HOUSE_ROW0 = 18                        # Varga_Calc: houses 1-12 of the chart picked in B2 (house, sign, grahas)
VARGA_REF_ROW0 = 33                          # Varga_Calc: the sixteen vargas (code, name, how the sign is found)
NAKR_ROW0 = 4                                # Nakshatra_Calc: Lagna then the nine grahas in rows 4-13 (header row 3)
NAKR_LAST = 1000                             # Nakshatra_Calc looks in rows 2-1000 of S23_NakshatraReadings (27 full
                                             #   nakshatras take 729)
NAKR_COLS = dict(point=1, house=2, nakshatra=3, pada=4, star_lord=5, navamsha=6, navamsha_lord=7, vargottama=8, theme=9,
                 about=10, pada_text=13, planet=16, house_text=19, lords=22)     # each text: may show, take care, check
NAKR_HELP_COL0 = 24                          # Nakshatra_Calc: hidden, the row of each of the four texts, then the sign lord
SIGNR_ROW0 = 4                               # Sign_Calc: Lagna then the nine grahas in rows 4-13 (header row 3)
SIGNR_LAST = 300                             # Sign_Calc looks in rows 2-300 of S23_SignReadings and S23_LagnaRoles
SIGNR_COLS = dict(point=1, house=2, sign=3, role=4, rules=5, theme=6, strengths=7, take_care=8, best_use=9, lord=10)
SIGNR_HELP_COL0 = 12                         # Sign_Calc: hidden, the row of the text, then the sign lord
STDY_DHANA_CELL, STDY_PARI_CELL = "B4", "B5"  # StdYoga_Calc: the Dhana pairs and the exchanges of the chart, in a line each
STDY_ROW0 = 9                                # StdYoga_Calc: the 21 pairs of the seven sign lords (header row 8)
STDY_COLS = dict(a=1, a_rules=2, b=3, b_rules=4, conjunction=5, aspect=6, exchange=7, dhana=8, how=9, low=10, high=11, kind=12)
TREE_ROW0 = 4                                # DashaTree_Calc: bhava_rules.dasha_tree(…, 4) from this row (header row 3)
TREE_COLS = dict(level=1, lord=2, path=3, start=4, end=5, years=6, now=7)
PREDICT_ROW0 = 3                             # Predict_Calc (header row 2); 9 planets
PREDICT_COLS = dict(planet=1, house=2, nature=3, status=4, points=5, dignity=6, dignity_line=7,
                    digbala_line=8, classes=9, class_texts=10, extra=11,
                    moon_strength=15, nature_lines=16, twelfth_line=17, conditions=18, active=19,
                    strength=23, reasons=24, degree_stage=25, age_note=26, readings=27, remedies=32,
                    overall=33, stronger=34, weaker=35, strength_points=36)
COMBUST_COL, AFFLICTED_COL, MILD_COL = 20, 21, 22   # Predict_Calc helper columns
OUTRIGHT_COL = 37                            # Predict_Calc helper: ", with Mars" … (Saturn, Mars or Ketu in its sign)
REM_SLOTS = 299                              # Predict_Calc: S23_Remedies rows 2-300 feed the Remedies column
ASPECT_COL0, MALEFIC_COL = 28, 31            # Predict_Calc helpers: signs the planet's aspects fall on (3); malefics aspecting it
FLAG_ROW0 = 16                               # Predict_Calc: class-rule flags, one row per planet (header row 15)
NATURE_FLAG_ROW0 = 28                        # Predict_Calc: Session 26 line flags, one row per planet (header row 27)
COND_ROW0 = 40                               # Predict_Calc: conditional readings, one row per candidate (header row 39)
DEG_ROW0 = 82                                # Predict_Calc: degree-stage flags, one row per planet (header row 81)
CR_ROW0 = 96                                 # Predict_Calc: her chart readings, one row per S23_ChartReadings row (header row 95)
READINGS_SHOWN = 4                           # Excel lists the first 4 matching readings; a fifth adds MORE_ON_PAGE
MORE_ON_PAGE = "(more on the page)"
# Predict_Calc chart-reading block columns: the row's cells, then 9 columns per planet for each step
CR_TARGET, CR_PSPEC, CR_WSPEC, CR_LORD = 6, 7, 8, 9
CR_HIT, CR_A, CR_P, CR_NA, CR_NP, CR_ON, CR_NON, CR_WITH, CR_FIRST, CR_CUM = 10, 19, 28, 37, 38, 39, 48, 49, 58, 59
CR_CLAIM = 68                                # TRUE unless the row is one of her dignity sentences whose dignity fails
DIGNITY_LABELS = {"exalted": ("Exalted", "Deep Exalted"), "debilitated": ("Debilitated", "Deep Debilitated")}
# LifeArea_Calc (Session 27's 7 steps for the area chosen in B2); life_area_from_sheet() reads it back.
AREA_CELL = "B2"
REF_SIGNLINE_COL, REF_BHAVA_COL0 = 39, 41    # Ref_Calc: sign line per sign; house, short name, significations, people, body
HELP_ROW0 = 3                                # LifeArea_Calc: per-planet helper table in columns AA.. (header row 2)
BLOCK_ROW0, BLOCK_ROWS = 20, 75              # LifeArea_Calc: one block of 75 rows per house of the area (two blocks)
KARAKA_ROW0 = BLOCK_ROW0 + 2 * BLOCK_ROWS + 1
KLINE_ROW0, KLINE_ROWS = KARAKA_ROW0 + 3, 7  # per karaka: in a Dusthana, aspected by each of 5 malefics, strong / weak
PAC_ROW0 = KLINE_ROW0 + 2 * KLINE_ROWS + 1
LINK_ROW0 = PAC_ROW0 + 9
LOVE_ROW0 = LINK_ROW0 + 4                    # LifeArea_Calc: the love-marriage check (3 Dec 2026): her three conditions,
LOVE_REL_ROW0 = LOVE_ROW0 + 3                # then her related lines: Venus's, Rahu's and Ketu's points (8 rows each),
LOVE_REL_ROWS = 3 * br.LOVE_LINES + 3        # Rahu on the 7th or its lord, the Lagna lord in the 5th, the running daśā
LOVE_VERDICT_ROW = LOVE_REL_ROW0 + LOVE_REL_ROWS
LR_ROW0 = LOVE_VERDICT_ROW + 2               # LifeArea_Calc: running counts of the readings per house, one row per reading
SUPPORT_COL, PRESSURE_COL = 19, 20

HEAD_FILL = PatternFill("solid", fgColor="6B1D2B")
HEAD_FONT = Font(bold=True, color="FFFFFF")
INPUT_FILL = PatternFill("solid", fgColor="FFF3D6")
WRAP = Alignment(wrap_text=True, vertical="top")
DATE_FMT = "yyyy-mm-dd hh:mm"


def _rules(path=None):
    return br.load_rules(path or JSON_PATH)


def _head(ws, row, labels, col0=1):
    for j, text in enumerate(labels):
        c = ws.cell(row=row, column=col0 + j, value=text)
        c.fill, c.font = HEAD_FILL, HEAD_FONT
        c.alignment = Alignment(wrap_text=True, vertical="center")


def _ord(x):
    """Excel text expression for the ordinal of cell/expression x (1st, 2nd, 3rd, 4th …)."""
    return (f'{x}&IF(AND(MOD({x},100)>=11,MOD({x},100)<=13),"th",'
            f'CHOOSE(MOD({x},10)+1,"th","st","nd","rd","th","th","th","th","th","th"))')


def _planet_cells(k):
    return dict(name=f"S23_Chart!$A${PLANET_ROW0 + k}", sign=f"S23_Chart!$D${PLANET_ROW0 + k}",
                deg=f"S23_Chart!$C${PLANET_ROW0 + k}", house=f"S23_Chart!$E${PLANET_ROW0 + k}")


def _planets_in(house_expr):
    """Excel text: the planets whose house equals house_expr, joined by ', ' (empty string when none)."""
    parts = "&".join(f'IF(S23_Chart!$E${PLANET_ROW0 + k}={house_expr},S23_Chart!$A${PLANET_ROW0 + k}&", ","")' for k in range(9))
    return parts


# ---- Ref_Calc ----------------------------------------------------------------------------------
def _ref_sheet(ws, rules):
    ref = rules["reference"]
    ws["A1"] = "Lookup tables copied from index.html (do not edit — rebuild with make_session23_xlsx.py)"
    ws["A1"].font = Font(bold=True, color="6B1D2B")
    _head(ws, 2, ["Sign #", "Rāśi", "English", "Lord", "Mode"])
    for i, r in enumerate(ref["RASHI"]):
        for j, v in enumerate([i, r["sanskrit"], r["english"], r["lord"], r["mode"]]):
            ws.cell(row=3 + i, column=1 + j, value=v)
    _head(ws, 2, ["Graha"], col0=7)
    for k, p in enumerate(br.PLANET_ORDER):
        ws.cell(row=3 + k, column=7, value=p)
    _head(ws, 2, ["Graha", "Exalt rāśi", "Exalt °", "Debil rāśi", "Debil °", "MT rāśi", "MT from °", "MT to °"], col0=9)
    for k, p in enumerate(br.PLANET_ORDER):
        ws.cell(row=3 + k, column=9, value=p)
        dd = ref["DIGNITY_DEG"].get(p)
        if dd:
            for j, v in enumerate([dd["exR"], dd["exD"], dd["deR"], dd["deD"], dd["mtR"], dd["mt"][0], dd["mt"][1]]):
                ws.cell(row=3 + k, column=10 + j, value=v)
    _head(ws, 2, [f"sign {s}" for s in range(12)], col0=18)
    for k, p in enumerate(br.PLANET_ORDER):
        for s in range(12):
            ws.cell(row=3 + k, column=18 + s, value=br.dignity(rules, p, s, None)["label"])
    _head(ws, 2, ["Class"], col0=31)
    for i, name in enumerate(br.CLASS_ORDER):
        ws.cell(row=3 + i, column=31, value=name)
    _head(ws, 2, ["Daśā order", "Years"], col0=33)
    for i, p in enumerate(ref["VORDER"]):
        ws.cell(row=3 + i, column=33, value=p)
        ws.cell(row=3 + i, column=34, value=ref["VYEARS"][p])
    _head(ws, 2, ["Nakṣatra", "Lord"], col0=36)
    for i, (name, lord) in enumerate(ref["NAKSHATRAS"]):
        ws.cell(row=3 + i, column=36, value=name)
        ws.cell(row=3 + i, column=37, value=lord)
    _head(ws, 2, ["Sign line (S27)"], col0=REF_SIGNLINE_COL)
    for i in range(12):
        ws.cell(row=3 + i, column=REF_SIGNLINE_COL, value=br.sign_line(rules, i))
    _head(ws, 2, ["House", "Name", "Significations", "People", "Body"], col0=REF_BHAVA_COL0)
    for h in range(1, 13):
        b = ref["BHAVA_INFO"][str(h)]
        for j, v in enumerate([h, br._short_name(b["nm"]), br._clean(b["sig"]), b["rel"], b["body"]]):
            ws.cell(row=2 + h, column=REF_BHAVA_COL0 + j, value=v)
    _head(ws, 2, ["Full name", "Karakas"], col0=REF_FULLNAME_COL)
    for h in range(1, 13):
        b = ref["BHAVA_INFO"][str(h)]
        ws.cell(row=2 + h, column=REF_FULLNAME_COL, value=b["nm"])
        ws.cell(row=2 + h, column=REF_KARAKA_COL, value=", ".join(b["karaka"]))
    _head(ws, 2, ["Tatwa", "Direction", "Varna", "Traits"], col0=REF_RASHI_COL0)
    for i, r in enumerate(ref["RASHI"]):
        for j, v in enumerate([r["tatwa"], r["direction"], r["varna"], ", ".join(r["traits"])]):
            ws.cell(row=3 + i, column=REF_RASHI_COL0 + j, value=v)
    _head(ws, 2, ["Years before (KP)"], col0=REF_KPCUM_COL)
    cum, order = 0, ref["VORDER"] + ref["VORDER"][:-1]
    for i in range(18):                          # a nakṣatra whose star lord is order[i] has its subs from here
        ws.cell(row=3 + i, column=REF_KPCUM_COL, value=cum)
        if i < 17:
            cum += ref["VYEARS"][order[i]]
    _head(ws, 2, ["Qualities", "Signifies", "Combustion effect"], col0=REF_PLANET_COL0)
    for k, p in enumerate(br.PLANET_ORDER):
        kk = ref["KARAKATWAS"][p]
        for j, v in enumerate([kk["qualities"], kk["signifies"], ref["PLANET_PROFILE"][p].get("Combustion Effect", "")]):
            ws.cell(row=3 + k, column=REF_PLANET_COL0 + j, value=v)

    for c in range(1, REF_PLANET_COL0 + 3):
        ws.column_dimensions[L(c)].width = 14


# ---- Chart ---------------------------------------------------------------------------------------
def _chart_sheet(ws, rules):
    ws["A1"] = "Session 23 calculator — set the Lagna and the grahas' signs and degrees; the other sheets recalculate"
    ws["A1"].font = Font(bold=True, size=13, color="6B1D2B")
    ws["A3"] = "Lagna (rising sign, its degree)"
    ws[LAGNA_CELL] = "Simha"
    ws[LAGNA_DEG_CELL] = 15
    ws["D3"] = '=MATCH(B3,S23_Ref_Calc!$B$3:$B$14,0)-1'
    _head(ws, 4, ["Graha", "Sign", "Degree in sign", "Sign # (0-11)", "House from Lagna"])
    sample = {"Moon": 6, "Ketu": 7, "Saturn": 9, "Jupiter": 10, "Mars": 3, "Sun": 2, "Venus": 2, "Mercury": 1, "Rahu": 1}
    names = [r["sanskrit"] for r in rules["reference"]["RASHI"]]
    for k, p in enumerate(br.PLANET_ORDER):
        r = PLANET_ROW0 + k
        ws.cell(row=r, column=1, value=p)
        ws.cell(row=r, column=2, value=names[sample[p]])
        ws.cell(row=r, column=3, value=15)
        ws.cell(row=r, column=4, value=f"=MATCH(B{r},S23_Ref_Calc!$B$3:$B$14,0)-1")
        ws.cell(row=r, column=5, value=f"=MOD(D{r}-$D$3,12)+1")
        for col in (2, 3):
            ws.cell(row=r, column=col).fill = INPUT_FILL
    ws["B3"].fill = ws[LAGNA_DEG_CELL].fill = INPUT_FILL
    moon, sun = PLANET_ROW0 + 1, PLANET_ROW0
    ws["A15"], ws[MOON_LON_CELL] = "Moon longitude (°)", f"=D{moon}*30+C{moon}"
    ws["A16"], ws[SUN_LON_CELL] = "Sun longitude (°)", f"=D{sun}*30+C{sun}"
    ws["A17"], ws[WAXING_CELL] = "Moon waxing (Shukla paksha)?", "=INT(MOD(B15-B16,360)/12)+1<=15"
    ws["A18"], ws[BIRTH_CELL] = "Born (date and time)", datetime.datetime(1990, 5, 15, 6, 30)
    ws["A19"], ws[NOW_CELL] = "Now (overwrite to freeze)", "=NOW()"
    for c in (BIRTH_CELL, NOW_CELL):
        ws[c].number_format, ws[c].fill = DATE_FMT, INPUT_FILL
    ws["A20"], ws[GENDER_CELL] = "Gender (Male / Female / blank)", None
    ws[GENDER_CELL].fill = INPUT_FILL
    ws["A21"], ws[AGE_CELL] = "Age at 'Now' (years)", f"=({NOW_CELL}-{BIRTH_CELL})/365.25"
    ws[AGE_CELL].number_format = "0.00"
    ws["A22"], ws[DAY_CELL] = "Born by day? (yes / no / blank)", None
    ws[DAY_CELL].fill = INPUT_FILL
    ws.cell(row=4, column=RETRO_COL, value="Retrograde? (yes / blank)").fill = HEAD_FILL
    ws.cell(row=4, column=RETRO_COL).font = HEAD_FONT
    for k in range(9):
        ws.cell(row=PLANET_ROW0 + k, column=RETRO_COL).fill = INPUT_FILL
    ws["A23"] = ("Yellow cells are inputs. The Lagna and signs have drop-downs (page spelling). "
                 "Houses count from the Lagna sign. Enter each degree as the degree within its sign (0 to under 30), "
                 "not the absolute longitude; degrees decide Deep Exalted / Deep Debilitated and Moolatrikona. "
                 "Gender and the retrograde column feed the Sessions 24-27 readings (S23_Predict_Calc, S23_LifeArea_Calc). "
                 "Born by day (between sunrise and sunset) and Gender decide Mahā Bhāgya Yoga (S23_Yoga_Calc). "
                 "The Lagna's degree (C3) is used only by the divisional charts (S23_Varga_Calc) and its nakṣatra. "
                 "Columns I-M show each point's nakṣatra, pada, star lord, KP sub lord and Navāṁśa (D9).")
    ws["A23"].alignment = WRAP
    sex = DataValidation(type="list", formula1='"Male,Female"', allow_blank=True, showErrorMessage=True,
                         errorTitle="Gender", error="Choose Male or Female, or leave the cell empty.")
    ws.add_data_validation(sex)
    sex.add(GENDER_CELL)
    day = DataValidation(type="list", formula1='"yes,no"', allow_blank=True, showErrorMessage=True,
                         errorTitle="Born by day", error="Type yes (born between sunrise and sunset) or no, or leave it empty.")
    ws.add_data_validation(day)
    day.add(DAY_CELL)
    yes = DataValidation(type="list", formula1='"yes"', allow_blank=True, showErrorMessage=True,
                         errorTitle="Retrograde", error="Type yes for a retrograde planet, or leave the cell empty.")
    ws.add_data_validation(yes)
    yes.add(f"{L(RETRO_COL)}{PLANET_ROW0}:{L(RETRO_COL)}{PLANET_ROW0 + 8}")
    # the drop-downs list cells on their own sheet: a list on another sheet is saved by Excel in a form openpyxl
    # cannot read ("Data Validation extension is not supported"), so each sheet keeps a hidden copy of its list
    for i in range(12):
        ws.cell(row=3 + i, column=SIGN_LIST_COL, value=f"=S23_Ref_Calc!$B${3 + i}")
    ws.column_dimensions[L(SIGN_LIST_COL)].hidden = True
    signs = f"${L(SIGN_LIST_COL)}$3:${L(SIGN_LIST_COL)}$14"
    dv = DataValidation(type="list", formula1=f"={signs}", allow_blank=False,
                        showErrorMessage=True, errorTitle="Pick a rashi from the list",
                        error="Choose the sign from the drop-down — the list's spelling is the one the formulas look up.")
    ws.add_data_validation(dv)
    dv.add("B3")
    dv.add(f"B{PLANET_ROW0}:B{PLANET_ROW0 + 8}")
    deg = DataValidation(type="decimal", operator="between", formula1="0", formula2="29.999999", allow_blank=False,
                         showErrorMessage=True, errorTitle="Degree within the sign",
                         error="Enter the degree inside the sign: 0 up to (but not including) 30.")
    ws.add_data_validation(deg)
    deg.add(f"C{PLANET_ROW0}:C{PLANET_ROW0 + 8}")
    deg.add(LAGNA_DEG_CELL)
    ws.column_dimensions["A"].width = 30
    for c in "BCDEF":
        ws.column_dimensions[c].width = 18
    _nakshatra_columns(ws)


def _nakshatra_columns(ws):
    """Each point's nakṣatra, pada, star lord, KP sub lord (nakshatra.py) and Navāṁśa (S23_Varga_Calc), as on the page."""
    names, lords = "S23_Ref_Calc!$AJ$3:$AJ$29", "S23_Ref_Calc!$AK$3:$AK$29"
    cum = f"S23_Ref_Calc!${L(REF_KPCUM_COL)}$3:${L(REF_KPCUM_COL)}$20"
    c, n, d = NAK_COL0, L(NAK_HELP_COL0), L(NAK_HELP_COL0 + 1)
    _head(ws, 4, ["Nakṣatra", "Pada", "Star lord", "Sub lord (KP)", "D9 (Navāṁśa)"], col0=c)
    _head(ws, 4, ["Nakṣatra # (0-26)", "Degree in it"], col0=NAK_HELP_COL0)
    d9 = L(VARGA_COL0 + vg.DIVISIONS.index(9))
    for k, r in enumerate([3] + [PLANET_ROW0 + i for i in range(9)]):
        lon = f"MOD($D{r}*30+$C{r},360)"
        ws.cell(row=r, column=NAK_HELP_COL0, value=f"={_star_index(lon)}")
        ws.cell(row=r, column=NAK_HELP_COL0 + 1, value=f"={_star_part(lon, f'{n}{r}')}")
        ws.cell(row=r, column=c, value=f"=INDEX({names},{n}{r}+1)")
        ws.cell(row=r, column=c + 1, value=f"=MIN(INT(({d}{r}+{NAK_EPS})/((360/27)/4))+1,4)")
        ws.cell(row=r, column=c + 2, value=f"=INDEX({lords},{n}{r}+1)")
        i0 = f"MOD({n}{r},9)"
        ws.cell(row=r, column=c + 3, value=f"=INDEX({VO_RANGE},MOD(MIN(MATCH(INDEX({cum},{i0}+1)+({d}{r}+{NAK_EPS})*9,{cum},1)-1,{i0}+8),9)+1)")
        ws.cell(row=r, column=c + 4, value=f"=S23_Varga_Calc!${d9}${VARGA_ROW0 + k}")
    for j, w in enumerate((18, 7, 12, 14, 14)):
        ws.column_dimensions[L(c + j)].width = w
    for col in (NAK_HELP_COL0, NAK_HELP_COL0 + 1):
        ws.column_dimensions[L(col)].hidden = True


# ---- Classes_Calc ---------------------------------------------------------------------------------
def _classes_sheet(ws, rules):
    ref_names = "S23_Ref_Calc!$B$3:$B$14"
    _head(ws, 3, ["Class", "House", "Rāśi", "Planets in it", "Lord", "Lord sits in house"])
    ws["A1"] = "The ten classes for this chart — houses are counted from the Lagna on the Chart sheet"
    ws["A1"].font = Font(bold=True, color="6B1D2B")
    row = CLASS_ROW0
    for cls in rules["classes"]:
        houses = cls["houses"] if cls["houses"] else [None]
        for h in houses:
            ws.cell(row=row, column=1, value=cls["name"])
            ws.cell(row=row, column=2, value=h if h is not None else f"=$C${BADHAKA_ROW}")
            ws.cell(row=row, column=3, value=f"=INDEX({ref_names},MOD(S23_Chart!$D$3+B{row}-1,12)+1)")
            ws.cell(row=row, column=15, value=f"={_planets_in(f'$B{row}')}")
            ws.cell(row=row, column=4, value=f'=IF(O{row}="","",LEFT(O{row},LEN(O{row})-2))')
            ws.cell(row=row, column=5, value=f"=INDEX(S23_Ref_Calc!$D$3:$D$14,MOD(S23_Chart!$D$3+B{row}-1,12)+1)")
            ws.cell(row=row, column=6, value=f"=INDEX(S23_Chart!$E${PLANET_ROW0}:$E${PLANET_ROW0 + 8},MATCH(E{row},S23_Chart!$A${PLANET_ROW0}:$A${PLANET_ROW0 + 8},0))")
            row += 1
    assert row - CLASS_ROW0 == CLASS_ROWS, (row, CLASS_ROWS)
    ws.cell(row=CLASS_ROW0 - 1, column=15, value="(helper)")
    # Badhaka
    ws.cell(row=BADHAKA_ROW - 2, column=1, value="Badhaka for this Lagna").font = Font(bold=True, color="6B1D2B")
    _head(ws, BADHAKA_ROW - 1, ["", "Mode", "House", "Rāśi", "Badhakādhipati", "Planets in it"])
    r = BADHAKA_ROW
    ws.cell(row=r, column=1, value="Badhaka sthāna")
    ws.cell(row=r, column=2, value="=INDEX(S23_Ref_Calc!$E$3:$E$14,S23_Chart!$D$3+1)")
    ws.cell(row=r, column=3, value="=INDEX(S23_Badhaka!$B$2:$B$4,MATCH(B%d,S23_Badhaka!$A$2:$A$4,0))" % r)
    ws.cell(row=r, column=4, value=f"=INDEX({ref_names},MOD(S23_Chart!$D$3+C{r}-1,12)+1)")
    ws.cell(row=r, column=5, value=f"=INDEX(S23_Ref_Calc!$D$3:$D$14,MOD(S23_Chart!$D$3+C{r}-1,12)+1)")
    ws.cell(row=r, column=15, value=f"={_planets_in(f'$C{r}')}")
    ws.cell(row=r, column=6, value=f'=IF(O{r}="","",LEFT(O{r},LEN(O{r})-2))')
    # house x class matrix
    ws.cell(row=MATRIX_ROW0 - 1, column=1, value="House × class (1 = the house belongs to the class)").font = Font(bold=True, color="6B1D2B")
    _head(ws, MATRIX_ROW0, ["House", "Rāśi"] + br.CLASS_ORDER + ["Classes"])
    houses_of = {c["name"]: c["houses"] for c in rules["classes"]}
    for h in range(1, 13):
        r = MATRIX_ROW0 + h
        ws.cell(row=r, column=1, value=h)
        ws.cell(row=r, column=2, value=f"=INDEX({ref_names},MOD(S23_Chart!$D$3+A{r}-1,12)+1)")
        for k, name in enumerate(br.CLASS_ORDER):
            if name == "Badhaka":
                f = f"=IF($A{r}=$C${BADHAKA_ROW},1,0)"
            else:
                f = "=IF(OR(" + ",".join(f"$A{r}={x}" for x in houses_of[name]) + "),1,0)"
            ws.cell(row=r, column=3 + k, value=f)
        joined = "&".join(f'IF({L(3 + k)}{r}=1,", "&{L(3 + k)}${MATRIX_ROW0},"")' for k in range(10))
        ws.cell(row=r, column=13, value=f"=MID({joined},3,300)")
    # house lords
    ws.cell(row=HOUSELORD_ROW0 - 2, column=1, value="Lord of each house").font = Font(bold=True, color="6B1D2B")
    _head(ws, HOUSELORD_ROW0 - 1, ["House", "Rāśi", "Lord"])
    for h in range(1, 13):
        r = HOUSELORD_ROW0 + h - 1
        ws.cell(row=r, column=1, value=h)
        ws.cell(row=r, column=2, value=f"=INDEX({ref_names},MOD(S23_Chart!$D$3+A{r}-1,12)+1)")
        ws.cell(row=r, column=3, value=f"=INDEX(S23_Ref_Calc!$D$3:$D$14,MOD(S23_Chart!$D$3+A{r}-1,12)+1)")
    for c, w in zip("ABCDEFGH", (16, 8, 14, 30, 14, 18, 12, 12)):
        ws.column_dimensions[c].width = w
    for c in "IJKL":
        ws.column_dimensions[c].width = 12
    ws.column_dimensions["M"].width = 40
    ws.column_dimensions["O"].hidden = True


# ---- Roles_Calc ---------------------------------------------------------------------------------
def _roles_sheet(ws):
    ws["A1"] = "Roles of the grahas for the daśā linking (1 = holds the role); Rahu and Ketu can only occupy"
    ws["A1"].font = Font(bold=True, color="6B1D2B")
    _head(ws, 2, ["Graha"] + br.ROLE_ORDER + ["Roles"])
    hl = lambda h: f"S23_Classes_Calc!$C${HOUSELORD_ROW0 + h - 1}"
    bad_house, bad_lord = f"S23_Classes_Calc!$C${BADHAKA_ROW}", f"S23_Classes_Calc!$E${BADHAKA_ROW}"
    for k, p in enumerate(br.PLANET_ORDER):
        r = ROLES_ROW0 + k
        house = f"S23_Chart!$E${PLANET_ROW0 + k}"
        ws.cell(row=r, column=1, value=p)
        flags = [
            f"=IF(OR({hl(2)}=$A{r},{hl(7)}=$A{r}),1,0)",
            f"=IF(OR({house}=2,{house}=7),1,0)",
            f"=IF({bad_lord}=$A{r},1,0)",
            f"=IF({house}={bad_house},1,0)",
            f"=IF(OR({hl(6)}=$A{r},{hl(8)}=$A{r},{hl(12)}=$A{r}),1,0)",
            f"=IF(OR({hl(3)}=$A{r},{hl(6)}=$A{r},{hl(11)}=$A{r}),1,0)",
        ]
        for j, f in enumerate(flags):
            ws.cell(row=r, column=2 + j, value=f)
        joined = "&".join(f'IF({L(2 + j)}{r}=1,", "&{L(2 + j)}$2,"")' for j in range(6))
        ws.cell(row=r, column=8, value=f"=MID({joined},3,300)")
    ws.column_dimensions["A"].width = 12
    for j in range(2, 8):
        ws.column_dimensions[L(j)].width = 15
    ws.column_dimensions["H"].width = 60


# ---- Dasha_Calc ---------------------------------------------------------------------------------
VO_RANGE, VY_RANGE = "S23_Ref_Calc!$AG$3:$AG$11", "S23_Ref_Calc!$AH$3:$AH$11"   # the daśā order and its years
NAK_EPS = "0.000000001"     # nakshatra.EPS: a point exactly on a nakshatra, pada or sub starts the next one


def _star_index(lon):
    """Excel: the nakshatra (0-26) of longitude expression `lon` (0-360), as nakshatra.star_of — a hair below 360° is 0."""
    i = f"INT(({lon}+{NAK_EPS})/(360/27))"
    return f"IF({i}>=27,0,{i})"


def _star_part(lon, idx):
    """Excel: the degrees into nakshatra `idx` (a cell) of longitude expression `lon`, never below 0."""
    return f"IF(INT(({lon}+{NAK_EPS})/(360/27))>=27,0,MAX(0,{lon}-{idx}*(360/27)))"


def _dasha_sheet(ws):
    vo, vy, nk = VO_RANGE, VY_RANGE, "S23_Ref_Calc!$AK$3:$AK$29"
    ws["A1"] = "Vimśottarī daśā from the Moon's birth-star (365.25-day years, as on the page)"
    ws["A1"].font = Font(bold=True, color="6B1D2B")
    rows = [(2, "Moon longitude (°)", f"=S23_Chart!{MOON_LON_CELL}"),
            (3, "Nakṣatra # (0-26)", f"={_star_index('MOD(B2,360)')}"),
            (4, "Nakṣatra lord", f"=INDEX({nk},B3+1)"),
            (5, "Part of the nakṣatra already gone", f"={_star_part('MOD(B2,360)', 'B3')}/(360/27)"),
            (6, "Index of that lord in the daśā order", f"=MATCH(B4,{vo},0)-1"),
            (7, "Virtual start of the first Mahādaśā", f"=S23_Chart!{BIRTH_CELL}-B5*INDEX({vy},B6+1)*365.25")]
    for r, label, f in rows:
        ws.cell(row=r, column=1, value=label)
        ws.cell(row=r, column=2, value=f)
    ws["B7"].number_format = DATE_FMT
    _tara_block(ws, nk)
    ws.cell(row=DASHA_CUR_ROW, column=1, value="Running Mahādaśā")
    ws.cell(row=DASHA_CUR_ROW + 1, column=1, value="Running Bhukti")
    ws.cell(row=DASHA_CUR_ROW + 2, column=1, value="Row of the running Bhukti (below)")
    last = DASHA_ROW0 + 80
    ws.cell(row=DASHA_CUR_ROW + 2, column=2, value=f"=IFERROR(MATCH(1,G{DASHA_ROW0}:G{last},0),1)")
    ws.cell(row=DASHA_CUR_ROW, column=2, value=f"=INDEX(C{DASHA_ROW0}:C{last},B{DASHA_CUR_ROW + 2})")
    ws.cell(row=DASHA_CUR_ROW + 1, column=2, value=f"=INDEX(D{DASHA_ROW0}:D{last},B{DASHA_CUR_ROW + 2})")
    ws.cell(row=DASHA_CUR_ROW + 3, column=1, value="A daśā is running at 'Now'?")
    ws.cell(row=DASHA_CUR_ROW + 3, column=2, value=f"=ISNUMBER(MATCH(1,G{DASHA_ROW0}:G{last},0))")
    # Mahādaśā table
    _head(ws, 12, ["#", "Mahādaśā lord", "Years", "Starts", "Ends", "Troublesome star"])
    for i in range(9):
        r = 13 + i
        ws.cell(row=r, column=1, value=i)
        ws.cell(row=r, column=2, value=f"=INDEX({vo},MOD($B$6+A{r},9)+1)")
        ws.cell(row=r, column=3, value=f"=INDEX({vy},MATCH(B{r},{vo},0))")
        ws.cell(row=r, column=4, value="=$B$7" if i == 0 else f"=E{r - 1}")
        ws.cell(row=r, column=5, value=f"=D{r}+C{r}*365.25")
        ws.cell(row=r, column=DASHA_MAHA_TARA_COL, value=_tara_of(f"B{r}"))
        for c in (4, 5):
            ws.cell(row=r, column=c).number_format = DATE_FMT
    # Bhukti table
    _head(ws, DASHA_ROW0 - 1, ["Mahādaśā #", "Bhukti #", "Mahādaśā", "Bhukti", "Starts", "Ends", "Running?",
                               "Bhukti lord's troublesome star", "Both troublesome?"])
    for k in range(81):
        r = DASHA_ROW0 + k
        i, j = divmod(k, 9)
        ws.cell(row=r, column=1, value=i)
        ws.cell(row=r, column=2, value=j)
        ws.cell(row=r, column=3, value=f"=INDEX($B$13:$B$21,A{r}+1)")
        ws.cell(row=r, column=4, value=f"=INDEX({vo},MOD(MATCH(C{r},{vo},0)-1+B{r},9)+1)")
        ws.cell(row=r, column=5, value=f"=INDEX($D$13:$D$21,A{r}+1)" if j == 0 else f"=F{r - 1}")
        ws.cell(row=r, column=6, value=(f"=E{r}+INDEX($C$13:$C$21,A{r}+1)*INDEX({vy},MATCH(D{r},{vo},0))/120*365.25"))
        ws.cell(row=r, column=7, value=f"=IF(AND(E{r}<=S23_Chart!{NOW_CELL},S23_Chart!{NOW_CELL}<F{r}),1,0)")
        t = L(DASHA_BHUKTI_TARA_COL)
        ws.cell(row=r, column=DASHA_BHUKTI_TARA_COL, value=_tara_of(f"D{r}"))
        ws.cell(row=r, column=DASHA_BHUKTI_TARA_COL + 1,
                value=f'=IF(AND({t}{r}<>"",INDEX(${L(DASHA_MAHA_TARA_COL)}$13:${L(DASHA_MAHA_TARA_COL)}$21,A{r}+1)<>""),1,0)')
        for c in (5, 6):
            ws.cell(row=r, column=c).number_format = DATE_FMT
    _dasha_chain(ws, vo, vy, last)
    pink = PatternFill("solid", fgColor="FBEAF0")
    m, t = L(DASHA_MAHA_TARA_COL), L(DASHA_BHUKTI_TARA_COL)
    ws.conditional_formatting.add(f"A13:{m}21", FormulaRule(formula=[f'${m}13<>""'], fill=pink))
    ws.conditional_formatting.add(f"A{DASHA_ROW0}:{L(DASHA_BHUKTI_TARA_COL + 1)}{last}",
                                  FormulaRule(formula=[f'${L(DASHA_BHUKTI_TARA_COL + 1)}{DASHA_ROW0}=1'], fill=pink))
    ws.column_dimensions["A"].width = 38
    for c in "BCDEFG":
        ws.column_dimensions[c].width = 18
    ws.column_dimensions[t].width = 22
    ws.column_dimensions[L(DASHA_BHUKTI_TARA_COL + 1)].width = 14


def _tara_lords_range(k):
    """Column k (0 tārā … 3 lord) of the troublesome-star block, as an absolute range."""
    c = L(DASHA_TARA_COL0 + k)
    return f"${c}${DASHA_TARA_ROW0}:${c}${DASHA_TARA_ROW0 + 2}"


def _tara_of(lord_cell):
    """The troublesome tārā whose star this lord rules, or "" (bhava_rules.tara_lords)."""
    return f'=IFERROR(INDEX({_tara_lords_range(0)},MATCH({lord_cell},{_tara_lords_range(3)},0)),"")'


def _tara_block(ws, nk):
    """The troublesome daśās (request of 13 Dec 2026; bhava_rules.tara_lords): counting the birth star as 1, the 3rd,
    5th and 7th stars (Vipat, Pratyak, Vadha) and their lords; the native struggles in the daśās of these lords."""
    r0, c0, names = DASHA_TARA_ROW0, DASHA_TARA_COL0, "S23_Ref_Calc!$AJ$3:$AJ$29"
    _head(ws, r0 - 1, ["Troublesome tārā", "Star from the birth star", "Nakṣatra", "Lord"], col0=c0)
    for k, (tara, count, meaning) in enumerate(br.TARA_TROUBLE):
        r, n = r0 + k, f"{L(c0 + 1)}{r0 + k}"
        ws.cell(row=r, column=c0, value=tara)
        ws.cell(row=r, column=c0 + 1, value=count)
        ws.cell(row=r, column=c0 + 2, value=f"=INDEX({names},MOD($B$3+{n}-1,27)+1)")
        ws.cell(row=r, column=c0 + 3, value=f"=INDEX({nk},MOD($B$3+{n}-1,27)+1)")
    ws.cell(row=r0 + 3, column=c0, value=(
        "Counting the birth star as 1: the 3rd (Vipat, danger), 5th (Pratyak, obstacles) and 7th (Vadha, destruction) "
        "stars. The native struggles in the daśās of their lords — marked in the tables below."))


def _dasha_chain(ws, vo, vy, last):
    """S29 pp.5, 11 (bhava_rules.dasha_chain / sub_periods): the running Mahādaśā, Bhukti, Pratyantara, Sookshma and
    Prāṇa, and the nine periods inside the running Bhukti, Pratyantara and Sookshma. Empty when no daśā runs at 'Now'."""
    run, now = f"$B${DASHA_CUR_ROW + 3}", f"S23_Chart!{NOW_CELL}"
    on = lambda f: f'=IF({run},{f},"")'
    c0 = DASHA_CHAIN_ROW0
    ws.cell(row=c0 - 2, column=1, value="Running now (Session 29): Mahādaśā › Bhukti › Pratyantara › Sookshma › Prāṇa").font = Font(bold=True, color="6B1D2B")
    _head(ws, c0 - 1, ["Level", "Lord", "Starts", "Ends", "Years", "# in its table below"])
    for j, level in enumerate(br.DASHA_LEVELS):
        ws.cell(row=c0 + j, column=1, value=level)
    mi = f"INT(($B${DASHA_CUR_ROW + 2}-1)/9)+1"
    ws.cell(row=c0, column=2, value=on(f"$B${DASHA_CUR_ROW}"))
    for c, src in ((3, "D"), (4, "E"), (5, "C")):
        ws.cell(row=c0, column=c, value=on(f"INDEX(${src}$13:${src}$21,{mi})"))
    ws.cell(row=c0 + 1, column=2, value=on(f"$B${DASHA_CUR_ROW + 1}"))
    for c, src in ((3, "E"), (4, "F")):
        ws.cell(row=c0 + 1, column=c, value=on(f"INDEX(${src}${DASHA_ROW0}:${src}${last},$B${DASHA_CUR_ROW + 2})"))
    ws.cell(row=c0 + 1, column=5, value=on(f"$E${c0}*INDEX({vy},MATCH($B${c0 + 1},{vo},0))/120"))
    titles = ("The nine Pratyantaras of the running Bhukti", "The nine Sookshmas of the running Pratyantara",
              "The nine Prāṇas of the running Sookshma")
    for t, title in enumerate(titles):
        parent, t0, chain_row = c0 + 1 + t, DASHA_PRAT_ROW0 + t * DASHA_SUB_STEP, c0 + 2 + t
        ws.cell(row=t0 - 2, column=1, value=title).font = Font(bold=True, color="6B1D2B")
        _head(ws, t0 - 1, ["#", "Lord", "Starts", "Ends", "Years", "Running?"])
        for j in range(9):
            r = t0 + j
            ws.cell(row=r, column=1, value=j + 1)
            ws.cell(row=r, column=2, value=on(f"INDEX({vo},MOD(MATCH($B${parent},{vo},0)-1+{j},9)+1)"))
            ws.cell(row=r, column=3, value=on(f"$C${parent}") if j == 0 else f"=D{r - 1}")
            # the ninth ends exactly where its parent ends (start + years), as sub_periods()
            ws.cell(row=r, column=4, value=on(f"C{r}+E{r}*365.25" if j < 8 else f"$C${parent}+$E${parent}*365.25"))
            ws.cell(row=r, column=5, value=on(f"$E${parent}*INDEX({vy},MATCH(B{r},{vo},0))/120"))
            ws.cell(row=r, column=6, value=f"=IF({run},IF(AND(C{r}<={now},{now}<D{r}),1,0),0)")
            for c in (3, 4):
                ws.cell(row=r, column=c).number_format = DATE_FMT
        idx = f"$F${chain_row}"
        ws.cell(row=chain_row, column=6, value=on(f"IFERROR(MATCH(1,$F${t0}:$F${t0 + 8},0),9)"))
        for c, src in ((2, "B"), (3, "C"), (4, "D"), (5, "E")):
            ws.cell(row=chain_row, column=c, value=on(f"INDEX(${src}${t0}:${src}${t0 + 8},{idx})"))
    for r in range(c0, c0 + 5):
        for c in (3, 4):
            ws.cell(row=r, column=c).number_format = DATE_FMT


# ---- DashaTree_Calc -----------------------------------------------------------------------------
def _dasha_tree_sheet(ws):
    """Every period down to Sookshma in reading order, as bhava_rules.dasha_tree(…, 4): the Mahādaśās and Bhuktis
    from S23_Dasha_Calc, the deeper periods as sub_periods() (the ninth ends where its parent ends). Each level is an
    Excel outline level under its parent, the parent row above its periods, so the outline buttons 1 2 3 4 open every
    period to that level and + / − one period; the file opens at the Bhuktis, like the page."""
    vo, vy, c = VO_RANGE, VY_RANGE, TREE_COLS
    B, C, D, E, F, G = (L(c[k]) for k in ("lord", "path", "start", "end", "years", "now"))
    dc, now = PREFIX + "Dasha_Calc", f"S23_Chart!{NOW_CELL}"
    ws["A1"] = "Vimśottarī daśā: every Mahādaśā, Bhukti, Pratyantara and Sookshma (365.25-day years, as on the page)"
    ws["A1"].font = Font(bold=True, color="6B1D2B")
    ws["A2"] = ("Open and close the levels with the outline buttons 1 2 3 4 at the top left (1 the Mahādaśās, 2 with "
                "their Bhuktis, 3 with the Pratyantaras, 4 with the Sookshmas), or with + and − beside a row. The Prāṇas "
                "of the running Sookshma are on S23_Dasha_Calc; on the page, ⇊ opens any row down to Prāṇa.")
    _head(ws, TREE_ROW0 - 1, ["Level", "Lord", "Mahādaśā – Bhukti – Pratyantara – Sookshma", "Starts", "Ends", "Years",
                              "Running now"])
    nxt = [TREE_ROW0]

    def row(level, lord, start, end, years, path):
        r = nxt[0]
        nxt[0] += 1
        ws.cell(row=r, column=c["level"], value=br.DASHA_LEVELS[level])
        cell = ws.cell(row=r, column=c["lord"], value=lord)
        cell.alignment = Alignment(indent=2 * level)
        if level == 0:
            cell.font = Font(bold=True)
        ws.cell(row=r, column=c["path"], value=path)
        for k, v in (("start", start), ("end", end)):
            ws.cell(row=r, column=c[k], value=v).number_format = DATE_FMT
        ws.cell(row=r, column=c["years"], value=years)
        ws.cell(row=r, column=c["now"], value=f'=IF(AND({D}{r}<={now},{now}<{E}{r}),"◀ now","")')
        dim = ws.row_dimensions[r]
        if level:
            dim.outlineLevel = level
        dim.hidden = level >= 2                      # opens at the Bhuktis
        dim.collapsed = level in (1, 2)              # their periods are folded under them
        return r

    def kids(p, level):                              # the nine periods inside row p, each followed by its own
        prev = None
        for j in range(9):
            r = nxt[0]
            row(level, f"=INDEX({vo},MOD(MATCH({B}{p},{vo},0)-1+{j},9)+1)",
                f"={D}{p}" if j == 0 else f"={E}{prev}",
                f"={D}{r}+{F}{r}*365.25" if j < 8 else f"={D}{p}+{F}{p}*365.25",
                f"={F}{p}*INDEX({vy},MATCH({B}{r},{vo},0))/120", f'={C}{p}&" – "&{B}{r}')
            if level < 3:
                kids(r, level + 1)
            prev = r

    for i in range(9):
        m = 13 + i
        p = nxt[0]
        row(0, f"={dc}!$B${m}", f"={dc}!$D${m}", f"={dc}!$E${m}", f"={dc}!$C${m}", f"={B}{p}")
        for j in range(9):
            k, r = DASHA_ROW0 + 9 * i + j, nxt[0]
            row(1, f"={dc}!$D${k}", f"={dc}!$E${k}", f"={dc}!$F${k}",
                f"={F}{p}*INDEX({vy},MATCH({B}{r},{vo},0))/120", f'={C}{p}&" – "&{B}{r}')
            kids(r, 2)
    last = nxt[0] - 1
    ws.conditional_formatting.add(f"A{TREE_ROW0}:{G}{last}",
                                  FormulaRule(formula=[f'${G}{TREE_ROW0}<>""'], fill=PatternFill("solid", fgColor="FFF4D6")))
    ws.sheet_properties.outlinePr = Outline(summaryBelow=False, summaryRight=True)
    ws.sheet_format.outlineLevelRow = 3
    ws.freeze_panes = f"A{TREE_ROW0}"
    for col, w in (("level", 14), ("lord", 16), ("path", 46), ("start", 18), ("end", 18), ("years", 12), ("now", 12)):
        ws.column_dimensions[L(c[col])].width = w


# ---- Predict_Calc -------------------------------------------------------------------------------
def _predict_sheet(ws, rules):
    n_rules = len(rules["class_rules"])
    ws["A1"] = "Graha + bhāva for this chart — the text is looked up in GrahaInBhava, ClassRules, DignityEffect and Digbala"
    ws["A1"].font = Font(bold=True, color="6B1D2B")
    _head(ws, 2, ["Graha", "House", "Nature", "Status", "Reading (taught / curated text)", "Dignity", "Dignity line",
                  "Digbala line", "Classes of the house", "Class-rule texts", "Recording extra points", "Row in GrahaInBhava", "Digbala house", "Digbala lost"])
    for k, p in enumerate(br.PLANET_ORDER):
        r = PREDICT_ROW0 + k
        pc = _planet_cells(k)
        n, d = f"({pc['sign']}+1)", pc["deg"]
        exR, exD, deR, deD, mtR, mt0, mt1 = (f"S23_Ref_Calc!${c}${3 + k}" for c in "JKLMNOP")
        base = f"INDEX(S23_Ref_Calc!$R${3 + k}:$AC${3 + k},{n})"
        dignity = (f'=IF({base}="Exalted",'
                   f'IF(AND({n}={mtR},{d}>{exD}),IF(AND({d}>={mt0},{d}<={mt1}),"Own (Moolatrikona)","Own House"),'
                   f'IF(AND({n}={exR},ABS({d}-{exD})<=1),"Deep Exalted","Exalted")),'
                   f'IF({base}="Debilitated",IF(AND({n}={deR},ABS({d}-{deD})<=1),"Deep Debilitated","Debilitated"),'
                   f'IF({base}="Own (Moolatrikona)",IF(AND({d}>={mt0},{d}<={mt1}),"Own (Moolatrikona)","Own House"),{base})))')
        # Session 26: Jupiter, Venus, Mercury, Moon benefic; the Sun a mild malefic; the rest malefic
        benefic = ",".join(f'$A{r}="{b}"' for b in br.BENEFICS)
        nature = f'=IF(OR({benefic}),"benefic",IF($A{r}="{br.MILD_MALEFIC}","mild malefic","malefic"))'
        ws.cell(row=r, column=1, value=p)
        ws.cell(row=r, column=2, value=f"={pc['house']}")
        ws.cell(row=r, column=3, value=nature)
        ws.cell(row=r, column=4, value=f"=INDEX(S23_GrahaInBhava!$E$1:$E$300,$L{r})")
        ws.cell(row=r, column=5, value=f"=INDEX(S23_GrahaInBhava!$C$1:$C$300,$L{r})")
        ws.cell(row=r, column=6, value=dignity)
        ws.cell(row=r, column=7, value=f'=IFERROR($F{r}&": "&INDEX(S23_DignityEffect!$C$2:$C$10,MATCH($F{r},S23_DignityEffect!$A$2:$A$10,0)),"")')
        ws.cell(row=r, column=8, value=(
            f'=IF($B{r}=$M{r},$A{r}&" gains directional strength (digbala) in the "&{_ord(f"$B{r}")}&" house.",'
            f'IF($B{r}=$N{r},$A{r}&" loses directional strength (digbala) in the "&{_ord(f"$B{r}")}&" house, '
            f'opposite its strongest house, the "&{_ord(f"$M{r}")}&".",""))'))
        ws.cell(row=r, column=9, value=f"=INDEX(S23_Classes_Calc!$M${MATRIX_ROW0 + 1}:$M${MATRIX_ROW0 + 12},$B{r})")
        fr = FLAG_ROW0 + k
        joined = "&".join(f'IF({L(2 + m)}{fr}=1,CHAR(10)&IF(AND($C{r}="mild malefic",S23_ClassRules!$B${2 + m}="malefic"),"(mild) ","")'
                          f'&S23_ClassRules!$D${2 + m},"")' for m in range(n_rules))
        ws.cell(row=r, column=10, value=f"=MID({joined},2,32000)")
        ws.cell(row=r, column=11, value=f"=INDEX(S23_GrahaInBhava!$D$1:$D$300,$L{r})")
        ws.cell(row=r, column=12, value=(f"=SUMPRODUCT((S23_GrahaInBhava!$A$2:$A$300=$A{r})*(S23_GrahaInBhava!$B$2:$B$300=$B{r})"
                                         f"*ROW(S23_GrahaInBhava!$A$2:$A$300))"))
        ws.cell(row=r, column=13, value=f"=IFERROR(INDEX(S23_Digbala!$B$2:$B$8,MATCH($A{r},S23_Digbala!$A$2:$A$8,0)),0)")
        ws.cell(row=r, column=14, value=f"=IFERROR(INDEX(S23_Digbala!$C$2:$C$8,MATCH($A{r},S23_Digbala!$A$2:$A$8,0)),0)")
    # class-rule flags
    ws.cell(row=FLAG_ROW0 - 2, column=1, value="Which ClassRules rows apply to each graha (1 = applies)").font = Font(bold=True, color="6B1D2B")
    _head(ws, FLAG_ROW0 - 1, ["Graha"] + [f"rule {m + 1}" for m in range(n_rules)])
    matrix = f"S23_Classes_Calc!$C${MATRIX_ROW0 + 1}:$L${MATRIX_ROW0 + 12}"
    for k, p in enumerate(br.PLANET_ORDER):
        fr, pr = FLAG_ROW0 + k, PREDICT_ROW0 + k
        ws.cell(row=fr, column=1, value=p)
        for m in range(n_rules):
            cr = 2 + m
            f = (f'=IF(AND(INDEX({matrix},$B{pr},MATCH(S23_ClassRules!$A${cr},S23_Ref_Calc!$AE$3:$AE$12,0))=1,'
                 f'OR(S23_ClassRules!$B${cr}="any",S23_ClassRules!$B${cr}=IF($C{pr}="mild malefic","malefic",$C{pr})),'
                 f'NOT(ISNUMBER(SEARCH(", "&$B{pr}&",",", "&S23_ClassRules!$C${cr}&","))),'
                 f'OR(S23_ClassRules!$F${cr}<>"not weak",${L(PREDICT_COLS["strength"])}${pr}<>"weak")),1,0)')
            ws.cell(row=fr, column=2 + m, value=f)
    _predict_s24_27(ws, rules)
    _predict_s28_29(ws, rules)
    _predict_s25_class(ws, rules)
    _predict_remedies(ws)
    for c, w in zip("ABCDEFGHIJK", (12, 7, 9, 10, 60, 20, 50, 50, 28, 60, 60)):
        ws.column_dimensions[c].width = w
    for c in "OPQRS":
        ws.column_dimensions[c].width = 50
    for c in (24, 25, 27):
        ws.column_dimensions[L(c)].width = 50
    for r in range(PREDICT_ROW0, PREDICT_ROW0 + 9):
        for c in (5, 7, 8, 10, 11, 16, 17, 18, 24, 25, 27):
            ws.cell(row=r, column=c).alignment = WRAP


def _predict_s24_27(ws, rules):
    """Sessions 23 (2024) - 27 on S23_Predict_Calc: the Moon's paksha strength, the Session 26 lines for a benefic or
    malefic in the house, the 12th-house line and the conditional readings (bhava_rules.chart_conditions)."""
    P = lambda name: PREDICT_ROW0 + br.PLANET_ORDER.index(name)          # a planet's row on this sheet
    house = lambda name: f"$B${P(name)}"
    sign = lambda name: f"S23_Chart!$D${PLANET_ROW0 + br.PLANET_ORDER.index(name)}"
    aff = lambda name: f"${L(AFFLICTED_COL)}${P(name)}"
    retro = lambda name: f'S23_Chart!${L(RETRO_COL)}${PLANET_ROW0 + br.PLANET_ORDER.index(name)}="yes"'
    lord = lambda h: f"S23_Classes_Calc!$C${HOUSELORD_ROW0 + h - 1}"
    house_of = lambda expr: f"INDEX($B${PREDICT_ROW0}:$B${PREDICT_ROW0 + 8},MATCH({expr},$A${PREDICT_ROW0}:$A${PREDICT_ROW0 + 8},0))"
    sign_of = lambda expr: f"INDEX(S23_Chart!$D${PLANET_ROW0}:$D${PLANET_ROW0 + 8},MATCH({expr},S23_Chart!$A${PLANET_ROW0}:$A${PLANET_ROW0 + 8},0))"
    age, gender = f"S23_Chart!{AGE_CELL}", f"S23_Chart!{GENDER_CELL}"
    run = f"S23_Dasha_Calc!{DASHA_RUNNING_CELL}"
    maha, bhukti = f"S23_Dasha_Calc!$B${DASHA_CUR_ROW}", f"S23_Dasha_Calc!$B${DASHA_CUR_ROW + 1}"
    sun = br.PLANET_ORDER.index("Sun")
    combustible = ",".join(f'$A{{r}}="{p}"' for p in rules["reference"]["COMBUST_PLANETS"])
    for name, col in (("Moon strength", 15), ("Session 26 lines", 16), ("12th-house line", 17), ("When it applies (conditions)", 18),
                      ("Active now (keys)", 19), ("Combust?", COMBUST_COL), ("Afflicted? (R5)", AFFLICTED_COL), ("(mild) prefix", MILD_COL)):
        c = ws.cell(row=2, column=col, value=name)
        c.fill, c.font = HEAD_FILL, HEAD_FONT
    # Session 26 line flags: per planet and S23_BhavaNature row, the group the row falls in (0 general, 1 house, 2 planet) or -1
    n_bn = len(rules["bhava_nature"])
    ws.cell(row=NATURE_FLAG_ROW0 - 2, column=1, value="Which S23_BhavaNature rows apply (0 general, 1 this house, 2 this planet, -1 no)").font = Font(bold=True, color="6B1D2B")
    _head(ws, NATURE_FLAG_ROW0 - 1, ["Graha"] + [f"row {m + 2}" for m in range(n_bn)])
    line0 = 3 + n_bn                                   # then, to the right, each row's line as this planet shows it
    _head(ws, NATURE_FLAG_ROW0 - 1, [f"line {m + 2}" for m in range(n_bn)], col0=line0)
    for k, p in enumerate(br.PLANET_ORDER):
        fr, r = NATURE_FLAG_ROW0 + k, PREDICT_ROW0 + k
        ws.cell(row=fr, column=1, value=p)
        kind = f'IF($C{r}="benefic","benefic","malefic")'
        for m in range(n_bn):
            b = 2 + m
            h, nat, pl = f"S23_BhavaNature!$A${b}", f"S23_BhavaNature!$B${b}", f"S23_BhavaNature!$C${b}"
            ws.cell(row=fr, column=2 + m, value=(f'=IF(AND(OR({nat}={kind},{nat}="any"),OR({h}="",{h}=$B{r}),OR({pl}="",{pl}=$A{r})),'
                                                 f'IF({h}="",0,IF({pl}="",1,2)),-1)'))
            ws.cell(row=fr, column=line0 + m, value=f'=IF({nat}="malefic",${L(MILD_COL)}${r},"")&S23_BhavaNature!$D${b}')
    for k, p in enumerate(br.PLANET_ORDER):
        r, fr = PREDICT_ROW0 + k, NATURE_FLAG_ROW0 + k
        ws.cell(row=r, column=15, value=f'=IF($A{r}="Moon",IF(S23_Chart!{WAXING_CELL},"Shukla (waxing) — stronger","Krishna (waning) — weaker"),"")')
        passes = "&".join(f'IF({L(2 + m)}{fr}={g},CHAR(10)&{L(3 + n_bn + m)}{fr},"")' for g in range(3) for m in range(n_bn))
        ws.cell(row=r, column=16, value=f"=MID({passes},2,32000)")
        ws.cell(row=r, column=17, value=(f'=IF($B{r}=12,IFERROR(INDEX(S23_Conditions!$D$1:$D$300,MATCH("twelfth_house",'
                                         f'S23_Conditions!$A$1:$A$300,0)),""),"")'))
        ws.cell(row=r, column=COMBUST_COL, value=(f'=AND(OR({combustible.format(r=r)}),S23_Chart!$D${PLANET_ROW0 + k}=S23_Chart!$D${PLANET_ROW0 + sun},'
                                                  f'ABS(S23_Chart!$C${PLANET_ROW0 + k}-S23_Chart!$C${PLANET_ROW0 + sun})<={rules["reference"]["COMBUST_ORB"]})'))
        ws.cell(row=r, column=AFFLICTED_COL, value=f'=OR($F{r}="Debilitated",$F{r}="Deep Debilitated",$F{r}="Enemy\'s House",${L(COMBUST_COL)}{r})')
        ws.cell(row=r, column=MILD_COL, value=f'=IF($A{r}="Sun","(mild) ","")')
    # the candidate conditional readings, in bhava_rules.CONDITION_KEYS order (and planet order within a key)
    dasha = lambda test: f'IF({run},IF({test},"yes","no"),"")'
    young = lambda limit: f"{age}<{limit}"
    hin = lambda name, hs: "OR(" + ",".join(f"{house(name)}={h}" for h in hs) + ")"
    male = lambda s_expr: f"MOD({s_expr},2)=0"
    fifth_sign = "MOD(S23_Chart!$D$3+4,12)"
    rows = [("saturn_matures", '"Saturn"', house("Saturn"), f"AND({hin('Saturn', (1, 2, 3, 5, 7, 10))},{young(br.SATURN_MATURES_AGE)})", '""'),
            ("saturn_retro_1", '"Saturn"', "1", f"AND({house('Saturn')}=1,{retro('Saturn')})", '""'),
            ("saturn_afflicted_10_young", '"Saturn"', "10", f"AND({house('Saturn')}=10,{aff('Saturn')},{young(br.SATURN_MATURES_AGE)})", '""'),
            ("saturn_mars_12", '"Saturn"', "12", f"AND({house('Saturn')}=12,{house('Mars')}=12)", '""'),
            ("saturn_afflicted_6", '"Saturn"', "6", f"AND({house('Saturn')}=6,{aff('Saturn')})", '""'),
            ("saturn_afflicted_12", '"Saturn"', "12", f"AND({house('Saturn')}=12,{aff('Saturn')})", '""'),
            ("jupiter_md_8", '"Jupiter"', "8", f"{house('Jupiter')}=8", dasha(f'{maha}="Jupiter"')),
            ("jupiter_md_11", '"Jupiter"', "11", f"{house('Jupiter')}=11", dasha(f'{maha}="Jupiter"')),
            ("venus_dasha_9", '"Venus"', "9", f"{house('Venus')}=9", dasha(f'OR({maha}="Venus",{bhukti}="Venus")')),
            ("rahu_md_9", '"Rahu"', "9", f"{house('Rahu')}=9", dasha(f'{maha}="Rahu"'))]
    rows += [("twelfth_hidden_talent", f'"{p}"', "12", f"{house(p)}=12", dasha(f'OR({maha}="{p}",{bhukti}="{p}")')) for p in br.PLANET_ORDER]
    rows += [("upachaya_30s", f'"{p}"', house(p), hin(p, (3, 6, 10, 11)), '""') for p in br.PLANET_ORDER]
    rows += [("ketu_12_purpose", '"Ketu"', "12", f"AND({house('Ketu')}=12,{young(br.KETU_PURPOSE_AGE)})", '""'),
             ("venus_afflicted", '"Venus"', house("Venus"), f"AND({hin('Venus', (2, 8, 11))},{aff('Venus')})", '""'),
             ("venus_good", '"Venus"', house("Venus"), f"AND({hin('Venus', (2, 8, 11))},NOT({aff('Venus')}))", '""'),
             ("venus_mercury_5", '"Venus"', "5", f"AND({house('Venus')}=5,{house('Mercury')}=5)", '""'),
             ("seventh_lord_12", lord(7), "12", f"{house_of(lord(7))}=12", '""'),
             ("mercury_foreign_language", '"Mercury"', "2",
              f'AND({house("Mercury")}=2,OR({sign("Rahu")}={sign("Mercury")},AND({lord(12)}<>"Mercury",{sign_of(lord(12))}={sign("Mercury")})))', '""'),
             ("moon_dual_10", '"Moon"', "10", f'AND({house("Moon")}=10,INDEX(S23_Ref_Calc!$E$3:$E$14,{sign("Moon")}+1)="Dwisabhava")', '""'),
             ("venus_meets_wife", '"Venus"', house("Venus"), f'{gender}="Male"', '""'),
             ("jupiter_husband", '"Jupiter"', house("Jupiter"), f'{gender}="Female"', '""'),
             ("first_child_male", lord(5), "5",
              f"AND({male(fifth_sign)},OR({house('Sun')}=5,{house('Mars')}=5,{house('Jupiter')}=5),{male(sign_of(lord(5)))})", '""')]
    assert [k for k, *_ in rows] == sorted((k for k, *_ in rows), key=br.CONDITION_KEYS.index)
    ws.cell(row=COND_ROW0 - 2, column=1, value="Conditional readings (S23_Conditions): which hold for this chart").font = Font(bold=True, color="6B1D2B")
    _head(ws, COND_ROW0 - 1, ["Key", "Planet", "House", "Holds?", "Active now?", "Row in S23_Conditions", "Text"])
    K, Pl, H = "S23_Conditions!$A$2:$A$300", "S23_Conditions!$B$2:$B$300", "S23_Conditions!$C$2:$C$300"
    for i, (key, planet, h, holds, active) in enumerate(rows):
        r = COND_ROW0 + i
        ws.cell(row=r, column=1, value=key)
        ws.cell(row=r, column=2, value=f"={planet}")
        ws.cell(row=r, column=3, value=f"={h}")
        ws.cell(row=r, column=4, value=f"={holds}")
        ws.cell(row=r, column=5, value=f"={active}")
        best = [f"SUMPRODUCT(({K}=$A{r})*({Pl}={pl})*({H}={hh})*ROW({K}))"
                for pl, hh in ((f"$B{r}", f"$C{r}"), ('""', f"$C{r}"), (f"$B{r}", '""'), ('""', '""'))]
        ws.cell(row=r, column=6, value=f"=IF({best[0]}>0,{best[0]},IF({best[1]}>0,{best[1]},IF({best[2]}>0,{best[2]},{best[3]})))")
        ws.cell(row=r, column=7, value=f'=IF(F{r}>0,INDEX(S23_Conditions!$D$1:$D$300,F{r}),"")')
    last = COND_ROW0 + len(rows) - 1
    for k, p in enumerate(br.PLANET_ORDER):
        r = PREDICT_ROW0 + k
        texts = "&".join(f'IF(AND($B${c}=$A{r},$D${c},$F${c}>0),CHAR(10)&$G${c},"")' for c in range(COND_ROW0, last + 1))
        keys = "&".join(f'IF(AND($B${c}=$A{r},$D${c},$F${c}>0,$E${c}="yes"),", "&$A${c},"")' for c in range(COND_ROW0, last + 1))
        ws.cell(row=r, column=18, value=f"=MID({texts},2,32000)")
        ws.cell(row=r, column=19, value=f"=MID({keys},3,32000)")


def _predict_remedies(ws):
    """Her remedies by house (classes of 22 and 29 Oct 2026) on S23_Predict_Calc — twin of bhava_rules.planet_remedies:
    the S23_Remedies rows of the planet's topic whose Houses include its house. A helper block below the sheet's other
    blocks runs through the S23_Remedies rows, one slot each, joining each planet's texts in order."""
    col = PREDICT_COLS["remedies"]
    c = ws.cell(row=2, column=col, value="Remedies (classes of 22 and 29 Oct 2026)")
    c.fill, c.font = HEAD_FILL, HEAD_FONT
    r0 = ws.max_row + 3
    ws.cell(row=r0 - 2, column=1, value="Remedy rows (S23_Remedies), each planet's texts for its house joined in order").font = Font(bold=True, color="6B1D2B")
    _head(ws, r0 - 1, ["Topic", "Text", "Houses"] + [f"{p} rows so far" for p in br.PLANET_ORDER])
    for m in range(REM_SLOTS):
        r, b = r0 + m, 2 + m
        # INDEX into a fixed range, not $A$b: rows the user inserts on S23_Remedies are picked up in place, and after a
        # deletion (the range shrinks) the slots past its end read "" instead of #REF!
        ws.cell(row=r, column=1, value=f'=IFERROR(TRIM(INDEX(S23_Remedies!$A$1:$A$300,{b})&""),"")')   # as Python strips
        ws.cell(row=r, column=2, value=f'=IFERROR(INDEX(S23_Remedies!$B$1:$B$300,{b})&"","")')
        # Houses as ",2,7,8,12," (spaces dropped, ";" read as ","), so a house is found as ",8,"
        ws.cell(row=r, column=3, value=f'=IFERROR(","&SUBSTITUTE(SUBSTITUTE(INDEX(S23_Remedies!$D$1:$D$300,{b})&""," ",""),";",",")&",",",,")')
        for k, p in enumerate(br.PLANET_ORDER):
            prev = f"{L(4 + k)}{r - 1}&" if m else ""
            ws.cell(row=r, column=4 + k, value=(f'={prev}IF(AND($A{r}="{p}",ISNUMBER(SEARCH(","&$B${PREDICT_ROW0 + k}&",",$C{r}))),'
                                                 f'CHAR(10)&$B{r},"")'))
    last = r0 + REM_SLOTS - 1
    for k in range(len(br.PLANET_ORDER)):
        ws.cell(row=PREDICT_ROW0 + k, column=col, value=f"=MID(${L(4 + k)}${last},2,32000)")
    ws.column_dimensions[L(col)].width = 50


def _predict_s25_class(ws, rules):
    """The class of 29 Oct 2026 on S23_Predict_Calc (spec D4) — twin of bhava_rules.strength_overall and
    strength_points: the overall word, what makes the planet stronger and weaker (for the Moon also its pakṣa), and her
    points for it in this house (S23_GrahaInBhava IfStrong / IfWeak) under the word that chose them, as
    strength_points_text() writes them."""
    P = lambda name: PREDICT_ROW0 + br.PLANET_ORDER.index(name)
    chart_sign = lambda k: f"S23_Chart!$D${PLANET_ROW0 + k}"
    cls = lambda name, r: f'INDEX({LA_MATRIX},$B{r},MATCH("{name}",S23_Ref_Calc!$AE$3:$AE$12,0))=1'
    col = lambda name: L(PREDICT_COLS[name])
    for name, c in (("Overall strength (class 29 Oct)", PREDICT_COLS["overall"]), ("Stronger", PREDICT_COLS["stronger"]),
                    ("Weaker", PREDICT_COLS["weaker"]), ("Her points by strength (class 29 Oct)", PREDICT_COLS["strength_points"]),
                    ("With Saturn, Mars or Ketu", OUTRIGHT_COL)):
        cell = ws.cell(row=2, column=c, value=name)
        cell.fill, cell.font = HEAD_FILL, HEAD_FONT
    for k, p in enumerate(br.PLANET_ORDER):
        r, sign, o = PREDICT_ROW0 + k, chart_sign(k), _ord(f"$B{PREDICT_ROW0 + k}")
        others = [(j, q) for j, q in enumerate(br.PLANET_ORDER) if q != p]
        aspects = lambda q: "OR(" + ",".join(f"${L(ASPECT_COL0 + sl)}${P(q)}={sign}"
                                             for sl in range(len(rules["reference"]["SPECIAL_ASPECTS"][q]))) + ")"
        strong_label = "OR(" + ",".join(f'$F{r}="{x}"' for x in br.STRONG_LABELS) + ")"
        waxing = f"S23_Chart!${WAXING_CELL[0]}${WAXING_CELL[1:]}"
        # the Moon's pakṣa follows its sign (user's ruling, 2 Nov 2026)
        paksha = {w: (f'&IF({"" if w else "NOT("}{waxing}{"" if w else ")"},", {br.PAKSHA_PHRASE[w]}","")' if p == "Moon" else "")
                  for w in (True, False)}
        stronger = (f'IF({strong_label},", "&$F{r},""){paksha[True]}'
                    f'&IF(AND({cls("Kendra", r)},{cls("Trikona", r)}),", in the "&{o}&" (Kendra and Trikoṇa)",'
                    f'IF({cls("Kendra", r)},", in a Kendra (the "&{o}&")",IF({cls("Trikona", r)},", in a Trikoṇa (the "&{o}&")","")))'
                    # class of 4 Nov 2026: a malefic (the Sun a mild one) in an Upachaya house
                    f'&IF(AND($C{r}<>"benefic",{cls("Upachaya", r)}),", a malefic in an Upachaya (the "&{o}&")","")'
                    + "".join(f'&IF({chart_sign(j)}={sign},", with {q}","")' for j, q in others if q in br.BENEFICS)
                    + "".join(f'&IF({aspects(q)},", aspected by {q}","")' for j, q in others if q in br.BENEFICS))
        ws.cell(row=r, column=OUTRIGHT_COL,
                value='=""' + "".join(f'&IF({chart_sign(j)}={sign},", with {q}","")' for j, q in others if q in br.WITH_MALEFICS))
        weaker = (f'IF(${col("strength")}{r}="weak",", "&${col("reasons")}{r},""){paksha[False]}&${L(OUTRIGHT_COL)}{r}'
                  f'&IF({cls("Dusthana", r)},", in a duṣthāna (the "&{o}&")","")&${L(MALEFIC_COL)}{r}')
        ws.cell(row=r, column=PREDICT_COLS["stronger"], value=f"=MID({stronger},3,999)")
        ws.cell(row=r, column=PREDICT_COLS["weaker"], value=f"=MID({weaker},3,999)")
        sr, wr, w = f'${col("stronger")}{r}', f'${col("weaker")}{r}', f'${col("overall")}{r}'
        ws.cell(row=r, column=PREDICT_COLS["overall"],
                value=(f'=IF(OR(${col("strength")}{r}="weak",${L(OUTRIGHT_COL)}{r}<>""),"weak",IF(AND({sr}<>"",{wr}<>""),"mixed",'
                       f'IF({sr}<>"","strong",IF({wr}<>"","weak","depends"))))'))
        texts = {when: f'INDEX(S23_GrahaInBhava!${c}$1:${c}$300,$L{r})&""' for when, c in (("strong", "H"), ("weak", "G"))}
        part = {when: (f'IF(AND({w}<>"{other}",{texts[when]}<>""),IF({w}="{when}","As","If")&" {p} is {when}:"&CHAR(10)&{texts[when]},"")')
                for when, other in (("strong", "weak"), ("weak", "strong"))}
        ws.cell(row=r, column=PREDICT_COLS["strength_points"],
                value=f'={part["strong"]}&IF(AND({part["strong"]}<>"",{part["weak"]}<>""),CHAR(10)&CHAR(10),"")&{part["weak"]}')
    for c in ("stronger", "weaker", "strength_points"):
        ws.column_dimensions[col(c)].width = 50


def strength_points_text(planet, word, points):
    """How S23_Predict_Calc and S23_Bhava_Calc write bhava_rules.strength_points: the strong points, then the weak ones,
    each group under "As <planet> is weak:" (or strong), or "If …" when the overall word is mixed or depends."""
    groups = []
    for when in ("strong", "weak"):
        texts = [x["text"] for x in points if x["when"] == when]
        if texts:
            groups.append(f"{'As' if word == when else 'If'} {planet} is {when}:\n" + "\n".join(texts))
    return "\n\n".join(groups)


def _predict_s28_29(ws, rules):
    """Sessions 28-29 on S23_Predict_Calc (spec §6.1, §6.4, §6.5): the strength word and its reasons, the degree stage
    with its age note, and her Chart 3 sentences (S23_ChartReadings) that hold for this chart — the first 4 per planet."""
    ref = rules["reference"]
    P = lambda name: PREDICT_ROW0 + br.PLANET_ORDER.index(name)
    chart_sign = lambda k: f"S23_Chart!$D${PLANET_ROW0 + k}"
    lords = f"S23_Classes_Calc!$C${HOUSELORD_ROW0}:$C${HOUSELORD_ROW0 + 11}"
    col = lambda name: L(PREDICT_COLS[name])
    targets = lambda name: [f"${L(ASPECT_COL0 + sl)}${P(name)}" for sl in range(len(ref["SPECIAL_ASPECTS"][name]))]
    for name, c in (("Strength (S29)", PREDICT_COLS["strength"]), ("Why", PREDICT_COLS["reasons"]),
                    ("Degree stage (S28)", PREDICT_COLS["degree_stage"]), ("Age note", PREDICT_COLS["age_note"]),
                    ("In her example chart (S28) — first 4", PREDICT_COLS["readings"]),
                    ("Aspect 1 falls on sign", ASPECT_COL0), ("Aspect 2 falls on sign", ASPECT_COL0 + 1),
                    ("Aspect 3 falls on sign", ASPECT_COL0 + 2), ("Malefics aspecting it", MALEFIC_COL)):
        cell = ws.cell(row=2, column=c, value=name)
        cell.fill, cell.font = HEAD_FILL, HEAD_FONT
    # strength (S29): weak > strong > mixed > depends (Rahu and Ketu by their exaltation / debilitation signs)
    rahu = chart_sign(br.PLANET_ORDER.index("Rahu"))
    for k, p in enumerate(br.PLANET_ORDER):
        r = PREDICT_ROW0 + k
        for sl in range(3):
            h = ref["SPECIAL_ASPECTS"][p][sl] if sl < len(ref["SPECIAL_ASPECTS"][p]) else None
            ws.cell(row=r, column=ASPECT_COL0 + sl, value=f"=MOD({chart_sign(k)}+{h}-1,12)" if h else '=""')
        mal = "&".join(f'IF(OR({",".join(f"{t}={chart_sign(k)}" for t in targets(m))}),", aspected by {m}","")'
                       for m in br.STRENGTH_MALEFICS if m != p)
        ws.cell(row=r, column=MALEFIC_COL, value=f'=""&{mal}')
        weak = "OR(" + ",".join(f'$F{r}="{x}"' for x in br.WEAK_LABELS) + ")"
        strong = "OR(" + ",".join(f'$F{r}="{x}"' for x in br.STRONG_LABELS) + ")"
        # Mercury's combustion does not weaken it: it is usually with the Sun (class of 10 Dec 2026)
        comb = "FALSE" if p == "Mercury" else f"${L(COMBUST_COL)}{r}"
        with_rahu = "FALSE" if p == "Rahu" else f"{rahu}={chart_sign(k)}"
        ws.cell(row=r, column=PREDICT_COLS["strength"],
                value=f'=IF(OR({weak},{comb},{with_rahu}),"weak",IF({strong},IF(${L(MALEFIC_COL)}{r}<>"","mixed","strong"),"depends"))')
        ws.cell(row=r, column=PREDICT_COLS["reasons"],
                value=(f'=IF(${col("strength")}{r}="weak",MID(IF({weak},", "&$F{r},"")&IF({comb},", combust","")'
                       f'&IF({with_rahu},", with Rahu",""),3,999),IF(${col("strength")}{r}="mixed",MID(${L(MALEFIC_COL)}{r},3,999),$F{r}))'))
    # degree stages (S28 p.17): which S23_DegreeStages rows hold for each planet's degree
    n_ds = len(rules.get("degree_stages", []))
    ws.cell(row=DEG_ROW0 - 2, column=1, value="Which S23_DegreeStages rows hold for each graha's degree (1 = holds)").font = Font(bold=True, color="6B1D2B")
    _head(ws, DEG_ROW0 - 1, ["Graha"] + [f"row {m + 2}" for m in range(n_ds)] + ["Latest AfterAge"])
    DS = lambda c, m: f"S23_DegreeStages!${c}${2 + m}"
    age = f"S23_Chart!{AGE_CELL}"
    for k, p in enumerate(br.PLANET_ORDER):
        fr, r, deg = DEG_ROW0 + k, PREDICT_ROW0 + k, f"S23_Chart!$C${PLANET_ROW0 + k}"
        ws.cell(row=fr, column=1, value=p)
        for m in range(n_ds):
            applies = "" if p in br.DEGREE_MALEFICS else f',{DS("D", m)}="any"'
            ws.cell(row=fr, column=2 + m, value=(f'=IF(AND(ISNUMBER({DS("A", m)}),ISNUMBER({DS("B", m)}),{DS("A", m)}<={deg},'
                                                 f'{deg}<{DS("B", m)}{applies}),1,0)'))
        flag = lambda m: f"{L(2 + m)}{fr}=1"
        after = f"${L(2 + n_ds)}${fr}"
        ws.cell(row=fr, column=2 + n_ds, value="=MAX(-1" + "".join(
            f',IF(AND({flag(m)},ISNUMBER({DS("E", m)})),{DS("E", m)},-1)' for m in range(n_ds)) + ")")
        lines = "&".join(f'IF(AND({flag(m)},{DS("D", m)}{op}"any")," "&{DS("F", m)},"")' for op in ("=", "<>") for m in range(n_ds))
        ws.cell(row=r, column=PREDICT_COLS["degree_stage"], value=f"=MID({lines},2,32000)" if n_ds else '=""')
        ws.cell(row=r, column=PREDICT_COLS["age_note"], value=(
            f'=IF({after}<0,"",IF({age}>={after},"Age "&TRUNC({age})&": past "&{after}&", so it now gives its results.",'
            f'"Age "&TRUNC({age})&": results from about "&{after}&"."))'))
    _chart_readings_block(ws, rules)


def _flag_is(label, flag):
    """Excel test: the dignity label `label` (an expression) has dignity flag `flag` (bhava_rules.dignity)."""
    return "OR(" + ",".join(f'{label}="{x}"' for x in DIGNITY_LABELS[flag]) + ")"


def _chart_readings_block(ws, rules):
    """bhava_rules.chart_readings in formulas: one row per S23_ChartReadings row — which planets it names (`on`) and
    which partners (`with`), and per planet a running count of the readings its Layer-1 card shows."""
    ref = rules["reference"]
    n = len(rules.get("chart_readings", []))
    lords = f"S23_Classes_Calc!$C${HOUSELORD_ROW0}:$C${HOUSELORD_ROW0 + 11}"
    names, signs = f"S23_Chart!$A${PLANET_ROW0}:$A${PLANET_ROW0 + 8}", f"S23_Chart!$D${PLANET_ROW0}:$D${PLANET_ROW0 + 8}"
    sign_of = lambda x: f"INDEX({signs},MATCH({x},{names},0))"
    ws.cell(row=CR_ROW0 - 2, column=1, value="Her Chart 3 readings (S23_ChartReadings): which hold for this chart").font = Font(bold=True, color="6B1D2B")
    _head(ws, CR_ROW0 - 1, ["Kind", "Planet", "With", "House", "Condition", "Target sign", "Planet (resolved)", "With (resolved)",
                            "Lord of the house"])
    groups = (("hit", CR_HIT), ("a", CR_A), ("p", CR_P), ("on", CR_ON), ("with", CR_WITH), ("count", CR_CUM))
    for g, c0 in groups:
        _head(ws, CR_ROW0 - 1, [p if g == "on" else f"{g} {p}" for p in br.PLANET_ORDER], col0=c0)
    _head(ws, CR_ROW0 - 1, ["# a", "# p"], col0=CR_NA)
    _head(ws, CR_ROW0 - 1, ["# on"], col0=CR_NON)
    _head(ws, CR_ROW0 - 1, ["First planet"], col0=CR_FIRST)
    _head(ws, CR_ROW0 - 1, ["Her dignity holds?"], col0=CR_CLAIM)
    pnames, plabels = f"$A${PREDICT_ROW0}:$A${PREDICT_ROW0 + 8}", f"$F${PREDICT_ROW0}:$F${PREDICT_ROW0 + 8}"

    def who_label(who):
        name = f'INDEX({lords},{int(who[:-7])})' if who.endswith(" lord") else f'"{who}"'
        return f"INDEX({plabels},MATCH({name},{pnames},0))"
    spec = lambda c, r: (f'=IF(RIGHT(${c}{r},5)=" lord",IFERROR(INDEX({lords},VALUE(LEFT(${c}{r},LEN(${c}{r})-7))),""),${c}{r})')
    for m in range(n):
        r, d = CR_ROW0 + m, 2 + m
        for c, letter in zip(range(1, 6), "ABCDE"):
            src = f"S23_ChartReadings!${letter}${d}"
            ws.cell(row=r, column=c, value=f'=IF({src}="","",{src})' if letter == "D" else f'={src}&""')
        kind = f"$A{r}"
        ws.cell(row=r, column=CR_LORD, value=f'=IF(AND({kind}="aspects lord",ISNUMBER($D{r})),INDEX({lords},$D{r}),"")')
        ws.cell(row=r, column=CR_TARGET, value=(f'=IFERROR(IF({kind}="aspects planet",{sign_of(f"$C{r}")},IF({kind}="aspects lord",'
                                                f'{sign_of(f"${L(CR_LORD)}{r}")},MOD(S23_Chart!$D$3+$D{r}-1,12))),-1)'))
        ws.cell(row=r, column=CR_PSPEC, value=spec("B", r))
        ws.cell(row=r, column=CR_WSPEC, value=spec("C", r))
        claim = "TRUE"                       # her dignity sentences (bhava_rules.READING_CLAIMS), matched by the row's cells
        for (k_, pl_, w_, h_, c_), (who, flag) in reversed(list(br.READING_CLAIMS.items())):
            match = f'AND({kind}="{k_}",$B{r}="{pl_}",$C{r}="{w_}",$D{r}={h_},$E{r}="{c_}")'
            claim = f"IF({match},IFERROR({_flag_is(who_label(who), flag)},FALSE),{claim})"
        ws.cell(row=r, column=CR_CLAIM, value=f"={claim}")
        T = f"${L(CR_TARGET)}{r}"
        pair = f'AND($C{r}<>"",OR({kind}="in",{kind}="aspects"))'
        na, np_, non = f"${L(CR_NA)}{r}", f"${L(CR_NP)}{r}", f"${L(CR_NON)}{r}"
        for k, x in enumerate(br.PLANET_ORDER):
            pr = PREDICT_ROW0 + k
            cls = br.nature_class(x)
            hits = ",".join(f"${L(ASPECT_COL0 + sl)}${pr}={T}" for sl in range(len(ref["SPECIAL_ASPECTS"][x])))
            ws.cell(row=r, column=CR_HIT + k, value=(
                f'=IF({kind}="in",S23_Chart!$D${PLANET_ROW0 + k}={T},AND(OR({hits}),IF({kind}="aspects lord",${L(CR_LORD)}{r}<>"{x}",'
                f'IF({kind}="aspects planet",$C{r}<>"{x}",{kind}="aspects"))))'))
            hit, lab = f"{L(CR_HIT + k)}{r}", f"$F${pr}"
            cond = (f'OR($E{r}="",AND($E{r}="exalted",OR({lab}="Exalted",{lab}="Deep Exalted")),'
                    f'AND($E{r}="debilitated",OR({lab}="Debilitated",{lab}="Deep Debilitated")))')
            ws.cell(row=r, column=CR_A + k, value=(f'=IF(AND(${L(CR_CLAIM)}{r},OR(${L(CR_PSPEC)}{r}="{x}",${L(CR_PSPEC)}{r}="{cls}"),'
                                                   f'{cond},{hit}),1,0)'))
            ws.cell(row=r, column=CR_P + k, value=f'=IF(AND({pair},OR(${L(CR_WSPEC)}{r}="{x}",${L(CR_WSPEC)}{r}="{cls}"),{hit}),1,0)')
            a, pp = f"{L(CR_A + k)}{r}", f"{L(CR_P + k)}{r}"
            ws.cell(row=r, column=CR_ON + k, value=(
                f'=IF({pair},IF($B{r}=$C{r},IF(OR(AND({a}=1,{np_}-{pp}>0),AND({pp}=1,{na}-{a}>0)),1,0),'
                f'IF(AND({a}=1,{np_}-{pp}>0),1,0)),{a})'))
            ws.cell(row=r, column=CR_WITH + k, value=(
                f'=IF({kind}="aspects planet",IF(AND($C{r}="{x}",{non}>0),1,0),'
                f'IF(AND({pair},$B{r}<>$C{r}),IF(AND({pp}=1,{na}-{a}>0),1,0),0))'))
            prev = f"{L(CR_CUM + k)}{r - 1}+" if m else ""
            ws.cell(row=r, column=CR_CUM + k, value=(
                f'={prev}IF(OR(AND({kind}="in",{L(CR_ON + k)}{r}=1),AND({kind}="aspects planet",{L(CR_WITH + k)}{r}=1)),1,0)'))
        ws.cell(row=r, column=CR_NA, value=f"=SUM({L(CR_A)}{r}:{L(CR_A + 8)}{r})")
        ws.cell(row=r, column=CR_NP, value=f"=SUM({L(CR_P)}{r}:{L(CR_P + 8)}{r})")
        ws.cell(row=r, column=CR_NON, value=f"=SUM({L(CR_ON)}{r}:{L(CR_ON + 8)}{r})")
        ws.cell(row=r, column=CR_FIRST, value=(f'=IFERROR(INDEX(${L(CR_ON)}${CR_ROW0 - 1}:${L(CR_ON + 8)}${CR_ROW0 - 1},'
                                               f'MATCH(1,{L(CR_ON)}{r}:{L(CR_ON + 8)}{r},0)),"")'))
    for k in range(9):
        r = PREDICT_ROW0 + k
        if not n:
            ws.cell(row=r, column=PREDICT_COLS["readings"], value='=""')
            continue
        cum = f"${L(CR_CUM + k)}${CR_ROW0}:${L(CR_CUM + k)}${CR_ROW0 + n - 1}"
        ws.cell(row=r, column=PREDICT_COLS["readings"], value="=MID(" + "&".join(
            f'IFERROR(CHAR(10)&CHAR(10)&INDEX(S23_ChartReadings!$F$2:$F${n + 1},MATCH({j},{cum},0)),"")'
            for j in range(1, READINGS_SHOWN + 1))
            + f'&IF(${L(CR_CUM + k)}${CR_ROW0 + n - 1}>{READINGS_SHOWN},CHAR(10)&CHAR(10)&"{MORE_ON_PAGE}",""),3,32000)')


# ---- LifeArea_Calc ---------------------------------------------------------------------------------
H_NAME, H_SIGN, H_HOUSE, H_NATURE, H_CLASS, H_DIG, H_COMB, H_RETRO = range(27, 35)
H_COUNT, H_TARGET, H_ANAME, H_TC = 35, 38, 41, 44          # three aspect slots each
H_OWNHIT, H_STRENGTH, H_RULES = 47, 48, 49
H_ROWS, H_MEAN = 50, 59                                      # per slot: rows (specific, count, general), meanings m1-m3
H_DEFAULT = 68
H_R1, H_R2, H_PHRASE = 69, 70, 71                            # the houses a planet rules and "(rules the 5th and 12th)"
H_OVERALL = 72                                               # the overall strength (class of 29 Oct), from S23_Predict_Calc
LORD_OVERALL_COL, KARAKA_OVERALL_COL = 34, 12                # the lord's / a karaka's overall word, for Supports/Pressure

# Bhava_Calc (the Prediction read bhāva by bhāva for the house picked in B2); bhava_from_sheet() reads it back and
# bhava_sheet_view() says what of bhava_rules.bhava_reading it shows.
BHAVA_CELL = "B2"
REF_FULLNAME_COL, REF_KARAKA_COL = 46, 47     # Ref_Calc: per house (rows 3-14) the full name and its karakas
REF_RASHI_COL0 = 49                           # Ref_Calc: per sign (rows 3-14) tatwa, direction, varna, traits
REF_PLANET_COL0 = 54                          # Ref_Calc: per planet (rows 3-11) qualities, signifies, combustion effect
REF_KPCUM_COL = 58                            # Ref_Calc: rows 3-20, the daśā years before each lord, twice round (KP subs)
BV_CLASS_ROW0 = 19                            # Bhava_Calc: the ten classes (header row 18)
BV_FACT_ROW0 = 32                             # Bhava_Calc: one row per planet (header row 31)
BV_FACT_COLS = dict(planet=1, house=2, classes=3, roles=4, dignity=5, dignity_effect=6, digbala=7, digbala_text=8,
                    strength=9, reasons=10, class_texts=11, gr_text=12, gr_status=13, tatwa=14, direction=15, varna=16,
                    mode=17, text=18, status=19, extra=20, moon_strength=21, nature_lines=22, twelfth_line=23,
                    degree_stage=24, age_note=25, conditions=26, active=27, readings=28, dignity_line=29, gr_row=30,
                    remedies=31, overall=32, stronger=33, weaker=34, strength_points=35)
BV_BLOCK_ROW0 = 44                            # Bhava_Calc: the house block (header row 43)
BV_KARAKA_ROW0 = BV_BLOCK_ROW0 + BLOCK_ROWS + 1
BV_KLINE_ROW0 = BV_KARAKA_ROW0 + 3
BV_CONJ_ROW0 = BV_KLINE_ROW0 + 2 * KLINE_ROWS + 2                        # 36 pairs (header row above)
BV_PAIRS = [(a, b) for i, a in enumerate(br.PLANET_ORDER) for b in br.PLANET_ORDER[i + 1:]]
BV_PASP_ROW0 = BV_CONJ_ROW0 + len(BV_PAIRS) + 2                         # each aspect slot onto each other planet
BV_AREA_ROWS = 59                                                        # S23_LifeAreas rows 2-60
DIGBALA_NEITHER = "neither — strongest in the "



# The Life-areas house block, shared by S23_LifeArea_Calc and S23_Bhava_Calc (both keep the helper table at HELP_ROW0,
# columns H_*); formerly closures of _life_area_sheet, moved unchanged.
LA_NAMES = "S23_Ref_Calc!$B$3:$B$14"
LA_LORDS = f"S23_Classes_Calc!$C${HOUSELORD_ROW0}:$C${HOUSELORD_ROW0 + 11}"
LA_MATRIX = f"S23_Classes_Calc!$C${MATRIX_ROW0 + 1}:$L${MATRIX_ROW0 + 12}"
AM_P, AM_A, AM_F, AM_T = (f"S23_AspectMeaning!${c}$2:${c}$300" for c in "ABCD")
AM_TEXT = "S23_AspectMeaning!$D$1:$D$300"
LO, SI, LT, LS, LC, LX = (f"S23_BhavaLordIn!${c}$2:${c}$300" for c in "ABCDFG")
L_TEXT, L_STATUS = "S23_BhavaLordIn!$C$1:$C$300", "S23_BhavaLordIn!$D$1:$D$300"
LA_CLASS_INDEX = {c: br.CLASS_ORDER.index(c) + 1 for c in ("Kendra", "Trikona", "Dusthana", "Badhaka")}
READING_COUNTS_TITLE = "Running counts of her readings (S23_ChartReadings) for each house of the area"


def _hr(c):
    return f"${L(c)}${HELP_ROW0}:${L(c)}${HELP_ROW0 + 8}"


def _hf(c, x):
    """Helper field c of the planet named by x."""
    return f"INDEX({_hr(c)},MATCH({x},{_hr(H_NAME)},0))"


def _sign_of_house(h):
    return f"MOD(S23_Chart!$D$3+{h}-1,12)"


def _bh(j, h):
    """Ref_Calc house table: 1 name, 2 significations, 3 people, 4 body."""
    return f"INDEX(S23_Ref_Calc!${L(REF_BHAVA_COL0 + j)}$3:${L(REF_BHAVA_COL0 + j)}$14,{h})"


def _lr_col(blk, kind, k):
    """Running-count column of block blk; kind 0: aspects the house, 1: aspects its lord."""
    return 2 + blk * 18 + kind * 9 + k


def _cr(c, m):
    return f"S23_Predict_Calc!${L(c)}${CR_ROW0 + m}"


# her dignity sentences (bhava_rules.LORD_IN_CLAIMS): TRUE unless the row keyed (x, y, cond, exchange) states a
# dignity that fails; "lord" = the lord of the row's LordOf house (x, or the smaller house of a Parivartana)
def _lord_in_gate(x, y, cond, exchange):
    out = "TRUE"
    for (lo, si, c_, ex), (who, flag) in reversed(list(br.LORD_IN_CLAIMS.items())):
        if c_ != cond or ex != exchange:
            continue
        name = (f"INDEX({LA_LORDS},{lo})" if who == "lord" else
                f"INDEX({LA_LORDS},{int(who[:-7])})" if who.endswith(" lord") else f'"{who}"')
        out = f"IF(AND({x}={lo},{y}={si}),IFERROR({_flag_is(_hf(H_DIG, name), flag)},FALSE),{out})"
    return out



def _summary_cells(ws, r, cond_good, cond_bad, text):
    ws.cell(row=r, column=SUPPORT_COL, value=f'=IF({cond_good},{text},"")')
    ws.cell(row=r, column=PRESSURE_COL, value=f'=IF({cond_bad},{text},"")')


def _readings_cells(ws, rules, r, c0, c, lr_row0):
    """Her first readings for one aspect row, from the running counts in column c (READINGS_SHOWN, then MORE_ON_PAGE)."""
    n_cr = len(rules.get("chart_readings", []))
    cell = lambda r_, c_, v: ws.cell(row=r_, column=c_, value=v)
    rng = f"${L(c)}${lr_row0}:${L(c)}${lr_row0 + max(n_cr, 1) - 1}"
    for j in range(READINGS_SHOWN):
        cell(r, c0 + j, (f'=IF(AND($C{r},{n_cr}>0),IFERROR(INDEX(S23_ChartReadings!$F$2:$F${n_cr + 1},'
                         f'MATCH({j + 1},{rng},0)),""),"")'))
    cell(r, c0 + READINGS_SHOWN, f'=IF(AND($C{r},N(${L(c)}${lr_row0 + max(n_cr, 1) - 1})>{READINGS_SHOWN}),"{MORE_ON_PAGE}","")')


def _helper_table(ws, rules):
    """The per-planet helper table (rows HELP_ROW0…, columns H_*) and the default aspect meaning."""
    cell = lambda r, c, v: ws.cell(row=r, column=c, value=v)
    ref = rules["reference"]
    hf, lords, names, bh, matrix, sign_of_house = _hf, LA_LORDS, LA_NAMES, _bh, LA_MATRIX, _sign_of_house
    # ---- helper table: one row per planet
    _head(ws, HELP_ROW0 - 1, ["Graha", "Sign #", "House", "Nature", "Benefic / malefic", "Dignity", "Combust?", "Retro?",
                              "Aspect 1", "Aspect 2", "Aspect 3", "Falls on 1", "Falls on 2", "Falls on 3", "Name 1", "Name 2",
                              "Name 3", "Her count 1", "Her count 2", "Her count 3", "Aspects own sign?", "Strength (S29)",
                              "Rules houses"], col0=H_NAME)
    _head(ws, HELP_ROW0 - 1, ["Rules house", "Rules house", "Ruled houses (S28)", "Overall (class 29 Oct)"], col0=H_R1)
    for k, p in enumerate(br.PLANET_ORDER):
        r, pr, cr = HELP_ROW0 + k, PREDICT_ROW0 + k, PLANET_ROW0 + k
        cell(r, H_NAME, p)
        cell(r, H_SIGN, f"=S23_Chart!$D${cr}")
        cell(r, H_HOUSE, f"=S23_Chart!$E${cr}")
        cell(r, H_NATURE, f"=S23_Predict_Calc!$C${pr}")
        cell(r, H_CLASS, f'=IF({L(H_NATURE)}{r}="benefic","benefic","malefic")')
        cell(r, H_DIG, f"=S23_Predict_Calc!$F${pr}")
        cell(r, H_COMB, f"=S23_Predict_Calc!${L(COMBUST_COL)}${pr}")
        cell(r, H_RETRO, f'=S23_Chart!${L(RETRO_COL)}${cr}="yes"')
        counts = ref["SPECIAL_ASPECTS"][p]
        for sl in range(3):
            if sl < len(counts):
                h = counts[sl]
                cell(r, H_COUNT + sl, h)
                cell(r, H_TARGET + sl, f"=MOD({L(H_SIGN)}{r}+{h}-1,12)")
                cell(r, H_ANAME + sl, br.aspect_name(p, h))
                cell(r, H_TC + sl, br.teacher_count(p, h))
            else:
                cell(r, H_TARGET + sl, '=""')
        own = ",".join(f'AND({L(H_TARGET + sl)}{r}<>"",INDEX(S23_Ref_Calc!$D$3:$D$14,N({L(H_TARGET + sl)}{r})+1)=${L(H_NAME)}{r})'
                       for sl in range(len(counts)))
        cell(r, H_OWNHIT, f"=OR({own})")
        cell(r, H_STRENGTH, f"=S23_Predict_Calc!${L(PREDICT_COLS['strength'])}${pr}")
        cell(r, H_OVERALL, f"=S23_Predict_Calc!${L(PREDICT_COLS['overall'])}${pr}")
        cell(r, H_RULES, "=MID(" + "&".join(f'IF(INDEX({lords},{h})=${L(H_NAME)}{r},", {h}","")' for h in range(1, 13)) + ",3,99)")
        cell(r, H_R1, f"=IFERROR(MATCH(${L(H_NAME)}{r},{lords},0),0)")
        cell(r, H_R2, (f"=IF(COUNTIF({lords},${L(H_NAME)}{r})>1,SUMPRODUCT(({lords}=${L(H_NAME)}{r})"
                       f"*S23_Classes_Calc!$A${HOUSELORD_ROW0}:$A${HOUSELORD_ROW0 + 11})-{L(H_R1)}{r},0)"))
        r1, r2 = f"{L(H_R1)}{r}", f"{L(H_R2)}{r}"
        cell(r, H_PHRASE, f'=IF({r1}=0,"","(rules the "&{_ord(r1)}&IF({r2}>0," and "&{_ord(r2)},"")&")")')
        for sl in range(3):
            if sl >= len(counts):
                for j in range(3):
                    cell(r, H_MEAN + 3 * sl + j, '=""')
                continue
            tc = f"{L(H_TC + sl)}{r}"
            rows_ = [f"SUMPRODUCT(({AM_P}=${L(H_NAME)}{r})*({AM_A}={tc})*({AM_F}={L(H_HOUSE)}{r})*ROW({AM_P}))",
                     f'SUMPRODUCT(({AM_P}=${L(H_NAME)}{r})*({AM_A}={tc})*({AM_F}="")*ROW({AM_P}))',
                     f'SUMPRODUCT(({AM_P}=${L(H_NAME)}{r})*({AM_A}="")*({AM_F}="")*ROW({AM_P}))']
            for j in range(3):
                cell(r, H_ROWS + 3 * sl + j, f"={rows_[j]}")
            sp, cn, gn = (f"{L(H_ROWS + 3 * sl + j)}{r}" for j in range(3))
            cell(r, H_MEAN + 3 * sl, f'=IF({sp}>0,INDEX({AM_TEXT},{sp}),IF(AND({cn}=0,{gn}=0),${L(H_DEFAULT)}${HELP_ROW0},""))')
            cell(r, H_MEAN + 3 * sl + 1, f'=IF({cn}>0,INDEX({AM_TEXT},{cn}),"")')
            cell(r, H_MEAN + 3 * sl + 2, f'=IF({gn}>0,INDEX({AM_TEXT},{gn}),"")')
    dflt = f'SUMPRODUCT(({AM_P}="any")*({AM_A}="")*({AM_F}="")*ROW({AM_P}))'
    cell(HELP_ROW0, H_DEFAULT, f'=IF({dflt}>0,INDEX({AM_TEXT},{dflt}),"")')
    cell(HELP_ROW0 - 1, H_DEFAULT, "Default aspect meaning")


def _reading_counts(ws, rules, lr_row0, block_rows, title=READING_COUNTS_TITLE):
    """Running counts of her readings (S23_ChartReadings), one 18-column group per block start row in block_rows."""
    cell = lambda r, c, v: ws.cell(row=r, column=c, value=v)
    ref = rules["reference"]
    hf, lords, names, bh, matrix, sign_of_house = _hf, LA_LORDS, LA_NAMES, _bh, LA_MATRIX, _sign_of_house
    n_cr = len(rules.get("chart_readings", []))
    cr, lr_col = _cr, _lr_col
    cell(lr_row0 - 2, 1, title).font = Font(bold=True, color="6B1D2B")
    _head(ws, lr_row0 - 1, ["Reading row"] + [f"{('aspects the house', 'aspects its lord')[kind]} {blk + 1}: {p}"
                                              for blk in range(len(block_rows)) for kind in range(2) for p in br.PLANET_ORDER])
    for m in range(n_cr):
        r = lr_row0 + m
        cell(r, 1, m + 2)
        for blk, b0 in enumerate(block_rows):
            hb, lord_cell = f"$B${b0}", f"$B${b0 + 1 + 9 + 27}"
            for k, p in enumerate(br.PLANET_ORDER):
                hits = (f'AND({hb}<>"",{cr(1, m)}="aspects",{cr(4, m)}={hb},{cr(CR_FIRST, m)}="{p}")',
                        f'AND({lord_cell}<>"",{cr(1, m)}="aspects lord",{cr(CR_LORD, m)}={lord_cell},{cr(CR_ON + k, m)}=1)')
                for kind in range(2):
                    c = lr_col(blk, kind, k)
                    prev = f"{L(c)}{r - 1}+" if m else ""
                    cell(r, c, f"={prev}IF({hits[kind]},1,0)")


def _block_header(ws, row):
    _head(ws, row, ["Step", "Planet / house", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "",
                               "Supports", "Pressure"])


def _house_block(ws, rules, blk, b0, house_cell, lr_row0):
    """One 75-row block for the house in house_cell: the bhava, occupants, aspects, lord, Parivartana, company, and the
    Supports / Pressure columns (Session 27 steps 1-5)."""
    cell = lambda r, c, v: ws.cell(row=r, column=c, value=v)
    ref = rules["reference"]
    hf, lords, names, bh, matrix, sign_of_house = _hf, LA_LORDS, LA_NAMES, _bh, LA_MATRIX, _sign_of_house
    n_rules = len(rules["class_rules"])
    ci, gate, lr_col = LA_CLASS_INDEX, _lord_in_gate, _lr_col
    summary = lambda r, g, b, t: _summary_cells(ws, r, g, b, t)
    readings = lambda r, c0, c: _readings_cells(ws, rules, r, c0, c, lr_row0)
    hcell = house_cell
    hb, sb = f"$B${b0}", f"$C${b0}"
    H = _ord(hb)
    cell(b0, 1, "bhava")
    cell(b0, 2, f'=IF({hcell}="","",{hcell})')
    cell(b0, 3, f'=IF($B${b0}="","",{sign_of_house(hb)})')
    cell(b0, 4, f'=IF($B${b0}="","",INDEX({names},$C${b0}+1))')
    cell(b0, 5, f'=IF($B${b0}="","",INDEX(S23_Ref_Calc!${L(REF_SIGNLINE_COL)}$3:${L(REF_SIGNLINE_COL)}$14,$C${b0}+1))')
    r = b0 + 1
    for k, p in enumerate(br.PLANET_ORDER):                                     # 2 · planets in the house
        hrow, pr = HELP_ROW0 + k, PREDICT_ROW0 + k
        cell(r, 1, "occupant")
        cell(r, 2, p)
        cell(r, 3, f'=AND({hb}<>"",${L(H_HOUSE)}${hrow}={hb})')
        cell(r, 4, f"=${L(H_NATURE)}${hrow}")
        cell(r, 5, f"=S23_Predict_Calc!$E${pr}")
        cell(r, 6, f"=S23_Predict_Calc!$D${pr}")
        cell(r, 7, f"=S23_Predict_Calc!$P${pr}")
        cell(r, 8, f'=OR(S23_Predict_Calc!$F${pr}="Debilitated",S23_Predict_Calc!$F${pr}="Deep Debilitated")')
        ben = f'${L(H_CLASS)}${hrow}="benefic"'
        txt = f'IF(AND({ben},$H{r}),$B{r}&" (benefic, debilitated) in the "&{H},$B{r}&" ("&$D{r}&") in the "&{H})'
        summary(r, f'AND($C{r},{ben},NOT($H{r}))', f'AND($C{r},OR(NOT({ben}),$H{r}))', txt)
        r += 1
    for k, p in enumerate(br.PLANET_ORDER):                                     # 3 · planets aspecting it
        hrow = HELP_ROW0 + k
        for sl in range(3):
            cell(r, 1, "aspect")
            cell(r, 2, p)
            cell(r, 3, f'=AND({hb}<>"",${L(H_TARGET + sl)}${hrow}<>"",${L(H_TARGET + sl)}${hrow}={sb})')
            cell(r, 4, f'=${L(H_ANAME + sl)}${hrow}&""')
            for j in range(3):
                cell(r, 5 + j, f"=${L(H_MEAN + 3 * sl + j)}${hrow}")
            cell(r, 8, f'=${L(H_RULES)}${hrow}&""')
            readings(r, 9, lr_col(blk, 0, k))
            phrase = f"${L(H_PHRASE)}${hrow}"
            txt = (f'IF({hb}=11,$B{r}&" aspects the 11th"&IF({phrase}<>""," "&{phrase},""),'
                   f'$B{r}&" ("&${L(H_NATURE)}${hrow}&") aspects the "&{H})')
            summary(r, f'AND($C{r},OR({hb}=11,${L(H_CLASS)}${hrow}="benefic"))',
                    f'AND($C{r},{hb}<>11,${L(H_CLASS)}${hrow}="malefic")', txt)
            r += 1
    lr = r                                                                      # 4 · the lord
    B, C = f"$B${lr}", f"$C${lr}"
    cell(lr, 1, "lord")
    cell(lr, 2, f'=IF({hb}="","",INDEX({lords},{hb}))')
    cell(lr, 3, f'=IF({B}="","",{hf(H_HOUSE, B)})')
    cell(lr, 4, f'=IF({B}="","",{hf(H_SIGN, B)})')
    cell(lr, 5, f'=IF({B}="","",INDEX({names},$D${lr}+1))')
    cls = "&".join(f'IF(INDEX({matrix},{C},{ci[c]})=1," and {c}","")' for c in ("Kendra", "Trikona", "Dusthana", "Badhaka"))
    cell(lr, 23, f'=IF({B}="","",MID({cls},6,99))')
    cell(lr, 32, f'=IF({B}="",FALSE,INDEX({matrix},{C},{ci["Kendra"]})=1)')        # the sits-in house is a Kendra?
    cell(lr, 33, f'=IF({B}="",FALSE,INDEX({matrix},{C},{ci["Trikona"]})=1)')       # … a Trikona?
    kt = "&".join(f'IF(AND(OR(AND(S23_ClassRules!$A${2 + m}="Kendra",$AF${lr}),AND(S23_ClassRules!$A${2 + m}="Trikona",$AG${lr})),'
                  f'S23_ClassRules!$B${2 + m}="any",NOT(ISNUMBER(SEARCH(", "&{C}&",",", "&S23_ClassRules!$C${2 + m}&",")))),'
                  f'" "&S23_ClassRules!$D${2 + m},"")'
                  for m in range(n_rules))
    cell(lr, 24, f'=IF({B}="","",{kt})')
    cell(lr, 6, (f'=IF({B}="","",IF({C}={hb},"The lord sits in its own bhava, so the matters of this house are protected and strengthened.",'
                 f'"Placed in the "&{_ord(C)}&" house"&IF($W${lr}<>"",", a "&$W${lr}&" bhava","")&"."'
                 f'&$X${lr}&IF(OR({C}=6,{C}=8,{C}=12)," A difficult placement.","")'
                 # class of 19 Nov 2026: where the Lagna lord and the 3rd lord sit; a lord in the 8th
                 f'&IF({hb}=1," {br.LAGNA_LORD_RULE}","")&IF({hb}=3," {br.THIRD_LORD_RULE}","")'
                 f'&IF({hb}=8," {br.EIGHTH_LORD_RULE}","")'  # class of 28 Nov 2026: where the 8th lord sits
                 f'&IF({C}=8," The 8th is tension, problems and suffering: the matters of the "&{_ord(hb)}&" house become the source of tension.","")))'))
    cell(lr, 7, f'=IF({B}="","",{hf(H_DIG, B)})')
    cell(lr, 8, f'=IF({B}="","",{hf(H_STRENGTH, B)})')
    lord_y = f"INDEX({lords},{C})"
    cell(lr, 12, f'=IF({B}="",FALSE,AND({C}<>{hb},{hf(H_HOUSE, lord_y)}={hb},{lord_y}<>{B}))')
    lo_, hi_ = f"MIN({hb},{C})", f"MAX({hb},{C})"
    cell(lr, 13, (f'=IF({B}="",0,IF({gate(lo_, hi_, "", True)},SUMPRODUCT(({LX}="yes")*((({LO}={lo_})*({SI}={hi_}))'
                  f'+(({LO}={hi_})*({SI}={lo_})))*ROW({LO})),0))'))
    for col, cond in ((14, ""), (15, "strong"), (16, "weak")):
        cell(lr, col, (f'=IF({B}="",0,IF({gate(hb, C, cond, False)},SUMPRODUCT(({LO}={hb})*({SI}={C})*({LC}="{cond}")'
                       f'*({LX}<>"yes")*ROW({LO})),0))'))
    st = f"$H${lr}"
    use_s, use_w = f'OR({st}="strong",{st}="mixed",{st}="depends")', f'OR({st}="weak",{st}="mixed",{st}="depends")'
    cell(lr, 22, (f'=MID(IF($N${lr}>0,CHAR(10)&CHAR(10)&INDEX({L_TEXT},$N${lr}),"")'
                  f'&IF(AND($O${lr}>0,{use_s}),CHAR(10)&CHAR(10)&INDEX({L_TEXT},$O${lr}),"")'
                  f'&IF(AND($P${lr}>0,{use_w}),CHAR(10)&CHAR(10)&INDEX({L_TEXT},$P${lr}),""),3,32000)'))
    cell(lr, 17, (f'=IF({B}="","","The lord of the "&{H}&" house ("&{bh(1, hb)}&") is placed in the "&{_ord(C)}&" house ("&{bh(1, C)}'
                  f'&"), in "&$E${lr}&". Blend their karakatwas — "&{H}&" house: "&{bh(2, hb)}&". "&{_ord(C)}&" house: "&{bh(2, C)}'
                  f'&". People: "&{bh(3, hb)}&" with "&{bh(3, C)}&". Body: "&{bh(4, hb)}&" with "&{bh(4, C)}&".")'))
    cell(lr, 18, (f'=IF({B}="","","Parivartana: the lords of the "&{_ord(lo_)}&" and "&{_ord(hi_)}&" houses have exchanged signs. '
                  f'Blend the two houses — "&{_ord(lo_)}&" house: "&{bh(2, lo_)}&". "&{_ord(hi_)}&" house: "&{bh(2, hi_)}&".")'))
    # the other direction of a Parivartana (lord of the sits-in house back in this house), its lord judged by R3
    for col, cond in ((25, ""), (26, "strong"), (27, "weak")):
        cell(lr, col, (f'=IF({B}="",0,IF({gate(C, hb, cond, False)},SUMPRODUCT(({LO}={C})*({SI}={hb})*({LC}="{cond}")'
                       f'*({LX}<>"yes")*ROW({LO})),0))'))
    cell(lr, 28, f'=IF({B}="","",{hf(H_STRENGTH, lord_y)})')
    st2 = f"$AB${lr}"
    use_s2, use_w2 = f'OR({st2}="strong",{st2}="mixed",{st2}="depends")', f'OR({st2}="weak",{st2}="mixed",{st2}="depends")'
    cell(lr, 29, (f'=MID(IF($Y${lr}>0,CHAR(10)&CHAR(10)&INDEX({L_TEXT},$Y${lr}),"")'
                  f'&IF(AND($Z${lr}>0,{use_s2}),CHAR(10)&CHAR(10)&INDEX({L_TEXT},$Z${lr}),"")'
                  f'&IF(AND($AA${lr}>0,{use_w2}),CHAR(10)&CHAR(10)&INDEX({L_TEXT},$AA${lr}),""),3,32000)'))
    for col, (rc, rs, rw, us, uw) in ((30, ("$N", "$O", "$P", use_s, use_w)), (31, ("$Y", "$Z", "$AA", use_s2, use_w2))):
        cell(lr, col, (f'=IF({rc}${lr}>0,INDEX({L_STATUS},{rc}${lr}),IF(AND({rs}${lr}>0,{us}),INDEX({L_STATUS},{rs}${lr}),'
                       f'IF(AND({rw}${lr}>0,{uw}),INDEX({L_STATUS},{rw}${lr}),"")))'))
    both = lambda a_, b_: f'MID(IF({a_}<>"",CHAR(10)&CHAR(10)&{a_},"")&IF({b_}<>"",CHAR(10)&CHAR(10)&{b_},""),3,32000)'
    V, AC = f"$V${lr}", f"$AC${lr}"
    pre = lambda x: f'IF({x}<>"",CHAR(10)&CHAR(10)&{x},"")'
    swap_text = (f'MID(CHAR(10)&CHAR(10)&INDEX({L_TEXT},$M${lr})&IF({hb}<{C},{pre(V)}&{pre(AC)},{pre(AC)}&{pre(V)}),3,32000)')
    cell(lr, 9, (f'=IF({B}="","",IF($L${lr},IF($M${lr}>0,{swap_text},IF({V}&{AC}="",$R${lr},'
                 f'IF({hb}<{C},{both(V, AC)},{both(AC, V)}))),IF({V}<>"",{V},$Q${lr})))'))
    cell(lr, 10, (f'=IF({B}="","",IF($L${lr},IF($M${lr}>0,INDEX({L_STATUS},$M${lr}),IF({V}&{AC}="","blend",'
                  f'IF({hb}<{C},IF({V}<>"",$AD${lr},$AE${lr}),IF({AC}<>"",$AE${lr},$AD${lr})))),IF($AD${lr}<>"",$AD${lr},"blend")))'))
    hits = ",".join(f'{hf(H_TARGET + sl, B)}={sb}' for sl in range(3))
    cell(lr, 11, (f'=IF({B}="","",IF(AND(OR({hits}),$G${lr}<>"Debilitated",$G${lr}<>"Deep Debilitated"),'
                  f'"The lord aspects its own house, so the "&{H}&" house is strong.",""))'))
    # request of 24 Nov 2026: Supports/Pressure judge the lord by its overall strength (class of 29 Oct); column H
    # (Session 29) still chooses the lord-in text above
    cell(lr, LORD_OVERALL_COL, f'=IF({B}="","",{hf(H_OVERALL, B)})')
    ov = f"${L(LORD_OVERALL_COL)}${lr}"
    summary(lr, f'{ov}="strong"', f'{ov}="weak"', f'"The "&{H}&" lord "&{B}&" is "&{ov}&" overall"')
    cell(lr + 1, 1, "lord (2)")
    cell(lr + 1, SUPPORT_COL, f'=IF(AND({B}<>"",$K${lr}<>""),"The "&{H}&" lord "&{B}&" aspects its own house","")')
    cell(lr + 1, PRESSURE_COL, f'=IF(AND({B}<>"",OR({C}=6,{C}=8,{C}=12)),"The "&{H}&" lord "&{B}&" is in the "&{_ord(C)}&", a difficult placement","")')
    r = lr + 2
    for k, p in enumerate(br.PLANET_ORDER):                                     # 5 · with the lord
        hrow = HELP_ROW0 + k
        cell(r, 1, "with")
        cell(r, 2, p)
        cell(r, 3, f'=AND({B}<>"",$B{r}<>{B},${L(H_SIGN)}${hrow}=$D${lr})')
        cell(r, 4, f'=${L(H_RULES)}${hrow}&""')
        txt = f'$B{r}&" ("&${L(H_NATURE)}${hrow}&") is with the "&{H}&" lord"'
        summary(r, f'AND($C{r},${L(H_CLASS)}${hrow}="benefic")', f'AND($C{r},${L(H_CLASS)}${hrow}="malefic")', txt)
        r += 1
    for k, p in enumerate(br.PLANET_ORDER):                                     # 5 · aspecting the lord
        hrow = HELP_ROW0 + k
        for sl in range(3):
            cell(r, 1, "with-aspect")
            cell(r, 2, p)
            cell(r, 3, f'=AND({B}<>"",$B{r}<>{B},${L(H_TARGET + sl)}${hrow}<>"",${L(H_TARGET + sl)}${hrow}=$D${lr})')
            cell(r, 4, f'=${L(H_ANAME + sl)}${hrow}&""')
            cell(r, 5, f'=${L(H_RULES)}${hrow}&""')
            for j in range(3):
                cell(r, 6 + j, f"=${L(H_MEAN + 3 * sl + j)}${hrow}")
            readings(r, 9, lr_col(blk, 1, k))
            txt = f'$B{r}&" ("&${L(H_NATURE)}${hrow}&") aspects the "&{H}&" lord"'
            summary(r, f'AND($C{r},${L(H_CLASS)}${hrow}="benefic")', f'AND($C{r},${L(H_CLASS)}${hrow}="malefic")', txt)
            r += 1
    assert r == b0 + BLOCK_ROWS, (r, b0)


def _karaka_rows(ws, rules, row0, kline_row0, karaka_cells, note_cell):
    """The karaka rows (Session 27 step 6) and their summary lines; note_cell is the karaka note (an expression)."""
    cell = lambda r, c, v: ws.cell(row=r, column=c, value=v)
    ref = rules["reference"]
    hf, lords, names, bh, matrix, sign_of_house = _hf, LA_LORDS, LA_NAMES, _bh, LA_MATRIX, _sign_of_house
    summary = lambda r, g, b, t: _summary_cells(ws, r, g, b, t)
    for i, kc in enumerate(karaka_cells):
        r = row0 + i
        B = f"$B${r}"
        cell(r, 1, "karaka")
        cell(r, 2, f'=IF({kc}="","",{kc})')
        cell(r, 3, f'=IF({B}="","",{hf(H_HOUSE, B)})')
        cell(r, 4, f'=IF({B}="","",{hf(H_SIGN, B)})')
        cell(r, 5, f'=IF({B}="","",INDEX({names},$D${r}+1))')
        cell(r, 6, f'=IF({B}="","",{hf(H_DIG, B)})')
        cell(r, 7, f'=IF({B}="","",{hf(H_COMB, B)})')
        cell(r, 8, f'=IF({B}="","",{hf(H_RETRO, B)})')
        cell(r, 9, f'=IF({B}="","",{hf(H_STRENGTH, B)})')
        cell(r, 10, f'=IF({B}="","",{note_cell})')
        hit_by = lambda m: "OR(" + ",".join(f"${L(H_TARGET + sl)}${HELP_ROW0 + br.PLANET_ORDER.index(m)}=$D${r}"
                                           for sl in range(len(ref["SPECIAL_ASPECTS"][m]))) + ")"
        cell(r, KARAKA_OVERALL_COL, f'=IF({B}="","",{hf(H_OVERALL, B)})')
        cell(r, 11, '=IF({B}="","",MID({x},3,99))'.format(B=B, x="&".join(
            f'IF(AND({B}<>"{m}",{hit_by(m)}),", {m}","")' for m in br.STRENGTH_MALEFICS)))
        k0 = kline_row0 + i * KLINE_ROWS
        cell(k0, 1, "karaka line")
        cell(k0, PRESSURE_COL, f'=IF(AND({B}<>"",OR($C${r}=6,$C${r}=8,$C${r}=12)),"Karaka "&{B}&" is in the "&{_ord(f"$C${r}")},"")')
        for j, m in enumerate(br.STRENGTH_MALEFICS):
            cell(k0 + 1 + j, 1, "karaka line")
            cell(k0 + 1 + j, PRESSURE_COL, f'=IF(AND({B}<>"",{B}<>"{m}",{hit_by(m)}),"Karaka "&{B}&" is aspected by {m}","")')
        cell(k0 + 6, 1, "karaka line")
        ov = f"${L(KARAKA_OVERALL_COL)}${r}"
        summary(k0 + 6, f'AND({ov}="strong",$C${r}<>6,$C${r}<>8,$C${r}<>12)', f'{ov}="weak"', f'"Karaka "&{B}&" is "&{ov}&" overall"')


def _life_area_sheet(ws, rules):
    """Session 27's 7-step method for the area chosen in B2 — equal to bhava_rules.life_area (see life_area_from_sheet)."""
    ws["A1"] = "Life areas (Session 27) — pick the area in B2; the 7 steps follow for the chart on S23_Chart"
    ws["A1"].font = Font(bold=True, color="6B1D2B", size=13)
    hf, lords, sign_of_house = _hf, LA_LORDS, _sign_of_house
    gender = f"S23_Chart!{GENDER_CELL}"
    LA = lambda c: f"S23_LifeAreas!${c}$1:${c}$60"
    CK, CP, CH, CT = (f"S23_Conditions!${c}$2:${c}$300" for c in "ABCD")
    C_TEXT = "S23_Conditions!$D$1:$D$300"
    cell = lambda r, c, v: ws.cell(row=r, column=c, value=v)

    # ---- the area
    top = [(2, "Area of life (pick)", None), (3, "Row in S23_LifeAreas", f'=MATCH({AREA_CELL},{LA("B")},0)'),
           (4, "No", f"=INDEX({LA('A')},$B$3)"), (5, "Houses", f'=INDEX({LA("C")},$B$3)&""'),
           (6, "Link", f'=INDEX({LA("F")},$B$3)&""'), (7, "Source", f'=INDEX({LA("G")},$B$3)&""'),
           (8, "House 1", '=VALUE(TRIM(LEFT($B$5,FIND(",",$B$5&",")-1)))'),
           (9, "House 2", '=IFERROR(VALUE(TRIM(MID($B$5,FIND(",",$B$5)+1,9))),"")'),
           (10, "Karakas (Ready Reckoner)", f'=INDEX({LA("D")},$B$3)&""'), (11, "Karaka for a woman's chart", f'=INDEX({LA("E")},$B$3)&""'),
           (12, "Karaka 1", f'=IF(AND($B$11<>"",{gender}="Female"),$B$11,TRIM(LEFT($B$10,FIND(",",$B$10&",")-1)))'),
           (13, "Karaka 2", f'=IF(AND($B$11<>"",{gender}="Female"),"",IFERROR(TRIM(MID($B$10,FIND(",",$B$10)+1,99)),""))')]
    for r, label, f in top:
        cell(r, 1, label)
        if f:
            cell(r, 2, f)
    ws[AREA_CELL] = rules["life_areas"][7]["area"]
    ws[AREA_CELL].fill = INPUT_FILL
    n_areas = len(rules["life_areas"])
    for i in range(n_areas):                                   # a hidden copy of the areas: see _chart_sheet
        ws.cell(row=2 + i, column=AREA_LIST_COL, value=f'=S23_LifeAreas!$B${2 + i}&""')
    ws.column_dimensions[L(AREA_LIST_COL)].hidden = True
    col = L(AREA_LIST_COL)
    dv = DataValidation(type="list", formula1=f"=${col}$2:${col}${1 + n_areas}", allow_blank=False)
    ws.add_data_validation(dv)
    dv.add(AREA_CELL)
    best = lambda key, planet, house: [f"SUMPRODUCT(({CK}={key})*({CP}={pl})*({CH}={hh})*ROW({CK}))"
                                       for pl, hh in ((planet, house), ('""', house), (planet, '""'), ('""', '""'))]
    jh = best('"jupiter_husband"', '"Jupiter"', '""')
    vm = best('"venus_meets_wife"', "$B$12", hf(H_HOUSE, "$B$12"))
    pick = lambda b: f"IF({b[0]}>0,{b[0]},IF({b[1]}>0,{b[1]},IF({b[2]}>0,{b[2]},{b[3]})))"
    cell(14, 1, "Karaka note")
    cell(14, 2, (f'=IF($B$11="","",IF({gender}="Female",IF({jh[2]}>0,INDEX({C_TEXT},{jh[2]}),IF({jh[3]}>0,INDEX({C_TEXT},{jh[3]}),"")),'
                 f'IF({gender}="Male",IF({pick(vm)}>0,INDEX({C_TEXT},{pick(vm)}),""),'
                 f'"For a woman\'s chart the husband\'s karaka is "&$B$11&".")))'))
    for r, label, col in ((15, "Supports", SUPPORT_COL), (16, "Pressure", PRESSURE_COL)):
        cell(r, 1, label)
        parts = "&".join(f'IF(${L(col)}${x}<>"",CHAR(10)&${L(col)}${x},"")' for x in range(BLOCK_ROW0, LINK_ROW0 + 3))
        cell(r, 2, f"=MID({parts},2,32000)").alignment = WRAP
    ws.column_dimensions["A"].width = 24
    ws.column_dimensions["B"].width = 60

    _helper_table(ws, rules)
    _reading_counts(ws, rules, LR_ROW0, [BLOCK_ROW0 + blk * BLOCK_ROWS for blk in range(2)])
    _block_header(ws, BLOCK_ROW0 - 1)
    for blk, hcell in enumerate(("$B$8", "$B$9")):
        _house_block(ws, rules, blk, BLOCK_ROW0 + blk * BLOCK_ROWS, hcell, LR_ROW0)
    _karaka_rows(ws, rules, KARAKA_ROW0, KLINE_ROW0, ("$B$12", "$B$13"), "$B$14")

    # ---- PAC link (Love marriage) and the karakas' combination
    pac_on = '$B$6="PAC"'
    a, b = "$B$8", "$B$9"
    la, lb = f"INDEX({lords},{a})", f"INDEX({lords},{b})"
    A, Bo = _ord(a), _ord(b)
    at = lambda x: hf(H_HOUSE, x)
    hits_sign = lambda x, sgn: "OR(" + ",".join(f"{hf(H_TARGET + sl, x)}={sgn}" for sl in range(3)) + ")"
    items = [(f"{at(la)}={b}", f'{A}&" lord in the "&{Bo}'),
             (f"{at(lb)}={a}", f'{Bo}&" lord in the "&{A}'),
             (f"AND({at(la)}={b},{at(lb)}={a},{la}<>{lb})", f'"Exchange between the "&{A}&" and "&{Bo}&" lords"'),
             (f"AND({la}<>{lb},{hf(H_SIGN, la)}={hf(H_SIGN, lb)})", f'"The "&{A}&" and "&{Bo}&" lords are together"'),
             (hits_sign(la, sign_of_house(b)), f'"The "&{A}&" lord aspects the "&{Bo}&" house"'),
             (hits_sign(lb, sign_of_house(a)), f'"The "&{Bo}&" lord aspects the "&{A}&" house"'),
             (f"AND({la}<>{lb},{hits_sign(la, hf(H_SIGN, lb))})", f'"The "&{A}&" lord aspects the "&{Bo}&" lord"'),
             (f"AND({la}<>{lb},{hits_sign(lb, hf(H_SIGN, la))})", f'"The "&{Bo}&" lord aspects the "&{A}&" lord"')]
    for i, (cond, text) in enumerate(items):
        r = PAC_ROW0 + i
        cell(r, 1, "pac")
        cell(r, 2, f'=IF(AND({pac_on},{b}<>""),IF({cond},{text},""),"")')
        cell(r, SUPPORT_COL, f'=IF($B{r}<>"","PAC link: "&$B{r},"")')
    pp, qq = "$B$12", "$B$13"
    on = f'AND({pac_on},{qq}<>"")'
    name_hit = lambda x, y: (f'IF({hf(H_TARGET, x)}={hf(H_SIGN, y)},{hf(H_ANAME, x)},IF({hf(H_TARGET + 1, x)}={hf(H_SIGN, y)},'
                             f'{hf(H_ANAME + 1, x)},{hf(H_ANAME + 2, x)}))')
    links = [(f"{hf(H_SIGN, pp)}={hf(H_SIGN, qq)}", f'{pp}&" and "&{qq}&" are together in the "&{_ord(hf(H_HOUSE, pp))}'),
             (hits_sign(pp, hf(H_SIGN, qq)), f'{pp}&" aspects "&{qq}&" ("&{name_hit(pp, qq)}&" aspect)"'),
             (hits_sign(qq, hf(H_SIGN, pp)), f'{qq}&" aspects "&{pp}&" ("&{name_hit(qq, pp)}&" aspect)"')]
    for i, (cond, text) in enumerate(links):
        r = LINK_ROW0 + i
        cell(r, 1, "link")
        cell(r, 2, f'=IF({on},IF({cond},{text},""),"")')
        cell(r, SUPPORT_COL, f'=$B{r}&""')
    _love_check_rows(ws, a, b, A, Bo, lords, hits_sign, sign_of_house)
    for c in range(3, 19):
        ws.column_dimensions[L(c)].width = 18
    for c in (SUPPORT_COL, PRESSURE_COL):
        ws.column_dimensions[L(c)].width = 40


def _love_check_rows(ws, a, b, A, Bo, lords, hits_sign, sign_of_house):
    """The love-marriage check (request of 3 Dec 2026) — equal to bhava_rules.love_check: her three conditions (rows
    LOVE_ROW0…: name, met, detail, source), her related lines that hold (LOVE_REL_ROW0…: text, source; helper cells in
    columns F-H) and the verdict (LOVE_VERDICT_ROW)."""
    cell = lambda r, c, v: ws.cell(row=r, column=c, value=v)
    hf = _hf
    on = f'AND($B$6="PAC",{b}<>"")'
    hh = lambda x: hf(H_HOUSE, x)
    known = lambda x: f"ISNUMBER({hf(H_SIGN, x)})"
    la, lb, l1 = f"INDEX({lords},{a})", f"INDEX({lords},{b})", f"INDEX({lords},1)"
    c1, c2, c3 = LOVE_ROW0, LOVE_ROW0 + 1, LOVE_ROW0 + 2
    join = lambda rows: "MID(" + "&".join(f'IF($B${r}<>"","; "&$B${r},"")' for r in rows) + ",3,999)"
    # 1 · the two houses linked (PAC, S27 p.13)
    cell(c1, 2, f'=IF({on},"The "&{A}&" and the "&{Bo}&" linked (PAC)","")')
    cell(c1, 3, f'=IF({on},SUMPRODUCT(--(LEN($B${PAC_ROW0}:$B${PAC_ROW0 + 7})>0))>0,FALSE)')
    cell(c1, 4, (f'=IF({on},IF($C${c1},{join(range(PAC_ROW0, PAC_ROW0 + 8))},IF(AND({known(la)},{known(lb)}),'
                 f'"The "&{A}&" lord "&{la}&" sits in the "&{_ord(hh(la))}&" and the "&{Bo}&" lord "&{lb}&" in the "&{_ord(hh(lb))}'
                 f'&"; no position, aspect or conjunction links them.","The lords"&CHAR(39)&" signs are not known.")),"")'))
    cell(c1, 5, f'=IF({on},$B$7,"")')
    # 2 · the two karakas combined (S27 p.13)
    pp, qq = "$B$12", "$B$13"
    cell(c2, 2, f'=IF({on},{pp}&" and "&{qq}&" combined","")')
    cell(c2, 3, f'=IF({on},SUMPRODUCT(--(LEN($B${LINK_ROW0}:$B${LINK_ROW0 + 2})>0))>0,FALSE)')
    cell(c2, 4, (f'=IF({on},IF($C${c2},{join(range(LINK_ROW0, LINK_ROW0 + 3))},IF(AND({pp}<>"",{qq}<>"",{known(pp)},{known(qq)}),'
                 f'{pp}&" sits in the "&{_ord(hh(pp))}&" and "&{qq}&" in the "&{_ord(hh(qq))}&"; neither is with or aspects the other.",'
                 f'{pp}&CHAR(39)&"s or "&{qq}&CHAR(39)&"s sign is not known.")),"")'))
    cell(c2, 5, f'=IF({on},$B$7,"")')
    # 3 · Venus in the 7th (class of 4 Nov 2026)
    hv = hh('"Venus"')
    cell(c3, 2, f'=IF({on},"Venus in the "&{Bo},"")')
    cell(c3, 3, f'=IF({on},IF({known(chr(34) + "Venus" + chr(34))},{hv}={b},FALSE),FALSE)')
    cell(c3, 4, f'=IF({on},IF({known(chr(34) + "Venus" + chr(34))},"Venus sits in the "&{_ord(hv)}&".","Venus"&CHAR(39)&"s sign is not known."),"")')
    cell(c3, 5, f'=IF({on},"{br.VENUS_7TH_SOURCE}","")')
    for r in (c1, c2, c3):
        cell(r, 1, "love condition")
    # related lines: a planet's Extra points (looked up once per group in F/G, split into lines in H)
    gib = lambda c: f"S23_GrahaInBhava!${c}$2:${c}$400"
    has = lambda words, x: "OR(" + ",".join(f'ISNUMBER(SEARCH("{w}",{x}))' for w in words) + ")"
    groups = [('"Venus"', hv, f'AND({known(chr(34) + "Venus" + chr(34))},{hv}<>{b})', br.LOVE_WORDS, f'"Venus in the "&{_ord(hv)}&": "')]
    for n in ("Rahu", "Ketu"):
        hn = hh(f'"{n}"')
        groups.append((f'"{n}"', b, f'IF({known(chr(34) + n + chr(34))},{hn}={b},FALSE)', br.CASTE_WORDS, f'"{n} in the "&{Bo}&": "'))
    for g, (planet, house, cond, words, prefix) in enumerate(groups):
        r0 = LOVE_REL_ROW0 + g * br.LOVE_LINES
        row_no = f"SUMPRODUCT(({gib('A')}={planet})*({gib('B')}={house})*ROW({gib('A')}))"
        cell(r0, 6, f'=IF({on},IF({cond},{row_no},0),0)')
        cell(r0, 7, f'=IF($F${r0}>0,INDEX(S23_GrahaInBhava!$D:$D,$F${r0})&"","")')
        src = f'IF($F${r0}>0,INDEX(S23_GrahaInBhava!$F:$F,$F${r0})&"","")'
        for j in range(br.LOVE_LINES):
            r = r0 + j
            G = f"$G${r0}"
            cell(r, 1, "love related")
            cell(r, 8, f'=TRIM(MID(SUBSTITUTE({G},CHAR(10),REPT(" ",LEN({G}))),{j}*LEN({G})+1,LEN({G})))')
            cell(r, 2, f'=IF(AND($H${r}<>"",{has(words, f"$H${r}")}),{prefix}&$H${r},"")')
            cell(r, 3, f'=IF($B${r}<>"",{src},"")')
    # Rahu aspecting the 7th, or with or aspecting its lord (class of 28 Nov 2026)
    r = LOVE_REL_ROW0 + 3 * br.LOVE_LINES
    rahu = '"Rahu"'
    am = lambda c: f"S23_AspectMeaning!${c}$2:${c}$300"
    lb_ok = f'AND({known(lb)},{lb}<>"Rahu")'
    hows = (f'MID(IF({hits_sign(rahu, sign_of_house(b))}," and aspects the "&{Bo},"")'
            f'&IF({lb_ok},IF({hf(H_SIGN, lb)}={hf(H_SIGN, rahu)}," and is with the "&{Bo}&" lord",'
            f'IF({hits_sign(rahu, hf(H_SIGN, lb))}," and aspects the "&{Bo}&" lord","")),""),6,999)')
    cell(r, 1, "love related")
    cell(r, 8, f'=IF({on},IF({known(rahu)},IF({hh(rahu)}<>{b},{hows},""),""),"")')
    cell(r, 6, f'=SUMPRODUCT(({am("A")}="Rahu")*({am("B")}="")*({am("C")}="")*ROW({am("A")}))')
    cell(r, 2, f'=IF(AND($H${r}<>"",$F${r}>0),"Rahu "&$H${r}&". "&SUBSTITUTE(INDEX(S23_AspectMeaning!$D:$D,$F${r}),"In class: ",""),"")')
    cell(r, 3, f'=IF($B${r}<>"",INDEX(S23_AspectMeaning!$F:$F,$F${r})&"","")')
    # the Lagna lord in the 5th (class of 19 Nov 2026)
    r += 1
    cell(r, 1, "love related")
    cell(r, 2, (f'=IF({on},IF({known(l1)},IF({hh(l1)}={a},"The Lagna lord "&{l1}&" sits in the "&{A}'
                f'&", the house of love and romance: {br.LAGNA_LORD_RULE}",""),""),"")'))
    cell(r, 3, f'=IF($B${r}<>"","{br.LAGNA_LORD_SOURCE}","")')
    # the running daśā joins the two houses (her tip of 12 Nov 2026)
    r += 1
    dc = PREFIX + "Dasha_Calc"
    m, k = f"{dc}!$B${DASHA_CUR_ROW}", f"{dc}!$B${DASHA_CUR_ROW + 1}"
    tied = lambda x, h: f'OR({hh(x)}={h},INDEX({lords},{h})={x})'
    why = lambda x: (f'MID(IF({hh(x)}={a},", in the "&{A},"")&IF(INDEX({lords},{a})={x},", lord of the "&{A},"")'
                     f'&IF({hh(x)}={b},", in the "&{Bo},"")&IF(INDEX({lords},{b})={x},", lord of the "&{Bo},""),3,999)')
    joined = (f"OR(AND({tied(m, a)},{tied(k, b)}),AND({tied(k, a)},{tied(m, b)}),AND({tied(m, a)},{tied(m, b)}),"
              f"AND({tied(k, a)},{tied(k, b)}))")
    cell(r, 1, "love related")
    cell(r, 6, f'=IF(AND({on},{dc}!$B${DASHA_CUR_ROW + 3}),{why(m)},"")')
    cell(r, 7, f'=IF(AND({on},{dc}!$B${DASHA_CUR_ROW + 3}),{why(k)},"")')
    cell(r, 2, (f'=IF(AND({on},{dc}!$B${DASHA_CUR_ROW + 3}),IF({joined},"The running daśā joins the "&{A}&" and the "&{Bo}&": "'
                f'&{m}&IF($F${r}<>""," ("&$F${r}&")","")&" – "&{k}&IF($G${r}<>""," ("&$G${r}&")","")&". {br.DASHA_TIP}",""),"")'))
    cell(r, 3, f'=IF($B${r}<>"","{br.DASHA_TIP_SOURCE}","")')
    # the verdict
    v = LOVE_VERDICT_ROW
    cell(v, 1, "love verdict")
    cell(v, 2, (f'=IF({on},IF($C${c1},"Indicated by her main rule: the "&{A}&" and the "&{Bo}&" are linked.",'
                f'IF(OR($C${c2},$C${c3}),"Her main rule (the "&{A}&" and the "&{Bo}&" linked) does not hold; "'
                f'&MID(IF($C${c2},"; "&$B${c2},"")&IF($C${c3},"; "&$B${c3},""),3,999)&".",'
                f'"Her conditions for a love marriage do not hold.")),"")'))


def life_area_from_sheet(ws):
    """Read a recalculated S23_LifeArea_Calc back into the shape bhava_rules.life_area returns."""
    v = lambda r, c: ws.cell(row=r, column=c).value
    txt = lambda r, c: "" if v(r, c) is None else str(v(r, c))
    num = lambda r, c: int(round(float(v(r, c))))
    yes = lambda r, c: bool(v(r, c)) and v(r, c) not in ("FALSE", 0)
    rules_list = lambda s: [int(x) for x in s.split(",") if x.strip()]
    means = lambda r, c0: [txt(r, c0 + j) for j in range(3) if txt(r, c0 + j)]
    shown = lambda r, c0: [txt(r, c0 + j) for j in range(READINGS_SHOWN + 1) if txt(r, c0 + j)]
    link = txt(6, 2)
    houses = [num(8, 2)] + ([num(9, 2)] if txt(9, 2) else [])
    bhavas, supports, pressure = [], [], []
    for blk in range(len(houses)):
        b0 = BLOCK_ROW0 + blk * BLOCK_ROWS
        r = b0 + 1
        occ = []
        for _ in range(9):
            if yes(r, 3):
                occ.append({"planet": txt(r, 2), "nature": txt(r, 4), "text": txt(r, 5), "status": txt(r, 6),
                            "nature_lines": txt(r, 7).split("\n") if txt(r, 7) else [], "debilitated": yes(r, 8)})
            r += 1
        asp = []
        for _ in range(27):
            if yes(r, 3):
                asp.append({"by": txt(r, 2), "aspect": txt(r, 4), "rules": rules_list(txt(r, 8)), "meanings": means(r, 5),
                            "readings": shown(r, 9)})
            r += 1
        lord = None
        if txt(r, 2):
            lord = {"planet": txt(r, 2), "house": num(r, 3), "sign": num(r, 4), "rashi": txt(r, 5), "placement_line": txt(r, 6),
                    "dignity": txt(r, 7), "strength": txt(r, 8), "overall": txt(r, LORD_OVERALL_COL), "text": txt(r, 9),
                    "status": txt(r, 10), "dictum": txt(r, 11)}
        r += 2
        company = []
        for _ in range(9):
            if yes(r, 3):
                company.append({"planet": txt(r, 2), "how": "with", "aspect": "", "rules": rules_list(txt(r, 4)), "meanings": [],
                                "readings": []})
            r += 1
        for _ in range(27):
            if yes(r, 3):
                company.append({"planet": txt(r, 2), "how": "aspect", "aspect": txt(r, 4), "rules": rules_list(txt(r, 5)),
                                "meanings": means(r, 6), "readings": shown(r, 9)})
            r += 1
        bhavas.append({"house": num(b0, 2), "sign": num(b0, 3), "rashi": txt(b0, 4), "sign_line": txt(b0, 5),
                       "occupants": occ, "aspecting": asp, "lord": lord, "with_lord": company})
    karakas = []
    for i in range(2):
        r = KARAKA_ROW0 + i
        if txt(r, 2):
            karakas.append({"planet": txt(r, 2), "house": num(r, 3), "sign": num(r, 4), "rashi": txt(r, 5), "dignity": txt(r, 6),
                            "combust": yes(r, 7), "retro": yes(r, 8), "strength": txt(r, 9),
                            "overall": txt(r, KARAKA_OVERALL_COL), "note": txt(r, 10),
                            "malefic_aspects": [x for x in txt(r, 11).split(", ") if x]})
    for r in range(BLOCK_ROW0, LINK_ROW0 + 3):
        if txt(r, SUPPORT_COL):
            supports.append(txt(r, SUPPORT_COL))
        if txt(r, PRESSURE_COL):
            pressure.append(txt(r, PRESSURE_COL))
    pac = [txt(PAC_ROW0 + i, 2) for i in range(8) if txt(PAC_ROW0 + i, 2)] if link == "PAC" else None
    plink = [txt(LINK_ROW0 + i, 2) for i in range(3) if txt(LINK_ROW0 + i, 2)] if link == "PAC" else None
    love = None
    if link == "PAC":
        love = {"conditions": [dict(name=txt(r, 2), met=yes(r, 3), detail=txt(r, 4), source=txt(r, 5))
                               for r in range(LOVE_ROW0, LOVE_ROW0 + 3)],
                "related": [dict(text=txt(r, 2), source=txt(r, 3)) for r in range(LOVE_REL_ROW0, LOVE_REL_ROW0 + LOVE_REL_ROWS)
                            if txt(r, 2)],
                "verdict": txt(LOVE_VERDICT_ROW, 2)}
    return {"no": num(4, 2), "area": txt(2, 2), "houses": houses, "link": link, "source": txt(7, 2), "bhavas": bhavas,
            "karakas": karakas, "pac": pac, "planet_link": plink, "supports": supports, "pressure": pressure,
            "love_check": love}


def _bv_pasp_rows(rules):
    """(planet, slot, house count, target planet) for every aspect slot onto every other planet, in graha_graha's order."""
    sa = rules["reference"]["SPECIAL_ASPECTS"]
    return [(p, sl, h, q) for p in br.PLANET_ORDER for sl, h in enumerate(sa[p]) for q in br.PLANET_ORDER if q != p]


def _bv_rows(rules):
    """Row numbers that depend on the aspect table's length: the life areas and the running counts."""
    area0 = BV_PASP_ROW0 + len(_bv_pasp_rows(rules)) + 2
    return area0, area0 + BV_AREA_ROWS + 3


def _bhava_sheet(ws, rules):
    """The Prediction read bhāva by bhāva for the house picked in B2 — equal to bhava_sheet_view(bhava_rules.bhava_reading)
    (see bhava_from_sheet): its classes, the four layers, the facts of every planet, its karakas, supports and pressure,
    and the life areas that read it."""
    ref = rules["reference"]
    assert max(len(ref["BHAVA_INFO"][str(h)]["karaka"]) for h in range(1, 13)) <= 2, "the sheet has room for two karakas"
    ws["A1"] = "Bhāva by bhāva — pick the house in B2; its classes, the four layers, kārakas and life areas follow"
    ws["A1"].font = Font(bold=True, color="6B1D2B", size=13)
    cell = lambda r, c, v: ws.cell(row=r, column=c, value=v)
    hb = f"${BHAVA_CELL[0]}${BHAVA_CELL[1:]}"
    area0, lr0 = _bv_rows(rules)
    ref_col = lambda c, row: f"INDEX(S23_Ref_Calc!${L(c)}$3:${L(c)}$14,{row})"
    planet_ref = lambda j, k: f"S23_Ref_Calc!${L(REF_PLANET_COL0 + j)}${3 + k}"

    # ---- the house
    sup = lambda col: "=MID(" + "&".join(f'IF(${L(col)}${x}<>"",CHAR(10)&${L(col)}${x},"")'
                                          for x in range(BV_BLOCK_ROW0, BV_KLINE_ROW0 + 2 * KLINE_ROWS)) + ",2,32000)"
    top = [(2, "House (pick 1-12)", None), (3, "Sign # (0-11)", f"=MOD(S23_Chart!$D$3+{hb}-1,12)"),
           (4, "Rāśi", f"=INDEX({LA_NAMES},$B$3+1)"), (5, "Name", f"={_bh(1, hb)}"), (6, "Full name", f"={ref_col(REF_FULLNAME_COL, hb)}"),
           (7, "Significations", f"={_bh(2, hb)}"), (8, "People", f"={_bh(3, hb)}"), (9, "Body", f"={_bh(4, hb)}"),
           (10, "Sign line", f"={ref_col(REF_SIGNLINE_COL, '$B$3+1')}"), (11, "Kārakas", f'={ref_col(REF_KARAKA_COL, hb)}&""'),
           (12, "Kāraka 1", '=TRIM(LEFT($B$11,FIND(",",$B$11&",")-1))'),
           (13, "Kāraka 2", '=IFERROR(TRIM(MID($B$11,FIND(",",$B$11)+1,99)),"")'),
           (14, "Supports", sup(SUPPORT_COL)), (15, "Pressure", sup(PRESSURE_COL)),
           (16, "Classes", f'=INDEX(S23_Classes_Calc!$M${MATRIX_ROW0 + 1}:$M${MATRIX_ROW0 + 12},{hb})&""')]
    for r, label, f in top:
        cell(r, 1, label)
        if f:
            cell(r, 2, f).alignment = WRAP
    ws[BHAVA_CELL] = 1
    ws[BHAVA_CELL].fill = INPUT_FILL
    dv = DataValidation(type="list", formula1='"' + ",".join(str(h) for h in range(1, 13)) + '"', allow_blank=False)
    ws.add_data_validation(dv)
    dv.add(BHAVA_CELL)

    # ---- its classes, each with its meaning (the first sentence of its Nature) and the Badhaka note
    _head(ws, BV_CLASS_ROW0 - 1, ["In this house?", "Class", "Other names", "Meaning", "Note"])
    cls = lambda col, r: f'INDEX(S23_Classes!${col}$1:${col}$60,MATCH($B{r},S23_Classes!$B$1:$B$60,0))&""'
    mode, lord = f"S23_Classes_Calc!$B${BADHAKA_ROW}", f"S23_Classes_Calc!$E${BADHAKA_ROW}"
    word = '"dual"'
    for m_, w_ in reversed(list(br.MODE_WORD.items())[:-1]):
        word = f'IF({mode}="{m_}","{w_}",{word})'
    for i, name in enumerate(br.CLASS_ORDER):
        r = BV_CLASS_ROW0 + i
        cell(r, 1, f"=INDEX({LA_MATRIX},{hb},{i + 1})=1")
        cell(r, 2, name)
        cell(r, 3, f'=IFERROR({cls("E", r)},"")')
        cell(r, 4, f'=IFERROR(IFERROR(LEFT({cls("F", r)},FIND(". ",{cls("F", r)})),{cls("F", r)}),"")')
        cell(r, 5, (f'=IF($B{r}="Badhaka","For a "&{word}&" ("&{mode}&") Lagna the "&{_ord(hb)}&" is the Badhaka sthāna; '
                    f'its lord "&{lord}&" is the Badhakādhipati.","")'))

    # ---- the facts and the per-planet texts of every planet (Predict_Calc, Roles_Calc, GrahaRashi)
    fc = BV_FACT_COLS
    _head(ws, BV_FACT_ROW0 - 1, [k.replace("_", " ").capitalize() for k in fc])
    for k, p in enumerate(br.PLANET_ORDER):
        r, pr, cr = BV_FACT_ROW0 + k, PREDICT_ROW0 + k, PLANET_ROW0 + k
        pc = lambda name: f"S23_Predict_Calc!${L(PREDICT_COLS[name])}${pr}"
        strong, lost = f"S23_Predict_Calc!$M${pr}", f"S23_Predict_Calc!$N${pr}"
        sign = f"S23_Chart!$D${cr}"
        cell(r, fc["planet"], p)
        cell(r, fc["house"], f"=S23_Chart!$E${cr}")
        cell(r, fc["classes"], f'={pc("classes")}&""')
        cell(r, fc["roles"], f'=S23_Roles_Calc!$H${ROLES_ROW0 + k}&""')
        cell(r, fc["dignity"], f'={pc("dignity")}&""')
        cell(r, fc["dignity_effect"], f'=IFERROR(INDEX(S23_DignityEffect!$C$2:$C$10,MATCH(${L(fc["dignity"])}{r},S23_DignityEffect!$A$2:$A$10,0))&"","")')
        cell(r, fc["digbala"], f'=IF({strong}=0,"",IF($B{r}={strong},"strong",IF($B{r}={lost},"lost","")))')
        cell(r, fc["digbala_text"], (f'=IF({pc("digbala_line")}<>"",{pc("digbala_line")},IF({strong}=0,"{br.DIGBALA_NODE_TEXT}",'
                                     f'"{DIGBALA_NEITHER}"&{_ord(strong)}&", weakest in the "&{_ord(lost)}))'))
        for name in ("strength", "reasons", "class_texts", "moon_strength", "nature_lines", "twelfth_line", "degree_stage",
                     "age_note", "conditions", "active", "readings", "dignity_line", "remedies", "overall", "stronger",
                     "weaker", "strength_points"):
            cell(r, fc[name], f'={pc(name)}&""')
        for name, col in (("text", "C"), ("extra", "D"), ("status", "E")):          # straight from her row: a blank stays ""
            cell(r, fc[name], f'=INDEX(S23_GrahaInBhava!${col}$1:${col}$300,S23_Predict_Calc!$L${pr})&""')
        gr = (f"SUMPRODUCT((S23_GrahaRashi!$A$2:$A$300=$A{r})*(S23_GrahaRashi!$B$2:$B$300={sign}+1)"
              f"*ROW(S23_GrahaRashi!$A$2:$A$300))")
        cell(r, fc["gr_row"], f"={gr}")
        g = f"${L(fc['gr_row'])}{r}"
        rashi_ref = lambda j: ref_col(REF_RASHI_COL0 + j, f"{sign}+1")
        for j, name in enumerate(("tatwa", "direction", "varna")):
            cell(r, fc[name], f"={rashi_ref(j)}")
        cell(r, fc["mode"], f"={ref_col(5, f'{sign}+1')}")
        cell(r, fc["gr_text"], (f'=IF({g}>0,INDEX(S23_GrahaRashi!$C$1:$C$300,{g}),$A{r}&" in "&{ref_col(2, f"{sign}+1")}'
                                f'&" ("&{ref_col(3, f"{sign}+1")}&"): "&$N{r}&" tatwa, "&$O{r}&" direction, "&$P{r}&" varna, "'
                                f'&$Q{r}&" rāśi. The rāśi\'s traits: "&{rashi_ref(3)}&". "&${L(fc["dignity_line"])}{r})'))
        cell(r, fc["gr_status"], f'=IF({g}>0,INDEX(S23_GrahaRashi!$D$1:$D$300,{g}),"blend")')
    for c, w in ((fc["text"], 50), (fc["gr_text"], 50), (fc["class_texts"], 40)):
        ws.column_dimensions[L(c)].width = w

    # ---- the house block (Session 27 steps 1-5), the karakas (step 6) and her readings
    _helper_table(ws, rules)
    _reading_counts(ws, rules, lr0, [BV_BLOCK_ROW0], "Running counts of her readings (S23_ChartReadings) for this house")
    _block_header(ws, BV_BLOCK_ROW0 - 1)
    _house_block(ws, rules, 0, BV_BLOCK_ROW0, hb, lr0)
    _karaka_rows(ws, rules, BV_KARAKA_ROW0, BV_KLINE_ROW0, ("$B$12", "$B$13"), '""')

    # ---- Layer 4: planets meeting in this house, and aspects onto the planets here
    deg = lambda q: f"S23_Chart!$C${PLANET_ROW0 + br.PLANET_ORDER.index(q)}"
    sg = lambda q: f"S23_Chart!$D${PLANET_ROW0 + br.PLANET_ORDER.index(q)}"
    pair_row = lambda a, b: (f"SUMPRODUCT((S23_GrahaPair!$A$2:$A$300=\"{a}\")*(S23_GrahaPair!$B$2:$B$300=\"{b}\")"
                             f"*ROW(S23_GrahaPair!$A$2:$A$300))")
    orb = ref["COMBUST_ORB"]
    _head(ws, BV_CONJ_ROW0 - 1, ["A", "B", "Here?", "Conjunction", "Status", "Combust note", "Row in GrahaPair", "Relation"])
    for i, (a, b) in enumerate(BV_PAIRS):
        r = BV_CONJ_ROW0 + i
        cell(r, 1, a)
        cell(r, 2, b)
        cell(r, 3, f"=AND({sg(a)}=$B$3,{sg(b)}=$B$3)")
        cell(r, 7, f"={pair_row(a, b)}")
        cell(r, 4, f'=INDEX(S23_GrahaPair!$C$1:$C$300,$G{r})&""')
        cell(r, 5, f'=INDEX(S23_GrahaPair!$E$1:$E$300,$G{r})&""')
        cell(r, 8, f'=INDEX(S23_GrahaPair!$G$1:$G$300,$G{r})&""')            # her line: friends, or not (4 Nov 2026)
        if a == "Sun" and b in ref["COMBUST_PLANETS"]:
            cell(r, 6, (f'=IF(ABS({deg(a)}-{deg(b)})<={orb},"{b} is within {orb}° of the Sun (combust): "'
                        f'&{planet_ref(2, br.PLANET_ORDER.index(b))}&".","")'))
        else:
            cell(r, 6, '=""')
    _head(ws, BV_PASP_ROW0 - 1, ["By", "To", "Here?", "Text", "Status", "Row in GrahaPair"])
    for i, (p, sl, h, q) in enumerate(_bv_pasp_rows(rules)):
        r = BV_PASP_ROW0 + i
        k = br.PLANET_ORDER.index(p)
        a, b = sorted((p, q), key=br.PLANET_ORDER.index)
        cell(r, 1, p)
        cell(r, 2, q)
        cell(r, 3, f"=AND(${L(H_TARGET + sl)}${HELP_ROW0 + k}={sg(q)},{sg(q)}=$B$3)")
        cell(r, 6, f"={pair_row(a, b)}")
        asp = f"INDEX(S23_GrahaPair!$D$1:$D$300,$F{r})"
        cell(r, 4, (f'="{p}\'s {br.aspect_name(p, h)} aspect falls on {q}: {p}\'s qualities ("&{planet_ref(0, k)}'
                    f'&") colour what {q} signifies ("&{planet_ref(1, br.PLANET_ORDER.index(q))}&")."'
                    f'&IF(TRIM({asp})<>""," "&{asp},"")'))
        cell(r, 5, f'=IF(TRIM({asp})<>"",INDEX(S23_GrahaPair!$E$1:$E$300,$F{r})&"","blend")')

    # ---- the life areas that read this house
    _head(ws, area0 - 1, ["No", "Area", "Reads this house?"])
    for m in range(BV_AREA_ROWS):
        r, src = area0 + m, 2 + m
        cell(r, 1, f'=IF(S23_LifeAreas!$B${src}="","",S23_LifeAreas!$A${src})')
        cell(r, 2, f'=S23_LifeAreas!$B${src}&""')
        cell(r, 3, f'=AND($B{r}<>"",ISNUMBER(SEARCH(","&{hb}&",",","&SUBSTITUTE(S23_LifeAreas!$C${src}," ","")&",")))')
    ws.column_dimensions["A"].width = 18
    ws.column_dimensions["B"].width = 60
    for c in range(3, 19):
        ws.column_dimensions[L(c)].width = 18
    for c in (SUPPORT_COL, PRESSURE_COL):
        ws.column_dimensions[L(c)].width = 40


def bhava_from_sheet(ws):
    """Read a recalculated S23_Bhava_Calc back into the shape bhava_sheet_view(bhava_rules.bhava_reading(...)) returns."""
    v = lambda r, c: ws.cell(row=r, column=c).value
    txt = lambda r, c: "" if v(r, c) is None else str(v(r, c))
    num = lambda r, c: int(round(float(v(r, c))))
    yes = lambda r, c: bool(v(r, c)) and v(r, c) not in ("FALSE", 0)
    rules_list = lambda s: [int(x) for x in s.split(",") if x.strip()]
    split = lambda s: [x for x in s.split(", ") if x]
    means = lambda r, c0: [txt(r, c0 + j) for j in range(3) if txt(r, c0 + j)]
    shown = lambda r, c0: [txt(r, c0 + j) for j in range(READINGS_SHOWN + 1) if txt(r, c0 + j)]
    fc = BV_FACT_COLS
    rows = {txt(BV_FACT_ROW0 + k, 1): BV_FACT_ROW0 + k for k in range(9)}
    f = lambda p, name: txt(rows[p], fc[name])

    def facts(p):
        r = rows[p]
        return {"house": num(r, fc["house"]), "classes": split(f(p, "classes")), "roles": split(f(p, "roles")),
                "dignity": f(p, "dignity"), "dignity_effect": f(p, "dignity_effect"), "digbala": f(p, "digbala"),
                "digbala_text": f(p, "digbala_text"), "strength": f(p, "strength"), "reasons": split(f(p, "reasons")),
                "class_texts": f(p, "class_texts"), "overall": f(p, "overall"), "stronger": split(f(p, "stronger")),
                "weaker": split(f(p, "weaker"))}

    b0 = BV_BLOCK_ROW0
    r = b0 + 1
    occ = []
    for _ in range(9):
        if yes(r, 3):
            p = txt(r, 2)
            occ.append({"planet": p, "nature": txt(r, 4), "facts": facts(p), "text": f(p, "text"), "status": f(p, "status"),
                        "extra": f(p, "extra"), "moon_strength": f(p, "moon_strength"), "nature_lines": f(p, "nature_lines"),
                        "twelfth_line": f(p, "twelfth_line"), "degree_stage": f(p, "degree_stage"), "age_note": f(p, "age_note"),
                        "conditions": f(p, "conditions"), "active": f(p, "active"), "readings": f(p, "readings"),
                        "remedies": f(p, "remedies"), "strength_points": f(p, "strength_points"),
                        "graha_rashi": {"text": f(p, "gr_text"), "status": f(p, "gr_status"), "tatwa": f(p, "tatwa"),
                                        "direction": f(p, "direction"), "varna": f(p, "varna"), "mode": f(p, "mode")},
                        "dignity_line": f(p, "dignity_line")})
        r += 1
    asp = []
    for _ in range(27):
        if yes(r, 3):
            asp.append({"by": txt(r, 2), "aspect": txt(r, 4), "rules": rules_list(txt(r, 8)), "meanings": means(r, 5),
                        "readings": shown(r, 9)})
        r += 1
    lord = None
    if txt(r, 2):
        lord = {"planet": txt(r, 2), "facts": facts(txt(r, 2)), "house": num(r, 3), "sign": num(r, 4), "rashi": txt(r, 5),
                "exchange": num(r, 3) if yes(r, 12) else None, "placement_line": txt(r, 6), "text": txt(r, 9),
                "status": txt(r, 10), "dictum": txt(r, 11)}
    r += 2
    company = []
    for _ in range(9):
        if yes(r, 3):
            company.append({"planet": txt(r, 2), "how": "with", "aspect": "", "rules": rules_list(txt(r, 4)), "meanings": [],
                            "readings": []})
        r += 1
    for _ in range(27):
        if yes(r, 3):
            company.append({"planet": txt(r, 2), "how": "aspect", "aspect": txt(r, 4), "rules": rules_list(txt(r, 5)),
                            "meanings": means(r, 6), "readings": shown(r, 9)})
        r += 1
    karakas = []
    for i in range(2):
        r = BV_KARAKA_ROW0 + i
        if txt(r, 2):
            karakas.append({"planet": txt(r, 2), "house": num(r, 3), "sign": num(r, 4), "rashi": txt(r, 5), "dignity": txt(r, 6),
                            "combust": yes(r, 7), "retro": yes(r, 8), "strength": txt(r, 9),
                            "overall": txt(r, KARAKA_OVERALL_COL), "note": txt(r, 10),
                            "malefic_aspects": [x for x in txt(r, 11).split(", ") if x], "facts": facts(txt(r, 2))})
    supports = [txt(x, SUPPORT_COL) for x in range(b0, BV_KLINE_ROW0 + 2 * KLINE_ROWS) if txt(x, SUPPORT_COL)]
    pressure = [txt(x, PRESSURE_COL) for x in range(b0, BV_KLINE_ROW0 + 2 * KLINE_ROWS) if txt(x, PRESSURE_COL)]
    conj = [{"a": txt(r, 1), "b": txt(r, 2), "text": txt(r, 4), "status": txt(r, 5), "combust_note": txt(r, 6), "relation": txt(r, 8)}
            for r in range(BV_CONJ_ROW0, BV_CONJ_ROW0 + len(BV_PAIRS)) if yes(r, 3)]
    pasp, r = [], BV_PASP_ROW0
    while txt(r, 1):
        if yes(r, 3):
            pasp.append({"by": txt(r, 1), "to": txt(r, 2), "text": txt(r, 4), "status": txt(r, 5)})
        r += 1
    area0 = r + 2
    areas = [{"no": num(x, 1), "area": txt(x, 2)} for x in range(area0, area0 + BV_AREA_ROWS) if yes(x, 3)]
    classes = [{"name": txt(x, 2), "other_names": txt(x, 3), "meaning": txt(x, 4), "note": txt(x, 5)}
               for x in range(BV_CLASS_ROW0, BV_CLASS_ROW0 + len(br.CLASS_ORDER)) if yes(x, 1)]
    return {"house": num(2, 2), "sign": num(3, 2), "rashi": txt(4, 2), "name": txt(5, 2), "full_name": txt(6, 2),
            "significations": txt(7, 2), "people": txt(8, 2), "body": txt(9, 2), "classes": classes, "sign_line": txt(10, 2),
            "supports": supports, "pressure": pressure, "occupants": occ, "aspecting": asp, "lord": lord,
            "conjunctions": conj, "planet_aspects": pasp, "lord_company": company, "karakas": karakas, "life_areas": areas}


def bhava_sheet_view(reading):
    """What S23_Bhava_Calc shows of bhava_rules.bhava_reading: texts joined as on S23_Predict_Calc, the first
    READINGS_SHOWN of her sentences, the dignity label without its note, no source references (plan decision P3)."""
    shown = lambda xs: xs[:READINGS_SHOWN] + ([MORE_ON_PAGE] if len(xs) > READINGS_SHOWN else [])

    def facts(f):
        return {"house": f["house"], "classes": f["classes"], "roles": f["roles"], "dignity": f["dignity"]["label"],
                "dignity_effect": f["dignity_effect"], "digbala": f["digbala"] or "", "digbala_text": f["digbala_text"],
                "strength": f["strength"]["word"], "reasons": f["strength"]["reasons"], "class_texts": "\n".join(f["class_texts"]),
                "overall": f["overall"]["word"], "stronger": f["overall"]["stronger"], "weaker": f["overall"]["weaker"]}

    def occupant(o):
        ds, act = o["degree_stage"], [c["key"] for c in o["conditions"] if c["active"]]
        return {"planet": o["planet"], "nature": o["nature"], "facts": facts(o["facts"]), "text": o["text"], "status": o["status"],
                "extra": "\n".join(o["extra"]), "moon_strength": o["moon_strength"],
                "nature_lines": "\n".join(x["text"] for x in o["nature_lines"]), "twelfth_line": o["twelfth_line"],
                "degree_stage": " ".join(ds["lines"]) if ds else "", "age_note": ds["age_note"] if ds else "",
                "conditions": "\n".join(c["text"] for c in o["conditions"]), "active": ", ".join(act),
                "readings": "\n\n".join(shown(o["readings"])), "graha_rashi": o["graha_rashi"], "dignity_line": o["dignity_line"],
                "remedies": "\n".join(x["text"] for x in o["remedies"]),
                "strength_points": strength_points_text(o["planet"], o["facts"]["overall"]["word"], o["strength_points"])}

    lord = reading["lord"]
    return dict(reading, occupants=[occupant(o) for o in reading["occupants"]],
                aspecting=[dict(a, readings=shown(a["readings"])) for a in reading["aspecting"]],
                lord=None if lord is None else {**{k: v for k, v in lord.items() if k != "source"}, "facts": facts(lord["facts"])},
                conjunctions=[{k: c[k] for k in ("a", "b", "text", "status", "combust_note", "relation")} for c in reading["conjunctions"]],
                planet_aspects=[{k: a[k] for k in ("by", "to", "text", "status")} for a in reading["planet_aspects"]],
                lord_company=[dict(w, readings=shown(w["readings"])) for w in reading["lord_company"]],
                karakas=[dict(k, facts=facts(k["facts"])) for k in reading["karakas"]])


# ---- Yoga_Calc ------------------------------------------------------------------------------------
YOGA_ROW0 = 4                                 # Yoga_Calc: one row per key of bhava_rules.YOGA_KEYS (header row 3)
YOGA_COLS = dict(key=1, name=2, group=3, formed=4, planets=5, strength=6, active=7, cancel=8, with_=9, retro=10,
                 remedies=11, definition=12, results=13, source=14)
YOGA_FLAG_COL0 = 15                           # Yoga_Calc helper: 1 for each planet that forms the yoga (planet order)
YOGA_WORD_COL0 = 24                           # Yoga_Calc helper: those planets' strength words as the yoga counts them
YOGA_COND_COL = 33                            # Yoga_Calc helper: two cells of conditions a row's flags share
YOGA_WITHL_COL0 = 35                          # Yoga_Calc helper: the malefics with each of its planets (10 Dec 2026)
YOGA_RAHUL_COL = 44                           # Yoga_Calc helper: its planets Rāhu is with (10 Dec 2026)
YOGA_HELP_ROW0 = YOGA_ROW0 + len(br.YOGA_KEYS) + 3      # Yoga_Calc: per planet sign, house, dignity … (header above)
YOGA_ASP_COL0 = 12                            # Yoga_Calc helper table: "aspects Sun" … "aspects Ketu" (TRUE / FALSE)
YOGA_HOUSE_ROW0 = YOGA_HELP_ROW0 + 9 + 3      # Yoga_Calc: per house, its Pāpa Kartari remedy (10 Dec 2026)
YOGA_PAIRS = {"chandra_mangala": ("Moon", "Mars"), "guru_chandala": ("Jupiter", "Rahu"), "guru_mangala": ("Jupiter", "Mars")}
YOGA_GREAT = {"ruchaka": "Mars", "bhadra": "Mercury", "hamsa": "Jupiter", "malavya": "Venus", "sasa": "Saturn"}
YOGA_LORD_IN = {"harsha": (6, (8, 12)), "sarala": (8, (6, 12)), "vimala": (12, (6, 8))}
YOGA_FLANKS = {"vesi": ("Sun", 0), "vasi": ("Sun", 1), "ubhayachari": ("Sun", 2),
               "sunafa": ("Moon", 0), "anafa": ("Moon", 1), "durudhara": ("Moon", 2)}


def _yoga_sheet(ws, rules):
    """bhava_rules.yogas in formulas (her yogas of 2024: S29 pp.18-49, S30 pp.2-57). Per yoga a 1 in the helper
    columns for each planet that forms it; from those whether it forms, its planets, its strength (S29 p.17: strong
    when all are strong, weak when all are weak, else mixed — a malefic of the yoga aspecting another of its planets
    does not count against it, except in the combined Pañca Mahāpuruṣa entry, whose five are each their own),
    whether the running Mahādaśā or Bhukti lord is one of them, and what cancels
    Kemadruma Yoga (S30 p.33). Her name, rule and results are looked up in S23_Yogas. Her class of 10 Dec 2026: a
    malefic with one of its planets (not one of the yoga's own, nor the Sun with Mercury) makes that planet's strong
    word mixed, and is named; the remedies — Pāpa Kartari from the table per house, Rāhu with its planets, a weak
    Moon."""
    ref = rules["reference"]
    P = br.PLANET_ORDER
    assert [br.is_male_sign(rules, i) for i in range(12)] == [i % 2 == 0 for i in range(12)]
    lords = [p for p in P if any(r["lord"] == p for r in ref["RASHI"])]
    h0, h8 = YOGA_HELP_ROW0, YOGA_HELP_ROW0 + 8
    hr = lambda p: h0 + P.index(p)
    names = f"$A${h0}:$A${h8}"
    cell = lambda c: (lambda p: f"${c}${hr(p)}")
    S, H, LBL, W, DISP, DEB, EXA, OWNEX, ISK, IST = (cell(c) for c in "BCDEFGHIJK")
    by = lambda c, x: f"INDEX(${c}${h0}:${c}${h8},MATCH({x},{names},0))"       # column c of the planet named by x
    acol = lambda q: L(YOGA_ASP_COL0 + P.index(q))
    A = lambda p, q: f"${acol(q)}${hr(p)}"                                    # p's aspect falls on q's sign
    arow = lambda p: f"${L(YOGA_ASP_COL0)}${hr(p)}:${L(YOGA_ASP_COL0 + 8)}${hr(p)}"
    A_to = lambda p, x: f"INDEX({arow(p)},MATCH({x},{names},0))"
    A_from = lambda x, q: f"INDEX(${acol(q)}${h0}:${acol(q)}${h8},MATCH({x},{names},0))"
    A_xy = lambda x, y: (f"INDEX(${L(YOGA_ASP_COL0)}${h0}:${L(YOGA_ASP_COL0 + 8)}${h8},MATCH({x},{names},0),"
                         f"MATCH({y},{names},0))")
    LORD = lambda h: f"S23_Classes_Calc!$C${HOUSELORD_ROW0 + h - 1}"
    FRM = lambda x, p: f"(MOD({S(p)}-{S(x)},12)+1)"                            # p counted from x (x = the 1st)
    inh = lambda e, hs: "OR(" + ",".join(f"{e}={h}" for h in dict.fromkeys(hs)) + ")"
    OR = lambda xs: xs[0] if len(xs) == 1 else "OR(" + ",".join(xs) + ")"
    AND = lambda *xs: "AND(" + ",".join(xs) + ")"
    q = lambda p: f'"{p}"'
    K, T, D = br.KENDRA_HOUSES, br.TRIKONA_HOUSES, br.DUSTHANA_HOUSES
    three = ("Mercury", "Jupiter", "Venus")
    sign_name = lambda e: f"INDEX(S23_Ref_Calc!$B$3:$B$14,{e}+1)"
    male = lambda e: f"MOD({e},2)=0"

    def flags(key, C1, C2):
        """{planet: Excel test that it forms the yoga}, and the formulas of the row's two condition cells."""
        if key == "gaja_kesari":
            g = inh(FRM("Moon", "Jupiter"), K)
            return {"Moon": g, "Jupiter": g}, None, None
        if key == "budha_aditya":
            g = f"{S('Sun')}={S('Mercury')}"
            return {"Sun": g, "Mercury": g}, None, None
        if key in YOGA_PAIRS:
            a, b = YOGA_PAIRS[key]
            g = f"OR({S(a)}={S(b)},AND({A(a, b)},{A(b, a)}))"
            return {a: g, b: g}, None, None
        if key == "maha_bhagya":
            g, d, lag = f"S23_Chart!${GENDER_CELL[0]}${GENDER_CELL[1:]}", f"S23_Chart!${DAY_CELL[0]}${DAY_CELL[1:]}", "S23_Chart!$D$3"
            three_male = [male(lag), male(S("Sun")), male(S("Moon"))]
            c1 = (f'OR(AND({g}="Male",{d}="yes",{",".join(three_male)}),'
                  f'AND({g}="Female",{d}="no",{",".join(f"NOT({x})" for x in three_male)}))')
            return {"Sun": C1, "Moon": C1}, c1, None
        if key in ("shubha_kartari", "papa_kartari"):
            group = br.BENEFICS if key == "shubha_kartari" else br.STRENGTH_MALEFICS
            gap = lambda a, b: f"MOD({S(b)}-{S(a)},12)"
            return {p: OR([f"{gap(p, o)}={n}" for o in group if o != p for n in (2, 10)]) for p in group}, None, None
        if key == "amala":
            return {p: f"OR({H(p)}=10,{FRM('Moon', p)}=10)" for p in three}, None, None
        if key in YOGA_GREAT:
            p = YOGA_GREAT[key]
            return {p: AND(inh(H(p), K), OWNEX(p))}, None, None
        if key == "pancha_mahapurusha":                                 # S29 pp.38-39: any of the five
            return {p: AND(inh(H(p), K), OWNEX(p)) for p in YOGA_GREAT.values()}, None, None
        if key == "raja":
            link = lambda a, b: (f"AND(OR(AND({ISK(a)},{IST(b)}),AND({ISK(b)},{IST(a)})),OR({S(a)}={S(b)},"
                                 f"AND({DISP(a)}={q(b)},{DISP(b)}={q(a)}),AND({A(a, b)},{A(b, a)})))")
            return {p: OR([link(p, o) for o in lords if o != p]) for p in lords}, None, None
        if key in YOGA_LORD_IN:
            h, places = YOGA_LORD_IN[key]
            return {p: AND(f"{LORD(h)}={q(p)}", inh(H(p), places)) for p in lords}, None, None
        if key == "viparita_raja":                                      # class of 17 Dec 2026: the duṣthāna lords connected
            def conn(h1, h2):
                a, b = LORD(h1), LORD(h2)
                return AND(f"{a}<>{b}", f'OR({by("B", a)}={by("B", b)},AND({by("F", a)}={b},{by("F", b)}={a}),'
                                         f"{A_xy(a, b)},{A_xy(b, a)})")
            pairs = [(h1, h2) for i, h1 in enumerate(D) for h2 in D[i + 1:]]
            out = {}
            for p in lords:
                own = [AND(f"{LORD(h)}={q(p)}", inh(H(p), places)) for h, places in YOGA_LORD_IN.values()]
                out[p] = OR(own + [AND(f"OR({LORD(h1)}={q(p)},{LORD(h2)}={q(p)})", conn(h1, h2)) for h1, h2 in pairs])
            return out, None, None
        if key == "yoga_karaka":                                        # class of 17 Dec 2026 (pp.60-65)
            return {p: AND(OR([f"{LORD(h)}={q(p)}" for h in br.YOGA_KARAKA_KENDRAS]),
                           OR([f"{LORD(h)}={q(p)}" for h in br.YOGA_KARAKA_TRIKONAS])) for p in lords}, None, None
        if key == "simhasana":
            return {p: f"OR(AND({LORD(1)}={q(p)},{H(p)}=10),AND({LORD(10)}={q(p)},{H(p)}=1))" for p in lords}, None, None
        if key == "vasumati":
            return {p: C1 for p in three}, AND(*(inh(H(p), (3, 6, 10, 11)) for p in three)), None
        if key == "chandradhi":                                         # all three (class of 17 Dec 2026)
            return {p: C1 for p in three}, AND(*(inh(FRM("Moon", p), (6, 7, 8)) for p in three)), None
        if key == "lakshmi":
            c1 = AND(by("I", LORD(9)), inh(by("C", LORD(9)), K + T), f'{by("E", LORD(1))}="strong"')
            return {p: AND(C1, f"OR({LORD(9)}={q(p)},{LORD(1)}={q(p)})") for p in lords}, c1, None
        if key == "dharma_karmadhipati":
            l9, l10 = LORD(9), LORD(10)
            c1 = AND(f"{l9}<>{l10}", f'OR({by("B", l9)}={by("B", l10)},AND({by("F", l9)}={l10},{by("F", l10)}={l9}),'
                                     f"{A_xy(l9, l10)},{A_xy(l10, l9)})")
            return {p: AND(C1, f"OR({l9}={q(p)},{l10}={q(p)})") for p in lords}, c1, None
        if key == "saraswati":                                          # her two ways (class of 17 Dec 2026)
            c1 = OR([AND(*(inh(H(p), K + T) for p in three)),
                     AND(*(inh(H(p), K + T + (2,)) for p in three), f"""OR({OWNEX('Jupiter')},{LBL('Jupiter')}="Friend's House")""")])
            return {p: C1 for p in three}, c1, None
        if key == "kemadruma":
            others = [p for p in br.SEVEN_GRAHAS if p != "Moon"]
            c1 = "NOT(" + OR([inh(FRM("Moon", p), (12, 1, 2)) for p in others]) + ")"
            word = '""'
            for label, w in reversed(list(br.YOGA_DIGNITY_WORD.items())):
                word = f'IF({LBL("Moon")}="{label}","{w}",{word})'
            nl = "CHAR(10)"
            lines = [f"""IF(OR({OWNEX('Moon')},{LBL('Moon')}="Friend's House"),{nl}&"The Moon is in "&{sign_name(S('Moon'))}&" ("&{word}&").","")""",
                     f'IF({inh(H("Moon"), K)},{nl}&"The Moon is in a Kendra (the "&{_ord(H("Moon"))}&").","")']
            lines += [f'IF({A(p, "Moon")},{nl}&"{p} aspects the Moon.","")' for p in ("Jupiter", "Venus")]
            lines += [f'IF({inh(FRM("Moon", p), (4, 7, 10))},{nl}&"{br._cap(br._nm(p))} is in the "&{_ord(FRM("Moon", p))}&" from the Moon.","")'
                      for p in others]
            return {"Moon": C1}, c1, "&".join(lines)
        if key == "sakata":
            g = inh(FRM("Jupiter", "Moon"), (6, 8, 12))
            return {"Moon": g, "Jupiter": g}, None, None
        if key == "deha_kashta":
            l1 = LORD(1)
            bad = "0" + "".join(f"+({H(m)}=1)*({l1}<>{q(m)})" for m in br.STRENGTH_MALEFICS)
            c1 = AND(f"{bad}>0", f'{by("E", l1)}="weak"')
            out = {}
            for p in P:
                parts = []
                if p in lords:
                    parts.append(AND(f"{l1}={q(p)}", inh(H(p), D)))
                    parts.append(AND(f"{l1}<>{q(p)}", f"{H(p)}=1", f"OR({LORD(6)}={q(p)},{LORD(8)}={q(p)},{LORD(12)}={q(p)})"))
                part3 = ([f"{l1}={q(p)}"] if p in lords else []) + ([f"{H(p)}=1"] if p in br.STRENGTH_MALEFICS else [])
                if part3:
                    parts.append(AND(C1, OR(part3)))
                if parts:
                    out[p] = OR(parts)
            return out, c1, None
        if key == "deha_pushti":
            l1 = LORD(1)
            good = lambda p: AND(f"{l1}<>{q(p)}", A_to(p, l1))
            c1 = f'INDEX(S23_Ref_Calc!$E$3:$E$14,{by("B", l1)}+1)="Chara"'
            c2 = OR([good(p) for p in br.BENEFICS])
            out = {}
            for p in P:
                parts = ([good(p)] if p in br.BENEFICS else []) + ([AND(f"{l1}={q(p)}", C2)] if p in lords else [])
                if parts:
                    out[p] = AND(C1, OR(parts))
            return out, c1, c2
        if key == "neecha_bhanga":
            exalted_in = {o: [int(n) - 1 for n, d in ref["RASHI_DIGNITY"].items() if o in d["exalted"]] for o in P}
            out = {}
            for p in P:
                d = DISP(p)
                why = [inh(by("C", d), K), f'{by("B", d)}={S(p)}', A_from(d, p), f'{by("F", d)}={q(p)}']   # … Parivartana
                why += [AND(f"{S(o)}={S(p)}", EXA(o)) for o in P if o != p]
                why += [AND(OR([f"{S(p)}={s}" for s in exalted_in[o]]), inh(H(o), K)) for o in P if o != p and exalted_in[o]]
                why += [inh(H(p), K)]
                why += [AND(DEB(o), A(o, p)) for o in P if o != p]
                out[p] = AND(DEB(p), OR(why))
            return out, None, None
        if key == "akhanda_samrajya":
            l11 = LORD(11)
            hurt_j = OR([f"OR({S(m)}={S('Jupiter')},{A(m, 'Jupiter')})" for m in br.STRENGTH_MALEFICS])
            hurt_l = OR([AND(f"{l11}<>{q(m)}", f'OR({S(m)}={by("B", l11)},{A_to(m, l11)})') for m in br.STRENGTH_MALEFICS])
            c1 = AND(f'OR({LORD(2)}="Jupiter",{LORD(5)}="Jupiter")', OWNEX("Jupiter"),
                     inh(f'(MOD({by("B", l11)}-{S("Moon")},12)+1)', K), f"NOT({hurt_j})", f"NOT({hurt_l})")
            return {p: (C1 if p == "Jupiter" else AND(C1, f"{l11}={q(p)}")) for p in lords}, c1, None
        if key in YOGA_FLANKS:
            x, side = YOGA_FLANKS[key]
            count = lambda n: "0" + "".join(f"+({FRM(x, p)}={n})" for p in br.FLANK_GRAHAS)
            cond = (f"AND({C1}>0,{C2}=0)", f"AND({C2}>0,{C1}=0)", f"AND({C1}>0,{C2}>0)")[side]
            if key == "vasi":                                           # ruling of 19 Dec 2026
                barred = "0" + "".join(f"+({FRM(x, p)}=12)" for p in br.VASI_BARRED)
                cond = f"AND({C2}>0,{C1}=0,{barred}=0)"
            at = lambda p: (f"{FRM(x, p)}=2", f"{FRM(x, p)}=12", f"OR({FRM(x, p)}=2,{FRM(x, p)}=12)")[side]
            out = {x: cond}
            out.update({p: AND(cond, at(p)) for p in br.FLANK_GRAHAS})
            return out, count(2), count(12)
        raise KeyError(key)

    ws["A1"] = "Her yogas of 2024 (S29 pp.16-49, S30 pp.2-57) in this chart — the rule and results are looked up in S23_Yogas"
    ws["A1"].font = Font(bold=True, color="6B1D2B")
    ws["A2"] = ("Formed: yes when the chart has the yoga; Planets: the planets that form it. Strength (S29 p.17): the "
                "planets' strength words (S23_Predict_Calc) — strong when all are strong, weak when all are weak, else "
                "mixed. Active now: the running Mahādaśā or Bhukti lord (S23_Dasha_Calc) is one of its planets. Mahā "
                "Bhāgya needs Gender and 'Born by day' on S23_Chart. The page also names the houses that form each yoga. "
                "Class of 10 Dec 2026: a malefic (the Sun, Mars, Saturn, Ketu) with one of its planets reduces the yoga "
                "(not one of its own planets, nor the Sun with Mercury) — see 'A malefic with it'; 'Remedies' gives "
                "her remedies (Pāpa Kartari from the table per house below, Rāhu — Goddess Durgā, a weak Moon). "
                "Class of 17 Dec 2026: Chandrādhi needs all three benefics, Sarasvatī forms in her two ways, the "
                "Viparīta Rāja entry and the Yoga Kāraka, Parivartana in Nīca Bhaṅga; 'Retrograde' — a retrograde "
                "planet (Retrograde column of S23_Chart) gives the results in instalments; her remedy for a Kemadruma "
                "that is not cancelled, and the use of Śakaṭa. Ruling of 19 Dec 2026: Vāsi does not form when the "
                "Moon, Rāhu or Ketu is in the 12th from the Sun.")
    ws["A2"].alignment = WRAP
    hdr = YOGA_ROW0 - 1
    _head(ws, hdr, ["Key", "Yoga", "Group", "Formed", "Planets", "Strength", "Active now", "Kemadruma cancelled by",
                    "A malefic with it", "Retrograde", "Remedies", "Her rule", "Results", "Source"])
    _head(ws, hdr, list(P), col0=YOGA_FLAG_COL0)
    _head(ws, hdr, [f"{p} (word)" for p in P], col0=YOGA_WORD_COL0)
    _head(ws, hdr, ["Condition", "Condition 2"], col0=YOGA_COND_COL)
    _head(ws, hdr, [f"with {p}" for p in P] + ["Rahu with"], col0=YOGA_WITHL_COL0)
    flag_hdr = f"${L(YOGA_FLAG_COL0)}${hdr}:${L(YOGA_FLAG_COL0 + 8)}${hdr}"
    dasha = lambda c: f"S23_Dasha_Calc!${c[0]}${c[1:]}"
    maha, bhukti, running = dasha(f"B{DASHA_CUR_ROW}"), dasha(f"B{DASHA_CUR_ROW + 1}"), dasha(DASHA_RUNNING_CELL)
    for i, key in enumerate(br.YOGA_KEYS):
        r = YOGA_ROW0 + i
        C1, C2 = f"${L(YOGA_COND_COL)}{r}", f"${L(YOGA_COND_COL + 1)}{r}"
        f, c1, c2 = flags(key, C1, C2)
        ws.cell(row=r, column=YOGA_COLS["key"], value=key)
        for name, col in (("name", "B"), ("group", "C"), ("definition", "D"), ("results", "E"), ("source", "F")):
            ws.cell(row=r, column=YOGA_COLS[name],
                    value=f'=IFERROR(INDEX(S23_Yogas!${col}$1:${col}$300,MATCH($A{r},S23_Yogas!$A$1:$A$300,0))&"","")')
        for j, c in ((0, c1), (1, c2)):
            ws.cell(row=r, column=YOGA_COND_COL + j, value=f"={c}" if c else None)
        fl = lambda p: f"${L(YOGA_FLAG_COL0 + P.index(p))}{r}"
        wl = lambda p: f"${L(YOGA_WITHL_COL0 + P.index(p))}{r}"
        pancha = key == "pancha_mahapurusha"                         # the five Mahāpuruṣa yogas are each their own
        for k, p in enumerate(P):
            ws.cell(row=r, column=YOGA_FLAG_COL0 + k, value=f"=IF({f[p]},1,0)" if p in f else 0)
            ok = AND(*(f"OR(NOT({A(m, p)}),{fl(m)}=1)" for m in br.STRENGTH_MALEFICS if m != p))
            reduced = f'IF(AND({W(p)}="strong",{wl(p)}<>""),"mixed",{W(p)})'
            ws.cell(row=r, column=YOGA_WORD_COL0 + k,
                    value=f'=IF({fl(p)}=0,"",{reduced})' if pancha else
                    f'=IF({fl(p)}=0,"",IF(AND({W(p)}="mixed",{ok},{wl(p)}=""),"strong",{reduced}))')
            ms = [m for m in br.YOGA_WITH_MALEFICS if m != p and not (p == "Mercury" and m == "Sun")]
            ws.cell(row=r, column=YOGA_WITHL_COL0 + k, value=f'=IF({fl(p)}=0,"",MID(' + "&".join(
                f'IF(AND({S(m)}={S(p)}{"" if pancha else f",{fl(m)}=0"}),", {br._nm(m)}","")' for m in ms) + ',3,99))')
        ws.cell(row=r, column=YOGA_RAHUL_COL, value=f'=IF({fl("Rahu")}=1,"",MID(' + "&".join(
            f'IF(AND({fl(p)}=1,{S(p)}={S("Rahu")}),", {br._nm(p)}","")' for p in P if p != "Rahu") + ',3,99))')
        flags_rng = f"${L(YOGA_FLAG_COL0)}{r}:${L(YOGA_FLAG_COL0 + 8)}{r}"
        words = f"${L(YOGA_WORD_COL0)}{r}:${L(YOGA_WORD_COL0 + 8)}{r}"
        n = f"SUM({flags_rng})"
        col = lambda name: f"${L(YOGA_COLS[name])}{r}"
        ws.cell(row=r, column=YOGA_COLS["formed"], value=f'=IF({n}>0,"yes","no")')
        ws.cell(row=r, column=YOGA_COLS["planets"],
                value="=MID(" + "&".join(f'IF({fl(p)}=1,", {p}","")' for p in P) + ",3,999)")
        ws.cell(row=r, column=YOGA_COLS["strength"],
                value=f'=IF({n}=0,"",IF(COUNTIF({words},"strong")={n},"strong",IF(COUNTIF({words},"weak")={n},"weak","mixed")))')
        hit = lambda lord: f"IFERROR(INDEX({flags_rng},MATCH({lord},{flag_hdr},0))=1,FALSE)"
        ws.cell(row=r, column=YOGA_COLS["active"],
                value=f'=IF(AND({n}>0,{running}),IF(OR({hit(maha)},{hit(bhukti)}),"yes",""),"")')
        ws.cell(row=r, column=YOGA_COLS["cancel"], value=f'=IF({C1},MID({C2},2,9999),"")' if key == "kemadruma" else "")
        ws.cell(row=r, column=YOGA_COLS["with_"], value="=MID(" + "&".join(
            f'IF({wl(p)}<>"",CHAR(10)&"{br._cap(br._nm(p))} is with "&{and_join(wl(p))}&".","")' for p in P) + ",2,9999)")
        retro = lambda p: f'S23_Chart!${L(RETRO_COL)}${PLANET_ROW0 + P.index(p)}="yes"'
        ws.cell(row=r, column=YOGA_COLS["retro"], value="=MID(" + "&".join(
            f'IF(AND({fl(p)}=1,{retro(p)}),CHAR(10)&"{br._cap(br._nm(p))} is retrograde: the results come in instalments, '
            f'not at one go.","")' for p in P if p not in br.NODES) + ",2,9999)")
        rahu_l = f"${L(YOGA_RAHUL_COL)}{r}"
        papa = "".join(f'IF(${L(6)}${YOGA_HOUSE_ROW0 + h}<>"",CHAR(10)&${L(6)}${YOGA_HOUSE_ROW0 + h},"")&'
                       for h in range(12)) if key == "papa_kartari" else ""
        kema = f'AND({fl("Moon")}=1,{col("cancel")}="")' if key == "kemadruma" else "FALSE"    # class of 17 Dec 2026
        own = f'IF({kema},CHAR(10)&"{br.YOGA_KEMADRUMA_REMEDY}","")&' if key == "kemadruma" else ""
        if key == "sakata":
            n_ = FRM("Jupiter", "Moon")
            use = f'IF({n_}=6,"{br.SAKATA_USE[6]}",IF({n_}=8,"{br.SAKATA_USE[8]}","{br.SAKATA_USE[12]}"))'
            own = (f'IF({fl("Moon")}=1,CHAR(10)&"The Moon is in the "&{_ord(n_)}&" from Jupiter: turn it to use in '
                   f'"&{use}&".","")&')
        ws.cell(row=r, column=YOGA_COLS["remedies"], value=(
            f'=MID({papa}{own}IF({rahu_l}<>"",CHAR(10)&"Rahu is with "&{and_join(rahu_l)}&": pray to {br.YOGA_DEITY["Rahu"]}.","")'
            f'&IF(AND({fl("Moon")}=1,${L(YOGA_WORD_COL0 + P.index("Moon"))}{r}="weak",NOT({kema})),CHAR(10)&"{br.YOGA_WEAK_MOON}",""),2,9999)'))
        for name in ("planets", "cancel", "with_", "retro", "remedies", "definition", "results"):
            ws[col(name)].alignment = WRAP
    # per planet: what the yoga tests read
    ws.cell(row=h0 - 2, column=1, value="Per graha (from S23_Chart, S23_Predict_Calc and S23_Classes_Calc)").font = Font(bold=True, color="6B1D2B")
    _head(ws, h0 - 1, ["Graha", "Sign #", "House", "Dignity", "Strength (S29)", "Lord of its sign", "Debilitated",
                       "Exalted", "Own or exalted", "Rules a Kendra", "Rules a Trikoṇa"] + [f"aspects {p}" for p in P])
    for k, p in enumerate(P):
        r, pr = h0 + k, PREDICT_ROW0 + k
        ws.cell(row=r, column=1, value=p)
        ws.cell(row=r, column=2, value=f"=S23_Chart!$D${PLANET_ROW0 + k}")
        ws.cell(row=r, column=3, value=f"=S23_Chart!$E${PLANET_ROW0 + k}")
        ws.cell(row=r, column=4, value=f"=S23_Predict_Calc!$F${pr}")
        ws.cell(row=r, column=5, value=f"=S23_Predict_Calc!${L(PREDICT_COLS['strength'])}${pr}")
        ws.cell(row=r, column=6, value=f"=INDEX(S23_Ref_Calc!$D$3:$D$14,$B{r}+1)")
        ws.cell(row=r, column=7, value=f"={_flag_is(f'$D{r}', 'debilitated')}")
        ws.cell(row=r, column=8, value=f"={_flag_is(f'$D{r}', 'exalted')}")
        ws.cell(row=r, column=9, value="=OR(" + ",".join(f'$D{r}="{x}"' for x in br.OWN_OR_EXALTED) + ")")
        ws.cell(row=r, column=10, value="=OR(" + ",".join(f"{LORD(h)}=$A{r}" for h in K) + ")")
        ws.cell(row=r, column=11, value="=OR(" + ",".join(f"{LORD(h)}=$A{r}" for h in T) + ")")
        for j, o in enumerate(P):
            ws.cell(row=r, column=YOGA_ASP_COL0 + j,
                    value="=OR(" + ",".join(f"MOD($B{r}+{a}-1,12)={S(o)}" for a in ref["SPECIAL_ASPECTS"][p]) + ")")
    # per house: its Pāpa Kartari remedy (class of 10 Dec 2026) — strengthen the planets in it, or its lord; in the
    # daśā or bhukti of a malefic on either side, pray to its deity
    ws.cell(row=YOGA_HOUSE_ROW0 - 2, column=1,
            value="Per house: Pāpa Kartari remedy (class of 10 Dec 2026)").font = Font(bold=True, color="6B1D2B")
    _head(ws, YOGA_HOUSE_ROW0 - 1, ["House", "Other planets in it", "Its lord", "Malefics on both sides", "Prayers",
                                    "Remedy line"])
    for h in range(1, 13):
        r = YOGA_HOUSE_ROW0 + h - 1
        before, after = (h + 10) % 12 + 1, h % 12 + 1
        ws.cell(row=r, column=1, value=h)
        ws.cell(row=r, column=2, value="=MID(" + "&".join(
            f'IF(AND({H(p)}={h},{LORD(h)}<>"{p}"),", {br._nm(p)}","")' for p in P) + ",3,999)")
        ws.cell(row=r, column=3, value=f"={LORD(h)}")
        side = lambda n: OR([f"{H(m)}={n}" for m in br.STRENGTH_MALEFICS])
        ws.cell(row=r, column=4, value=f"=AND({side(before)},{side(after)})")
        ws.cell(row=r, column=5, value='=""&' + "&".join(
            f'IF(OR({H(m)}={before},{H(m)}={after}),"; in the daśā or bhukti of {m}, pray to {br.YOGA_DEITY[m]}","")'
            for m in P if m in br.YOGA_DEITY))
        lord_nm = f'IF(OR($C{r}="Sun",$C{r}="Moon"),"the "&$C{r},$C{r})'
        ws.cell(row=r, column=6, value=(f'=IF($D{r},"On the {br.ordinal(h)}: strengthen "&IF($B{r}="","its lord, "&{lord_nm},'
                                        f'{and_join(f"$B{r}")}&" in it, or its lord, "&{lord_nm})&$E{r}&".","")'))
    ws.freeze_panes = f"B{YOGA_ROW0}"
    ws.column_dimensions["A"].width = 20
    for name, w in (("name", 24), ("group", 18), ("formed", 9), ("planets", 26), ("strength", 10), ("active", 10),
                    ("cancel", 40), ("with_", 30), ("retro", 30), ("remedies", 50), ("definition", 60), ("results", 60),
                    ("source", 12)):
        ws.column_dimensions[L(YOGA_COLS[name])].width = w


def and_join(x):
    """Excel: a ", " list as a sentence names it — the last ", " becomes " and " (bhava_rules._and)."""
    return f'IF(ISERROR(FIND(",",{x})),{x},SUBSTITUTE({x},", "," and ",LEN({x})-LEN(SUBSTITUTE({x},",",""))))'


def yogas_from_sheet(ws):
    """S23_Yoga_Calc read back as bhava_rules.yogas gives it, without the `how` lines (the page and Python name the
    houses): [{key, formed, planets, strength, active, cancel, with, remedies, retro}] in the order of
    bhava_rules.YOGA_KEYS."""
    c, out = YOGA_COLS, []
    for i in range(len(br.YOGA_KEYS)):
        r = YOGA_ROW0 + i
        txt = lambda name: "" if ws.cell(row=r, column=c[name]).value is None else str(ws.cell(row=r, column=c[name]).value)
        out.append({"key": txt("key"), "formed": txt("formed") == "yes",
                    "planets": txt("planets").split(", ") if txt("planets") else [], "strength": txt("strength") or None,
                    "active": txt("active") == "yes", "cancel": txt("cancel").split("\n") if txt("cancel") else [],
                    "with": txt("with_").split("\n") if txt("with_") else [],
                    "remedies": txt("remedies").split("\n") if txt("remedies") else [],
                    "retro": txt("retro").split("\n") if txt("retro") else []})
    return out


# ---- Varga_Calc (15 Dec 2026): Parāśara's sixteen divisional charts, the rules of varga.py -------------
def _varga_sign(n, x):
    """Excel expression for the sign (0 = Aries … 11 = Pisces) of longitude cell x in the D-n chart — varga.varga_sign:
    the sign s and degree d as varga.split, the part p as varga.part (a point on a division starts the next part)."""
    s = f"MOD(INT({x}/30),12)"
    d = f"({x}-30*INT({x}/30))"
    xd = f"({d}+{vg.EPS:.9f})"                # 0.000000001: plain digits, as Excel stores them
    p = f"MIN(INT({xd}*{n}/30),{n - 1})"
    odd = f"MOD({s},2)=0"                          # varga.is_odd: Aries, Gemini, Leo … are the even indexes
    quality = lambda m, f, u: f"CHOOSE(MOD({s},3)+1,{m},{f},{u})"
    if n == 1:
        return s
    if n == 2:
        return f"IF({odd},4-{p},3+{p})"
    if n == 30:
        def ladder(parts):
            (end, sign), rest = parts[0], parts[1:]
            return str(sign) if not rest else f"IF({xd}<{end},{sign},{ladder(rest)})"
        return f"IF({odd},{ladder(vg.TRIMSAMSA['odd'])},{ladder(vg.TRIMSAMSA['even'])})"
    start = {3: None, 4: None, 60: None, 12: s, 7: f"{s}+IF({odd},0,6)", 9: f"{s}+{quality(0, 8, 4)}",
             10: f"{s}+IF({odd},0,8)", 16: quality(0, 4, 8), 45: quality(0, 4, 8), 20: quality(0, 8, 4),
             24: f"IF({odd},4,3)", 27: f"CHOOSE(MOD({s},4)+1,0,3,6,9)", 40: f"IF({odd},0,6)"}[n]
    if n == 3:
        return f"MOD({s}+4*{p},12)"
    if n == 4:
        return f"MOD({s}+3*{p},12)"
    if n == 60:
        return f"MOD({s}+MOD({p},12),12)"
    return f"MOD({start}+{p},12)"


def _varga_sheet(ws):
    signs = "S23_Ref_Calc!$B$3:$B$14"
    r0, c0, h0, f0 = VARGA_ROW0, VARGA_COL0, VARGA_HOUSE_ROW0, VARGA_REF_ROW0
    chosen, house = c0 + 16, c0 + 17
    ws["A1"] = "Divisional charts — Parāśara's sixteen vargas of the Lagna and the nine grahas (from S23_Chart)"
    ws["A1"].font = Font(bold=True, size=13, color="6B1D2B")
    ws["A2"] = "Chart to list by house (D1 … D60)"
    ws[VARGA_CODE_CELL] = "D9"
    ws[VARGA_CODE_CELL].fill = INPUT_FILL
    ref = f"$A${f0}:$A${f0 + 15}"
    ws["C2"] = (f'=INDEX($B${f0}:$B${f0 + 15},MATCH({VARGA_CODE_CELL},{ref},0))&" — "'
                f'&INDEX($C${f0}:$C${f0 + 15},MATCH({VARGA_CODE_CELL},{ref},0))')
    ws["A3"] = (f'=IF(S23_Chart!{LAGNA_DEG_CELL.replace("C", "$C$")}="","The Lagna\'s degree is empty on S23_Chart (C3): '
                f'the Lagna below is taken at 0° of its sign, so its vargas may be wrong.","")')
    ws["A3"].font = Font(bold=True, color="B00020")
    _head(ws, r0 - 1, ["Graha", "Longitude (°)"] + [v["code"] for v in vg.VARGAS] + ["Chart in B2", "House in it"])
    lagna_lon = f"=S23_Chart!$D$3*30+S23_Chart!{LAGNA_DEG_CELL.replace('C', '$C$')}"
    for k, body in enumerate(vg.BODIES):
        r = r0 + k
        ws.cell(row=r, column=1, value=body)
        src = PLANET_ROW0 + k - 1
        ws.cell(row=r, column=2, value=lagna_lon if k == 0 else f"=S23_Chart!$D${src}*30+S23_Chart!$C${src}")
        ws.cell(row=r, column=2).number_format = "0.0000"
        for j, v in enumerate(vg.VARGAS):
            ws.cell(row=r, column=c0 + j, value=f"=INDEX({signs},{_varga_sign(v['n'], f'$B{r}')}+1)")
        ws.cell(row=r, column=chosen,
                value=f"=INDEX(${L(c0)}{r}:${L(c0 + 15)}{r},MATCH({VARGA_CODE_CELL},${L(c0)}${r0 - 1}:${L(c0 + 15)}${r0 - 1},0))")
        ws.cell(row=r, column=house,
                value=f"=MOD(MATCH(${L(chosen)}{r},{signs},0)-MATCH(${L(chosen)}${r0},{signs},0),12)+1")
    _head(ws, h0 - 1, ["House", "Sign", "Grahas (the chart in B2)"])
    for h in range(1, 13):
        r = h0 + h - 1
        ws.cell(row=r, column=1, value=h)
        ws.cell(row=r, column=2, value=f"=INDEX({signs},MOD(MATCH(${L(chosen)}${r0},{signs},0)+{h - 2},12)+1)")
        parts = "&".join(f'IF(${L(house)}${r0 + k}=$A{r},", "&$A${r0 + k},"")' for k in range(1, 10))
        ws.cell(row=r, column=3, value=f"=MID({parts},3,200)")
        ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=c0 + 15)
    _head(ws, f0 - 1, ["Varga", "Name", "How the sign is found"])
    for k, v in enumerate(vg.VARGAS):
        for j, val in enumerate((v["code"], v["name"], v["rule"]), 1):
            ws.cell(row=f0 + k, column=j, value=val)
        ws.cell(row=f0 + k, column=3).alignment = WRAP
        ws.merge_cells(start_row=f0 + k, start_column=3, end_row=f0 + k, end_column=c0 + 15)
        if len(v["rule"]) > 150:
            ws.row_dimensions[f0 + k].height = 30
    note = f0 + 17
    ws.cell(row=note, column=1, value=(
        "Each varga splits every 30° sign into N parts and maps the part a graha (or the Lagna) is in to a sign by the "
        "rule above (Brihat Parashara Hora Shastra ch. 6); a point exactly on a division starts the next part. A varga "
        "gives a sign, not a degree. Houses are whole signs counted from the varga's own Lagna. The page's Divisional "
        "Charts tab shows the same charts.")).alignment = WRAP
    ws.merge_cells(start_row=note, start_column=1, end_row=note, end_column=c0 + 15)
    ws.row_dimensions[note].height = 45
    dv = DataValidation(type="list", formula1=f"=${L(c0)}${r0 - 1}:${L(c0 + 15)}${r0 - 1}", allow_blank=False,
                        showErrorMessage=True, errorTitle="Pick a varga",
                        error="Choose one of D1 … D60 from the drop-down.")
    ws.add_data_validation(dv)
    dv.add(VARGA_CODE_CELL)
    ws.freeze_panes = ws.cell(row=r0, column=3)
    ws.column_dimensions["A"].width = 22
    ws.column_dimensions["B"].width = 14
    for j in range(16):
        ws.column_dimensions[L(c0 + j)].width = 11
    ws.column_dimensions[L(chosen)].width = 13
    ws.column_dimensions[L(house)].width = 10


# ---- Nakshatra_Calc --------------------------------------------------------------------------------
NAKR_TEXTS = [("about", "about", '""'), ("pada_text", "pada", "$D{r}"), ("planet", "planet", "$A{r}"), ("house_text", "house", "$B{r}")]


def _nakshatra_sheet(ws):
    """The Lagna and the nine grahas in their nakshatras (nakshatra_readings.py), one row each."""
    c, h0, last = NAKR_COLS, NAKR_HELP_COL0, NAKR_ROW0 + 9
    data = lambda col: f"S23_NakshatraReadings!${col}$2:${col}${NAKR_LAST}"
    ws["A1"] = "Planets in nakshatras — Navgraha Astrology (from S23_Chart; texts on S23_NakshatraThemes and S23_NakshatraReadings)"
    ws["A1"].font = Font(bold=True, size=13, color="6B1D2B")
    ws["A2"] = ("Possibilities to weigh with the whole chart, not predictions. Where only the theme is filled, that nakshatra's "
                "full reading has not been added yet.")
    parts = [f"{t}: {x}" for t in ("Nakshatra", "Pada", "Planet", "House") for x in ("may show", "take care", "check")]
    _head(ws, NAKR_ROW0 - 1, ["Point", "House", "Nakshatra", "Pada", "Star lord", "Navamsha", "Navamsha lord", "Vargottama",
                              "Theme"] + parts + ["Lords to weigh"])
    _head(ws, NAKR_ROW0 - 1, ["Nakshatra row", "Pada row", "Planet row", "House row", "Sign lord"], col0=h0)
    nak = [L(NAK_COL0 + j) for j in range(5)]                        # S23_Chart: nakshatra, pada, star lord, sub lord, D9
    for k, body in enumerate(vg.BODIES):
        r, src = NAKR_ROW0 + k, 3 if k == 0 else PLANET_ROW0 + k - 1
        put = lambda col, v: ws.cell(row=r, column=col, value=v)
        put(1, body)
        put(2, 1 if k == 0 else f"=S23_Chart!$E${src}")
        put(3, f"=S23_Chart!${nak[0]}${src}")
        put(4, f"=S23_Chart!${nak[1]}${src}")
        put(5, f"=S23_Chart!${nak[2]}${src}")
        put(6, f"=S23_Chart!${nak[4]}${src}")
        put(7, f"=INDEX(S23_Ref_Calc!$D$3:$D$14,MATCH($F{r},S23_Ref_Calc!$B$3:$B$14,0))")
        sign_lord = f"${L(h0 + 4)}{r}"
        put(h0 + 4, f"=INDEX(S23_Ref_Calc!$D$3:$D$14,S23_Chart!$D${src}+1)")
        put(8, f'=IF(INDEX(S23_Ref_Calc!$B$3:$B$14,S23_Chart!$D${src}+1)=$F{r},"yes","")')
        put(9, f'=IFERROR(INDEX(S23_NakshatraThemes!$C$2:$C$100,MATCH($C{r},S23_NakshatraThemes!$B$2:$B$100,0))&"","")')
        for i, (col, kind, of) in enumerate(NAKR_TEXTS):
            put(h0 + i, f'=IFERROR(MATCH(1,INDEX(({data("A")}=$C{r})*({data("B")}="{kind}")*({data("C")}&""={of.format(r=r)}&""),0),0),0)')
            at = f"${L(h0 + i)}{r}"
            for j, src_col in enumerate("DEF"):
                put(c[col] + j, f'=IF({at}=0,"",INDEX({data(src_col)},{at})&"")')
        one = lambda role, lord: (f'"{role} lord "&{lord}&IF({lord}=$A{r},": itself",": "&'
                                  + _ord(f"INDEX($B${NAKR_ROW0}:$B${last},MATCH({lord},$A${NAKR_ROW0}:$A${last},0))") + '&" house")')
        put(c["lords"], "=" + '&" · "&'.join([one("Sign", sign_lord), one("Star", f"$E{r}"), one("Navamsha", f"$G{r}")]))
        for col in range(1, c["lords"] + 1):
            ws.cell(row=r, column=col).alignment = WRAP
    for col in range(1, c["lords"] + 1):
        ws.column_dimensions[L(col)].width = 11 if col < 9 else 34
    ws.column_dimensions["C"].width = ws.column_dimensions["F"].width = 17
    for col in range(h0, h0 + 5):
        ws.column_dimensions[L(col)].hidden = True
    ws.freeze_panes = ws.cell(row=NAKR_ROW0, column=2)


def nakshatra_from_sheet(ws):
    """S23_Nakshatra_Calc read back as nakshatra_readings.placement_readings() gives it (tests)."""
    out = []
    for k in range(10):
        v = lambda col: ws.cell(row=NAKR_ROW0 + k, column=col).value
        row = {name: v(col) for name, col in NAKR_COLS.items() if name not in dict((t[0], 0) for t in NAKR_TEXTS)}
        row["vargottama"], row["theme"] = row["vargottama"] == "yes", row["theme"] or ""
        for name, _, _ in NAKR_TEXTS:
            row[name] = [v(NAKR_COLS[name] + j) or "" for j in range(3)]
        out.append(row)
    return out


# ---- Sign_Calc -------------------------------------------------------------------------------------
def _sign_sheet(ws, rules):
    """The Lagna and the nine grahas in their signs (sign_readings.py), one row each."""
    c, last = SIGNR_COLS, SIGNR_ROW0 + 9
    row_col, lord_col = L(SIGNR_HELP_COL0), L(SIGNR_HELP_COL0 + 1)
    rng = lambda sheet, col: f"S23_{sheet}!${col}$2:${col}${SIGNR_LAST}"
    ws["A1"] = "Planets in signs — Navgraha Astrology (from S23_Chart; texts on S23_SignReadings and S23_LagnaRoles)"
    ws["A1"].font = Font(bold=True, size=13, color="6B1D2B")
    ws["A2"] = ("Possibilities to weigh with the whole chart, not predictions. Rahu and Ketu have no role in the course's table: "
                "weigh their sign lord. For the Lagna, Best use is the sign's lesson.")
    _head(ws, SIGNR_ROW0 - 1, ["Point", "House", "Sign", "For this Lagna", "Rules", "Theme", "Strengths (may show)",
                               "Take care", "Best use", "Sign lord to weigh"])
    _head(ws, SIGNR_ROW0 - 1, ["Text row", "Sign lord"], col0=SIGNR_HELP_COL0)
    lords = [r["lord"] for r in rules["reference"]["RASHI"]]
    for k, body in enumerate(vg.BODIES):
        r, src = SIGNR_ROW0 + k, 3 if k == 0 else PLANET_ROW0 + k - 1
        put = lambda col, v: ws.cell(row=r, column=col, value=v)
        put(c["point"], body)
        put(c["house"], 1 if k == 0 else f"=S23_Chart!$E${src}")
        put(c["sign"], f"=S23_Chart!$B${src}")
        owns = [f"MOD({i}-S23_Chart!$D$3,12)+1" for i, x in enumerate(lords) if x == body]
        if owns:
            put(c["role"], f'=IFERROR(INDEX({rng("LagnaRoles", "C")},MATCH(1,INDEX(({rng("LagnaRoles", "A")}=S23_Chart!$B$3)'
                           f'*({rng("LagnaRoles", "B")}=$A{r}),0),0))&"","")')
            both = [_ord(f"({f}({','.join(owns)}))") for f in ("MIN", "MAX")]
            words = f'"rules the "&{both[0]}&" and "&{both[1]}&" houses"' if len(owns) == 2 else f'"rules the "&{both[0]}&" house"'
            put(c["rules"], f'=IF($D{r}="","",{words})')
        put(SIGNR_HELP_COL0, f'=IFERROR(MATCH(1,INDEX(({rng("SignReadings", "A")}=$A{r})*({rng("SignReadings", "B")}=$C{r}),0),0),0)')
        for name, col in zip(("theme", "strengths", "take_care", "best_use"), "CDEF"):
            put(c[name], f'=IF(${row_col}{r}=0,"",INDEX({rng("SignReadings", col)},${row_col}{r})&"")')
        put(SIGNR_HELP_COL0 + 1, f"=INDEX(S23_Ref_Calc!$D$3:$D$14,S23_Chart!$D${src}+1)")
        lord = f"${lord_col}{r}"
        put(c["lord"], f'={lord}&IF({lord}=$A{r},": itself",": "&'
                       + _ord(f"INDEX($B${SIGNR_ROW0}:$B${last},MATCH({lord},$A${SIGNR_ROW0}:$A${last},0))") + '&" house")')
        for col in range(1, c["lord"] + 1):
            ws.cell(row=r, column=col).alignment = WRAP
    for name, col in c.items():
        ws.column_dimensions[L(col)].width = {"point": 11, "house": 8, "sign": 13, "role": 14, "rules": 22, "lord": 22}.get(name, 36)
    for col in (row_col, lord_col):
        ws.column_dimensions[col].hidden = True
    ws.freeze_panes = ws.cell(row=SIGNR_ROW0, column=2)


def signs_from_sheet(ws):
    """S23_Sign_Calc read back as sign_readings.sign_readings() gives it (tests)."""
    return [{name: ws.cell(row=SIGNR_ROW0 + k, column=col).value or "" for name, col in SIGNR_COLS.items()} for k in range(10)]


# ---- StdYoga_Calc ----------------------------------------------------------------------------------
def _std_yoga_sheet(ws, rules):
    """readable_rules.dhana and .parivartana in formulas: one row for each pair of the seven sign lords."""
    ref, c = rules["reference"], STDY_COLS
    lords = [p for p in br.PLANET_ORDER if any(r["lord"] == p for r in ref["RASHI"])]
    pairs = [(a, b) for i, a in enumerate(lords) for b in lords[i + 1:]]
    last = STDY_ROW0 + len(pairs) - 1
    row = lambda p: PLANET_ROW0 + br.PLANET_ORDER.index(p)
    sign, house = (lambda p: f"S23_Chart!$D${row(p)}"), (lambda p: f"S23_Chart!$E${row(p)}")
    lord_of_sign = lambda s: f"INDEX(S23_Ref_Calc!$D$3:$D$14,{s}+1)"
    lord = lambda h: lord_of_sign(f"MOD(S23_Chart!$D$3+{h - 1},12)")
    aspects = lambda p, q: "OR(" + ",".join(f"MOD({sign(p)}+{n - 1},12)={sign(q)}" for n in ref["SPECIAL_ASPECTS"][p]) + ")"
    is_in = lambda houses: "OR(" + ",".join(f"{{0}}={h}" for h in houses) + ")"
    ws["A1"] = "Dhana Yoga and the kinds of Parivartana (from S23_Chart)"
    ws["A1"].font = Font(bold=True, size=13, color="6B1D2B")
    ws["A2"] = ("Standard rules, not from her classes: her own yogas are on S23_Yoga_Calc, and her readings for lords in each other's "
                "houses on S23_BhavaLordIn. They show what is formed, not how strong it is. Possibilities to weigh, not predictions.")
    ws["A4"], ws["A5"] = "Dhana Yoga", "Parivartana"
    ws["A6"] = ("Dhana: the lord of the 2nd or the 11th is joined with another of the lords of the 1st, 2nd, 5th, 9th and 11th — together in one "
                "house, aspecting each other, or in each other's signs. Parivartana: two planets sit in each other's signs — Dainya when a "
                "6th, 8th or 12th house is involved, Khala when the 3rd is, and Mahā otherwise.")
    _head(ws, STDY_ROW0 - 1, ["Planet", "Rules (of 1, 2, 5, 9, 11)", "With", "Rules (of 1, 2, 5, 9, 11)", "In one house", "Aspect each other",
                              "In each other's signs", "Dhana Yoga", "How", "Exchange: house", "and house", "Kind of Parivartana"])
    for k, (a, b) in enumerate(pairs):
        r = STDY_ROW0 + k
        at = lambda name: f"${L(c[name])}{r}"
        put = lambda name, v: ws.cell(row=r, column=c[name], value=v)
        yes = lambda test: f'=IF({test},"yes","")'
        holds = lambda p: "=MID(" + "&".join(f'IF({lord(h)}="{p}",", {h}","")' for h in rd.DHANA_HOUSES) + ",3,99)"
        put("a", a)
        put("a_rules", holds(a))
        put("b", b)
        put("b_rules", holds(b))
        put("conjunction", yes(f"{sign(a)}={sign(b)}"))
        put("aspect", yes(f"AND({aspects(a, b)},{aspects(b, a)})"))
        put("exchange", yes(f'AND({lord_of_sign(sign(a))}="{b}",{lord_of_sign(sign(b))}="{a}")'))
        put("how", f'=IF({at("dhana")}="","",MID(IF({at("conjunction")}="yes",", conjunction","")&IF({at("aspect")}="yes",", mutual aspect","")'
                   f'&IF({at("exchange")}="yes",", exchange",""),3,99))')
        money = ",".join(f'{lord(h)}="{p}"' for h in (2, 11) for p in (a, b))
        put("dhana", yes(f'AND({at("a_rules")}<>"",{at("b_rules")}<>"",OR({money}),'
                         f'OR({at("conjunction")}="yes",{at("aspect")}="yes",{at("exchange")}="yes"))'))
        for name, f in (("low", "MIN"), ("high", "MAX")):
            put(name, f'=IF({at("exchange")}="","",{f}({house(a)},{house(b)}))')
        either = lambda houses: "OR(" + ",".join(is_in(houses).format(at(n)) for n in ("low", "high")) + ")"
        put("kind", f'=IF({at("exchange")}="","",IF({either((6, 8, 12))},"Dainya",IF({either((3,))},"Khala","Mahā")))')
    rows = range(STDY_ROW0, last + 1)
    line = lambda parts: f'=IF(({parts})="","Not formed",MID({parts},3,999))'
    cell = lambda name, r: f"${L(c[name])}${r}"
    ws[STDY_DHANA_CELL] = line("&".join(
        f'IF({cell("dhana", r)}="","","; "&{cell("a", r)}&" and "&{cell("b", r)}&" ("&{cell("how", r)}&")")' for r in rows))
    first = lambda r, x, y: f'IF({house(pairs[r - STDY_ROW0][1])}={cell("low", r)},{cell(x, r)},{cell(y, r)})'   # the lower house's lord first
    ws[STDY_PARI_CELL] = line("&".join(
        f'IF({cell("exchange", r)}="","","; "&{first(r, "a", "b")}&" and "&{first(r, "b", "a")}&": houses "&{cell("low", r)}&" and "'
        f'&{cell("high", r)}&" ("&{cell("kind", r)}&")")' for r in rows))
    for name in ("A2", "A6"):
        ws[name].alignment = WRAP
        ws.merge_cells(start_row=ws[name].row, start_column=1, end_row=ws[name].row, end_column=c["kind"])
    ws.row_dimensions[2].height, ws.row_dimensions[6].height = 32, 48
    for name in (STDY_DHANA_CELL, STDY_PARI_CELL):
        ws[name].alignment, ws[name].font = WRAP, Font(bold=True)
        ws.cell(row=ws[name].row, column=1).alignment = WRAP
        ws.merge_cells(start_row=ws[name].row, start_column=2, end_row=ws[name].row, end_column=c["kind"])
        ws.row_dimensions[ws[name].row].height = 32
    for name, col in c.items():
        ws.column_dimensions[L(col)].width = {"a": 14, "a_rules": 14, "b": 12, "b_rules": 14, "how": 28, "kind": 16}.get(name, 12)
    ws.freeze_panes = ws.cell(row=STDY_ROW0, column=2)


def std_yogas_from_sheet(ws):
    """S23_StdYoga_Calc read back as readable_rules.dhana and .parivartana give them (tests)."""
    out = {"dhana": [], "parivartana": []}
    for r in range(STDY_ROW0, STDY_ROW0 + 21):
        v = {name: ws.cell(row=r, column=col).value or "" for name, col in STDY_COLS.items()}
        houses = lambda x: [int(h) for h in str(x).split(", ")]
        if v["dhana"]:
            out["dhana"].append({"a": v["a"], "b": v["b"], "a_rules": houses(v["a_rules"]), "b_rules": houses(v["b_rules"]),
                                 "how": v["how"].split(", ")})
        if v["exchange"]:
            out["parivartana"].append({"pair": (v["a"], v["b"]), "houses": [int(v["low"]), int(v["high"])], "kind": v["kind"]})
    line = ws[STDY_PARI_CELL].value                                  # it names the lord of the lower house first
    for x in out["parivartana"]:
        a, b = x.pop("pair")
        x["a"], x["b"] = (a, b) if f"{a} and {b}:" in line else (b, a)
    out["parivartana"].sort(key=lambda x: x["houses"])
    return out


# ---- assembly --------------------------------------------------------------------------------------
def build_calc_sheets(wb, rules):
    """(Re)create the calculator sheets at the end of `wb`; the data sheets and everything else stay as they are."""
    for name in CALC_SHEETS:
        if name in wb.sheetnames:
            del wb[name]
    sheets = {n: wb.create_sheet(PREFIX + n) for n in CALC_NAMES}
    _chart_sheet(sheets["Chart"], rules)
    _classes_sheet(sheets["Classes_Calc"], rules)
    _roles_sheet(sheets["Roles_Calc"])
    _dasha_sheet(sheets["Dasha_Calc"])
    _dasha_tree_sheet(sheets["DashaTree_Calc"])
    _predict_sheet(sheets["Predict_Calc"], rules)
    _life_area_sheet(sheets["LifeArea_Calc"], rules)
    _bhava_sheet(sheets["Bhava_Calc"], rules)
    _yoga_sheet(sheets["Yoga_Calc"], rules)
    _varga_sheet(sheets["Varga_Calc"])
    _nakshatra_sheet(sheets["Nakshatra_Calc"])
    _sign_sheet(sheets["Sign_Calc"], rules)
    _std_yoga_sheet(sheets["StdYoga_Calc"], rules)
    _ref_sheet(sheets["Ref_Calc"], rules)
    for ws in sheets.values():
        ws.sheet_properties.tabColor = "2E7D78"
    return wb


def build_workbook(path, rules=None):
    """Write a standalone workbook: S23_ README, calculator and data sheets (formulas only, no cached values)."""
    rules = rules or _rules()
    wb = Workbook()
    del wb[wb.sheetnames[0]]
    b23.write_readme_sheet(wb)
    build_calc_sheets(wb, rules)
    b23.write_data_sheets(wb, rules)
    wb.active = wb.sheetnames.index(PREFIX + "Chart")
    wb.save(path)


def backup_master(master, tag):
    """Copy the workbook to backups/<name>.<tag>-YYYY-MM-DD_HHMMSS.xlsx next to it — a new file every run,
    so a second run on the same day (e.g. with --reset-data) never overwrites the earlier backup."""
    master = pathlib.Path(master)
    folder = master.parent / "backups"
    folder.mkdir(exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y-%m-%d_%H%M%S")
    backup, n = folder / f"{master.stem}.{tag}-{stamp}{master.suffix}", 1
    while backup.exists():
        n += 1
        backup = folder / f"{master.stem}.{tag}-{stamp}-{n}{master.suffix}"
    shutil.copy2(master, backup)
    return backup


PREVIOUS_JSON = ROOT / "session23_rules.previous.json"


def shipped_versions():
    """The data each earlier release shipped: Session 23, then Sessions 23-27 (apply_teacher_slides.apply), then
    Sessions 28-29 (apply_s28_29), then the classes of 22 Oct 2026 (apply_s24_class) and 29 Oct 2026
    (apply_s25_class), then the classes of 4 and 12 Nov 2026 as first shipped, with class 27 not yet dated, and
    as dated (apply_s26_class, apply_s27_class), then the class of 19 Nov 2026 as first shipped, with the tip
    since withdrawn, and without it (apply_s28_class), then the class of 28 Nov 2026 (apply_s29_class) — the data
    until her yogas of 2024 — then her yogas of 2024 as shipped on 7 Dec 2026, before the combined Pañca
    Mahāpuruṣa entry, and with it, as shipped on 10 Dec 2026 before that day's class (apply_2024_yogas), then
    with that day's class (apply_s30_class), then the class of 17 Dec 2026 (apply_s31_class), then the ruling of
    19 Dec 2026 on Vāsi Yoga (apply_ruling_19_dec), then her Session 21 tip (apply_s21_tip), then her earlier sessions'
    tips (apply_early_tips, audit of 24 Dec 2026), then the planets in nakshatras (apply_navgraha) — the data until the
    planets in signs (both 26 Dec 2026)."""
    import apply_teacher_slides as a
    first = json.loads(PREVIOUS_JSON.read_text(encoding="utf-8"))
    s23_27 = a.apply(first)
    s28_29 = a.apply_s28_29(s23_27)
    s24 = a.apply_s24_class(s28_29)
    s25 = a.apply_s25_class(s24)
    s26 = a.apply_s26_class(s25)
    s27 = a.apply_s27_class(s26)
    s28 = a.apply_s28_class(s27)
    s29 = a.apply_s29_class(s28)
    return [first, s23_27, s28_29, s24, s25, a.apply_s27_class(s26, source="Class 27, Nov 2026"), s27,
            a.apply_s28_class(s27, withdrawn=True), s28, s29, a.apply_2024_yogas(s29, first_shipped=True),
            a.apply_2024_yogas(s29), a.apply_s30_class(a.apply_2024_yogas(s29)),
            a.apply_s31_class(a.apply_s30_class(a.apply_2024_yogas(s29))),
            a.apply_ruling_19_dec(a.apply_s31_class(a.apply_s30_class(a.apply_2024_yogas(s29)))),
            a.apply_s21_tip(a.apply_ruling_19_dec(a.apply_s31_class(a.apply_s30_class(a.apply_2024_yogas(s29))))),
            a.apply_early_tips(a.apply_s21_tip(a.apply_ruling_19_dec(a.apply_s31_class(a.apply_s30_class(a.apply_2024_yogas(s29)))))),
            a.apply_navgraha(a.apply_early_tips(a.apply_s21_tip(a.apply_ruling_19_dec(a.apply_s31_class(a.apply_s30_class(a.apply_2024_yogas(s29)))))))]


def _from_before_new_columns(name, row, missing):
    """A row of the user's own from before a column existed, read as the code read it then: a Mars remedy row was for
    Mars in the 2nd, 7th, 8th and 12th (until the class of 29 Oct 2026 put that rule in the Houses column)."""
    if name == PREFIX + "Remedies" and 3 in missing and _norm_cell(row[0]) == "Mars" and row[3] in (None, ""):
        row = list(row)
        row[3] = "2, 7, 8, 12"
    return row


def _norm_cell(v):
    if isinstance(v, str):
        v = v.strip()
        return int(v) if v.isdigit() else v
    if isinstance(v, float) and v.is_integer():
        return int(v)
    return "" if v is None else v


def _keyed(sheet, rows):
    """[(key, row)] — the key identifies a row across releases (n-th occurrence for sheets without a natural key)."""
    seen, out = {}, []
    pl = b23.PLANETS
    for row in rows:
        r = [_norm_cell(v) for v in row]
        short = sheet[len(PREFIX):]
        if short == "Classes":
            k = r[1]
        elif short in ("Badhaka", "DignityEffect", "Digbala", "DashaRoleText"):
            k = r[0]
        elif short in ("GrahaInBhava", "GrahaRashi"):
            k = (r[0], r[1])
        elif short == "GrahaPair":
            k = tuple(sorted((r[0], r[1]), key=lambda x: pl.index(x) if x in pl else 99))
        elif short == "BhavaLordIn":
            k = (r[0], r[1], r[5], str(r[6]).lower())
        elif short == "AspectMeaning":
            k = (r[0], r[1], r[2])
        elif short == "LifeAreas":
            k = r[0]
        elif short == "Conditions":
            k = (r[0], r[1], r[2])
        elif short == "ChartReadings":
            k = (r[0], r[1], r[2], r[3], r[4])
        elif short == "NakshatraThemes":
            k = r[1]
        elif short in ("SignReadings", "LagnaRoles"):
            k = (r[0], r[1])
        elif short == "NakshatraReadings":
            k = (r[0], r[1], r[2])
        elif short == "Yogas" and r[0] != br.YOGA_ABOUT_KEY:
            k = r[0]
        else:                                                    # ClassRules, BhavaNature, Remedies, DegreeStages
            # Remedies: (Topic, Text) — a release may add rows to a topic the user has added rows to as well, and a
            # remedy has no other natural key; an edited text then reads as the user's own row (kept)
            base = {"ClassRules": (0, 1), "BhavaNature": (0, 1, 2), "Remedies": (0, 1), "DegreeStages": (2, 3),
                    "Yogas": (0,)}[short]
            base = tuple(r[i] for i in base)                     # DegreeStages: (Stage, Applies); Yogas: the about rows
            n = seen.get(base, 0)
            seen[base] = n + 1
            k = base + (n,)
        out.append((k, r))
    return out


def _sheet_rows(ws, width):
    return [list(r)[:width] + [None] * max(0, width - len(r)) for r in ws.iter_rows(min_row=2, values_only=True)
            if any(v not in (None, "") for v in r)]


def _shipped_rows(previous):
    prev = dict(previous)
    for k in ("bhava_nature", "aspect_meaning", "life_areas", "conditions", "remedies", "chart_readings", "degree_stages",
              "yoga_about", "yogas"):
        prev.setdefault(k, [])
    prev["bhava_lord_in"] = [dict({"condition": "", "exchange": False}, **r) for r in prev["bhava_lord_in"]]
    return b23.rules_to_rows(prev)


def _installed_release(wb, shipped_rows):
    """The release this workbook was installed from (an index into `shipped_rows`), so that a row of a later release
    the workbook lacks is added — it was never installed — and not counted as deleted. A release counts as installed
    when all its sheets are there and the workbook holds, as shipped, a row that release brought or changed (two
    releases can have the same sheets: Sessions 28-29 and the class of 22 Oct 2026)."""
    user = {name: dict(_keyed(name, _sheet_rows(wb[name], len(header))))
            for name, header in b23.SHEETS.items() if name in wb.sheetnames}
    for i in range(len(shipped_rows) - 1, 0, -1):
        rows = shipped_rows[i]
        if not all(n in wb.sheetnames for n, r in rows.items() if r):
            continue
        before = shipped_rows[i - 1]
        for name, r in rows.items():
            if name not in user:
                continue
            old = dict(_keyed(name, before.get(name, [])))
            if any(old.get(k) != row and user[name].get(k) == row for k, row in _keyed(name, r)):
                return i
    return 0


def upgrade_data_sheets(wb, rules, previous):
    """Bring the S23_ data sheets of `wb` up to `rules`, keeping what the user changed.

    `previous` is the rules shipped before, or a list of every earlier release's rules. A row still equal to a row
    some release shipped is replaced; a row the user edited is kept and listed; a shipped row the user deleted stays
    deleted; a row new in this release is added; a row the user added stays, after the row it followed. Missing
    sheets are written whole."""
    versions = previous if isinstance(previous, list) else [previous]
    new_rows, shipped_rows = b23.rules_to_rows(rules), [_shipped_rows(v) for v in versions]
    level = _installed_release(wb, shipped_rows)
    report = {"updated": 0, "added": 0, "kept": [], "deleted": [], "new_sheets": []}
    for name, header in b23.SHEETS.items():
        if name not in wb.sheetnames:
            report["new_sheets"].append(name)
            continue
        user = _keyed(name, _sheet_rows(wb[name], len(header)))
        raw = {k: row for (k, _), row in zip(user, _sheet_rows(wb[name], len(header)))}
        # columns the user's sheet did not have yet (e.g. ClassRules' When): an edited row takes them from the release
        have = [c.value for c in wb[name][1]]
        missing = [i for i, h in enumerate(header) if h not in have]
        user_norm = dict((k, r) for k, r in reversed(user))
        shipped = [dict(_keyed(name, rows[name])) for rows in shipped_rows]
        as_shipped = lambda k, u: any(x.get(k) == u for x in shipped)
        installed = shipped[level]
        fresh = _keyed(name, new_rows[name])
        fresh_keys = {k for k, _ in fresh}
        out = []                                                   # [(key, values)]
        for (k, new), values in zip(fresh, new_rows[name]):
            if k in user_norm:
                u = user_norm[k]
                if u == new:
                    out.append((k, values))
                elif as_shipped(k, u):
                    out.append((k, values))
                    report["updated"] += 1
                else:
                    out.append((k, [values[i] if i in missing else v for i, v in enumerate(raw[k])]))
                    report["kept"].append((name, k))
            elif k in installed:
                report["deleted"].append((name, k))
            else:
                out.append((k, values))
                report["added"] += 1
        before = None
        for k, u in user:
            if k not in fresh_keys and not as_shipped(k, u):      # added (or edited and since dropped) by the user
                at = next((i + 1 for i, (kk, _) in enumerate(out) if kk == before), None)
                if at is None and before is not None and isinstance(k, tuple):
                    # the row it followed is gone: keep it after the last row of its own group (e.g. its class)
                    at = next((i + 1 for i in range(len(out) - 1, -1, -1)
                               if isinstance(out[i][0], tuple) and out[i][0][0] == k[0]), None)
                if at is None:
                    at = len(out) if before is not None else 0
                out.insert(at, (k, _from_before_new_columns(name, raw[k], missing)))
                if (name, k) not in report["kept"]:
                    report["kept"].append((name, k))
            before = k
        index = wb.sheetnames.index(name)
        del wb[name]
        b23.write_data_sheets(wb, {}, only={name: [v for _, v in out]}, index=index)
    if report["new_sheets"]:
        b23.write_data_sheets(wb, rules, only={n: new_rows[n] for n in report["new_sheets"]})
    return report


def _chart_inputs(wb, rules):
    """The chart typed on S23_Chart (its yellow input cells), to put back after the calculator sheets are rebuilt
    (request of 19 Dec 2026): ([(cell, value)] the sheet accepts, ["cell (value)"] it does not). The signs and degrees
    of the Lagna and the grahas and the birth date-time are kept when they hold a value the sheet accepts; the
    retrograde column, gender, born by day and "Now" also when empty (empty is a choice). No S23_Chart: nothing."""
    import numbers
    name = PREFIX + "Chart"
    if name not in wb.sheetnames:
        return [], []
    ws = wb[name]
    names = {r["sanskrit"] for r in rules["reference"]["RASHI"]}
    sign = lambda v: v in names
    degree = lambda v: isinstance(v, numbers.Real) and not isinstance(v, bool) and 0 <= v < 30
    when = lambda v: isinstance(v, (datetime.datetime, datetime.date))
    cells = [(LAGNA_CELL, sign, False), (LAGNA_DEG_CELL, degree, False)]
    for k in range(9):
        r = PLANET_ROW0 + k
        cells += [(f"B{r}", sign, False), (f"C{r}", degree, False), (f"{L(RETRO_COL)}{r}", lambda v: v == "yes", True)]
    cells += [(BIRTH_CELL, when, False), (NOW_CELL, lambda v: when(v) or (isinstance(v, str) and v.startswith("=")), True),
              (GENDER_CELL, lambda v: v in ("Male", "Female"), True), (DAY_CELL, lambda v: v in ("yes", "no"), True)]
    keep, skipped = [], []
    for cell, ok, blank_ok in cells:
        v = ws[cell].value
        if v in (None, ""):
            if blank_ok:
                keep.append((cell, None))
        elif ok(v):
            keep.append((cell, v))
        else:
            skipped.append(f"{cell} ({v!r})")
    return keep, skipped


def install_in_master(master, rules=None, reset_data=False, previous=None):
    """Add or upgrade the S23_ sheets in the master workbook; returns a dict describing what was done.

    A backup copy is made first. A workbook without S23_ data sheets (or with reset_data) gets them written from the
    rules; one that has them is upgraded row by row (upgrade_data_sheets), so the user's edits stay. The calculator
    sheets are always rebuilt, and the chart typed on S23_Chart is put back (`chart`: how many input cells were kept,
    and those skipped because the sheet does not accept their value). Other sheets, merged cells, validations and
    formats are untouched."""
    master = pathlib.Path(master)
    rules = rules or _rules()
    backup = backup_master(master, "before-session23")
    wb = load_workbook(master)
    had_data = any(n in wb.sheetnames for n in b23.SHEETS)
    wrote_data = reset_data or not had_data
    upgrade = None
    b23.write_readme_sheet(wb)
    if wrote_data:
        b23.write_data_sheets(wb, rules)
    else:
        upgrade = upgrade_data_sheets(wb, rules, previous or shipped_versions())
    keep, skipped = _chart_inputs(wb, rules)
    build_calc_sheets(wb, rules)
    chart = wb[PREFIX + "Chart"]
    for cell, value in keep:                                            # the user's chart, as typed
        chart[cell] = value
    wb.save(master)
    return {"backup": backup, "wrote_data": wrote_data, "upgrade": upgrade, "chart": {"kept": len(keep), "skipped": skipped},
            "sheets": [n for n in wb.sheetnames if n.startswith(PREFIX)]}


def set_inputs(wb, chart, now):
    """Fill the S23_Chart sheet from a test/chart dict: {lagna, lagna_deg, signs, degs, birth}; signs are 0-based."""
    names = [r["sanskrit"] for r in _rules()["reference"]["RASHI"]]
    ws = wb[PREFIX + "Chart"]
    ws[LAGNA_CELL] = names[chart["lagna"]]
    ws[LAGNA_DEG_CELL] = chart.get("lagna_deg")
    for k, p in enumerate(br.PLANET_ORDER):
        ws.cell(row=PLANET_ROW0 + k, column=2, value=names[chart["signs"][p]])
        ws.cell(row=PLANET_ROW0 + k, column=3, value=chart["degs"][p])
    for k, p in enumerate(br.PLANET_ORDER):
        ws.cell(row=PLANET_ROW0 + k, column=RETRO_COL, value="yes" if (chart.get("retro") or {}).get(p) else None)
    ws[GENDER_CELL] = chart.get("gender") or None
    ws[DAY_CELL] = {True: "yes", False: "no"}.get(chart.get("day_birth"))
    ws[BIRTH_CELL] = chart["birth"]
    ws[NOW_CELL] = now


def store_cached_values(path):
    """Round-trip through LibreOffice so every formula's result is saved with it (previews show numbers).
    Used for the standalone export only — the master workbook is never round-tripped through LibreOffice."""
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        print("note: LibreOffice not found — saved without cached values (Excel recalculates on open).", file=sys.stderr)
        return False
    path = pathlib.Path(path)
    with tempfile.TemporaryDirectory() as tmp:
        profile = pathlib.Path(tmp) / "profile"
        out = pathlib.Path(tmp) / "out"
        out.mkdir()
        subprocess.run([soffice, f"-env:UserInstallation={profile.as_uri()}", "--headless", "--convert-to", "xlsx",
                        "--outdir", str(out), str(path)], check=True, capture_output=True, timeout=300)
        shutil.copyfile(out / path.name, path)
    return True


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    for stream in (sys.stdout, sys.stderr):      # never crash on a character the console's code page lacks
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass
    if "-h" in argv or "--help" in argv:
        print(__doc__)
        return 0
    arg = lambda flag: argv[argv.index(flag) + 1] if flag in argv and argv.index(flag) + 1 < len(argv) and not argv[argv.index(flag) + 1].startswith("--") else None
    if "--install" in argv:
        master = arg("--workbook") or b23.find_master()
        if not master:
            raise SystemExit("No Classification_for_Horoscope_Analysis_*.xlsx workbook found next to this script.")
        done = install_in_master(master, reset_data="--reset-data" in argv)
        print(f"Backup:  {done['backup']}")
        print(f"Sheets:  {', '.join(done['sheets'])}")
        up = done["upgrade"]
        if done["wrote_data"]:
            print("Data sheets written from session23_rules.json.")
        else:
            print(f"Data sheets upgraded: {up['updated']} rows updated, {up['added']} added"
                  + (f", new sheets {', '.join(up['new_sheets'])}" if up["new_sheets"] else "") + ".")
            for label, items in (("Kept your edits", up["kept"]), ("Rows you deleted stay deleted", up["deleted"])):
                if items:
                    print(f"{label}:")
                    for sheet, key in items:
                        print(f"  {sheet}: {key}")
            if up["kept"]:
                print("The rows above keep your wording, so they did not get this release's text: compare them with "
                      "session23_rules.json, or run --install --reset-data to take every row from it (your edits stay in the backup).")
        ch = done["chart"]
        if ch["kept"]:
            print("S23_Chart: your chart was kept" + (" — except " + ", ".join(ch["skipped"]) + ", which the sheet does not "
                  "accept (the sample value is there now: type yours again)" if ch["skipped"] else "") + ".")
        print("Open the workbook in Excel and save once, so the calculator results are stored with it.")
        return 0
    if "--export" in argv:
        out = pathlib.Path(arg("--export") or ROOT / "Session23_Rules.xlsx")
        build_workbook(out)
        stored = store_cached_values(out)
        print(f"wrote {out}" + ("" if stored else " (no cached values)"))
        return 0
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main())
