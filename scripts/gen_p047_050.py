"""Transcribed sheets for Pages 47-50 (RE/HT/57, 58, 59, 60)."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sheet_builder import build_sheet  # noqa: E402

CONFIGS = []

# ---------------------------------------------------------------- Page 47 · RE/HT/57
CONFIGS.append({
    "page": 47,
    "drg_no": "RE/HT/57",
    "title": "GENERAL ARRANGEMENT OF RAIL DOUBLE POLE SUPPORTS AT CORNER LOCATION FOR 33 KV OVERHEAD LINE",
    "date": "24.7.90",
    "scale": "1:20",
    "units": "ALL DIMENSIONS ARE IN MM (NOT TO SCALE).",
    "reproduced_from": "THIS DRG. REPRODUCED FROM DRG. NO. RE/HT/57 DATED 11.8.78 WITH REVISIONS.",
    "blocks": [
        {"t": "notes", "col": "L", "title": "A. LINE DEVIATION & DETAILS OF STAYS:", "fs": 8.9, "lines": [
            "1. STAY WIRE SIZE & SPECIFICATION: GALVANISED STEEL 7/4 MM, GR. 2, 70 KGF/MM^2, AS PER IS:2141-1979.",
            "2. STAY SET: REF. DRG. NO. RE/LF/3; MBL 7900 KG; STAY ROD SIZE 1.83 M LONG, 20 MM DIA; ONE SET PER STAY.",
            "3. MINIMUM PERMISSIBLE STAY ANGLE: 45 DEG.",
        ]},
        {"t": "table", "col": "L", "title": "4. NO. OF STAYS REQUIRED", "prop": [1.9, 1, 1, 1, 1, 1, 1, 1, 1, 1],
         "headers": ["CONDUCTOR SIZE", "100 SQ.MM", "", "", "80 SQ.MM", "", "", "50 SQ.MM", "", ""],
         "rows": [
             ["LINE DEVIATION (DEG)", "60", "45", "30", "60", "45", "30", "60", "45", "30"],
             ["NO. OF STAYS REQUIRED - 1. LINE STAY", "2x2", "2x2", "2x2", "2x2", "2x2", "2x2", "2x2", "2x2", "2x2"],
             ["II. RESULTANT STAY", "2", "2", "1", "2", "2", "1", "1", "1", "1"],
         ], "fs": 7.8},
        {"t": "bom", "col": "L", "title": "B. REFERENCE (BILL OF MATERIALS)", "prop": [0.8, 3.8, 1.1, 1.3],
         "headers": ["MARK NO.", "ITEM AND SPECIFICATION", "QUANTITY", "REFERENCE"],
         "aligns": ["middle", "start", "middle", "middle"], "fs": 8.4,
         "rows": [
             ["1", "[ 100 x 50, 3750 MM LONG", "2 NOS", "RE/HT/31"],
             ["2", "L 65 x 65 x 6, 2092 MM LONG", "2 NOS", "-do-"],
             ["3", "L 65 x 65 x 6, 3270 MM LONG", "2 NOS", "-do-"],
             ["4", "STAY CLAMPS 75 x 8 MM MS", "AS REQD.", "RE/HT/30"],
             ["5", "TIE PIECE 75 x 8 MM MS", "6 NOS", "RE/HT/31"],
             ["6", "BACK CLAMPS MS 75 x 8 MM", "4 NOS", "-do-"],
             ["7", "BARBED WIRE TYPE-B SIZE DESIGNATION 6", "(blank)", "(blank)"],
             ["-", "HEXAGONAL NUTS & BOLTS WITH STANDARD WASHERS:", "-", "-"],
             ["8", "20 MM DIA, 170 MM LONG", "4 NOS", "-"],
             ["9", "16 MM DIA, 50 MM LONG", "8 NOS", "-"],
             ["10", "16 MM DIA, 50 MM LONG", "1 NO", "-"],
             ["11", "ROOFING NUTS & BOLTS", "2 NOS", "-"],
             ["12", "16 MM DIA, 60 MM LONG", "AS REQD.", "-"],
         ]},
        {"t": "notes", "col": "R", "title": "NOTE:", "lines": [
            "1. FOR DETAILS OF M.S. RAIL, REFERENCE DRG. NO. RE/HT/50.",
            "2. FOR FURTHER DETAILS REFERENCE DRG. NO. RE/HT/55, 56 & 31.",
            "3. ALL DIMENSIONS ARE IN MM (NOT TO SCALE).",
            "4. THIS DRAWING IS REPRODUCED FROM THE DRAWING NO. RE/HT/57 DATED 11.8.78 WITH REVISIONS.",
        ]},
    ],
    "flags": [
        {"id": "INC-047-1", "category": "BOM Omission", "severity": "Medium",
         "summary": "Mark 7 (barbed wire, type B, size designation 6) has neither a quantity nor a reference entered.",
         "printed": "Mark 7 - quantity and reference blank",
         "corrected": "Retained as printed; quantity required (cf. RE/HT/55 Mark 3, RE/HT/60 Mark 5)."},
        {"id": "INC-047-2", "category": "Title / Rail Weight", "severity": "Low",
         "summary": "Title block legend reads '(49.61 KG/M)' for the rail; the rail used in this series (RE/HT/50, 90 R) is 44.61 kg/m. The legend is hard to read and may be a misprint of 44.61.",
         "printed": "GENERAL ARRANGEMENTS OF RAILS (49.61 KG/M)",
         "corrected": "Verify; 44.61 kg/m is the value used on RE/HT/50 and RE/HT/55."},
        {"id": "INC-047-3", "category": "BOM Duplicate Entry", "severity": "Low",
         "summary": "Marks 9 and 10 are both specified as 16 mm dia x 50 mm long, with quantities 8 nos and 1 no; confirm whether these are two distinct items or a repetition.",
         "printed": "Mark 9: 16 MM DIA, 50 MM LONG, 8 NOS; Mark 10: 16 MM DIA, 50 MM LONG, 1 NO",
         "corrected": "Retained as printed; confirm."},
    ],
})

# ---------------------------------------------------------------- Page 48 · RE/HT/58
CONFIGS.append({
    "page": 48,
    "drg_no": "RE/HT/58",
    "title": "DANGER NOTICE PLATE FOR 11 KV INSTALLATION",
    "date": "30-6-90",
    "scale": "FULL SIZE",
    "units": "ALL DIMENSIONS ARE IN MM.",
    "reproduced_from": "THIS DRG. REPRODUCED FROM DRG. NO. RE/HT/58 DATED 11-8-78 WITH REVISIONS.",
    "blocks": [
        {"t": "notes", "col": "L", "title": "N.B.:", "lines": [
            "THE PLATE SHALL BE MADE FROM M.S. AT LEAST 2 MM THICK AND VITREOUS ENAMELLED WHITE WITH LETTERING, FIGURES & THE CONVENTIONAL SKULL & BONES IN ENGLISH AND BLACK COLOUR ON THE FRONT SIDE. THE REAR SIDE OF THE PLATE SHALL ALSO BE ENAMELLED.",
        ]},
        {"t": "table", "col": "L", "title": "PLATE LAYOUT (AS DIMENSIONED ON DRAWING)", "prop": [2.2, 1],
         "headers": ["ITEM", "DIMENSION (mm)"],
         "rows": [
             ["Overall plate width", "250"],
             ["Overall plate height", "200"],
             ["Word 'Danger' (Hindi/Bengali) - width x height", "100 x 35"],
             ["Figures '11000' (English) - height / margin", "20 / 15, 65"],
             ["Skull & cross-bones - centre block", "60 wide; 15 margins"],
             ["Word 'Volts' (English) - block", "65 wide; 15 margin"],
             ["Bottom word 'Bipad' (Bengali 'Danger') - width x height", "100 x 35"],
             ["Corner fixing holes", "Not less than 6 mm dia G.I. bolt"],
         ]},
        {"t": "notes", "col": "R", "title": "NOTE:", "lines": [
            "1) THIS DRG. REPRODUCED FROM DRG. NO. RE/HT/58 DATED 11-8-78 WITH REVISIONS.",
            "2) ALL DIMENSIONS ARE IN MM.",
            "3) BIS: IS: 2551-1965.",
        ]},
    ],
    "flags": [],
})

# ---------------------------------------------------------------- Page 49 · RE/HT/59
CONFIGS.append({
    "page": 49,
    "drg_no": "RE/HT/59",
    "title": "PROTECTIVE GUARDING ACROSS THE SMALL ROADS FOR 11 KV O.H. LINE",
    "date": "9.8.90",
    "scale": "1:10",
    "units": "ALL DIMENSIONS ARE IN MM.",
    "reproduced_from": "THIS DRG. REPRODUCED FROM DRG. NO. RE/HT/59 DT. 25.8.78 WITH REVISIONS.",
    "blocks": [
        {"t": "bom", "col": "L", "title": "BILL OF MATERIALS PER CROSSING", "prop": [0.6, 3.6, 1.1, 1.4],
         "headers": ["SL. NO.", "ITEM AND SPECIFICATION", "QUANTITY", "REFERENCE"],
         "aligns": ["middle", "start", "middle", "middle"], "fs": 8.6,
         "rows": [
             ["1", "CROSS ARM L 65 x 65 x 6 MM, 1560 MM LONG", "2 NOS", "AS SHOWN"],
             ["2", "TIE PIECE M.S. FLAT 65 x 8 MM, 534 MM LONG", "4 NOS", "-do-"],
             ["3", "GUARD WIRE, 5 MM G.I. WIRE", "AS REQD.", "-"],
             ["4", "CROSS LACING 4 MM G.I. WIRE, 2 M LONG", "-do-", "-"],
             ["5", "DOUBLE ENDED EYE BOLT, 20 DIA", "4 NOS", "RE/LF/6, FIG-2"],
             ["6", "STAY SET AND STAY WIRE (Y-TYPE) 7/3.5 MM", "2 SETS", "RE/LF/3"],
             ["7", "G.I. THIMBLE, 20 MM", "2 NOS", "-"],
             ["-", "M.S. HEX NUTS & BOLTS WITH STD WASHERS:", "-", "-"],
             ["8", "20 MM DIA, 200 MM LONG", "2 NOS", "-"],
             ["9", "16 MM DIA, 200 MM LONG", "2 NOS", "-"],
             ["10", "12 MM DIA, 50 MM LONG", "4 NOS", "-"],
         ]},
        {"t": "notes", "col": "R", "title": "NOTES:", "fs": 8.9, "lines": [
            "1. NO. OF CROSS LACING TO SUIT THE REQUIREMENTS: CROSS LACINGS BE PROVIDED FOR THE WIDTH OF ROAD PLUS ONE EACH NEAR THE SUPPORT.",
            "2. STRUCTURES ON EITHER SIDE OF THE ROAD TO BE EARTHED.",
            "3. CROSSING ANGLE SHOULD NOT BE LESS THAN 60 DEG.",
            "4. ITEMS NOT MENTIONED, BUT SHOWN IN THE DRAWINGS ARE AS PER DRG. NO. [REF. PARTLY ILLEGIBLE].",
            "5. MINIMUM CLEARANCE FROM THE LOWEST LEVEL OF THE CRADLE GUARD TO THE HIGHEST LEVEL OF THE ROAD SHOULD BE AS PER I.E. RULE.",
            "6. THIS DRG. IS REPRODUCED FROM DRG. NO. RE/HT/59 DT. 25.8.78 WITH REVISIONS.",
            "7. ALL DIMENSIONS ARE IN MM.",
        ]},
    ],
    "flags": [
        {"id": "INC-049-1", "category": "Cross-Reference Legibility", "severity": "Low",
         "summary": "Note 4 cites a drawing number for 'items not mentioned' that is partly illegible on the scan; the cross-reference cannot be confirmed.",
         "printed": "ITEMS NOT MENTIONED ... AS PER DRG. NO. [illegible]",
         "corrected": "Retained as printed; verify the reference."},
        {"id": "INC-049-2", "category": "BOM Omission", "severity": "Low",
         "summary": "Guard wire (Mark 3) and cross lacing (Mark 4) have quantities given only as 'as reqd' / '-do-'; actual quantities per crossing are not stated.",
         "printed": "Mark 3: AS REQD.; Mark 4: -DO-",
         "corrected": "Retained as printed; quantities to be fixed per crossing."},
    ],
})

# ---------------------------------------------------------------- Page 50 · RE/HT/60
CONFIGS.append({
    "page": 50,
    "drg_no": "RE/HT/60",
    "title": "EARTH WIRE ARRANGEMENT FOR 33 KV O.H. LINE AT TANGENT LOCATION",
    "date": "8.9.90",
    "scale": "1:20",
    "units": "ALL DIMENSIONS ARE IN MM.",
    "reproduced_from": "THIS DRG. REPRODUCED FROM DRG. NO. RE/HT/60 DATED 7.10.80 WITH REVISIONS.",
    "blocks": [
        {"t": "table", "col": "L", "title": "A. SPECIFICATIONS OF RAIL POLE", "prop": [1.2, 1, 1.6, 1, 1.4],
         "headers": ["REF.", "HT. OF POLE", "DIMENSION", "WT./M", "YIELD STRESS"],
         "rows": [["INDIAN RAILWAY SPECIFICATIONS", "10 M", "REF. RE/HT/50", "44.61 KG/M", "3512 KG/CM^2"]]},
        {"t": "table", "col": "L", "title": "B. PERMISSIBLE MAXIMUM SPAN FOR 33 KV LINE ON RAIL POLE (FACTOR OF SAFETY = 1.5)",
         "prop": [1.4, 1, 1, 1, 1, 1, 1],
         "headers": ["HEIGHT OF POLE", "9 M: 100", "9 M: 80", "9 M: 50", "10 M: 100 / 80 / 50", "11 M: 100", "11 M: 80 / 50"],
         "rows": [["MAX. PERMISSIBLE SPAN (m)", "137", "154", "165", "125 / 128 / 130", "118", "132 / 155"]],
         "fs": 8.2},
        {"t": "notes", "col": "L", "title": "C-E. OTHER PARTICULARS:", "lines": [
            "C. LINE DEVIATION: NIL.",
            "D. SIZE OF EARTH WIRE: GALVANISED STAY WIRE, GRADE 3, 7/2.00 MM, MINIMUM BREAKING LOAD 2290 KGF.",
            "E. FOR DETAILS OF FOUNDATION, REFER DRG. NO. RE/HT/55.",
        ]},
        {"t": "bom", "col": "R", "title": "F. REFERENCE (BILL OF MATERIALS)", "prop": [0.7, 3.2, 1, 1.5],
         "headers": ["MARKING NO.", "ITEM AND SPECIFICATION", "QUANTITY", "REFERENCE"],
         "aligns": ["middle", "start", "middle", "middle"], "fs": 8.6,
         "rows": [
             ["1", "ZIG ZAG BRACKET (i)(ii)(iii)(iv) 75 x 75 x 8 R/L", "1 SET", "AS SHOWN"],
             ["2", "TOP ADOPTER 75 x 40 C", "1 NO", "AS SHOWN"],
             ["3", "C.I. REEL", "1 NO", "AS SHOWN"],
             ["4", "C.I. PACKING PIECE", "3 NOS", "RE/HT/30"],
             ["5", "BARBED WIRE TYPE-B, IS:278/1978, SIZE 6", "0.8 KG", "RE/HT/55"],
             ["6", "EARTHING SET", "1 NO", "RE/LF/31"],
             ["-", "HEXAGONAL NUTS & BOLTS WITH STANDARD WASHERS:", "-", "-"],
             ["7", "16 MM DIA, 110 MM LONG", "5 NOS", "-"],
             ["8", "12 MM DIA, 50 MM LONG", "4 NOS", "1 NO FOR EARTHING (as read)"],
             ["9", "16 MM DIA, 150 MM LONG", "1 NO", "-"],
         ]},
        {"t": "notes", "col": "R", "title": "NOTE:", "lines": [
            "1. THIS DRG. REPRODUCED FROM DRG. NO. RE/HT/60 DATED 7.10.80 WITH REVISIONS.",
            "2. ALL DIMENSIONS ARE IN MM.",
        ]},
    ],
    "flags": [
        {"id": "INC-050-1", "category": "Cross-Sheet Span Conflict", "severity": "Medium",
         "summary": "Both RE/HT/55 (page 45) and this sheet state FoS 1.5 for 33 kV on 10 m rail poles, but the 100 sq.mm permissible spans differ: 9 m = 137 m here vs 148 m on RE/HT/55; 10 m = 125 m here vs 148 m on RE/HT/55. Reconcile the span tables.",
         "printed": "9 M/100 SQ.MM = 137 m (RE/HT/60) vs 148 m (RE/HT/55)",
         "corrected": "Retained both as printed; reconcile against the design basis."},
        {"id": "INC-050-2", "category": "Terminology", "severity": "Low",
         "summary": "Item D describes the earth wire as a 'galvanised stay wire, grade 3, 7/2.00 mm'; a stay-wire designation is used for an earth conductor here, which should be confirmed.",
         "printed": "SIZE OF EARTH WIRE: GALVANIZED STAY WIRE, GRADE 3, 7/2.00 MM",
         "corrected": "Retained as printed; confirm wire designation."},
        {"id": "INC-050-3", "category": "Legibility - BOM Reference", "severity": "Low",
         "summary": "Reference for Mark 8 ('1 NO FOR EARTHING') and the size of Mark 1 (75 x 75 x 8) are partly illegible on the scan.",
         "printed": "Mark 8 reference partly illegible; Mark 1 size partly illegible",
         "corrected": "Best reading retained; verify."},
    ],
})


def main() -> None:
    os.chdir(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
    for cfg in CONFIGS:
        print("Built", cfg["page"], build_sheet(cfg))


if __name__ == "__main__":
    main()
