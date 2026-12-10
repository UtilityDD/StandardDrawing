"""Generate clean CAD SVGs, BOM JSONs, and Consistency Flags for Pages 32 to 37."""
from __future__ import annotations

import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from cad_svg import CadSheet, fmt_num


def save_json(page: int, data: dict) -> None:
    os.makedirs("data", exist_ok=True)
    with open(f"data/page_{page:03d}.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def draw_merged_table(
    s: CadSheet,
    x: float,
    y: float,
    col_widths: list[float],
    header_rows: list[list[tuple[str, int, int]]],
    data_rows: list[list[str]],
    title: str | None = None,
    row_h: float = 22,
    hdr_row_h: float = 20,
    font_size: float = 9.0,
    header_size: float = 8.6,
    aligns: list[str] | None = None,
    flag_cells: set[tuple[int, int]] | None = None,
) -> float:
    """Draw a CAD table supporting multi-row merged column/row-span headers."""
    n_cols = len(col_widths)
    n_hdr = len(header_rows)
    total_w = sum(col_widths)
    cur_y = y
    if title:
        s.text(x, cur_y - 6, title, size=10.8, weight="700", underline=True)

    cx_bounds = [x]
    for w in col_widths:
        cx_bounds.append(cx_bounds[-1] + w)

    total_hdr_h = n_hdr * hdr_row_h
    s.rect(x, cur_y, total_w, total_hdr_h, cls="outline", fill="#f1f5f9")

    occupied = [[False] * n_cols for _ in range(n_hdr)]
    for r, row_specs in enumerate(header_rows):
        c_ptr = 0
        for label, cspan, rspan in row_specs:
            while c_ptr < n_cols and occupied[r][c_ptr]:
                c_ptr += 1
            if c_ptr >= n_cols:
                break
            for rr in range(r, min(r + rspan, n_hdr)):
                for cc in range(c_ptr, min(c_ptr + cspan, n_cols)):
                    occupied[rr][cc] = True
            cell_x = cx_bounds[c_ptr]
            cell_y = cur_y + r * hdr_row_h
            cell_w = cx_bounds[c_ptr + cspan] - cell_x
            cell_h = rspan * hdr_row_h
            s.rect(cell_x, cell_y, cell_w, cell_h, cls="thin", fill="none")
            lines = str(label).split("\n")
            line_step = header_size + 2.2
            start_ty = cell_y + (cell_h - (len(lines) - 1) * line_step) / 2 + header_size * 0.35
            is_flag = "*" in str(label)
            fill_clr = "#b45309" if is_flag else "#0f172a"
            for li, ln in enumerate(lines):
                s.text(
                    cell_x + cell_w / 2,
                    start_ty + li * line_step,
                    ln,
                    size=header_size,
                    anchor="middle",
                    weight="700",
                    fill=fill_clr,
                )
            c_ptr += cspan

    cur_y += total_hdr_h

    for r_idx, row in enumerate(data_rows):
        bg = "#ffffff" if r_idx % 2 == 0 else "#f8fafc"
        lines_per_col = [str(row[i]).split("\n") if i < len(row) else [""] for i in range(n_cols)]
        max_l = max(len(ls) for ls in lines_per_col)
        rh = max(row_h, max_l * (font_size + 2.8) + 7)
        s.rect(x, cur_y, total_w, rh, cls="thin", fill=bg)
        for i in range(n_cols):
            if i > 0:
                s.line(cx_bounds[i], cur_y, cx_bounds[i], cur_y + rh, cls="thin")
            al = aligns[i] if aligns and i < len(aligns) else "middle"
            tx = cx_bounds[i] + col_widths[i] / 2 if al == "middle" else cx_bounds[i] + 5
            is_fc = flag_cells and (r_idx, i) in flag_cells
            if is_fc:
                s.rect(cx_bounds[i], cur_y, col_widths[i], rh, cls="thin", fill="#fef3c7")
            lines = lines_per_col[i]
            line_step = font_size + 2.6
            start_ty = cur_y + (rh - (len(lines) - 1) * line_step) / 2 + font_size * 0.35
            for li, ln in enumerate(lines):
                s.text(
                    tx,
                    start_ty + li * line_step,
                    ln,
                    size=font_size,
                    anchor=al,
                    weight="700" if is_fc else "500",
                    fill="#b45309" if is_fc else "#0f172a",
                )
        cur_y += rh

    s.rect(x, y, total_w, cur_y - y, cls="outline", fill="none")
    return cur_y


def draw_barbed_wire(s: CadSheet, cx: float, w: float, y1: float, y2: float, pitch_px: float = 11) -> None:
    """Draw helical barbed wire anti-climbing coil on a pole segment."""
    y = y1
    while y < y2 - 2:
        y_next = min(y + pitch_px, y2)
        s.line(cx - w / 2 - 2, y, cx + w / 2 + 2, y_next, cls="thin")
        # small barb tick
        mx = cx + (w / 4 if int((y - y1) / pitch_px) % 2 == 0 else -w / 4)
        my = (y + y_next) / 2
        s.line(mx - 3, my - 3, mx + 3, my + 3, cls="thin")
        y += pitch_px


def draw_single_salwood_pole(
    s: CadSheet,
    cx: float,
    y_pole_top: float,
    y_gl: float,
    kicking_h_mm: int,
    sc_x: float = 0.145,
    sc_v: float = 0.132,
    show_callouts: bool = True,
    kicking_flag: bool = False,
) -> dict:
    """Draw single 8000 mm Salwood pole assembly (cross-arm, V-brace, top adopter, barbed wire, pit).

    Returns key anchor coordinates for stays / earthing / leaders.
    """
    # Vertical mapping (compressed across pole break line so 8000 mm fits nicely)
    # Top assembly (true proportional sc_v)
    y_tip = y_pole_top
    y_xarm_c = y_tip + 280 * sc_v          # 280 mm from pole tip to cross-arm CL (230 to top of 100x100 arm)
    xarm_h = 100 * sc_v
    y_xarm_top = y_xarm_c - xarm_h / 2
    y_xarm_bot = y_xarm_c + xarm_h / 2
    y_adopter_top = y_xarm_c - 535 * sc_v  # 535 mm above cross-arm CL
    y_brace_bot = y_xarm_c + 460 * sc_v    # 460 mm below cross-arm CL
    y_pin_outer = y_xarm_top - 400 * sc_v  # 400 mm above cross-arm top
    y_pin_top = y_adopter_top - 400 * sc_v # 400 mm above adopter top? Wait: check visually

    # Barbed wire & GL below break line
    y_break_top = y_brace_bot + 36
    y_break_bot = y_break_top + 18
    y_bw_top = y_break_bot + 10
    bw_h = 1225 * sc_v * 0.85
    y_bw_bot = y_bw_top + bw_h
    gl_gap = 3050 * sc_v * 0.62
    y_gl_calc = y_bw_bot + gl_gap
    # Use passed y_gl or scale gap
    y_gl_use = y_gl
    pit_h = 1500 * sc_v
    slab_h = 100 * sc_v * 1.4
    y_pole_bot = y_gl_use + pit_h
    y_slab_bot = y_pole_bot + slab_h

    pole_w_top = 127 * sc_x
    pole_w_bot = 203 * sc_x
    pole_w_mid = 165 * sc_x
    pit_w = 750 * sc_x * 1.15

    # Foundation Pit (Aggregate + earth rammed 60:40 + 1:3:6 C.C. slab)
    s.rect(cx - pit_w / 2, y_gl_use, pit_w, pit_h, cls="outline", fill="url(#hatch-ballast)")
    s.rect(cx - pit_w / 2, y_pole_bot, pit_w, slab_h, cls="outline", fill="url(#hatch-concrete)")
    s.draw_ground_line(cx - pit_w / 2 - 28, cx + pit_w / 2 + 28, y_gl_use)

    # Pole shaft: upper portion (y_tip to y_break_top)
    roof_h = (pole_w_top / 2) * math.tan(math.radians(30))
    s.poly([
        (cx, y_tip),
        (cx + pole_w_top / 2, y_tip + roof_h),
        (cx + pole_w_mid * 0.44, y_break_top),
        (cx - pole_w_mid * 0.44, y_break_top),
        (cx - pole_w_top / 2, y_tip + roof_h),
    ], cls="outline", fill="#ffffff")

    # Pole shaft: lower portion (y_break_bot to y_pole_bot)
    s.poly([
        (cx - pole_w_mid * 0.45, y_break_bot),
        (cx + pole_w_mid * 0.45, y_break_bot),
        (cx + pole_w_bot / 2, y_pole_bot),
        (cx - pole_w_bot / 2, y_pole_bot),
    ], cls="outline", fill="#ffffff")

    # Break lines on pole shaft
    s.draw_break_line(cx - pole_w_mid * 0.55, cx + pole_w_mid * 0.55, y_break_top)
    s.draw_break_line(cx - pole_w_mid * 0.55, cx + pole_w_mid * 0.55, y_break_bot)

    # Kicking block at bottom (500 mm or 600 mm from butt)
    y_kick = y_pole_bot - kicking_h_mm * sc_v
    kick_d = 125 * sc_v * 1.15
    s.rect(cx - pole_w_bot / 2 - 14, y_kick - kick_d / 2, pole_w_bot + 28, kick_d, cls="hidden")
    s.circle(cx + pole_w_bot / 2 + 14, y_kick, kick_d / 2, cls="outline", fill="#f8fafc")
    s.line(cx - pole_w_bot / 2 - 18, y_kick, cx + pole_w_bot / 2 + 24, y_kick, cls="center")

    # Barbed wire & Danger board
    y_bw_top_use = y_gl_use - gl_gap - bw_h
    y_bw_bot_use = y_gl_use - gl_gap
    # Redraw lower break just above barbed wire if needed — keep y_break_bot clean above y_bw_top_use
    draw_barbed_wire(s, cx, pole_w_mid * 0.92, y_bw_top_use, y_bw_bot_use, pitch_px=10)
    # Danger board near bottom of barbed wire
    db_y = y_bw_bot_use - 22
    s.rect(cx - pole_w_mid * 0.46 - 4, db_y, 4, 22, cls="outline", fill="#cbd5e1")
    s.leader(cx - pole_w_mid * 0.46 - 4, db_y + 11, cx - 72, db_y - 4, "DANGER BOARD", align="end", size=9.5)

    # Cross-arm (1675 mm long, 100x100)
    xarm_w = 1675 * sc_x
    xarm_half = xarm_w / 2
    s.rect(cx - xarm_half, y_xarm_top, xarm_w, xarm_h, cls="outline", fill="#f8fafc")
    s.line(cx - xarm_half - 10, y_xarm_c, cx + xarm_half + 10, y_xarm_c, cls="center")

    # Top Adopter (75x75x6 angle from y_adopter_top down to y_brace_bot)
    ad_w = 75 * sc_x * 1.15
    s.rect(cx - ad_w / 2, y_adopter_top, ad_w, y_brace_bot - y_adopter_top + 6, cls="outline", fill="#e2e8f0")
    # 100x50 channel at top of adopter
    s.rect(cx - 100 * sc_x * 0.5, y_adopter_top, 100 * sc_x, 50 * sc_v * 1.2, cls="outline", fill="#cbd5e1")

    # Cross-bracing V-legs (150 mm inward from outer pin = 225 mm from end -> 612.5 mm from CL)
    pin_off_x = (1525 / 2) * sc_x
    brace_x = pin_off_x - 150 * sc_x
    for sign in (-1, 1):
        bx_top = cx + sign * brace_x
        bx_bot = cx + sign * 4
        s.line(bx_top, y_xarm_c, bx_bot, y_brace_bot, cls="outline-bold")
        s.line(bx_top, y_xarm_c + 4, bx_bot, y_brace_bot + 4, cls="thin")
        # Insulator pins & conductor circles
        px = cx + sign * pin_off_x
        s.line(px, y_xarm_top, px, y_pin_outer, cls="outline")
        s.circle(px, y_pin_outer, 4.5, cls="outline", fill="#ffffff")
        s.line(px - 10, y_pin_outer, px + 10, y_pin_outer, cls="center")

    # Top conductor pin & circle (above adopter)
    y_pin_top = y_adopter_top - 400 * sc_v * 0.72
    s.line(cx, y_adopter_top, cx, y_pin_top, cls="outline")
    s.circle(cx, y_pin_top, 4.5, cls="outline", fill="#ffffff")
    s.line(cx - 12, y_pin_top, cx + 12, y_pin_top, cls="center")
    s.line(cx, y_pin_top - 14, cx, y_pole_bot + 16, cls="center")

    # Dimensions
    s.dim_h(cx - pin_off_x, cx + pin_off_x, y_pin_top - 10, "1525", side="top", offset=16, ext_y1=y_pin_outer, ext_y2=y_pin_outer)
    s.dim_v(cx + 12, y_pin_top, y_adopter_top, "400", side="right", offset=22, ext_x1=cx, ext_x2=cx + ad_w / 2)
    s.dim_v(cx - xarm_half, y_pin_outer, y_xarm_top, "400", side="left", offset=24, ext_x1=cx - pin_off_x, ext_x2=cx - xarm_half)
    s.dim_v(cx - xarm_half, y_tip, y_xarm_top, "230", side="left", offset=-48, ext_x1=cx, ext_x2=cx)
    s.dim_v(cx - xarm_half, y_xarm_top, y_xarm_bot, "100", side="left", offset=24, rotate_text=False)
    s.dim_h(cx - xarm_half, cx - pin_off_x, y_xarm_bot, "75", side="bottom", offset=18)
    s.dim_h(cx - pin_off_x, cx - brace_x, y_xarm_bot, "150", side="bottom", offset=34)

    s.dim_v(cx + xarm_half, y_adopter_top, y_xarm_c, "535", side="right", offset=34, ext_x1=cx + ad_w / 2, ext_x2=cx + xarm_half)
    s.dim_v(cx + xarm_half, y_pin_outer, y_xarm_c, "400", side="right", offset=16, ext_x1=cx + pin_off_x, ext_x2=cx + xarm_half)
    s.dim_v(cx + xarm_half, y_xarm_c, y_brace_bot, "460", side="right", offset=34, ext_x1=cx + xarm_half, ext_x2=cx)

    # Vertical pole dimensions
    s.dim_v(cx + pole_w_mid / 2 + 12, y_bw_top_use, y_bw_bot_use, "1225", side="right", offset=26, ext_x1=cx + pole_w_mid / 2, ext_x2=cx + pole_w_mid / 2)
    s.dim_v(cx + pole_w_mid / 2 + 12, y_bw_bot_use, y_gl_use, "3050", side="right", offset=26, ext_x1=cx + pole_w_mid / 2, ext_x2=cx + pit_w / 2)
    s.dim_v(cx + xarm_half, y_tip, y_pole_bot, "8000", side="right", offset=66, ext_x1=cx, ext_x2=cx + pole_w_bot / 2)

    # Pit dimensions
    s.dim_v(cx - pit_w / 2, y_gl_use, y_pole_bot, "1500", side="left", offset=34)
    s.dim_v(cx - pit_w / 2, y_kick, y_pole_bot, f"{kicking_h_mm}", side="left", offset=16, flag=kicking_flag, ext_x1=cx - pole_w_bot / 2, ext_x2=cx - pit_w / 2)
    s.dim_v(cx + pit_w / 2, y_pole_bot, y_slab_bot, "100", side="right", offset=16, rotate_text=False)
    s.dim_h(cx - pit_w / 2, cx + pit_w / 2, y_slab_bot, "750", side="bottom", offset=18)

    if show_callouts:
        s.callout_circle(cx + 75, y_xarm_c - 22, "1", r=9)
        s.leader(cx + 66, y_xarm_c - 22, cx + 66, y_xarm_c - 22, "", size=8)
        s.line(cx + 66, y_xarm_c - 22, cx + 48, y_xarm_c, cls="dim-line")
        s.callout_circle(cx - 88, y_brace_bot - 10, "2", r=9)
        s.line(cx - 79, y_brace_bot - 14, cx - 50, y_xarm_c + 24, cls="dim-line")
        s.callout_circle(cx + 42, y_brace_bot + 16, "3", r=9)
        s.line(cx + 33, y_brace_bot + 12, cx + 6, y_brace_bot + 2, cls="dim-line")
        s.callout_circle(cx + 88, y_xarm_c + 34, "4", r=9)
        s.line(cx + 80, y_xarm_c + 28, cx + brace_x - 4, y_xarm_c + 8, cls="dim-line")
        s.callout_circle(cx + 42, y_bw_top_use + 24, "5", r=9)
        s.line(cx + 33, y_bw_top_use + 24, cx + pole_w_mid / 2, y_bw_top_use + 24, cls="dim-line")
        s.callout_circle(cx + pole_w_bot / 2 + 44, y_kick - 20, "6", r=9)
        s.line(cx + pole_w_bot / 2 + 36, y_kick - 14, cx + pole_w_bot / 2 + 18, y_kick - 4, cls="dim-line")
        s.callout_circle(cx + 30, y_xarm_c - 24, "7", r=9)
        s.line(cx + 22, y_xarm_c - 18, cx + 2, y_xarm_c, cls="dim-line")
        s.callout_circle(cx - 40, y_brace_bot + 20, "8", r=9)
        s.line(cx - 32, y_brace_bot + 14, cx - 2, y_brace_bot, cls="dim-line")
        s.callout_circle(cx - 96, y_xarm_c + 32, "9", r=9)
        s.line(cx - 88, y_xarm_c + 26, cx - brace_x + 12, y_xarm_c + 12, cls="dim-line")
        s.callout_circle(cx - 56, y_xarm_c - 24, "10", r=9)
        s.line(cx - 56, y_xarm_c - 15, cx - brace_x, y_xarm_c, cls="dim-line")
        s.callout_circle(cx + pole_w_bot / 2 + 44, y_kick + 16, "11", r=9)
        s.line(cx + pole_w_bot / 2 + 36, y_kick + 10, cx + 6, y_kick, cls="dim-line")

    return {
        "y_tip": y_tip,
        "y_xarm_c": y_xarm_c,
        "y_brace_bot": y_brace_bot,
        "y_adopter_top": y_adopter_top,
        "y_gl": y_gl_use,
        "y_pole_bot": y_pole_bot,
        "y_slab_bot": y_slab_bot,
        "y_bw_top": y_bw_top_use,
        "y_bw_bot": y_bw_bot_use,
        "xarm_half": xarm_half,
        "pin_off_x": pin_off_x,
        "pit_w": pit_w,
        "pole_w_top": pole_w_top,
        "pole_w_bot": pole_w_bot,
    }


def gen_page_032():
    # RE/HT/44 - Single Salwood Pole Support at Tangent Location (33 kV) - Landscape
    flags = [
        {
            "id": "INC-032-1",
            "category": "Geometry / Detail Mismatch",
            "severity": "Medium",
            "summary": "Main elevation & RE/HT/45 place V-brace bottom bolt (Mark 8, 16 dia in 18 phi hole) 460 mm below cross-arm CL (22 phi hole), whereas Top Adopter detail shows 160 mm + 30 mm / 125 mm offset below 22 phi hole.",
            "printed": "Main elev: 460 mm below cross-arm; Top Adopter detail: 160 mm + 30 mm (125 mm offset)",
            "corrected": "Modeled Top Adopter lower bolt at 460 mm below cross-arm CL in main assembly and flagged 160 vs 460 mm detail mismatch.",
            "action_in_svg": "Highlighted conflicting 160 mm dimension on Top Adopter detail."
        },
        {
            "id": "INC-032-2",
            "category": "Cross-Sheet Geometry",
            "severity": "Medium",
            "summary": "Cross-arm brace hole offset (150 mm inward from outer pin = 225 mm from end) conflicts with RE/HT/45 Fig. 2 (150 mm from arm end); kicking block height 500 mm from butt conflicts with 600 mm on RE/HT/45 & RE/HT/46.",
            "printed": "Brace offset: 75+150=225 mm from end; Kicking block: 500 mm from butt",
            "corrected": "Retained 225 mm (75+150) & 500 mm per RE/HT/44 and flagged cross-sheet discrepancies vs RE/HT/45-46.",
            "action_in_svg": "Flagged 500 mm kicking block offset and cross-sheet brace difference."
        },
        {
            "id": "INC-032-3",
            "category": "Tabular / Units Error",
            "severity": "High",
            "summary": "Table A lists Modulus of Elasticity of green Salwood as 125 kg/cm^2 — missing x10^3 multiplier (standard IS:5978 Sal MOE is 125,000 kg/cm^2).",
            "printed": "125 kg/cm^2",
            "corrected": "125 x 10^3 kg/cm^2 (125,000 kg/cm^2)",
            "action_in_svg": "Corrected to 125 x 10^3 in Table A and highlighted cell."
        },
        {
            "id": "INC-032-4",
            "category": "BOM / Typographical",
            "severity": "Low",
            "summary": "Typos 'ADOPTER' (Adapter), 'STANDERD' (Standard), 'PERCEN', 'MODULOUS'; BOM Mark 5 (Barbed Wire) quantity blank; Marks 6, 8, 11 lacked callout circles on main view.",
            "printed": "ADOPTER, STANDERD, Mark 5 qty blank, Marks 6/8/11 unnumbered on drawing",
            "corrected": "Standardized labels, added callouts 6, 8, 11 on elevation, noted 'As reqd.' for Mark 5.",
            "action_in_svg": "Added missing callout circles 6, 8, 11 and standardized table text."
        }
    ]
    s = CadSheet(
        page_no=32,
        drg_no="RE/HT/44",
        title="GENERAL ARRANGEMENT OF SALWOOD SUPPORT AT TANGENT LOCATIONS FOR 33 KV OVER HEAD LINES",
        scale="N.T.S.",
        date="8.8.90",
        units="ALL DIMENSIONS ARE IN MM.",
        orientation="landscape",
        dept="R.E. (HQ)",
        reproduced_from="THIS DRAWING REPRODUCED FROM DRG. NO. RE/HT/44 DATED: 10.10.75 WITH REVISIONS.",
        approved_by="DE (TECH)",
    )

    # 1. Left: Main Pole Elevation
    cx = 215
    info = draw_single_salwood_pole(s, cx=cx, y_pole_top=140, y_gl=680, kicking_h_mm=500, sc_x=0.135, sc_v=0.125, show_callouts=True, kicking_flag=True)
    s.leader(cx - info["pit_w"] / 2, info["y_gl"] + 45, 52, info["y_gl"] - 58, [
        "AGGREGATE TO BE MIXED",
        "WITH EARTH AND RAMMED",
        "(B.B : EARTH :: 60 : 40)"
    ], align="start", size=8.8)
    s.leader(cx + info["pit_w"] / 2, info["y_pole_bot"] + 8, cx + 82, info["y_slab_bot"] + 16, [
        "CEMENT CONC. SLAB 1:3:6",
        "OR MAY BE CAST IN PIT"
    ], align="start", size=8.8)
    s.view_title(cx, 1020, "FRONT ELEVATION")

    # 2. Top-Middle: Side View of Pole Top
    sx = 475
    sc_v = 0.125
    s.rect(sx - 10, info["y_tip"] + 6, 20, 180, cls="outline", fill="#ffffff")
    s.poly([(sx - 10, info["y_tip"] + 6), (sx, info["y_tip"]), (sx + 10, info["y_tip"] + 6)], cls="outline", fill="#ffffff")
    s.draw_break_line(sx - 15, sx + 15, info["y_tip"] + 186)
    s.rect(sx - 14, info["y_adopter_top"], 10, info["y_brace_bot"] - info["y_adopter_top"] + 6, cls="outline", fill="#e2e8f0")
    s.rect(sx + 4, info["y_xarm_c"] - 7, 13, 14, cls="outline", fill="#f8fafc")
    s.line(sx - 14, info["y_brace_bot"], sx + 10, info["y_xarm_c"], cls="outline-bold")
    s.circle(sx, info["y_adopter_top"] - 400 * sc_v * 0.72, 4.5, cls="outline", fill="#ffffff")
    s.circle(sx + 10, info["y_xarm_c"] - 400 * sc_v - 6, 4.5, cls="outline", fill="#ffffff")
    s.line(sx, info["y_adopter_top"], sx, info["y_adopter_top"] - 400 * sc_v * 0.72, cls="outline")
    s.line(sx + 10, info["y_xarm_c"] - 7, sx + 10, info["y_xarm_c"] - 400 * sc_v - 6, cls="outline")
    s.view_title(sx, 360, "SIDE VIEW")

    # 3. Middle-Bottom: TOP ADOPTER Detail (Scale 1:10)
    ax, ay = 475, 480
    ad_sc = 0.36
    # Plan of top adopter (100x50 channel + 26 phi hole)
    s.rect(ax - 18, ay - 46, 36, 18, cls="outline", fill="#f1f5f9")
    s.circle(ax, ay - 37, 4.5, cls="outline", fill="#ffffff")
    s.centerline_cross(ax, ay - 37, 24, 14)
    s.leader(ax + 4, ay - 37, ax + 34, ay - 62, "26 φ HOLE", size=9.2)

    # Front & side of Top Adopter
    h535 = 535 * ad_sc
    h160 = 160 * ad_sc
    h125 = 125 * ad_sc
    aw = 24
    s.rect(ax - aw / 2, ay, aw, h535 + h160 + 20, cls="outline", fill="#f8fafc")
    s.rect(ax - 18, ay, 36, 50 * ad_sc, cls="outline", fill="#cbd5e1")
    s.circle(ax, ay + h535, 3.8, cls="outline", fill="#ffffff")
    s.circle(ax, ay + h535 + h160, 3.8, cls="outline", fill="#ffffff")
    s.line(ax, ay - 8, ax, ay + h535 + h160 + 28, cls="center")

    # Side view of adopter next to it
    asx = ax + 78
    s.rect(asx - 8, ay, 16, h535 + h160 + 20, cls="outline", fill="#f8fafc")
    s.rect(asx - 20, ay, 18, 50 * ad_sc, cls="outline", fill="#cbd5e1")
    s.line(asx, ay + h535 + h160 - h125, asx + 12, ay + h535 + h160, cls="outline")
    s.leader(asx - 10, ay + 6, asx + 28, ay - 30, ["100x50 CHANNEL", "TO BE WELDED"], size=8.8)
    s.leader(asx + 8, ay + 110, asx + 28, ay + 100, "75x75x6 ANGLE", size=8.8)

    s.dim_v(ax - aw / 2, ay, ay + h535, "535", side="left", offset=20)
    s.dim_v(ax - aw / 2, ay + h535, ay + h535 + h160, "160*", side="left", offset=20, flag=True)
    s.dim_v(asx + 12, ay + h535 + h160 - h125, ay + h535 + h160, "125", side="right", offset=16)
    s.leader(ax - 3.8, ay + h535, ax - 36, ay + h535 - 12, "22 φ HOLE", align="end", size=8.8)
    s.text(ax + 38, ay + h535 + h160 + 38, "TOP ADAPTER (DETAIL)", size=11, anchor="middle", weight="700", underline=True)
    s.text(ax + 38, ay + h535 + h160 + 53, "SCALE : 10 CM TO A METRE (1:10)", size=9.2, anchor="middle", fill="#334155")

    # 4. Right Side Tables (x = 670..1545)
    tx = 675
    cw_a = [65, 65, 50, 50, 105, 60, 85, 85, 85, 85, 75]  # sum = 810
    y_after_a = draw_merged_table(
        s, tx, 68, cw_a,
        header_rows=[
            [("REF\nIS NO.", 1, 2), ("DIMENSIONS", 3, 1), ("BOTANICAL\nNAME", 1, 2), ("TRADE\nNAME", 1, 2), ("AVG. WEIGHT\nAT 12% M.C.", 1, 2), ("STRENGTH IN GREEN CONDITION", 4, 1)],
            [("HEIGHT\nOF POLE", 1, 1), ("TOP\nDIA", 1, 1), ("BOT.\nDIA", 1, 1), ("STATIC BENDING\nMOR", 1, 1), ("MODULUS OF\nELASTICITY*", 1, 1), ("MAX. CRUSH.\nSTRESS", 1, 1), ("SHEAR\nSTRESS", 1, 1)],
            [("—", 1, 1), ("MM", 1, 1), ("MM", 1, 1), ("MM", 1, 1), ("—", 1, 1), ("—", 1, 1), ("KG/M³", 1, 1), ("KG/CM²", 1, 1), ("x10³ KG/CM²*", 1, 1), ("KG/CM²", 1, 1), ("KG/CM²", 1, 1)],
        ],
        data_rows=[["IS 5978-\n1970", "8000", "127\n(5\")", "203\n(8\")", "SHOREA\nROBUSTA\nGAERTN. F.", "SAL", "815", "845", "125\n(125x10³)", "425", "85"]],
        title="A. SPECIFICATIONS & ASSUMED STRENGTH FOR TREATED WOOD POLES",
        hdr_row_h=24,
        row_h=34,
        font_size=8.6,
        header_size=8.0,
        flag_cells={(0, 8)},
    )

    # Table B
    y_after_b = s.draw_table(
        tx, y_after_a + 26,
        col_widths=[250, 95, 95, 95],
        headers=["PARAMETER", "100 SQ.MM", "80 SQ.MM", "50 SQ.MM"],
        rows=[
            ["HEIGHT OF POLE IN MM", "8000", "8000", "8000"],
            ["FACTOR OF SAFETY", "3.0", "3.0", "3.0"],
            ["PERMISSIBLE MAX. SPAN (M)", "80", "92", "112"],
        ],
        title="B. PERMISSIBLE MAXIMUM SPAN FOR 33 KV LINES ON WOOD POLE (RURAL AREA)",
        font_size=8.8,
        header_size=8.6,
        pad_y=3,
    )
    s.text(tx + 555, y_after_a + 65, "C. PERMISSIBLE LINE DEVIATION AT", size=9.8, weight="700")
    s.text(tx + 555, y_after_a + 82, "   TANGENT LOCATIONS — NIL", size=9.8, weight="700")

    # Table D: Explicit Reference BOM (Marks 1..11)
    bom_rows = [
        ["1", "WOODEN CROSS ARM (TREATED)", "1 NO.", "DRG NO: RE/HT/45"],
        ["2", "WOODEN CROSS BRACING (TREATED)", "2 NOS.", "DRG NO: RE/HT/45"],
        ["3", "ANGLE IRON TOP ADAPTER (75x75x6)", "1 NO.", "DETAILS SHOWN"],
        ["4", "M.S. / F.I. STRAPS (40x6 MM)", "2x2 NOS.", "DRG NO: RE/HT/45"],
        ["5", "BARBED WIRE, TYPE-B IS 278/1978 SIZE 6", "AS REQD.*", "—"],
        ["6", "125 MM DIA, 1220 MM LONG KICKING BLOCK (TREATED)", "1 NO.", "WHEREVER NEC."],
        ["—", "HEXAGONAL NUTS & BOLTS WITH STANDARD WASHERS:", "—", "—"],
        ["7", "20 MM DIA, 250 MM LONG", "1 NO.", "—"],
        ["8", "16 MM DIA, 200 MM LONG", "1 NO.", "—"],
        ["9", "12 MM DIA, 75 MM LONG", "8 NOS.", "—"],
        ["10", "12 MM DIA, 150 MM LONG", "2 NOS.", "—"],
        ["11", "20 MM DIA, 380 MM LONG", "1 NO.", "—"],
    ]
    y_after_d = s.draw_table(
        tx, y_after_b + 26,
        col_widths=[65, 420, 100, 185],
        headers=["MARK NO.", "ITEM AND SPECIFICATION", "QUANTITY", "REFERENCE"],
        rows=bom_rows,
        title="D. REFERENCE (BILL OF MATERIALS)",
        font_size=8.8,
        header_size=8.8,
        pad_y=3,
        aligns=["middle", "start", "middle", "middle"],
    )

    # Flag Box bottom center-left + Notes bottom right above/beside title block
    s.draw_flag_box(400, 760, 700, flags)
    s.draw_notes(400, 1000, 700, "NOTE:", [
        "1. ALL DIMENSIONS ARE IN MM.",
        "2. THIS DRAWING IS REPRODUCED FROM DRG. NO. RE/HT/44 DATED: 10.10.75 WITH REVISIONS.",
        "3. ALL M.S. FITTINGS SHALL BE PAINTED / GALVANISED AS PER STANDARD."
    ], font_size=9.5)

    s.draw_title_block(w=430, h=175)
    s.save("SVG/032_RE-HT-44.svg")

    save_json(32, {
        "page": 32,
        "index_sl": "32",
        "drg_no": "RE/HT/44",
        "title": "GENERAL ARRANGEMENT OF SALWOOD SUPPORT AT TANGENT LOCATIONS FOR 33 KV OVER HEAD LINES",
        "index_title": "Single Salwood Pole Support for 33 Kv O.H. Line at Tangent Location",
        "scale": "N.T.S. (Top Adapter 1:10)",
        "units": "mm",
        "date": "8.8.90",
        "reproduced_from": "RE/HT/44 DATED: 10.10.75 WITH REVISIONS",
        "source_jpg": "JPEG/Microsoft Word - drawing._039.jpg",
        "svg_file": "SVG/032_RE-HT-44.svg",
        "bom_type": "Explicit",
        "bom_items": [
            {"mark_no": "1", "item_name": "Wooden Cross Arm (Treated)", "specification": "100 x 100 x 1675 mm treated Salwood cross-arm", "material": "Treated Salwood", "qty": "1", "unit": "No.", "ref_drg": "RE/HT/45", "bom_source": "Explicit Table D"},
            {"mark_no": "2", "item_name": "Wooden Cross Bracket / Bracing (Treated)", "specification": "50 x 50 mm treated Salwood V-bracing", "material": "Treated Salwood", "qty": "2", "unit": "Nos.", "ref_drg": "RE/HT/45", "bom_source": "Explicit Table D"},
            {"mark_no": "3", "item_name": "Angle Iron Top Adapter", "specification": "75 x 75 x 6 mm M.S. angle with welded 100 x 50 mm channel & 26 mm dia pin hole", "material": "Mild Steel", "qty": "1", "unit": "No.", "ref_drg": "RE/HT/44", "bom_source": "Explicit Table D"},
            {"mark_no": "4", "item_name": "F.I. / M.S. Straps", "specification": "40 x 6 mm M.S. flat straps (205 mm & 155 mm)", "material": "Mild Steel", "qty": "4 (2x2)", "unit": "Nos.", "ref_drg": "RE/HT/45", "bom_source": "Explicit Table D"},
            {"mark_no": "5", "item_name": "Barbed Wire", "specification": "Type-B IS 278/1978 Size 6 (1225 mm coil length @ 75 mm pitch)", "material": "Galvanised Steel", "qty": "As reqd. (qty blank)", "unit": "m", "ref_drg": "RE/HT/44", "bom_source": "Explicit Table D"},
            {"mark_no": "6", "item_name": "Kicking Block (Treated)", "specification": "125 mm dia x 1220 mm long treated wood kicking block (wherever necessary)", "material": "Treated Wood", "qty": "1", "unit": "No.", "ref_drg": "RE/HT/44", "bom_source": "Explicit Table D"},
            {"mark_no": "7", "item_name": "Hexagonal Bolt & Nut with Standard Washers", "specification": "20 mm dia x 250 mm long", "material": "Mild Steel / Galvd", "qty": "1", "unit": "No.", "ref_drg": "RE/HT/44", "bom_source": "Explicit Table D"},
            {"mark_no": "8", "item_name": "Hexagonal Bolt & Nut with Standard Washers", "specification": "16 mm dia x 200 mm long", "material": "Mild Steel / Galvd", "qty": "1", "unit": "No.", "ref_drg": "RE/HT/44", "bom_source": "Explicit Table D"},
            {"mark_no": "9", "item_name": "Hexagonal Bolts & Nuts with Standard Washers", "specification": "12 mm dia x 75 mm long", "material": "Mild Steel / Galvd", "qty": "8", "unit": "Nos.", "ref_drg": "RE/HT/44", "bom_source": "Explicit Table D"},
            {"mark_no": "10", "item_name": "Hexagonal Bolts & Nuts with Standard Washers", "specification": "12 mm dia x 150 mm long", "material": "Mild Steel / Galvd", "qty": "2", "unit": "Nos.", "ref_drg": "RE/HT/44", "bom_source": "Explicit Table D"},
            {"mark_no": "11", "item_name": "Hexagonal Bolt & Nut with Standard Washers", "specification": "20 mm dia x 380 mm long (kicking block bolt)", "material": "Mild Steel / Galvd", "qty": "1", "unit": "No.", "ref_drg": "RE/HT/44", "bom_source": "Explicit Table D"}
        ],
        "inconsistencies": flags,
        "notes": [
            "1. All dimensions are in mm.",
            "2. Reproduced from Drg. No. RE/HT/44 dated 10.10.75 with revisions."
        ]
    })


def gen_page_033():
    # RE/HT/45 - Details of Fittings for Single Salwood Pole 33 kV - Landscape
    flags = [
        {
            "id": "INC-033-1",
            "category": "Scale Error",
            "severity": "High",
            "summary": "Printed scales '1 CM TO A METRE' (1:100, Fig. 2) and '2 CM TO A METRE' (1:50, Figs. 3 & 4) are off by 10x; actual intended scales are 10 CM TO A METRE (1:10) and 20 CM TO A METRE (1:5).",
            "printed": "SCALE: 1 CM TO A METRE (Fig. 2); 2 CM TO A METRE (Figs. 3 & 4)",
            "corrected": "10 CM TO A METRE (1:10) and 20 CM TO A METRE (1:5)",
            "action_in_svg": "Annotated corrected 1:10 / 1:5 scale alongside printed scale labels."
        },
        {
            "id": "INC-033-2",
            "category": "Cross-Sheet Geometry",
            "severity": "Medium",
            "summary": "Fig. 2 places 14 phi brace holes 150 mm from cross-arm ends (687.5 mm from pole CL), conflicting with RE/HT/44 (75+150=225 mm from ends, 612.5 mm from CL); kicking-block hole 600 mm from butt conflicts with 500 mm on RE/HT/44.",
            "printed": "150 mm from arm end (Fig. 2); 600 mm from butt (Fig. 1)",
            "corrected": "Flagged 150 mm end offset and 600 mm butt offset vs RE/HT/44 (225 mm / 500 mm).",
            "action_in_svg": "Highlighted 150 mm and 600 mm dimensions in amber."
        },
        {
            "id": "INC-033-3",
            "category": "Geometry / Triangle",
            "severity": "Medium",
            "summary": "For 460 mm drop and 612.5 mm (RE/HT/44) or 687.5 mm (RE/HT/45) run, c/c brace length is 766 mm (~715 mm from pole face) or 827 mm; Fig. 3 shows 611/676 mm (65 mm strap extension shown on top bevel end, matching 155 mm bottom strap rather than 205 mm top strap with 115 mm gap).",
            "printed": "611 / 676 mm brace with 65 mm extension on bevel end",
            "corrected": "Modeled Fig. 3 geometry with 611/676 mm & 65 mm extension and flagged triangle/strap mismatch.",
            "action_in_svg": "Highlighted 611 / 676 / 65 dimensions and noted strap pairing."
        },
        {
            "id": "INC-033-4",
            "category": "Typographical Error",
            "severity": "Low",
            "summary": "Fig. 2 title misspelled 'CROOS ARM' instead of 'CROSS ARM'.",
            "printed": "DETAILS OF WOODEN CROOS ARM",
            "corrected": "DETAILS OF WOODEN CROSS ARM",
            "action_in_svg": "Corrected spelling in Fig. 2 title."
        }
    ]
    s = CadSheet(
        page_no=33,
        drg_no="RE/HT/45",
        title="DETAILS OF SAL WOOD SUPPORT, X-ARM, BRACINGS AND M.S. STRAPS FOR 33 KV OVER HEAD LINES",
        scale="1:10 / 1:5 (N.T.S.)",
        date="1.8.90",
        units="ALL DIMENSIONS ARE IN MM.",
        orientation="landscape",
        dept="R.E. (HQ)",
        reproduced_from="THIS DRAWING REPRODUCED FROM DRG. NO. RE/HT/45 DATED: 10.10.75 WITH REVISIONS.",
        approved_by="DE (TECH)",
    )

    # --- FIG NO. 1: DETAILS OF WOOD POLE (Horizontal across top) ---
    py = 135
    px1, px2 = 115, 1380
    brk1, brk2 = 590, 890
    d_top = 127 * 0.24   # ~30.5 px
    d_mid = 160 * 0.24   # ~38.4 px
    d_bot = 203 * 0.24   # ~48.7 px
    sc_p = 0.72          # 280 -> 201? No, use 0.26 for left end details: 280->73, 460->120
    sc_l = 0.28

    # Top chamfered tip (30 deg)
    roof_dx = (d_top / 2) / math.tan(math.radians(60)) * 1.4
    s.poly([
        (px1, py),
        (px1 + roof_dx, py - d_top / 2),
        (brk1, py - d_mid / 2),
        (brk1, py + d_mid / 2),
        (px1 + roof_dx, py + d_top / 2),
    ], cls="outline", fill="#ffffff")
    # Right butt section
    s.poly([
        (brk2, py - d_mid * 0.56),
        (px2, py - d_bot / 2),
        (px2, py + d_bot / 2),
        (brk2, py + d_mid * 0.56),
    ], cls="outline", fill="#ffffff")
    # Break symbol between brk1 and brk2
    s.line(brk1, py - d_mid / 2, brk1, py + d_mid / 2, cls="outline")
    s.line(brk2, py - d_mid * 0.56, brk2, py + d_mid * 0.56, cls="outline")
    s.line(brk1 + 8, py, brk2 - 8, py, cls="center")
    s.line(px1 - 12, py, brk1 + 6, py, cls="center")
    s.line(brk2 - 6, py, px2 + 12, py, cls="center")

    # Holes on pole
    x_h22 = px1 + 280 * sc_l
    x_h18 = x_h22 + 460 * sc_l
    x_hkick = px2 - 600 * sc_l
    s.circle(x_h22, py, 3.8, cls="outline", fill="#ffffff")
    s.circle(x_h18, py, 3.2, cls="outline", fill="#ffffff")
    s.line(x_h22, py - 24, x_h22, py + 24, cls="center")
    s.line(x_h18, py - 24, x_h18, py + 24, cls="center")
    # Kicking block hole & end-on kicking block circle
    s.rect(x_hkick - 3, py - d_bot * 0.45, 6, d_bot * 0.9, cls="hidden")
    s.circle(x_hkick, py - d_bot / 2 - 16, 15, cls="outline", fill="#f8fafc")
    s.line(x_hkick, py - d_bot / 2 - 34, x_hkick, py + d_bot / 2 + 16, cls="center")

    # Pole Plan/Side view below left end showing 100 x 20 gain/notch
    py2 = py + 76
    s.rect(px1 + roof_dx, py2 - d_top / 2, brk1 - px1 - roof_dx, d_top, cls="outline", fill="#ffffff")
    s.path(f"M {px1 + roof_dx:.1f},{py2 - d_top/2:.1f} A 10,{d_top/2:.1f} 0 0 0 {px1 + roof_dx:.1f},{py2 + d_top/2:.1f}", cls="outline")
    notch_w = 100 * sc_l
    notch_d = 20 * 0.35
    s.rect(x_h22 - notch_w / 2, py2 - d_top / 2, notch_w, notch_d, cls="outline", fill="#f1f5f9")
    s.rect(x_h22 - 3.5, py2 - d_top / 2 + notch_d, 7, d_top - notch_d, cls="hidden")
    s.rect(x_h18 - 3.0, py2 - d_top / 2, 6, d_top, cls="hidden")
    s.line(px1 - 10, py2, brk1 + 8, py2, cls="center")

    # Pole Dimensions
    s.dim_h(px1, px2, py - d_bot / 2, "8000", side="top", offset=48, ext_y1=py, ext_y2=py - d_bot / 2)
    s.dim_h(px1, x_h22, py - d_top / 2, "280", side="top", offset=22, ext_y1=py, ext_y2=py)
    s.dim_h(x_h22, x_h18, py - d_top / 2, "460", side="top", offset=22, ext_y1=py, ext_y2=py)
    s.dim_h(x_hkick, px2, py - d_bot / 2, "600*", side="top", offset=22, flag=True)
    s.dim_v(px2, py - d_bot / 2, py + d_bot / 2, "203", side="right", offset=22)
    s.dim_v(px1, py2 - d_top / 2, py2 + d_top / 2, "127", side="left", offset=22)
    s.dim_h(x_h22 - notch_w / 2, x_h22 + notch_w / 2, py2 - d_top / 2, "100", side="top", offset=12)
    s.dim_v(x_h22 - notch_w / 2, py2 - d_top / 2, py2 - d_top / 2 + notch_d, "20", side="left", offset=12, rotate_text=False)
    s.text(px1 + 8, py - 10, "30°", size=9.5, weight="600")
    s.leader(x_h22 + 3, py + 3, x_h22 + 24, py + 32, "22 φ HOLE", size=9.2)
    s.leader(x_h18 + 3, py + 3, x_h18 + 24, py + 32, "18 φ HOLE", size=9.2)
    s.leader(x_hkick + 3, py + d_bot / 2 - 4, x_hkick + 28, py + d_bot / 2 + 24, "22 φ HOLE (KICKING BLOCK)", size=9.2)
    s.view_title(740, py + 58, "FIG. NO. 1 : DETAILS OF WOOD POLE")

    # --- FIG NO. 2: DETAILS OF WOODEN CROSS ARM (1675 x 100 x 100) ---
    ay = 340
    ax1 = 115
    sc_a = 0.42  # 1675 * 0.42 = 703.5 px
    arm_l = 1675 * sc_a
    arm_h = 100 * 0.30
    s.rect(ax1, ay - arm_h / 2, arm_l, arm_h, cls="outline", fill="#f8fafc")
    s.line(ax1 - 12, ay, ax1 + arm_l + 12, ay, cls="center")
    x_pin_l = ax1 + 75 * sc_a
    x_pin_r = ax1 + arm_l - 75 * sc_a
    x_arm_c = ax1 + arm_l / 2
    x_br_l = ax1 + 150 * sc_a
    x_br_r = ax1 + arm_l - 150 * sc_a

    # 26 phi vertical holes (hidden dashed)
    for xp in (x_pin_l, x_pin_r):
        s.rect(xp - 4.5, ay - arm_h / 2, 9, arm_h, cls="hidden")
        s.line(xp, ay - arm_h / 2 - 8, xp, ay + arm_h / 2 + 8, cls="center")
    # 14 phi brace holes & 22 phi center hole
    s.circle(x_br_l, ay, 3.0, cls="outline", fill="#ffffff")
    s.circle(x_br_r, ay, 3.0, cls="outline", fill="#ffffff")
    s.circle(x_arm_c, ay, 4.4, cls="outline", fill="#ffffff")
    for xh in (x_br_l, x_arm_c, x_br_r):
        s.line(xh, ay - arm_h / 2 - 8, xh, ay + arm_h / 2 + 8, cls="center")

    # End cross-section of cross arm (100x100)
    cs_x = ax1 + arm_l + 55
    s.rect(cs_x, ay - arm_h / 2, arm_h, arm_h, cls="outline", fill="url(#hatch-wood)")
    s.dim_h(cs_x, cs_x + arm_h, ay - arm_h / 2, "100", side="top", offset=12)
    s.dim_v(cs_x + arm_h, ay - arm_h / 2, ay + arm_h / 2, "100", side="right", offset=14)

    s.dim_h(ax1, ax1 + arm_l, ay - arm_h / 2, "1675", side="top", offset=40)
    s.dim_h(x_pin_l, x_pin_r, ay - arm_h / 2, "1525", side="top", offset=20)
    s.dim_h(ax1, x_pin_l, ay - arm_h / 2, "75", side="top", offset=20)
    s.dim_h(x_pin_r, ax1 + arm_l, ay - arm_h / 2, "75", side="top", offset=20)
    s.dim_h(ax1, x_br_l, ay + arm_h / 2, "150*", side="bottom", offset=18, flag=True)
    s.dim_h(x_br_r, ax1 + arm_l, ay + arm_h / 2, "150*", side="bottom", offset=18, flag=True)
    s.leader(x_br_l + 3, ay - 3, x_br_l + 24, ay - 24, "14 φ", size=8.8)
    s.leader(x_arm_c + 4, ay - 4, x_arm_c + 24, ay - 24, "22 φ", size=8.8)
    s.leader(x_br_r - 3, ay - 3, x_br_r - 24, ay - 24, "14 φ", align="end", size=8.8)
    s.leader(x_pin_r + 4, ay - arm_h / 2 + 4, x_pin_r + 30, ay - 26, "26 φ HOLE", size=8.8)
    s.view_title(ax1 + arm_l / 2, ay + 54, "FIG. NO. 2 : DETAILS OF WOODEN CROSS ARM", "10 CM TO A METRE (1:10)*")

    # --- FIG NO. 3: DETAILS OF WOODEN CROSS BRACING (50 x 50) ---
    by = 530
    bx1 = 150
    sc_b = 0.80  # 676 * 0.80 = 540.8 px
    b_l611 = 611 * sc_b
    b_l676 = 676 * sc_b
    b_h = 50 * 0.45
    x_b18 = bx1 + 25 * sc_b
    x_b14_1 = x_b18 + 50 * sc_b
    x_b14_2 = x_b18 + b_l611
    x_b14_1b = x_b14_2 - 50 * sc_b
    x_b14_ext = x_b18 + b_l676

    # Wood brace (left end square, right end bevelled)
    s.poly([
        (bx1, by - b_h / 2),
        (x_b14_2 + 12, by - b_h / 2),
        (x_b14_2 + 32, by + b_h / 2),
        (bx1, by + b_h / 2),
    ], cls="outline", fill="#f8fafc")
    # Dashed strap extension at right
    s.rect(x_b14_1b - 12, by - b_h / 2 + 2, x_b14_ext + 18 - (x_b14_1b - 12), b_h - 4, cls="hidden")
    s.line(bx1 - 12, by, x_b14_ext + 26, by, cls="center")

    s.circle(x_b18, by, 3.8, cls="outline", fill="#ffffff")
    s.circle(x_b14_1, by, 3.0, cls="outline", fill="#ffffff")
    s.circle(x_b14_1b, by, 3.0, cls="outline", fill="#ffffff")
    s.circle(x_b14_2, by, 3.0, cls="outline", fill="#ffffff")
    s.circle(x_b14_ext, by, 3.0, cls="outline", fill="#ffffff")

    # End section (50x50)
    bcs_x = x_b14_ext + 55
    s.rect(bcs_x, by - b_h / 2, b_h, b_h, cls="outline", fill="url(#hatch-wood)")
    s.dim_h(bcs_x, bcs_x + b_h, by - b_h / 2, "50", side="top", offset=12)
    s.dim_v(bcs_x + b_h, by - b_h / 2, by + b_h / 2, "50", side="right", offset=14)

    s.dim_h(bx1, x_b18, by - b_h / 2, "25", side="top", offset=18)
    s.dim_h(x_b18, x_b14_1, by - b_h / 2, "50", side="top", offset=18)
    s.dim_h(x_b14_1b, x_b14_2, by - b_h / 2, "50", side="top", offset=18)
    s.dim_h(x_b18, x_b14_2, by - b_h / 2, "611*", side="top", offset=38, flag=True)
    s.dim_h(x_b18, x_b14_ext, by + b_h / 2, "676*", side="bottom", offset=22, flag=True)
    s.dim_h(x_b14_2, x_b14_ext, by + b_h / 2, "65*", side="bottom", offset=40, flag=True)
    s.leader(x_b18 - 3, by + 3, x_b18 - 22, by + 26, "18 φ", align="end", size=8.8)
    s.leader(x_b14_1 + 3, by + 3, x_b14_1 + 22, by + 26, "14 φ", size=8.8)
    s.leader(x_b14_2 + 3, by - 3, x_b14_2 + 22, by - 26, "14 φ", size=8.8)
    s.view_title(bx1 + b_l676 / 2, by + 76, "FIG. NO. 3 : DETAILS OF WOODEN CROSS BRACING", "20 CM TO A METRE (1:5)*")

    # --- FIG NO. 4: DETAILS OF 40 x 6 M.S. STRAP TO BE FIXED WITH X-BRACING ---
    sy = 740
    sc_s = 1.25  # 205 * 1.25 = 256.25 px
    sh = 40 * 0.72
    # Strap A: 205 mm (20 + 115 + 50 + 20)
    sx1 = 150
    sw1 = 205 * sc_s
    s.rect(sx1, sy - sh / 2, sw1, sh, cls="outline", fill="#f1f5f9")
    s.line(sx1 - 12, sy, sx1 + sw1 + 12, sy, cls="center")
    s1_h1 = sx1 + 20 * sc_s
    s1_h2 = sx1 + (20 + 115) * sc_s
    s1_h3 = sx1 + (20 + 115 + 50) * sc_s
    for hx in (s1_h1, s1_h2, s1_h3):
        s.circle(hx, sy, 3.4, cls="outline", fill="#ffffff")
    s.dim_h(sx1, sx1 + sw1, sy - sh / 2, "205", side="top", offset=34)
    s.dim_h(sx1, s1_h1, sy - sh / 2, "20", side="top", offset=16)
    s.dim_h(s1_h2, s1_h3, sy - sh / 2, "50", side="top", offset=16)
    s.dim_h(s1_h3, sx1 + sw1, sy - sh / 2, "20", side="top", offset=16)
    s.leader(s1_h1 + 3, sy + 3, s1_h1 + 20, sy + 26, "14 φ", size=8.8)
    s.leader(s1_h3 + 3, sy + 3, s1_h3 + 20, sy + 26, "14 φ", size=8.8)

    # Strap B: 155 mm (20 + 65 + 50 + 20)
    sx2 = sx1 + sw1 + 95
    sw2 = 155 * sc_s
    s.rect(sx2, sy - sh / 2, sw2, sh, cls="outline", fill="#f1f5f9")
    s.line(sx2 - 12, sy, sx2 + sw2 + 12, sy, cls="center")
    s2_h1 = sx2 + 20 * sc_s
    s2_h2 = sx2 + (20 + 65) * sc_s
    s2_h3 = sx2 + (20 + 65 + 50) * sc_s
    s.circle(s2_h1, sy, 4.4, cls="outline", fill="#ffffff")
    s.circle(s2_h2, sy, 3.4, cls="outline", fill="#ffffff")
    s.circle(s2_h3, sy, 3.4, cls="outline", fill="#ffffff")
    s.dim_h(sx2, sx2 + sw2, sy - sh / 2, "155", side="top", offset=34)
    s.dim_h(sx2, s2_h1, sy - sh / 2, "20", side="top", offset=16)
    s.dim_h(s2_h2, s2_h3, sy - sh / 2, "50", side="top", offset=16)
    s.dim_h(s2_h3, sx2 + sw2, sy - sh / 2, "20", side="top", offset=16)
    s.leader(s2_h1 + 4, sy + 4, s2_h1 + 20, sy + 26, "18 φ", size=8.8)
    s.leader(s2_h2 + 3, sy + 3, s2_h2 + 22, sy + 26, "14 φ", size=8.8)

    s.view_title(410, sy + 64, "FIG. NO. 4 : DETAILS OF 40 x 6 M.S. STRAP FOR X-BRACING", "20 CM TO A METRE (1:5)*")

    # Right side: Notes & Flag Box above Title Block
    s.draw_notes(960, 310, 560, "NOTES:", [
        "1. ALL DIMENSIONS ARE IN MM.",
        "2. THIS DRAWING REPRODUCED FROM DRG. NO. RE/HT/45 DATED: 10.10.75 WITH REVISIONS.",
        "3. FOR GENERAL ARRANGEMENT OF POLE & CROSS-ARM REFER TO DRG. NO. RE/HT/44 & RE/HT/46.",
        "4. PRINTED SCALES '1 CM' & '2 CM TO A METRE' CORRESPOND TO 1:10 (10 CM/M) & 1:5 (20 CM/M)."
    ], font_size=9.8)
    s.draw_flag_box(960, 480, 570, flags)

    s.draw_title_block(w=430, h=175)
    s.save("SVG/033_RE-HT-45.svg")

    save_json(33, {
        "page": 33,
        "index_sl": "33",
        "drg_no": "RE/HT/45",
        "title": "DETAILS OF SAL WOOD SUPPORT, X-ARM, BRACINGS AND M.S. STRAPS FOR 33 KV OVER HEAD LINES",
        "index_title": "Details of Fittings for Single Salwood Pole 33 Kv",
        "scale": "1:10 / 1:5 (Printed 1 cm / 2 cm to a metre)",
        "units": "mm",
        "date": "1.8.90",
        "reproduced_from": "RE/HT/45 DATED: 10.10.75 WITH REVISIONS",
        "source_jpg": "JPEG/Microsoft Word - drawing._040.jpg",
        "svg_file": "SVG/033_RE-HT-45.svg",
        "bom_type": "Derived",
        "bom_items": [
            {"mark_no": "Fig.1", "item_name": "Treated Salwood Pole", "specification": "8000 mm long, 127 mm top dia, 203 mm bottom dia, 30 deg top roof chamfer, 100x20 mm cross-arm gain at 280 mm, 22 phi & 18 phi holes at 460 mm spacing, 22 phi kicking-block hole at 600 mm from butt", "material": "Treated Salwood (Shorea robusta)", "qty": "1", "unit": "No.", "ref_drg": "RE/HT/45", "bom_source": "Derived from Drawing"},
            {"mark_no": "Fig.2", "item_name": "Wooden Cross Arm", "specification": "100 x 100 x 1675 mm treated wood; two 26 phi pin holes at 1525 mm c/c (75 mm from ends), 22 phi center pole hole, two 14 phi brace holes at 150 mm from ends (flagged vs 225 mm on RE/HT/44)", "material": "Treated Salwood", "qty": "1", "unit": "No.", "ref_drg": "RE/HT/45", "bom_source": "Derived from Drawing"},
            {"mark_no": "Fig.3", "item_name": "Wooden Cross Bracing", "specification": "50 x 50 mm treated wood, 611/676 mm c/c with bevelled upper end, 18 phi & 14 phi holes", "material": "Treated Salwood", "qty": "2", "unit": "Nos.", "ref_drg": "RE/HT/45", "bom_source": "Derived from Drawing"},
            {"mark_no": "Fig.4A", "item_name": "M.S. Strap (Upper, 205 mm)", "specification": "40 x 6 mm M.S. flat x 205 mm long with three 14 phi holes (20+115+50+20 mm)", "material": "Mild Steel", "qty": "2", "unit": "Nos.", "ref_drg": "RE/HT/45", "bom_source": "Derived from Drawing"},
            {"mark_no": "Fig.4B", "item_name": "M.S. Strap (Lower, 155 mm)", "specification": "40 x 6 mm M.S. flat x 155 mm long with one 18 phi + two 14 phi holes (20+65+50+20 mm)", "material": "Mild Steel", "qty": "2", "unit": "Nos.", "ref_drg": "RE/HT/45", "bom_source": "Derived from Drawing"}
        ],
        "inconsistencies": flags,
        "notes": [
            "1. All dimensions are in mm.",
            "2. Reproduced from Drg. No. RE/HT/45 dated 10.10.75 with revisions."
        ]
    })


def gen_page_034():
    # RE/HT/46 - Single Salwood Pole Support at Intermediate Corner Location (33 kV) - Landscape
    flags = [
        {
            "id": "INC-034-1",
            "category": "Internal Contradiction",
            "severity": "High",
            "summary": "Text B(ii) specifies Anchor Plate '225 mm x 225 mm (9\"x9\") x 6 mm', contradicting the drawing callout 'STAY PLATE SIZE: 230 x 230 x 6' (and RE/LF/3 Page 1: 230 x 230 x 6 mm).",
            "printed": "Text B(ii): 225x225x6 mm; Drawing callout: 230x230x6 mm",
            "corrected": "Retained 230 x 230 x 6 mm per RE/LF/3 & drawing callout; flagged 225 vs 230 mm discrepancy.",
            "action_in_svg": "Highlighted conflicting 225 vs 230 mm stay plate dimensions in amber."
        },
        {
            "id": "INC-034-2",
            "category": "Cross-Sheet Geometry",
            "severity": "Low",
            "summary": "Stay bow height is dimensioned as 450 mm on RE/HT/46 vs 400 mm in RE/LF/3 (Page 1); kicking block is 600 mm from butt vs 500 mm on RE/HT/44.",
            "printed": "Stay bow: 450 mm; Kicking block: 600 mm",
            "corrected": "Modeled 450 mm & 600 mm per RE/HT/46 and flagged cross-sheet differences vs RE/LF/3 & RE/HT/44.",
            "action_in_svg": "Flagged 450 mm bow dimension and 600 mm kicking block offset."
        },
        {
            "id": "INC-034-3",
            "category": "Annotation / Typo",
            "severity": "Low",
            "summary": "Section A(i) prints '7/400 mm' missing decimal point (7/4.00 mm per Table G); typos 'ANCHER PLATE' (Anchor Plate) and 'NOM AL AREA' (Nominal Area).",
            "printed": "7/400 mm, ANCHER PLATE, NOM AL AREA",
            "corrected": "7/4.00 mm, ANCHOR PLATE, NOMINAL AREA",
            "action_in_svg": "Standardized text in specification blocks."
        }
    ]
    s = CadSheet(
        page_no=34,
        drg_no="RE/HT/46",
        title="GENERAL ARRANGEMENT OF SAL WOOD SUPPORT AT INTERMEDIATE CORNER LOCATION FOR 33 KV OVER HEAD LINE",
        scale="N.T.S.",
        date="10.8.90",
        units="ALL DIMENSIONS ARE IN MM. NOT TO SCALE.",
        orientation="landscape",
        dept="R.E. (HQ)",
        reproduced_from="THIS DRAWING REPRODUCED DRAWING NO: RE/HT/46 DATED 10.10.75 WITH REVISIONS.",
        approved_by="DE (TECH)",
    )

    # 1. Left: Pole + Earthing + 45 deg Stay Assembly
    cx = 200
    info = draw_single_salwood_pole(s, cx=cx, y_pole_top=140, y_gl=680, kicking_h_mm=600, sc_x=0.132, sc_v=0.125, show_callouts=False, kicking_flag=True)
    y_gl = info["y_gl"]
    y_xarm = info["y_xarm_c"]

    # Earthing wire & G.I. Earthing Pipe (600 below GL, 2000 horizontal, pipe top 1000 below GL)
    y_earth_h = y_gl + 46
    x_pipe = cx + 220
    y_pipe_top = y_gl + 78
    s.path(f"M {cx + 6:.1f},{y_gl - 60:.1f} L {cx + 6:.1f},{y_earth_h:.1f} L {x_pipe:.1f},{y_earth_h:.1f} L {x_pipe:.1f},{y_pipe_top:.1f}", cls="outline-bold")
    s.rect(x_pipe - 4, y_pipe_top, 8, 92, cls="outline", fill="#cbd5e1")
    s.dim_v(cx + 95, y_gl, y_earth_h, "600", side="right", offset=12)
    s.dim_v(x_pipe, y_gl, y_pipe_top, "1000", side="left", offset=18, ext_x1=x_pipe - 50, ext_x2=x_pipe)
    s.dim_h(cx, x_pipe, y_earth_h, "2000", side="bottom", offset=18)
    s.leader(cx + 6, y_gl - 35, cx + 45, y_gl - 38, "5 MM G.I. EARTH WIRE", size=8.8)
    s.leader(x_pipe - 4, y_pipe_top + 48, x_pipe - 48, y_pipe_top + 52, ["G.I. EARTHING PIPE", "REF DRG NO - RE/LF/31"], align="end", size=8.6)
    s.leader(cx + info["pit_w"] / 2, y_gl + 68, cx + 68, y_gl + 120, ["AGGREGATE TO BE MIXED", "WITH EARTH & RAMMED", "(B.B : EARTH :: 60:40)"], size=8.4)
    s.leader(cx + info["pit_w"] / 2, info["y_pole_bot"] + 8, cx + 70, info["y_slab_bot"] + 14, ["CEMENT CONC. SLAB 1:3:6", "OR MAY BE CAST IN PIT"], size=8.4)

    # Stay wire & stay rod at 45 deg from y_xarm + 16
    y_stay_top = y_xarm + 16
    dx_gl = (y_gl - y_stay_top)
    x_stay_gl = cx + dx_gl
    # Ground line extension under stay
    s.draw_ground_line(x_stay_gl - 75, x_stay_gl + 60, y_gl, label=True)
    # 45 deg stay rod & plate underground
    rod_len_px = 140
    ang = math.radians(45)
    x_plate = x_stay_gl + rod_len_px * math.cos(ang)
    y_plate = y_gl + rod_len_px * math.sin(ang)
    # Guy wire from pole to bow
    x_bow_top = x_stay_gl - 28 * math.cos(ang)
    y_bow_top = y_gl - 28 * math.sin(ang)
    s.line(cx + 6, y_stay_top, x_bow_top, y_bow_top, cls="outline-bold")
    s.circle(x_bow_top, y_bow_top, 9, cls="hidden")
    s.text(x_bow_top - 14, y_bow_top + 12, "X", size=9.5, weight="700")

    # Bow + Rod + Concrete Block + Stay Plate
    x_bow_bot = x_stay_gl + 16 * math.cos(ang)
    y_bow_bot = y_gl + 16 * math.sin(ang)
    s.line(x_bow_top, y_bow_top, x_bow_bot, y_bow_bot, cls="outline")
    s.line(x_bow_bot, y_bow_bot, x_plate, y_plate, cls="outline-bold")

    # Anchor plate (perpendicular to 45 deg rod)
    nx, ny = -math.sin(ang), math.cos(ang)
    pw_px = 36
    pt_px = 9
    plate_pts = [
        (x_plate - nx * pw_px, y_plate - ny * pw_px),
        (x_plate + nx * pw_px, y_plate + ny * pw_px),
        (x_plate + nx * pw_px + math.cos(ang) * pt_px, y_plate + ny * pw_px + math.sin(ang) * pt_px),
        (x_plate - nx * pw_px + math.cos(ang) * pt_px, y_plate - ny * pw_px + math.sin(ang) * pt_px),
    ]
    s.poly(plate_pts, cls="outline", fill="url(#hatch-concrete)")
    # Angle arcs
    s.text(cx + 22, y_stay_top + 52, "45°", size=9.5, weight="700")
    s.text(x_stay_gl + 18, y_gl - 6, "45°", size=9.5, weight="700")
    # Slanted dimensions along stay (1830 rod, 450* bow)
    s.text((x_bow_top + x_bow_bot) / 2 + 24, (y_bow_top + y_bow_bot) / 2 - 14, "450*", size=9.5, weight="700", fill="#b45309")
    s.text((x_bow_bot + x_plate) / 2 - 28, (y_bow_bot + y_plate) / 2 + 24, "1830", size=9.5, weight="600")
    s.leader(x_plate + 4, y_plate + 6, x_plate + 28, y_plate + 18, ["STAY PLATE SIZE:", "230 x 230 x 6*"], flag=True, size=8.8)
    s.leader(x_plate - 20, y_plate + 22, x_plate - 65, y_plate + 52, "CONCRETE RATIO - 1:2:4", align="end", size=8.8)

    # 2. Detail on X (Stay Wire 7-strand binding around thimble)
    dx, dy = 490, 290
    s.view_title(dx + 80, dy + 115, "DETAILS ON 'X'")
    # Draw inclined thimble + wrapped 7-strand stay wire
    s.path(f"M {dx - 55},{dy - 70} L {dx + 65},{dy + 50}", cls="outline-bold")
    s.path(f"M {dx - 48},{dy - 77} L {dx + 72},{dy + 43}", cls="outline-bold")
    # Thimble loop at bottom right
    s.poly([(dx + 62, dy + 42), (dx + 96, dy + 72), (dx + 88, dy + 80), (dx + 58, dy + 52)], cls="outline", fill="#e2e8f0")
    s.circle(dx + 76, dy + 62, 6, cls="outline", fill="#ffffff")
    # 7 binding step ticks along strand
    steps = ["1ST", "2ND", "3RD", "4TH", "5TH", "6TH", "7TH"]
    for idx_s, stp in enumerate(steps):
        sx_t = dx + 45 - idx_s * 14
        sy_t = dy + 25 - idx_s * 14
        s.line(sx_t - 5, sy_t + 5, sx_t + 5, sy_t - 5, cls="thin")
        s.text(sx_t + 12, sy_t - 10, f"{stp} STEP", size=7.8, rotate=-45)
    s.leader(dx - 40, dy - 65, dx - 10, dy - 105, "7 - STRAND WIRE", size=9.0)
    s.leader(dx + 60, dy + 60, dx + 15, dy + 82, "THIMBLE", align="end", size=9.0)

    # 3. Right Column: Specs A-D & Tables E, F, G
    rx = 770
    y_spec = s.draw_notes(rx, 62, 755, "PERMISSIBLE LINE DEVIATIONS & DETAILS OF STAYS, ETC.", [
        "A. STAY WIRE SIZE AND SPECIFICATIONS (AS PER IS 2141-1979):",
        "   i) FOR 100 & 80 SQ.MM ACSR: SIZE 7/4.00 MM GALV. STEEL STAY, GRADE 2, 70 KGF/MM².",
        "   ii) FOR 50 SQ.MM ACSR: SIZE 7/3.15 MM GALV. STEEL STAY, GRADE 2, 70 KGF/MM².",
        "B. STAY SET SIZE AND SPECIFICATIONS (AS PER DRG. NO. RE/LF/3):",
        "   i) ROD LENGTH 1.83 M (6') & DIA 20 MM (3/4\"), MIN. BREAKING LOAD 7900 KG.",
        "   ii) ANCHOR PLATE: 225 x 225 MM (9\"x9\") x 6 MM* [FLAG: 230 x 230 x 6 ON DRAWING].",
        "   iii) ONE STAY SET PER STAY.",
        "C. INSULATOR PIN (IS 2486/PT-II-1963): L300N, MIN. FAILING LOAD 1080 KG (DRG RE/LF/33).",
        "D. MINIMUM PERMISSIBLE ANGLE BETWEEN STAY & SUPPORT : 45°."
    ], font_size=9.2)

    # Table E
    y_e = s.draw_table(
        rx, y_spec + 22,
        col_widths=[340, 130, 130, 130],
        headers=["CONDUCTOR SIZE (ACSR) NOMINAL AREA", "100 SQ.MM", "80 SQ.MM", "50 SQ.MM"],
        rows=[["MAXIMUM PERMISSIBLE DEVIATION", "5°", "10°", "20°"]],
        title="E. MAXIMUM PERMISSIBLE DEVIATIONS",
        font_size=9.0,
        header_size=8.6,
        pad_y=3,
    )

    # Table F (with merged 50 SQ.MM column)
    y_f = draw_merged_table(
        s, rx, y_e + 24,
        col_widths=[280, 115, 115, 110, 110],
        header_rows=[
            [("CONDUCTOR SIZE (ACSR)", 1, 1), ("100 SQ.MM", 1, 1), ("80 SQ.MM", 1, 1), ("50 SQ.MM", 2, 1)],
            [("PERMISSIBLE DEVIATION", 1, 1), ("UP TO 5°", 1, 1), ("UP TO 10°", 1, 1), ("UP TO 12°", 1, 1), ("12° TO 20°", 1, 1)],
        ],
        data_rows=[
            ["NO. OF STAYS REQUIRED", "1", "1", "1", "2"],
            ["NO. OF PINS REQUIRED", "1", "1", "1", "1"],
        ],
        title="F. NUMBER OF STAYS AND PINS REQUIRED",
        hdr_row_h=20,
        row_h=22,
        font_size=9.0,
        header_size=8.5,
        aligns=["start", "middle", "middle", "middle", "middle"],
    )

    # Table G
    y_g = s.draw_table(
        rx, y_f + 24,
        col_widths=[250, 240, 240],
        headers=["STAY SIZE", "7/4.00 MM (100 & 80 SQ.MM)", "7/3.15 MM (50 SQ.MM)"],
        rows=[["FOUNDATION SIZE (MM)", "450 x 1050 x 150", "300 x 1000 x 150"]],
        title="G. DETAILS OF STAY FOUNDATION",
        font_size=9.0,
        header_size=8.6,
        pad_y=3,
    )

    # Notes + Flag Box
    s.draw_notes(770, y_g + 24, 750, "NOTE:", [
        "1. FOR FURTHER DETAILS SEE DRG. NOS. RE/HT/44 & 45.",
        "2. FOR CORNER SUPPORT USE STOUTEST POLES i.e. POLES WITH HIGHER TOP & BOTTOM DIA.",
        "3. ALL DIMENSIONS ARE IN MM. NOT TO SCALE.",
        "4. THIS DRAWING REPRODUCED FROM DRAWING NO. RE/HT/46 DATED 10.10.75 WITH REVISIONS."
    ], font_size=9.0)
    s.draw_flag_box(420, 895, 690, flags)

    s.draw_title_block(w=430, h=175)
    s.save("SVG/034_RE-HT-46.svg")

    save_json(34, {
        "page": 34,
        "index_sl": "34",
        "drg_no": "RE/HT/46",
        "title": "GENERAL ARRANGEMENT OF SAL WOOD SUPPORT AT INTERMEDIATE CORNER LOCATION FOR 33 KV OVER HEAD LINE",
        "index_title": "Single Salwood Pole Support for 33 Kv O.H. Line at Intermediate Corner Location",
        "scale": "N.T.S.",
        "units": "mm",
        "date": "10.8.90",
        "reproduced_from": "RE/HT/46 DATED 10.10.75 WITH REVISIONS",
        "source_jpg": "JPEG/Microsoft Word - drawing._041.jpg",
        "svg_file": "SVG/034_RE-HT-46.svg",
        "bom_type": "Derived",
        "bom_items": [
            {"mark_no": "1", "item_name": "Treated Salwood Pole (Stoutest)", "specification": "8000 mm long treated Salwood pole with higher top & bottom dia for corner support, 1500 mm pit + 100 mm 1:3:6 C.C. slab", "material": "Treated Salwood", "qty": "1", "unit": "No.", "ref_drg": "RE/HT/44, 45", "bom_source": "Derived from Drawing"},
            {"mark_no": "2", "item_name": "Galvanised Stay Set (H.T.)", "specification": "20 mm dia x 1830 mm (1.83 m) stay rod, min. breaking load 7900 kg, 230x230x6 mm anchor plate (Text B states 225x225x6), 450 mm bow", "material": "Galvanised Mild Steel", "qty": "1 or 2 (per Table F)", "unit": "Set", "ref_drg": "RE/LF/3", "bom_source": "Derived from Drawing"},
            {"mark_no": "3", "item_name": "Galvanised Stay Wire", "specification": "7/4.00 mm (for 100 & 80 sq.mm ACSR) or 7/3.15 mm (for 50 sq.mm ACSR), Grade 2, 70 kgf/mm^2 (IS 2141-1979)", "material": "Galvanised Steel", "qty": "As reqd.", "unit": "m", "ref_drg": "RE/HT/46", "bom_source": "Derived from Drawing"},
            {"mark_no": "4", "item_name": "33 kV Insulator Pin (L300N)", "specification": "IS 2486 Pt-II, L300N, min. failing load 1080 kg", "material": "Forged Steel (Galvd)", "qty": "3", "unit": "Nos.", "ref_drg": "RE/LF/33", "bom_source": "Derived from Drawing"},
            {"mark_no": "5", "item_name": "G.I. Earthing Pipe & Earth Wire", "specification": "5 mm G.I. earth wire (2000 mm horizontal at 600 mm depth) + G.I. earthing pipe (top 1000 mm below GL)", "material": "Galvanised Iron", "qty": "1", "unit": "Set", "ref_drg": "RE/LF/31", "bom_source": "Derived from Drawing"},
            {"mark_no": "6", "item_name": "Stay Foundation Concrete Block", "specification": "1:2:4 C.C. block: 450x1050x150 mm (7/4.00 stay) or 300x1000x150 mm (7/3.15 stay)", "material": "Cement Concrete 1:2:4", "qty": "1 or 2", "unit": "Nos.", "ref_drg": "RE/HT/46", "bom_source": "Derived from Drawing"}
        ],
        "inconsistencies": flags,
        "notes": [
            "1. For further details see Drg. Nos. RE/HT/44 & 45.",
            "2. For corner support use stoutest poles.",
            "3. All dimensions are in mm. Not to scale.",
            "4. Reproduced from Drawing No. RE/HT/46 dated 10.10.75 with revisions."
        ]
    })


def draw_dp_structure(
    s: CadSheet,
    cx: float,
    y_plan: float,
    y_elev_top: float,
    is_terminal: bool = False,
) -> dict:
    """Draw D.P. Salwood Plan & Front Elevation shared by RE/HT/47 (Corner) and RE/HT/48 (Terminal)."""
    sc_x = 0.140   # 2890 mm -> 404.6 px; 1830 mm -> 256.2 px
    sc_v = 0.102   # 935+1220+1220+3050 = 6425 mm -> 655 px

    half_cc = 915 * sc_x
    x_pl = cx - half_cc
    x_pr = cx + half_cc
    xarm_half = (2890 / 2) * sc_x
    x_pin_l = cx - (915 + 455) * sc_x
    x_pin_r = cx + (915 + 455) * sc_x
    x_pin_c = cx

    # --- PLAN VIEW ---
    ch_gap = 180 * sc_x  # 25.2 px
    s.rect(cx - xarm_half, y_plan - ch_gap / 2 - 4, 2 * xarm_half, 4, cls="outline", fill="#e2e8f0")
    s.rect(cx - xarm_half, y_plan + ch_gap / 2, 2 * xarm_half, 4, cls="outline", fill="#e2e8f0")
    s.circle(x_pl, y_plan, 10, cls="outline", fill="#ffffff")
    s.circle(x_pr, y_plan, 10, cls="outline", fill="#ffffff")
    # 3 Tie pieces at pin locations + end caps
    for xp in (x_pin_l, x_pin_c, x_pin_r):
        s.rect(xp - 4, y_plan - ch_gap / 2 - 6, 8, ch_gap + 12, cls="outline", fill="#f8fafc")
    s.dim_h(x_pl - 12, x_pl + 12, y_plan - ch_gap / 2 - 8, "180", side="top", offset=10)
    s.line(cx - xarm_half - 16, y_plan, cx + xarm_half + 16, y_plan, cls="center")

    if is_terminal:
        for xp in (x_pin_l, x_pin_c, x_pin_r):
            s.draw_disc_insulator(xp, y_plan - 58, n_discs=3, w=12, pitch=11)
        for px in (x_pl, x_pr):
            s.line(px, y_plan + 10, px, y_plan + 46, cls="outline-bold")
        s.text(x_pl + 10, y_plan + 48, "STAYS (2 NOS.)", size=8.5, weight="600")
        s.text(x_pr + 10, y_plan + 48, "STAYS (2 NOS.)", size=8.5, weight="600")
    else:
        # Corner: inclined conductor paths & line/resultant stays
        for xp in (x_pin_l, x_pin_c, x_pin_r):
            s.line(xp, y_plan, xp - 36, y_plan - 36, cls="thin")
            s.line(xp, y_plan, xp + 36, y_plan + 36, cls="thin")
        s.line(x_pr, y_plan, x_pr + 42, y_plan - 42, cls="outline-bold")
        s.line(x_pr, y_plan, x_pr + 52, y_plan, cls="outline-bold")
        s.text(x_pr + 26, y_plan - 44, "LINE STAY", size=8.0, weight="600")
        s.text(x_pr + 54, y_plan + 4, "RES. STAY", size=8.0, weight="600")
        s.circle(x_pl, y_plan, 16, cls="hidden")
        s.text(x_pl - 22, y_plan + 18, "'Y'", size=9.0, weight="700")

    s.view_title(cx, y_plan + 66, "PLAN")

    # --- FRONT ELEVATION ---
    y_tip = y_elev_top
    y_xarm_c = y_tip + 230 * sc_v + 6
    y_horiz = y_xarm_c + 935 * sc_v
    y_bw_top = y_horiz + 1220 * sc_v
    y_x_bot = y_bw_top + 1220 * sc_v
    y_gl = y_x_bot + 3050 * sc_v * 0.45  # compressed GL span below danger board

    pw = 16
    # Two Salwood poles
    for px in (x_pl, x_pr):
        s.poly([
            (px, y_tip),
            (px + pw / 2, y_tip + 10),
            (px + pw / 2 + 2, y_gl + 16),
            (px - pw / 2 - 2, y_gl + 16),
            (px - pw / 2, y_tip + 10),
        ], cls="outline", fill="#ffffff")
        s.line(px, y_tip - 12, px, y_gl + 22, cls="center")

    # Mark 1: Twin M.S. Channel 100x50 x 2890
    s.rect(cx - xarm_half, y_xarm_c - 6, 2 * xarm_half, 12, cls="outline", fill="#e2e8f0")
    # Mark 5: Tie pieces (top & bottom at 3 pin positions)
    for xp in (x_pin_l, x_pin_c, x_pin_r):
        s.rect(xp - 8, y_xarm_c - 10, 16, 4, cls="outline", fill="#cbd5e1")
        s.rect(xp - 8, y_xarm_c + 6, 16, 4, cls="outline", fill="#cbd5e1")

    # Mark 2: Horizontal Angle 65x65x6 x 2180
    h_ang_w = 2180 * sc_x
    s.rect(cx - h_ang_w / 2, y_horiz - 4, h_ang_w, 8, cls="outline", fill="#e2e8f0")

    # Mark 3: X-Bracing 65x65x6 x 3200 (1830 x 2440 -> 3050 diag)
    s.line(x_pl, y_horiz, x_pr, y_x_bot, cls="outline-bold")
    s.line(x_pr, y_horiz, x_pl, y_x_bot, cls="outline-bold")
    s.circle(cx, (y_horiz + y_x_bot) / 2, 3.2, cls="outline", fill="#ffffff")
    # Danger board horizontal bar & sign at y_x_bot
    s.rect(x_pl - 14, y_x_bot - 3, 2 * half_cc + 28, 6, cls="outline", fill="#e2e8f0")
    s.rect(cx - 22, y_x_bot + 3, 44, 18, cls="outline", fill="#ffffff")
    s.text(cx, y_x_bot + 15, "DANGER BOARD", size=7.2, anchor="middle", weight="700")

    # Mark 6: Barbed wire on poles (y_bw_top to y_x_bot) and lower X-braces
    for px in (x_pl, x_pr):
        draw_barbed_wire(s, px, pw, y_bw_top, y_x_bot, pitch_px=9)

    # Mark 4: Stay Clamps & 45 deg Stays
    y_clamp = y_xarm_c + 22
    for px in (x_pl, x_pr):
        s.rect(px - pw / 2 - 4, y_clamp - 4, pw + 8, 8, cls="outline", fill="#cbd5e1")
    if not is_terminal:
        s.line(x_pr + 8, y_clamp, x_pr + 95, y_clamp + 95, cls="outline")
        s.line(x_pr + 8, y_clamp - 4, x_pr + 115, y_clamp + 82, cls="outline")
        s.text(x_pr + 62, y_clamp + 36, "RESULTANT STAY", size=8.0, rotate=38)
        s.text(x_pr + 34, y_clamp + 52, "LINE STAY", size=8.0, rotate=45)
        s.text(x_pr + 16, y_clamp + 86, "45°", size=9.0, weight="700")
        s.line(x_pl + 8, y_clamp, x_pl + 65, y_clamp + 55, cls="outline")
        s.text(x_pl + 36, y_clamp + 66, "LINE STAY", size=8.0)
        s.circle(x_pr, y_horiz, 20, cls="hidden")
        s.text(x_pr + 22, y_horiz + 22, "'X'", size=9.5, weight="700")

    # Dimensions (top horizontal chain: 75 + 455 + 915 + 915 + 455 + 75 = 2890)
    y_dim_h = y_tip - 16
    s.dim_h(cx - xarm_half, x_pin_l, y_dim_h, "75", side="top", offset=8, ext_y1=y_xarm_c, ext_y2=y_xarm_c)
    s.dim_h(x_pin_l, x_pl, y_dim_h, "455", side="top", offset=8, ext_y1=y_xarm_c, ext_y2=y_tip)
    s.dim_h(x_pl, cx, y_dim_h, "915", side="top", offset=8, ext_y1=y_tip, ext_y2=y_xarm_c)
    s.dim_h(cx, x_pr, y_dim_h, "915", side="top", offset=8, ext_y1=y_xarm_c, ext_y2=y_tip)
    s.dim_h(x_pr, x_pin_r, y_dim_h, "455", side="top", offset=8, ext_y1=y_tip, ext_y2=y_xarm_c)
    s.dim_h(x_pin_r, cx + xarm_half, y_dim_h, "75", side="top", offset=8, ext_y1=y_xarm_c, ext_y2=y_xarm_c)
    s.dim_h(x_pl, x_pr, y_x_bot + 26, "1830", side="bottom", offset=12)

    # Vertical chain on left
    s.dim_v(x_pl - 60, y_xarm_c, y_horiz, "935", side="left", offset=14, ext_x1=cx - xarm_half, ext_x2=x_pl)
    s.dim_v(x_pl - 60, y_horiz, y_bw_top, "1220", side="left", offset=14, ext_x1=x_pl, ext_x2=x_pl)
    s.dim_v(x_pl - 60, y_bw_top, y_x_bot, "1220", side="left", offset=14, ext_x1=x_pl, ext_x2=x_pl)
    s.dim_v(x_pl - 60, y_x_bot, y_gl, "3050", side="left", offset=14, ext_x1=x_pl, ext_x2=x_pl)
    s.dim_v(x_pr + 12, y_tip, y_xarm_c - 6, "230", side="right", offset=18, rotate_text=False)

    # Ground line & earthing arrow note
    s.draw_ground_line(x_pl - 36, x_pr + 36, y_gl, label=True)
    s.text(cx, y_gl + 34, "TO EARTH ELECTRODE AS SHOWN IN RE/HT/46", size=8.5, anchor="middle", weight="600")
    s.view_title(cx, y_gl + 56, "FRONT ELEVATION")

    # Callout circles 1..9
    s.callout_circle(cx - 55, y_xarm_c - 22, "1", r=8.5)
    s.callout_circle(cx - 45, y_horiz - 20, "2", r=8.5)
    s.callout_circle(cx - 28, (y_horiz + y_x_bot) / 2 - 20, "3", r=8.5)
    s.callout_circle(x_pr + 36, y_clamp - 18, "4", r=8.5)
    s.callout_circle(cx + 24, y_xarm_c - 22, "5", r=8.5)
    s.callout_circle(x_pr + 32, (y_bw_top + y_x_bot) / 2, "6", r=8.5)
    s.callout_circle(x_pl - 28, y_xarm_c + 20, "7", r=8.5)
    s.callout_circle(x_pl - 28, y_horiz + 20, "8", r=8.5)
    s.callout_circle(cx + 22, (y_horiz + y_x_bot) / 2, "9", r=8.5)

    return {
        "x_pl": x_pl, "x_pr": x_pr, "y_tip": y_tip, "y_xarm_c": y_xarm_c,
        "y_horiz": y_horiz, "y_bw_top": y_bw_top, "y_x_bot": y_x_bot, "y_gl": y_gl,
    }


def gen_page_035():
    # RE/HT/47 - Salwood D.P. Support at Intermediate Corner Location (33 kV) - Landscape
    flags = [
        {
            "id": "INC-035-1",
            "category": "Geometry / Dimension Error",
            "severity": "High",
            "summary": "Detail at 'X' dimensions 300 mm between wooden pins (25+300+25 = 350 mm), which is ~2x the Salwood pole diameter (~140-160 mm at 1.2 m from top) and conflicts with 180 mm channel spacing in Plan View.",
            "printed": "Detail at 'X': 25 + 300 + 25 mm",
            "corrected": "Highlighted 300 mm as erroneous in Detail at 'X' (actual pole dia ~145 mm; channel gap ~180 mm).",
            "action_in_svg": "Flagged 300 mm dimension in Detail at 'X' in amber."
        },
        {
            "id": "INC-035-2",
            "category": "BOM Omission / Count",
            "severity": "High",
            "summary": "BOM lists Mark 5 Tie Piece (6 nos., 18x25 slots) but omits the vertical clamping bolts (16 mm dia); Mark 4 (5 nos.) & Mark 10 (10 nos.) cover only 5 stays (<=45 deg), whereas Table A.4 requires 6 stays for 50 sq.mm at 45-60 deg; Mark 6 qty blank.",
            "printed": "Tie piece bolts omitted; Stay clamps fixed at 5 nos.; Mark 6 qty blank",
            "corrected": "Flagged missing Tie Piece bolts and 5 vs 6 stay clamp scaling in BOM & Flag Box.",
            "action_in_svg": "Annotated BOM rows Marks 4, 5, 6, 10 with audit flags."
        },
        {
            "id": "INC-035-3",
            "category": "Cross-Sheet Earthing Mismatch",
            "severity": "Medium",
            "summary": "Note 2 references RE/HT/46 for earthing details (which specifies 5 mm G.I. earth wire), whereas BOM Mark 11 specifies 4 mm G.I. wire.",
            "printed": "BOM Mark 11: 4 mm G.I. wire; RE/HT/46: 5 mm G.I. earth wire",
            "corrected": "Retained 4 mm in BOM and flagged conflict with 5 mm on RE/HT/46.",
            "action_in_svg": "Highlighted 4 mm in BOM Mark 11."
        },
        {
            "id": "INC-035-4",
            "category": "Annotation / Typo",
            "severity": "Low",
            "summary": "Stay Clamp detail prints '16 phi BOLT TO LONG' missing '70 MM' length (BOM Mark 10); Clause A.1 prints '7/400 mm' (7/4.00 mm); Clause A.2 'Dreaking' (Breaking); Note 2 'metalic' (metallic).",
            "printed": "16 phi BOLT TO LONG; 7/400 mm; Dreaking; metalic",
            "corrected": "16 phi BOLT 70 MM LONG; 7/4.00 mm; Breaking; metallic",
            "action_in_svg": "Corrected bolt callout & text in SVG."
        }
    ]
    s = CadSheet(
        page_no=35,
        drg_no="RE/HT/47",
        title="GENERAL ARRANGEMENT OF SALWOOD D.P. SUPPORTS AT INTERMEDIATE CORNER LOCATIONS FOR 33 KV. OVERHEAD LINE",
        scale="N.T.S.",
        date="13.10.90",
        units="ALL DIMENSIONS ARE IN MM.",
        orientation="landscape",
        dept="R.E. (HQ)",
        reproduced_from="THIS DRG IS REPRODUCED FROM DRG. NO. RE/HT/47 DT. 10.10.75 WITH REVISIONS.",
        approved_by="D.E. (TECH)",
    )

    # 1. Left: Plan & Front Elevation
    draw_dp_structure(s, cx=285, y_plan=125, y_elev_top=295, is_terminal=False)

    # 2. Center Column: Detail at 'X', Detail at 'Y' (Tie Piece), Stay Clamp
    dx = 660
    # Detail at X (Plan + Elevation of wooden pin wedges & 65x65x6 angles)
    s.rect(dx - 80, 120, 160, 10, cls="outline", fill="#e2e8f0")
    s.rect(dx - 80, 180, 160, 10, cls="outline", fill="#e2e8f0")
    s.circle(dx, 155, 25, cls="outline", fill="#ffffff")
    s.rect(dx - 38, 142, 11, 26, cls="outline", fill="#f8fafc")
    s.rect(dx + 27, 142, 11, 26, cls="outline", fill="#f8fafc")
    s.line(dx - 90, 155, dx + 90, 155, cls="center")
    s.line(dx, 110, dx, 200, cls="center")
    s.dim_h(dx - 38, dx + 38, 120, "300*", side="top", offset=22, flag=True)
    s.dim_h(dx - 52, dx - 38, 120, "25", side="top", offset=22)
    s.dim_h(dx + 38, dx + 52, 120, "25", side="top", offset=22)
    # Side view of Detail X
    s.rect(dx - 25, 222, 50, 72, cls="outline", fill="#ffffff")
    s.rect(dx - 65, 248, 130, 12, cls="outline", fill="#e2e8f0")
    s.poly([(dx - 35, 238), (dx - 25, 238), (dx - 25, 270), (dx - 32, 270)], cls="outline", fill="#f8fafc")
    s.poly([(dx + 35, 238), (dx + 25, 238), (dx + 25, 270), (dx + 32, 270)], cls="outline", fill="#f8fafc")
    s.line(dx + 25, 260, dx + 60, 295, cls="outline-bold")
    s.leader(dx + 32, 155, dx + 68, 212, "WOODEN PIN", size=8.8)
    s.view_title(dx, 320, "DETAIL AT 'X'", "10 CM TO A METRE (1:10)")

    # Detail at Y: Tie Piece for D.P. X-Arm (240 = 32.5 + 175 + 32.5, 75x8 flat)
    ty = 415
    tw = 240 * 0.72  # 172.8 px
    th = 75 * 0.56   # 42 px
    s.rect(dx - tw / 2, ty - th / 2, tw, th, cls="outline", fill="#f1f5f9")
    s.line(dx - tw / 2 - 12, ty, dx + tw / 2 + 12, ty, cls="center")
    slot_off = (175 / 2) * 0.72
    s.circle(dx, ty, 7.5, cls="outline", fill="#ffffff")
    for sign in (-1, 1):
        s.rect(dx + sign * slot_off - 7, ty - 5, 14, 10, cls="outline", fill="#ffffff", rx=4)
    s.dim_h(dx - tw / 2, dx + tw / 2, ty - th / 2, "240", side="top", offset=34)
    s.dim_h(dx - tw / 2, dx - slot_off, ty - th / 2, "32.5", side="top", offset=16)
    s.dim_h(dx - slot_off, dx + slot_off, ty - th / 2, "175", side="top", offset=16)
    s.dim_h(dx + slot_off, dx + tw / 2, ty - th / 2, "32.5", side="top", offset=16)
    s.leader(dx + 7, ty + 4, dx + 22, ty + 34, "26 φ HOLE", size=8.5)
    s.leader(dx + slot_off + 6, ty + 4, dx + slot_off + 20, ty + 34, "18x25 SLOT", size=8.5)
    s.leader(dx + tw / 2, ty - 6, dx + tw / 2 + 16, ty - 22, "75x8 FLAT", size=8.5)
    s.view_title(dx, ty + 58, "TIE PIECE FOR D.P. X-ARM (DETAIL AT 'Y')")

    # Stay Clamp (Scale 1:5)
    cy = 635
    r_cl = 42
    # C-clamp left & right halves
    s.path(f"M {dx - 8},{cy - r_cl - 36} L {dx - 8},{cy - r_cl} A {r_cl},{r_cl} 0 0 0 {dx - 8},{cy + r_cl} L {dx - 8},{cy + r_cl + 34}", cls="outline-bold")
    s.path(f"M {dx + 8},{cy - r_cl - 36} L {dx + 8},{cy - r_cl} A {r_cl},{r_cl} 0 0 1 {dx + 8},{cy + r_cl} L {dx + 8},{cy + r_cl + 34}", cls="outline-bold")
    # Bolt at top ear
    s.rect(dx - 24, cy - r_cl - 22, 48, 8, cls="outline", fill="#cbd5e1")
    s.draw_hex_nut(dx + 16, cy - r_cl - 18, 9, 13)
    s.line(dx - 38, cy, dx + 38, cy, cls="center")
    s.dim_v(dx - 12, cy - r_cl - 36, cy - r_cl - 18, "37.5", side="left", offset=22, rotate_text=False)
    s.dim_v(dx - 12, cy - r_cl - 18, cy - r_cl, "40", side="left", offset=22, rotate_text=False)
    s.dim_h(dx - 8, dx + 8, cy - r_cl, "20", side="bottom", offset=14)
    s.leader(dx - 24, cy - r_cl - 18, dx - 52, cy - r_cl - 34, "16 φ BOLT (70 MM LONG)*", align="end", flag=True, size=8.6)
    s.leader(dx + 34, cy - 22, dx + 52, cy - 30, ["TO SUIT POLE DIA", "AT FIXING POINT"], size=8.2)
    s.leader(dx + r_cl, cy + 8, dx + 52, cy + 16, "75x8 FLAT", size=8.5)
    s.leader(dx + 8, cy + r_cl + 20, dx + 36, cy + r_cl + 26, "18 φ HOLE TO SUIT 16 φ BOLT", size=8.4)
    s.view_title(dx, cy + r_cl + 58, "STAY CLAMP", "20 CM TO A METRE (1:5)")

    # 3. Right Column (x = 870..1545): Section A, Table A.4, Table B BOM
    rx = 870
    y_a = s.draw_notes(rx, 58, 660, "A. PERMISSIBLE LINE DEVIATION AND DETAILS OF STAY:", [
        "1. Stay wire sizes (IS 2141-1979): 100 & 80 sq.mm ACSR: Galv. Steel Stay Gr.2, 70 kgf/mm^2, 7/4.00 mm*; 50 sq.mm ACSR: 7/3.15 mm.",
        "2. Stay set (Drg. RE/LF/3): Min. Breaking Load 7900 kg; Stay rod 1.83 m long, 20 mm dia; 1 set per stay.",
        "3.1 Minimum permissible stay angle = 45 deg except for case under 3.2.",
        "3.2 For 100 sq.mm ACSR with 8.535 m (28') pole in urban areas & line deviations 40-45 deg, min. stay angle = 50 deg (staying point 7.800 m from pole base at GL).",
        "4. Numbers of Stay Required:"
    ], font_size=8.7)

    y_t4 = draw_merged_table(
        s, rx, y_a + 4,
        col_widths=[210, 175, 130, 130],
        header_rows=[
            [("CONDUCTOR SIZE", 1, 1), ("100 OR 80 SQ.MM ACSR", 1, 1), ("50 SQ.MM ACSR", 2, 1)],
            [("PERMISSIBLE LINE DEVIATION", 1, 1), ("UP TO 45°", 1, 1), ("UP TO 45°", 1, 1), ("45° TO 60°", 1, 1)],
        ],
        data_rows=[
            ["NO. STAYS REQD: i) LINE STAY", "2x2 nos.", "2x2 nos.", "2x2 nos."],
            ["               ii) RESULTANT STAY", "1 no.", "1 no.", "2 nos.*"],
        ],
        hdr_row_h=18,
        row_h=20,
        font_size=8.4,
        header_size=8.0,
        aligns=["start", "middle", "middle", "middle"],
    )

    bom_rows = [
        ["1", "M.S. Channel 100x50 mm, 2890 mm long", "2 nos.", "—"],
        ["2", "M.S. Angle iron 65x65x6 mm, 2180 mm long", "2 nos.", "—"],
        ["3", "M.S. Angle iron 65x65x6 mm, 3200 mm long", "2 nos.", "—"],
        ["4", "Stay Clamps, 75x8 mm M.S.", "5 nos. (5 stays)*", "Details shown"],
        ["5", "Tie piece, 75x8 mm M.S. (bolts omitted*)", "6 nos.", "Details shown"],
        ["6", "Barbed Wire, type-B IS 278/1978 Size 6", "As reqd.*", "—"],
        ["—", "HEXAGONAL NUTS & BOLTS WITH STD. WASHERS:", "—", "—"],
        ["7", "20 mm dia, 200 mm long", "4 nos.", "—"],
        ["8", "16 mm dia, 250 mm long", "8 nos.", "—"],
        ["9", "16 mm dia, 50 mm long", "1 no.", "—"],
        ["10", "16 mm dia, 70 mm long", "10 nos. (5 stays)*", "Details shown"],
        ["11", "Earthing set with 4 mm* G.I. wire", "2 nos.", "RE/LF/31"],
    ]
    y_bom = s.draw_table(
        rx, y_t4 + 22,
        col_widths=[55, 345, 130, 115],
        headers=["MARK", "ITEM & SPECIFICATIONS", "QUANTITY", "REFERENCE"],
        rows=bom_rows,
        title="B. REFERENCE (BILL OF MATERIALS)",
        font_size=8.4,
        header_size=8.4,
        pad_y=2.5,
        aligns=["middle", "start", "middle", "middle"],
    )

    s.draw_notes(rx, y_bom + 16, 650, "NOTES:", [
        "1) For details of stay foundation refer to Drg. No. RE/HT/46.",
        "2) All metallic parts & stays should be earthed; for earthing refer to Drg. No. RE/HT/46.",
        "3) For corner support use stoutest poles (higher top & bottom dia).",
        "4) Reproduced from Drg. No. RE/HT/47 dt. 10.10.75 with revisions."
    ], font_size=8.6)
    s.draw_flag_box(420, 865, 690, flags)

    s.draw_title_block(w=430, h=175)
    s.save("SVG/035_RE-HT-47.svg")

    save_json(35, {
        "page": 35,
        "index_sl": "35",
        "drg_no": "RE/HT/47",
        "title": "GENERAL ARRANGEMENT OF SALWOOD D.P. SUPPORTS AT INTERMEDIATE CORNER LOCATIONS FOR 33 KV. OVERHEAD LINE",
        "index_title": "Salwood D.P. Support for 33 Kv O.H. Line at Intermediate Corner Location",
        "scale": "N.T.S. (Detail X 1:10, Stay Clamp 1:5)",
        "units": "mm",
        "date": "13.10.90",
        "reproduced_from": "RE/HT/47 DT. 10.10.75 WITH REVISIONS",
        "source_jpg": "JPEG/Microsoft Word - drawing._042.jpg",
        "svg_file": "SVG/035_RE-HT-47.svg",
        "bom_type": "Explicit",
        "bom_items": [
            {"mark_no": "1", "item_name": "M.S. Channel Cross-Arm", "specification": "100 x 50 mm, 2890 mm long", "material": "Mild Steel", "qty": "2", "unit": "Nos.", "ref_drg": "RE/HT/47", "bom_source": "Explicit Table B"},
            {"mark_no": "2", "item_name": "M.S. Angle Iron (Horizontal Bracing)", "specification": "65 x 65 x 6 mm, 2180 mm long", "material": "Mild Steel", "qty": "2", "unit": "Nos.", "ref_drg": "RE/HT/47", "bom_source": "Explicit Table B"},
            {"mark_no": "3", "item_name": "M.S. Angle Iron (Diagonal X-Bracing)", "specification": "65 x 65 x 6 mm, 3200 mm long", "material": "Mild Steel", "qty": "2", "unit": "Nos.", "ref_drg": "RE/HT/47", "bom_source": "Explicit Table B"},
            {"mark_no": "4", "item_name": "Stay Clamps", "specification": "75 x 8 mm M.S. flat clamp (18 phi holes)", "material": "Mild Steel", "qty": "5 (for 5 stays; 6 if 6 stays)", "unit": "Nos.", "ref_drg": "RE/HT/47", "bom_source": "Explicit Table B"},
            {"mark_no": "5", "item_name": "Tie Piece for D.P. X-Arm", "specification": "75 x 8 mm M.S. flat, 240 mm long, 26 phi pin hole + two 18x25 slots", "material": "Mild Steel", "qty": "6", "unit": "Nos.", "ref_drg": "RE/HT/47", "bom_source": "Explicit Table B"},
            {"mark_no": "6", "item_name": "Barbed Wire", "specification": "Type-B IS 278/1978 Size 6", "material": "Galvanised Steel", "qty": "As reqd. (qty blank)", "unit": "m", "ref_drg": "RE/HT/47", "bom_source": "Explicit Table B"},
            {"mark_no": "7", "item_name": "Hexagonal Bolts & Nuts with Std. Washers", "specification": "20 mm dia, 200 mm long (channel clamping)", "material": "Mild Steel / Galvd", "qty": "4", "unit": "Nos.", "ref_drg": "RE/HT/47", "bom_source": "Explicit Table B"},
            {"mark_no": "8", "item_name": "Hexagonal Bolts & Nuts with Std. Washers", "specification": "16 mm dia, 250 mm long (bracing clamping)", "material": "Mild Steel / Galvd", "qty": "8", "unit": "Nos.", "ref_drg": "RE/HT/47", "bom_source": "Explicit Table B"},
            {"mark_no": "9", "item_name": "Hexagonal Bolt & Nut with Std. Washers", "specification": "16 mm dia, 50 mm long (X-brace intersection)", "material": "Mild Steel / Galvd", "qty": "1", "unit": "No.", "ref_drg": "RE/HT/47", "bom_source": "Explicit Table B"},
            {"mark_no": "10", "item_name": "Hexagonal Bolts & Nuts with Std. Washers", "specification": "16 mm dia, 70 mm long (stay clamps)", "material": "Mild Steel / Galvd", "qty": "10 (for 5 stays; 12 if 6 stays)", "unit": "Nos.", "ref_drg": "RE/HT/47", "bom_source": "Explicit Table B"},
            {"mark_no": "11", "item_name": "Earthing Set", "specification": "With 4 mm G.I. wire (flagged vs 5 mm on RE/HT/46)", "material": "Galvanised Iron", "qty": "2", "unit": "Nos.", "ref_drg": "RE/LF/31", "bom_source": "Explicit Table B"}
        ],
        "inconsistencies": flags,
        "notes": [
            "1. For details of stay foundation refer to Drg. No. RE/HT/46.",
            "2. All metallic parts & stays should be earthed (RE/HT/46).",
            "3. Use stoutest poles for corner support.",
            "4. Reproduced from Drg. No. RE/HT/47 dt. 10.10.75 with revisions."
        ]
    })


def gen_page_036():
    # RE/HT/48 - Salwood D.P. Support at Terminal Location (33 kV) - Landscape
    flags = [
        {
            "id": "INC-036-1",
            "category": "Trigonometry / Pole Height Conflict",
            "severity": "High",
            "summary": "Clause A.3.2 specifies 7.800 m ground stay distance at 50 deg stay angle for a 7.925 m (26') pole — copied verbatim from RE/HT/47 (8.535 m pole). At 1.5 m planting depth (6.425 m above GL, stay fixing ~6.0 m), tan(50 deg) yields ~7.15 m (max 7.66 m < 7.800 m); Section B.2 (<=7.925 m) also conflicts with 8000 mm poles on RE/HT/44-46.",
            "printed": "7.925 m (26') pole -> 7.800 m stay distance at 50 deg",
            "corrected": "Flagged 7.800 m as copied from RE/HT/47 (requires ~6.55 m stay height, exceeding 7.925 m pole above GL).",
            "action_in_svg": "Highlighted Clause A.3.2 & Section B.2 in SVG and Flag Box."
        },
        {
            "id": "INC-036-2",
            "category": "BOM Omission",
            "severity": "High",
            "summary": "BOM Mark 5 lists Tie Piece (75x8 mm, 6 nos. per RE/HT/47) but omits the vertical clamping bolts securing the tie pieces to the 100x50 channels; Mark 6 (Barbed Wire) quantity is blank.",
            "printed": "Tie piece bolts omitted; Mark 6 qty blank",
            "corrected": "Flagged missing tie-piece bolts and noted 'As reqd.' for Mark 6.",
            "action_in_svg": "Annotated BOM rows Marks 5 and 6."
        },
        {
            "id": "INC-036-3",
            "category": "Cross-Sheet Earthing Mismatch",
            "severity": "Medium",
            "summary": "Note 2 references RE/HT/46 for earthing details (5 mm G.I. earth wire), whereas BOM Mark 11 specifies 4 mm G.I. wire (and misspells 'EARTNING').",
            "printed": "EARTNING SET WITH 4 mm G.I. WIRE; RE/HT/46 uses 5 mm",
            "corrected": "Corrected spelling to EARTHING and flagged 4 mm vs 5 mm wire discrepancy.",
            "action_in_svg": "Corrected spelling and highlighted 4 mm in BOM Mark 11."
        },
        {
            "id": "INC-036-4",
            "category": "Annotation / Smudge",
            "severity": "Low",
            "summary": "Clause A.1 prints '7/400 mm' missing decimal point (should be 7/4.00 mm); '100' in Clause A.3.2 has smeared '0'.",
            "printed": "7/400 mm; smeared 100 SQ.MM",
            "corrected": "7/4.00 mm; 100 SQ.MM",
            "action_in_svg": "Standardized text in Section A."
        }
    ]
    s = CadSheet(
        page_no=36,
        drg_no="RE/HT/48",
        title="GENERAL ARRANGEMENT OF SALWOOD TERMINAL D.P. SUPPORT FOR 33 KV. OVER HEAD LINE",
        scale="N.T.S.",
        date="13.10.90",
        units="ALL DIMENSIONS ARE IN MM.",
        orientation="landscape",
        dept="R.E. (HQ)",
        reproduced_from="THIS DRG. REPRODUCED FROM DRG. NO. RE/HT/48 DATED 15.11.75 WITH REVISIONS.",
        approved_by="DE (TECH)",
    )

    # 1. Left: Plan & Front Elevation
    info = draw_dp_structure(s, cx=280, y_plan=125, y_elev_top=295, is_terminal=True)

    # 2. Center: Side Elevation (showing 45 deg terminal stays & disc strings)
    sx = 665
    y_tip = info["y_tip"]
    y_xarm = info["y_xarm_c"]
    y_horiz = info["y_horiz"]
    y_bw_top = info["y_bw_top"]
    y_x_bot = info["y_x_bot"]
    y_gl = info["y_gl"]
    s.poly([(sx, y_tip), (sx + 7, y_tip + 10), (sx + 9, y_gl + 16), (sx - 9, y_gl + 16), (sx - 7, y_tip + 10)], cls="outline", fill="#ffffff")
    s.line(sx, y_tip - 12, sx, y_gl + 22, cls="center")
    # Channels & horizontal angle side view
    s.rect(sx - 18, y_xarm - 6, 36, 12, cls="outline", fill="#e2e8f0")
    s.rect(sx - 14, y_horiz - 4, 28, 8, cls="outline", fill="#e2e8f0")
    s.rect(sx - 12, y_x_bot - 3, 24, 6, cls="outline", fill="#e2e8f0")
    draw_barbed_wire(s, sx, 16, y_bw_top, y_x_bot, pitch_px=9)
    # Disc insulator string extending left from cross arm
    s.line(sx - 18, y_xarm, sx - 58, y_xarm, cls="outline")
    for i in range(3):
        s.rect(sx - 30 - i * 10, y_xarm - 6, 6, 12, cls="outline", fill="#f8fafc", rx=2)
    # Terminal stays at 45 deg
    s.line(sx - 9, y_xarm + 22, sx - 95, y_xarm + 108, cls="outline-bold")
    s.line(sx - 9, y_horiz + 4, sx - 85, y_horiz + 80, cls="outline-bold")
    s.text(sx - 52, y_xarm + 88, "45°", size=9.5, weight="700")
    s.draw_ground_line(sx - 45, sx + 45, y_gl, label=True)
    s.view_title(sx, y_gl + 56, "SIDE ELEVATION")

    # 3. Right Column (x = 840..1545): Sections A, B, C (BOM), Notes
    rx = 840
    y_a = s.draw_notes(rx, 58, 690, "A. STAY DETAILS:", [
        "1. STAY WIRE SIZES (IS 2141-1979): 100 & 80 SQ.MM ACSR: 7/4.00 MM* GALV. STEEL STAY GR.2 (70 KGF/MM^2); 50 SQ.MM ACSR: 7/3.15 MM.",
        "2. STAY SET (DRG RE/LF/3): MIN. BREAKING LOAD 7900 KG, STAY ROD 1.83 M LONG, 20 MM DIA, ONE SET PER STAY.",
        "3.1 MINIMUM PERMISSIBLE STAY ANGLE = 45 DEG EXCEPT FOR CASE UNDER 3.2.",
        "3.2 WHEN USING 100 SQ.MM ACSR WITH 7.925 M (26') POLE* IN URBAN AREAS, MIN. STAY ANGLE = 50 DEG (7.800 M* FROM POLE BASE AT G.L.).",
        "4. NO. OF STAYS REQUIRED:"
    ], font_size=8.7)

    y_t4 = s.draw_table(
        rx, y_a + 4,
        col_widths=[240, 220, 220],
        headers=["CONDUCTOR SIZE", "100 & 80 SQ.MM ACSR", "50 SQ.MM ACSR"],
        rows=[["NO. OF STAYS REQUIRED", "2 x 2", "2 x 2"]],
        font_size=8.6,
        header_size=8.4,
        pad_y=2.5,
    )

    y_b = s.draw_notes(rx, y_t4 + 18, 690, "B. SUPPORT DETAILS:", [
        "1. USE STOUTEST POLES i.e. POLES WITH HIGHER TOP AND BOTTOM DIA.",
        "2. FOR 100 & 80 SQ.MM ACSR LINES, USE ONLY POLES OF HEIGHT NOT MORE THAN 7.925 M (26').*"
    ], font_size=8.7)

    bom_rows = [
        ["1", "M.S. CHANNEL 100x50 MM, 2890 MM LONG", "2 NOS.", "—"],
        ["2", "M.S. ANGLE IRON 65x65x6 MM, 2180 MM LONG", "2 NOS.", "—"],
        ["3", "M.S. ANGLE IRON 65x65x6 MM, 3200 MM LONG", "2 NOS.", "—"],
        ["4", "STAY CLAMPS, 75x8 MM M.S.", "4 NOS.", "RE/HT/47"],
        ["5", "TIE PIECE, 75x8 MM M.S. (BOLTS OMITTED*)", "6 NOS.", "RE/HT/47"],
        ["6", "BARBED WIRE, TYPE-B IS 278/1978 SIZE 6", "AS REQD.*", "—"],
        ["—", "HEXAGONAL NUTS & BOLTS WITH STD. WASHERS:", "—", "—"],
        ["7", "20 MM DIA, 200 MM LONG", "4 NOS.", "—"],
        ["8", "16 MM DIA, 250 MM LONG", "8 NOS.", "—"],
        ["9", "16 MM DIA, 50 MM LONG", "1 NO.", "—"],
        ["10", "16 MM DIA, 70 MM LONG", "8 NOS.", "RE/HT/47"],
        ["11", "EARTHING SET WITH 4 MM* G.I. WIRE", "2 NOS.", "RE/LF/31"],
    ]
    y_bom = s.draw_table(
        rx, y_b + 16,
        col_widths=[60, 380, 120, 120],
        headers=["MARKING NO.", "ITEM & SPECIFICATIONS", "QUANTITY", "REFERENCE"],
        rows=bom_rows,
        title="C. REFERENCE (BILL OF MATERIALS)",
        font_size=8.4,
        header_size=8.4,
        pad_y=2.5,
        aligns=["middle", "start", "middle", "middle"],
    )

    s.draw_notes(rx, y_bom + 16, 680, "NOTE:", [
        "1) FOR DETAILS OF STAY FOUNDATION, REFER TO DRG. NO. RE/HT/46.",
        "2) ALL METALLIC PARTS AND STAYS SHOULD BE EARTHED (RE/HT/46).",
        "3) FOR FURTHER DETAILS OF FITTINGS ETC. REFER TO DRG. NO. RE/HT/47.",
        "4) REPRODUCED FROM DRG. NO. RE/HT/48 DATED 15.11.75 WITH REVISIONS.  5) ALL DIMENSIONS ARE IN MM."
    ], font_size=8.5)
    s.draw_flag_box(420, 885, 690, flags)

    s.draw_title_block(w=430, h=175)
    s.save("SVG/036_RE-HT-48.svg")

    save_json(36, {
        "page": 36,
        "index_sl": "36",
        "drg_no": "RE/HT/48",
        "title": "GENERAL ARRANGEMENT OF SALWOOD TERMINAL D.P. SUPPORT FOR 33 KV. OVER HEAD LINE",
        "index_title": "Salwood D.P. Support for 33 Kv O.H. Line at Terminal Location",
        "scale": "N.T.S.",
        "units": "mm",
        "date": "13.10.90",
        "reproduced_from": "RE/HT/48 DATED 15.11.75 WITH REVISIONS",
        "source_jpg": "JPEG/Microsoft Word - drawing._043.jpg",
        "svg_file": "SVG/036_RE-HT-48.svg",
        "bom_type": "Explicit",
        "bom_items": [
            {"mark_no": "1", "item_name": "M.S. Channel Cross-Arm", "specification": "100 x 50 mm, 2890 mm long", "material": "Mild Steel", "qty": "2", "unit": "Nos.", "ref_drg": "RE/HT/48", "bom_source": "Explicit Table C"},
            {"mark_no": "2", "item_name": "M.S. Angle Iron (Horizontal Bracing)", "specification": "65 x 65 x 6 mm, 2180 mm long", "material": "Mild Steel", "qty": "2", "unit": "Nos.", "ref_drg": "RE/HT/48", "bom_source": "Explicit Table C"},
            {"mark_no": "3", "item_name": "M.S. Angle Iron (Diagonal X-Bracing)", "specification": "65 x 65 x 6 mm, 3200 mm long", "material": "Mild Steel", "qty": "2", "unit": "Nos.", "ref_drg": "RE/HT/48", "bom_source": "Explicit Table C"},
            {"mark_no": "4", "item_name": "Stay Clamps", "specification": "75 x 8 mm M.S. flat clamp", "material": "Mild Steel", "qty": "4", "unit": "Nos.", "ref_drg": "RE/HT/47", "bom_source": "Explicit Table C"},
            {"mark_no": "5", "item_name": "Tie Piece for D.P. X-Arm", "specification": "75 x 8 mm M.S. flat, 240 mm long", "material": "Mild Steel", "qty": "6", "unit": "Nos.", "ref_drg": "RE/HT/47", "bom_source": "Explicit Table C"},
            {"mark_no": "6", "item_name": "Barbed Wire", "specification": "Type-B IS 278/1978 Size 6", "material": "Galvanised Steel", "qty": "As reqd. (qty blank)", "unit": "m", "ref_drg": "RE/HT/48", "bom_source": "Explicit Table C"},
            {"mark_no": "7", "item_name": "Hexagonal Bolts & Nuts with Std. Washers", "specification": "20 mm dia, 200 mm long", "material": "Mild Steel / Galvd", "qty": "4", "unit": "Nos.", "ref_drg": "RE/HT/48", "bom_source": "Explicit Table C"},
            {"mark_no": "8", "item_name": "Hexagonal Bolts & Nuts with Std. Washers", "specification": "16 mm dia, 250 mm long", "material": "Mild Steel / Galvd", "qty": "8", "unit": "Nos.", "ref_drg": "RE/HT/48", "bom_source": "Explicit Table C"},
            {"mark_no": "9", "item_name": "Hexagonal Bolt & Nut with Std. Washers", "specification": "16 mm dia, 50 mm long", "material": "Mild Steel / Galvd", "qty": "1", "unit": "No.", "ref_drg": "RE/HT/48", "bom_source": "Explicit Table C"},
            {"mark_no": "10", "item_name": "Hexagonal Bolts & Nuts with Std. Washers", "specification": "16 mm dia, 70 mm long", "material": "Mild Steel / Galvd", "qty": "8", "unit": "Nos.", "ref_drg": "RE/HT/47", "bom_source": "Explicit Table C"},
            {"mark_no": "11", "item_name": "Earthing Set", "specification": "With 4 mm G.I. wire (flagged vs 5 mm on RE/HT/46)", "material": "Galvanised Iron", "qty": "2", "unit": "Nos.", "ref_drg": "RE/LF/31", "bom_source": "Explicit Table C"}
        ],
        "inconsistencies": flags,
        "notes": [
            "1. For stay foundation refer to Drg. No. RE/HT/46.",
            "2. All metallic parts & stays earthed (RE/HT/46).",
            "3. For further details of fittings refer to Drg. No. RE/HT/47.",
            "4. Reproduced from Drg. No. RE/HT/48 dated 15.11.75 with revisions.",
            "5. All dimensions are in mm."
        ]
    })


def gen_page_037():
    # RE/HT/49 - Extension of Rail Pole Upto 4.00 M - PORTRAIT (1131 x 1600)
    flags = [
        {
            "id": "INC-037-1",
            "category": "Section Callout Error",
            "severity": "High",
            "summary": "Lower plan cross-section labels the extension channels as '75 x 10 CHANNEL', contradicting '75 x 40 M.M. M.S. CHANNEL' in both elevation views (ISMC 75 is 75x40 mm; 75x10 channel does not exist).",
            "printed": "75 x 10 CHANNEL (Cross-Section)",
            "corrected": "75 x 40 M.S. CHANNEL (ISMC 75)",
            "action_in_svg": "Corrected callout to 75x40 M.S. CHANNEL* in cross-section and flagged."
        },
        {
            "id": "INC-037-2",
            "category": "Geometry / Web Clearance",
            "severity": "Medium",
            "summary": "Side elevation dimensions overall width as 40 mm + 40 mm = 80 mm, neglecting the 13.9 mm web thickness of a 90 lb/yd (44.64 kg/m) BS rail; true back-to-back outer flange width is ~94 mm.",
            "printed": "40 M/M + 40 M/M (= 80 mm total)",
            "corrected": "Modeled channels straddling 13.9 mm rail web and flagged 80 mm vs ~94 mm actual outer width.",
            "action_in_svg": "Highlighted 40 mm + 40 mm width dimension in amber."
        },
        {
            "id": "INC-037-3",
            "category": "Units & Linear Mass",
            "severity": "Medium",
            "summary": "Callout '65 x 6 M.M x 3.1 KG. M.S. FLAT. WELDED' omits '/M' (3.06 kg/m unit linear mass, not total weight); drawing mixes metres (4.00 M, 1.2 M, 0.5, 0.24) and mm (40, 75x40, 26, 24) with no units note.",
            "printed": "3.1 KG (missing /M); mixed m and mm without units note",
            "corrected": "Annotated '3.1 KG/M*' and standardized dual metric callouts.",
            "action_in_svg": "Annotated 3.1 KG/M* and flagged mixed units."
        }
    ]
    s = CadSheet(
        page_no=37,
        drg_no="RE/HT/49",
        title="GENERAL ARRANGEMENT OF EXTENSION OF RAIL POLE UP TO A HEIGHT OF 4.00 M.",
        scale="N.T.S.",
        date="23.7.90",
        units="DIMENSIONS AS SHOWN (M / MM).",
        orientation="portrait",
        dept="R.E. H.Q.",
        reproduced_from="THIS DRG. REPRODUCED FROM DRG. NO. RE/HT/49 DT. 10.10.75 WITH REVISIONS.",
        approved_by="D.E. (TECH.)",
    )

    # Scale: 5.20 m total channel = 5200 mm -> ~780 px (sc = 0.15 px/mm)
    sc = 0.15
    y_top = 110
    ext_h = 4000 * sc   # 600 px
    spl_h = 1200 * sc   # 180 px
    y_rail_top = y_top + ext_h      # 710
    y_ch_bot = y_rail_top + spl_h   # 890
    y_rail_cut = y_ch_bot + 75      # 965

    # 1. Front Elevation (left, fx = 340)
    fx = 340
    ch_w = 75 * 0.72  # 54 px visual width
    rail_w = 143 * 0.72  # 103 px visual rail width

    # Rail pole bottom portion (90 lb/yd rail)
    s.rect(fx - rail_w / 2, y_rail_top, rail_w, y_rail_cut - y_rail_top, cls="outline", fill="#f8fafc")
    s.line(fx - rail_w * 0.34, y_rail_top, fx - rail_w * 0.34, y_rail_cut, cls="thin")
    s.line(fx + rail_w * 0.25, y_rail_top, fx + rail_w * 0.25, y_rail_cut, cls="thin")
    s.draw_break_line(fx - rail_w / 2 - 8, fx + rail_w / 2 + 8, y_rail_cut)

    # Extension channel (75x40) from y_top to y_ch_bot
    s.rect(fx - ch_w / 2, y_top, ch_w, ext_h + spl_h, cls="outline", fill="#ffffff")
    s.line(fx - ch_w / 2 + 6, y_top, fx - ch_w / 2 + 6, y_ch_bot, cls="thin")
    s.line(fx + ch_w / 2 - 6, y_top, fx + ch_w / 2 - 6, y_ch_bot, cls="thin")
    s.line(fx, y_top - 16, fx, y_rail_cut + 16, cls="center")

    # 9 Welded M.S. Flat battens (65x6) at 0.50 m intervals (8 intervals -> 9 positions)
    for i in range(9):
        by = y_top + i * 500 * sc
        s.rect(fx - ch_w / 2 - 8, by, 8, 12, cls="outline", fill="#cbd5e1")
        s.rect(fx + ch_w / 2, by, 8, 12, cls="outline", fill="#cbd5e1")

    # 4 Splice bolts (24 mm dia in 26 mm dia hole) at 0.24 m (240 mm) pitch inside 1.20 m overlap
    pitch_px = 240 * sc  # 36 px
    bolt_ys = [y_rail_top + (i + 1) * pitch_px for i in range(4)]
    for by in bolt_ys:
        s.circle(fx, by, 4.5, cls="outline", fill="#e2e8f0")
        s.circle(fx, by, 2.2, cls="outline", fill="#0f172a")
        s.line(fx - 18, by, fx + 18, by, cls="center")

    # Bolt pitch dimension chain (5 x 0.24 m = 1.20 m)
    y_chain = [y_rail_top] + bolt_ys + [y_ch_bot]
    for i in range(5):
        s.dim_v(fx - rail_w / 2, y_chain[i], y_chain[i + 1], "0.24", side="left", offset=24, ext_x1=fx - 18 if i > 0 else fx - rail_w / 2, ext_x2=fx - 18 if i < 4 else fx - ch_w / 2)
    s.leader(fx - 4, bolt_ys[2], fx - 95, bolt_ys[3] + 54, ["26 MM φ HOLE", "FOR 24 MM φ BOLTS"], align="end", size=9.5)
    s.view_title(fx, y_rail_cut + 28, "FRONT ELEVATION")

    # 2. Side Elevation (right, sx = 760)
    sx = 760
    # Two 75x40 channels straddling 13.9 mm rail web
    web_gap = 10
    fl_w = 29  # 40 mm flange
    s.rect(sx - web_gap / 2 - fl_w, y_top, fl_w, ext_h + spl_h, cls="outline", fill="#f8fafc")
    s.rect(sx + web_gap / 2, y_top, fl_w, ext_h + spl_h, cls="outline", fill="#f8fafc")
    # Rail pole (hidden behind channels inside 1.20 m overlap)
    s.rect(sx - 44, y_rail_top, 88, y_rail_cut - y_rail_top, cls="outline", fill="none")
    s.rect(sx - web_gap / 2, y_rail_top, web_gap, spl_h, cls="hidden")
    s.draw_break_line(sx - 50, sx + 50, y_rail_cut)
    s.line(sx, y_top - 16, sx, y_rail_cut + 16, cls="center")

    # 9 welded battens across channel flanges in Side Elevation
    for i in range(9):
        by = y_top + i * 500 * sc
        s.rect(sx - web_gap / 2 - fl_w, by, 2 * fl_w + web_gap, 12, cls="outline", fill="#e2e8f0")

    # Top width dimensions (40 mm | 40 mm flagged vs rail web gap)
    s.dim_h(sx - web_gap / 2 - fl_w, sx, y_top, "40 MM*", side="top", offset=18, flag=True)
    s.dim_h(sx, sx + web_gap / 2 + fl_w, y_top, "40 MM*", side="top", offset=18, flag=True)

    # Right vertical chain: 8 x 0.50 m = 4.00 m + 1.20 m splice
    for i in range(8):
        y1_b = y_top + i * 500 * sc
        y2_b = y_top + (i + 1) * 500 * sc
        s.dim_v(sx + web_gap / 2 + fl_w, y1_b, y2_b, "0.5", side="right", offset=28)
    s.dim_v(sx + web_gap / 2 + fl_w, y_top, y_rail_top, "4.00 M", side="right", offset=66)
    s.dim_v(sx + 44, y_rail_top, y_ch_bot, "1.2 M", side="right", offset=28, ext_x1=sx + 44, ext_x2=sx + web_gap / 2 + fl_w)
    s.view_title(sx, y_rail_cut + 28, "SIDE ELEVATION")

    # Callouts between Front and Side elevations
    s.leader(fx + ch_w / 2 + 8, y_top + 6, 550, y_top + 68, [
        "65 x 6 MM x 3.1 KG/M*",
        "M.S. FLAT WELDED (9 PAIRS)"
    ], align="middle" if False else "start", size=9.5)
    s.line(sx - web_gap / 2 - fl_w, y_top + 6, 670, y_top + 45, cls="dim-line")
    s.leader(fx + ch_w / 2, y_top + 280, 480, y_top + 260, "75 x 40 MM M.S. CHANNEL", size=9.5)
    s.line(sx - web_gap / 2 - fl_w, y_top + 280, 620, y_top + 264, cls="dim-line")

    # 3. Bottom-Left: Plan Cross-Section (90 lb/yd rail + 75x40 channels + 65x6 flats)
    cx_p, cy_p = 360, 1110
    # 90 lb/yd BS Rail (foot left, web horizontal, head right)
    s.rect(cx_p - 68, cy_p - 62, 12, 124, cls="outline", fill="#e2e8f0")  # rail foot (136.5 mm)
    s.rect(cx_p - 56, cy_p - 9, 92, 18, cls="outline", fill="#e2e8f0")    # rail web (13.9 mm)
    s.rect(cx_p + 36, cy_p - 30, 26, 60, cls="outline", fill="#e2e8f0", rx=6)  # rail head (66.7 mm)
    # Two 75x40 channels clamping top & bottom of rail web
    s.rect(cx_p - 44, cy_p - 42, 68, 8, cls="outline", fill="#cbd5e1")
    s.rect(cx_p - 44, cy_p - 34, 8, 25, cls="outline", fill="#cbd5e1")
    s.rect(cx_p + 16, cy_p - 34, 8, 25, cls="outline", fill="#cbd5e1")
    s.rect(cx_p - 44, cy_p + 34, 68, 8, cls="outline", fill="#cbd5e1")
    s.rect(cx_p - 44, cy_p + 9, 8, 25, cls="outline", fill="#cbd5e1")
    s.rect(cx_p + 16, cy_p + 9, 8, 25, cls="outline", fill="#cbd5e1")
    # Welded M.S. flat battens on left & right of channel pair
    s.rect(cx_p - 50, cy_p - 42, 6, 84, cls="outline", fill="#94a3b8")
    s.rect(cx_p + 24, cy_p - 42, 6, 84, cls="outline", fill="#94a3b8")
    s.centerline_cross(cx_p, cy_p, 84, 72)

    s.leader(cx_p - 47, cy_p - 42, cx_p - 90, cy_p - 78, "M.S. FLAT (65x6)", align="end", size=9.5)
    s.leader(cx_p + 50, cy_p - 26, cx_p + 95, cy_p - 68, ["90 LB/YD RAIL", "44.64 KG PER METRE"], size=9.5)
    s.leader(cx_p - 10, cy_p + 42, cx_p - 65, cy_p + 86, "75 x 40 CHANNEL* (PRINTED 75x10)", align="end", flag=True, size=9.5)
    s.view_title(cx_p, cy_p + 114, "CROSS-SECTION AT SPLICE")

    # 4. Notes, Flag Box & Title Block
    s.draw_notes(630, 1020, 445, "NOTES:", [
        "1. ARRANGEMENT SHOWN IS TENTATIVE ONLY.",
        "2. LENGTH OF EXTENSION MAY BE ADJUSTED TO SUIT REQUIREMENT.",
        "3. NO DEVIATION PERMISSIBLE.",
        "4. THIS DRG. REPRODUCED FROM DRG. NO. RE/HT/49 DT. 10.10.75 WITH REVISIONS."
    ], font_size=9.8)
    s.draw_flag_box(60, 1280, 565, flags)

    s.draw_title_block(w=430, h=175)
    s.save("SVG/037_RE-HT-49.svg")

    save_json(37, {
        "page": 37,
        "index_sl": "37",
        "drg_no": "RE/HT/49",
        "title": "GENERAL ARRANGEMENT OF EXTENSION OF RAIL POLE UP TO A HEIGHT OF 4.00 M.",
        "index_title": "Extension of Rail Pole Upto 4.00 M",
        "scale": "N.T.S.",
        "units": "m / mm (mixed)",
        "date": "23.7.90",
        "reproduced_from": "RE/HT/49 DT. 10.10.75 WITH REVISIONS",
        "source_jpg": "JPEG/Microsoft Word - drawing._017.jpg",
        "svg_file": "SVG/037_RE-HT-49.svg",
        "bom_type": "Derived",
        "bom_items": [
            {"mark_no": "1", "item_name": "M.S. Channel Extension Posts", "specification": "75 x 40 mm ISMC 75 channel, 5.20 m total length (4.00 m extension + 1.20 m splice overlap)", "material": "Mild Steel", "qty": "2", "unit": "Nos.", "ref_drg": "RE/HT/49", "bom_source": "Derived from Drawing"},
            {"mark_no": "2", "item_name": "Welded M.S. Flat Battens", "specification": "65 x 6 mm M.S. flat (3.1 kg/m), welded at 0.50 m c/c across 4.00 m extension (9 pairs)", "material": "Mild Steel", "qty": "18 (9 pairs)", "unit": "Nos.", "ref_drg": "RE/HT/49", "bom_source": "Derived from Drawing"},
            {"mark_no": "3", "item_name": "Splice Bolts & Nuts", "specification": "24 mm dia M.S. bolts in 26 mm dia holes, spaced at 0.24 m (240 mm) pitch over 1.20 m overlap", "material": "Mild Steel", "qty": "4", "unit": "Nos.", "ref_drg": "RE/HT/49", "bom_source": "Derived from Drawing"},
            {"mark_no": "4", "item_name": "Existing Rail Pole", "specification": "90 lb/yd (44.64 kg/m) flat-bottom railway rail", "material": "Rail Steel", "qty": "1 (existing)", "unit": "No.", "ref_drg": "RE/HT/50", "bom_source": "Derived from Drawing"}
        ],
        "inconsistencies": flags,
        "notes": [
            "1. Arrangement shown is tentative only.",
            "2. Length of extension may be adjusted to suit requirement.",
            "3. No deviation permissible.",
            "4. Reproduced from Drg. No. RE/HT/49 dt. 10.10.75 with revisions."
        ]
    })


def main():
    gen_page_032()
    gen_page_033()
    gen_page_034()
    gen_page_035()
    gen_page_036()
    gen_page_037()
    print("Generated SVGs and JSONs for Pages 32 to 37 successfully.")


if __name__ == "__main__":
    main()
