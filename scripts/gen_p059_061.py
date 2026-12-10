"""Transcribed sheets for Pages 59-61 (RE/PCC/28, RE/PCC/29, RE/SS/1)."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sheet_builder import build_sheet  # noqa: E402

CONFIGS = []

# ---------------------------------------------------------------- Page 59 · RE/PCC/28
CONFIGS.append({
    "page": 59,
    "drg_no": "RE/PCC/28",
    "title": "GENERAL ARRANGEMENT OF 33 KV LINE ON 9.00 M LONG SINGLE SOLID P.C.C. POLE (WORKING LOAD 400 KG) AT TANGENT LOCATION USING 'DOG' CONDUCTOR",
    "date": "16.11.88",
    "scale": "STATED ABOVE",
    "units": "ALL DIMENSIONS ARE IN MM.",
    "reproduced_from": "",
    "blocks": [
        {"t": "notes", "col": "L", "title": "NOTES:", "lines": [
            "1. SPECIFICATION OF 9 METER LONG SOLID P.C.C. POLE: REF. DRG. NO. RE/PCC/27.",
            "2. FACTOR OF SAFETY: 2.0.",
            "3. CONDUCTOR SIZE: 3 DOG (100 SQ.MM A.C.S.R.).",
            "4. MAX. PERMISSIBLE SPAN: 108 METER.",
            "5. WIND PRESSURE: 100 KG PER SQ. METER.",
        ]},
        {"t": "bom", "col": "R", "title": "BILL OF MATERIALS", "prop": [0.6, 3.4, 0.9, 1.4],
         "headers": ["SL. NO.", "ITEM AND SPECIFICATION", "QUANTITY", "REFERENCE"],
         "aligns": ["middle", "start", "middle", "middle"], "fs": 8.6,
         "rows": [
             ["1", "'V' BRACKET 100 x 50 C", "1 NO", "AS SHOWN"],
             ["2", "TOP ADOPTER 100 x 50 C", "1 NO", "-do-"],
             ["3", "M.S. CLAMP 75 x 8 MM", "2 NOS", "-do-"],
             ["4", "M.S. CLAMP 75 x 8 MM", "1 NO", "-do-"],
             ["5", "BARBED WIRE TYPE 'B' SIZE DESIGNATION 6", "-", "IS 278-1978"],
             ["6", "EARTHING SET", "1 NO", "RE/LF/31"],
             ["7", "HEXAGONAL NUTS & BOLTS WITH STD WASHERS, 20 MM DIA, 75 MM LONG", "6 NOS", "-"],
         ]},
    ],
    "flags": [
        {"id": "INC-059-1", "category": "BOM Omission", "severity": "Medium",
         "summary": "Barbed wire (Mark 5, IS 278-1978, size designation 6) has no quantity entered ('-').",
         "printed": "Mark 5 - quantity '-'",
         "corrected": "Retained as printed; quantity required."},
        {"id": "INC-059-2", "category": "Dimension Legibility", "severity": "Low",
         "summary": "The bracket and clamp dimensions on the sheet (e.g. 'V' bracket 1525 span, 463 depth) are partly illegible at the scan resolution; the values in this record are not independently verified.",
         "printed": "1525 / 463 (partly legible)",
         "corrected": "Verify against original."},
    ],
})

# ---------------------------------------------------------------- Page 60 · RE/PCC/29
CONFIGS.append({
    "page": 60,
    "drg_no": "RE/PCC/29",
    "title": "GENERAL ARRANGEMENT OF DOUBLE POLE STRUCTURE AT ANGULAR LOCATION WITH 9 METER LONG SOLID P.C.C. POLE",
    "date": "20.12.88",
    "scale": "STATED ABOVE",
    "units": "ALL DIMENSIONS ARE IN MM.",
    "reproduced_from": "",
    "blocks": [
        {"t": "notes", "col": "L", "title": "NOTES:", "fs": 9.0, "lines": [
            "1. MAXIMUM PERMISSIBLE SPAN = 108 M.",
            "2. WIND PRESSURE = 100 KG PER SQ.M.",
            "3. MAXIMUM PERMISSIBLE LINE DEVIATION = 45 DEG.",
            "4. MAXIMUM SIZE OF CONDUCTOR PERMISSIBLE = 100 SQ.MM A.C.S.R. (DOG).",
            "5. STAY DETAILS:",
            "(i) STAY WIRE SIZE: IS 2141-1979 (AS READ), 7/4 MM DIA GALVANISED STEEL STAY WIRE, GR. 2, 70 KGF/MM^2.",
            "(ii) STAY SET (DRG. NO. RE/LF/3): MIN. BREAKING LOAD 7900 KG; STAY ROD SIZE 1.83 M LONG, 20 MM DIA; ONE SET PER STAY.",
            "(iii) MINIMUM PERMISSIBLE STAY ANGLE: 45 DEG.",
            "(iv) NO. OF STAYS REQUIRED:",
        ]},
        {"t": "table", "col": "L", "title": "STAY REQUIREMENT", "prop": [1.8, 1, 1],
         "headers": ["ITEM", "3 x 30 SQ.MM (AS READ)", "3 x 50 SQ.MM (AS READ)"],
         "rows": [["LINE STAY", "2 x 2", "2 x 2"], ["RESULTANT STAY", "2", "3"]]},
        {"t": "bom", "col": "R", "title": "BILL OF MATERIALS", "prop": [0.7, 3.3, 0.9, 1.3],
         "headers": ["MARKING NO.", "ITEM AND SPECIFICATIONS", "QUANTITY", "REFERENCE"],
         "aligns": ["middle", "start", "middle", "middle"], "fs": 8.4,
         "rows": [
             ["1", "100 x 50 C, 2850 LG.", "2 NOS", "-"],
             ["2", "65 x 65 x 6 L, 2050 LG.", "2 NOS", "-"],
             ["3", "65 x 65 x 6 L, 3050 LG.", "2 NOS", "-"],
             ["4", "STAY CLAMPS 75 x 8 (M.S.)", "AS REQD.", "-"],
             ["5", "TIE PIECE 75 x 8 (M.S.)", "8 NOS", "-"],
             ["6", "BACK CLAMPS 65 x 6 (M.S.)", "4 NOS", "-"],
             ["7", "BARBED WIRE TYPE 'B', SIZE DESIGNATION 6", "-", "-"],
             ["-", "HEXAGONAL NUTS & BOLTS WITH STANDARD WASHERS:", "-", "-"],
             ["8", "20 MM DIA, 65 MM LONG", "15 NOS (AS READ)", "-"],
             ["9", "16 MM DIA, 50 MM LONG", "7 NOS (AS READ)", "-"],
             ["10", "16 MM DIA, 50 MM LONG", "1 NO (AS READ)", "-"],
             ["11", "ROOFING BOLTS & NUTS", "2 NOS", "-"],
         ]},
    ],
    "flags": [
        {"id": "INC-060-1", "category": "BOM Omission", "severity": "Medium",
         "summary": "Barbed wire (Mark 7) has no quantity entered, and no reference is given for any BOM item on this sheet.",
         "printed": "Mark 7 - quantity '-'; references '-'",
         "corrected": "Retained as printed; quantity and source references required."},
        {"id": "INC-060-2", "category": "Duplicate Specification", "severity": "Low",
         "summary": "Marks 9 and 10 are both 16 mm dia x 50 mm long (7 nos and 1 no as read); confirm whether these are separate items.",
         "printed": "Mark 9 and Mark 10 identical specification",
         "corrected": "Retained as printed; confirm."},
        {"id": "INC-060-3", "category": "Legibility - Stay Table", "severity": "Low",
         "summary": "The stay-requirement numbers and their column headings (3 x 30 / 3 x 50 sq.mm) are partly illegible on the scan; transcribed as read.",
         "printed": "Partly illegible",
         "corrected": "Verify against original."},
    ],
})

# ---------------------------------------------------------------- Page 61 · RE/SS/1
CONFIGS.append({
    "page": 61,
    "drg_no": "RE/SS/1",
    "title": "GENERAL ARRANGEMENT FOR INSTALLATION ON 11/0.430 KV, 25 KVA DISTRIBUTION S/S ON 9 M STEEL TUBULAR POLE",
    "date": "28.8.90",
    "scale": "1:30",
    "units": "ALL DIMENSION ARE IN MM.",
    "reproduced_from": "THIS DRG. REPRODUCED FROM DRG. NO. RE/SS/1 DT. NIL WITH REVISION.",
    "blocks": [
        {"t": "notes", "col": "L", "title": "NOTES:", "fs": 9.2, "lines": [
            "1. BASE SUPPORT OF THE TRANSFORMER SHALL BE SUITABLY FIXED SO THAT THE MINIMUM CLEARANCE OF THE H.T. TRANSFORMER BUSHING (TOP) FROM G.L. SHALL BE AS PER I.E. RULES.",
            "2. EARTHING ARRANGEMENT, ISOLATOR HANDLE, ISOLATOR ROD, L.T. CABLE, HOOD, ETC. ARE NOT SHOWN.",
            "3. DETAILS OF M.S. CLAMPS ETC. ARE NOT SHOWN.",
            "4. THIS DRG. REPRODUCED FROM DRG. NO. RE/SS/1 DT. NIL WITH REVISION.",
        ]},
        {"t": "table", "col": "R", "title": "DIMENSIONS CALLED OUT (mm)", "prop": [1.7, 1],
         "headers": ["ITEM", "DIMENSION (mm)"],
         "rows": [
             ["Overall pole height", "9000"],
             ["Buried length below G.L.", "1500"],
             ["Cross-arm levels: top / 2nd / 3rd (vertical spacing)", "825 / 1050 / 1050 / 1550"],
             ["Vertical span of cross-arm levels (sum of 825, 1050, 1050, 1550)", "4475"],
             ["Cross-arm spacing (horizontal)", "750 + 750"],
             ["Footing (each): concrete width", "500"],
             ["Overall footing spacing", "1800"],
             ["Cement concrete padding", "100"],
             ["Offsets at top (400) and at footing (250)", "400; 250"],
         ]},
        {"t": "table", "col": "R", "title": "MAIN COMPONENTS (AS CALLED OUT)", "prop": [1.4, 1.4],
         "headers": ["COMPONENT", "SPECIFICATION"],
         "rows": [
             ["Cross-arm channel", "M.S. C 75 x 40"],
             ["Cross-arm angle", "M.S. L 50 x 50 x 6"],
             ["Isolator", "11 KV T.P.G.O. ISOLATOR"],
             ["Transformer", "11/0.430 KV, 25 KVA"],
             ["Main switch", "LT main switch (as shown)"],
             ["Stay", "STAY (as shown)"],
             ["Concrete (footing)", "C.C. 1:3:6"],
         ]},
    ],
    "flags": [
        {"id": "INC-061-1", "category": "Missing Detail", "severity": "Medium",
         "summary": "Note 2 states the earthing arrangement, isolator handle and rod, LT cable and hood are not shown; Note 3 says clamp details are not shown. The sheet therefore cannot be used alone for construction.",
         "printed": "NOT SHOWN (earthing, isolator handle/rod, LT cable, hood, clamp details)",
         "corrected": "Retained as printed; cross-reference to earthing and clamp standards required."},
        {"id": "INC-061-2", "category": "Undated Reference", "severity": "Low",
         "summary": "Note 4 cites the source drawing RE/SS/1 with date 'NIL' (no date given).",
         "printed": "DT. NIL",
         "corrected": "Retained as printed; source date to be identified."},
    ],
})


def main() -> None:
    os.chdir(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
    for cfg in CONFIGS:
        print("Built", cfg["page"], build_sheet(cfg))


if __name__ == "__main__":
    main()
