"""Transcribed sheets for Pages 55-58 (RE/PCC/11B, 15, 16, 27)."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sheet_builder import build_sheet  # noqa: E402

CONFIGS = []

# ---------------------------------------------------------------- Page 55 · RE/PCC/11B
CONFIGS.append({
    "page": 55,
    "drg_no": "RE/PCC/11B",
    "title": "REVISED EARTHING ARRANGEMENT FOR 8.0 M LONG P.C.C. POLE",
    "date": "15.6.90",
    "scale": "N.T.S.",
    "units": "ALL DIMENSIONS ARE IN MM.",
    "reproduced_from": "THIS DRG. REPRODUCED FROM DRG. NO. RE/PCC/11B DATED 4.6.86 WITH REVISIONS.",
    "blocks": [
        {"t": "notes", "col": "L", "title": "NOTES:", "fs": 9.0, "lines": [
            "1. WORKING LOAD 200 KG ACTING AT 600 MM BELOW THE TOP OF THE POLE.",
            "2. MINIMUM FACTOR OF SAFETY = 2.5.",
            "3. DEPTH OF PLANTING BELOW G.L. = 1500 MM.",
            "4. QUALITY OF CONCRETE: 6000 P.S.I. CUBE CRUSHING STRENGTH ON 150 MM CUBE AT 28 DAYS (ZM 423 DAYS).",
            "5. HT WIRE USED: 15 NOS. 4 MM DIA HAVING A MIN. U.T.S. OF 175 KG/MM^2 AS PER IS 1343-1980.",
            "6. PRETENSION TO BE APPLIED: 4 MM DIA HT WIRE = 1758 KG; PRETENSION APPLIED 5 MM DIA HT WIRE = 2435 KG.",
            "7. 3/4\" (20 MM) THICK CAPPING WITH 1:2 CEMENT MORTAR TO BE PROVIDED AT THE END OF THE POLE.",
            "8. 6 MM M.S. ROUNDS OR 4 MM DIA HT WIRE STIRRUPS ARE TO BE PLACED @ 150 MM C/C FOR THE DISTANCES OF 600 MM FROM THE TOP & FROM THE BOTTOM; IN REMAINING CENTRAL POSITION ANOTHER 4 NOS. STIRRUPS SHALL BE PLACED EQUALLY SPACED.",
            "9. THIS DRG. REPRODUCED FROM DRG. NO. RE/PCC/11B DATED 4.6.86 WITH REVISIONS.",
        ]},
        {"t": "notes", "col": "R", "title": "TYPE NOTES:", "fs": 9.0, "lines": [
            "1. TYPE 'A' IS FOR MANUFACTURING THE PCC POLES WITH 5 MM DIA HT WIRES.",
            "2. TYPE 'B' IS FOR MANUFACTURING THE PCC POLES WITH 4 MM DIA HT WIRES.",
            "3. EITHER OF THE TWO TYPES 'A' OR 'B' CAN BE EMPLOYED.",
            "ALL DIMENSIONS ARE IN MM.",
        ]},
        {"t": "table", "col": "R", "title": "SECTION DIMENSIONS (AS PRINTED, mm)", "prop": [1.6, 1, 1],
         "headers": ["ITEM", "TYPE A", "TYPE B"],
         "rows": [
             ["Top section width", "150", "150"],
             ["Top section depth", "100", "100"],
             ["Section at G.L. (width x depth)", "256 x 100", "256 x 130"],
             ["Bottom section width x depth", "280 x 100", "280 x 100"],
             ["Earthing wire (both types)", "6 SWG G.I. WIRE", "6 SWG G.I. WIRE"],
             ["Overall pole length", "8000", "8000"],
             ["Buried length below G.L.", "1500", "1500"],
         ]},
    ],
    "flags": [
        {"id": "INC-055-1", "category": "Pretension Ratio Check", "severity": "Low",
         "summary": "Note 6 gives pretension 1758 kg for 4 mm HT wire (about 80 % of UTS at 175 kg/mm^2 = 2199 kg) but 2435 kg for 5 mm HT wire (about 71 % of UTS = 3436 kg). The two pretension values are not on the same basis; verify the 5 mm figure.",
         "printed": "4 mm = 1758 kg; 5 mm = 2435 kg",
         "corrected": "Retained as printed; verify against IS 1343 pretension practice."},
    ],
})

# ---------------------------------------------------------------- Page 56 · RE/PCC/15
CONFIGS.append({
    "page": 56,
    "drg_no": "RE/PCC/15",
    "title": "GENERAL ARRANGEMENT OF P.C.C. POLE (8.0 M LONG, W.L. 200 KG) FOR 11 KV O.H. LINES AT TANGENT LOCATION",
    "date": "13.1.88",
    "scale": "1:20",
    "units": "ALL DIMENSIONS ARE IN MM.",
    "reproduced_from": "THIS DRAWING SUPERSEDES DRG. NO. RE/PCC/15 DT. 27.1.82.",
    "blocks": [
        {"t": "table", "col": "L", "title": "B. PERMISSIBLE MAXIMUM SPAN FOR 11 KV O.H. LINES (FACTOR OF SAFETY = 2.5, WIND ZONE 100 KG/M^2)",
         "prop": [2.2, 1, 1],
         "headers": ["CONDUCTOR SIZE ACSR (sq.mm nom. Al area)", "30", "50"],
         "rows": [["MAX. PERMISSIBLE SPAN (m)", "95", "73.5"]]},
        {"t": "notes", "col": "L", "title": "A. SPECIFICATION OF P.C.C. POLE: REF. DRG. NO. RE/PCC/11B.", "lines": [
            "C. LINE DEVIATION: NIL.",
        ]},
        {"t": "bom", "col": "R", "title": "D. REFERENCE (BILL OF MATERIALS)", "prop": [0.8, 3.2, 0.9, 1.4],
         "headers": ["MARKING NO.", "ITEM AND SPECIFICATIONS", "QUANTITY", "REFERENCE"],
         "aligns": ["middle", "start", "middle", "middle"], "fs": 8.6,
         "rows": [
             ["1", "'V' BRACKET: 75 x 40 C", "1 NO", "RE/LF/44"],
             ["2", "TOP ADOPTER: 75 x 40 C", "1 NO", "RE/LF/44"],
             ["3", "BARBED WIRE TYPE-B SIZE DESIGNATION 6", "-", "IS 278/1978"],
             ["4", "M.S. CLAMP 65 x 6", "1 NO", "AS SHOWN"],
             ["5", "M.S. CLAMP 65 x 6", "1 NO", "AS SHOWN"],
             ["6", "EARTHING SET", "1 NO", "RE/LF/31"],
             ["7", "HEX NUTS & BOLTS WITH STD WASHERS: 20 MM DIA, 75 MM LONG", "4 NOS", "-"],
         ]},
        {"t": "notes", "col": "R", "title": "NOTE:", "lines": [
            "1) ALL DIMENSIONS ARE IN MM.",
            "2) THIS DRAWING SUPERSEDES DRG. NO. RE/PCC/15 DT. 27.1.82.",
        ]},
    ],
    "flags": [
        {"id": "INC-056-1", "category": "BOM Omission", "severity": "Medium",
         "summary": "Mark 3 (barbed wire, IS 278/1978) has no quantity entered ('-').",
         "printed": "Mark 3 - quantity '-'",
         "corrected": "Retained as printed; quantity required."},
    ],
})

# ---------------------------------------------------------------- Page 57 · RE/PCC/16
CONFIGS.append({
    "page": 57,
    "drg_no": "RE/PCC/16",
    "title": "CROSSING ARRANGEMENT WITH P.C.C. POLE (8.0 M LONG W.L. 200 KG) WITH EXTN. FOR 11 KV OVERHEAD LINES",
    "date": "22.6.90",
    "scale": "1:20",
    "units": "ALL DIMENSIONS ARE IN MM.",
    "reproduced_from": "THIS DRG. REPRODUCED FROM DRG. NO. RE/PCC/16 DT. 23.5.79 WITH REVISIONS.",
    "blocks": [
        {"t": "table", "col": "L", "title": "B. PERMISSIBLE MAXIMUM WIND SPAN FOR 11 KV O.H. LINES (FACTOR OF SAFETY = 2.5)", "prop": [1.3, 1, 1, 1],
         "headers": ["EXTN. CHANNEL CUM TOP ADOPTOR (m)", "HEIGHT OF CRADLE GUARD FROM G.L. (m)", "30 SQ.MM ACSR (AL AREA) - SPAN (m)", "50 SQ.MM ACSR (AL AREA) - SPAN (m)"],
         "rows": [
             ["1.381", "6.0", "55", "46"],
             ["1.881", "6.5", "50", "42"],
             ["2.381", "7.0", "46", "38"],
             ["2.881", "7.5", "42", "35"],
             ["3.381", "8.0", "38", "32"],
         ]},
        {"t": "notes", "col": "L", "title": "A. SPECIFICATION OF P.C.C. POLE: REF. DRG. NO. RE/PCC/11B.", "lines": [
            "C. LINE DEVIATION: NIL.",
        ]},
        {"t": "bom", "col": "R", "title": "D. REFERENCE (BILL OF MATERIALS)", "prop": [0.7, 3.2, 0.9, 1.6],
         "headers": ["MARKING NO.", "ITEM AND SPECIFICATION", "QTY.", "REFERENCE"],
         "aligns": ["middle", "start", "middle", "middle"], "fs": 8.0,
         "rows": [
             ["1", "V-BRACKET 75 x 40 C", "1 NO", "AS SHOWN"],
             ["2", "EXTN. CHANNEL CUM TOP ADOPTOR 100 x 50 C", "1 NO", "-"],
             ["3", "BARBED WIRE TYPE-B, IS 278/1969, SIZE 6", "-", "NOT SHOWN"],
             ["4", "M.S. CLAMP 65 x 6 MM", "1 NO", "AS SHOWN"],
             ["5", "M.S. CLAMP 65 x 6 MM", "1 NO", "-"],
             ["6", "EARTHING SET", "1 NO", "RE/LF/31"],
             ["7", "TIE PIECE 65 x 6, 480 MM LONG", "2 NOS", "AS SHOWN"],
             ["8", "GUARD WIRE 5 MM G.I. WIRE", "AS REQD.", "NOT SHOWN"],
             ["9", "CROSS LACING 4 MM G.I. WIRE, 2.8 M LONG", "AS REQD.", "RE/HT/59 (as read)"],
             ["10", "DOUBLE ENDED EYE BOLT 20 MM DIA", "2 NOS", "RE/LF/6 FIG-2 (as read); NOT SHOWN"],
             ["11", "CRADLE GUARD CHANNEL 75 x 40 x 2.35 MM LG", "1 NO", "-"],
             ["12", "STAY SET & STAY WIRE (Y-TYPE) 7/3.15 MM", "1 SET", "RE/HT/55 (as read)"],
             ["-", "M.S. HEX NUTS & BOLTS WITH STD WASHERS:", "-", "-"],
             ["13", "20 MM DIA, 75 MM LONG", "4 NOS", "NOT SHOWN"],
             ["14", "20 MM DIA, 50 MM LONG", "4 NOS", "-"],
             ["15", "16 MM DIA, 50 MM LONG", "4 NOS", "-"],
         ]},
        {"t": "notes", "col": "R", "title": "NOTE:", "lines": [
            "N.B. THIS DRG. REPRODUCED FROM DRG. NO. RE/PCC/16 DT. 23.5.79 WITH REVISIONS.",
            "ALL DIMENSIONS ARE IN MM.",
        ]},
    ],
    "flags": [
        {"id": "INC-057-1", "category": "BOM Omission", "severity": "Medium",
         "summary": "Mark 3 (barbed wire) has no quantity; Marks 3, 8 and 13 are marked 'NOT SHOWN' in the reference column, so their source drawing is not identified.",
         "printed": "Mark 3 qty '-', Marks 3, 8, 13 reference 'NOT SHOWN'",
         "corrected": "Retained as printed; quantities and references required."},
        {"id": "INC-057-2", "category": "Legibility - Reference Numbers", "severity": "Low",
         "summary": "Several reference numbers in the BOM (Marks 9, 10, 12) and the IS number for Mark 3 (IS 278/1969 vs IS 278/1978 on other sheets) are partly illegible or inconsistent.",
         "printed": "IS 278/1969 (Mark 3); RE/HT/59, RE/LF/6, RE/HT/55 (as read)",
         "corrected": "Verify; other sheets cite IS 278/1978."},
    ],
})

# ---------------------------------------------------------------- Page 58 · RE/PCC/27
CONFIGS.append({
    "page": 58,
    "drg_no": "RE/PCC/27",
    "title": "DETAILS OF 9 MTR. x 400 KG SOLID P.C.C. POLE",
    "date": "(ILLEGIBLE ON SCAN)",
    "scale": "AS STATED",
    "units": "ALL DIMENSIONS ARE IN MM.",
    "reproduced_from": "",
    "blocks": [
        {"t": "notes", "col": "L", "title": "NOTE:", "fs": 9.0, "lines": [
            "1. WORKING LOAD 400 KG ACTING AT 600 MM BELOW THE TOP OF THE POLE.",
            "2. FACTOR OF SAFETY = 2.0 AS ADOPTED BY R.E.C.",
            "3. DEPTH OF PLANTING BELOW G.L. = 1500 MM.",
            "4. HT WIRE USED: 20 NOS. 4 MM DIA HAVING A MINIMUM U.T.S. OF 175 KG/MM^2 AS PER IS 1343-1980.",
            "5. PRETENSION TO BE APPLIED: 4 MM DIA HT WIRE = 1758 KG.",
            "6. 20 MM THICK CAPPING WITH 1:2 CEMENT MORTAR & 5 COAT BLACK JAPAN BITUMEN PAINT TO BE PROVIDED AT THE END OF THE POLE.",
            "7. 6 MM M.S. ROUND OR 4 MM DIA HT WIRE STIRRUPS ARE TO BE PLACED @ 150 MM C/C FOR THE DISTANCES OF 600 MM FROM THE TOP AND BOTTOM; IN REMAINING CENTRAL POSITION ANOTHER 6 NOS. STIRRUPS SHALL BE PLACED EQUALLY SPACED. TOTAL STIRRUPS = 16 NOS.",
            "8. GRADE OF CONCRETE = M 425.",
            "9. ALL DIMENSIONS ARE IN MM.",
        ]},
        {"t": "table", "col": "R", "title": "DIMENSIONS CALLED OUT (mm)", "prop": [1.6, 1],
         "headers": ["ITEM", "DIMENSION (mm)"],
         "rows": [
             ["Overall pole length", "9000"],
             ["Length above ground line (G.L. to top)", "7500"],
             ["Buried length below G.L.", "1500"],
             ["Stirrup zone at each end", "600"],
             ["Stirrup spacing in end zones", "150 c/c"],
             ["Bottom section (width x depth)", "410 x 400"],
             ["Top section (width x depth)", "250 x 400"],
             ["Capping thickness at end", "20"],
         ]},
    ],
    "flags": [
        {"id": "INC-058-1", "category": "Title Block Legibility", "severity": "Low",
         "summary": "The date in the title block is illegible on the scan; no date is transcribed.",
         "printed": "DATE: (illegible)",
         "corrected": "Left blank; confirm the drawing date from the original."},
        {"id": "INC-058-2", "category": "Design Basis Note", "severity": "Low",
         "summary": "This 9 m pole uses FoS 2.0 (note 2) whereas the 8 m P.C.C. pole sheets (RE/PCC/11B, RE/PCC/15) use FoS 2.5. Different pole classes may justify this, but the basis should be confirmed.",
         "printed": "FACTOR OF SAFETY = 2.0 AS ADOPTED BY R.E.C.",
         "corrected": "Retained as printed; confirm design basis."},
    ],
})


def main() -> None:
    os.chdir(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
    for cfg in CONFIGS:
        print("Built", cfg["page"], build_sheet(cfg))


if __name__ == "__main__":
    main()
