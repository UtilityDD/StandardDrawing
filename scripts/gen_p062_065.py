"""Transcribed sheets for Pages 62-65 (RE/SS/4, RE/SS/49, RE/SS/51, RE/SS/61)."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sheet_builder import build_sheet  # noqa: E402

CONFIGS = []

# ---------------------------------------------------------------- Page 62 · RE/SS/4
CONFIGS.append({
    "page": 62,
    "drg_no": "RE/SS/4",
    "title": "GENERAL ARRANGEMENT FOR INSTALLATION OF 11/0.430 KV, 100 KVA DISTRIBUTION S/S ON 9 M RAIL POLE (90 LB)",
    "date": "22.10.90",
    "scale": "1:30",
    "units": "ALL DIMENSION ARE IN MM.",
    "reproduced_from": "THIS DRG. REPRODUCED FROM DRG. NO. RE/SS/4 DT. 24.6.72 WITH REVISION.",
    "blocks": [
        {"t": "notes", "col": "L", "title": "NOTES:", "fs": 9.2, "lines": [
            "1. BASE SUPPORT OF THE TRANSFORMER SHALL BE SUITABLY FIXED SO THAT THE MINIMUM CLEARANCE OF THE H.T. TRANSFORMER BUSHING (TOP) FROM G.L. SHALL BE AS PER I.E. RULES.",
            "2. EARTHING ARRANGEMENT, ISOLATOR HANDLE, ISOLATOR ROD, L.T. CABLE, ETC. ARE NOT SHOWN.",
            "3. DETAILS OF M.S. CLAMPS ETC. ARE NOT SHOWN.",
            "4. THIS DRAWING REPRODUCED FROM DRG. NO. RE/SS/4 DT. 24.6.72 WITH REVISION.",
        ]},
        {"t": "table", "col": "R", "title": "DIMENSIONS CALLED OUT (mm)", "prop": [1.7, 1],
         "headers": ["ITEM", "DIMENSION (mm)"],
         "rows": [
             ["Overall pole height", "9000"],
             ["Top: 75 (top adopter) / 825 / 1050 / 1050 (cross-arm levels)", "75; 825; 1050; 1050"],
             ["Vertical distance (4500 section)", "4500"],
             ["Buried length below G.L. (base)", "1500 (below footing)"],
             ["Cross-arm bay spacing", "750 + 750"],
             ["Overall bay (pole centres)", "2100"],
             ["Footing width (each)", "500"],
             ["Concrete slab / padding", "100"],
             ["Offset to footing top", "250"],
         ]},
        {"t": "table", "col": "R", "title": "MAIN COMPONENTS (AS CALLED OUT)", "prop": [1.4, 1.6],
         "headers": ["COMPONENT", "SPECIFICATION"],
         "rows": [
             ["Top cross-arm", "M.S. I 75 x 40"],
             ["Cross-arm (2nd level)", "M.S. E 75 x 40"],
             ["Lower cross-arm", "M.S. L 65 x 65 x 6"],
             ["Lowest cross-arm (base level)", "M.S. I 100 x 50"],
             ["Lightning arrester", "11 KV L.A."],
             ["Isolator", "11 KV T.P.G.O. ISOLATOR"],
             ["Fuse unit", "11 KV FUSE UNIT"],
             ["Transformer", "11/0.430 KV, 100 KVA"],
             ["L.T. kiosk", "L.T. KIOSK (as shown)"],
             ["Footing", "CEMENT CONCRETE (1:3:6); PRECAST C.C. SLAB (1:3:6)"],
         ]},
    ],
    "flags": [
        {"id": "INC-062-1", "category": "Missing Detail", "severity": "Medium",
         "summary": "Note 2 states the earthing arrangement, isolator handle and rod, and LT cable are not shown; Note 3 says clamp details are not shown. The sheet is incomplete for construction without the referenced standards.",
         "printed": "NOT SHOWN (earthing, isolator handle/rod, LT cable, clamps)",
         "corrected": "Retained as printed; add cross-reference to earthing and clamp standards."},
    ],
})

# ---------------------------------------------------------------- Page 63 · RE/SS/49
CONFIGS.append({
    "page": 63,
    "drg_no": "RE/SS/49",
    "title": "M.S. BOX BRACKET ON P.C.C. POLE",
    "date": "29.6.90",
    "scale": "1:10",
    "units": "ALL DIMENSIONS ARE IN MM.",
    "reproduced_from": "THIS DRG. REPRODUCED FROM DRG. NO. RE/SS/49 DT. 30.11.82 WITH REVISIONS.",
    "blocks": [
        {"t": "notes", "col": "L", "title": "NOTE:", "fs": 9.2, "lines": [
            "1. FOR DETAILS OF POLE MOUNTED DIST. SUB-STN ON P.C.C. POLE, REFER DRG. NO. RE/SS/61 DT. 9.12.89 & RE/SS/62 DT. 22.12.89.",
            "2. FOR DETAILS OF CONDUCTOR FORMATION FOR LOW & MEDIUM VOLTAGE OVERHEAD LINE, REFER DRG. NO. RE/LF/50 DT. 2.11.89.",
            "3. FOR DETAILS OF 8.0M LONG P.C.C. POLE, REFER DRG. NO. RE/PCC/11B DT. 15.6.90.",
            "4. THIS DRAWING REPRODUCED FROM DRG. NO. RE/SS/49 DT. 30.11.82 WITH REVISIONS.",
        ]},
        {"t": "table", "col": "R", "title": "DIMENSIONS CALLED OUT (mm)", "prop": [1.7, 1],
         "headers": ["ITEM", "DIMENSION (mm)"],
         "rows": [
             ["Pole width (P.C.C. pole)", "100"],
             ["Top bracket to fixing (vertical)", "275"],
             ["Overall height of bracket", "1030"],
             ["Bottom bracket to fixing (vertical)", "70 / 100"],
             ["Overall bracket width", "1200"],
             ["Vertical D-iron spacing", "250 (x 4)"],
             ["Hole in D-iron clamp", "14 dia"],
         ]},
        {"t": "bom", "col": "R", "title": "BILL OF MATERIALS", "prop": [0.6, 3.5, 0.9, 1.3],
         "headers": ["MARK NO.", "ITEM AND SPECIFICATION", "QUANTITY", "REFERENCE"],
         "aligns": ["middle", "start", "middle", "middle"], "fs": 8.6,
         "rows": [
             ["1", "M.S. L 65 x 65 x 6 MM x 1570 MM LONG", "2 NOS", "AS SHOWN"],
             ["2", "M.S. L 65 x 65 x 6 MM x 1095 MM LONG", "1 NO", "-do-"],
             ["3", "M.S. L 50 x 50 x 6 MM x 1165 MM LONG (AS READ)", "1 NO", "-do-"],
             ["4", "D-IRON CLAMP", "AS REQD.", "RE/LF/38"],
             ["5", "M.S. CLAMP 65 x 6", "2 NOS", "AS REQD."],
             ["6", "M.S. HEX NUTS & BOLTS WITH STD WASHERS, M-12 x 30 MM LONG (AS READ)", "AS REQD.", "-"],
             ["7", "M.S. HEX NUTS & BOLTS WITH STD WASHERS, M-16 x 30 MM LONG (AS READ)", "4 NOS", "-"],
         ]},
    ],
    "flags": [
        {"id": "INC-063-1", "category": "Legibility - BOM", "severity": "Low",
         "summary": "Bolt lengths (Marks 6-7) and the L-section length (Mark 3) are partly illegible on the scan; the transcribed values are best reads.",
         "printed": "M-12 x 30 mm, M-16 x 30 mm, 1165 mm (as read)",
         "corrected": "Verify against original."},
        {"id": "INC-063-2", "category": "Cross-Sheet Reference", "severity": "Low",
         "summary": "Note 1 cites RE/SS/62 dated 22.12.89; that sheet is page 66 in this series. Cross-check the date and issue against page 66.",
         "printed": "RE/SS/62 DT. 22.12.89",
         "corrected": "Retained as printed."},
    ],
})

# ---------------------------------------------------------------- Page 64 · RE/SS/51
CONFIGS.append({
    "page": 64,
    "drg_no": "RE/SS/51",
    "title": "GENERAL ARRANGEMENT FOR INSTALLATION OF 11/0.430 KV, 100 KVA DISTRIBUTION SUB-STN ON 8 M P.C.C. 200 KG FOUR POLE STRUCTURE",
    "date": "27.7.90",
    "scale": "1:30",
    "units": "ALL DIMENSION ARE IN MM.",
    "reproduced_from": "THIS DRAWING SUPERSEDES DRG. NO. RE/SS/51 DT. 27.11.86.",
    "blocks": [
        {"t": "notes", "col": "L", "title": "NOTES:", "fs": 9.2, "lines": [
            "1. BASE SUPPORT OF THE TRANSFORMER SHALL BE SUITABLY FIXED SO THAT THE MINIMUM CLEARANCE OF THE H.T. TRANSFORMER BUSHING (TOP) FROM G.L. SHALL BE AS PER I.E. RULES.",
            "2. FIXING ARRANGEMENT OF KIOSK MAY BE MADE AT SITE.",
            "3. THE EARTHING ARRANGEMENT ARE NOT SHOWN.",
            "4. ISOLATOR HANDLE SUPPORT AND ROD SUPPORT ARE NOT SHOWN.",
            "5. THIS DRAWING SUPERSEDES DRAWING NO. RE/SS/51 DT. 27.11.86.",
        ]},
        {"t": "table", "col": "R", "title": "DIMENSIONS CALLED OUT (mm)", "prop": [1.7, 1],
         "headers": ["ITEM", "DIMENSION (mm)"],
         "rows": [
             ["Overall pole length", "8000"],
             ["Top adopter height / cross-arm levels", "1100; 750; 750; 900; 1050; 1050"],
             ["Overall bay (pole centres)", "2100"],
             ["Cross-arm bay spacing", "750 + 750"],
             ["Vertical distance (3100 section)", "3100"],
             ["Vertical distance (min., kiosk level)", "3700 (min.)"],
             ["Base spacing: 600 (min.) above G.L.", "600 (min.)"],
             ["Footing width", "500 each"],
             ["Concrete slab", "1100 (as read) / 100"],
         ]},
        {"t": "table", "col": "R", "title": "MAIN COMPONENTS (AS CALLED OUT)", "prop": [1.4, 1.6],
         "headers": ["COMPONENT", "SPECIFICATION"],
         "rows": [
             ["Top cross-arm", "75 x 40 M.S. E"],
             ["Cross-arm (lower)", "75 x 40 M.S. E"],
             ["Cross-arm (bracing)", "65 x 65 x 6 M.S. L"],
             ["Lightning arrester", "11 KV L.A."],
             ["Isolator", "11 KV T.P.G.O."],
             ["Fuse unit", "11 KV FUSE"],
             ["Base channel", "100 x 50 M.S. I"],
             ["Transformer", "11/0.430 KV, 100 KVA"],
             ["L.T. kiosk", "as shown"],
             ["Concrete", "PRECAST C.C. SLAB (1:3:6); aggregate Jhama khoa : earth = 60 : 40"],
         ]},
    ],
    "flags": [
        {"id": "INC-064-1", "category": "Missing Detail", "severity": "Medium",
         "summary": "Notes 2-4 state that the kiosk fixing, earthing arrangement and isolator handle/rod supports are not shown; the sheet cannot be built from alone.",
         "printed": "FIXING ARRANGEMENT ... MAY BE MADE AT SITE; EARTHING NOT SHOWN; ISOLATOR HANDLE/ROD SUPPORT NOT SHOWN",
         "corrected": "Retained as printed; add the referenced standards."},
        {"id": "INC-064-2", "category": "Dimension Legibility", "severity": "Low",
         "summary": "The concrete slab dimension ('1100' vs '100') and some of the level dimensions on the left-hand elevation are hard to read; values are best reads.",
         "printed": "Slab 1100 / 100 (as read)",
         "corrected": "Verify against original."},
    ],
})

# ---------------------------------------------------------------- Page 65 · RE/SS/61
CONFIGS.append({
    "page": 65,
    "drg_no": "RE/SS/61",
    "title": "GENERAL ARRANGEMENT FOR INSTALLATION OF 11/0.430 KV, 100 KVA DISTRIBUTION SUB STN. ON 9 METER, 400 KG. P.C.C. DOUBLE POLE STRUCTURE",
    "date": "9.12.89",
    "scale": "STATED ABOVE",
    "units": "ALL DIMENSION ARE IN MM.",
    "reproduced_from": "",
    "blocks": [
        {"t": "notes", "col": "L", "title": "NOTES:", "fs": 9.2, "lines": [
            "1. THE SIZES OF THE CLAMPS REQUIRED AT MARK NO. 5, 6, 8, 10 ARE NOT SHOWN IN THE DRAWING AS THE SAME MAY VARY AS PER HEIGHT OF THE TRANSFORMER, AND SIZE OF THE MAIN SWITCH / KIOSK.",
            "2. THE EARTHING ARRANGEMENT HAVE NOT BEEN SHOWN IN THE DRAWING.",
            "3. ISOLATOR HANDLE SUPPORT AND ROD SUPPORT ARE NOT SHOWN.",
        ]},
        {"t": "table", "col": "L", "title": "CLAMP DIMENSION SCHEDULE (mm)", "prop": [0.8, 1, 1],
         "headers": ["MARK NO.", "DIMENSION 'A' / 'B' / 'C' (mm)", "NOTE"],
         "rows": [
             ["1", "A = 225", "50 x 6 M.S. flat, 18 dia hole"],
             ["2", "A = 230", "as above"],
             ["3", "A = 245", "as above"],
             ["4", "A = 230", "as above"],
             ["5", "A = AS PER REQUIREMENT", "not shown (see note 1)"],
             ["6", "A = AS PER REQUIREMENT", "not shown (see note 1)"],
             ["7", "B = 235", "65 x 6 M.S. flat"],
             ["8", "B = AS PER REQUIREMENT", "not shown (see note 1)"],
             ["9", "B = 240", "65 x 6 M.S. flat"],
             ["10", "C = AS PER REQUIREMENT", "50 x 6 M.S. flat; not shown (see note 1)"],
         ]},
        {"t": "table", "col": "R", "title": "MAIN DIMENSIONS CALLED OUT (mm)", "prop": [1.7, 1],
         "headers": ["ITEM", "DIMENSION (mm)"],
         "rows": [
             ["Overall pole height", "9000"],
             ["Top adopter height (above pole top)", "75; 825; 1050; 1050; 4500"],
             ["Cross-arm bay spacing", "750 + 750"],
             ["Buried length below G.L.", "1500"],
             ["Pole footing (bottom) width", "600 (each), 100 / 600"],
             ["Overall pole top to fixing", "230"],
             ["Precast C.C. slab (1:3:6)", "410 x 600"],
         ]},
        {"t": "table", "col": "R", "title": "MAIN COMPONENTS (AS CALLED OUT)", "prop": [1.4, 1.6],
         "headers": ["COMPONENT", "SPECIFICATION"],
         "rows": [
             ["Cross-arm (top)", "75 x 40 M.S. C"],
             ["Cross-arm (lower)", "75 x 40 M.S. C"],
             ["Bracing / cross-arm", "65 x 65 x 6 L"],
             ["Base channel", "100 x 50 M.S. I"],
             ["Lower L-bracing", "65 x 65 x 6 L"],
             ["L.T. kiosk / main switch", "as shown"],
             ["Concrete", "C.C. (1:3:6)"],
         ]},
    ],
    "flags": [
        {"id": "INC-065-1", "category": "Missing Detail", "severity": "Medium",
         "summary": "Clamp sizes at Marks 5, 6, 8 and 10 are 'as per requirement' and not dimensioned; the earthing arrangement and the isolator handle/rod supports are also not shown.",
         "printed": "Marks 5, 6, 8, 10 - AS PER REQUIREMENT; earthing NOT SHOWN",
         "corrected": "Retained as printed; dimensions to be fixed for each installation."},
        {"id": "INC-065-2", "category": "Dimension Legibility", "severity": "Low",
         "summary": "Several clamp letters and the footing widths (600 / 410) are partly illegible; transcribed as read.",
         "printed": "Partly illegible",
         "corrected": "Verify against original."},
    ],
})


def main() -> None:
    os.chdir(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
    for cfg in CONFIGS:
        print("Built", cfg["page"], build_sheet(cfg))


if __name__ == "__main__":
    main()
