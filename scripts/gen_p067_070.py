"""Transcribed sheets for Pages 67-70 (RE/SC/21 sheets 1 to 4 of 8)."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sheet_builder import build_sheet  # noqa: E402

CONFIGS = []

# ---------------------------------------------------------------- Page 67 · RE/SC/21 Sh 1/8
CONFIGS.append({
    "page": 67,
    "drg_no": "RE/SC/21 (SH 1/8)",
    "title": "GENERAL ARRANGEMENT FOR 3 PH & 1 PH SERVICE CONNECTIONS WITH STEEL PIPE SERVICE SUPPORT (SHEET 1 OF 8)",
    "date": "20.7.90",
    "scale": "N.T.S.",
    "units": "ALL DIMENSIONS ARE IN MM.",
    "reproduced_from": "THIS DRAWING IS REPRODUCED FROM DRG. NO. RE/SC/21 DT. 11.8.76 WITH REVISIONS.",
    "blocks": [
        {"t": "notes", "col": "L", "title": "NOTES:", "lines": [
            "1. DETAILS ARE GIVEN IN SHEETS 3, 4, 5, 6, 7 & 8.",
            "2. ALL DIMENSIONS ARE IN MM.",
            "3. THIS DRAWING IS REPRODUCED FROM DRG. NO. RE/SC/21 DT. 11.8.76 WITH REVISIONS.",
        ]},
        {"t": "table", "col": "R", "title": "DIMENSIONS CALLED OUT (mm)", "prop": [1.8, 1.2],
         "headers": ["ITEM", "DIMENSION (mm)"],
         "rows": [
             ["Height of support 'A' - single phase", "3000 (max.)"],
             ["Height of support 'A' - three phase", "3500 (max.)"],
             ["Ground clearance at service tee-off (min.)", "5800"],
             ["Height of consumer's point of suspension (min.)", "4000 (case D reference)"],
             ["Internal conduit height above G.L. (min.)", "1500"],
             ["Base / ground level line", "600"],
             ["Span between supports (PPX)", "3000"],
             ["Span length", "As per Table III (sheet 3)"],
             ["Reel insulator height at consumer's premises", "1600 (min.)"],
         ]},
        {"t": "notes", "col": "R", "title": "SERVICE CASES (AS PRINTED)", "lines": [
            "CASE A - SERVICE SYSTEM WITH ROAD CROSSING INVOLVED: G.I. stay size 3.15 mm; steel pipe support as per Table III; cap bend at support.",
            "CASE B - SERVICE SYSTEM WITHOUT ANY ROAD CROSSING. Where adequate ground clearance at the point of suspension at consumer's premises cannot be maintained, the system in Case D (Sh 2) may be adopted.",
            "G.I. bearer wire as per Table II; thermoplastic insulated weatherproof cable as per Table I; reel insulators and first run / second run of cable as shown.",
        ], "fs": 8.9},
    ],
    "flags": [],
})

# ---------------------------------------------------------------- Page 68 · RE/SC/21 Sh 2/8
CONFIGS.append({
    "page": 68,
    "drg_no": "RE/SC/21 (SH 2/8)",
    "title": "GENERAL ARRANGEMENT FOR 3 PH & 1 PH SERVICE CONNECTIONS WITH M.S. ANGLE SECTION SUPPORT (SHEET 2 OF 8)",
    "date": "26.7.90",
    "scale": "N.T.S.",
    "units": "ALL DIMENSIONS ARE IN MM.",
    "reproduced_from": "THIS DRAWING IS REPRODUCED FROM DRG. NO. RE/SC/21 DT. 11.8.76 SH 2 OF 8 WITH REVISION.",
    "blocks": [
        {"t": "notes", "col": "L", "title": "NOTES:", "lines": [
            "1. DETAILS ARE GIVEN IN SHEETS 3, 4, 5, 6, 7 & 8.",
            "2. SERVICE TEE OFF FOR SYSTEMS WITH DIRECT EARTHING AND AERIAL EARTH WIRE SHALL BE AS PER DRAWING IN SH-1 (RIGHT HAND BOTTOM DRAWING).",
            "3. ALL DIMENSIONS ARE IN MM.",
            "4. THIS DRAWING IS REPRODUCED FROM DRG. NO. RE/SC/21 DT. 11.8.76 SH 2 OF 8 WITH REVISION.",
        ]},
        {"t": "table", "col": "R", "title": "DIMENSIONS CALLED OUT (mm)", "prop": [1.8, 1.2],
         "headers": ["ITEM", "DIMENSION (mm)"],
         "rows": [
             ["Height of support 'A' - single phase", "3000"],
             ["Height of support 'A' - three phase", "3500"],
             ["Ground clearance (min.)", "5800"],
             ["Consumer's point of suspension (case D reference)", "4000"],
             ["Internal conduit height (min.)", "1500"],
             ["Clamp/bracket offsets", "100; 150; 600; 150"],
             ["Steel pipe support - bore (as printed, verify)", "10 MM BORE (BOTH 1 PH & 3 PH)"],
             ["Span between supports", "3000"],
         ]},
        {"t": "notes", "col": "R", "title": "SERVICE CASES (AS PRINTED)", "fs": 8.9, "lines": [
            "CASE C - SERVICE SYSTEM WITH ROAD CROSSING INVOLVED: M.S. angle section support as per Table IV; G.I. stay size 3.15 mm.",
            "CASE D - SERVICE SYSTEM WITHOUT ANY ROAD CROSSING; may be used as an alternative to Case B (Sh 1) where adequate ground clearance of 4000 cannot be maintained.",
            "CASE E - SERVICE SYSTEM FOR MULTI-STORIED BUILDINGS (steel pipe support).",
        ]},
    ],
    "flags": [
        {"id": "INC-068-1", "category": "Dimension Legibility / Consistency", "severity": "Medium",
         "summary": "The steel pipe support for Case E is printed as '10 MM BORE' on this sheet, whereas Sheet 3 (Table III) and Sheet 4 specify 40 mm (single phase) and 40/50 mm (three phase) bore steel tubes.",
         "printed": "STEEL PIPE SUPPORT 10 MM BORE BOTH FOR 1PH AND 3PH",
         "corrected": "Retained as printed; verify the bore size (40 / 50 mm per Sheets 3-4 is likely)."},
    ],
})

# ---------------------------------------------------------------- Page 69 · RE/SC/21 Sh 3/8
CONFIGS.append({
    "page": 69,
    "drg_no": "RE/SC/21 (SH 3/8)",
    "title": "DETAILS OF CABLES, G.I. WIRE, SERVICE SUPPORT ETC. FOR DIFFERENT TYPE OF SERVICE CONNECTIONS (SHEET 3 OF 8)",
    "date": "11.7.90",
    "scale": "-",
    "units": "ALL DIMENSIONS ARE IN MM.",
    "reproduced_from": "THIS DRG. IS REPRODUCED FROM DRG. NO. RE/SC/21 SH NO. 3 OF 8 DT. 2.1.78 WITH REVISIONS.",
    "blocks": [
        {"t": "table", "col": "L", "title": "TABLE I: TYPES OF LOAD & CORRESPONDING SIZE OF CABLES", "prop": [0.5, 2.6, 1.6, 1, 1, 1, 0.9],
         "headers": ["SL.", "TYPE OF LOAD", "CONNECTED LOAD", "PHASE", "CABLE SIZE (sq mm)", "NO. OF CORES", "NO. OF WIRES"],
         "fs": 8.1,
         "rows": [
             ["1", "DOMESTIC & COMMERCIAL: LIGHTING, HEATING ETC.", "UP TO 2 KW", "SINGLE", "2.5 (as read)", "2", "1"],
             ["2", "-DO-", "ABOVE 2 KW UP TO 2.75 KW", "SINGLE", "4.0", "2", "1"],
             ["3", "-DO-", "ABOVE 2.75 KW UP TO 4 KW", "THREE", "4.0", "2", "2"],
             ["4", "SINGLE PHASE A.C. MOTOR WITH LIGHTING, HEATING ETC.", "UP TO 3 HP (TOTAL LOAD NOT TO EXCEED 2.75 KW)", "SINGLE", "4.0", "2", "1"],
             ["5", "INDUSTRIAL & AGRICULTURAL: THREE PHASE A.C. MOTOR", "UP TO 3 HP", "THREE", "2.5", "2", "2"],
             ["6", "-DO-", "ABOVE 3 HP UP TO 5 HP", "THREE", "4.0", "2", "2"],
             ["7", "-DO-", "ABOVE 5 HP UP TO 10 HP", "THREE", "6.0", "4", "3"],
             ["8", "-DO-", "ABOVE 10 HP UP TO 15 HP", "THREE", "10.0", "4", "1"],
             ["9", "A.C. MOTORS WITH LIGHTING, HEATING ETC.", "3 HP + 1 KW", "THREE", "4.0", "2", "2"],
             ["10", "-DO-", "ABOVE 3 HP UP TO 5 HP + 1 KW", "THREE", "6.0", "4", "1"],
             ["11", "-DO-", "ABOVE 5 HP UP TO 10 HP + 1 KW", "THREE", "10.0", "4", "1"],
         ]},
        {"t": "table", "col": "L", "title": "TABLE II: BEARER G.I. WIRE (IS 280-1978)", "prop": [1.6, 1.4, 1.8],
         "headers": ["TYPE OF SERVICE", "SIZE OF WIRE (DIA)", "ULTIMATE TENSILE STRENGTH"],
         "rows": [["SINGLE PHASE", "3.15 MM", "32-55 KGF/MM^2"], ["THREE PHASE", "4.00 MM", "32-55 KGF/MM^2"]]},
        {"t": "table", "col": "R", "title": "TABLE III: STEEL TUBE SUPPORTS & PERMISSIBLE AERIAL SPANS", "prop": [0.9, 0.9, 0.9, 1.2, 0.9, 0.9, 1.1, 1.3],
         "headers": ["NOM. BORE (mm)", "CLASS", "OUTER DIA (mm)", "TYPE OF SERVICE", "CABLE SIZE (sq mm)", "NO. OF CORES", "MAX. AERIAL SPAN (URBAN / RURAL)", "TABLE I LOAD SL NOS."],
         "fs": 8.0,
         "rows": [
             ["40", "MED", "48.3", "SINGLE PH", "2.5", "2", "22 M / 26 M", "1, 2 & 4 only"],
             ["50", "MED", "60.3", "THREE PH", "2.5", "2", "20 M / 30 M", "5 only"],
             ["-", "-", "-", "-", "4.0", "2", "20 M / 30 M", "3, 6 & 9 only"],
             ["-", "-", "-", "-", "6.0", "4", "25.5 M / 35 M", "7 & 10 only"],
             ["-", "-", "-", "-", "10.0", "4", "25.5 M / 35 M", "8 & 11 only"],
         ]},
        {"t": "notes", "col": "R", "title": "NOTES:", "fs": 8.8, "lines": [
            "A. STEEL TUBE: 1. STEEL TUBES USED AS SERVICE SUPPORTS SHALL CONFORM TO IS 1161-1979.",
            "2. THE BEARER G.I. WIRE SHALL BE OF HARD QUALITY AND SHALL CONFORM TO IS 280-1978 (TABLE II).",
            "3. THE HEIGHT OF THE SUPPORT 'A' SHALL NOT EXCEED 3000 MM IN CASE OF SINGLE PHASE SUPPORTS & 3500 MM IN CASE OF THREE PHASE.",
            "4. SPANS INDICATED IN TABLE III ARE FOR WIND REGIONS OF 100 KG/M^2.",
            "THIS DRG. IS REPRODUCED FROM DRG. NO. RE/SC/21 SH NO. 3 OF 8 DT. 2.1.78 WITH REVISIONS.",
        ]},
    ],
    "flags": [
        {"id": "INC-069-1", "category": "Table Legibility", "severity": "Low",
         "summary": "Table I cable sizes and core/wire counts were read from a faint scan; the size shown for connected load 'up to 2 kW' (2.5 sq mm) is marked as a best reading.",
         "printed": "Row 1 cable size - partly legible",
         "corrected": "Verify against the original table."},
    ],
})

# ---------------------------------------------------------------- Page 70 · RE/SC/21 Sh 4/8
CONFIGS.append({
    "page": 70,
    "drg_no": "RE/SC/21 (SH 4/8)",
    "title": "B. M.S. ANGLE SECTIONS WITH P.V.C./STEEL CONDUITS (REF. DRG. NO. RE/SC/21 SH 2 OF 8) (SHEET 4 OF 8)",
    "date": "2.7.90",
    "scale": "-",
    "units": "ALL DIMENSIONS ARE IN MM.",
    "reproduced_from": "THIS DRG. IS REPRODUCED FROM DRG. NO. RE/SC/21 (4/8) DT. 11.8.76 WITH REVISIONS.",
    "blocks": [
        {"t": "notes", "col": "L", "title": "GENERAL NOTES:", "fs": 9.0, "lines": [
            "1. M.S. ANGLE SECTIONS USED AS SERVICE SUPPORTS SHALL CONFORM TO IS 808-1976.",
            "2. P.V.C. PIPES SHALL CONFORM TO IS 2509-1973.",
            "3. STEEL CONDUITS MAY BE USED AS AN ALTERNATIVE TO P.V.C. PIPES AND SHALL CONFORM TO IS 1653-1972.",
            "4. AERIAL SPAN LENGTHS INDICATED ARE BOTH FOR RURAL AND URBAN AREAS.",
        ]},
        {"t": "table", "col": "L", "title": "TABLE IV: M.S. ANGLE SUPPORTS", "prop": [1.1, 1, 0.8, 0.8, 1, 1, 1.4],
         "headers": ["DESIGNATION", "SIZE (mm)", "THICKNESS (mm)", "WEIGHT (kg/m)", "TYPE OF SERVICE", "MAX. PERMISSIBLE SPAN (m)", "TABLE I LOAD SL NOS."],
         "fs": 8.4,
         "rows": [
             ["ISA 5050", "50 x 50", "6.0", "4.5", "SINGLE PH (ALL CABLE SIZES)", "22.5", "1, 2 & 4 only"],
             ["ISA 6565", "65 x 65", "6.0", "5.8", "THREE PH (-DO-)", "18", "3, 5, 6, 7, 8, 9, 10 & 11 only (as read)"],
         ]},
        {"t": "table", "col": "L", "title": "TABLE V: P.V.C. CONDUITS", "prop": [1.2, 1, 1, 1],
         "headers": ["TYPE OF SERVICE", "CONDUIT SIZE (mm)", "OUTER DIA MAX (mm)", "OUTER DIA MIN (mm)"],
         "rows": [["SINGLE PH", "25", "25.40", "25.11"], ["THREE PH", "38", "38.10", "37.80"]]},
        {"t": "table", "col": "R", "title": "TABLE VI: STEEL CONDUITS", "prop": [1.2, 1, 1, 1],
         "headers": ["TYPE OF SERVICE", "CONDUIT SIZE (mm)", "OUTER DIA MAX (mm)", "OUTER DIA MIN (mm)"],
         "rows": [["SINGLE PH", "25.4 (as read)", "25.425", "25.113"], ["THREE PH", "38", "38.125", "37.795"]]},
        {"t": "notes", "col": "R", "title": "DETAILS OF INTERNAL CONDUITS:", "fs": 8.8, "lines": [
            "A. SINGLE PHASE SERVICE:",
            "1. FOR SUPPORTS OF STEEL TUBES (40 MM BORE), STEEL CONDUITS AS PER TABLE VI SHALL BE USED THROUGH REDUCERS AND BENDS.",
            "2. FOR SUPPORTS OF M.S. ANGLE SECTIONS WITH P.V.C./STEEL CONDUITS, THE SAME CONDUIT SHALL BE EXTENDED THROUGH BENDS AND COUPLERS FOR USE INTERNALLY, THE BORE SIZES REMAINING THE SAME.",
            "B. THREE PHASE SERVICE:",
            "1. FOR SUPPORTS OF STEEL TUBES (40/50 MM BORE) THE SAME TUBE SHALL BE EXTENDED THROUGH BENDS FOR USE INTERNALLY, THE BORE SIZES REMAINING THE SAME.",
            "2. FOR SUPPORTS OF M.S. ANGLE SECTIONS WITH P.V.C./STEEL CONDUITS, THE SAME CONDUIT SHALL BE EXTENDED THROUGH BENDS AND COUPLERS FOR USE INTERNALLY, THE BORE SIZES REMAINING THE SAME.",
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
