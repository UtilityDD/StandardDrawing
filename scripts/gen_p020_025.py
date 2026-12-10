"""Generate clean CAD SVGs, BOM JSONs, and Consistency Flags for Pages 20 to 25."""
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


def draw_shackle_insulator_dashed(s: CadSheet, cx: float, y_top: float, sc: float) -> None:
    """Draw standard Type-I shackle insulator (75h x 90 dia) in dashed outline."""
    h = 75 * sc
    y_bot = y_top + h
    r_top_face = 20 * sc
    r_bot_face = 20 * sc
    r_top_shed = 45 * sc
    r_bot_shed = 42.5 * sc
    r_neck = 27.5 * sc
    r_bore = 7.5 * sc

    # Center bore dashed lines
    s.line(cx - r_bore, y_top, cx - r_bore, y_bot, cls="hidden")
    s.line(cx + r_bore, y_top, cx + r_bore, y_bot, cls="hidden")

    # Left and right symmetric silhouette paths
    for sign in (-1, 1):
        pts = [
            (cx + sign * r_top_face, y_top),
            (cx + sign * (r_top_face + 6 * sc), y_top + 4 * sc),
            (cx + sign * r_top_shed, y_top + 14 * sc),
            (cx + sign * r_top_shed, y_top + 26 * sc),
            (cx + sign * (r_neck + 5 * sc), y_top + 31 * sc),
            (cx + sign * r_neck, y_top + 37 * sc),
            (cx + sign * (r_neck + 5 * sc), y_top + 43 * sc),
            (cx + sign * r_bot_shed, y_top + 50 * sc),
            (cx + sign * r_bot_shed, y_top + 58 * sc),
            (cx + sign * (r_bot_face + 5 * sc), y_top + 66 * sc),
            (cx + sign * r_bot_face, y_bot),
        ]
        p_str = " ".join(
            ("M " if i == 0 else "L ") + f"{px:.2f},{py:.2f}" for i, (px, py) in enumerate(pts)
        )
        s.path(p_str, cls="hidden")
    s.line(cx - r_top_face, y_top, cx + r_top_face, y_top, cls="hidden")
    s.line(cx - r_bot_face, y_bot, cx + r_bot_face, y_bot, cls="hidden")


def gen_page_020():
    # RE/LF/38 - Details of Shackle Insulator Fittings - Landscape (1600 x 1131)
    flags = [
        {
            "id": "INC-020-1",
            "category": "Units Note Grammar",
            "severity": "Low",
            "summary": "Units note prints singular 'ALL DIMENSION ARE IN MILLIMETRES' instead of 'ALL DIMENSIONS ARE IN MILLIMETRES'.",
            "printed": "ALL DIMENSION ARE IN MILLIMETRES",
            "corrected": "ALL DIMENSIONS ARE IN MILLIMETRES.",
            "action_in_svg": "Corrected plural grammar in units note."
        },
        {
            "id": "INC-020-2",
            "category": "Dimension & Cross-Arm Note Conflict",
            "severity": "Medium",
            "summary": "Cross-arm end of horizontal assembly draws a 50 mm strap gap with 65 mm below (50 + 65 = 115 mm bolt), ignoring the 3 mm top strap thickness; meanwhile Note states max cross-arm size is 75 mm (which leaves 3+75+3+3+11 = 95 mm stack on 115 mm bolt). On the 75 mm insulator bolts, 65 mm denotes the threaded length (50 mm unthreaded shank + 65 mm thread = 115 mm).",
            "printed": "50 mm cross-arm gap + 65 mm = 115 mm; Note: max cross-arm 75 mm; 65 mm overlaps 75 mm at insulator.",
            "corrected": "Modeled 115 mm M12 bolts with 50 mm unthreaded shank + 65 mm threaded length (sufficient for 75 mm insulator and 50–75 mm cross-arm); clarified 65 mm as thread length.",
            "action_in_svg": "Drawn with exact 3 mm / 6 mm straps, 50 mm shank + 65 mm thread, and flagged dimension overlap."
        },
        {
            "id": "INC-020-3",
            "category": "Bolt Diameter / Nut Annotation",
            "severity": "Low",
            "summary": "Left bolt shows both a horizontal '12' (M12 bolt diameter) at tip and a vertical '12' across the hex nut/washer stack (standard M12 hex nut ~10 mm + 3 mm spring washer = 13 mm).",
            "printed": "Vertical '12' at nut + horizontal '12' at shank.",
            "corrected": "Retained M12 bolt diameter and clarified 12 mm nut/washer height callout.",
            "action_in_svg": "Preserved clear M12 shank and nut height dimensions."
        }
    ]

    s = CadSheet(
        page_no=20,
        drg_no="RE/LF/38",
        title="DETAILS OF SHACKLE INSULATOR FITTINGS",
        scale="FULL SIZE",
        date="2-6-90",
        units="ALL DIMENSIONS ARE IN MILLIMETRES.",
        orientation="landscape",
        dept="R.E. HQ.",
        checked_by="DE (TECH)",
        reproduced_from="THIS DRAWING IS REPRODUCED FROM DRG. NO. RE/LF/38 DATED 28-2-78 WITH REVISIONS."
    )

    sc = 2.5  # 2.5 px per mm

    # --- LEFT ASSEMBLY: HORIZONTAL CROSS-ARM MOUNTING (TWO 3x30 STRAPS) ---
    bx1 = 235.0
    bx2 = bx1 + 145.0 * sc  # 597.5
    strap_x0 = bx1 - 20.0 * sc  # 185.0
    strap_x1 = bx2 + 20.0 * sc  # 647.5
    strap_t = 3.0 * sc  # 7.5 px

    y_mid = 335.0
    ins_h = 75.0 * sc  # 187.5 px
    y_ins_top = y_mid - ins_h / 2.0  # 241.25
    y_ins_bot = y_mid + ins_h / 2.0  # 428.75

    ca_h = 50.0 * sc  # 125.0 px
    y_ca_top = y_mid - ca_h / 2.0  # 272.5
    y_ca_bot = y_mid + ca_h / 2.0  # 397.5

    # Dashed shackle insulator inside left bolt
    draw_shackle_insulator_dashed(s, bx1, y_ins_top, sc)

    # Bent 3x30 top and bottom straps
    bend_x1 = bx1 + 42.0 * sc
    bend_x2 = bx2 - 22.0 * sc
    top_strap_pts = [
        (strap_x0, y_ins_top - strap_t),
        (bend_x1, y_ins_top - strap_t),
        (bend_x2, y_ca_top - strap_t),
        (strap_x1, y_ca_top - strap_t),
        (strap_x1, y_ca_top),
        (bend_x2, y_ca_top),
        (bend_x1, y_ins_top),
        (strap_x0, y_ins_top),
    ]
    bot_strap_pts = [
        (strap_x0, y_ins_bot),
        (bend_x1, y_ins_bot),
        (bend_x2, y_ca_bot),
        (strap_x1, y_ca_bot),
        (strap_x1, y_ca_bot + strap_t),
        (bend_x2, y_ca_bot + strap_t),
        (bend_x1, y_ins_bot + strap_t),
        (strap_x0, y_ins_bot + strap_t),
    ]
    s.poly(top_strap_pts, cls="outline", fill="#e2e8f0")
    s.poly(bot_strap_pts, cls="outline", fill="#e2e8f0")

    # Left bolt (M12 x 115, 65 mm thread)
    bw = 12.0 * sc  # 30 px
    head_h = 9.0 * sc  # 22.5 px
    bolt_len = 115.0 * sc  # 287.5 px
    th_len = 65.0 * sc  # 162.5 px
    sw_h = 3.0 * sc  # 7.5 px
    nut_h = 10.5 * sc  # 26.25 px

    y_b1_top = y_ins_top - strap_t
    y_b1_bot = y_b1_top + bolt_len
    y_b1_th = y_b1_bot - th_len
    s.draw_hex_nut(bx1, y_b1_top - head_h / 2.0, bw * 1.75, head_h)
    s.rect(bx1 - bw / 2.0, y_b1_top, bw, bolt_len - th_len, cls="outline", fill="#ffffff")
    s.draw_thread(bx1, y_b1_th, y_b1_bot, bw, pitch=4.0)
    # 14 dia holes in straps (hidden)
    hw = 14.0 * sc
    s.line(bx1 - hw / 2.0, y_ins_top - strap_t, bx1 - hw / 2.0, y_ins_top, cls="hidden")
    s.line(bx1 + hw / 2.0, y_ins_top - strap_t, bx1 + hw / 2.0, y_ins_top, cls="hidden")
    s.line(bx1 - hw / 2.0, y_ins_bot, bx1 - hw / 2.0, y_ins_bot + strap_t, cls="hidden")
    s.line(bx1 + hw / 2.0, y_ins_bot, bx1 + hw / 2.0, y_ins_bot + strap_t, cls="hidden")
    # Spring washer & nut
    s.rect(bx1 - bw * 0.9, y_ins_bot + strap_t, bw * 1.8, sw_h, cls="outline", fill="#cbd5e1")
    s.draw_hex_nut(bx1, y_ins_bot + strap_t + sw_h + nut_h / 2.0, bw * 1.75, nut_h)
    s.line(bx1, y_b1_top - head_h - 14, bx1, y_b1_bot + 16, cls="center")

    # Right bolt (M12 x 115, 65 mm thread)
    y_b2_top = y_ca_top - strap_t
    y_b2_bot = y_b2_top + bolt_len
    y_b2_th = y_b2_bot - th_len
    s.draw_hex_nut(bx2, y_b2_top - head_h / 2.0, bw * 1.75, head_h)
    s.rect(bx2 - bw / 2.0, y_b2_top, bw, bolt_len - th_len, cls="outline", fill="#ffffff")
    s.draw_thread(bx2, y_b2_th, y_b2_bot, bw, pitch=4.0)
    s.line(bx2 - hw / 2.0, y_ca_top - strap_t, bx2 - hw / 2.0, y_ca_top, cls="hidden")
    s.line(bx2 + hw / 2.0, y_ca_top - strap_t, bx2 + hw / 2.0, y_ca_top, cls="hidden")
    s.line(bx2 - hw / 2.0, y_ca_bot, bx2 - hw / 2.0, y_ca_bot + strap_t, cls="hidden")
    s.line(bx2 + hw / 2.0, y_ca_bot, bx2 + hw / 2.0, y_ca_bot + strap_t, cls="hidden")
    s.rect(bx2 - bw * 0.9, y_ca_bot + strap_t, bw * 1.8, sw_h, cls="outline", fill="#cbd5e1")
    s.draw_hex_nut(bx2, y_ca_bot + strap_t + sw_h + nut_h / 2.0, bw * 1.75, nut_h)
    s.line(bx2, y_b2_top - head_h - 14, bx2, y_b2_bot + 16, cls="center")

    # Dimensions on Left Assembly
    s.dim_h(strap_x0, bx1, y_b1_top - head_h, "20", side="top", offset=20, ext_y1=y_ins_top - strap_t, ext_y2=y_b1_top - head_h)
    s.dim_h(bx1, bx2, y_b1_top - head_h, "145", side="top", offset=20, ext_y1=y_b1_top - head_h, ext_y2=y_b2_top - head_h)
    s.dim_h(bx2, strap_x1, y_b1_top - head_h, "20", side="top", offset=20, ext_y1=y_b2_top - head_h, ext_y2=y_ca_top - strap_t)
    s.dim_v(strap_x0, y_ins_top, y_ins_bot, "75", side="left", offset=28, ext_x1=bx1 - 45 * sc)
    s.dim_v(strap_x0, y_b1_th, y_b1_bot, "65 (THRD)", side="left", offset=58, flag=True, ext_x1=bx1 - bw / 2.0, ext_x2=bx1 - bw / 2.0)
    s.dim_v(strap_x0, y_b1_top, y_b1_bot, "115", side="left", offset=88, ext_x1=bx1 - bw / 2.0, ext_x2=bx1 - bw / 2.0)
    s.dim_v(bx1 - bw * 0.9, y_ins_bot + strap_t, y_ins_bot + strap_t + sw_h + nut_h, "12", side="left", offset=16, rotate_text=False)
    s.dim_h(bx1 - bw / 2.0, bx1 + bw / 2.0, y_b1_bot, "12", side="bottom", offset=18)

    s.dim_v(strap_x1, y_ca_top, y_ca_bot, "50*", side="right", offset=26, flag=True)
    s.dim_v(strap_x1, y_b2_th, y_b2_bot, "65*", side="right", offset=56, flag=True, ext_x1=bx2 + bw / 2.0, ext_x2=bx2 + bw / 2.0)
    s.dim_v(strap_x1, y_b2_top, y_b2_bot, "115", side="right", offset=86, ext_x1=bx2 + bw / 2.0, ext_x2=bx2 + bw / 2.0)
    s.dim_h(bx2 - bw / 2.0, bx2 + bw / 2.0, y_b2_bot, "12", side="bottom", offset=18)

    # Leaders on Left Assembly
    s.leader(bx1 + hw / 2.0, y_ins_top - strap_t / 2.0, bx1 + 52, y_ins_top + 28, "14 φ HOLE")
    s.leader(bx2 + hw / 2.0, y_ca_top - strap_t / 2.0, bx2 + 52, y_ca_top + 25, "14 φ HOLE")
    s.leader(bx1 + 110, y_ins_top + 18, bx1 + 150, y_ins_top + 68, "STRAPS 3 x 30")
    s.leader(bx1 + 26, y_ins_bot + strap_t + sw_h / 2.0, bx1 + 95, y_ins_bot + 45, "SPRING WASHER 3 mm THICK")

    s.view_title(415, 625, "DETAILS OF FITTINGS FOR SHACKLE INSULATOR TYPE-I (AS PER IS: 7935-1975)")

    # --- RIGHT ASSEMBLY: VERTICAL FORMATION U-STRAP (6x30) ---
    bx3 = 1045.0
    u_x0 = bx3 - 20.0 * sc  # 995.0
    u_x1 = bx3 + 105.0 * sc  # 1307.5
    ut = 6.0 * sc  # 15.0 px

    draw_shackle_insulator_dashed(s, bx3, y_ins_top, sc)

    # U-strap 6x30
    u_pts = [
        (u_x0, y_ins_top - ut),
        (u_x1, y_ins_top - ut),
        (u_x1, y_ins_bot + ut),
        (u_x0, y_ins_bot + ut),
        (u_x0, y_ins_bot),
        (u_x1 - ut, y_ins_bot),
        (u_x1 - ut, y_ins_top),
        (u_x0, y_ins_top),
    ]
    s.poly(u_pts, cls="outline", fill="#e2e8f0")
    # 14 dia back hole
    s.line(u_x1 - ut, y_mid - hw / 2.0, u_x1, y_mid - hw / 2.0, cls="hidden")
    s.line(u_x1 - ut, y_mid + hw / 2.0, u_x1, y_mid + hw / 2.0, cls="hidden")
    s.line(u_x1 - ut - 12, y_mid, u_x1 + 16, y_mid, cls="center")

    # Bolt on U-strap (115 mm from top of top 6 mm arm)
    y_b3_top = y_ins_top - ut
    y_b3_bot = y_b3_top + bolt_len
    y_b3_th = y_b3_bot - th_len
    s.draw_hex_nut(bx3, y_b3_top - head_h / 2.0, bw * 1.75, head_h)
    s.rect(bx3 - bw / 2.0, y_b3_top, bw, bolt_len - th_len, cls="outline", fill="#ffffff")
    s.draw_thread(bx3, y_b3_th, y_b3_bot, bw, pitch=4.0)
    s.line(bx3 - hw / 2.0, y_ins_top - ut, bx3 - hw / 2.0, y_ins_top, cls="hidden")
    s.line(bx3 + hw / 2.0, y_ins_top - ut, bx3 + hw / 2.0, y_ins_top, cls="hidden")
    s.line(bx3 - hw / 2.0, y_ins_bot, bx3 - hw / 2.0, y_ins_bot + ut, cls="hidden")
    s.line(bx3 + hw / 2.0, y_ins_bot, bx3 + hw / 2.0, y_ins_bot + ut, cls="hidden")
    s.rect(bx3 - bw * 0.9, y_ins_bot + ut, bw * 1.8, sw_h, cls="outline", fill="#cbd5e1")
    s.draw_hex_nut(bx3, y_ins_bot + ut + sw_h + nut_h / 2.0, bw * 1.75, nut_h)
    s.line(bx3, y_b3_top - head_h - 14, bx3, y_b3_bot + 16, cls="center")

    # Dimensions on Right Assembly
    s.dim_h(u_x0, bx3, y_b3_top - head_h, "20", side="top", offset=20, ext_y1=y_ins_top - ut, ext_y2=y_b3_top - head_h)
    s.dim_h(bx3, u_x1, y_b3_top - head_h, "105", side="top", offset=20, ext_y1=y_b3_top - head_h, ext_y2=y_ins_top - ut)
    s.dim_v(u_x0, y_ins_top, y_ins_bot, "75", side="left", offset=26, ext_x1=bx3 - 45 * sc)
    s.dim_v(u_x0, y_b3_th, y_b3_bot, "65 (THRD)", side="left", offset=56, flag=True, ext_x1=bx3 - bw / 2.0, ext_x2=bx3 - bw / 2.0)
    s.dim_v(u_x0, y_b3_top, y_b3_bot, "115", side="left", offset=86, ext_x1=bx3 - bw / 2.0, ext_x2=bx3 - bw / 2.0)
    s.dim_h(bx3 - bw / 2.0, bx3 + bw / 2.0, y_b3_bot, "12", side="bottom", offset=18)
    s.dim_v(u_x1, y_mid - hw / 2.0, y_mid + hw / 2.0, "14 φ", side="right", offset=24, rotate_text=False)

    s.leader(bx3 + hw / 2.0, y_ins_top - ut / 2.0, bx3 + 52, y_ins_top + 28, "14 φ HOLE")
    s.leader(u_x1, y_ins_top + 45, u_x1 + 45, y_ins_top + 20, "STRAP 6 x 30")
    s.leader(bx3 + 26, y_ins_bot + ut + sw_h / 2.0, bx3 + 95, y_ins_bot + 45, "SPRING WASHER 3 mm THICK")

    s.view_title(1130, 625, "DETAILS OF FITTINGS FOR SHACKLE INSULATOR TYPE-I (VERTICAL FORMATION)")

    # Notes and Flag Box
    y_n = s.draw_notes(65, 690, 560, "NOTES:", [
        "1. THE LENGTH OF THE BOLT (115 mm) IS FIXED ON THE BASIS THAT THE MAXIMUM SIZE OF THE CROSS-ARM IN USE DOES NOT EXCEED 75 mm.",
        "2. SHACKLE INSULATOR TYPE-I PER IS:1445; HARDWARE FITTINGS PER IS:7935-1975.",
        "3. ALL FERROUS PARTS SHALL BE HOT-DIP GALVANISED."
    ])
    s.draw_flag_box(65, max(y_n + 10, 815), 1020, flags)
    s.draw_title_block(w=440, h=175)
    s.save("SVG/020_RE-LF-38.svg")

    save_json(20, {
        "page": 20,
        "index_sl": "20",
        "drg_no": "RE/LF/38",
        "title": "DETAILS OF SHACKLE INSULATOR FITTINGS",
        "index_title": "Details of Shackle Insulator Fittings",
        "scale": "FULL SIZE",
        "units": "mm",
        "date": "2-6-90",
        "reproduced_from": "RE/LF/38 DATED 28-2-78 WITH REVISIONS",
        "source_jpg": "JPEG/Microsoft Word - drawing_2_002.jpg",
        "svg_file": "SVG/020_RE-LF-38.svg",
        "bom_type": "Derived",
        "bom_items": [
            {"mark_no": "1", "item_name": "M.S. Shackle Straps (Horizontal)", "specification": "3 x 30 mm M.S. flat, 185 mm overall (20+145+20 mm), 14 mm dia holes, formed for 75 mm insulator & 50-75 mm cross-arm", "material": "Galvanised Mild Steel", "qty": "2", "unit": "Nos./Set", "ref_drg": "RE/LF/38", "bom_source": "Derived from Drawing"},
            {"mark_no": "2", "item_name": "M.S. U-Strap (Vertical Formation)", "specification": "6 x 30 mm M.S. flat U-strap, 125 mm depth (20+105 mm), 75 mm inner gap, three 14 mm dia holes", "material": "Galvanised Mild Steel", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/38", "bom_source": "Derived from Drawing"},
            {"mark_no": "3", "item_name": "M12 Hex Bolt & Nut", "specification": "12 mm dia x 115 mm long under head, 65 mm threaded length, with hex nut", "material": "Galvanised Mild Steel", "qty": "2 (Horiz) / 1 (Vert)", "unit": "Nos.", "ref_drg": "RE/LF/38", "bom_source": "Derived from Drawing"},
            {"mark_no": "4", "item_name": "Spring Washer", "specification": "3 mm thick spring washer suited to 12 mm bolt", "material": "Galvanised Spring Steel", "qty": "2 (Horiz) / 1 (Vert)", "unit": "Nos.", "ref_drg": "RE/LF/38", "bom_source": "Derived from Drawing"}
        ],
        "inconsistencies": flags,
        "notes": [
            "The length of the bolt 115 mm is fixed on the basis that the maximum size of the cross-arm in use does not exceed 75 mm.",
            "Reproduced from Drg. No. RE/LF/38 dated 28-2-78 with revisions."
        ]
    })


def gen_page_021():
    # RE/LF/39 - Porcelain Pin Insulator & Pin for 415/240 V. Over Head Power Lines - Portrait (1131 x 1600)
    flags = [
        {
            "id": "INC-021-1",
            "category": "Index vs Sheet Title",
            "severity": "Low",
            "summary": "Handbook index lists 'L.T. Pin Type Insulator', whereas the sheet title block reads 'PORCELAIN PIN INSULATOR & PIN FOR 415/240 V. OVER HEAD POWER LINES.' (covers both insulator Fig-1 and pin Fig-2).",
            "printed": "Index: L.T. Pin Type Insulator",
            "corrected": "PORCELAIN PIN INSULATOR & PIN FOR 415/240 V. OVER HEAD POWER LINES.",
            "action_in_svg": "Used full sheet title block text and recorded index mismatch."
        },
        {
            "id": "INC-021-2",
            "category": "Spelling Typos in Notes",
            "severity": "Low",
            "summary": "Note 4 prints 'galvanished' instead of 'galvanised'; Note 5 prints 'Superceeds' instead of 'Supersedes'.",
            "printed": "Note 4: galvanished; Note 5: Superceeds",
            "corrected": "Note 4: galvanised; Note 5: Supersedes",
            "action_in_svg": "Corrected both spellings in Notes."
        },
        {
            "id": "INC-021-3",
            "category": "Mandatory Dimension Box / Thread Fit",
            "severity": "Low",
            "summary": "Note 3 states enclosed dimensions in Fig-1 are mandatory, yet the critical pinhole thread bore (15.94 +0.20/-0.08 mm, matching 5/8\" / 16 mm nominal pin thread) is not enclosed in a dashed box.",
            "printed": "15.94 +0.2/-0.08 unboxed; Fig-2 top & bottom dia = 16 mm",
            "corrected": "Preserved original mandatory boxes (55 dia, 50 dia, 10R MIN, 80 dia, 105) and highlighted 15.94 (+0.2/-0.08) pinhole tolerance.",
            "action_in_svg": "Drawn with exact tolerances and verified Fig-2 16 mm pin fit."
        }
    ]

    s = CadSheet(
        page_no=21,
        drg_no="RE/LF/39",
        title="PORCELAIN PIN INSULATOR & PIN FOR 415/240 V. OVER HEAD POWER LINES.",
        scale="1:1",
        date="7.6.90",
        units="ALL DIMENSIONS ARE IN MM.",
        orientation="portrait",
        dept="R.E. (H.Q.)",
        drawn_by="TRACED",
        checked_by="-",
        approved_by="DE (RE-TECH)",
        reproduced_from="THIS DRG. IS REPRODUCED FROM DRG. NO. RE/LF/39 DT. 15-5-78 WITH REVISIONS."
    )

    # --- FIG-2 (LEFT): INSULATOR PIN (FORGED) ---
    sc2 = 3.7
    cx2 = 250.0
    y_pin_top = 115.0
    h_th_top = 32.0 * sc2  # 118.4
    h_stalk = 135.0 * sc2  # 499.5 (from top of pin to top of collar)
    h_collar = 5.0 * sc2   # 18.5
    h_shank = 125.0 * sc2  # 462.5 (50 + 75)
    h_shank_top = 50.0 * sc2  # 185.0
    h_shank_th = 75.0 * sc2   # 277.5

    y_th_end = y_pin_top + h_th_top
    y_col_top = y_pin_top + h_stalk
    y_col_bot = y_col_top + h_collar
    y_washer = y_col_bot + h_shank_top
    y_pin_bot = y_col_bot + h_shank

    w16 = 16.0 * sc2  # 59.2 px
    w_stalk_bot = 28.0 * sc2  # 103.6 px
    w32 = 32.0 * sc2  # 118.4 px

    # Top threaded tip
    s.draw_thread(cx2, y_pin_top, y_th_end, w16, pitch=4.5)
    # Tapered forged body
    s.poly([
        (cx2 - w16 / 2.0, y_th_end),
        (cx2 + w16 / 2.0, y_th_end),
        (cx2 + w_stalk_bot / 2.0, y_col_top),
        (cx2 - w_stalk_bot / 2.0, y_col_top),
    ], cls="outline", fill="#f8fafc")
    # 32 dia x 5 mm collar
    s.rect(cx2 - w32 / 2.0, y_col_top, w32, h_collar, cls="outline", fill="#e2e8f0")
    # Lower shank: 50 mm plain + 75 mm threaded
    s.rect(cx2 - w16 / 2.0, y_col_bot, w16, h_shank_top, cls="outline", fill="#ffffff")
    s.draw_thread(cx2, y_washer, y_pin_bot - 12, w16, pitch=4.8)
    # Chamfered bottom tip
    s.poly([
        (cx2 - w16 / 2.0, y_pin_bot - 12),
        (cx2 + w16 / 2.0, y_pin_bot - 12),
        (cx2 + w16 / 3.0, y_pin_bot),
        (cx2 - w16 / 3.0, y_pin_bot),
    ], cls="outline", fill="#f8fafc")

    # Spring washer & Hexagonal nut at 50 mm below collar
    sw_h = 4.5 * sc2
    nut_h = 14.0 * sc2
    s.rect(cx2 - w16 * 0.85, y_washer, w16 * 1.7, sw_h, cls="outline", fill="#cbd5e1")
    s.draw_hex_nut(cx2, y_washer + sw_h + nut_h / 2.0, w16 * 1.75, nut_h)
    s.line(cx2, y_pin_top - 24, cx2, y_pin_bot + 24, cls="center")

    # Dimensions on Fig-2
    s.dim_h(cx2 - w16 / 2.0, cx2 + w16 / 2.0, y_pin_top, "16", side="top", offset=22)
    s.dim_v(cx2 + w16 / 2.0, y_pin_top, y_th_end, "32 ± 3", side="right", offset=24)
    s.dim_v(cx2 + w32 / 2.0, y_pin_top, y_col_top, "135", side="right", offset=60, ext_x1=cx2 + w16 / 2.0)
    s.dim_v(cx2 + w32 / 2.0, y_col_top, y_col_bot, "5", side="right", offset=16, rotate_text=False)
    s.dim_v(cx2 + w32 / 2.0, y_col_bot, y_washer, "50", side="right", offset=34, ext_x1=cx2 + w16 / 2.0)
    s.dim_v(cx2 + w32 / 2.0, y_washer, y_pin_bot, "75", side="right", offset=34, ext_x1=cx2 + w16 / 2.0)
    s.dim_v(cx2 + w32 / 2.0, y_col_bot, y_pin_bot, "125", side="right", offset=66, ext_x1=cx2 + w16 / 2.0, ext_x2=cx2 + w16 / 2.0)
    s.dim_h(cx2 - w32 / 2.0, cx2 + w32 / 2.0, y_col_bot, "32", side="bottom", offset=18)
    s.dim_h(cx2 - w16 / 2.0, cx2 + w16 / 2.0, y_pin_bot, "16", side="bottom", offset=18)

    # Leaders on Fig-2
    s.leader(cx2 + w16 / 2.0, y_pin_top + 60, cx2 + 100, y_pin_top + 52, "THREADS TO SUIT THE INSULATOR")
    s.leader(cx2 + 36, y_col_top - 80, cx2 + 100, y_col_top - 95, ["INSULATOR PIN", "(FORGED)"])
    s.leader(cx2 - w16 * 0.85, y_washer + sw_h / 2.0, cx2 - 80, y_washer - 15, "SPRING WASHER", align="end")
    s.leader(cx2 + w16 * 0.87, y_washer + sw_h + nut_h / 2.0, cx2 + 85, y_washer + sw_h + nut_h + 15, "HEXAGONAL NUT")
    s.view_title(cx2, y_pin_bot + 52, "FIG - 2 : INSULATOR PIN (FORGED)")

    # --- FIG-1 (RIGHT): PORCELAIN PIN INSULATOR (IS: 1445) ---
    sc1 = 4.2  # 80 dia = 336 px, 105 h = 441 px
    cx1 = 760.0
    y1_top = 240.0
    h1 = 105.0 * sc1  # 441.0 px
    y1_bot = y1_top + h1  # 681.0 px

    r80 = 40.0 * sc1  # 168.0
    r55 = 27.5 * sc1  # 115.5
    r50 = 25.0 * sc1  # 105.0
    r45 = 22.5 * sc1  # 94.5
    r25 = 12.5 * sc1  # 52.5
    r16 = 7.97 * sc1  # 33.47 (15.94 dia)

    y_groove_c = y1_top + 25.0 * sc1  # 345.0
    y_undercut = y1_top + 60.0 * sc1  # 492.0 (25 + 35)

    # Left half: Exterior profile
    d_ext = (
        f"M {cx1:.2f},{y1_top:.2f} "
        f"L {cx1 - r55 + 8:.2f},{y1_top:.2f} "
        f"Q {cx1 - r55:.2f},{y1_top:.2f} {cx1 - r55:.2f},{y1_top + 8:.2f} "
        f"L {cx1 - r55:.2f},{y_groove_c - 10 * sc1:.2f} "
        f"A {10*sc1:.2f},{10*sc1:.2f} 0 0 0 {cx1 - r55:.2f},{y_groove_c + 10 * sc1:.2f} "
        f"L {cx1 - r55 - 4:.2f},{y_groove_c + 14 * sc1:.2f} "
        f"Q {cx1 - r80 + 18:.2f},{y_undercut - 25:.2f} {cx1 - r80 + 14:.2f},{y_undercut:.2f} "
        f"L {cx1 - r80:.2f},{y1_bot - 12:.2f} "
        f"Q {cx1 - r80:.2f},{y1_bot:.2f} {cx1 - r80 + 12:.2f},{y1_bot:.2f} "
        f"L {cx1:.2f},{y1_bot:.2f}"
    )
    s.path(d_ext, cls="outline", fill="#f8fafc")

    # Right half: Cross-section with porcelain hatching
    y_pinhole_top = y1_top + 32.0 * sc1  # top cavity ceiling ~32 mm from crown
    y_cav_mid = y_pinhole_top + 26.0 * sc1
    y_cav_low = y_cav_mid + 20.0 * sc1
    d_sec = (
        f"M {cx1:.2f},{y1_top + 14 * sc1:.2f} "
        f"Q {cx1 + 12 * sc1:.2f},{y1_top + 14 * sc1:.2f} {cx1 + 14 * sc1:.2f},{y1_top:.2f} "
        f"L {cx1 + r55 - 8:.2f},{y1_top:.2f} "
        f"Q {cx1 + r55:.2f},{y1_top:.2f} {cx1 + r55:.2f},{y1_top + 8:.2f} "
        f"L {cx1 + r55:.2f},{y_groove_c - 10 * sc1:.2f} "
        f"A {10*sc1:.2f},{10*sc1:.2f} 0 0 1 {cx1 + r55:.2f},{y_groove_c + 10 * sc1:.2f} "
        f"L {cx1 + r55 + 4:.2f},{y_groove_c + 14 * sc1:.2f} "
        f"Q {cx1 + r80 - 18:.2f},{y_undercut - 25:.2f} {cx1 + r80 - 14:.2f},{y_undercut:.2f} "
        f"L {cx1 + r80:.2f},{y1_bot - 12:.2f} "
        f"Q {cx1 + r80:.2f},{y1_bot:.2f} {cx1 + r80 - 12:.2f},{y1_bot:.2f} "
        f"L {cx1 + r80 - 8 * sc1:.2f},{y1_bot:.2f} "
        f"L {cx1 + r80 - 8 * sc1:.2f},{y1_bot - 10 * sc1:.2f} "
        f"L {cx1 + r45 + 6 * sc1:.2f},{y1_bot - 10 * sc1:.2f} "
        f"L {cx1 + r45 + 6 * sc1:.2f},{y1_bot:.2f} "
        f"L {cx1 + r45:.2f},{y1_bot:.2f} "
        f"L {cx1 + r45:.2f},{y_cav_low:.2f} "
        f"L {cx1 + r25:.2f},{y_cav_mid:.2f} "
        f"L {cx1 + r16:.2f},{y_cav_mid:.2f} "
        f"L {cx1 + r16:.2f},{y_pinhole_top:.2f} "
        f"L {cx1:.2f},{y_pinhole_top:.2f} Z"
    )
    s.path(d_sec, cls="outline", fill="url(#hatch-steel)")
    # Hidden cavity outline on left half
    s.line(cx1 - r16, y_pinhole_top, cx1, y_pinhole_top, cls="hidden")
    s.line(cx1 - r16, y_pinhole_top, cx1 - r16, y_cav_mid, cls="hidden")
    s.line(cx1 - r45, y_cav_low, cx1 - r45, y1_bot, cls="hidden")
    # Centerline
    s.line(cx1, y1_top - 48, cx1, y1_bot + 45, cls="center")

    # Helper for mandatory dashed box around label
    def mandatory_dim_h(x1, x2, y, lbl, side="top", offset=24):
        s.dim_h(x1, x2, y, lbl, side=side, offset=offset)
        tx = (x1 + x2) / 2.0
        ty = (y - offset - 4) if side == "top" else (y + offset + 12)
        s.add(f'<rect x="{tx - 24:.1f}" y="{ty - 11:.1f}" width="48" height="14" fill="none" stroke="#0f172a" stroke-width="0.9" stroke-dasharray="3,2"/>')

    mandatory_dim_h(cx1 - r50, cx1 + r50, y1_top, "50 φ", side="top", offset=24)
    mandatory_dim_h(cx1 - r55, cx1 + r55, y1_top, "55 φ", side="top", offset=48)
    mandatory_dim_h(cx1 - r80, cx1 + r80, y1_bot, "80 φ", side="bottom", offset=26)

    # Vertical dimensions on right of Fig-1
    s.dim_v(cx1 + r55, y_groove_c - 10 * sc1, y_groove_c + 10 * sc1, "20", side="right", offset=24)
    s.dim_v(cx1 + r80, y1_top, y_groove_c, "25", side="right", offset=24, ext_x1=cx1 + r55)
    s.dim_v(cx1 + r80, y_groove_c, y_undercut, "35", side="right", offset=24, ext_x1=cx1 + r55)
    s.dim_v(cx1 + r80, y1_top, y1_bot, "105", side="right", offset=58, ext_x1=cx1 + r55)
    # Mandatory dashed box around 105
    s.add(f'<rect x="{cx1 + r80 + 58 + 3:.1f}" y="{(y1_top + y1_bot)/2 - 18:.1f}" width="18" height="36" fill="none" stroke="#0f172a" stroke-width="0.9" stroke-dasharray="3,2"/>')

    # Interior cavity & groove dimensions
    s.dim_h(cx1 - r45, cx1 + r45, y_cav_mid + 20, "45 φ", side="top", offset=8)
    s.dim_h(cx1 - r25, cx1 + r25, y_cav_low - 10, "25 φ", side="bottom", offset=10)
    s.dim_h(cx1 - r45, cx1 + r45, y1_bot - 22, "45 φ", side="top", offset=4)
    s.text(cx1, y_pinhole_top + 42, "15.94 +0.2 / -0.08*", size=10, anchor="middle", weight="700", fill="#b45309", cls="dim-text-flag")
    s.dim_h(cx1 + r45, cx1 + r45 + 6 * sc1, y1_bot - 36, "6", side="top", offset=6)
    s.dim_h(cx1 + r80 - 8 * sc1, cx1 + r80, y1_bot - 36, "8", side="top", offset=6)
    s.leader(cx1 - r50, y_groove_c, cx1 - r80 - 25, y_groove_c, "10R MIN", align="end")
    s.leader(cx1 + 8, y1_top + 14 * sc1, cx1 + 45, y1_top + 38, "10R (MIN)")
    s.leader(cx1 - r55, y1_top + 4, cx1 - r55 - 30, y1_top - 12, "2R", align="end")
    s.leader(cx1 + r80, y1_bot - 4, cx1 + r80 + 26, y1_bot + 16, "3R")

    s.view_title(cx1, y1_bot + 62, "FIG - 1 : PORCELAIN PIN INSULATOR (IS: 1445)")

    # Notes & Flag Box
    y_n = s.draw_notes(505, 785, 565, "NOTES:", [
        "1. INSULATOR AS PER IS-1445 & INSULATOR PIN AS PER IS-7935.",
        "2. THE UPPER GROOVE OF THE PIN INSULATOR SHOULD BE SLIGHTLY SLANTING SO THAT DAMAGE TO CONDUCTOR ON SHARP EDGES IS AVOIDED.",
        "3. THE ENCLOSED DIMENSIONS IN FIG-1 ARE MANDATORY. OTHER DIMENSIONS & PROFILE ARE GIVEN FOR GUIDANCE.",
        "4. PIN, WASHERS & NUTS HOT-DIP GALVANISED (PRINTED: 'GALVANISHED').",
        "5. THIS DRG. SUPERSEDES FIG-1 & 2 OF DRG. NO. RE/LF/26 DT. 12.10.72 (PRINTED: 'SUPERCEEDS')."
    ], font_size=10)
    s.draw_flag_box(505, max(y_n + 10, 1020), 565, flags)
    s.draw_title_block(w=440, h=175)
    s.save("SVG/021_RE-LF-39.svg")

    save_json(21, {
        "page": 21,
        "index_sl": "21",
        "drg_no": "RE/LF/39",
        "title": "PORCELAIN PIN INSULATOR & PIN FOR 415/240 V. OVER HEAD POWER LINES.",
        "index_title": "L.T. Pin Type Insulator",
        "scale": "1:1",
        "units": "mm",
        "date": "7.6.90",
        "reproduced_from": "RE/LF/39 DT. 15-5-78 WITH REVISIONS",
        "source_jpg": "JPEG/Microsoft Word - drawing._015.jpg",
        "svg_file": "SVG/021_RE-LF-39.svg",
        "bom_type": "Derived",
        "bom_items": [
            {"mark_no": "Fig.1", "item_name": "L.T. Porcelain Pin Insulator", "specification": "80 mm base dia x 105 mm height, 55 mm crown / 50 mm neck dia, 10R min side groove, 15.94 (+0.2/-0.08) mm threaded pinhole", "material": "Glazed Porcelain (IS:1445)", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/39", "bom_source": "Derived from Drawing"},
            {"mark_no": "Fig.2", "item_name": "Insulator Pin (Forged) with Nut & Spring Washer", "specification": "16 mm dia forged steel pin, 135 mm upper stalk (32±3 mm top thread), 32x5 mm collar, 125 mm lower shank (50 mm plain + 75 mm thread), hex nut & spring washer", "material": "Hot-Dip Galvanised Forged Steel (IS:7935)", "qty": "1", "unit": "Set", "ref_drg": "RE/LF/39", "bom_source": "Derived from Drawing"}
        ],
        "inconsistencies": flags,
        "notes": [
            "Insulator per IS-1445 & Insulator Pin per IS-7935.",
            "Supersedes Fig-1 & 2 of Drg. No. RE/LF/26 dt. 12.10.72.",
            "Reproduced from Drg. No. RE/LF/39 dt. 15-5-78 with revisions."
        ]
    })


def gen_page_022():
    # RE/LF/41 - 415/240 Volt Shackle Insulator Type-1 - Landscape (1600 x 1131)
    flags = [
        {
            "id": "INC-022-1",
            "category": "Missing Units Note",
            "severity": "Low",
            "summary": "Drawing omits the general units declaration ('ALL DIMENSIONS ARE IN MM.').",
            "printed": "[units note omitted]",
            "corrected": "ALL DIMENSIONS ARE IN MM.",
            "action_in_svg": "Added explicit 'ALL DIMENSIONS ARE IN MM.' above title block."
        },
        {
            "id": "INC-022-2",
            "category": "Title Formatting & Index Match",
            "severity": "Low",
            "summary": "Title block prints 'TYPE - 1' (Arabic numeral), whereas Index and companion sheet RE/LF/38 print 'TYPE-I' (Roman numeral).",
            "printed": "415/240 VOLT SHACKLE INSULATOR TYPE - 1",
            "corrected": "415/240 VOLT SHACKLE INSULATOR (TYPE-I)",
            "action_in_svg": "Standardized title and verified 75 mm height x 15 mm bore compatibility with RE/LF/38 fittings."
        }
    ]

    s = CadSheet(
        page_no=22,
        drg_no="RE/LF/41",
        title="415/240 VOLT SHACKLE INSULATOR (TYPE-I)",
        scale="FULL SIZE",
        date="25.6.90",
        units="ALL DIMENSIONS ARE IN MM.",
        orientation="landscape",
        dept="R.E. CELL",
        checked_by="DE (RE-TECH)",
        reproduced_from="THIS DRAWING REPRODUCED FROM DRG. NO. RE/LF/41 DT. 21.10.78, WITH REVISIONS."
    )

    sc = 4.6  # 90 dia = 414 px, 75 h = 345 px
    cx = 440.0
    y_top = 260.0
    h = 75.0 * sc  # 345.0
    y_bot = y_top + h  # 605.0

    r90 = 45.0 * sc  # 207.0
    r85 = 42.5 * sc  # 195.5
    r50 = 25.0 * sc  # 115.0
    r40 = 20.0 * sc  # 92.0
    r15 = 7.5 * sc   # 34.5

    y_g_top = y_top + 28.0 * sc
    y_g_bot = y_g_top + 10.0 * sc

    # Left half: Hatched cross-section (from r15 bore to outer profile)
    d_left = (
        f"M {cx - r15:.2f},{y_top:.2f} "
        f"L {cx - r40:.2f},{y_top:.2f} "
        f"L {cx - r40 - 6*sc:.2f},{y_top + 4*sc:.2f} "
        f"Q {cx - r90:.2f},{y_top + 10*sc:.2f} {cx - r90:.2f},{y_top + 18*sc:.2f} "
        f"L {cx - r90:.2f},{y_top + 24*sc:.2f} "
        f"Q {cx - r90:.2f},{y_g_top:.2f} {cx - r50 - 6*sc:.2f},{y_g_top:.2f} "
        f"A {5*sc:.2f},{5*sc:.2f} 0 0 0 {cx - r50 - 6*sc:.2f},{y_g_bot:.2f} "
        f"Q {cx - r85:.2f},{y_g_bot + 6*sc:.2f} {cx - r85:.2f},{y_g_bot + 14*sc:.2f} "
        f"Q {cx - r85:.2f},{y_bot - 12*sc:.2f} {cx - r50:.2f},{y_bot - 8*sc:.2f} "
        f"L {cx - r40:.2f},{y_bot:.2f} "
        f"L {cx - r15:.2f},{y_bot:.2f} Z"
    )
    s.path(d_left, cls="outline", fill="url(#hatch-steel)")

    # Right half: Exterior elevation + dashed bore
    d_right = (
        f"M {cx + r15:.2f},{y_top:.2f} "
        f"L {cx + r40:.2f},{y_top:.2f} "
        f"L {cx + r40 + 6*sc:.2f},{y_top + 4*sc:.2f} "
        f"Q {cx + r90:.2f},{y_top + 10*sc:.2f} {cx + r90:.2f},{y_top + 18*sc:.2f} "
        f"L {cx + r90:.2f},{y_top + 24*sc:.2f} "
        f"Q {cx + r90:.2f},{y_g_top:.2f} {cx + r50 + 6*sc:.2f},{y_g_top:.2f} "
        f"A {5*sc:.2f},{5*sc:.2f} 0 0 1 {cx + r50 + 6*sc:.2f},{y_g_bot:.2f} "
        f"Q {cx + r85:.2f},{y_g_bot + 6*sc:.2f} {cx + r85:.2f},{y_g_bot + 14*sc:.2f} "
        f"Q {cx + r85:.2f},{y_bot - 12*sc:.2f} {cx + r50:.2f},{y_bot - 8*sc:.2f} "
        f"L {cx + r40:.2f},{y_bot:.2f} "
        f"L {cx + r15:.2f},{y_bot:.2f} "
        f"M {cx - r15:.2f},{y_top:.2f} L {cx + r15:.2f},{y_top:.2f} "
        f"M {cx - r15:.2f},{y_bot:.2f} L {cx + r15:.2f},{y_bot:.2f}"
    )
    s.path(d_right, cls="outline", fill="#f8fafc")
    s.line(cx + r15, y_top, cx + r15, y_bot, cls="hidden")
    s.line(cx - r15, y_top, cx - r15, y_bot, cls="outline")
    # Unglazed dashed markings at top & bottom 40 dia faces
    s.line(cx - r40, y_top - 4, cx + r40, y_top - 4, cls="hidden")
    s.line(cx - r40, y_bot + 4, cx + r40, y_bot + 4, cls="hidden")
    s.line(cx, y_top - 65, cx, y_bot + 95, cls="center")

    def mbox_h(x1, x2, y, lbl, side="top", off=24):
        s.dim_h(x1, x2, y, lbl, side=side, offset=off)
        tx = (x1 + x2) / 2.0
        ty = (y - off - 4) if side == "top" else (y + off + 12)
        s.add(f'<rect x="{tx - 24:.1f}" y="{ty - 11:.1f}" width="48" height="14" fill="none" stroke="#0f172a" stroke-width="0.9" stroke-dasharray="3,2"/>')

    mbox_h(cx - r15, cx + r15, y_top, "15 φ", side="top", off=22)
    mbox_h(cx - r90, cx + r90, y_top, "90 φ", side="top", off=48)
    s.dim_h(cx - r40, cx + r40, y_bot, "40 φ", side="bottom", offset=22)
    s.dim_h(cx - r50, cx + r50, y_bot, "50 φ", side="bottom", offset=46)
    mbox_h(cx - r85, cx + r85, y_bot, "85 φ", side="bottom", off=72)

    s.dim_v(cx - r90, y_top, y_bot, "75", side="left", offset=34, ext_x1=cx - r40, ext_x2=cx - r40)
    s.add(f'<rect x="{cx - r90 - 48:.1f}" y="{(y_top + y_bot)/2 - 14:.1f}" width="18" height="28" fill="none" stroke="#0f172a" stroke-width="0.9" stroke-dasharray="3,2"/>')

    s.dim_v(cx + r90, y_g_top, y_g_bot, "10 MIN", side="right", offset=28, ext_x1=cx + r50 + 6 * sc, ext_x2=cx + r50 + 6 * sc, rotate_text=False)
    s.add(f'<rect x="{cx + r90 + 31:.1f}" y="{(y_g_top + y_g_bot)/2 - 9:.1f}" width="48" height="16" fill="none" stroke="#0f172a" stroke-width="0.9" stroke-dasharray="3,2"/>')

    # Radius callouts
    s.leader(cx - r90 + 18, y_top + 14 * sc, cx - r90 - 25, y_top + 38, "4R", align="end")
    s.leader(cx - r50 - 6 * sc, y_g_top + 5 * sc, cx - r90 - 25, y_g_top, "5R", align="end")
    s.leader(cx - r85 + 14, y_g_bot + 14 * sc, cx - r90 - 25, y_g_bot + 55, "4R", align="end")
    s.text(cx - r40 - 25, y_top + 48, "22R", size=10.5, weight="600", rotate=-45)

    s.view_title(cx, y_bot + 115, "415/240 VOLT SHACKLE INSULATOR (TYPE-I)")

    # Notes & Flag Box on right half
    y_n = s.draw_notes(810, 250, 700, "NOTES:", [
        "1. INSULATOR AS PER IS: 1445-1977.",
        "2. THE ENCLOSED DIMENSIONS (DASHED BOXES) ARE MANDATORY; OTHER DIMENSIONS AND THE PROFILE ARE GIVEN FOR GUIDANCE.",
        "3. THE PORTIONS MARKED (---) ON TOP & BOTTOM 40 mm BEARING FACES SHALL BE UNGLAZED.",
        "4. COMPATIBLE WITH RE/LF/38 SHACKLE FITTINGS (12 mm BOLT IN 15 mm BORE, 75 mm STRAP GAP)."
    ])
    s.draw_flag_box(810, max(y_n + 16, 460), 700, flags)
    s.draw_title_block(w=440, h=175)
    s.save("SVG/022_RE-LF-41.svg")

    save_json(22, {
        "page": 22,
        "index_sl": "22",
        "drg_no": "RE/LF/41",
        "title": "415/240 VOLT SHACKLE INSULATOR (TYPE-I)",
        "index_title": "415/240 Volt Shackle Insulator (Type-I)",
        "scale": "FULL SIZE",
        "units": "mm",
        "date": "25.6.90",
        "reproduced_from": "RE/LF/41 DT. 21.10.78 WITH REVISIONS",
        "source_jpg": "JPEG/Microsoft Word - drawing._031.jpg",
        "svg_file": "SVG/022_RE-LF-41.svg",
        "bom_type": "Derived",
        "bom_items": [
            {"mark_no": "1", "item_name": "415/240 V Shackle Insulator (Type-I)", "specification": "90 mm max OD (85 mm lower skirt) x 75 mm height, 15 mm dia bore, 10 mm min groove throat (5R), 40 mm unglazed top/bottom bearing faces", "material": "Glazed Porcelain (IS:1445-1977)", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/41", "bom_source": "Derived from Drawing"}
        ],
        "inconsistencies": flags,
        "notes": [
            "Insulator per IS-1445-1977.",
            "Portions marked dashed (---) shall be unglazed.",
            "Reproduced from Drg. No. RE/LF/41 dt. 21.10.78 with revisions."
        ]
    })


def draw_guy_insulator(
    s: CadSheet,
    x0: float,
    cy: float,
    end_cx: float,
    sc: float,
    L: float,
    W_body: float,
    W_rib: float,
    hole_d: float,
    cc_holes: float,
    hole_lbl: str,
    max_lbl: str,
    cc_lbl: str,
    body_lbl: str,
    rib_lbl: str,
    fig_title: str,
    spec_x: float,
    fail_load: str,
    creepage_lbl: str,
) -> None:
    """Draw side elevation + end view of a porcelain guy strain insulator."""
    lp = L * sc
    wb = W_body * sc
    wr = W_rib * sc
    hd = hole_d * sc
    x1 = x0 + lp

    # Symmetric hole positions around midpoint
    edge_to_cl = (L - cc_holes) / 2.0
    hx_l = x0 + edge_to_cl * sc
    hx_r = x1 - edge_to_cl * sc

    # Side view outer rounded body
    s.rect(x0, cy - wb / 2.0, lp, wb, cls="outline", fill="#f8fafc", rx=8)
    # Rib fins shown horizontally in side view
    s.line(x0 + 6, cy - wb / 2.0 + 7, x1 - 6, cy - wb / 2.0 + 7, cls="thin")
    s.line(x0 + 6, cy + wb / 2.0 - 7, x1 - 6, cy + wb / 2.0 - 7, cls="thin")
    # Left hole (perpendicular to page)
    s.circle(hx_l, cy, hd / 2.0, cls="outline", fill="#ffffff")
    # Left U-groove leading to left end
    s.line(x0, cy - hd / 2.0, hx_l, cy - hd / 2.0, cls="hidden")
    s.line(x0, cy + hd / 2.0, hx_l, cy + hd / 2.0, cls="hidden")
    # Right hole (orthogonal, axis vertical in side view -> hidden cylinder + groove to right end)
    s.line(hx_r - hd / 2.0, cy - wb / 2.0, hx_r - hd / 2.0, cy + wb / 2.0, cls="hidden")
    s.line(hx_r + hd / 2.0, cy - wb / 2.0, hx_r + hd / 2.0, cy + wb / 2.0, cls="hidden")
    s.line(hx_r, cy - wb / 2.0 - 8, hx_r, cy + wb / 2.0 + 8, cls="center")
    # Right end groove hidden
    s.line(hx_r, cy - hd * 0.4, x1, cy - hd * 0.4, cls="hidden")
    s.line(hx_r, cy + hd * 0.4, x1, cy + hd * 0.4, cls="hidden")

    s.line(x0 - 16, cy, x1 + 16, cy, cls="center")
    s.line(hx_l, cy - wb / 2.0 - 12, hx_l, cy + wb / 2.0 + 12, cls="center")

    # Dimensions on side view
    s.dim_h(hx_l - hd / 2.0, hx_l + hd / 2.0, cy - wb / 2.0, hole_lbl, side="top", offset=24, ext_y1=cy, ext_y2=cy)
    s.dim_h(hx_l + hd / 2.0, x1, cy - wb / 2.0, max_lbl, side="top", offset=24, ext_y1=cy, ext_y2=cy - wb / 2.0)
    s.dim_h(hx_l, hx_r, cy + wb / 2.0, cc_lbl, side="bottom", offset=22)
    s.dim_h(x0, x1, cy + wb / 2.0, f"{int(L)}", side="bottom", offset=46)

    # End view (circle + 4 diagonal ribs)
    s.circle(end_cx, cy, wb / 2.0, cls="outline", fill="#f8fafc")
    for ang_deg in (45, 135, 225, 315):
        a = math.radians(ang_deg)
        da = math.radians(14)
        p1 = (end_cx + (wb / 2.0 - 2) * math.cos(a - da), cy + (wb / 2.0 - 2) * math.sin(a - da))
        p2 = (end_cx + (wr / 2.0) * math.cos(a - da * 0.45), cy + (wr / 2.0) * math.sin(a - da * 0.45))
        p3 = (end_cx + (wr / 2.0) * math.cos(a + da * 0.45), cy + (wr / 2.0) * math.sin(a + da * 0.45))
        p4 = (end_cx + (wb / 2.0 - 2) * math.cos(a + da), cy + (wb / 2.0 - 2) * math.sin(a + da))
        s.poly([p1, p2, p3, p4], cls="outline", fill="#f8fafc", closed=False)
    # Hidden orthogonal bores in end view
    s.rect(end_cx - hd / 2.0, cy - wb / 2.0, hd, wb, cls="hidden")
    s.rect(end_cx - wb / 2.0, cy - hd / 2.0, wb, hd, cls="hidden")
    s.centerline_cross(end_cx, cy, wr / 2.0 + 14, wr / 2.0 + 14)

    s.dim_h(end_cx - wb / 2.0, end_cx + wb / 2.0, cy + wr / 2.0, body_lbl, side="bottom", offset=16, ext_y1=cy, ext_y2=cy)
    # Diagonal rib span callout
    ang_d = math.radians(-45)
    dx_r = (wr / 2.0) * math.cos(ang_d)
    dy_r = (wr / 2.0) * math.sin(ang_d)
    s.add(f'<line x1="{end_cx - dx_r:.1f}" y1="{cy - dy_r:.1f}" x2="{end_cx + dx_r:.1f}" y2="{cy + dy_r:.1f}" class="dim-line" marker-start="url(#arrow-start)" marker-end="url(#arrow-end)"/>')
    s.text(end_cx - dx_r - 12, cy - dy_r + 14, rib_lbl, size=11, weight="600", anchor="end", cls="dim-text")

    s.view_title((x0 + end_cx) / 2.0, cy + wb / 2.0 + 78, fig_title)

    # Specs on right
    s.text(spec_x, cy - 10, f"MINIMUM FAILING LOAD = {fail_load}", size=11, weight="700")
    s.text(spec_x, cy + 14, f"CREEPAGE DISTANCE = {creepage_lbl}", size=11, weight="700", fill="#b45309")


def gen_page_023():
    # RE/LF/43 - Porcelain Guy Strain Insulators - Landscape (1600 x 1131)
    flags = [
        {
            "id": "INC-023-1",
            "category": "Omitted Creepage Distances",
            "severity": "High",
            "summary": "Fig-1 (Designation A) prints 'CREEPAGE DISTANCE =' with a blank dotted line; Fig-2 (Designation C) omits the creepage distance line entirely. Per IS:5300-1969, minimum creepage distances are 41 mm (Desig. A) and 57 mm (Desig. C).",
            "printed": "Fig-1: CREEPAGE DISTANCE = [blank]; Fig-2: [omitted]",
            "corrected": "Fig-1: 41 mm min* (IS:5300-1969); Fig-2: 57 mm min* (IS:5300-1969)",
            "action_in_svg": "Populated IS:5300 creepage values flagged in amber."
        },
        {
            "id": "INC-023-2",
            "category": "Hole Position Asymmetry & Missing Edge Margin",
            "severity": "Low",
            "summary": "Both Fig-1 and Fig-2 omit explicit end-wall thickness from end to hole center, giving only '65 MAX' / '105 MAX' from right edge of left hole to right end (drawn slightly left-biased vs symmetric (90-45)/2 = 22.5 mm and (140-80)/2 = 30 mm).",
            "printed": "Un-dimensioned end wall; 65 MAX (Fig-1), 105 MAX (Fig-2)",
            "corrected": "Modeled symmetrically: 22.5 mm end-to-CL in Fig-1 (59.5 mm <= 65 MAX) and 30 mm end-to-CL in Fig-2 (97.5 mm <= 105 MAX).",
            "action_in_svg": "Drawn with symmetric hole placement within MAX bounds."
        },
        {
            "id": "INC-023-3",
            "category": "Title Block Blank Dept & Plurality",
            "severity": "Low",
            "summary": "Title block omits the department row ('R.E. HQ.'); Title block prints plural 'INSULATORS' vs Index 'Insulator'.",
            "printed": "Dept: [blank]; PORCELAIN GUY STRAIN INSULATORS",
            "corrected": "Dept: R.E. (H.Q.); PORCELAIN GUY STRAIN INSULATORS",
            "action_in_svg": "Populated standard department row and flagged discrepancy."
        }
    ]

    s = CadSheet(
        page_no=23,
        drg_no="RE/LF/43",
        title="PORCELAIN GUY STRAIN INSULATORS",
        scale="N.T.S.",
        date="6.7.90",
        units="ALL DIMENSIONS IN M.M.",
        orientation="landscape",
        dept="R.E. (H.Q.)",
        checked_by="D.E. (TECH.)",
        reproduced_from="THIS DRG. IS REPRODUCED FROM DRG. NO. RE/LF/43, DT. 7.12.79 WITH REVISIONS."
    )

    draw_guy_insulator(
        s, x0=270, cy=195, end_cx=750, sc=3.0,
        L=90, W_body=45, W_rib=65, hole_d=16.0, cc_holes=45,
        hole_lbl="16.0 ± 1.5", max_lbl="65 MAX", cc_lbl="45 ± 3",
        body_lbl="45.0 ± 1.5", rib_lbl="65",
        fig_title="FIG - 1 : GUY STRAIN INSULATOR, DESIGNATION - A (FOR 415/240 V SYSTEM)",
        spec_x=940, fail_load="44000 N", creepage_lbl="41 mm MIN* (IS:5300; BLANK IN DRG.)"
    )

    draw_guy_insulator(
        s, x0=230, cy=540, end_cx=750, sc=2.5,
        L=140, W_body=60, W_rib=85, hole_d=25.0, cc_holes=80,
        hole_lbl="25.0 ± 1.5", max_lbl="105 MAX", cc_lbl="80 ± 6",
        body_lbl="60.0 ± 1.5", rib_lbl="85",
        fig_title="FIG - 2 : GUY STRAIN INSULATOR, DESIGNATION - C (FOR 11 KV SYSTEM, REF: IS: 5300-1969)",
        spec_x=940, fail_load="88000 N", creepage_lbl="57 mm MIN* (IS:5300; OMITTED IN DRG.)"
    )

    s.draw_notes(65, 790, 410, "NOTES:", [
        "1. INSULATORS CONFORM TO IS: 5300-1969.",
        "2. DESIGNATION-A FOR 415/240 V L.T. STAY WIRE (44 kN).",
        "3. DESIGNATION-C FOR 11 KV H.T. STAY WIRE (88 kN)."
    ])
    s.draw_flag_box(500, 775, 595, flags)
    s.draw_title_block(w=440, h=175)
    s.save("SVG/023_RE-LF-43.svg")

    save_json(23, {
        "page": 23,
        "index_sl": "23",
        "drg_no": "RE/LF/43",
        "title": "PORCELAIN GUY STRAIN INSULATORS",
        "index_title": "Porcelain Guy Strain Insulator",
        "scale": "N.T.S.",
        "units": "mm",
        "date": "6.7.90",
        "reproduced_from": "RE/LF/43 DT. 7.12.79 WITH REVISIONS",
        "source_jpg": "JPEG/Microsoft Word - drawing._032.jpg",
        "svg_file": "SVG/023_RE-LF-43.svg",
        "bom_type": "Spec/Reference",
        "bom_items": [
            {"mark_no": "Fig.1", "item_name": "Guy Strain Insulator, Designation-A (L.T.)", "specification": "90 mm long x 65 mm max rib dia (45±1.5 body), 16.0±1.5 mm holes at 45±3 mm c/c, min failing load 44,000 N, min creepage 41 mm (IS:5300)", "material": "Glazed Porcelain (IS:5300-1969)", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/43", "bom_source": "Derived from Drawing"},
            {"mark_no": "Fig.2", "item_name": "Guy Strain Insulator, Designation-C (11 kV)", "specification": "140 mm long x 85 mm max rib dia (60±1.5 body), 25.0±1.5 mm holes at 80±6 mm c/c, min failing load 88,000 N, min creepage 57 mm (IS:5300)", "material": "Glazed Porcelain (IS:5300-1969)", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/43", "bom_source": "Derived from Drawing"}
        ],
        "inconsistencies": flags,
        "notes": [
            "Ref: IS:5300-1969.",
            "Reproduced from Drg. No. RE/LF/43 dt. 7.12.79 with revisions."
        ]
    })


def draw_v_bracket(
    s: CadSheet,
    cx: float,
    y_top: float,
    sc: float,
    hole_cc: float,
    end_margin: float,
    arm_inner: float,
    height: float,
    ch_depth: float,
    ch_flange: float,
    channel_lbl: str,
    printed_tip_bend: float,
    printed_base: float,
    top_hole_lbl: str,
    bot_holes: list[tuple[float, str]],
    fig_title: str,
    x_detail: float,
) -> float:
    """Draw geometrically exact 45-deg mitered M.S. Channel V-Bracket and Details of 'X'."""
    half_tip = (hole_cc / 2.0 + end_margin)
    arm_outer = arm_inner + ch_depth * math.tan(math.radians(22.5))
    dy_rise = height - ch_depth
    # Exact 45 deg sloped leg -> horizontal run equals vertical rise dy_rise
    x_ti = half_tip - arm_inner
    x_to = half_tip - arm_outer
    x_bo = x_ti - dy_rise
    x_bi = x_to - dy_rise
    corr_base = 2.0 * x_bo
    corr_tip_bend = half_tip - x_bo

    def px(xmm):
        return cx + xmm * sc

    def py(ymm_from_top):
        return y_top + ymm_from_top * sc

    # Outer polygon of V-bracket (closed continuous path)
    outer_pts = [
        (px(-half_tip), py(0)),
        (px(-x_to), py(0)),
        (px(-x_bi), py(dy_rise)),
        (px(x_bi), py(dy_rise)),
        (px(x_to), py(0)),
        (px(half_tip), py(0)),
        (px(half_tip), py(ch_depth)),
        (px(x_ti), py(ch_depth)),
        (px(x_bo), py(height)),
        (px(-x_bo), py(height)),
        (px(-x_ti), py(ch_depth)),
        (px(-half_tip), py(ch_depth)),
    ]
    s.poly(outer_pts, cls="outline", fill="#f8fafc")

    # Miter butt weld lines at all 4 bends
    for sign in (-1, 1):
        s.line(px(sign * x_to), py(0), px(sign * x_ti), py(ch_depth), cls="outline")
        s.line(px(sign * x_bi), py(dy_rise), px(sign * x_bo), py(height), cls="outline")

    # Channel flange inner lines (offset ~6 mm inside web edges)
    fl = 7.0 * sc
    for sign in (-1, 1):
        s.line(px(sign * half_tip), y_top + fl, px(sign * (x_to + 3)), y_top + fl, cls="thin")
        s.line(px(sign * half_tip), py(ch_depth) - fl, px(sign * (x_ti - 3)), py(ch_depth) - fl, cls="thin")
    s.line(px(-x_bi), py(dy_rise) + fl, px(x_bi), py(dy_rise) + fl, cls="thin")
    s.line(px(-x_bo), py(height) - fl, px(x_bo), py(height) - fl, cls="thin")

    # Top insulator pin holes (in plan & elevation)
    for sign in (-1, 1):
        hx = px(sign * (hole_cc / 2.0))
        s.line(hx, y_top - 38, hx, py(ch_depth) + 12, cls="center")
        s.line(hx - 6, y_top, hx - 6, py(ch_depth), cls="hidden")
        s.line(hx + 6, y_top, hx + 6, py(ch_depth), cls="hidden")
        # Plan projection dot above top arms
        s.circle(hx, y_top - 28, 4.5, cls="outline", fill="#ffffff")
        s.line(hx - 12, y_top - 28, hx + 12, y_top - 28, cls="center")

    # Bottom mounting holes
    for hx_mm, h_lbl in bot_holes:
        hx = px(hx_mm)
        s.circle(hx, py(height - ch_depth / 2.0), 4.5, cls="outline", fill="#ffffff")
        s.line(hx, py(dy_rise) - 10, hx, py(height) + 14, cls="center")

    # Overall top hole c/c dim
    s.dim_h(px(-hole_cc / 2.0), px(hole_cc / 2.0), y_top - 28, f"{int(hole_cc)}", side="top", offset=28)

    # Right top arm dims: 131/141 top, 25 + 75 bottom
    s.dim_h(px(x_to), px(half_tip), y_top, f"{arm_outer:.0f} ({arm_outer:.1f})", side="top", offset=16)
    s.dim_h(px(x_ti), px(hole_cc / 2.0), py(ch_depth), f"{int(arm_inner - end_margin)}", side="bottom", offset=16)
    s.dim_h(px(hole_cc / 2.0), px(half_tip), py(ch_depth), f"{int(end_margin)}", side="bottom", offset=16)

    # Height dim on left
    s.dim_v(px(-half_tip), y_top, py(height), f"{int(height)}", side="left", offset=26, ext_x2=px(-x_bo))

    # Angle labels on left leg
    s.text(px(-x_to) - 8, y_top - 10, "22.5°", size=10, weight="600", anchor="end")
    s.text(px(-x_ti) + 22, py(ch_depth) + 14, "45°", size=10, weight="600")
    s.text(px(-x_bo) - 16, py(height) - 14, "45°", size=10, weight="600", anchor="end")

    # Corrected vs Printed bottom dims (flagged!)
    s.dim_h(px(-half_tip), px(-x_bo), py(height), f"{corr_tip_bend:.0f}* (PRT:{printed_tip_bend:g})", side="bottom", offset=34, flag=True, ext_y1=py(ch_depth))
    s.dim_h(px(-x_bo), px(x_bo), py(height), f"{corr_base:.0f}* (PRT:{printed_base:g})", side="bottom", offset=34, flag=True)
    if len(bot_holes) >= 2:
        xs_outer = sorted([h[0] for h in bot_holes])
        s.dim_h(px(xs_outer[0]), px(xs_outer[-1]), py(height), f"{int(xs_outer[-1] - xs_outer[0])}", side="bottom", offset=14)

    # Leaders
    s.leader(px(x_to * 0.6), py(0) + 10, px(x_to * 0.6) - 60, py(ch_depth) + 16, "FULL STRENGTH BUTT WELD", align="end")
    s.leader(px(x_bo + 110), py(height - 110), px(x_bo + 150), py(height - 80), f"M.S. CHANNEL {channel_lbl}")
    s.leader(px(0), py(height - ch_depth / 2.0), px(20), py(height - ch_depth - 34), bot_holes[0][1])
    if len(bot_holes) == 3:
        s.leader(px(bot_holes[1][0]), py(height - ch_depth / 2.0), px(-35), py(height - ch_depth - 52), bot_holes[1][1], align="end")

    # DETAILS OF "X" (rotated end-on view of channel top arm)
    s.circle(px(hole_cc / 2.0), py(ch_depth / 2.0), 16, cls="thin")
    s.text(px(hole_cc / 2.0) + 12, py(ch_depth / 2.0) - 10, "X", size=10, weight="700")
    dw = ch_flange * 0.72
    dh = ch_depth * 0.72
    ft = 7.0
    d_x = [
        (x_detail, y_top),
        (x_detail + dw, y_top),
        (x_detail + dw, y_top + ft),
        (x_detail + ft, y_top + ft),
        (x_detail + ft, y_top + dh - ft),
        (x_detail + dw, y_top + dh - ft),
        (x_detail + dw, y_top + dh),
        (x_detail, y_top + dh),
    ]
    s.poly(d_x, cls="outline", fill="#e2e8f0")
    s.line(x_detail + dw / 2.0, y_top - 12, x_detail + dw / 2.0, y_top + ft + 8, cls="center")
    s.dim_v(x_detail + dw, y_top, y_top + dh, f"{int(ch_depth)}", side="right", offset=16, rotate_text=False)
    s.dim_h(x_detail, x_detail + dw / 2.0, y_top + dh, f"{int(ch_flange/2)}", side="bottom", offset=14)
    s.dim_h(x_detail + dw / 2.0, x_detail + dw, y_top + dh, f"{int(ch_flange/2)}", side="bottom", offset=14)
    s.leader(x_detail + dw / 2.0, y_top + ft / 2.0, x_detail + dw + 18, y_top - 16, top_hole_lbl)
    s.text(x_detail + dw / 2.0, y_top + dh + 42, 'DETAILS OF "X"', size=11, weight="700", anchor="middle", underline=True)

    s.view_title(cx, py(height) + 78, fig_title, scale="1:10")
    return py(height) + 100


def gen_page_024():
    # RE/LF/44 - M.S. 'V' Bracket & Top Adopter for 11 kV Line on P.C.C. Pole - Landscape (1600 x 1131)
    flags = [
        {
            "id": "INC-024-1",
            "category": "V-Bracket Width & Trigonometry Conflict (Fig-1)",
            "severity": "High",
            "summary": "Overall top hole c/c (1220 mm) + 2×75 mm ends requires 1370 mm overall tip-to-tip width, conflicting by 200 mm with bottom spans 422.5 + 325 + 422.5 = 1170 mm. Furthermore, 460 mm height with 75 mm channel (385 mm rise) at 45° requires 385 mm leg run -> 400 mm bottom outer base (338 mm inner) and 485 mm tip-to-outer-bend (422.5 came from (1220-325)/2 - 25 = 422.5, which is inner-bend run at 42.3°, not tip-to-bend at 45°).",
            "printed": "422.5 + 325 + 422.5 = 1170 mm vs 1220+150 = 1370 mm; 45° @ 460h",
            "corrected": "Modeled exact 45° mitered 75×40 channel: 1220 hole c/c (1370 overall), 460 h, 131.1 top arm, 400 bottom outer base, 485 tip-to-bend.",
            "action_in_svg": "Fixed Fig-1 geometry to true 45° / 1370 mm and flagged printed 422.5 / 325."
        },
        {
            "id": "INC-024-2",
            "category": "Height Extension Ambiguity (Fig-2)",
            "severity": "Medium",
            "summary": "Top Adapter overall height is 307.5 mm, while sub-dimensions show 100 mm top cap + 170 mm (= 270 mm to base-hole centerline) + 37.5 mm (half of 75 mm base flat) = 307.5 mm, but the 170 mm lower extension line visually drifts near the flat top edge.",
            "printed": "100 + 170 + 75 vs 307.5",
            "corrected": "Aligned 170 mm from bottom of 100 mm cap to the 22 dia hole centerline (100 + 170 + 75/2 = 307.5 mm).",
            "action_in_svg": "Drawn with exact 100 + 170 + 37.5 = 307.5 mm geometry."
        },
        {
            "id": "INC-024-3",
            "category": "Spelling Typos",
            "severity": "Low",
            "summary": "'TOP ADOPTER' printed instead of 'TOP ADAPTER' (title block, Fig-2, Note 1); 'CONTINUCUSLY WELDED' printed instead of 'CONTINUOUSLY WELDED'.",
            "printed": "TOP ADOPTER; CONTINUCUSLY WELDED",
            "corrected": "TOP ADAPTER; CONTINUOUSLY WELDED",
            "action_in_svg": "Corrected spellings in SVG while preserving reference traceability."
        }
    ]

    s = CadSheet(
        page_no=24,
        drg_no="RE/LF/44",
        title="DETAILS OF V-BRACKET & TOP ADAPTER FOR 11 KV LINE ON P.C.C. POLE (8.00 M LONG, W.L. 200 KG, F.O.S. 2.5) AT TANGENT LOCATION",
        scale="1:10",
        date="15.6.90",
        units="ALL DIMENSIONS ARE IN MM.",
        orientation="landscape",
        dept="R.E. (H.Q.)",
        drawn_by="TRACED",
        checked_by="-",
        approved_by="D.E. (TECH.)",
        reproduced_from="THIS DRG. IS REPRODUCED FROM DRG. NO. RE/LF/44 DT. 4.2.82 WITH REVISIONS."
    )

    draw_v_bracket(
        s, cx=420, y_top=175, sc=0.50,
        hole_cc=1220, end_margin=75, arm_inner=100, height=460, ch_depth=75, ch_flange=40,
        channel_lbl="75 x 40", printed_tip_bend=422.5, printed_base=325,
        top_hole_lbl="22 φ HOLE",
        bot_holes=[(-117.5, "22 mm φ HOLE (2 NOS. AT 235 c/c)"), (117.5, "22 mm φ HOLE")],
        fig_title="FIG - 1 : V - BRACKET",
        x_detail=845
    )

    # --- FIG-2 (RIGHT): TOP ADAPTER ---
    sc2 = 0.72
    fx = 1135.0
    sx = 1390.0
    y2_top = 185.0
    h_tot = 307.5 * sc2  # 221.4
    h_100 = 100.0 * sc2  # 72.0
    h_170 = 170.0 * sc2  # 122.4
    h_75 = 75.0 * sc2    # 54.0
    w_295 = 295.0 * sc2  # 212.4
    w_225 = 225.0 * sc2  # 162.0
    w_75 = 75.0 * sc2    # 54.0
    w_50 = 50.0 * sc2    # 36.0
    w_100 = 100.0 * sc2  # 72.0

    y_hole_cl = y2_top + h_100 + h_170  # y2_top + 270*sc2
    y2_bot = y2_top + h_tot  # y_hole_cl + 37.5*sc2

    # Front view: 75x40 vertical channel + 100x50 top cap + 75x8 base flat
    s.rect(fx - w_100 / 2.0, y2_top, w_100, h_100, cls="outline", fill="#e2e8f0")
    s.rect(fx - w_75 / 2.0, y2_top, w_75, h_tot - 4, cls="outline", fill="#f8fafc")
    s.rect(fx - w_295 / 2.0, y_hole_cl - h_75 / 2.0, w_295, h_75, cls="outline", fill="#e2e8f0")
    s.line(fx, y2_top - 22, fx, y2_bot + 16, cls="center")
    for sign in (-1, 1):
        hx = fx + sign * (w_225 / 2.0)
        s.circle(hx, y_hole_cl, 5.5, cls="outline", fill="#ffffff")
        s.centerline_cross(hx, y_hole_cl, 12, 12)
    s.dim_v(fx + w_75 / 2.0, y2_top, y2_top + h_100, "100", side="right", offset=22)
    s.dim_v(fx + w_75 / 2.0, y2_top + h_100, y_hole_cl, "170*", side="right", offset=22, flag=True)
    s.dim_h(fx - w_225 / 2.0, fx + w_225 / 2.0, y_hole_cl + h_75 / 2.0, "225", side="bottom", offset=16)
    s.dim_h(fx - w_295 / 2.0, fx + w_295 / 2.0, y_hole_cl + h_75 / 2.0, "295", side="bottom", offset=38)
    s.leader(fx - w_75 / 2.0, y2_top + 95, fx - 85, y2_top + 85, "75 x 40", align="end")
    s.leader(fx - w_295 / 2.0 + 18, y_hole_cl - h_75 / 2.0, fx - 125, y_hole_cl - 45, "75 x 8 M.S. FLAT", align="end")
    s.leader(fx - w_225 / 2.0, y_hole_cl, fx - 120, y_hole_cl + 62, "22 φ HOLE (2 NOS.)", align="end")

    # Side view: 100x50 top (50 wide x 100 tall), 75x40 web (40 wide), 75 flat base
    s.rect(sx - w_50 / 2.0, y2_top, w_50, h_100, cls="outline", fill="#e2e8f0")
    s.rect(sx - 40 * sc2 / 2.0, y2_top, 40 * sc2, h_tot, cls="outline", fill="#f8fafc")
    s.rect(sx - 10, y_hole_cl - h_75 / 2.0, 20, h_75, cls="outline", fill="#cbd5e1")
    s.line(sx, y2_top - 22, sx, y2_bot + 16, cls="center")
    s.line(sx - 25, y_hole_cl, sx + 25, y_hole_cl, cls="center")
    s.dim_h(sx - w_50 / 2.0, sx, y2_top, "25", side="top", offset=16)
    s.dim_h(sx, sx + w_50 / 2.0, y2_top, "25", side="top", offset=16)
    s.dim_v(sx + w_50 / 2.0, y2_top, y2_top + h_100, "100", side="right", offset=20)
    s.dim_v(sx + 10, y_hole_cl - h_75 / 2.0, y2_bot, "75", side="right", offset=28, rotate_text=False)
    s.dim_v(fx - w_295 / 2.0, y2_top, y2_bot, "307.5", side="left", offset=-190, ext_x1=sx - w_50 / 2.0, ext_x2=sx - 10)
    s.leader(sx, y2_top + 6, sx + 45, y2_top - 28, "22 φ HOLE")
    s.leader(sx + w_50 / 2.0, y2_top + 50, sx + 55, y2_top + 55, "100 x 50")
    s.leader(sx - 40 * sc2 / 2.0, y2_top + 10, sx - 65, y2_top - 28, "CONTINUOUSLY WELDED", align="end")

    s.view_title(1245, y2_bot + 85, "FIG - 2 : TOP ADAPTER (PRINTED: TOP ADOPTER)", scale="1:10")

    # Notes & Flag Box
    y_n = s.draw_notes(65, 585, 540, "NOTES:", [
        "1. FOR DETAILS OF FIXING ARRANGEMENT OF V-BRACKET & TOP ADAPTER REF. DRG. NO. RE/PCC/15.",
        "2. FOR DETAILS OF P.C.C. POLE REF. DRG. NO. RE/PCC/11B.",
        "3. ALL FERROUS PARTS TO BE HOT-DIP GALVANISED AFTER FABRICATION."
    ])
    s.draw_flag_box(65, max(y_n + 14, 710), 1030, flags)
    s.draw_title_block(w=440, h=175)
    s.save("SVG/024_RE-LF-44.svg")

    save_json(24, {
        "page": 24,
        "index_sl": "24",
        "drg_no": "RE/LF/44",
        "title": "DETAILS OF V-BRACKET & TOP ADAPTER FOR 11 KV LINE ON P.C.C. POLE (8.00 M LONG, W.L. 200 KG, F.O.S. 2.5) AT TANGENT LOCATION",
        "index_title": "M.S. 'V' Bracket & Top Adopter for 11 Kv Line on P.C.C. Pole",
        "scale": "1:10",
        "units": "mm",
        "date": "15.6.90",
        "reproduced_from": "RE/LF/44 DT. 4.2.82 WITH REVISIONS",
        "source_jpg": "JPEG/Microsoft Word - drawing._033.jpg",
        "svg_file": "SVG/024_RE-LF-44.svg",
        "bom_type": "Derived",
        "bom_items": [
            {"mark_no": "Fig.1", "item_name": "M.S. 'V' Bracket (11 kV)", "specification": "75 x 40 mm M.S. channel, 45° mitered butt-welded bends, 1220 mm pin hole c/c (1370 mm overall), 460 mm height, two 22 mm dia top holes + two 22 mm dia base holes at 235 mm c/c", "material": "Galvanised Mild Steel", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/44", "bom_source": "Derived from Drawing"},
            {"mark_no": "Fig.2-A", "item_name": "Top Adapter Vertical Channel", "specification": "75 x 40 mm M.S. channel, 307.5 mm overall height, continuously welded", "material": "Galvanised Mild Steel", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/44", "bom_source": "Derived from Drawing"},
            {"mark_no": "Fig.2-B", "item_name": "Top Adapter Cap Channel", "specification": "100 x 50 mm M.S. channel, 100 mm long, one 22 mm dia central hole (25+25 mm)", "material": "Galvanised Mild Steel", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/44", "bom_source": "Derived from Drawing"},
            {"mark_no": "Fig.2-C", "item_name": "Top Adapter Pole Clamp Flat", "specification": "75 x 8 mm M.S. flat, 295 mm long, two 22 mm dia holes at 225 mm c/c", "material": "Galvanised Mild Steel", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/44", "bom_source": "Derived from Drawing"}
        ],
        "inconsistencies": flags,
        "notes": [
            "For fixing arrangement ref. Drg. No. RE/PCC/15; for P.C.C. pole ref. Drg. No. RE/PCC/11B.",
            "Reproduced from Drg. No. RE/LF/44 dt. 4.2.82 with revisions."
        ]
    })


def gen_page_025():
    # RE/LF/45 - M.S. 'V' Bracket & Top Adopter for 33 kV Line on Rail Pole - Landscape (1600 x 1131)
    flags = [
        {
            "id": "INC-025-1",
            "category": "V-Bracket Width & Trigonometry Conflict (Fig-1)",
            "severity": "High",
            "summary": "Overall top hole c/c (1525 mm) + 2×75 mm ends requires 1675 mm overall tip-to-tip width, conflicting by 200 mm with printed bottom spans 413 + 649 + 413 = 1475 mm. Furthermore, 463 mm height with 100 mm channel (363 mm rise) at 45° requires 363 mm leg run -> 749 mm bottom outer base (666 mm inner) and 463 mm tip-to-outer-bend (413 came from (1525-649)/2 - 25 = 413, which corresponds to 41.3° leg slope, not 45°).",
            "printed": "413 + 649 + 413 = 1475 mm vs 1525+150 = 1675 mm; 45° @ 463h",
            "corrected": "Modeled exact 45° mitered 100×50 channel: 1525 hole c/c (1675 overall), 463 h, 141.4 top arm, 749 bottom outer base, 463 tip-to-bend.",
            "action_in_svg": "Fixed Fig-1 geometry to true 45° / 1675 mm and flagged printed 413 / 649."
        },
        {
            "id": "INC-025-2",
            "category": "Spelling Typos",
            "severity": "Low",
            "summary": "Sheet prints 'TOP ADOPTER' instead of 'TOP ADAPTER' (title block, Fig-2, Note 1); 'CONTINIOUSLY WELDED' instead of 'CONTINUOUSLY WELDED'; Note 4 prints 'TIIIS DRG. IS' instead of 'THIS DRG. IS'.",
            "printed": "TOP ADOPTER; CONTINIOUSLY WELDED; TIIIS DRG.",
            "corrected": "TOP ADAPTER; CONTINUOUSLY WELDED; THIS DRG.",
            "action_in_svg": "Corrected spellings in SVG."
        },
        {
            "id": "INC-025-3",
            "category": "Duplicate / Ambiguous Channel Callout (Fig-2)",
            "severity": "Low",
            "summary": "Both Front and Side views of Fig-2 point '75 x 40' to the vertical channel (which is 75 mm wide in front view and 40 mm deep in side view, topped by a 100 x 50 cap channel over 100 mm height, 730 mm total).",
            "printed": "75 x 40 called out twice (front & side); 75 at top front vs 40 at bottom side.",
            "corrected": "Clarified 75 x 40 vertical channel (75 mm web face, 40 mm flange depth) x 730 mm long with 100 x 50 top cap.",
            "action_in_svg": "Drawn with clear front/side orthographic alignment."
        }
    ]

    s = CadSheet(
        page_no=25,
        drg_no="RE/LF/45",
        title="DETAILS OF V-BRACKET & TOP ADAPTER FOR 33 KV OVERHEAD LINE ON 44.61 KG/M M.S. RAIL POLE AT TANGENT LOCATION",
        scale="1:10",
        date="18.6.90",
        units="ALL DIMENSIONS ARE IN M.M.",
        orientation="landscape",
        dept="R.E. (H.Q.)",
        drawn_by="TRACED",
        checked_by="-",
        approved_by="D.E. (TECH.)",
        reproduced_from="THIS DRG. IS REPRODUCED FROM DRG. NO. RE/LF/45 DT. 27.2.82 WITH REVISIONS."
    )

    draw_v_bracket(
        s, cx=435, y_top=175, sc=0.42,
        hole_cc=1525, end_margin=75, arm_inner=100, height=463, ch_depth=100, ch_flange=50,
        channel_lbl="100 x 50", printed_tip_bend=413, printed_base=649,
        top_hole_lbl="26 φ HOLE",
        bot_holes=[(-112.5, "18 φ HOLE (2 NOS. AT 225 c/c)"), (0.0, "22 φ HOLE (CENTER)"), (112.5, "18 φ HOLE")],
        fig_title="FIG - 1 : V - BRACKET",
        x_detail=865
    )

    # --- FIG-2 (RIGHT): TOP ADAPTER (730 mm long) ---
    sc2 = 0.56
    fx = 1145.0
    sx = 1380.0
    y2_top = 155.0
    h_tot = 730.0 * sc2  # 408.8
    h_100 = 100.0 * sc2  # 56.0
    h_50 = 50.0 * sc2    # 28.0
    h_102 = 102.0 * sc2  # 57.12
    w_75 = 75.0 * sc2    # 42.0
    w_50 = 50.0 * sc2    # 28.0
    w_40 = 40.0 * sc2    # 22.4
    y2_bot = y2_top + h_tot

    # Front view (75 mm wide face of 75x40 channel, 730 mm tall)
    s.rect(fx - w_75 / 2.0, y2_top, w_75, h_tot, cls="outline", fill="#f8fafc")
    s.rect(fx - w_50 / 2.0, y2_top, w_50, h_100, cls="hidden")  # 100x50 cap behind/inside
    s.line(fx, y2_top - 18, fx, y2_bot + 18, cls="center")
    # Two 18 dia holes at 50 and 50+102 from bottom
    yh1 = y2_bot - h_50
    yh2 = yh1 - h_102
    for yh in (yh1, yh2):
        s.circle(fx, yh, 4.5, cls="outline", fill="#ffffff")
        s.line(fx - 18, yh, fx + 18, yh, cls="center")

    s.dim_h(fx - w_75 / 2.0, fx + w_75 / 2.0, y2_top, "75", side="top", offset=16)
    s.dim_v(fx + w_75 / 2.0, yh1, y2_bot, "50", side="right", offset=22, rotate_text=False)
    s.dim_v(fx + w_75 / 2.0, yh2, yh1, "102", side="right", offset=22)
    s.leader(fx - w_75 / 2.0, y2_top + 120, fx - 62, y2_top + 100, "75 x 40", align="end")
    s.leader(fx - 4.5, yh2, fx - 55, yh2 - 20, "18 φ HOLES (2 NOS.)", align="end")

    # Side view (100x50 top cap + 40 mm depth of 75x40 channel)
    s.rect(sx - w_40 / 2.0, y2_top, w_40, h_tot, cls="outline", fill="#f8fafc")
    s.rect(sx - w_50 / 2.0, y2_top, w_50, h_100, cls="outline", fill="#e2e8f0")
    s.line(sx, y2_top - 18, sx, y2_bot + 18, cls="center")
    s.dim_h(sx - w_50 / 2.0, sx, y2_top, "25", side="top", offset=16)
    s.dim_h(sx, sx + w_50 / 2.0, y2_top, "25", side="top", offset=16)
    s.dim_h(sx - w_40 / 2.0, sx + w_40 / 2.0, y2_bot, "40", side="bottom", offset=16)
    s.dim_v(sx - w_50 / 2.0, y2_top, y2_top + h_100, "100", side="left", offset=20)
    s.dim_v(sx + w_50 / 2.0, y2_top, y2_bot, "730", side="right", offset=26, ext_x2=sx + w_40 / 2.0)

    s.leader(sx, y2_top + 6, sx - 20, y2_top - 32, "26 φ HOLE", align="end")
    s.leader(sx + w_50 / 2.0, y2_top + 4, sx + 40, y2_top - 32, "CONTINUOUSLY WELDED")
    s.leader(sx - w_50 / 2.0, y2_top + 68, sx - 55, y2_top + 68, "100 x 50", align="end")
    s.leader(sx - w_40 / 2.0, y2_top + 220, sx - 55, y2_top + 205, "75 x 40", align="end")

    s.view_title(1265, y2_bot + 58, "FIG - 2 : TOP ADAPTER (PRINTED: TOP ADOPTER)", scale="1:10")

    # Notes & Flag Box
    y_n = s.draw_notes(65, 565, 560, "NOTES:", [
        "1. FOR DETAILS OF FIXING ARRANGEMENT OF V-BRACKET & TOP ADAPTER REFER DRG. NO. RE/HT/55.",
        "2. FOR DETAILS OF 44.61 KG/M M.S. RAIL POLE REFER DRG. NO. RE/HT/50.",
        "3. ALL FERROUS PARTS TO BE HOT-DIP GALVANISED AFTER FABRICATION."
    ])
    s.draw_flag_box(65, max(y_n + 14, 700), 1030, flags)
    s.draw_title_block(w=440, h=175)
    s.save("SVG/025_RE-LF-45.svg")

    save_json(25, {
        "page": 25,
        "index_sl": "25",
        "drg_no": "RE/LF/45",
        "title": "DETAILS OF V-BRACKET & TOP ADAPTER FOR 33 KV OVERHEAD LINE ON 44.61 KG/M M.S. RAIL POLE AT TANGENT LOCATION",
        "index_title": "M.S. 'V' Bracket & Top Adopter for 33 Kv Line on Rail Pole",
        "scale": "1:10",
        "units": "mm",
        "date": "18.6.90",
        "reproduced_from": "RE/LF/45 DT. 27.2.82 WITH REVISIONS",
        "source_jpg": "JPEG/Microsoft Word - drawing._034.jpg",
        "svg_file": "SVG/025_RE-LF-45.svg",
        "bom_type": "Derived",
        "bom_items": [
            {"mark_no": "Fig.1", "item_name": "M.S. 'V' Bracket (33 kV)", "specification": "100 x 50 mm M.S. channel, 45° mitered butt-welded bends, 1525 mm pin hole c/c (1675 mm overall), 463 mm height, two 26 mm dia top holes + two 18 mm dia holes at 225 mm c/c + one 22 mm dia center hole", "material": "Galvanised Mild Steel", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/45", "bom_source": "Derived from Drawing"},
            {"mark_no": "Fig.2-A", "item_name": "Top Adapter Vertical Channel", "specification": "75 x 40 mm M.S. channel, 730 mm long, two 18 mm dia holes at 50 mm & 152 mm (50+102) from bottom", "material": "Galvanised Mild Steel", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/45", "bom_source": "Derived from Drawing"},
            {"mark_no": "Fig.2-B", "item_name": "Top Adapter Cap Channel", "specification": "100 x 50 mm M.S. channel, 100 mm long, continuously welded to 75x40 channel, one 26 mm dia central hole (25+25 mm)", "material": "Galvanised Mild Steel", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/45", "bom_source": "Derived from Drawing"}
        ],
        "inconsistencies": flags,
        "notes": [
            "For fixing arrangement refer Drg. No. RE/HT/55; for 44.61 kg/m M.S. Rail Pole refer Drg. No. RE/HT/50.",
            "Reproduced from Drg. No. RE/LF/45 dt. 27.2.82 with revisions."
        ]
    })


if __name__ == "__main__":
    gen_page_020()
    gen_page_021()
    gen_page_022()
    gen_page_023()
    gen_page_024()
    gen_page_025()
    print("Generated Pages 20-25 SVGs and JSONs successfully.")
