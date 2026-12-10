"""Transcribed sheets for Pages 44-46 (RE/HT/54A BOM, RE/HT/55, RE/HT/56)."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sheet_builder import build_sheet  # noqa: E402

CONFIGS = []

# ---------------------------------------------------------------- Page 44 · RE/HT/54A (BOM)
CONFIGS.append({
    "page": 44,
    "drg_no": "RE/HT/54A",
    "title": "BILL OF MATERIALS AND OTHER PARTICULARS OF SALWOOD D.P. AT CORNER LOCATIONS FOR 11 KV. O.H. LINE",
    "date": "3.8.90",
    "scale": "N.T.S.",
    "units": "QUANTITIES AS PRINTED",
    "reproduced_from": "THIS DRG. REPRODUCED FROM DRG. NO. RE/HT/54A DT. 28-3-80 WITH REVISIONS.",
    "blocks": [
        {"t": "table", "col": "L", "title": "TABLE A: NUMBERS OF STAY REQUIRED (7 COLUMNS AS PRINTED)", "prop": [2.1, 1, 1, 1, 1, 1, 1, 1],
         "headers": ["ITEM", "50 SQ.MM / 30 DEG / UP TO 20 DEG", "50 SQ.MM / 30 DEG / 21-60 DEG", "50 SQ.MM / 45 DEG / UP TO 30 DEG",
                     "50 SQ.MM / 45 DEG / 31-60 DEG", "30 SQ.MM / 30 DEG / UP TO 50 DEG", "30 SQ.MM / 30 DEG / 51-60 DEG", "30 SQ.MM / 45 DEG / UP TO 60 DEG"],
         "rows": [
             ["Line stays (2 x 2)", "2x2", "2x2", "2x2", "2x2", "2x2", "2x2", "2x2"],
             ["Resultant stay (nos.)", "1", "2", "1", "2", "1", "2", "1"],
             ["Total 7/3.15 mm stay wire (approx. kg)", "20", "24", "24", "29", "20", "24", "24"],
         ], "fs": 7.6},
        {"t": "table", "col": "L", "title": "TABLE C: FOUNDATION MATERIALS", "prop": [1.6, 1.4, 1.4, 1.4],
         "headers": ["MATERIALS", "DP FOUNDATION", "PER CC BLOCK 450x450x75", "PER STAY BAULK 700x400x75"],
         "rows": [
             ["JHAMA KHOA (cum)", "0.46", "0.014", "0.018"],
             ["COARSE SAND (cum)", "-", "0.007", "0.009"],
             ["CEMENT (MT)", "-", "0.004", "0.007"],
             ["RATIO", "J.K : SOIL = 60 : 40", "1 : 3 : 6", "1 : 2 : 4"],
         ]},
        {"t": "bom", "col": "R", "title": "TABLE B: MATERIALS (BILL OF MATERIALS)", "prop": [0.8, 4.4, 1.2, 1.4],
         "headers": ["MARKING NO.", "DESCRIPTION", "QUANTITY", "REFERENCE"],
         "aligns": ["middle", "start", "middle", "middle"], "fs": 8.0,
         "rows": [
             ["1", "TREATED SAL WOOD POLE", "2 NOS.", "R.E./H.T./51, FIG-1"],
             ["2", "M.S.C. 75 x 40, 2.28 M LONG, WT 13.0 KG", "2 NOS.", "IS:808"],
             ["3", "M.S.L. 50 x 50 x 6 MM, 1.57 M LONG, WT 7.1 KG", "2 NOS.", "-Do-"],
             ["4", "BACK PIECE, M.S.L. 50 x 50 x 6 MM, 0.35 M LONG, WT 1.6 KG", "4 NOS.", "-Do-"],
             ["5", "M.S.L. 50 x 50 x 6 MM, 1.770 M LONG, WT 8.0 KG", "2 NOS.", "-Do-"],
             ["6", "TWO-WAY STAY CLAMPS, 75 x 8 MM MS, WT 3.1 KG (APPROX.)", "1 OR 2", "IS:1731"],
             ["7", "THREE-WAY STAY CLAMPS, 75 x 8 MM MS, WT 3.7 KG (APPROX.)", "1", "-Do-"],
             ["8", "TIE PIECE, 65 x 8 MM MS, WT 1 KG", "6 NOS.", "-Do-"],
             ["9", "WOODEN PIN", "8 NOS.", "-Do-"],
             ["10", "DISC INSULATOR WITH HARDWARES", "6 SETS", "R.E./LF/32, 34"],
             ["11", "11 KV PIN INSULATOR WITH SPINDLE", "2 NOS.", "R.E./LF/32, 33"],
             ["12", "STAY SET, 20 MM DIA, 1.83 M LONG", "AS ABOVE", "R.E./LF/32"],
             ["13", "GALV. STEEL STAY WIRE 7/3.15 MM, GRADE II", "-DO-", "R.E./LF/18"],
             ["14", "G.I. EARTH SPIKE", "2 NOS.", "R.E./LF/31"],
             ["15", "5 MM DIA G.I. WIRE", "4.5 KG", "IS:280"],
             ["16", "BARBED WIRE, SIZE DESIGNATION 6 TYPE B", "4.0 KG", "IS:278"],
             ["17", "NUMBER PLATE", "1", "R.E./LF/42"],
             ["18", "50 MM NAILS", "2 NOS.", "-"],
             ["19", "P.G. CLAMP (TO SUIT CONDUCTOR)", "6 NOS.", "R.E./LF/22"],
             ["20", "ROUND TIE WIRE", "0.26 KG", "R.E./LF/20"],
             ["21", "20 MM DIA, 200 MM LONG HEX NUTS & BOLTS WITH STD WASHERS", "4 NOS.", "-"],
             ["22", "16 MM DIA, 250 MM LONG", "8 NOS.", "-"],
             ["23", "12 MM DIA, 50 MM LONG", "1 NO.", "-"],
             ["24", "16 MM DIA, 75 MM LONG", "AS REQD.", "-"],
             ["25", "DANGER PLATE", "1 NO.", "-"],
             ["26", "HOOP IRON CLAMP (OF 25 MM x 2 MM STRAP)", "2 NOS.", "-"],
             ["27", "ROOFING BOLTS AND NUTS", "4 NOS.", "-"],
             ["28", "PRECAST STAY BAULK 700 x 400 x 75", "AS TABLE-A", "-"],
             ["29", "PRECAST C.C. BLOCK 450 x 450 x 75", "2 NOS.", "-"],
             ["30", "RED OXIDE PAINT", "AS REQD.", "-"],
             ["31", "AL. PAINT", "AS REQD.", "-"],
         ]},
        {"t": "notes", "col": "L", "title": "NOTE:", "lines": [
            "1. THIS DRG. IS REPRODUCED FROM DRG. NO. RE/HT/54A DT. 28-3-80 WITH REVISIONS.",
            "2. FOR DETAILS SEE DRG. NO. RE/HT/54, DT. 8-7-90.",
        ]},
    ],
    "flags": [
        {"id": "INC-044-1", "category": "Cross-Sheet Reference Date", "severity": "Low",
         "summary": "Note 2 cites DRG. NO. RE/HT/54 dated 8-7-90, but the RE/HT/54 sheet (page 43) states it is reproduced from a drawing dated 8.7.78. Confirm the intended issue of RE/HT/54.",
         "printed": "FOR DETAILS SEE DRG. NO. RE/HT/54, DT. 8-7-90",
         "corrected": "Retained as printed; flagged for cross-check."},
        {"id": "INC-044-2", "category": "Legibility - Table A", "severity": "Low",
         "summary": "Table A column headings are partly illegible on the scan (stay-angle / permissible-deviation sub-columns); the column labels here are a best reading.",
         "printed": "Column sub-headings partly illegible",
         "corrected": "Best-reading labels used; verify against original."},
    ],
})

# ---------------------------------------------------------------- Page 45 · RE/HT/55
CONFIGS.append({
    "page": 45,
    "drg_no": "RE/HT/55",
    "title": "GENERAL ARRANGEMENT OF RAIL POLE SUPPORTS AT TANGENT LOCATION FOR 33 KV OVERHEAD LINE",
    "date": "21-7-90",
    "scale": "1:20",
    "units": "ALL DIMENSIONS ARE IN MM UNLESS OTHERWISE STATED.",
    "reproduced_from": "THIS DRAWING REPRODUCED FROM DRG. NO. RE/HT/55 DATED 6-4-82 WITH REVISION.",
    "blocks": [
        {"t": "table", "col": "L", "title": "A. SPECIFICATION OF RAIL POLE", "prop": [1.4, 0.9, 1.7, 0.9, 1.1],
         "headers": ["REFERENCE", "HT. OF POLE", "DIMENSIONS", "WT / M (kg)", "YIELD STRESS (kg/cm^2)"],
         "rows": [["INDIAN RLY. SPECIFICATIONS", "10 M", "REF. RE/HT/50", "44.61", "3512 (verify)"]]},
        {"t": "table", "col": "L", "title": "B. PERMISSIBLE MAXIMUM SPAN FOR 33 KV LINES ON RAIL POLE (FACTOR OF SAFETY = 1.5)",
         "prop": [1.2, 0.9, 0.9, 0.9, 0.9],
         "headers": ["HEIGHT OF POLE", "CONDUCTOR ACSR (sq.mm nom. Al area)", "100", "80", "50"],
         "rows": [
             ["9 M", "MAX. PERMISSIBLE POLE SPAN (m)", "148", "-", "-"],
             ["10 M", "MAX. PERMISSIBLE POLE SPAN (m)", "148", "-", "-"],
             ["12.8 M", "MAX. PERMISSIBLE POLE SPAN (m)", "137", "-", "-"],
         ]},
        {"t": "notes", "col": "L", "title": "C. LINE DEVIATION:", "lines": [
            "NIL.  PLANTING DEPTH: 1500 MM (*) / 1800 MM (**).",
        ]},
        {"t": "bom", "col": "R", "title": "D. REFERENCE (BILL OF MATERIALS)", "prop": [0.8, 3.3, 1, 1.3],
         "headers": ["MARKING NO.", "ITEM & SPECIFICATION", "QUANTITY", "REFERENCE"],
         "aligns": ["middle", "start", "middle", "middle"], "fs": 8.6,
         "rows": [
             ["1", "V BRACKET - 100 x 50 C", "1 NO", "RE/LF/45"],
             ["2", "TOP ADOPTER - 75 x 40 C", "1 NO (ditto)", "RE/LF/45"],
             ["3", "BARBED WIRE TYPE-B (IS:278/1978) - 6", "-", "-"],
             ["4", "C.I. PACKING PIECE", "1 NO", "RE/HT/30"],
             ["5", "M.S. CLAMP 75 x 8 MM", "2 NOS", "RE/HT/30"],
             ["6", "EARTHING SET", "2 NOS", "RE/LF/31"],
             ["-", "HEXAGONAL NUTS & BOLTS WITH STANDARD WASHERS:", "-", "-"],
             ["7", "16 x 50 LG", "2 NOS", "-"],
             ["8", "SQ. HEAD & HEX NUT - 16 x 75 LG", "1 NO", "-"],
             ["9", "20 x 60 LG", "2 NOS", "-"],
             ["10", "12 x 40 LG", "1 NO", "-"],
         ]},
        {"t": "notes", "col": "R", "title": "NOTES:", "lines": [
            "1. ALL DIMENSIONS ARE IN MM. OTHERWISE STATED.",
            "2. THIS DRAWING REPRODUCED FROM DRG. NO. RE/HT/55 DATED 6-4-82 WITH REVISION.",
        ]},
    ],
    "flags": [
        {"id": "INC-045-1", "category": "BOM Omission", "severity": "Medium",
         "summary": "Mark 3 (barbed wire, type B, IS 278/1978) has no quantity entered ('-'), so the BOM cannot be totalled and the reference is blank.",
         "printed": "Mark 3 - quantity '-' (ditto)",
         "corrected": "Retained as printed; quantity required to be stated."},
        {"id": "INC-045-3", "category": "Cross-Sheet Span Conflict", "severity": "Medium",
         "summary": "Section B gives 148 m for 100 sq.mm at 9 m and 10 m rail poles (FoS 1.5), whereas RE/HT/60 gives 137 m (9 m) and 125 m (10 m) for the same FoS. Reconcile the span tables.",
         "printed": "9 M / 10 M, 100 SQ.MM = 148 m (RE/HT/55) vs 137 m / 125 m (RE/HT/60)",
         "corrected": "Retained both as printed; reconcile against the design basis."},
        {"id": "INC-045-2", "category": "Legibility - Yield Stress", "severity": "Low",
         "summary": "Yield stress value in Section A is hard to read on the scan; transcribed as 3512 with 'verify' noted.",
         "printed": "3512.45 kg/cm^2 (partly legible)",
         "corrected": "Verify against original sheet."},
    ],
})

# ---------------------------------------------------------------- Page 46 · RE/HT/56
CONFIGS.append({
    "page": 46,
    "drg_no": "RE/HT/56",
    "title": "GENERAL ARRANGEMENT OF SINGLE RAIL POLE SUPPORT AT INTERMEDIATE CORNER LOCATION FOR 33 KV OVERHEAD LINE",
    "date": "3-7-90",
    "scale": "1:20",
    "units": "ALL DIMENSIONS ARE IN MM.",
    "reproduced_from": "THIS DRG. REPRODUCED FROM DRG. NO. RE/HT/56 DATED 11-8-78 WITH REVISIONS.",
    "blocks": [
        {"t": "notes", "col": "L", "title": "PERMISSIBLE LINE DEVIATIONS AND DETAILS OF STAYS, ETC.", "fs": 8.9, "lines": [
            "A. STAY WIRE SIZE AND SPECIFICATIONS (AS PER IS 2141-1979): (i) FOR 100 AND 80 SQ.MM ACSR CONDUCTORS: SIZE 7/4.00 MM GALVANISED STEEL, GRADE 2, 70 KGF/MM^2; (ii) FOR 50 SQ.MM ACSR CONDUCTOR: SIZE 7/3.15 MM GALVANISED STEEL, GRADE 2, 70 KGF/MM^2.",
            "B. STAY SET SIZE AND SPECIFICATIONS (AS PER DRG. NO. RE/LF/3): (i) ROD LENGTH 1.83 M, DIA 20 MM, MINIMUM BREAKING LOAD 7900 KG; (ii) ANCHOR PLATE 230 x 230 MM SQUARE & 6 MM THICK; (iii) ONE STAY SET PER STAY.",
            "C. INSULATOR PIN (AS PER IS 2486/PART II-1974): L300N, MINIMUM FAILING LOAD 10 KN (AS PER DRG. NO. RE/LF/33).",
            "D. MINIMUM PERMISSIBLE ANGLE BETWEEN STAY AND SUPPORT = 45 DEG.",
        ]},
        {"t": "table", "col": "L", "title": "E. MAXIMUM PERMISSIBLE DEVIATIONS", "prop": [2.2, 1, 1, 1],
         "headers": ["CONDUCTOR SIZE (ACSR, NOM. AL AREA)", "100 SQ.MM", "80 SQ.MM", "50 SQ.MM"],
         "rows": [["MAXIMUM PERMISSIBLE DEVIATION", "5 DEG", "10 DEG", "20 DEG"]]},
        {"t": "table", "col": "L", "title": "F. NUMBER OF STAYS AND PINS REQUIRED", "prop": [1.8, 1, 1, 1, 1.2],
         "headers": ["ITEM", "100 SQ.MM UPTO 5 DEG", "80 SQ.MM UPTO 10 DEG", "50 SQ.MM UPTO 12 DEG", "50 SQ.MM ABOVE 12 TO 20 DEG"],
         "rows": [["NO. OF STAYS REQUIRED", "1", "1", "1", "2"], ["NO. OF PINS REQUIRED", "1", "1", "1", "1"]]},
        {"t": "table", "col": "R", "title": "G. DETAILS OF STAY FOUNDATION", "prop": [1.1, 1.5, 1.5],
         "headers": ["ITEM", "100 & 80 SQ.MM ACSR", "50 SQ.MM ACSR"],
         "rows": [["STAY WIRE SIZE", "7/4.00 MM", "7/3.15 MM"],
                  ["FOUNDATION SIZE", "450 x 1050 x 150", "300 x 1000 x 150"]]},
        {"t": "notes", "col": "R", "title": "NOTE:", "lines": [
            "1. FOR FURTHER DETAILS SEE DRG. NO. RE/HT/55, 57.",
            "2. FOR DETAILS OF CLAMP SEE DRG. NO. RE/HT/30.",
            "3. THIS DRG. REPRODUCED FROM DRG. NO. RE/HT/56 DATED 11-8-78 WITH REVISIONS.",
            "4. ALL DIMENSIONS ARE IN MM.",
        ]},
        {"t": "notes", "col": "R", "title": "DIMENSIONS CALLED OUT ON SHEET (mm)", "fs": 8.6, "lines": [
            "Cross-arm span 1525; 330 (arm height); 513; 400; 730 (pole top); 4220 (pole top to lower bracket); 3660; 300; 1800 (below ground to base); 1000 & 600 (planting depth to stay); 2000 (stay offset); 450 x 450 base; 450 x 1050 x 150 stay foundation; stay length 1830; anchor plate 250 x 230 x 6 (as read); concrete mix 1:2:4 (stay) & 1:3:6 (earth electrode); 3 mm G.S. earth wire (as read).",
        ]},
    ],
    "flags": [
        {"id": "INC-046-1", "category": "Cross-Sheet Earthing Mismatch", "severity": "Low",
         "summary": "Earth wire on the stay foundation is printed as '3 mm G.S.' (partly legible) whereas the other earthing details in this series use 5 mm G.I. wire; verify the wire size against RE/LF/31.",
         "printed": "3 mm G.S. earth wire (partly legible)",
         "corrected": "Retained as printed; verify against RE/LF/31."},
        {"id": "INC-046-2", "category": "Dimension Legibility", "severity": "Low",
         "summary": "Anchor plate size is printed as '250 x 230 x 6' in one place and '230 x 230 x 6' in the stay specification; the difference should be confirmed.",
         "printed": "Anchor plate 250 x 230 x 6 (drawing) vs 230 x 230 x 6 (Section B)",
         "corrected": "Retained both as printed; confirm the correct plate size."},
    ],
})


def main() -> None:
    os.chdir(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
    for cfg in CONFIGS:
        print("Built", cfg["page"], build_sheet(cfg))


if __name__ == "__main__":
    main()
