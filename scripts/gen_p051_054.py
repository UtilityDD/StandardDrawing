"""Transcribed sheets for Pages 51-54 (RE/HT/64, 65, 66 and RE/PCC/3A).

RE/HT/64-66 are dimensioned in feet/inches as printed; values are kept in the original units.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sheet_builder import build_sheet  # noqa: E402

CONFIGS = []

# ---------------------------------------------------------------- Page 51 · RE/HT/64
CONFIGS.append({
    "page": 51,
    "drg_no": "RE/HT/64",
    "title": "33 KV DOUBLE CIRCUIT LINE DOUBLE RAIL STRUCTURE FOR ST. RUN UP TO 3 DEG.",
    "date": "17-8-90",
    "scale": "1/4\" = 1'-0\"",
    "units": "DIMENSIONS IN FEET-INCHES (AS PRINTED).",
    "reproduced_from": "THIS DRG. REPRODUCED FROM DRG. NO. AX/205 DATED 21-7-79 WITH REVISION.",
    "blocks": [
        {"t": "table", "col": "L", "title": "PRINCIPAL DIMENSIONS (AS PRINTED)", "prop": [2.4, 1.4],
         "headers": ["ITEM", "DIMENSION"],
         "rows": [
             ["Overall height of pole (ground line to top)", "25'-9\""],
             ["Pole height above ground: upper section", "8'-0\""],
             ["Pole height: middle section", "9'-0\""],
             ["Pole below ground line (footing)", "6'-0\""],
             ["Cross-arm spacing (upper to middle)", "5'-5\" / 4'-0\""],
             ["Cross-arm spacing (middle to lower)", "4'-0\""],
             ["Cross-arm width at pole", "3'-0\""],
             ["Cross-arm offset (ends)", "2'-6\""],
             ["Top adopter / E.W. height", "4'-3\" ; 4 1/2\" ; 2'-1/8\""],
             ["Footing width", "2'-0\""],
             ["Cement concrete padding", "6\" cement concrete"],
             ["Ground line to base of footing", "6\""],
         ]},
        {"t": "notes", "col": "R", "title": "NOTE:", "lines": [
            "1. THIS DRG. REPRODUCED FROM DRG. NO. AX/205 DATED 21-7-79 WITH REVISION.",
            "2. FOR DETAILS SEE DRG. NO. HT/65 & 66.",
        ]},
        {"t": "notes", "col": "R", "title": "CALLOUTS:", "lines": [
            "1 - Cross-arm assembly (details: RE/HT/65, Pt. 1).",
            "2 - E.W. bracket / earth-wire top fitting (details: RE/HT/65, Pt. 2).",
            "Barbed wire anti-climbing device on the 8'-0\" length above footing; danger plate fixed on the cross-bracing level.",
        ]},
    ],
    "flags": [
        {"id": "INC-051-1", "category": "Units Mixing", "severity": "Low",
         "summary": "This sheet and RE/HT/65-66 are dimensioned in feet/inches while the rest of the series is in mm. Conversions are not stated, so the sheet cannot be checked directly against metric drawings.",
         "printed": "Dimensions in feet-inches (e.g. 25'-9\", 8'-0\")",
         "corrected": "Values retained as printed; no conversion applied."},
    ],
})

# ---------------------------------------------------------------- Page 52 · RE/HT/65
CONFIGS.append({
    "page": 52,
    "drg_no": "RE/HT/65",
    "title": "DETAILS OF CROSS ARM & E.W. BRACKET FOR 33 KV DOUBLE CIRCUIT SUPPORTING STRUCTURE",
    "date": "18-8-90",
    "scale": "3/4\" = 1'-0\"",
    "units": "DIMENSIONS IN FEET-INCHES (AS PRINTED).",
    "reproduced_from": "THIS DRG. REPRODUCED FROM DRG. NO. AX/206 DATED 27-7-79 WITH REVISIONS.",
    "blocks": [
        {"t": "table", "col": "L", "title": "PT. NO. 1 - 4\" x 2\" x 1/4\" R.S.C. CROSS ARM", "prop": [2.2, 1.6],
         "headers": ["ITEM", "DIMENSION (AS PRINTED)"],
         "rows": [
             ["Overall length of cross arm", "8'-6\""],
             ["Centre spacing of rail pole fixing", "3'-0\""],
             ["Overall depth / height", "1'-9\""],
             ["End hole dia (both ends)", "15/16\" dia"],
             ["Rail pole bolt spacing", "9\" each side; 10\" end"],
             ["Bolt: 3/4\" dia x 2\" long hex bolt & nut", "Fixing bolt"],
             ["Bolt: 5/8\" x 2 7/8\" long sq. head bolt, hex nut", "Holding C.I. packing piece"],
             ["Angle of splay arms", "45 deg"],
         ]},
        {"t": "table", "col": "R", "title": "PT. NO. 2 - E.W. BRACKET (AS PRINTED)", "prop": [2.2, 1.6],
         "headers": ["ITEM", "DIMENSION (AS PRINTED)"],
         "rows": [
             ["Members", "2 1/2\" x 2 1/2\" x 1/4\" L, 2 1/2\" long; 3\" x 3\" x 1/4\" L"],
             ["Overall width / centre spacing", "3'-0\""],
             ["Overall height", "2'-2 1/8\""],
             ["Holes", "11/16\" dia (4 nos.)"],
             ["Fixing bolts", "3/4\" dia x 4\" long hex bolt & nut; 5/8\" dia x 1 3/4\" long hex bolt & nut"],
             ["C.I. reel for E.W.", "See RE/LF/10 (fig.)"],
         ]},
        {"t": "notes", "col": "R", "title": "NOTE:", "lines": [
            "1. THIS DRG. REPRODUCED FROM DRG. NO. AX/206 DATED 27-7-79 WITH REVISIONS.",
            "2. M.S. CLAMP: FOR DETAILS SEE DRG. NO. RE/LF/10 FIG-1.",
            "3. C.I. PACKING PIECE: FOR DETAILS SEE DRG. NO. RE/LF/10 DT 12.6.90, FIG-2.",
        ]},
    ],
    "flags": [
        {"id": "INC-052-1", "category": "Dimension Legibility", "severity": "Low",
         "summary": "End-section dimension of the cross arm ('4\" x 0\" x 1/4\"') and the outer splay dimensions are partly illegible on the scan; transcribed as best read.",
         "printed": "4\" x 0 x 1/4\" (partly legible)",
         "corrected": "Verify against the original sheet."},
    ],
})

# ---------------------------------------------------------------- Page 53 · RE/HT/66
CONFIGS.append({
    "page": 53,
    "drg_no": "RE/HT/66",
    "title": "DETAILS OF CROSS BRACING FOR DOUBLE CIRCUIT SUPPORTING STRUCTURE",
    "date": "24-8-90",
    "scale": "3/4\" = 1'-0\"",
    "units": "DIMENSIONS IN FEET-INCHES (AS PRINTED).",
    "reproduced_from": "THIS DRG. REPRODUCED FROM DRG. NO. AX/207 DATED 1.8.79 WITH REVISIONS.",
    "blocks": [
        {"t": "table", "col": "L", "title": "PT. NO. 1 - F.I. CROSS BRACING", "prop": [2.2, 1.6],
         "headers": ["ITEM", "DIMENSION (AS PRINTED)"],
         "rows": [
             ["Length of F.I. cross brace (overall)", "8'-4\""],
             ["End offset, top and bottom", "4\""],
             ["End hole dia", "11/16\" dia"],
             ["Clamp spacing (M.S. clamps)", "9\" each side"],
             ["Cross-arm angle", "2 x 2 x 1/4\" L, 3'-0\" c/c"],
             ["Overall width", "3'-11 1/2\""],
             ["Bracing height (between cross members)", "8'-0\""],
             ["Bottom fixing bolt", "5/8\" dia x 2\" long hex bolt & nut"],
         ]},
        {"t": "notes", "col": "R", "title": "NOTE:", "lines": [
            "1. THIS DRG. REPRODUCED FROM DRG. NO. AX/207 DATED 1.8.79 WITH REVISIONS.",
            "2. FOR GENERAL ARRANGEMENT SEE DRG. NO. HT/64.",
            "3. FOR DETAIL SEE DRG. NO. RE/LF/10, FIG-1.",
        ]},
    ],
    "flags": [],
})

# ---------------------------------------------------------------- Page 54 · RE/PCC/3A
CONFIGS.append({
    "page": 54,
    "drg_no": "RE/PCC/3A",
    "title": "INTERMEDIATE SECTION D.P. USING 8 M (200 KG) P.C.C. POLE, 11 KV O.H. LINE",
    "date": "1.1.90",
    "scale": "STATED ABOVE",
    "units": "ALL DIMENSIONS ARE IN MM.",
    "reproduced_from": "THIS DRAWING SUPERSEDES DRG. NO. RE/PCC/3A DT. 30.9.88.",
    "blocks": [
        {"t": "table", "col": "L", "title": "PRINCIPAL DIMENSIONS (mm)", "prop": [2.2, 1.6],
         "headers": ["ITEM", "DIMENSION (mm)"],
         "rows": [
             ["Pole length (overall)", "8000"],
             ["Spacing of cross-arm / bracing levels (3 x)", "2100 each"],
             ["Ground-line to pole base (buried length)", "1500"],
             ["Cross-arm bay spacing (outer / centre)", "450 / 600 / 600 / 450, end 75"],
             ["Cross-arm top to top of pole", "200; 40"],
             ["Base footing (width / bearing)", "500 each; 1200 between centres"],
             ["Clamp 'A' (65 x 6 flat, 100 x 155 body)", "22 dia hole; 35 / 20 offsets"],
             ["Strap detail (240 x 65, holes 100 / 100)", "18 dia hole; 20 end offset"],
             ["Clamp 'C' (50 x 6 flat), body 170", "18 dia hole"],
             ["Clamp 'D' (50 x 6 flat), body 200", "18 dia hole"],
             ["Cross bracing angle", "50 x 50 x 6 M.S. angle"],
             ["Channel (cross-arm)", "75 x 40 M.S. channel"],
         ]},
        {"t": "table", "col": "R", "title": "4. NUMBER OF STAYS REQUIRED", "prop": [1.8, 1, 1, 1, 1, 1, 1],
         "headers": ["SIZE OF POWER CONDUCTOR", "3 x 30 SQ.MM ACSR: NIL", "3x30: UP TO 30 DEG", "3x30: ABOVE 30 TO 60 DEG",
                     "3 x 50 SQ.MM ACSR: NIL", "3x50: UP TO 30 DEG", "3x50: ABOVE 30 TO 60 DEG"],
         "rows": [
             ["RESULTANT STAYS", "-", "1", "1", "-", "1", "2"],
             ["LINE STAYS", "-", "-", "2 x 2", "2 x 2", "2 x 2", "2 x 2"],
             ["Y STAYS", "1 x 2", "1 x 2", "-", "-", "-", "-"],
         ], "fs": 7.8},
        {"t": "notes", "col": "R", "title": "NOTES:", "lines": [
            "1. THE CONDUCTOR USED: 3 NO. 30 SQ.MM ACSR OR 3 NO. 50 SQ.MM ACSR.",
            "2. THE SIZE OF STAY WIRE: 7/3.15 MM (UTS 3626 KG); THE SIZE OF STAY-SET 1.83 M LONG, 20 MM DIA.",
            "3. MINIMUM PERMISSIBLE STAY ANGLE: 45 DEG.",
            "4. NUMBER OF STAYS REQUIRED: AS PER TABLE ABOVE.",
            "5. EARTHING ARRANGEMENT NOT SHOWN IN THE DRAWING.",
            "6. THIS DRAWING SUPERSEDES DRG. NO. RE/PCC/3A, DT. 30.9.88.",
        ]},
    ],
    "flags": [
        {"id": "INC-054-1", "category": "Missing Detail", "severity": "Medium",
         "summary": "Note 5 states the earthing arrangement is not shown in the drawing, whereas the other 11 kV and 33 kV sheets in this series refer to earth electrode / earthing sets (e.g. RE/LF/31). The earthing reference should be added.",
         "printed": "EARTHING ARRANGEMENT NOT SHOWN IN THE DRAWING.",
         "corrected": "Retained as printed; cross-reference to earthing standard required."},
        {"id": "INC-054-2", "category": "Stay Table Legibility", "severity": "Low",
         "summary": "The stay table column for 3 x 50 sq.mm 'Nil' deviation and the Y-stay row are partly illegible; transcribed as best read.",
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
