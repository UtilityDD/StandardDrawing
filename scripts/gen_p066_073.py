"""Transcribed sheets for Pages 66 and 71-73 (RE/SS/62 and RE/SC/21 sheets 5-7 of 8).

Page 74 (RE/SC/21 Sheet 8 of 8) is absent from both source PDFs and is recorded as missing in page_map.json.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sheet_builder import build_sheet  # noqa: E402

CONFIGS = []

# ---------------------------------------------------------------- Page 66 · RE/SS/62
CONFIGS.append({
    "page": 66,
    "drg_no": "RE/SS/62",
    "title": "GENERAL ARRANGEMENT FOR INSTALLATION OF 11/0.430 KV, 25 KVA OR 63 KVA DISTRIBUTION SUB/STN ON 8 M P.C.C. 200 KG DOUBLE POLE STRUCTURE",
    "date": "22.12.88",
    "scale": "STATED ABOVE",
    "units": "ALL DIMENSIONS ARE IN MM.",
    "reproduced_from": "",
    "blocks": [
        {"t": "notes", "col": "L", "title": "NOTES:", "fs": 9.2, "lines": [
            "1. FULL SIZES OF THE CLAMPS REQUIRED AT MARK NO. 5, 6, 8 & 10 ARE NOT SHOWN IN THIS DRAWING AS THE SAME MAY VARY AS PER HEIGHT OF THE TRANSFORMER, AND SIZE OF THE MAIN SWITCH.",
            "2. THE EARTHING ARRANGEMENT ARE NOT SHOWN.",
            "3. ISOLATOR HANDLE SUPPORT AND ROD SUPPORT ARE NOT SHOWN.",
            "4. M.S. HOOD NOT SHOWN.",
        ]},
        {"t": "table", "col": "L", "title": "DETAIL DIMENSIONS OF CLAMPS (mm)", "prop": [0.8, 1, 1],
         "headers": ["MARK NO.", "DIMENSION 'A' / 'B' / 'C'", "NOTE"],
         "rows": [
             ["1", "A = 140", "50 x 6 M.S. flat, 18 dia hole, 105 span"],
             ["2", "A = 145", "as above"],
             ["3", "A = 155", "as above"],
             ["4", "A = 160", "as above"],
             ["5", "A = AS PER REQUIREMENT", "not shown (note 1)"],
             ["6", "A = AS PER REQUIREMENT", "not shown (note 1)"],
             ["7", "B = 155", "65 x 6 M.S. flat, 18 dia hole"],
             ["8", "B = 160", "as above"],
             ["9", "B = AS PER REQUIREMENT", "not shown (note 1)"],
             ["10", "C = AS PER REQUIREMENT", "50 x 6 M.S. flat; not shown (note 1)"],
         ]},
        {"t": "table", "col": "R", "title": "MAIN DIMENSIONS & COMPONENTS (AS CALLED OUT)", "prop": [1.7, 1.5],
         "headers": ["ITEM", "DIMENSION / SPECIFICATION"],
         "rows": [
             ["Overall pole length", "8000"],
             ["Lower section height", "3700"],
             ["Buried length (footing)", "1500"],
             ["Cross-arm bay (pole centres)", "750 + 750"],
             ["Cross-arm levels", "900; 1050; 1050; 400; 300"],
             ["Overall footing spacing", "1820"],
             ["Footing width", "500"],
             ["Top cross-arm", "75 x 40 M.S. I"],
             ["Second cross-arm", "75 x 40 M.S. E"],
             ["Base channel - 63 kVA", "100 x 50 M.S. JE"],
             ["Base channel - 25 kVA", "75 x 40 M.S. JE"],
             ["Bracing angle", "50 x 50 x 6 L"],
             ["Footing", "PRECAST C.C. SLAB (1:3:6); AGGREGATE JHAMA KHOA : EARTH = 60 : 40"],
         ]},
    ],
    "flags": [
        {"id": "INC-066-1", "category": "Missing Detail", "severity": "Medium",
         "summary": "Notes 1-4 state that clamp sizes at Marks 5, 6, 8, 10, the earthing arrangement, the isolator handle and rod supports, and the M.S. hood are not shown. The sheet cannot be built from this record alone.",
         "printed": "NOT SHOWN (clamps 5, 6, 8, 10; earthing; isolator handle/rod; M.S. hood)",
         "corrected": "Retained as printed; cross-reference to the referenced standards required."},
    ],
})

# ---------------------------------------------------------------- Page 71 · RE/SC/21 Sh 5/8
CONFIGS.append({
    "page": 71,
    "drg_no": "RE/SC/21 (SH 5/8)",
    "title": "DETAILS OF CLAMPS AND FITTINGS FOR SERVICE CONNECTIONS (SHEET 5 OF 8)",
    "date": "15.7.90",
    "scale": "N.T.S.",
    "units": "ALL DIMENSIONS ARE IN MM.",
    "reproduced_from": "THIS DRG. IS REPRODUCED FROM DRG. NO. RE/SC/21 SH 5 OF 8 DT. 11.8.76 WITH REVISIONS (PARTLY LEGIBLE).",
    "blocks": [
        {"t": "table", "col": "L", "title": "FITTINGS & CLAMPS (ITEM NO. AS CALLED OUT)", "prop": [0.6, 2.0, 2.6],
         "headers": ["ITEM", "FITTING", "DIMENSIONS / NOTES (mm)"],
         "fs": 8.4,
         "rows": [
             ["1", "G.I. THIMBLE", "Length 30; width 13"],
             ["2", "C.I. REEL", "Dia 38; 20 dia hole; overall 50; groove 6 R"],
             ["3", "G.I. STRAP AT SERVICE PIPE", "38 x 5 F.I.; 150 long; 12 dia bolts; 110; 75; 50"],
             ["4", "G.I. HOOK SPIKE", "Length 225; 25 dia head"],
             ["5", "G.I. STUD BOLT", "Length 225; M.S. bolt with washer"],
             ["6", "EARTH TERMINAL CONNECTOR", "10 dia stud bolt, length as per number of terminals, max. 165; hex nuts; conduit saddle; earthing leads"],
             ["7", "F.I. CLAMP FOR FIXING STEEL PIPE TO WALL", "38 x 5 F.I.; 12 dia hole for stud bolts; 40 mm bore -> 48.3 OD; 50 mm bore -> 60.3 OD"],
             ["8", "PORCELAIN REEL INSULATOR", "Suits 6, 10 & 16 sq.mm 4-core cables (dims 46 / 22 / 56); suits 2.5 & 4.0 sq.mm 2-core cables (dims 38 / 14 / 28)"],
             ["9", "CAST ALUMINIUM CUT-OUT BOX", "Overall 107 x 80 (approx.); hole for 3/4 dia M.S. split pin"],
             ["10", "F.I. STRAP AT ISOLATOR POLE", "38 x 5 F.I.; 215 long; 14 dia hole for 12 dia bolt; 18 dia bolt for insulator pin; 90 / 100 / 50 / 25"],
             ["11", "F.I. CLAMP FOR FIXING C.I. REEL TO STEEL TUBE", "38 x 5 F.I.; 14 dia hole to suit 12 dia bolts; 40 / 40 / 20 / 22"],
         ]},
        {"t": "notes", "col": "R", "title": "NOTE:", "lines": [
            "ALL METAL FITTINGS SHOULD BE GALVANISED.",
            "THIS DRG. IS REPRODUCED FROM DRG. NO. RE/SC/21 SH 5 OF 8 DT. 11.8.76 WITH REVISIONS (PARTLY LEGIBLE).",
        ]},
    ],
    "flags": [
        {"id": "INC-071-1", "category": "Legibility", "severity": "Low",
         "summary": "Several dimensions on the reel insulator, cut-out box and clamp views are small and partly illegible on the scan; the values in this record are best readings.",
         "printed": "Partly illegible",
         "corrected": "Verify against original."},
    ],
})

# ---------------------------------------------------------------- Page 72 · RE/SC/21 Sh 6/8
CONFIGS.append({
    "page": 72,
    "drg_no": "RE/SC/21 (SH 6/8)",
    "title": "DETAILS OF PIPE/CONDUIT FITTINGS AND WOODEN METER BOX (SHEET 6 OF 8)",
    "date": "15.9.90",
    "scale": "N.T.S.",
    "units": "ALL DIMENSIONS ARE IN MM.",
    "reproduced_from": "THIS DRG. IS REPRODUCED FROM DRG. NO. RE/SC/21 SH 6 OF 8 DT. 11.8.76 WITH REVISIONS.",
    "blocks": [
        {"t": "table", "col": "L", "title": "FITTINGS FOR STEEL PIPE (IS 1239 PT II)", "prop": [0.9, 1, 1, 1, 1, 1, 1.2],
         "headers": ["BORE (mm)", "OUTSIDE DIA OF PIPE (d)", "t", "A", "B", "R", "C / THREADS"],
         "fs": 8.6,
         "rows": [
             ["40", "48.3 (AS PER IS 1239)", "5.6 (AS READ)", "165", "51", "127", "60 / IS 1239"],
             ["50", "60.3 (AS PER IS 1239)", "6.0 (AS READ)", "203", "60", "152 (AS READ)", "65 / IS 1239"],
         ]},
        {"t": "table", "col": "L", "title": "FITTINGS FOR STEEL & P.V.C. CONDUITS", "prop": [1.4, 1, 1, 1, 1, 1],
         "headers": ["TYPE OF CONDUIT", "NOM. SIZE (mm)", "OUTSIDE DIA (d)", "THICKNESS (t)", "L", "r"],
         "fs": 8.4,
         "rows": [
             ["STEEL", "25.4", "AS PER CONDUIT", "2.5", "24", "63.5"],
             ["STEEL", "38", "AS PER CONDUIT", "2.5", "26.5", "95"],
             ["P.V.C.", "25", "AS PER CONDUIT", "2.5 (AS READ)", "33 (AS READ)", "63.5 (AS READ)"],
             ["P.V.C.", "38", "AS PER CONDUIT", "3.5 (AS READ)", "39 (AS READ)", "95 (AS READ)"],
         ]},
        {"t": "table", "col": "R", "title": "WOODEN METER BOX - 3 PH INDUSTRIAL CONNECTION (mm)", "prop": [1.6, 1],
         "headers": ["ITEM", "DIMENSION (mm)"],
         "rows": [
             ["Box width (front)", "450"],
             ["Box height (front)", "550 + 250"],
             ["Side / depth", "250"],
             ["Edge allowances", "20 / 20 / 20"],
             ["Cut-out fuse compartment", "250 (lower panel)"],
             ["Wire net panel", "Suitable size as required"],
             ["Meter board fixing", "G.I. stud bolt"],
         ]},
        {"t": "table", "col": "R", "title": "METER BOARD FOR 1-PHASE METER (mm)", "prop": [1.6, 1],
         "headers": ["ITEM", "DIMENSION (mm)"],
         "rows": [
             ["Board height", "350"],
             ["Board width", "200"],
             ["Edge allowances", "20 / 20 / 10"],
             ["Components", "Single phase meter; cast aluminium fuse box; cut-out fuse; earth terminal connector"],
         ]},
        {"t": "notes", "col": "R", "title": "NOTES:", "lines": [
            "1. ALL DIMENSIONS ARE IN MM.",
            "2. THIS DRG. REPRODUCED FROM DRG. NO. RE/SC/21 SH NO. 6 OF 8 DT. 11.8.76.",
        ]},
    ],
    "flags": [
        {"id": "INC-072-1", "category": "Table Legibility", "severity": "Low",
         "summary": "The conduit table (steel and P.V.C. thickness, L and r values) and some fitting dimensions are partly illegible at this scan resolution; values marked 'AS READ' are best readings.",
         "printed": "Partly illegible",
         "corrected": "Verify against original."},
    ],
})

# ---------------------------------------------------------------- Page 73 · RE/SC/21 Sh 7/8
CONFIGS.append({
    "page": 73,
    "drg_no": "RE/SC/21 (SH 7/8)",
    "title": "DETAILS OF DISTRIBUTION BOARD AT SERVICE TEE-OFF POLE (SHEET 7 OF 8)",
    "date": "10.7.90",
    "scale": "N.T.S.",
    "units": "ALL DIMENSIONS ARE IN MM.",
    "reproduced_from": "THIS DRG. REPRODUCED FROM DRG. NO. RE/SC/21 SHEET NO. 7 OF 8 DATED 11.8.76 WITH REVISIONS.",
    "blocks": [
        {"t": "table", "col": "L", "title": "DISTRIBUTION BOARD ASSEMBLY (AS CALLED OUT)", "prop": [0.9, 2.2, 1.6],
         "headers": ["VIEW", "COMPONENT", "DIMENSIONS (mm)"],
         "rows": [
             ["1", "Distribution board at service tee-off pole", "Width 225; height 100; depth 25 (board); 150 (side); 20 edges; roofing-bolt hole"],
             ["2", "Cut-outs on distribution board", "Width 225; 3 cut-out positions; 100 height; 25 depth"],
             ["3", "Hood for distribution board", "Width 225; 75 / 75 offsets; 25 depth; 50 / 75 side; wood-screw hole"],
             ["4", "Complete assembly - distribution board, cut-out and hood", "Board 225 x 150; 3 cut-outs; 20 edges; 25 offset"],
             ["5a", "Clamping arrangement - to suit wood pole", "Clamp to suit pole size at fixing point; 225 base; 25 / 20 offsets"],
             ["5b", "Clamping arrangement - to suit concrete pole", "225 base; 25 / 20 offsets"],
         ]},
        {"t": "notes", "col": "R", "title": "NOTE:", "lines": [
            "THIS DRG. REPRODUCED FROM DRG. NO. RE/SC/21 SHEET NO. 7 OF 8 DATED 11.8.76 WITH REVISIONS.",
            "ALL DIMENSIONS ARE IN MM.",
        ]},
    ],
    "flags": [],
})


def main() -> None:
    os.chdir(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
    for cfg in CONFIGS:
        print("Built", cfg["page"], build_sheet(cfg))


if __name__ == "__main__":
    main()
