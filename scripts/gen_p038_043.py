"""Transcribed sheets for Pages 38-43 (RE/HT/50 - RE/HT/54). Run from anywhere; paths are project-relative."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sheet_builder import build_sheet  # noqa: E402

CONFIGS = []

# ---------------------------------------------------------------- Page 38 · RE/HT/50
CONFIGS.append({
    "page": 38,
    "drg_no": "RE/HT/50",
    "title": "BRITISH STANDARD FLAT BOTTOM RAILWAY RAILS",
    "date": "24.8.90",
    "scale": "AS STATED",
    "units": "",
    "approved_by": "-",
    "reproduced_from": "THIS DRG. REPRODUCED FROM DRG. NO. RE/HT/50 DATED 25.2.82 WITH REVISIONS.",
    "blocks": [
        {"t": "table", "col": "L", "title": "PROPERTIES", "prop": [2.3, 0.8, 1, 1, 1, 1],
         "headers": ["PROPERTY", "UNIT", "50 R", "60 R", "75 R", "90 R"],
         "rows": [
             ["Weight per metre", "kg", "24.80", "29.76", "37.13", "44.61"],
             ["Area of section", "cm^2", "31.66", "38.00", "47.37", "58.95"],
             ["Moment of inertia - horizontal axis", "cm^4", "476.17", "676.79", "1055.56", "1600.00"],
             ["Moment of inertia - vertical axis", "cm^4", "106.97", "145.68", "230.18", "320.91"],
             ["Section modulus (horiz.) - for compression", "cm^3", "88.98", "115.36", "159.28", "213.85"],
             ["Section modulus (horiz.) - for tension", "cm^3", "93.08", "121.92", "169.44", "235.65"],
             ["Max. distance from neutral horiz. axis - compression side", "mm", "53.59", "58.67", "66.29", "74.93"],
             ["Max. distance from neutral horiz. axis - tension side", "mm", "51.18", "55.63", "62.30", "67.95"],
         ]},
        {"t": "table", "col": "R", "title": "DIMENSIONS (KEY TO TABLE: A-N, SEE SCAN)", "prop": [0.8, 0.7, 1, 1, 1, 1],
         "headers": ["DIM.", "UNIT", "50 R", "60 R", "75 R", "90 R"],
         "rows": [
             ["A", "mm", "104.78", "114.30", "128.59", "142.88"],
             ["B", "mm", "100.01", "109.54", "122.24", "136.53"],
             ["C", "mm", "52.39", "57.15", "61.91", "66.68"],
             ["D", "mm", "9.92", "11.11", "13.10", "13.89"],
             ["E", "mm", "32.94", "35.72", "39.69", "43.66"],
             ["F", "mm", "15.08", "16.67", "18.65", "20.64"],
             ["G", "mm", "43.66", "47.63", "53.98", "59.93"],
             ["H", "mm", "3.97", "3.97", "4.76", "4.76"],
             ["J", "mm", "9.53", "9.53", "11.11", "12.70"],
             ["K", "mm", "5.56", "5.56", "6.35", "9.53"],
             ["L", "mm", "8.73", "8.73", "9.53", "9.53"],
             ["M", "mm", "228.60", "228.60", "304.80", "381.00"],
             ["N", "mm", "24.21", "26.20", "29.37", "32.55"],
         ]},
        {"t": "notes", "col": "L", "title": "NOTE:", "lines": [
            "1. THIS DRG. REPRODUCED FROM DRG. NO. RE/HT/50 DATE 25.2.82 WITH REVISIONS.",
            "2. DRAWING TRACED FROM MINISTRY OF RAILWAYS, LUCKNOW-226011.",
        ]},
    ],
    "flags": [
        {"id": "INC-038-1", "category": "Weight / Area Consistency", "severity": "Medium",
         "summary": "For 90R, area 58.95 cm^2 x 7.85 g/cm^3 gives about 46.3 kg/m, but the printed weight is 44.61 kg/m (about 3.7 % lower). The 50R, 60R and 75R rows agree within about 0.3 %. Either the area or the weight is misprinted for 90R.",
         "printed": "90R: area 58.95 cm^2; weight 44.61 kg/m",
         "corrected": "Retained as printed; verify against the Ministry of Railways source (note 2)."},
    ],
})

# ---------------------------------------------------------------- Page 39 · RE/HT/50/1
CONFIGS.append({
    "page": 39,
    "drg_no": "RE/HT/50/1",
    "title": "INDIAN RAILWAY RAILS R-105",
    "date": "23.8.90",
    "scale": "1:1",
    "units": "ALL DIMENSIONS ARE IN mm.",
    "reproduced_from": "THIS DRG. REPRODUCED FROM DRG. NO. RE/HT/50/1 DT. 31.7.79 WITH REVISIONS.",
    "blocks": [
        {"t": "notes", "col": "L", "title": "NOTE:", "lines": [
            "1. AREA OF SECTION = 66.18 cm^2.",
            "2. MOMENT OF INERTIA (H.A.) I = 2158.00 cm^4.",
            "3. SECTION MODULUS (H.A.) Z = 268.5 cm^3.",
            "4. YIELD STRESS: MIN. TENSILE STRENGTH 72 KG/SQ.MM MIN.; ELONGATION 14 %.",
            "5. THIS DRG. IS REPRODUCED FROM DRG. NO. RE/HT/50/1 DT. 31.7.79 WITH REVISIONS.",
            "CALCULATED WEIGHT: 51.89 KG PER METRE (104.6 LB PER YARD).",
            "TRACED FROM ROLL PASS DESIGN BUREAU, BHILAI STEEL PLANT, DRG NO. RS 75005.",
        ]},
        {"t": "table", "col": "R", "title": "PRINCIPAL DIMENSIONS (AS PRINTED ON DRAWING)", "prop": [2.2, 1],
         "headers": ["ITEM", "VALUE (mm)"],
         "rows": [
             ["Overall width of rail head (top)", "67"],
             ["Head width at centre", "18.0"],
             ["Head height", "38.92"],
             ["Overall rail height", "156"],
             ["Web thickness at centre", "15.5"],
             ["Overall width of base", "136"],
             ["Base (foot) thickness at edge", "9"],
             ["Foot step thickness", "13"],
             ["Bolt hole diameter", "32 dia"],
             ["Bolt hole pitch", "166"],
             ["Bolt hole end distance", "80"],
             ["Bolt hole centre to edge", "66.5"],
         ]},
    ],
    "flags": [],
})

# ---------------------------------------------------------------- Page 40 · RE/HT/51
CONFIGS.append({
    "page": 40,
    "drg_no": "RE/HT/51",
    "title": "DETAILS OF SAL WOOD POLE AND FITTINGS FOR SINGLE POLE 11 KV OVER HEAD LINES",
    "date": "8.8.90",
    "units": "ALL DIMENSIONS ARE IN mm.",
    "reproduced_from": "THIS DRG. REPRODUCED FROM DRG. NO. RE/HT/51 DATE 8.7.78 WITH REVISIONS.",
    "blocks": [
        {"t": "table", "col": "L", "title": "A. SPECIFICATIONS AND ASSUMED STRENGTH FOR TREATED WOOD POLES (IS 5978-1970)",
         "prop": [1.1, 0.9, 1, 1.2, 1, 1, 1.1, 1],
         "headers": ["HEIGHT OF POLE (m)", "DIA TOP (mm)", "DIA BOTTOM (mm)", "AVG WEIGHT @12% MOISTURE (kg/m^3)",
                     "MOR (kg/cm^2)", "MOE (kg/cm^2)", "MAX CRUSHING (kg/cm^2)", "SHEARING (kg/cm^2)"],
         "rows": [["8.0", "127", "203", "815", "845", "125", "425", "85"]],
         "aligns": ["middle"] * 8},
        {"t": "table", "col": "L", "title": "FIG. DETAILS OF FITTINGS",
         "prop": [1.2, 1.4, 3],
         "headers": ["FIG.", "ITEM", "DIMENSIONS / NOTES (mm)"],
         "rows": [
             ["FIG. 1", "Wood pole (single pole location)", "Overall length 8000; top dia 127; bottom dia 203; 22 dia hole and 18 dia hole for fixing; 100x50 channel to be welded (25 offset)."],
             ["FIG. 2", "Sal wooden cross arm", "Overall length 1370; span 1220 between centres; end allowance 75; holes 14 dia and 22 dia; 150 spacing at ends; 250 & 460 hole spacing (single pole)."],
             ["FIG. 3", "Sal wooden cross bracing", "Length 560; 495 overall; holes 14 dia; end spacing 25 / 50; scale 20 cm = 1 m."],
             ["FIG. 4", "Top adopter (L 75x75x6)", "Length 535; holes 22 dia (at 460) and 18 dia (at 30 from end); scale 10 cm = 1 m."],
             ["FIG. 5", "40x6 F.I. link (X-bracing)", "Lengths 205 (a) and 135 (b); holes 14 dia and 18 dia; spacing 20 / 50."],
         ]},
        {"t": "notes", "col": "R", "title": "NOTE:", "lines": [
            "I) THIS DRG. REPRODUCED FROM DRG. NO. RE/HT/51 DATE 8.7.78 WITH REVISIONS.",
            "II) ALL DIMENSIONS ARE IN MM.",
        ]},
    ],
    "flags": [],
})

# ---------------------------------------------------------------- Page 41 · RE/HT/52
CONFIGS.append({
    "page": 41,
    "drg_no": "RE/HT/52",
    "title": "GENERAL ARRANGEMENT OF SAL WOOD SUPPORT AT TANGENT LOCATIONS FOR 11 KV OVERHEAD LINES",
    "date": "24.7.90",
    "scale": "1:20",
    "units": "ALL DIMENSIONS ARE IN mm.",
    "reproduced_from": "THIS DRG. REPRODUCED FROM DRG. NO. RE/HT/52 DATED 8.7.78 WITH REVISION.",
    "blocks": [
        {"t": "table", "col": "L", "title": "A. PERMISSIBLE MAXIMUM SPAN FOR 11 KV LINES ON WOOD POLE (WIND ZONE 100 KG/M^2)",
         "prop": [2.2, 1, 1],
         "headers": ["ITEM", "50 SQ.MM ACSR", "30 SQ.MM ACSR"],
         "rows": [
             ["Height of pole in metre", "8.0 m", "8.0 m"],
             ["Factor of safety", "3.0", "3.0"],
             ["Conductor size ACSR (nominal Al area, sq.mm)", "50", "30"],
             ["Permissible maximum span (m)", "118", "140"],
         ]},
        {"t": "notes", "col": "L", "title": "B. PERMISSIBLE LINE DEVIATION AT TANGENT LOCATIONS:", "lines": ["NIL."]},
        {"t": "bom", "col": "L", "title": "C. MATERIALS (BILL OF MATERIALS)", "prop": [0.8, 3.2, 0.9, 1.5],
         "headers": ["MARKING NO.", "ITEM AND SPECIFICATIONS", "QUANTITY", "REFERENCE"],
         "aligns": ["middle", "start", "middle", "middle"],
         "rows": [
             ["1", "TREATED SAL WOOD POLE", "1", "DRG. NO. RE/HT/51"],
             ["2", "WOODEN CROSS ARM (TREATED)", "1", "DRG. NO. RE/HT/51"],
             ["3", "WOODEN CROSS BRACING (TREATED)", "2", "-do-"],
             ["4", "M.S. ANGLE - TOP ADOPTER", "1", "-do-"],
             ["5", "F.I. STRAPS", "2 x 2", "-do-"],
             ["6", "11 KV PIN INSULATOR WITH SPINDLE", "3", "DRG. RE/HT/32, 33"],
             ["7", "BARBED WIRE, SIZE DESIGNATION 6 TYPE B (0.8 KG/10 M)", "0.8 KG/10 M", "IS 278/1978"],
             ["8", "HEX NUT & BOLT 20 MM DIA, 250 MM LONG (WITH STD. WASHERS)", "1", "IS-1363"],
             ["9", "HEX NUT & BOLT 16 MM DIA, 200 MM LONG", "1", "-do-"],
             ["10", "HEX NUT & BOLT 12 MM DIA, 75 MM LONG", "8", "-do-"],
             ["11", "HEX NUT & BOLT 12 MM DIA, 100 MM LONG", "2", "-do-"],
             ["12", "NUMBER PLATE (150 x 100 MM, 0.914 MM THK)", "1", "DRG. RE/LF/42"],
             ["13", "50 MM NAILS", "2", "-"],
             ["14", "JHAMA KHOA 50 MM SIZE", "0.29 CU.M", "-"],
             ["15", "FLAT ARMOUR WIRE 1.3 x 7.6 MM", "0.2 KG", "DRG. RE/LF/20"],
             ["16", "ROUND TIE WIRE 5.18 MM DIA", "0.3 KG", "-do-"],
         ]},
        {"t": "notes", "col": "R", "title": "NOTE:", "lines": [
            "1. AGGREGATE TO BE MIXED WITH EARTH AND RAMMED WITH WATER (JHAMA KHOA : EARTH = 60 : 40).",
            "2. PADDING WITH JHAMA KHOA.",
            "3. THIS DRG. REPRODUCED FROM DRG. NO. RE/HT/52 DATED 8.7.78 WITH REVISION.",
        ]},
    ],
    "flags": [
        {"id": "INC-041-1", "category": "Legibility / Dimension Check", "severity": "Low",
         "summary": "Material Mark 15 reads '1.3 x 7.6 MM' flat armour wire; the size is hard to read on the scan and does not match a standard flat-section designation. Verify before procurement.",
         "printed": "FLAT ARMOUR WIRE 1.3 x 7.6 MM, 0.2 KG",
         "corrected": "Retained as printed; flagged for verification against DRG. RE/LF/20."},
    ],
})

# ---------------------------------------------------------------- Page 42 · RE/HT/53
CONFIGS.append({
    "page": 42,
    "drg_no": "RE/HT/53",
    "title": "GENERAL ARRANGEMENT OF SALWOOD SUPPORT AT INTERMEDIATE CORNER LOCATION FOR 11 KV OVERHEAD LINE",
    "date": "18.7.90",
    "scale": "N.T.S.",
    "units": "ALL DIMENSIONS ARE IN mm.",
    "reproduced_from": "THIS DRG. REPRODUCED FROM DRG. NO. RE/HT/53 DT. 8.7.78 WITH REVISIONS.",
    "blocks": [
        {"t": "notes", "col": "L", "title": "PERMISSIBLE LINE DEVIATIONS AND DETAILS OF STAYS, ETC.", "lines": [
            "A. STAY WIRE SIZE AND SPECIFICATIONS (AS PER IS 2141-1979): FOR 50 & 30 SQ.MM ACSR CONDUCTORS (NOMINAL AREA), SIZE 7/3.15 MM GALVANISED STEEL STAY, GRADE 2, 70 KGF/MM^2.",
            "B. STAY SET SIZE AND SPECIFICATIONS (AS PER DRG. NO. RE/LE/3): (i) ROD LENGTH 1.83 M, DIA 20 MM (3/4\"), MIN. BREAKING LOAD 7900 KG; (ii) ANCHOR PLATE 230 x 230 MM (9\" x 9\") SQUARE & 6 MM (1/4\") THICK; (iii) ONE STAY SET PER STAY.",
            "C. INSULATOR PIN: (AS PER IS 2486/PART II-1974) S165P, MINIMUM FAILING LOAD 5 KN (AS PER DRG. NO. RE/LF/33).",
            "D. MINIMUM PERMISSIBLE ANGLE BETWEEN STAY AND SUPPORT = 45 DEG.",
        ], "fs": 8.9},
        {"t": "table", "col": "L", "title": "E. MAXIMUM PERMISSIBLE DEVIATIONS", "prop": [2.2, 1, 1],
         "headers": ["CONDUCTOR SIZE (ACSR)", "50 SQ.MM", "30 SQ.MM"],
         "rows": [["MAXIMUM PERMISSIBLE DEVIATION", "5 DEG", "10 DEG"]]},
        {"t": "table", "col": "L", "title": "F. NUMBER OF STAYS AND PINS REQUIRED", "prop": [2.2, 1.2, 1.2],
         "headers": ["ITEM", "50 SQ.MM (UPTO 5 DEG)", "30 SQ.MM (UPTO 10 DEG)"],
         "rows": [["NO. OF STAYS REQUIRED", "1", "1"], ["NO. OF PINS REQUIRED", "1", "1"]]},
        {"t": "table", "col": "R", "title": "G. DETAILS OF STAY FOUNDATION (PRE CAST)", "prop": [1.2, 1],
         "headers": ["ITEM", "SIZE"],
         "rows": [["STAY SIZE", "7/3.15 MM"], ["FOUNDATION SIZE", "700 x 400 x 75"]]},
        {"t": "notes", "col": "R", "title": "NOTE:", "lines": [
            "1) FOR FURTHER DETAILS SEE DRG. NOS. RE/HT/51.",
            "2) FOR CORNER SUPPORT USE STOUTEST POLES i.e. POLES WITH HIGHER TOP AND BOTTOM DIA.",
            "3) THIS DRG. REPRODUCED FROM DRG. NO. RE/HT/53 DT. 8.7.78 WITH REVISIONS.",
            "ALL DIMENSIONS ARE IN MM.",
        ]},
        {"t": "banner", "col": "R"},
    ],
    "flags": [],
})

# ---------------------------------------------------------------- Page 43 · RE/HT/54
CONFIGS.append({
    "page": 43,
    "drg_no": "RE/HT/54",
    "title": "GENERAL ARRANGEMENT OF SALWOOD D.P. SUPPORTS AT INTERMEDIATE CORNER LOCATIONS FOR 11 KV OVERHEAD LINE",
    "date": "8.7.90",
    "scale": "AS NOTED",
    "units": "ALL DIMENSIONS ARE IN mm.",
    "reproduced_from": "THIS DRG. REPRODUCED FROM DRG. NO. RE/HT/54 DATED 8.7.78 WITH REVISIONS.",
    "blocks": [
        {"t": "table", "col": "L", "title": "PRINCIPAL DIMENSIONS (AS PRINTED)", "prop": [2.2, 1.6],
         "headers": ["ITEM", "DIMENSION (mm)"],
         "rows": [
             ["Cross-arm bay spacing (between pole centres)", "610 (both bays)"],
             ["Outer bay spacing", "455 (each end)"],
             ["End allowance on cross-arm", "75"],
             ["Height: top to first horizontal member", "1220"],
             ["Height: between horizontal members", "1450"],
             ["Height: lower horizontal member to base", "3030"],
             ["Top adopter / locating dimension at pole top", "230"],
             ["Spacer channel (item 4) overall length, end offsets", "300; 25 each end"],
             ["Tie piece (item 8) overall length, hole centres", "240; 175 c/c"],
             ["Tie piece end offsets / holes", "32.5 each end; 22 dia hole; 18 x 23 slot"],
             ["Two-way stay clamp (item 6)", "40 x 40; to suit pole dia at fixing point"],
             ["Res. stay spacing (plan)", "180; end 26"],
         ]},
        {"t": "table", "col": "L", "title": "COMPONENTS (ITEM NUMBERS AS CALLED OUT ON SHEET)", "prop": [0.9, 3.2],
         "headers": ["ITEM", "COMPONENT"],
         "rows": [
             ["1", "Salwood D.P. poles (two verticals)"],
             ["2", "Horizontal member (cross-arm) across top"],
             ["3", "Lower horizontal member (base bracing)"],
             ["4", "Spacer channel, 300 long with 25 mm ends"],
             ["5", "Diagonal X-bracing members"],
             ["6", "Two-way stay clamp (scale 20 cm = 1 m)"],
             ["7", "Three-way stay clamp (scale 20 cm = 1 m)"],
             ["8", "Tie piece for D.P. X-arm"],
             ["9", "Detail at 'X' (scale 10 cm = 1 m)"],
             ["15", "Earth electrode, as shown in RE/LF/31"],
             ["16", "Pole legs"],
             ["17", "Number plate"],
             ["21-24", "Fittings / nuts & bolts (see BOM, RE/HT/54A)"],
         ]},
        {"t": "notes", "col": "R", "title": "NOTE:", "lines": [
            "1. THIS DRG. REPRODUCED FROM DRG. NO. RE/HT/54 DATED 8.7.78 WITH REVISIONS.",
            "2. ALL DIMENSIONS ARE IN MM.",
            "3. FOR BILL OF MATERIALS SEE DRG. NO. RE/HT/54A DATED 3.8.90.",
        ]},
    ],
    "flags": [],
})


def main() -> None:
    os.chdir(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
    for cfg in CONFIGS:
        if cfg is None:
            continue
        svg = build_sheet(cfg)
        print("Built", cfg["page"], svg)


if __name__ == "__main__":
    main()
