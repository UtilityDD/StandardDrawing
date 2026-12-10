"""Generate clean CAD SVGs, BOM JSONs, and Consistency Flags for Pages 1 to 5."""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from cad_svg import CadSheet


def save_json(page: int, data: dict) -> None:
    os.makedirs("data", exist_ok=True)
    with open(f"data/page_{page:03d}.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def gen_page_001():
    # RE/LF/3 - Galvanised Stay Set (H.T.) - Portrait (1131 x 1600)
    flags = [
        {
            "id": "INC-001-1",
            "category": "Title Typo",
            "severity": "Low",
            "summary": "Misspelling in title block: 'MATARIALS' instead of 'MATERIALS'.",
            "printed": "OVERHEAD TRANSMISSION LINE MATARIALS",
            "corrected": "OVERHEAD TRANSMISSION LINE MATERIALS",
            "action_in_svg": "Corrected spelling in title block and noted discrepancy."
        },
        {
            "id": "INC-001-2",
            "category": "Geometry / Dimension",
            "severity": "Low",
            "summary": "Bow leg spacing 115 mm c/c at base tapers to 25R inner bend (66 mm c/c for 16 dia rod) over 400 mm bow height; base bar 150 mm leaves 9.5 mm edge clearance.",
            "printed": "25R top bend, 115 c/c, 150 bar, 400 height (imperial conversion 1830 mm ~ 6 ft)",
            "corrected": "Modeled exact tapered 16 mm dia bow from R33 centerline at crown to 115 mm c/c at 150x10 riveted bar.",
            "action_in_svg": "Drawn with geometrically consistent tapered bow and 22 mm sq. hole for 20 mm sq. neck."
        }
    ]
    s = CadSheet(
        page_no=1,
        drg_no="RE/LF/3",
        title="OVERHEAD TRANSMISSION LINE MATERIALS — GALVANISED STAY SET (H.T.)",
        scale="1:4",
        date="2.6.90",
        units="ALL DIMENSIONS ARE IN MM.",
        orientation="portrait",
        dept="R.E. HQ.",
        reproduced_from="THIS DRG. IS REPRODUCED FROM DRG. NO. RE/LF/3 DATED 7-3-72 WITH REVISIONS."
    )

    # Coordinate scale: 1 mm -> 0.56 px for main assembly (1830 mm -> 1025 px; fits comfortably in portrait 1600px)
    sc = 0.52
    cx = 340
    y_bow_top = 150  # Top outer of bow
    bow_h = 400 * sc  # 212 px
    y_bar_bot = y_bow_top + bow_h  # 362 px
    bar_h = 10 * sc  # 5.3 px
    collar_h = 20 * sc  # 10.6 px
    y_bar_top = y_bar_bot - bar_h
    y_collar_top = y_bar_top - collar_h

    # Rod: 1830 mm from top of rod inside bow to bottom of anchor plate
    # In drawing, rod top is ~125 mm below bow top (300 mm thread ends below bar)
    rod_len = 1830 * sc  # 969.9 px
    y_rod_top = y_bow_top + 115 * sc
    y_rod_bot = y_rod_top + rod_len
    rod_w = 20 * sc  # 10.6 px

    # Draw Anchor Plate at bottom of rod (side view)
    plate_w = 230 * sc  # 121.9 px
    plate_t = 6 * sc * 1.4  # slightly crisp visible thickness
    s.rect(cx - plate_w / 2, y_rod_bot - plate_t, plate_w, plate_t, cls="outline", fill="#e2e8f0")
    # Square neck just above plate
    neck_h = 22 * sc
    s.rect(cx - rod_w / 2, y_rod_bot - plate_t - neck_h, rod_w, neck_h, cls="outline", fill="#cbd5e1")
    s.line(cx - rod_w / 2, y_rod_bot - plate_t - neck_h, cx + rod_w / 2, y_rod_bot - plate_t, cls="thin")
    s.line(cx + rod_w / 2, y_rod_bot - plate_t - neck_h, cx - rod_w / 2, y_rod_bot - plate_t, cls="thin")

    # Rod shaft (with break lines)
    y_thread_bot = y_rod_top + 300 * sc
    s.rect(cx - rod_w / 2, y_thread_bot, rod_w, y_rod_bot - plate_t - neck_h - y_thread_bot, cls="outline", fill="#ffffff")
    s.draw_thread(cx, y_rod_top, y_thread_bot, rod_w, pitch=3.5)

    # Bow (16 mm dia -> 8.5 px)
    leg_d = 16 * sc
    r_in = 25 * sc
    r_mid = r_in + leg_d / 2
    r_out = r_in + leg_d
    yc_arc = y_bow_top + r_out
    half_cc_bot = (115 / 2) * sc
    # Outer and inner paths of U-bow
    # Left outer, top arc, right outer, right inner, inner arc, left inner
    d_bow = (
        f"M {cx - half_cc_bot - leg_d/2:.2f},{y_bar_bot:.2f} "
        f"L {cx - r_out:.2f},{yc_arc:.2f} "
        f"A {r_out:.2f},{r_out:.2f} 0 0 1 {cx + r_out:.2f},{yc_arc:.2f} "
        f"L {cx + half_cc_bot + leg_d/2:.2f},{y_bar_bot:.2f} "
        f"L {cx + half_cc_bot - leg_d/2:.2f},{y_bar_bot:.2f} "
        f"L {cx + r_in:.2f},{yc_arc:.2f} "
        f"A {r_in:.2f},{r_in:.2f} 0 0 0 {cx - r_in:.2f},{yc_arc:.2f} "
        f"L {cx - half_cc_bot + leg_d/2:.2f},{y_bar_bot:.2f} Z"
    )
    s.path(d_bow, cls="outline", fill="#f8fafc")

    # Thimble inside bow crown
    s.path(
        f"M {cx - 12:.2f},{yc_arc + 14:.2f} A 14,14 0 1 1 {cx + 12:.2f},{yc_arc + 14:.2f}",
        cls="outline"
    )

    # Bottom riveted bar (150 x 10) and upper collar (150 x 20)
    bar_w = 150 * sc
    s.rect(cx - bar_w / 2, y_bar_top, bar_w, bar_h, cls="outline", fill="#e2e8f0")
    s.rect(cx - bar_w / 2, y_collar_top, bar_w, collar_h, cls="outline", fill="#f1f5f9")
    # Rivet heads at leg positions
    for sign in (-1, 1):
        lx = cx + sign * half_cc_bot
        s.line(lx, y_bow_top + 30, lx, y_bar_bot + 10, cls="center")
        s.rect(lx - leg_d * 0.65, y_bar_bot, leg_d * 1.3, 4, cls="outline", fill="#cbd5e1")

    # Ratchet Nut (45 mm high above collar, 6 mm flange)
    nut_h = 45 * sc
    flange_h = 6 * sc
    s.rect(cx - 22, y_collar_top - flange_h, 44, flange_h, cls="outline", fill="#cbd5e1")
    s.poly([(cx - 18, y_collar_top - flange_h), (cx + 18, y_collar_top - flange_h), (cx + 13, y_collar_top - nut_h), (cx - 13, y_collar_top - nut_h)], cls="outline", fill="#e2e8f0")

    # Centerline
    s.line(cx, y_bow_top - 25, cx, y_rod_bot + 25, cls="center")

    # Dimensions on main assembly
    s.dim_v(cx - bar_w / 2, y_bow_top, y_bar_bot, "400", side="left", offset=45, ext_x1=cx - r_out, ext_x2=cx - bar_w / 2)
    s.dim_v(cx - bar_w / 2, y_collar_top, y_bar_top, "20", side="left", offset=20)
    s.dim_v(cx - bar_w / 2, y_bar_top, y_bar_bot, "10", side="left", offset=20)
    s.dim_h(cx - half_cc_bot, cx + half_cc_bot, y_bar_bot, "115", side="bottom", offset=20)
    s.dim_h(cx - bar_w / 2, cx + bar_w / 2, y_bar_bot, "150", side="bottom", offset=42)
    s.dim_v(cx + bar_w / 2, y_collar_top - nut_h, y_bar_top, "45", side="right", offset=26, ext_x1=cx + 18, ext_x2=cx + bar_w / 2)
    s.dim_v(cx + bar_w / 2, y_collar_top - flange_h, y_collar_top, "6", side="right", offset=6, rotate_text=False)
    s.dim_v(cx + bar_w / 2, y_rod_top, y_thread_bot, "300", side="right", offset=54, ext_x1=cx + rod_w / 2, ext_x2=cx + rod_w / 2)
    s.dim_v(cx + plate_w / 2, y_rod_top, y_rod_bot, "1830", side="right", offset=88, ext_x1=cx + rod_w / 2, ext_x2=cx + plate_w / 2)

    # Leaders
    s.leader(cx + 8, yc_arc - r_in, cx + 80, y_bow_top - 20, ["20 mm THIMBLE", "25R INSIDE BEND"])
    s.leader(cx + 32, y_bow_top + 75, cx + 80, y_bow_top + 60, "16 φ BOW ROD")
    s.leader(cx + 15, y_collar_top - nut_h + 6, cx + 80, y_collar_top - nut_h - 16, "RATCHET NUT")
    s.leader(cx - half_cc_bot, y_bar_bot + 2, cx - 105, y_bar_bot + 30, "RIVETED")
    s.leader(cx - rod_w / 2, y_rod_top + 480, cx - 75, y_rod_top + 470, "20 φ STAY ROD", align="end")
    s.leader(cx - 30, y_rod_bot - plate_t, cx - 110, y_rod_bot - 30, "230 x 230 x 6 THICK M.S. PLATE")
    s.leader(cx - rod_w / 2, y_rod_bot - plate_t - neck_h / 2, cx - 110, y_rod_bot + 16, "SQUARE NECK")

    # Right side: Anchor Plate Plan & Elevation (230 x 230 x 6 with 22 sq hole)
    px, py = 820, 560
    pw = 230 * 0.85  # 195.5 px
    hole_w = 22 * 0.85
    s.rect(px - pw / 2, py - pw / 2, pw, pw, cls="outline", fill="#f8fafc")
    s.rect(px - hole_w / 2, py - hole_w / 2, hole_w, hole_w, cls="outline", fill="#ffffff")
    s.centerline_cross(px, py, pw / 2 + 18, pw / 2 + 18)
    s.dim_h(px - pw / 2, px + pw / 2, py + pw / 2, "230", side="bottom", offset=24)
    s.dim_v(px + pw / 2, py - pw / 2, py + pw / 2, "230", side="right", offset=24)
    s.leader(px + hole_w / 2, py - hole_w / 2, px + 50, py - pw / 2 - 36, "22 SQUARE HOLE")

    # Side section of anchor plate below plan
    sy = py + pw / 2 + 65
    pt_px = 6 * 1.3
    s.rect(px - pw / 2, sy, pw, pt_px, cls="outline", fill="url(#hatch-steel)")
    s.rect(px - hole_w / 2, sy, hole_w, pt_px, cls="hidden")
    s.line(px, sy - 10, px, sy + pt_px + 10, cls="center")
    s.dim_v(px + pw / 2, sy, sy + pt_px, "6", side="right", offset=20, rotate_text=False)
    s.view_title(px, sy + 42, "ANCHOR PLATE DETAIL")

    # Flag Box (top right) & Notes (bottom left)
    s.draw_flag_box(625, 70, 450, flags)
    s.draw_notes(65, 1300, 480, "NOTES:", [
        "1. ALL FERROUS PARTS SHALL BE HOT-DIP GALVANISED.",
        "2. STAY ROD: 20 mm DIA x 1830 mm LONG WITH SQUARE NECK AT BASE.",
        "3. THREADED LENGTH: 300 mm AT UPPER END WITH RATCHET NUT.",
        "4. ANCHOR PLATE: 230 x 230 x 6 mm M.S. PLATE WITH 22 mm SQ. HOLE."
    ])
    s.draw_title_block(w=440, h=175)
    s.save("SVG/001_RE-LF-3.svg")

    save_json(1, {
        "page": 1,
        "index_sl": "1",
        "drg_no": "RE/LF/3",
        "title": "GALVANISED STAY SET (H.T.)",
        "index_title": "H.T. Stay-Set",
        "scale": "1:4",
        "units": "mm",
        "date": "2.6.90",
        "reproduced_from": "RE/LF/3 DT. 7-3-72 WITH REVISIONS",
        "source_jpg": "JPEG/Microsoft Word - drawing._003.jpg",
        "svg_file": "SVG/001_RE-LF-3.svg",
        "bom_type": "Derived",
        "bom_items": [
            {"mark_no": "1", "item_name": "Stay Rod (Galvanised M.S.)", "specification": "20 mm dia x 1830 mm long, 300 mm top thread, square neck at base", "material": "Galvanised Mild Steel", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/3", "bom_source": "Derived from Drawing"},
            {"mark_no": "2", "item_name": "Bow / Turnbuckle Loop", "specification": "16 mm dia M.S. rod bent to 400 mm height, 25R top bend, 115 mm c/c base, riveted to 150x10 mm base bar", "material": "Galvanised Mild Steel", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/3", "bom_source": "Derived from Drawing"},
            {"mark_no": "3", "item_name": "Bow Base Plate & Collar", "specification": "150 mm x 10 mm riveted bottom bar + 20 mm upper collar", "material": "Galvanised Mild Steel", "qty": "1", "unit": "Set", "ref_drg": "RE/LF/3", "bom_source": "Derived from Drawing"},
            {"mark_no": "4", "item_name": "Ratchet Nut", "specification": "45 mm height with 6 mm flange, suited to 20 mm dia threaded stay rod", "material": "Galvanised Mild Steel / M.I.", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/3", "bom_source": "Derived from Drawing"},
            {"mark_no": "5", "item_name": "Anchor Plate", "specification": "230 x 230 x 6 mm thick M.S. plate with 22 mm square center hole", "material": "Galvanised Mild Steel", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/3", "bom_source": "Derived from Drawing"},
            {"mark_no": "6", "item_name": "Stay Wire Thimble", "specification": "20 mm Galvanised M.S. thimble", "material": "Galvanised Mild Steel", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/3", "bom_source": "Derived from Drawing"}
        ],
        "inconsistencies": flags,
        "notes": ["Reproduced from Drg. No. RE/LF/3 dt. 7-3-72 with revisions."]
    })


def gen_page_002():
    # RE/LF/4 - Galvanised Stay Set (L.T.) - Portrait (1131 x 1600)
    flags = [
        {
            "id": "INC-002-1",
            "category": "Date / Annotation",
            "severity": "Low",
            "summary": "Date field shows overwritten digit ('4' / '2' in 2.6.90); rod length 1680 mm corresponds to 5'-6\" (1676.4 mm).",
            "printed": "DATE: 2.6.90 (overwritten); 1680 mm rod",
            "corrected": "Recorded as 2.6.90 (matches RE/LF/3); exact 1680 mm rod length modeled.",
            "action_in_svg": "Standardized date & preserved 1680 mm metric length."
        }
    ]
    s = CadSheet(
        page_no=2,
        drg_no="RE/LF/4",
        title="GALVANISED STAY SET (L.T.)",
        scale="1:4",
        date="2.6.90",
        units="ALL DIMENSIONS ARE IN MM.",
        orientation="portrait",
        dept="R.E. HQ.",
        reproduced_from="THIS DRG. IS REPRODUCED FROM DRG. NO. RE/LF/4 DATED 7-4-72 WITH REVISIONS."
    )
    sc = 0.54
    cx = 340
    y_bow_top = 160
    bow_h = 400 * sc
    y_bar_bot = y_bow_top + bow_h
    bar_h = 10 * sc
    collar_h = 20 * sc
    y_bar_top = y_bar_bot - bar_h
    y_collar_top = y_bar_top - collar_h

    rod_len = 1680 * sc
    y_rod_top = y_bow_top + 115 * sc
    y_rod_bot = y_rod_top + rod_len
    rod_w = 16 * sc

    plate_w = 150 * sc
    plate_t = 6 * sc * 1.4
    s.rect(cx - plate_w / 2, y_rod_bot - plate_t, plate_w, plate_t, cls="outline", fill="#e2e8f0")
    neck_h = 18 * sc
    s.rect(cx - rod_w / 2, y_rod_bot - plate_t - neck_h, rod_w, neck_h, cls="outline", fill="#cbd5e1")
    s.line(cx - rod_w / 2, y_rod_bot - plate_t - neck_h, cx + rod_w / 2, y_rod_bot - plate_t, cls="thin")
    s.line(cx + rod_w / 2, y_rod_bot - plate_t - neck_h, cx - rod_w / 2, y_rod_bot - plate_t, cls="thin")

    y_thread_bot = y_rod_top + 300 * sc
    s.rect(cx - rod_w / 2, y_thread_bot, rod_w, y_rod_bot - plate_t - neck_h - y_thread_bot, cls="outline", fill="#ffffff")
    s.draw_thread(cx, y_rod_top, y_thread_bot, rod_w, pitch=3.5)

    leg_d = 12 * sc
    r_in = 25 * sc
    r_out = r_in + leg_d
    yc_arc = y_bow_top + r_out
    half_cc_bot = (115 / 2) * sc
    d_bow = (
        f"M {cx - half_cc_bot - leg_d/2:.2f},{y_bar_bot:.2f} "
        f"L {cx - r_out:.2f},{yc_arc:.2f} "
        f"A {r_out:.2f},{r_out:.2f} 0 0 1 {cx + r_out:.2f},{yc_arc:.2f} "
        f"L {cx + half_cc_bot + leg_d/2:.2f},{y_bar_bot:.2f} "
        f"L {cx + half_cc_bot - leg_d/2:.2f},{y_bar_bot:.2f} "
        f"L {cx + r_in:.2f},{yc_arc:.2f} "
        f"A {r_in:.2f},{r_in:.2f} 0 0 0 {cx - r_in:.2f},{yc_arc:.2f} "
        f"L {cx - half_cc_bot + leg_d/2:.2f},{y_bar_bot:.2f} Z"
    )
    s.path(d_bow, cls="outline", fill="#f8fafc")
    s.path(f"M {cx - 10:.2f},{yc_arc + 12:.2f} A 12,12 0 1 1 {cx + 10:.2f},{yc_arc + 12:.2f}", cls="outline")

    bar_w = 150 * sc
    s.rect(cx - bar_w / 2, y_bar_top, bar_w, bar_h, cls="outline", fill="#e2e8f0")
    s.rect(cx - bar_w / 2, y_collar_top, bar_w, collar_h, cls="outline", fill="#f1f5f9")
    for sign in (-1, 1):
        lx = cx + sign * half_cc_bot
        s.line(lx, y_bow_top + 30, lx, y_bar_bot + 10, cls="center")
        s.rect(lx - leg_d * 0.7, y_bar_bot, leg_d * 1.4, 4, cls="outline", fill="#cbd5e1")

    nut_h = 45 * sc
    flange_h = 6 * sc
    s.rect(cx - 20, y_collar_top - flange_h, 40, flange_h, cls="outline", fill="#cbd5e1")
    s.poly([(cx - 16, y_collar_top - flange_h), (cx + 16, y_collar_top - flange_h), (cx + 12, y_collar_top - nut_h), (cx - 12, y_collar_top - nut_h)], cls="outline", fill="#e2e8f0")
    s.line(cx, y_bow_top - 25, cx, y_rod_bot + 25, cls="center")

    s.dim_v(cx - bar_w / 2, y_bow_top, y_bar_bot, "400", side="left", offset=45, ext_x1=cx - r_out)
    s.dim_v(cx - bar_w / 2, y_collar_top, y_bar_top, "20", side="left", offset=20)
    s.dim_v(cx - bar_w / 2, y_bar_top, y_bar_bot, "10", side="left", offset=20)
    s.dim_h(cx - half_cc_bot, cx + half_cc_bot, y_bar_bot, "115", side="bottom", offset=20)
    s.dim_h(cx - bar_w / 2, cx + bar_w / 2, y_bar_bot, "150", side="bottom", offset=42)
    s.dim_v(cx + bar_w / 2, y_collar_top - nut_h, y_bar_top, "45", side="right", offset=26, ext_x1=cx + 16)
    s.dim_v(cx + bar_w / 2, y_collar_top - flange_h, y_collar_top, "6", side="right", offset=6, rotate_text=False)
    s.dim_v(cx + bar_w / 2, y_rod_top, y_thread_bot, "300", side="right", offset=54, ext_x1=cx + rod_w / 2, ext_x2=cx + rod_w / 2)
    s.dim_v(cx + bar_w / 2, y_rod_top, y_rod_bot, "1680", side="right", offset=88, ext_x1=cx + rod_w / 2, ext_x2=cx + plate_w / 2)

    s.leader(cx + 8, yc_arc - r_in, cx + 80, y_bow_top - 20, ["16 mm THIMBLE", "25R INSIDE BEND"])
    s.leader(cx + 28, y_bow_top + 75, cx + 80, y_bow_top + 60, "12 φ BOW ROD")
    s.leader(cx + 14, y_collar_top - nut_h + 6, cx + 80, y_collar_top - nut_h - 16, "RATCHET NUT")
    s.leader(cx - half_cc_bot, y_bar_bot + 2, cx - 105, y_bar_bot + 30, "RIVETED")
    s.leader(cx - rod_w / 2, y_rod_top + 480, cx - 75, y_rod_top + 470, "16 φ STAY ROD", align="end")
    s.leader(cx - 25, y_rod_bot - plate_t, cx - 110, y_rod_bot - 30, "150 x 150 x 6 THICK M.S. PLATE")
    s.leader(cx - rod_w / 2, y_rod_bot - plate_t - neck_h / 2, cx - 110, y_rod_bot + 16, "SQUARE NECK")

    # Anchor Plate detail (150 x 150 x 6 with 18 sq hole)
    px, py = 820, 620
    pw = 150 * 1.05
    hole_w = 18 * 1.05
    s.rect(px - pw / 2, py - pw / 2, pw, pw, cls="outline", fill="#f8fafc")
    s.rect(px - hole_w / 2, py - hole_w / 2, hole_w, hole_w, cls="outline", fill="#ffffff")
    s.centerline_cross(px, py, pw / 2 + 18, pw / 2 + 18)
    s.dim_h(px - pw / 2, px + pw / 2, py + pw / 2, "150", side="bottom", offset=24)
    s.dim_v(px + pw / 2, py - pw / 2, py + pw / 2, "150", side="right", offset=24)
    s.leader(px + hole_w / 2, py - hole_w / 2, px + 40, py - pw / 2 - 34, "18 mm SQ. HOLE")

    sy = py + pw / 2 + 65
    pt_px = 6 * 1.3
    s.rect(px - pw / 2, sy, pw, pt_px, cls="outline", fill="url(#hatch-steel)")
    s.rect(px - hole_w / 2, sy, hole_w, pt_px, cls="hidden")
    s.line(px, sy - 10, px, sy + pt_px + 10, cls="center")
    s.dim_v(px + pw / 2, sy, sy + pt_px, "6", side="right", offset=20, rotate_text=False)
    s.view_title(px, sy + 42, "ANCHOR PLATE DETAIL")

    s.draw_flag_box(625, 70, 450, flags)
    s.draw_notes(65, 1300, 480, "NOTES:", [
        "1. ALL FERROUS PARTS SHALL BE HOT-DIP GALVANISED.",
        "2. STAY ROD: 16 mm DIA x 1680 mm LONG WITH SQUARE NECK AT BASE.",
        "3. THREADED LENGTH: 300 mm AT UPPER END WITH RATCHET NUT.",
        "4. ANCHOR PLATE: 150 x 150 x 6 mm M.S. PLATE WITH 18 mm SQ. HOLE."
    ])
    s.draw_title_block(w=440, h=175)
    s.save("SVG/002_RE-LF-4.svg")

    save_json(2, {
        "page": 2,
        "index_sl": "2",
        "drg_no": "RE/LF/4",
        "title": "GALVANISED STAY SET (L.T.)",
        "index_title": "L.T. Stay-Set",
        "scale": "1:4",
        "units": "mm",
        "date": "2.6.90",
        "reproduced_from": "RE/LF/4 DT. 7-4-72 WITH REVISIONS",
        "source_jpg": "JPEG/Microsoft Word - drawing._004.jpg",
        "svg_file": "SVG/002_RE-LF-4.svg",
        "bom_type": "Derived",
        "bom_items": [
            {"mark_no": "1", "item_name": "Stay Rod (Galvanised M.S.)", "specification": "16 mm dia x 1680 mm long, 300 mm top thread, square neck at base", "material": "Galvanised Mild Steel", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/4", "bom_source": "Derived from Drawing"},
            {"mark_no": "2", "item_name": "Bow / Turnbuckle Loop", "specification": "12 mm dia M.S. rod bent to 400 mm height, 25R top bend, 115 mm c/c base, riveted to 150x10 mm base bar", "material": "Galvanised Mild Steel", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/4", "bom_source": "Derived from Drawing"},
            {"mark_no": "3", "item_name": "Bow Base Plate & Collar", "specification": "150 mm x 10 mm riveted bottom bar + 20 mm upper collar", "material": "Galvanised Mild Steel", "qty": "1", "unit": "Set", "ref_drg": "RE/LF/4", "bom_source": "Derived from Drawing"},
            {"mark_no": "4", "item_name": "Ratchet Nut", "specification": "45 mm height with 6 mm flange, suited to 16 mm dia threaded stay rod", "material": "Galvanised Mild Steel / M.I.", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/4", "bom_source": "Derived from Drawing"},
            {"mark_no": "5", "item_name": "Anchor Plate", "specification": "150 x 150 x 6 mm thick M.S. plate with 18 mm square center hole", "material": "Galvanised Mild Steel", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/4", "bom_source": "Derived from Drawing"},
            {"mark_no": "6", "item_name": "Stay Wire Thimble", "specification": "16 mm Galvanised M.S. thimble", "material": "Galvanised Mild Steel", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/4", "bom_source": "Derived from Drawing"}
        ],
        "inconsistencies": flags,
        "notes": ["Reproduced from Drg. No. RE/LF/4 dt. 7-4-72 with revisions."]
    })


def gen_page_003():
    # RE/LF/6 - M.S. Eye Bolts (Galvd) - Portrait
    flags = [
        {
            "id": "INC-003-1",
            "category": "Title Typo & Missing Metadata",
            "severity": "Low",
            "summary": "Title prints '(GLAVD)' instead of '(GALVD)'; SCALE field is blank and general units note ('INCHES') is omitted.",
            "printed": "M.S. EYE BOLTS (GLAVD); SCALE: [blank]",
            "corrected": "M.S. EYE BOLTS (GALVD); SCALE: N.T.S.; ALL DIMENSIONS ARE IN INCHES.",
            "action_in_svg": "Corrected title spelling, added N.T.S. scale and inches units note."
        },
        {
            "id": "INC-003-2",
            "category": "Dimension Notation Ambiguity",
            "severity": "Medium",
            "summary": "Eye inner hole labeled '1 1/4\" D' where 'D' collides with shank diameter symbol D in the dimension tables (should read '1 1/4\" DIA.'). Cross-check with RE/LF/11 confirms 1 1/4\" inner diameter.",
            "printed": "1 1/4\" D",
            "corrected": "1 1/4\" DIA. (31.75 mm) inner eye bore; ring wall thickness = D (3/4\" or 5/8\").",
            "action_in_svg": "Relabeled bore explicitly as '1 1/4\" DIA.' and kept parametric eye ring wall = D."
        }
    ]
    s = CadSheet(
        page_no=3,
        drg_no="RE/LF/6",
        title="M.S. EYE BOLTS (GALVD)",
        scale="N.T.S.",
        date="31.5.90",
        units="ALL DIMENSIONS ARE IN INCHES.",
        orientation="portrait",
        dept="R.E. (H.Q.)",
        reproduced_from="THIS DRG. IS REPRODUCED FROM DRG. NO. RE/LF/6 DT. 6.4.72 WITH REVISIONS."
    )

    # FIG 1: M.S. EYE BOLT (centered around x=440, y=200)
    cy1 = 200
    eye_cx1 = 620
    r_in = 34
    r_out = 62
    s.circle(eye_cx1, cy1, r_out, cls="outline", fill="#f8fafc")
    s.circle(eye_cx1, cy1, r_in, cls="outline", fill="#ffffff")
    s.centerline_cross(eye_cx1, cy1, r_out + 16, r_out + 16)
    # Collar / shoulder & threaded shank leftwards
    shank_x0 = 260
    shank_x1 = eye_cx1 - r_out + 4
    shank_h = 26
    s.rect(shank_x0, cy1 - shank_h / 2, shank_x1 - shank_x0, shank_h, cls="outline", fill="#ffffff")
    # Thread stripes on left and middle
    for tx in range(shank_x0 + 6, shank_x1 - 50, 7):
        s.line(tx, cy1 - shank_h / 2, tx - 2, cy1 + shank_h / 2, cls="thin")
    # Two hex nuts
    s.draw_hex_nut(shank_x0 + 42, cy1, 24, 46)
    s.draw_hex_nut(shank_x1 - 36, cy1, 24, 46)
    s.line(shank_x0 - 20, cy1, eye_cx1 + r_out + 20, cy1, cls="center")

    s.dim_h(shank_x0 + 54, shank_x1 - 48, cy1 + 48, "A", side="bottom", offset=16)
    s.dim_v(shank_x0 - 16, cy1 - shank_h / 2, cy1 + shank_h / 2, "D", side="left", offset=14, rotate_text=False)
    s.text(eye_cx1, cy1 + 4, '1 1/4" DIA.', size=10.5, anchor="middle", weight="700", cls="dim-text")
    s.leader(eye_cx1 + 36, cy1 - 34, eye_cx1 + 78, cy1 - 65, "WALL = D")
    s.view_title(450, cy1 + 100, "FIG-1 : M.S. EYE BOLT")

    s.draw_table(
        260, cy1 + 125,
        [100, 120, 120],
        ["ITEM", "A", "D"],
        [["I", '3"', '3/4"'], ["II", '2 1/2"', '3/4"'], ["III", '3"', '5/8"']],
        font_size=11, aligns=["middle", "middle", "middle"]
    )

    # FIG 2: M.S. DOUBLE ENDED EYE BOLT (y=640)
    cy2 = 640
    eye_cx2 = 250
    s.circle(eye_cx2, cy2, r_out, cls="outline", fill="#f8fafc")
    s.circle(eye_cx2, cy2, r_in, cls="outline", fill="#ffffff")
    s.centerline_cross(eye_cx2, cy2, r_out + 16, r_out + 16)
    s.text(eye_cx2, cy2 + 4, '1 1/4" DIA.', size=10.5, anchor="middle", weight="700", cls="dim-text")

    # Shank going right to clevis
    sh2_x0 = eye_cx2 + r_out - 4
    sh2_x1 = sh2_x0 + 115
    s.rect(sh2_x0, cy2 - shank_h / 2, sh2_x1 - sh2_x0, shank_h, cls="outline", fill="#ffffff")
    for tx in range(int(sh2_x0) + 45, int(sh2_x1) - 6, 7):
        s.line(tx, cy2 - shank_h / 2, tx - 2, cy2 + shank_h / 2, cls="thin")
    s.draw_hex_nut(sh2_x0 + 26, cy2, 24, 46)
    s.leader(sh2_x0 + 26, cy2 + 25, sh2_x0 - 30, cy2 + 78, "LOCK NUT", align="end")

    # Clevis fork on right
    pin_cx = sh2_x1 + 42
    clevis_end = pin_cx + 84
    s.rect(sh2_x1, cy2 - 44, 18, 88, cls="outline", fill="#e2e8f0")
    d_clevis = (
        f"M {sh2_x1 + 18},{cy2 - 44} L {pin_cx},{cy2 - 44} "
        f"A 44,44 0 0 1 {pin_cx},{cy2 + 44} L {sh2_x1 + 18},{cy2 + 44} Z"
    )
    s.path(d_clevis, cls="outline", fill="#f8fafc")
    s.rect(sh2_x1 + 18, cy2 - 18, pin_cx + 20 - (sh2_x1 + 18), 36, cls="outline", fill="#ffffff")
    # Pin
    s.rect(pin_cx - 10, cy2 - 52, 20, 104, cls="outline", fill="#cbd5e1")
    s.line(eye_cx2 - r_out - 15, cy2, clevis_end + 15, cy2, cls="center")
    s.line(pin_cx, cy2 - 60, pin_cx, cy2 + 60, cls="center")

    s.dim_h(sh2_x0 + 38, sh2_x1, cy2 - 62, "A", side="top", offset=16)
    s.dim_h(sh2_x1 + 18, pin_cx, cy2 - 62, "B", side="top", offset=16)
    s.dim_h(pin_cx, clevis_end - 22, cy2 - 62, "C", side="top", offset=16)
    s.dim_v(pin_cx + 35, cy2 - 10, cy2 + 10, "E", side="right", offset=10, rotate_text=False)

    # End view of clevis at x=730
    ex = 730
    s.rect(ex - 26, cy2 - 44, 52, 88, cls="outline", fill="#f8fafc", rx=14)
    s.rect(ex - 14, cy2 - 22, 28, 44, cls="hidden")
    s.circle(ex, cy2, 12, cls="hidden")
    s.centerline_cross(ex, cy2, 42, 60)
    s.dim_h(ex - 26, ex + 26, cy2 - 54, "F", side="top", offset=16)

    s.view_title(460, cy2 + 100, "FIG-2 : M.S. DOUBLE ENDED EYE BOLT")
    s.draw_table(
        140, cy2 + 125,
        [80, 90, 90, 90, 90, 90, 90],
        ["ITEM", "A", "B", "C", "D", "E", "F"],
        [["1", '2"', '3/4"', '1 1/2"', '3/4"', '1/2"', '1 1/2"']],
        font_size=11, aligns=["middle"] * 7
    )

    s.draw_flag_box(65, 930, 990, flags)
    s.draw_notes(65, 1180, 560, "NOTES:", [
        "1. MATERIAL: GALVANISED MILD STEEL (HOT-DIP GALVANISED).",
        "2. THREADING: B.S. WHITWORTH THREAD TO SUIT STANDARD NUTS.",
        "3. EYE INTERNAL DIAMETER: 1 1/4\" DIA. (31.75 MM) IN BOTH FIGS. 1 & 2."
    ])
    s.draw_title_block(w=440, h=175)
    s.save("SVG/003_RE-LF-6.svg")

    save_json(3, {
        "page": 3,
        "index_sl": "3",
        "drg_no": "RE/LF/6",
        "title": "M.S. EYE BOLTS (GALVD)",
        "index_title": "M.S. Eye-Bolt",
        "scale": "N.T.S.",
        "units": "inch",
        "date": "31.5.90",
        "reproduced_from": "RE/LF/6 DT. 6.4.72 WITH REVISIONS",
        "source_jpg": "JPEG/Microsoft Word - drawing._005.jpg",
        "svg_file": "SVG/003_RE-LF-6.svg",
        "bom_type": "Derived",
        "bom_items": [
            {"mark_no": "Fig.1-I", "item_name": "M.S. Eye Bolt (Item I)", "specification": "D = 3/4\" dia, A = 3\", eye bore 1-1/4\" dia, with 2 hex nuts", "material": "Galvanised Mild Steel", "qty": "As reqd.", "unit": "No.", "ref_drg": "RE/LF/6", "bom_source": "Derived from Drawing"},
            {"mark_no": "Fig.1-II", "item_name": "M.S. Eye Bolt (Item II)", "specification": "D = 3/4\" dia, A = 2-1/2\", eye bore 1-1/4\" dia, with 2 hex nuts", "material": "Galvanised Mild Steel", "qty": "As reqd.", "unit": "No.", "ref_drg": "RE/LF/6", "bom_source": "Derived from Drawing"},
            {"mark_no": "Fig.1-III", "item_name": "M.S. Eye Bolt (Item III)", "specification": "D = 5/8\" dia, A = 3\", eye bore 1-1/4\" dia, with 2 hex nuts", "material": "Galvanised Mild Steel", "qty": "As reqd.", "unit": "No.", "ref_drg": "RE/LF/6", "bom_source": "Derived from Drawing"},
            {"mark_no": "Fig.2-1", "item_name": "M.S. Double Ended Eye Bolt (Item 1)", "specification": "D = 3/4\" dia, A = 2\", B = 3/4\", C = 1-1/2\", E = 1/2\" pin, F = 1-1/2\" clevis width, lock nut", "material": "Galvanised Mild Steel", "qty": "As reqd.", "unit": "No.", "ref_drg": "RE/LF/6", "bom_source": "Derived from Drawing"}
        ],
        "inconsistencies": flags,
        "notes": ["Reproduced from Drg. No. RE/LF/6 dt. 6.4.72 with revisions."]
    })


def gen_page_004():
    # RE/LF/10 - Details of M.S. Clamp & C.I. Packing Piece - Portrait
    flags = [
        {
            "id": "INC-004-1",
            "category": "Table Value Error",
            "severity": "High",
            "summary": "In Fig. 1 table, 105 LBS rail lists B = 3 7/8\" which is impossible for a 105 lb rail (90 lb is 5 3/8\" and Fig. 3 lists 105 lb B = 5 7/8\").",
            "printed": "105 LBS -> B = 3 7/8\"",
            "corrected": "105 LBS -> B = 5 7/8\"",
            "action_in_svg": "Corrected B = 5 7/8\" in Fig. 1 table and flagged."
        },
        {
            "id": "INC-004-2",
            "category": "Cross-Reference Rail Error",
            "severity": "High",
            "summary": "Cross-check with RE/HT/50 (B.S. Flat Bottom Rails) shows 75R has Height = 5 1/16\" (128.59 mm) and Foot = 4 13/16\" (122.24 mm). Fig. 3 prints A = 5 7/16\" and B = 4 3/16\" (missing leading '1' in 13/16\").",
            "printed": "Fig.3 75 Lbs: A = 5 7/16\", B = 4 3/16\"",
            "corrected": "75R: Height = 5 1/16\", Foot = 4 13/16\"",
            "action_in_svg": "Corrected Fig. 3 75 Lbs values to 5 1/16\" & 4 13/16\" and flagged."
        },
        {
            "id": "INC-004-3",
            "category": "Dimension Label Swap",
            "severity": "High",
            "summary": "Fig. 1 and Fig. 3 swap labels A and B on the rail profile: in the tables, A = rail height and B = foot width (e.g. 90R: A=5 5/8\", B=5 3/8\"), but Fig. 1 draws A horizontally while Fig. 3 draws A vertically.",
            "printed": "Fig.1: A horizontal, B vertical; Fig.3: A vertical, B horizontal",
            "corrected": "Consistent convention: Rail Height = A (vertical), Rail Foot Width = B (horizontal) in both views.",
            "action_in_svg": "Aligned Fig. 1 and Fig. 3 dimension labels to match table columns (A=Height, B=Foot Width)."
        },
        {
            "id": "INC-004-4",
            "category": "Table Value Error",
            "severity": "High",
            "summary": "In Fig. 2 (C.I. Packing Piece), 90 LBS rail prints D = 3/4\" (impossible between 90.6 Lbs = 3 3/8\" and 75 Lbs = 3\"); missing leading integer '3' -> 3 1/4\". Top-left table also omits item numbers 1 & 2.",
            "printed": "90 LBS -> D = 3/4\"; Top-left table rows both say 'ITEM'",
            "corrected": "90 LBS -> D = 3 1/4\" (or 3 3/8\"); numbered ITEM 1 & ITEM 2.",
            "action_in_svg": "Corrected D = 3 1/4\" in Fig. 2 table and numbered ITEM 1, ITEM 2."
        }
    ]
    s = CadSheet(
        page_no=4,
        drg_no="RE/LF/10",
        title="DETAILS OF M.S. CLAMP & C.I. PACKING PIECE",
        scale='3" = 1 FT.',
        date="2.6.90",
        units="ALL DIMENSIONS ARE IN INCHES.",
        orientation="portrait",
        dept="R.E. HQ.",
        reproduced_from="THIS DRG. REPRODUCED FROM DRG. NO. RE/LF/10 DATED 3-6-72 WITH REVISIONS."
    )

    # Top-left fastener flat size table
    s.draw_table(
        70, 62,
        [75, 65, 65, 90],
        ["ITEM", "Y", "Z", "X (HOLE)"],
        [["1", '3/8"', '3"', '13/16" DIA'], ["2", '3/8"', '2"', '11/16" DIA']],
        font_size=10, aligns=["middle"] * 4
    )

    # FIG 1: M.S. CLAMP (top-left/center, x=150..500, y=185..480)
    cx1, y_bot1 = 300, 325
    w_in1 = 155  # represents B (foot width)
    h_in1 = 150  # represents A (rail height)
    c_w1 = 76    # head width C
    t1 = 10      # Y thickness
    # Outer clamp U-strap wrapping upright rail
    pts1 = [
        (cx1 - w_in1/2 - 68, y_bot1),
        (cx1 - w_in1/2 - 68, y_bot1 - t1),
        (cx1 - w_in1/2 - t1, y_bot1 - t1),
        (cx1 - c_w1/2 - t1, y_bot1 - h_in1 - t1),
        (cx1 + c_w1/2 + t1, y_bot1 - h_in1 - t1),
        (cx1 + w_in1/2 + t1, y_bot1 - t1),
        (cx1 + w_in1/2 + 68, y_bot1 - t1),
        (cx1 + w_in1/2 + 68, y_bot1),
        (cx1 + w_in1/2, y_bot1),
        (cx1 + c_w1/2, y_bot1 - h_in1),
        (cx1 - c_w1/2, y_bot1 - h_in1),
        (cx1 - w_in1/2, y_bot1),
    ]
    s.poly(pts1, cls="outline", fill="#e2e8f0")
    # Bolt holes on ears (1" from end, 1 3/8" from inside)
    for sign in (-1, 1):
        hx = cx1 + sign * (w_in1/2 + 38)
        s.line(hx, y_bot1 - t1 - 14, hx, y_bot1 + 14, cls="center")
    # Plan view of strap below Fig 1
    py1 = y_bot1 + 92
    s.rect(cx1 - w_in1/2 - 68, py1 - 22, w_in1 + 136, 44, cls="outline", fill="#f8fafc")
    for sign in (-1, 1):
        hx = cx1 + sign * (w_in1/2 + 38)
        s.circle(hx, py1, 8, cls="outline", fill="#ffffff")
        s.centerline_cross(hx, py1, 14, 28)
    s.text(cx1, py1 + 4, "M.S. FLAT (Z)", size=10, anchor="middle", weight="600")
    s.dim_h(cx1 - w_in1/2, cx1 + w_in1/2, y_bot1, 'B + 1/16"', side="top", offset=16, flag=True)
    s.dim_h(cx1 - w_in1/2 - 38, cx1 + w_in1/2 + 38, y_bot1, 'B + 2 13/16"', side="bottom", offset=24, flag=True)
    s.dim_h(cx1 - w_in1/2 - 68, cx1 + w_in1/2 + 68, y_bot1, 'B + 4 13/16"', side="bottom", offset=48, flag=True)
    s.dim_v(cx1 - w_in1/2 - 68, y_bot1 - h_in1, y_bot1, "A (HEIGHT)", side="left", offset=28, flag=True)
    s.dim_h(cx1 - c_w1/2, cx1 + c_w1/2, y_bot1 - h_in1, "C", side="top", offset=22)

    s.view_title(cx1, py1 + 50, "M.S. CLAMP — FIG. NO. 1")
    s.draw_table(
        80, py1 + 70,
        [105, 110, 110, 110],
        ["RAIL", "A (Height)", "B (Foot)", "C (Head)"],
        [
            ["105 LBS", '6 1/8"', '5 7/8" *', '2 13/16"'],
            ["90.6 LBS", '6"', '5 3/8"', '2 21/32"'],
            ["90 LBS", '5 5/8"', '5 3/8"', '2 5/8"'],
            ["75 LBS", '5 1/16"', '4 13/16"', '2 7/16"']
        ],
        font_size=10, aligns=["middle"] * 4
    )

    # FIG 2: C.I. PACKING PIECE (top-right, x=750, y=200)
    px2, py2 = 760, 210
    s.poly([
        (px2 - 90, py2 + 40), (px2 - 90, py2), (px2 - 48, py2),
        (px2 - 48, py2 - 28), (px2 + 48, py2 - 28), (px2 + 48, py2),
        (px2 + 90, py2), (px2 + 90, py2 + 40)
    ], cls="outline", fill="#e2e8f0")
    s.rect(px2 - 14, py2 - 28, 28, 68, cls="hidden")
    s.line(px2, py2 - 42, px2, py2 + 52, cls="center")
    s.dim_h(px2 - 48, px2 + 48, py2 - 28, "E", side="top", offset=20)
    s.dim_h(px2 - 90, px2 + 90, py2 + 40, "D", side="bottom", offset=18)
    s.dim_v(px2 + 90, py2, py2 + 40, "F", side="right", offset=20, rotate_text=False)
    s.leader(px2 - 14, py2 + 12, px2 - 105, py2 + 64, '3/4" DIA CORED HOLE', align="end")
    # Plan below
    s.rect(px2 - 90, py2 + 92, 180, 72, cls="outline", fill="#f8fafc")
    s.circle(px2, py2 + 128, 14, cls="outline", fill="#ffffff")
    s.centerline_cross(px2, py2 + 128, 100, 48)
    s.dim_v(px2 + 90, py2 + 92, py2 + 164, '2 7/8"', side="right", offset=20)

    s.view_title(px2, py2 + 195, "C.I. PACKING PIECE — FIG. NO. 2")
    s.draw_table(
        595, py2 + 215,
        [85, 85, 85, 85],
        ["RAIL", "D", "E", "F"],
        [
            ["105 LBS", '3 9/16"', '1 3/4"', '1 17/32"'],
            ["90.6 LBS", '3 3/8"', '1 3/4"', '1 3/8"'],
            ["90 LBS", '3 1/4" *', '1 5/8"', '1 3/8"'],
            ["75 LBS", '3"', '1 5/8"', '1 1/16"']
        ],
        font_size=10, aligns=["middle"] * 4
    )

    # FIG 3: M.S. CLAMP (bottom-left, y=940)
    cx3, y_bot3 = 300, 930
    w_in3 = 155
    h_in3 = 150
    c_w3 = 76
    t3 = 10
    pts3 = [
        (cx3 - w_in3/2 - 68, y_bot3),
        (cx3 - w_in3/2 - 68, y_bot3 - t3),
        (cx3 - w_in3/2 - t3, y_bot3 - t3),
        (cx3 - c_w3/2 - t3, y_bot3 - h_in3 - t3),
        (cx3 + c_w3/2 + t3, y_bot3 - h_in3 - t3),
        (cx3 + w_in3/2 + t3, y_bot3 - t3),
        (cx3 + w_in3/2 + 68, y_bot3 - t3),
        (cx3 + w_in3/2 + 68, y_bot3),
        (cx3 + w_in3/2, y_bot3),
        (cx3 + c_w3/2, y_bot3 - h_in3),
        (cx3 - c_w3/2, y_bot3 - h_in3),
        (cx3 - w_in3/2, y_bot3),
    ]
    s.poly(pts3, cls="outline", fill="#e2e8f0")
    # Schematic upright rail inside
    s.poly([
        (cx3 - w_in3/2 + 4, y_bot3), (cx3 + w_in3/2 - 4, y_bot3),
        (cx3 + w_in3/2 - 4, y_bot3 - 12), (cx3 + 10, y_bot3 - 26),
        (cx3 + 10, y_bot3 - h_in3 + 32), (cx3 + c_w3/2 - 4, y_bot3 - h_in3 + 24),
        (cx3 + c_w3/2 - 4, y_bot3 - h_in3 + 4), (cx3 - c_w3/2 + 4, y_bot3 - h_in3 + 4),
        (cx3 - c_w3/2 + 4, y_bot3 - h_in3 + 24), (cx3 - 10, y_bot3 - h_in3 + 32),
        (cx3 - 10, y_bot3 - 26), (cx3 - w_in3/2 + 4, y_bot3 - 12)
    ], cls="hidden")
    s.dim_h(cx3 - w_in3/2, cx3 + w_in3/2, y_bot3, "B (FOOT)", side="bottom", offset=16, flag=True)
    s.dim_h(cx3 - w_in3/2 - 38, cx3 + w_in3/2 + 38, y_bot3, 'B + 2 3/4"', side="bottom", offset=38)
    s.dim_h(cx3 - w_in3/2 - 68, cx3 + w_in3/2 + 68, y_bot3, 'B + 4 3/4"', side="bottom", offset=60)
    s.dim_v(cx3 - w_in3/2 - 68, y_bot3 - h_in3, y_bot3, "A (HEIGHT)", side="left", offset=28, flag=True)
    s.dim_h(cx3 - c_w3/2, cx3 + c_w3/2, y_bot3 - h_in3, "C", side="top", offset=22)

    s.view_title(cx3, y_bot3 + 90, "M.S. CLAMP — FIG. NO. 3")
    s.draw_table(
        80, y_bot3 + 110,
        [105, 110, 110, 110],
        ["RAIL", "A (Height)", "B (Foot)", "C (Head)"],
        [
            ["105 Lbs", '6 1/8"', '5 7/8"', '2 13/16"'],
            ["90.6 Lbs", '6"', '5 3/8"', '2 21/32"'],
            ["90 Lbs", '5 5/8"', '5 3/8"', '2 5/8"'],
            ["75 Lbs", '5 1/16" *', '4 13/16" *', '2 7/16"']
        ],
        font_size=10, aligns=["middle"] * 4
    )

    s.draw_flag_box(550, 560, 520, flags)
    s.draw_notes(550, 880, 520, "NOTES (* = CORRECTED VALUES):", [
        "1. CLAMP DIMENSIONS VERIFIED AGAINST B.S. FLAT BOTTOM RAIL TABLE (RE/HT/50).",
        "2. 90R RAIL: A = 142.88 MM (5 5/8\"), B = 136.53 MM (5 3/8\"), C = 66.68 MM (2 5/8\").",
        "3. 75R RAIL: A = 128.59 MM (5 1/16\"), B = 122.24 MM (4 13/16\"), C = 61.91 MM (2 7/16\").",
        "4. ALL FERROUS CLAMPS TO BE GALVANISED AFTER FABRICATION."
    ])
    s.draw_title_block(w=440, h=175)
    s.save("SVG/004_RE-LF-10.svg")

    save_json(4, {
        "page": 4,
        "index_sl": "4",
        "drg_no": "RE/LF/10",
        "title": "DETAILS OF M.S. CLAMP & C.I. PACKING PIECE",
        "index_title": "M.S. Clamp & C.I. Packing Piece for Rail Pole",
        "scale": '3" = 1 Ft.',
        "units": "inch",
        "date": "2.6.90",
        "reproduced_from": "RE/LF/10 DATED 3-6-72 WITH REVISIONS",
        "source_jpg": "JPEG/Microsoft Word - drawing._006.jpg",
        "svg_file": "SVG/004_RE-LF-10.svg",
        "bom_type": "Derived",
        "bom_items": [
            {"mark_no": "Fig.1", "item_name": "M.S. Clamp (Rail Foot / Web Clamp, Item 1 or 2)", "specification": "3/8\" x 3\" (13/16\" hole) or 3/8\" x 2\" (11/16\" hole) M.S. flat, sized to 75/90/90.6/105 lb rail", "material": "Mild Steel (Galvd)", "qty": "As reqd.", "unit": "No.", "ref_drg": "RE/LF/10", "bom_source": "Derived from Drawing"},
            {"mark_no": "Fig.2", "item_name": "C.I. Packing Piece", "specification": "Width 2-7/8\", 3/4\" dia cored hole, D/E/F sized to 75/90/90.6/105 lb rail", "material": "Cast Iron", "qty": "As reqd.", "unit": "No.", "ref_drg": "RE/LF/10", "bom_source": "Derived from Drawing"},
            {"mark_no": "Fig.3", "item_name": "M.S. Clamp (Profile Clamp)", "specification": "3/8\" thick M.S. flat, overall B + 4-3/4\", hole c/c B + 2-3/4\"", "material": "Mild Steel (Galvd)", "qty": "As reqd.", "unit": "No.", "ref_drg": "RE/LF/10", "bom_source": "Derived from Drawing"}
        ],
        "inconsistencies": flags,
        "notes": ["Reproduced from Drg. No. RE/LF/10 dated 3-6-72 with revisions."]
    })


def gen_page_005():
    # RE/LF/11 - Details of Wood Pole Support and Fitting - Portrait
    flags = [
        {
            "id": "INC-005-1",
            "category": "Title Typo & Missing Units",
            "severity": "Low",
            "summary": "Title block prints 'DETAILSS OF WOOD POLE SUPPORT AND. FITTING'; general units note ('INCHES') is omitted.",
            "printed": "DETAILSS ... AND. FITTING",
            "corrected": "DETAILS OF WOOD POLE SUPPORT AND FITTING FOR 33 K.V. & 11 K.V. LINE.",
            "action_in_svg": "Corrected spelling in title block and added ALL DIMENSIONS ARE IN INCHES."
        }
    ]
    s = CadSheet(
        page_no=5,
        drg_no="RE/LF/11",
        title="DETAILS OF WOOD POLE SUPPORT AND FITTING FOR 33 K.V. & 11 K.V. LINE.",
        scale='3/8" = 1\'-0"',
        date="2.7.90",
        units="ALL DIMENSIONS ARE IN INCHES.",
        orientation="portrait",
        dept="R.E. HQ.",
        reproduced_from="THIS DRG. IS REPRODUCED FROM DRG. NO. RE/LF/11 DATED 5.6.72 WITH REVISIONS."
    )

    # FIG 1: 2 1/2" x 3/8" M.S. STAY CLAMP (scale: 1 inch = 38 px)
    sc = 38.0
    cx = 460
    # Plan view at y=195
    py1 = 195
    len_tot = 10.5 * sc  # 1 + 8.5 + 1 = 10.5 in
    w_clamp = 2.5 * sc
    s.rect(cx - len_tot / 2, py1 - w_clamp / 2, len_tot, w_clamp, cls="outline", fill="#f8fafc")
    # Pole arc dashed
    s.circle(cx, py1, 3.0 * sc, cls="hidden")
    for sign in (-1, 1):
        bx = cx + sign * (4.25 * sc)
        s.circle(bx, py1, 14, cls="outline", fill="#e2e8f0")
        s.draw_hex_nut(bx, py1, 28, 36)
        s.centerline_cross(bx, py1, 24, w_clamp / 2 + 16)
    s.dim_h(cx - 5.25 * sc, cx - 4.25 * sc, py1 - w_clamp / 2, '1"', side="top", offset=16)
    s.dim_h(cx - 4.25 * sc, cx + 4.25 * sc, py1 - w_clamp / 2, '8 1/2"', side="top", offset=16)
    s.dim_h(cx + 4.25 * sc, cx + 5.25 * sc, py1 - w_clamp / 2, '1"', side="top", offset=16)
    s.dim_v(cx + 5.25 * sc, py1 - w_clamp / 2, py1 + w_clamp / 2, '2 1/2"', side="right", offset=22)

    # Elevation of Stay Clamp at y=395
    ey1 = 395
    gap = 1.5 * sc
    t = 0.375 * sc
    r_in = 3.0 * sc
    r_out = r_in + t
    # Upper and lower curved clamp halves separated by 1 1/2" gap
    # Upper half: flat ear y = ey1 - gap/2 - t .. ey1 - gap/2, curved arc above pole
    dx_in = math.sqrt(max(r_in**2 - (gap / 2)**2, 1))
    dx_out = math.sqrt(max(r_out**2 - (gap / 2)**2, 1))
    # Upper strap
    d_up = (
        f"M {cx - 5.25*sc:.2f},{ey1 - gap/2:.2f} L {cx - dx_in:.2f},{ey1 - gap/2:.2f} "
        f"A {r_in:.2f},{r_in:.2f} 0 0 1 {cx + dx_in:.2f},{ey1 - gap/2:.2f} "
        f"L {cx + 5.25*sc:.2f},{ey1 - gap/2:.2f} L {cx + 5.25*sc:.2f},{ey1 - gap/2 - t:.2f} "
        f"L {cx + dx_out:.2f},{ey1 - gap/2 - t:.2f} "
        f"A {r_out:.2f},{r_out:.2f} 0 0 0 {cx - dx_out:.2f},{ey1 - gap/2 - t:.2f} "
        f"L {cx - 5.25*sc:.2f},{ey1 - gap/2 - t:.2f} Z"
    )
    d_dn = (
        f"M {cx - 5.25*sc:.2f},{ey1 + gap/2:.2f} L {cx - dx_in:.2f},{ey1 + gap/2:.2f} "
        f"A {r_in:.2f},{r_in:.2f} 0 0 0 {cx + dx_in:.2f},{ey1 + gap/2:.2f} "
        f"L {cx + 5.25*sc:.2f},{ey1 + gap/2:.2f} L {cx + 5.25*sc:.2f},{ey1 + gap/2 + t:.2f} "
        f"L {cx + dx_out:.2f},{ey1 + gap/2 + t:.2f} "
        f"A {r_out:.2f},{r_out:.2f} 0 0 1 {cx - dx_out:.2f},{ey1 + gap/2 + t:.2f} "
        f"L {cx - 5.25*sc:.2f},{ey1 + gap/2 + t:.2f} Z"
    )
    s.path(d_up, cls="outline", fill="#e2e8f0")
    s.path(d_dn, cls="outline", fill="#e2e8f0")
    s.circle(cx, ey1, r_in, cls="hidden")
    s.centerline_cross(cx, ey1, 5.8 * sc, r_out + 24)
    # Bolts on both sides
    for sign in (-1, 1):
        bx = cx + sign * 4.25 * sc
        s.rect(bx - 9, ey1 - 1.75 * sc, 18, 3.5 * sc, cls="outline", fill="#ffffff")
        s.draw_hex_nut(bx, ey1 - gap / 2 - t - 10, 26, 16)
        s.draw_hex_nut(bx, ey1 + gap / 2 + t + 10, 26, 16)
    s.dim_v(cx + 5.25 * sc, ey1 - gap / 2 - t, ey1 - gap / 2, '3/8"', side="right", offset=16, rotate_text=False)
    s.dim_v(cx + 5.25 * sc, ey1 - gap / 2, ey1 + gap / 2, '1 1/2"', side="right", offset=16, rotate_text=False)
    s.dim_v(cx + 5.25 * sc, ey1 + gap / 2, ey1 + gap / 2 + t, '3/8"', side="right", offset=16, rotate_text=False)
    s.leader(cx + 35, ey1 - 45, cx - 25, ey1 + 35, '6" DIA. POLE')
    s.leader(cx + 4.25 * sc + 13, ey1 - gap / 2 - t - 10, cx + 5.6 * sc, ey1 - 90, ['3/4" DIA. x 3 1/2" LONG HEX. BOLTS & NUTS', 'WITH ONE STD. WASHER (2 SETS)'])
    s.view_title(cx, ey1 + r_out + 38, 'FIG. 1 : 2 1/2" x 3/8" M.S. STAY CLAMP')

    # FIG 2: DOUBLE ENDED EYE BOLT (9" Whitworth thread) at y=760
    cy2 = 760
    sc2 = 40.0
    eye_cx2 = 220
    r_in2 = 0.625 * sc2  # 1 1/4" dia
    r_out2 = (0.625 + 0.75) * sc2
    s.circle(eye_cx2, cy2, r_out2, cls="outline", fill="#f8fafc")
    s.circle(eye_cx2, cy2, r_in2, cls="outline", fill="#ffffff")
    s.centerline_cross(eye_cx2, cy2, r_out2 + 16, r_out2 + 16)
    s.text(eye_cx2, cy2 + 4, '1 1/4" φ', size=10.5, anchor="middle", weight="700", cls="dim-text")
    # Welded neck + 9" threaded shank
    sh_x0 = eye_cx2 + r_out2 - 4
    sh_x1 = sh_x0 + 9.0 * sc2
    sh_h = 0.75 * sc2
    s.rect(sh_x0, cy2 - sh_h / 2, sh_x1 - sh_x0, sh_h, cls="outline", fill="#ffffff")
    for tx in range(int(sh_x0) + 52, int(sh_x1) - 4, 7):
        s.line(tx, cy2 - sh_h / 2, tx - 2, cy2 + sh_h / 2, cls="thin")
    s.draw_hex_nut(sh_x0 + 28, cy2, 24, 46)
    s.rect(sh_x1 - 54, cy2 - 26, 8, 52, cls="outline", fill="#cbd5e1")  # Std washer
    # Clevis fork on right
    c_x0 = sh_x1
    c_x1 = c_x0 + 0.75 * sc2
    pin_x = c_x1
    end_x = pin_x + 1.5 * sc2
    s.rect(c_x0 - 14, cy2 - 42, 14, 84, cls="outline", fill="#e2e8f0")
    s.path(f"M {c_x0},{cy2 - 42} L {pin_x},{cy2 - 42} A 42,42 0 0 1 {pin_x},{cy2 + 42} L {c_x0},{cy2 + 42} Z", cls="outline", fill="#f8fafc")
    s.rect(c_x0, cy2 - 18, 42, 36, cls="outline", fill="#ffffff")
    s.rect(pin_x - 8, cy2 - 50, 16, 100, cls="outline", fill="#cbd5e1")
    s.line(eye_cx2 - r_out2 - 16, cy2, end_x + 20, cy2, cls="center")
    s.line(pin_x, cy2 - 58, pin_x, cy2 + 58, cls="center")

    s.dim_h(sh_x0 + 40, c_x0, cy2 + 56, '9" WHITWORTH THREAD', side="bottom", offset=16)
    s.dim_h(c_x0, pin_x, cy2 - 56, '3/4"', side="top", offset=16)
    s.dim_h(pin_x, end_x - 16, cy2 - 56, '1 1/2"', side="top", offset=16)
    s.dim_v(end_x + 14, cy2 - 21, cy2 + 21, '1 1/2"', side="right", offset=14, rotate_text=False)
    s.leader(sh_x0 + 8, cy2 + 12, sh_x0 + 25, cy2 + 62, "WELDED")
    s.leader(sh_x1 - 50, cy2 - 26, sh_x1 - 65, cy2 - 68, "STD. WASHER")
    s.leader(sh_x0 + 180, cy2 + 15, sh_x0 + 200, cy2 + 48, '3/4" φ')
    s.view_title(460, cy2 + 115, "FIG. 2 : DOUBLE ENDED EYE BOLT")

    s.draw_flag_box(65, 960, 990, flags)
    s.draw_notes(65, 1140, 560, "NOTES:", [
        "1. ALL FERROUS FITTINGS SHALL BE HOT-DIP GALVANISED.",
        "2. STAY CLAMP SIZED FOR 6\" DIA. WOOD POLE WITH 1-1/2\" CLAMP GAP.",
        "3. DOUBLE ENDED EYE BOLT WITH 3/4\" DIA. WHITWORTH THREADED SHANK (9\" LONG)."
    ])
    s.draw_title_block(w=440, h=175)
    s.save("SVG/005_RE-LF-11.svg")

    save_json(5, {
        "page": 5,
        "index_sl": "5",
        "drg_no": "RE/LF/11",
        "title": "DETAILS OF WOOD POLE SUPPORT AND FITTING FOR 33 K.V. & 11 K.V. LINE",
        "index_title": "Stay Clamp & Eye-Bolt For Wood Pole",
        "scale": '3/8" = 1\'-0"',
        "units": "inch",
        "date": "2.7.90",
        "reproduced_from": "RE/LF/11 DATED 5.6.72 WITH REVISIONS",
        "source_jpg": "JPEG/Microsoft Word - drawing._024.jpg",
        "svg_file": "SVG/005_RE-LF-11.svg",
        "bom_type": "Derived",
        "bom_items": [
            {"mark_no": "Fig.1", "item_name": "M.S. Stay Clamp (2 halves)", "specification": "2-1/2\" x 3/8\" M.S. flat formed for 6\" dia. wood pole, 8-1/2\" bolt c/c, 10-1/2\" overall", "material": "Galvanised Mild Steel", "qty": "1", "unit": "Set", "ref_drg": "RE/LF/11", "bom_source": "Derived from Drawing"},
            {"mark_no": "Fig.1-B", "item_name": "Hex Bolts, Nuts & Std. Washers", "specification": "3/4\" dia. x 3-1/2\" long hex bolt & nut with 1 std. washer", "material": "Galvanised Mild Steel", "qty": "2", "unit": "Sets", "ref_drg": "RE/LF/11", "bom_source": "Derived from Drawing"},
            {"mark_no": "Fig.2", "item_name": "Double Ended Eye Bolt", "specification": "3/4\" dia. shank with 9\" Whitworth thread, 1-1/4\" dia. welded eye, 3/4\" + 1-1/2\" clevis, std. washer", "material": "Galvanised Mild Steel", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/11", "bom_source": "Derived from Drawing"}
        ],
        "inconsistencies": flags,
        "notes": ["Reproduced from Drg. No. RE/LF/11 dated 5.6.72 with revisions."]
    })


if __name__ == "__main__":
    gen_page_001()
    gen_page_002()
    gen_page_003()
    gen_page_004()
    gen_page_005()
    print("Generated Pages 1-5 SVGs and JSONs successfully.")
