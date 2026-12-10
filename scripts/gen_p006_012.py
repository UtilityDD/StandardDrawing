"""Generate clean CAD SVGs, BOM JSONs, and Consistency Flags for Pages 6 to 12."""
from __future__ import annotations
import json
import math
import os
import sys
import textwrap

sys.path.insert(0, os.path.dirname(__file__))
from cad_svg import CadSheet


def save_json(page: int, data: dict) -> None:
    os.makedirs("data", exist_ok=True)
    with open(f"data/page_{page:03d}.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def draw_grouped_table(
    s: CadSheet,
    x: float,
    y: float,
    col_widths: list[float],
    header_groups: list[tuple[str, int, int]],
    sub_headers: list[str],
    rows: list[list[str]],
    title: str | None = None,
    font_size: float = 9.5,
    header_size: float = 9.2,
    pad_x: float = 4,
    pad_y: float = 4,
    aligns: list[str] | None = None,
    sub_header_tier2: dict[int, str] | None = None,
) -> float:
    """Render an engineering schedule table with merged top-level column groups.

    header_groups: list of (label, start_col_idx, span_count).
    If a group spans 1 column and sub_headers[start_col_idx] == "", it merges vertically across header tiers.
    """
    total_w = sum(col_widths)
    cur_y = y
    if title:
        s.text(x, cur_y - 6, title, size=11.5, weight="700", underline=True)

    # Calculate col x-offsets
    col_x = [x]
    for w in col_widths[:-1]:
        col_x.append(col_x[-1] + w)

    # Determine tier heights
    # Tier 1: group labels (only for multi-col or split-tier cols)
    t1_wrapped: list[tuple[str, int, int, list[str]]] = []
    max_t1_lines = 1
    for lbl, c0, span in header_groups:
        gw = sum(col_widths[c0 : c0 + span])
        chars = max(4, int((gw - 2 * pad_x) / (header_size * 0.54)))
        wlines = []
        for seg in lbl.split("\n"):
            wlines.extend(textwrap.wrap(seg, width=chars) or [""])
        t1_wrapped.append((lbl, c0, span, wlines))
        if span > 1 or sub_headers[c0]:
            max_t1_lines = max(max_t1_lines, len(wlines))

    t2_wrapped: list[list[str]] = []
    max_t2_lines = 1
    for i, sh in enumerate(sub_headers):
        chars = max(3, int((col_widths[i] - 2 * pad_x) / (header_size * 0.54)))
        wlines = []
        for seg in sh.split("\n"):
            wlines.extend(textwrap.wrap(seg, width=chars) or [""])
        t2_wrapped.append(wlines)
        max_t2_lines = max(max_t2_lines, len(wlines))

    has_t3 = bool(sub_header_tier2)
    t1_h = max_t1_lines * (header_size + 2.5) + 2 * pad_y
    t2_h = max_t2_lines * (header_size + 2.5) + 2 * pad_y
    t3_h = (header_size + 2.5 + 2 * pad_y) if has_t3 else 0
    total_hh = t1_h + t2_h + t3_h

    s.rect(x, cur_y, total_w, total_hh, cls="outline", fill="#f1f5f9")

    # Draw Tier 1 groups
    for idx, (lbl, c0, span, wlines) in enumerate(t1_wrapped):
        gx = col_x[c0]
        gw = sum(col_widths[c0 : c0 + span])
        if c0 > 0:
            s.line(gx, cur_y, gx, cur_y + total_hh, cls="thin")
        merged_full = span == 1 and not sub_headers[c0] and (not sub_header_tier2 or c0 not in sub_header_tier2)
        if not merged_full:
            s.line(gx, cur_y + t1_h, gx + gw, cur_y + t1_h, cls="thin")
            box_h = t1_h
        else:
            box_h = total_hh
        block_h = len(wlines) * (header_size + 2.5)
        start_ty = cur_y + (box_h - block_h) / 2 + header_size - 1
        for li, ln in enumerate(wlines):
            s.text(gx + gw / 2, start_ty + li * (header_size + 2.5), ln, size=header_size, anchor="middle", weight="700")

        # Draw internal sub-column lines and Tier 2 / Tier 3 labels
        if span > 1 or sub_headers[c0]:
            for ci in range(c0, c0 + span):
                cx = col_x[ci]
                cw = col_widths[ci]
                if ci > c0:
                    s.line(cx, cur_y + t1_h, cx, cur_y + total_hh, cls="thin")
                if sub_headers[ci]:
                    w2 = t2_wrapped[ci]
                    has_sub3 = sub_header_tier2 and ci in sub_header_tier2
                    b2_h = t2_h if (has_t3 and has_sub3) else (t2_h + t3_h)
                    if has_sub3:
                        s.line(cx, cur_y + t1_h + t2_h, cx + cw, cur_y + t1_h + t2_h, cls="thin")
                        s.text(
                            cx + cw / 2,
                            cur_y + t1_h + t2_h + t3_h / 2 + header_size * 0.35,
                            sub_header_tier2[ci],
                            size=header_size - 0.5,
                            anchor="middle",
                            weight="700",
                        )
                    bl2 = len(w2) * (header_size + 2.5)
                    st2 = cur_y + t1_h + (b2_h - bl2) / 2 + header_size - 1
                    for li, ln in enumerate(w2):
                        s.text(cx + cw / 2, st2 + li * (header_size + 2.5), ln, size=header_size - 0.2, anchor="middle", weight="700")

    cur_y += total_hh

    # Data rows
    for r_idx, row in enumerate(rows):
        wrapped_c = []
        max_lines = 1
        for i in range(len(col_widths)):
            val = str(row[i]) if i < len(row) else ""
            chars = max(3, int((col_widths[i] - 2 * pad_x) / (font_size * 0.54)))
            wlines = []
            for seg in val.split("\n"):
                wlines.extend(textwrap.wrap(seg, width=chars) or [""])
            wrapped_c.append(wlines)
            max_lines = max(max_lines, len(wlines))
        rh = max_lines * (font_size + 2.8) + 2 * pad_y
        bg = "#ffffff" if r_idx % 2 == 0 else "#f8fafc"
        s.rect(x, cur_y, total_w, rh, cls="thin", fill=bg)
        for i, wlines in enumerate(wrapped_c):
            cx = col_x[i]
            if i > 0:
                s.line(cx, cur_y, cx, cur_y + rh, cls="thin")
            al = aligns[i] if aligns and i < len(aligns) else "middle"
            tx = cx + col_widths[i] / 2 if al == "middle" else (cx + col_widths[i] - pad_x if al == "end" else cx + pad_x)
            block_h = len(wlines) * (font_size + 2.8)
            st_y = cur_y + (rh - block_h) / 2 + font_size - 1
            for li, ln in enumerate(wlines):
                is_flag = "*" in ln
                s.text(
                    tx,
                    st_y + li * (font_size + 2.8),
                    ln,
                    size=font_size,
                    anchor=al,
                    weight="700" if is_flag else "normal",
                    fill="#b45309" if is_flag else "#0f172a",
                )
        cur_y += rh

    s.rect(x, y, total_w, cur_y - y, cls="outline", fill="none")
    return cur_y


def draw_porcelain_tube(s: CadSheet, cx: float, cy: float, length: float, width: float, vertical: bool = True) -> None:
    """Draw a porcelain tube sleeve around a guard wire."""
    if vertical:
        s.rect(cx - width / 2, cy - length / 2, width, length, cls="outline", fill="#f8fafc", rx=2)
    else:
        s.rect(cx - length / 2, cy - width / 2, length, width, cls="outline", fill="#f8fafc", rx=2)


def draw_helix_wire(s: CadSheet, x1: float, y1: float, x2: float, y2: float, amp: float = 5.5, turns: int = 8, cls: str = "outline") -> None:
    """Draw schematic helical wire/binding coil between (x1, y1) and (x2, y2)."""
    dx = x2 - x1
    dy = y2 - y1
    L = math.hypot(dx, dy)
    if L < 1e-3:
        return
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    pts = [(x1, y1)]
    steps = turns * 4
    for i in range(1, steps):
        t = i / steps
        ang = t * turns * 2 * math.pi
        off = math.sin(ang) * amp
        pts.append((x1 + dx * t + nx * off, y1 + dy * t + ny * off))
    pts.append((x2, y2))
    s.poly(pts, cls=cls, fill="none", closed=False)


# =============================================================================
# PAGE 6: RE/LF/17 - Safety Device for Medium Voltage Distribution Line
# =============================================================================
def gen_page_006():
    flags = [
        {
            "id": "INC-006-1",
            "category": "Dimension Conflict",
            "severity": "High",
            "summary": "In Horizontal Configuration, gap between adjacent guard frames is labeled '15' cm at top (22.5 + 15 = 37.5 cm phase pitch) but '10' cm at bottom (22.5 + 10 = 32.5 cm != 37.5 cm).",
            "printed": "Top gap = 15 cm; Bottom gap = 10 cm",
            "corrected": "15 cm gap (22.5 + 15 = 37.5 cm pitch).",
            "action_in_svg": "Modeled 37.5 cm phase pitch with 22.5 cm frame and 15 cm gap; flagged conflicting 10 cm."
        },
        {
            "id": "INC-006-2",
            "category": "Dimension / Pitch Conflict",
            "severity": "High",
            "summary": "Horizontal detail labels gap from right edge of 3rd phase frame to Neutral as '15' cm (yielding 11.25 + 15 = 26.25 cm pitch), conflicting with uniform 37.5 cm pitch shown in G.A. view.",
            "printed": "Right end to Neutral = 15 cm (26.25 cm c/c)",
            "corrected": "26.25 cm clear gap (37.5 - 11.25 = 26.25 cm) for 37.5 cm c/c pitch.",
            "action_in_svg": "Drawn to uniform 37.5 cm c/c spacing and flagged 26.25 cm clear gap."
        },
        {
            "id": "INC-006-3",
            "category": "Legibility / Wire Gauge",
            "severity": "Medium",
            "summary": "Vertical guard wire detail callout appears as '3 SWG G.I. WIRE' due to smudged '8', whereas Horizontal Configuration clearly specifies '8 SWG G.I. WIRE' (standard guard wire).",
            "printed": "3 SWG G.I. WIRE (Vertical Detail)",
            "corrected": "8 SWG G.I. WIRE (4.06 mm dia).",
            "action_in_svg": "Standardized guard wire callout to 8 SWG G.I. WIRE across all views."
        },
        {
            "id": "INC-006-4",
            "category": "Title vs Index & Label Typo",
            "severity": "Low",
            "summary": "Index Sl. 6 lists 'Safety Device for M & LV Line' while Title Block omits L.V. ('MEDIUM VOLTAGE DISTRIBUTION LINE'). Perspective view prints 'C1. REEL' instead of 'C.I. REEL' / Reel Insulator.",
            "printed": "M & LV (Index) vs MEDIUM VOLTAGE (Sheet); C1. REEL",
            "corrected": "MEDIUM & LOW VOLTAGE; REEL INSULATOR (C.I. REEL).",
            "action_in_svg": "Noted M & LV applicability and clarified Reel Insulator label."
        },
    ]

    s = CadSheet(
        page_no=6,
        drg_no="RE/LF/17",
        title="GENERAL ARRANGEMENT OF SAFETY DEVICE FOR MEDIUM VOLTAGE DISTRIBUTION LINE",
        scale="N.T.S.",
        date="10-6-90",
        units="ALL DIMENSIONS ARE IN C.M. UNLESS OTHERWISE MENTIONED.",
        orientation="landscape",
        dept="R.E. HQ.",
        approved_by="D.E. TECH.",
        reproduced_from="THIS DRG. REPRODUCED FROM DRG. NO. RE/LF/17 DATED 1.7.72. WITH REVISIONS."
    )

    # --- LEFT: VERTICAL CONFIGURATION ---
    s.view_title(395, 72, "VERTICAL CONFIGURATION")

    # Pole & Shackle Insulators (1 cm = 3.6 px for vertical G.A. pole)
    px = 200
    sc_v = 3.6
    y_cap = 155
    y_N = y_cap + 5 * sc_v          # 5 cm below cap
    y_R = y_N + 25 * sc_v           # 25 cm
    y_Y = y_R + 25 * sc_v           # 25 cm
    y_B = y_Y + 25 * sc_v           # 25 cm
    y_pole_bot = y_B + 85

    # Pole body
    s.rect(px - 8, y_cap, 16, y_pole_bot - y_cap, cls="outline", fill="#e2e8f0")
    s.rect(px - 10, y_cap - 5, 20, 6, cls="outline", fill="#cbd5e1")
    s.line(px, y_cap - 28, px, y_pole_bot + 16, cls="center")
    s.draw_break_line(px - 14, px + 14, y_pole_bot, amp=4)

    # Spool/Shackle insulators on pole at N, R, Y, B
    for idx_w, (yw, lbl) in enumerate([(y_N, "N"), (y_R, "R"), (y_Y, "Y"), (y_B, "B")]):
        s.line(px - 22, yw, px + 36, yw, cls="center")
        if idx_w == 0:
            # Top neutral spool
            s.rect(px + 8, yw - 9, 14, 18, cls="outline", fill="#f8fafc", rx=3)
        else:
            # U-bracket & shackle reel
            s.rect(px - 14, yw - 5, 6, 10, cls="outline", fill="#cbd5e1")
            s.path(f"M {px + 8},{yw - 9} L {px + 26},{yw - 9} L {px + 26},{yw + 9} L {px + 8},{yw + 9}", cls="outline", fill="none")
            s.rect(px + 12, yw - 7, 10, 14, cls="outline", fill="#f8fafc", rx=2)

    # Conductors sloping gently down-right (dx=260 -> dy=+42)
    gx_off = 155  # 100 cm scaled schematically from pole to guard assembly
    slope = 42.0 / 260.0
    for yw, lbl in [(y_N, "N"), (y_R, "R"), (y_Y, "Y"), (y_B, "B")]:
        x_end = px + 280
        y_end = yw + (x_end - (px + 18)) * slope
        s.line(px + 18, yw, x_end, y_end, cls="outline")
        s.text(x_end + 8, y_end + 4, lbl, size=11, weight="700")

    # Safety Guard Loop at x = px + gx_off
    gx = px + gx_off
    gy_N = y_N + (gx - (px + 18)) * slope
    gy_R = y_R + (gx - (px + 18)) * slope
    gy_Y = y_Y + (gx - (px + 18)) * slope
    gy_B = y_B + (gx - (px + 18)) * slope

    # Vertical wire loop (2 closely spaced legs)
    s.line(gx, gy_N - 12, gx, gy_B + 28, cls="center")
    s.path(f"M {gx - 4},{gy_N + 42} L {gx},{gy_N + 4} L {gx + 4},{gy_N + 42} L {gx + 4},{gy_B + 26} L {gx - 4},{gy_B + 26} Z", cls="outline", fill="#ffffff")
    # 3 Porcelain tubes at R, Y, B
    for gy_p in (gy_R, gy_Y, gy_B):
        draw_porcelain_tube(s, gx - 4, gy_p, 40, 6, vertical=True)
        draw_porcelain_tube(s, gx + 4, gy_p, 40, 6, vertical=True)
        s.line(gx - 12, gy_p + 20, gx + 12, gy_p + 20, cls="outline")
    # Binding coils on Neutral
    draw_helix_wire(s, gx + 12, gy_N + 2, gx + 36, gy_N + 6, amp=3, turns=4, cls="thin")

    # Dimensions on Vertical Config
    s.dim_v(px - 22, y_cap, y_N, "5", side="left", offset=24, rotate_text=False)
    s.dim_v(px - 22, y_N, y_R, "25", side="left", offset=24)
    s.dim_v(px - 22, y_R, y_Y, "25", side="left", offset=24)
    s.dim_v(px - 22, y_Y, y_B, "25", side="left", offset=24)
    s.dim_h(px, gx, y_cap - 18, "100", side="top", offset=16, ext_y1=y_cap, ext_y2=gy_N)
    s.leader(gx + 24, gy_N + 4, gx + 68, gy_N - 22, "USE 22 SWG G.I. WIRE FOR BINDING.")
    s.leader(gx + 5, gy_B + 12, gx + 55, gy_B + 58, ["PORCELAIN TUBE", "O.D. 20 mm, I.D. 13 mm"])

    # --- CENTER: ENLARGED DETAIL OF VERTICAL GUARD LOOP ---
    dx_c = 580
    sc_d = 3.2
    y_dn = 395
    y_dr = y_dn + 25 * sc_d
    y_dy = y_dr + 25 * sc_d
    y_db = y_dy + 25 * sc_d
    y_dtail = y_db + 7.5 * sc_d
    w_loop = 5 * sc_d     # 16 px (5 cm)
    w_hook = 15 * sc_d    # 48 px (7.5 + 7.5 = 15 cm)
    tube_l = 15 * sc_d    # 48 px (15 cm)

    # Top hook & loop
    s.path(
        f"M {dx_c - w_hook/2},{y_dn + 5} L {dx_c - w_hook/2},{y_dn} L {dx_c + w_hook/2},{y_dn} L {dx_c + w_hook/2},{y_dn + 5}",
        cls="outline", fill="none"
    )
    s.path(
        f"M {dx_c - w_loop/2},{y_dn + 24} L {dx_c},{y_dn} L {dx_c + w_loop/2},{y_dn + 24} "
        f"L {dx_c + w_loop/2},{y_dtail} L {dx_c - w_loop/2},{y_dtail} Z",
        cls="outline", fill="#ffffff"
    )
    s.line(dx_c, y_dn - 18, dx_c, y_dtail + 18, cls="center")

    for gy_p in (y_dr, y_dy, y_db):
        s.centerline_cross(dx_c, gy_p, 24, 10)
        draw_porcelain_tube(s, dx_c - w_loop / 2, gy_p, tube_l, 7, vertical=True)
        draw_porcelain_tube(s, dx_c + w_loop / 2, gy_p, tube_l, 7, vertical=True)
        s.line(dx_c - w_loop / 2 - 8, gy_p + tube_l / 2 + 2, dx_c + w_loop / 2 + 8, gy_p + tube_l / 2 + 2, cls="outline")

    s.dim_h(dx_c - w_hook / 2, dx_c, y_dn, "7.5", side="top", offset=16)
    s.dim_h(dx_c, dx_c + w_hook / 2, y_dn, "7.5", side="top", offset=16)
    s.dim_h(dx_c - w_loop / 2, dx_c + w_loop / 2, y_dtail, "5", side="bottom", offset=18)
    s.dim_v(dx_c - 30, y_dn, y_dr, "25", side="left", offset=22, ext_x1=dx_c - w_hook / 2, ext_x2=dx_c - 15)
    s.dim_v(dx_c - 30, y_dr, y_dy, "25", side="left", offset=22, ext_x1=dx_c - 15, ext_x2=dx_c - 15)
    s.dim_v(dx_c - 30, y_dy, y_db, "25", side="left", offset=22, ext_x1=dx_c - 15, ext_x2=dx_c - 15)
    s.dim_v(dx_c - 30, y_db, y_dtail, "7.5", side="left", offset=22, ext_x1=dx_c - 15, ext_x2=dx_c - w_loop / 2)
    s.dim_v(dx_c + w_loop / 2 + 8, y_dr - tube_l / 2, y_dr + tube_l / 2, "15", side="right", offset=18, rotate_text=False)

    s.leader(dx_c + w_hook / 2, y_dn, dx_c + 48, y_dn - 14, "NEUTRAL CONDUCTOR")
    s.leader(dx_c + w_loop / 2, y_dr + 38, dx_c + 52, y_dr + 38, "8 SWG G.I. WIRE *", flag=True)
    s.leader(dx_c - 6, y_dy, dx_c - 65, y_dy + 12, "PHASE CONDUCTORS", align="end")
    s.leader(dx_c + w_loop / 2 + 4, y_db, dx_c + 52, y_db + 26, ["PORCELAIN TUBE", "O.D. 20 mm, I.D. 13 mm"])

    # --- RIGHT: HORIZONTAL CONFIGURATION ---
    s.view_title(1160, 72, "HORIZONTAL CONFIGURATION")

    # Enlarged Horizontal Guard Detail (1 cm = 4.2 px)
    sc_h = 4.2
    pitch_h = 37.5 * sc_h   # 157.5 px
    frame_w = 22.5 * sc_h   # 94.5 px
    frame_h = 20.0 * sc_h   # 84 px
    gap_h = 15.0 * sc_h     # 63 px
    tube_len_h = 15.0 * sc_h  # 63 px

    hx_0 = 900  # Center of first phase conductor (B)
    hy_top = 185
    hx_list = [hx_0, hx_0 + pitch_h, hx_0 + 2 * pitch_h, hx_0 + 3 * pitch_h]  # B, Y, R, N

    # Draw 3 phase U-frames (each centered on hx_list[0..2])
    for i in range(3):
        cx_f = hx_list[i]
        s.rect(cx_f - frame_w / 2, hy_top, frame_w, frame_h, cls="outline", fill="none")
        draw_porcelain_tube(s, cx_f, hy_top, tube_len_h, 8, vertical=False)
        s.centerline_cross(cx_f, hy_top + 14, 10, 10)

    # Connecting 8 SWG wire + 22 SWG binding between frames and out to Neutral
    for i in range(2):
        x_a = hx_list[i] + frame_w / 2
        x_b = hx_list[i + 1] - frame_w / 2
        s.line(x_a, hy_top, x_b, hy_top, cls="outline")
        draw_helix_wire(s, x_a + 12, hy_top, x_b - 12, hy_top, amp=3, turns=5, cls="thin")

    # Right end to Neutral (corrected 26.25 cm clear gap so center-to-N = 37.5 cm)
    x_f3_r = hx_list[2] + frame_w / 2
    x_N = hx_list[3]
    s.line(x_f3_r, hy_top, x_N, hy_top, cls="outline")
    draw_helix_wire(s, x_f3_r + 16, hy_top, x_N - 4, hy_top, amp=3, turns=9, cls="thin")
    s.circle(x_N, hy_top, 3.5, cls="outline", fill="#0f172a")

    # Dimensions on Horizontal Detail
    s.dim_h(hx_list[0] - frame_w / 2, hx_list[0] + frame_w / 2, hy_top, "22.5", side="top", offset=22)
    s.dim_h(hx_list[0] + frame_w / 2, hx_list[1] - frame_w / 2, hy_top, "15", side="top", offset=22, flag=True)
    s.dim_h(hx_list[1] + frame_w / 2, hx_list[2], hy_top, "26.25", side="top", offset=22)
    s.dim_h(hx_list[2] + frame_w / 2, x_N, hy_top, "26.25 * (37.5 c/c)", side="top", offset=22, flag=True)
    s.dim_v(hx_list[0] - frame_w / 2, hy_top, hy_top + frame_h, "20", side="left", offset=20)
    s.dim_h(hx_list[0] + frame_w / 2, hx_list[1] - frame_w / 2, hy_top + frame_h, "15 * (NOT 10)", side="bottom", offset=18, flag=True)

    s.leader(hx_list[0] - tube_len_h / 2, hy_top - 4, hx_list[0] - 85, hy_top - 40, ["PORCELAIN TUBE", "O.D. 20 mm, I.D. 13 mm"], align="end")
    s.leader(hx_list[1] + frame_w / 2 + 24, hy_top - 2, hx_list[1] + 40, hy_top - 52, "22 SWG G.I. WIRE BINDING.")
    s.leader(hx_list[0] - 10, hy_top + frame_h, hx_list[0] - 60, hy_top + frame_h + 32, "8 SWG G.I. WIRE", align="end")
    s.leader(hx_list[1], hy_top + 18, hx_list[1] + 55, hy_top + frame_h + 36, "PHASE CONDUCTORS")
    s.leader(x_N, hy_top + 4, x_N + 28, hy_top + 38, "NEUTRAL CONDUCTOR")

    # --- BOTTOM-RIGHT: HORIZONTAL G.A. PERSPECTIVE VIEW ---
    px_h = 1140
    py_arm = 580
    # Pole & horizontal cross-arm
    s.rect(px_h - 8, py_arm - 15, 16, 125, cls="outline", fill="#e2e8f0")
    s.draw_break_line(px_h - 14, px_h + 14, py_arm + 110, amp=4)
    s.rect(px_h - 125, py_arm, 250, 12, cls="outline", fill="#cbd5e1")
    # 4 Insulators on cross-arm (B, Y, R, N) at equal spacing
    ins_xs = [px_h - 105, px_h - 35, px_h + 35, px_h + 105]
    lbls_h = ["B", "Y", "R", "N"]
    # Conductors run up-left at an angle (dx = -170, dy = -160)
    dx_span, dy_span = -170, -160
    guard_t = 0.65  # 100 cm from arm along span
    for ix, lbl in zip(ins_xs, lbls_h):
        s.poly([(ix - 7, py_arm), (ix - 4, py_arm - 16), (ix + 4, py_arm - 16), (ix + 7, py_arm)], cls="outline", fill="#f8fafc")
        wx0, wy0 = ix, py_arm - 16
        wx1, wy1 = wx0 + dx_span, wy0 + dy_span
        s.line(wx0, wy0, wx1, wy1, cls="outline")
        s.text(wx1 - 8, wy1 - 6, lbl, size=10.5, anchor="middle", weight="700")

    # Safety guard at t = guard_t along span
    gx_pts = [(ix + dx_span * guard_t, py_arm - 16 + dy_span * guard_t) for ix in ins_xs]
    for i in range(3):
        cx_g, cy_g = gx_pts[i]
        draw_porcelain_tube(s, cx_g, cy_g, 24, 7, vertical=False)
        s.poly([(cx_g - 15, cy_g), (cx_g - 15, cy_g + 14), (cx_g + 15, cy_g + 14), (cx_g + 15, cy_g)], cls="outline", fill="none")
    s.line(gx_pts[0][0] + 15, gx_pts[0][1], gx_pts[3][0], gx_pts[3][1], cls="outline")
    draw_helix_wire(s, gx_pts[2][0] + 18, gx_pts[2][1], gx_pts[3][0], gx_pts[3][1], amp=2.5, turns=4, cls="thin")
    # 15 cm binding along Neutral wire
    nx0, ny0 = gx_pts[3]
    nx_end = nx0 - dx_span * 0.14
    ny_end = ny0 - dy_span * 0.14
    draw_helix_wire(s, nx0, ny0, nx_end, ny_end, amp=3, turns=5, cls="thin")

    # Pitch dimensions (37.5 | 37.5 | 37.5) along top span
    y_dim_p = py_arm - 16 + dy_span * 0.86
    for i in range(3):
        x_a = ins_xs[i] + dx_span * 0.86
        x_b = ins_xs[i + 1] + dx_span * 0.86
        s.dim_h(x_a, x_b, y_dim_p, "37.5", side="top", offset=12)

    # 100 cm & 15 cm angled dimension along Neutral
    s.line(ins_xs[3] + 10, py_arm - 16, ins_xs[3] + 55, py_arm - 16 - 42, cls="ext-line")
    s.line(nx0 + 6, ny0, nx0 + 55, ny0 - 42, cls="ext-line")
    s.line(nx_end + 6, ny_end, nx_end + 32, ny_end - 24, cls="ext-line")
    s.add(f'<line x1="{ins_xs[3]+48}" y1="{py_arm-16-35}" x2="{nx0+48}" y2="{ny0-35}" class="dim-line" marker-start="url(#arrow-start)" marker-end="url(#arrow-end)"/>')
    s.text((ins_xs[3] + nx0) / 2 + 56, (py_arm - 16 + ny0) / 2 - 36, "100", size=10.5, weight="600")
    s.add(f'<line x1="{nx_end+26}" y1="{ny_end-19}" x2="{nx0+26}" y2="{ny0-19}" class="dim-line" marker-start="url(#arrow-start)" marker-end="url(#arrow-end)"/>')
    s.text((nx_end + nx0) / 2 + 30, (ny_end + ny0) / 2 - 18, "15", size=10, weight="600")

    s.leader(nx0 + 8, ny0 - 8, nx0 + 55, ny0 - 48, ["22 SWG G.I. WIRE", "FOR BINDING."])
    s.leader(ins_xs[3] + 6, py_arm - 6, ins_xs[3] + 62, py_arm + 22, "REEL INSULATOR (PRINTED: C1. REEL)", flag=True)

    # --- BOTTOM: NOTES, FLAG BOX, TITLE BLOCK ---
    s.draw_notes(60, 825, 490, "NOTES:", [
        "1. THE TURNS OF BINDING SHALL BE AS CLOSE AS POSSIBLE.",
        "2. SAFETY DEVICES SHOWN ARE FOR MULTIPLE EARTHED NEUTRAL SYSTEM.",
        "3. THIS DRG. REPRODUCED FROM DRG. NO. RE/LF/17 DATED 1.7.72 WITH REVISIONS.",
        "4. APPLICABLE FOR MEDIUM & LOW VOLTAGE (M & LV) DISTRIBUTION LINES."
    ], font_size=10)
    s.draw_flag_box(580, 740, 520, flags)
    s.draw_title_block(w=440, h=175)
    s.save("SVG/006_RE-LF-17.svg")

    save_json(6, {
        "page": 6,
        "index_sl": "6",
        "drg_no": "RE/LF/17",
        "title": "GENERAL ARRANGEMENT OF SAFETY DEVICE FOR MEDIUM VOLTAGE DISTRIBUTION LINE",
        "index_title": "Safety Device for M & LV Line",
        "scale": "N.T.S.",
        "units": "cm (porcelain tube in mm)",
        "date": "10-6-90",
        "reproduced_from": "RE/LF/17 DATED 1.7.72 WITH REVISIONS",
        "source_jpg": "JPEG/Microsoft Word - drawing._025.jpg",
        "svg_file": "SVG/006_RE-LF-17.svg",
        "bom_type": "Derived",
        "bom_items": [
            {"mark_no": "1", "item_name": "Safety Guard Wire", "specification": "8 SWG G.I. wire formed into loop (22.5x20 cm per phase horizontal, or 5 cm x 82.5 cm vertical)", "material": "Galvanised Iron (8 SWG)", "qty": "1", "unit": "Assy.", "ref_drg": "RE/LF/17", "bom_source": "Derived from Drawing"},
            {"mark_no": "2", "item_name": "Porcelain Insulating Tube", "specification": "O.D. 20 mm, I.D. 13 mm, 15 cm long", "material": "Glazed Porcelain", "qty": "3 (Horiz) / 6 (Vert)", "unit": "Nos.", "ref_drg": "RE/LF/17", "bom_source": "Derived from Drawing"},
            {"mark_no": "3", "item_name": "Binding Wire", "specification": "22 SWG G.I. wire (15 cm close-wound turns on neutral conductor & loop joints)", "material": "Galvanised Iron (22 SWG)", "qty": "As reqd.", "unit": "Lot", "ref_drg": "RE/LF/17", "bom_source": "Derived from Drawing"},
            {"mark_no": "4", "item_name": "Neutral Reel / Shackle Insulator", "specification": "L.T. Reel Insulator (printed 'C1. REEL') for Neutral conductor support", "material": "Porcelain & G.I./C.I.", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/17", "bom_source": "Derived from Drawing"}
        ],
        "inconsistencies": flags,
        "notes": [
            "The turns of binding shall be as close as possible.",
            "Safety devices shown are for Multiple Earthed Neutral system.",
            "Reproduced from Drg. No. RE/LF/17 dated 1.7.72 with revisions."
        ]
    })


# =============================================================================
# PAGE 7: RE/LF/18 - Arrangement of Binding of Stay Wire
# =============================================================================
def gen_page_007():
    flags = [
        {
            "id": "INC-007-1",
            "category": "Decimal / Unit Typo",
            "severity": "High",
            "summary": "Both diagram captions print '16 INCH (4.064 MM) DIA.' instead of '0.16 INCH (4.064 MM) DIA.' (8 SWG strand).",
            "printed": "7-STRAND 16 INCH (4.064 MM) DIA.",
            "corrected": "7-STRAND 0.16 INCH (4.064 MM) DIA.",
            "action_in_svg": "Corrected both diagram captions to 0.16 INCH (4.064 MM) and flagged."
        },
        {
            "id": "INC-007-2",
            "category": "Table Summation Error",
            "severity": "High",
            "summary": "In Row 3 (7/12 SWG stay wire), step turns are 15 + 14 + 13 + 12 + 12 + 11 + 10 = 87 turns (87 x 0.104\" = 9.05\" ~ 9\"), whereas Total No. of Turns prints '84' (84 x 0.104\" = 8.74\").",
            "printed": "7/12 Total Turns = 84",
            "corrected": "7/12 Total Turns = 87",
            "action_in_svg": "Corrected Total No. of Turns for 7/12 to 87 * in table and flagged."
        },
        {
            "id": "INC-007-3",
            "category": "Table Formatting / Typos",
            "severity": "Low",
            "summary": "Headers omit word spaces ('NO. OF TURNSINEACH STEP', 'TOTALSTAY BINDING LENGTH'); 7th step prints 'IN \"' or 'IN -' instead of 'IN 0 LOOSE WIRE' (main wire); Title prints 'STAY RODS' for stay thimble.",
            "printed": "TURNSINEACH STEP; TOTALSTAY BINDING; 6 LAPS IN \"",
            "corrected": "TURNS IN EACH STEP; TOTAL STAY BINDING LENGTH; 0 LOOSE (MAIN) WIRE",
            "action_in_svg": "Cleaned header spacing and clarified 7th step binding notation."
        },
    ]

    s = CadSheet(
        page_no=7,
        drg_no="RE/LF/18",
        title="ARRANGEMENT OF BINDING OF STAY WIRE IN STAY RODS & IN GUY INSULATOR",
        scale="N.T.S.",
        date="4.6.90",
        units="DIMENSIONS IN INCHES & MM (AS TABULATED).",
        orientation="landscape",
        dept="R.E. (H.Q.)",
        approved_by="D.E. (TECH)",
        reproduced_from="THIS DRG. IS REPRODUCED FROM DRG. NO. RE/LF/18. DT. 5.7.72 WITH REVISIONS."
    )

    # --- TOP DIAGRAM: STAY WIRE ON THIMBLE ---
    y1 = 122
    th_x = 555
    # Stay rod bow bar passing through thimble left
    s.rect(th_x - 75, y1 - 8, 40, 16, cls="outline", fill="#e2e8f0")
    # Tear-drop Thimble
    s.path(
        f"M {th_x + 48},{y1 - 24} L {th_x - 36},{y1 - 18} A 22,22 0 0 0 {th_x - 36},{y1 + 18} L {th_x + 48},{y1 + 24} Z",
        cls="outline", fill="#f8fafc"
    )
    s.path(
        f"M {th_x + 32},{y1 - 12} L {th_x - 30},{y1 - 10} A 10,10 0 0 0 {th_x - 30},{y1 + 10} L {th_x + 32},{y1 + 12} Z",
        cls="outline", fill="#ffffff"
    )
    # 7-strand wire wrapping thimble & extending right
    s.path(
        f"M {th_x + 48},{y1 - 24} L {th_x - 38},{y1 - 26} A 28,28 0 0 0 {th_x - 38},{y1 + 26} L {th_x + 48},{y1 + 24}",
        cls="outline-bold", fill="none"
    )
    # 7 binding steps extending from x=th_x+48 to x=th_x+360
    x_step0 = th_x + 48
    step_w = 42
    for i in range(7):
        sx = x_step0 + i * step_w
        h_s = 26 - i * 1.6
        s.rect(sx, y1 - h_s / 2, step_w, h_s, cls="outline", fill="#f8fafc")
        for t in range(4, step_w - 2, 6):
            s.line(sx + t, y1 - h_s / 2, sx + t - 1.5, y1 + h_s / 2, cls="thin")
        # Step bracket below
        s.line(sx + 2, y1 + h_s / 2 + 5, sx + step_w - 2, y1 + h_s / 2 + 5, cls="thin")
        lbl = ["1ST", "2ND", "3RD", "4TH", "5TH", "6TH", "7TH"][i]
        s.text(sx + step_w / 2, y1 + h_s / 2 + 17, f"{lbl}", size=8.5, anchor="middle", weight="600")
        s.text(sx + step_w / 2, y1 + h_s / 2 + 27, "STEP", size=8, anchor="middle")
    # Standing 7-strand wire continuing right
    x_w_end = x_step0 + 7 * step_w + 135
    s.rect(x_step0 + 7 * step_w, y1 - 6, 135, 12, cls="outline", fill="#e2e8f0")
    for wx in range(x_step0 + 7 * step_w + 8, x_w_end - 4, 11):
        s.line(wx, y1 - 6, wx + 8, y1 + 6, cls="thin")
    s.leader(x_w_end - 55, y1 - 6, x_w_end - 15, y1 - 36, "7-STRAND WIRE")
    s.text(790, y1 + 62, "MAKING OFF 7-STRAND 0.16* INCH (4.064 MM) DIA. STAY WIRE ON THIMBLE", size=11, anchor="middle", weight="700", fill="#b45309", underline=True)

    # --- MIDDLE DIAGRAM: STAY WIRE ON GUY INSULATOR ---
    y2 = 295
    ins_cx = 740
    # Porcelain Guy Insulator (egg/strain body)
    s.rect(ins_cx - 115, y2 - 46, 230, 92, cls="outline-bold", fill="#f8fafc", rx=16)
    s.rect(ins_cx - 95, y2 - 30, 190, 60, cls="hidden", rx=10)
    # Interlocking stay loops inside insulator
    s.line(ins_cx - 115, y2 + 12, ins_cx + 68, y2 - 14, cls="outline-bold")
    s.line(ins_cx - 68, y2 + 14, ins_cx + 115, y2 - 12, cls="outline-bold")
    s.circle(ins_cx - 72, y2, 11, cls="outline", fill="#ffffff")
    s.circle(ins_cx + 72, y2, 11, cls="outline", fill="#ffffff")

    # Left & Right 7-step bindings
    for side_dir in (-1, 1):
        bx0 = ins_cx + side_dir * 115
        for i in range(7):
            sx = bx0 + side_dir * (i * 42)
            x_left = sx if side_dir == 1 else sx - 42
            h_s = 26 - i * 1.6
            s.rect(x_left, y2 - h_s / 2, 42, h_s, cls="outline", fill="#f8fafc")
            for t in range(4, 40, 6):
                s.line(x_left + t, y2 - h_s / 2, x_left + t - 1.5, y2 + h_s / 2, cls="thin")
            if side_dir == -1:
                lbl = ["1ST", "2ND", "3RD", "4TH", "5TH", "6TH", "7TH"][i]
                s.line(x_left + 2, y2 + h_s / 2 + 5, x_left + 40, y2 + h_s / 2 + 5, cls="thin")
                s.text(x_left + 21, y2 + h_s / 2 + 17, lbl, size=8.5, anchor="middle", weight="600")
                s.text(x_left + 21, y2 + h_s / 2 + 27, "STEP", size=8, anchor="middle")
        # Continuing 7-strand wire
        wx_start = bx0 + side_dir * (7 * 42)
        wx_a = wx_start if side_dir == 1 else wx_start - 115
        s.rect(wx_a, y2 - 6, 115, 12, cls="outline", fill="#e2e8f0")
        for wx in range(int(wx_a) + 8, int(wx_a + 110), 11):
            s.line(wx, y2 - 6, wx + 8, y2 + 6, cls="thin")

    s.leader(ins_cx + 45, y2 - 46, ins_cx + 125, y2 - 72, "PORCELAIN GUY INSULATOR")
    s.leader(ins_cx - 115 - 7 * 42 - 70, y2 - 6, ins_cx - 115 - 7 * 42 - 90, y2 - 34, "7-STRAND WIRE", align="end")
    s.leader(ins_cx + 115 + 7 * 42 + 70, y2 - 6, ins_cx + 115 + 7 * 42 + 90, y2 - 34, "7-STRAND WIRE")
    s.text(790, y2 + 66, "MAKING OFF 7-STRAND 0.16* INCH (4.064 MM) DIA. STAY WIRE ON GUY INSULATOR", size=11, anchor="middle", weight="700", fill="#b45309", underline=True)

    # --- TABLE OF RECOMMENDED STAY BINDING ---
    s.text(790, 405, "NOTE :- ACTUAL NO. OF LAPS IN EACH STEP SHALL BE AS PER TABLE BELOW.", size=10.5, anchor="middle", weight="700")
    cols_p7 = [95, 72, 66, 72, 136, 136, 136, 136, 136, 136, 136, 94, 93]  # total = 1444
    groups_p7 = [
        ("SIZE OF STAY WIRE\nNO. x SWG OF EACH STRAND", 0, 1),
        ("NO. OF STRANDS", 1, 1),
        ("DIA. OF EACH STRAND", 2, 2),
        ("NO. OF TURNS IN EACH STEP", 4, 7),
        ("TOTAL STAY BINDING LENGTH", 11, 1),
        ("TOTAL NO. OF TURNS", 12, 1),
    ]
    subs_p7 = ["", "", "INCH", "MM.", "1ST STEP", "2ND STEP", "3RD STEP", "4TH STEP", "5TH STEP", "6TH STEP", "7TH STEP", "", ""]
    rows_p7 = [
        ["7/8", "7", "0.16", "4.064", "11 LAPS IN 6\nLOOSE WIRE", "10 LAPS IN 5\nLOOSE WIRE", "9 LAPS IN 4\nLOOSE WIRE", "8 LAPS IN 3\nLOOSE WIRE", "7 LAPS IN 2\nLOOSE WIRE", "6 LAPS IN 1\nLOOSE WIRE", "6 LAPS IN 0\nLOOSE WIRE", '9"', "57"],
        ["7/10", "7", "0.128", "3.251", "13 LAPS IN 6\nLOOSE WIRE", "12 LAPS IN 5\nLOOSE WIRE", "11 LAPS IN 4\nLOOSE WIRE", "10 LAPS IN 3\nLOOSE WIRE", "9 LAPS IN 2\nLOOSE WIRE", "8 LAPS IN 1\nLOOSE WIRE", "8 LAPS IN 0\nLOOSE WIRE", '9"', "71"],
        ["7/12", "7", "0.104", "2.642", "15 LAPS IN 6\nLOOSE WIRE", "14 LAPS IN 5\nLOOSE WIRE", "13 LAPS IN 4\nLOOSE WIRE", "12 LAPS IN 3\nLOOSE WIRE", "12 LAPS IN 2\nLOOSE WIRE", "11 LAPS IN 1\nLOOSE WIRE", "10 LAPS IN 0\nLOOSE WIRE", '9"', "87 *"],
        ["7/14", "7", "0.080", "2.032", "19 LAPS IN 6\nLOOSE WIRE", "18 LAPS IN 5\nLOOSE WIRE", "17 LAPS IN 4\nLOOSE WIRE", "16 LAPS IN 3\nLOOSE WIRE", "16 LAPS IN 2\nLOOSE WIRE", "14 LAPS IN 1\nLOOSE WIRE", "13 LAPS IN 0\nLOOSE WIRE", '9"', "113"],
    ]
    y_tbl_end = draw_grouped_table(
        s, 78, 438, cols_p7, groups_p7, subs_p7, rows_p7,
        title="TABLE OF RECOMMENDED STAY BINDING", font_size=9.5, header_size=9.0, pad_y=5
    )

    s.draw_flag_box(78, y_tbl_end + 18, 1010, flags)
    s.draw_title_block(w=440, h=175)
    s.save("SVG/007_RE-LF-18.svg")

    save_json(7, {
        "page": 7,
        "index_sl": "7",
        "drg_no": "RE/LF/18",
        "title": "ARRANGEMENT OF BINDING OF STAY WIRE IN STAY RODS & IN GUY INSULATOR",
        "index_title": "Binding of Stay-Wire",
        "scale": "N.T.S.",
        "units": "inch / mm",
        "date": "4.6.90",
        "reproduced_from": "RE/LF/18 DT. 5.7.72 WITH REVISIONS",
        "source_jpg": "JPEG/Microsoft Word - drawing._026.jpg",
        "svg_file": "SVG/007_RE-LF-18.svg",
        "bom_type": "Spec/Reference",
        "bom_items": [
            {"mark_no": "7/8", "item_name": "7/8 SWG Stay Wire Binding Spec", "specification": "7 strands x 0.16\" (4.064 mm), 57 turns (11+10+9+8+7+6+6), 9\" binding length", "material": "Galvanised Steel Wire", "qty": "As reqd.", "unit": "m / kg", "ref_drg": "RE/LF/18", "bom_source": "Spec/Reference Table"},
            {"mark_no": "7/10", "item_name": "7/10 SWG Stay Wire Binding Spec", "specification": "7 strands x 0.128\" (3.251 mm), 71 turns (13+12+11+10+9+8+8), 9\" binding length", "material": "Galvanised Steel Wire", "qty": "As reqd.", "unit": "m / kg", "ref_drg": "RE/LF/18", "bom_source": "Spec/Reference Table"},
            {"mark_no": "7/12", "item_name": "7/12 SWG Stay Wire Binding Spec", "specification": "7 strands x 0.104\" (2.642 mm), 87 turns corrected from 84 (15+14+13+12+12+11+10), 9\" binding length", "material": "Galvanised Steel Wire", "qty": "As reqd.", "unit": "m / kg", "ref_drg": "RE/LF/18", "bom_source": "Spec/Reference Table"},
            {"mark_no": "7/14", "item_name": "7/14 SWG Stay Wire Binding Spec", "specification": "7 strands x 0.080\" (2.032 mm), 113 turns (19+18+17+16+16+14+13), 9\" binding length", "material": "Galvanised Steel Wire", "qty": "As reqd.", "unit": "m / kg", "ref_drg": "RE/LF/18", "bom_source": "Spec/Reference Table"},
            {"mark_no": "Fig.1", "item_name": "Stay Wire Thimble", "specification": "Suited to 7-strand stay wire on stay rod bow", "material": "Galvanised M.S.", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/18", "bom_source": "Derived from Drawing"},
            {"mark_no": "Fig.2", "item_name": "Porcelain Guy Strain Insulator", "specification": "Egg-type porcelain guy insulator for interlocking stay wire loops", "material": "Glazed Porcelain", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/18", "bom_source": "Derived from Drawing"}
        ],
        "inconsistencies": flags,
        "notes": [
            "Actual number of laps in each step shall be as per Table of Recommended Stay Binding.",
            "Reproduced from Drg. No. RE/LF/18 dt. 5.7.72 with revisions."
        ]
    })


# =============================================================================
# PAGE 8: RE/LF/19 - Mid Span Twisting Joints for 6/1 ACSR & 7-Strand AAC
# =============================================================================
def gen_page_008():
    flags = [
        {
            "id": "INC-008-1",
            "category": "Fraction / Label Error",
            "severity": "High",
            "summary": "Fig. 1 labels each of the 6 joint zones as '1/3 LENGTH' (6 x 1/3 = 2.0 lengths). Each zone is actually 1/3 of a half-sleeve (1/6 of total joint length).",
            "printed": "1/3 LENGTH (on all 6 zones)",
            "corrected": "1/3 HALF-LEN. (1/6 TOTAL)",
            "action_in_svg": "Relabeled Fig. 1 zones to '1/3 HALF-LEN.' and flagged."
        },
        {
            "id": "INC-008-2",
            "category": "Title vs Table Construction",
            "severity": "Medium",
            "summary": "Title limits scope to '6/1 A.C.S.R AND 7 STRAND A.A.C.', but Row 4 is Dog ACSR (6 Al + 7 St) and Row 7 references 3-strand AAC (E-43 FOR 3 STRAND). Table also lacks units header clarification.",
            "printed": "6/1 A.C.S.R AND 7 STRAND A.A.C.; Approx. Equiv. IN SQ. mm. -> SQ. INCH | S.W.G. NO.",
            "corrected": "6/1 & 6/7 ACSR, 3 & 7-strand AAC; fixed sub-header under 'APPROX. EQUIV. TO NOM. CU. AREA'.",
            "action_in_svg": "Corrected table super-headers and flagged scope mismatch."
        },
        {
            "id": "INC-008-3",
            "category": "Overwritten Stranding / Dia Mismatch",
            "severity": "High",
            "summary": "Row 7 (AAC) prints overwritten '7/2.21' & '3/3.35' while listing conductor dia 6.63 mm only (exact 3 x 2.21 = 6.63 mm for 7/2.21; 3/3.35 has circumscribed dia 2.155 x 3.35 = 7.22 mm).",
            "printed": "7/2.21 & 3/3.35 -> Dia = 6.63 mm",
            "corrected": "7/2.21 = 6.63 mm (E-44); 3/3.35 = 7.22 mm (E-43)",
            "action_in_svg": "Listed both diameters accurately (6.63 mm / 7.22 mm*) and flagged."
        },
        {
            "id": "INC-008-4",
            "category": "Code Word & Spelling Errors",
            "severity": "Medium",
            "summary": "Row 8 assigns ACSR code word 'WEASEL' to 7/2.44 AAC (7.32 mm). Note (i) prints 'PERIOR' (PRIOR), 'EFFECIENCY' (EFFICIENCY), 'ON APPROVED METALIC' (AN APPROVED METALLIC).",
            "printed": "AAC -> WEASEL; PERIOR; EFFECIENCY; ON APPROVED METALIC",
            "corrected": "7/2.44 AAC (Weasel is 6/1/2.59 ACSR); PRIOR; EFFICIENCY; AN APPROVED METALLIC",
            "action_in_svg": "Corrected spelling in Note (i) and flagged 'WEASEL' on Row 8."
        },
    ]

    s = CadSheet(
        page_no=8,
        drg_no="RE/LF/19",
        title="MID SPAN TWISTING JOINTS FOR 6/1. A.C.S.R AND 7 STRAND A.A.C.",
        scale="N.T.S.",
        date="19.7.90",
        units="DIMENSIONS IN MM & INCHES AS SHOWN.",
        orientation="portrait",
        dept="R.E. (H.Q.)",
        reproduced_from="THIS DRG. IS REPRODUCED FROM DRG. NO. RE/LF/19 DT. 4.7.72 WITH REVISIONS."
    )

    def draw_twisted_joint(cx: float, y: float, half_len: float, zone_splits: list[float], twists_labels: list[str], order_labels: list[str] | None = None):
        # Conductor ends sticking out left & right
        s.rect(cx - half_len - 52, y - 4, 52, 8, cls="outline", fill="#cbd5e1")
        s.rect(cx + half_len, y - 4, 52, 8, cls="outline", fill="#cbd5e1")
        # Two oval twisting sleeves meeting at center gap (6 px)
        for sign in (-1, 1):
            x0 = cx + sign * 4
            x1 = cx + sign * half_len
            xa, xb = min(x0, x1), max(x0, x1)
            s.rect(xa, y - 9, xb - xa, 18, cls="outline", fill="#f8fafc", rx=3)
            # Helical twist waves inside sleeve
            draw_helix_wire(s, xa + 3, y, xb - 3, y, amp=6.5, turns=9 if order_labels else 8, cls="outline")
        # Zone dividers if Fig 1
        if order_labels:
            zones_x = [cx - half_len] + [cx - half_len + half_len * f for f in zone_splits] + [cx - 4]
            # Mirror right
            r_zones_x = [cx + 4] + [cx + 4 + (half_len - 4) * f for f in zone_splits] + [cx + half_len]
            all_bounds = [
                (cx - half_len, cx - half_len * 0.67, "3RD.", "1 TWIST"),
                (cx - half_len * 0.67, cx - half_len * 0.34, "2ND.", "1 1/2 TWISTS"),
                (cx - half_len * 0.34, cx - 4, "1ST.", "2 TWISTS"),
                (cx + 4, cx + half_len * 0.34, "4TH.", "2 TWISTS"),
                (cx + half_len * 0.34, cx + half_len * 0.67, "5TH.", "1 1/2 TWISTS"),
                (cx + half_len * 0.67, cx + half_len, "6TH.", "1 TWIST"),
            ]
            for xa, xb, ord_l, tw_l in all_bounds:
                s.line(xa, y - 48, xa, y + 36, cls="thin")
                s.line(xb, y - 48, xb, y + 36, cls="thin")
                mx = (xa + xb) / 2
                s.text(mx, y - 34, "1/3 HALF-LEN.*", size=8.5, anchor="middle", weight="700", fill="#b45309")
                s.text(mx, y - 21, tw_l, size=8.5, anchor="middle", weight="600")
                s.text(mx, y + 28, ord_l, size=9, anchor="middle", weight="700")
                s.add(f'<line x1="{xa+2}" y1="{y-29}" x2="{xb-2}" y2="{y-29}" class="dim-flag" marker-start="url(#arrow-flag-start)" marker-end="url(#arrow-flag-end)"/>')
        else:
            # Fig 2: 4 twists each half
            for xa, xb in [(cx - half_len, cx - 4), (cx + 4, cx + half_len)]:
                s.line(xa, y + 14, xa, y + 36, cls="thin")
                s.line(xb, y + 14, xb, y + 36, cls="thin")
                s.add(f'<line x1="{xa+2}" y1="{y+26}" x2="{xb-2}" y2="{y+26}" class="dim-line" marker-start="url(#arrow-start)" marker-end="url(#arrow-end)"/>')
                s.text((xa + xb) / 2, y + 22, "4 TWISTS", size=9.5, anchor="middle", weight="700", cls="dim-text")

    # FIG 1
    draw_twisted_joint(565, 130, 320, [0.33, 0.67], [], order_labels=["3", "2", "1", "4", "5", "6"])
    s.text(70, 198, "FIG. 1 :", size=12, weight="700", underline=True)
    s.text(140, 198, "TWISTING JOINT FOR A.C.S.R. OF DIAMETER OF RANGE FROM 0.594 INCH (15.09 MM)", size=11, weight="700")
    s.text(390, 215, "TO 0.300 INCH (7.62 MM)", size=11, weight="700")

    # FIG 2
    draw_twisted_joint(565, 275, 295, [], [])
    s.dim_h(565 - 295, 565 - 295 + 22, 275, '1/4" (6.35 MM)', side="top", offset=24)
    s.text(70, 338, "FIG. 2 :", size=12, weight="700", underline=True)
    s.text(140, 338, "TWISTING JOINT FOR A.C.S.R. OF DIAMETER OF 0.299 INCH (7.60 MM) OR SMALLER AND", size=11, weight="700")
    s.text(140, 355, "ALUMINIUM STRANDED CONDUCTOR (i.e. ALL ALUMINIUM)", size=11, weight="700")

    s.draw_notes(70, 388, 990, "NOTE:", [
        "(i) THE MAIN FACTOR INFLUENCING EFFICIENCY OF THE JOINT IS THE CLEANLINESS OF THE INSIDE OF THE TUBE AND THE ENDS OF THE CONDUCTOR TO BE INSERTED IN THE TUBE. THESE SHOULD BE CLEANED PRIOR TO APPLICATION. THE ELECTRICAL EFFICIENCY OF TWISTING JOINTS MAY HOWEVER BE IMPROVED WITHOUT IMPAIRING THE MECHANICAL EFFICIENCY BY INCORPORATING AN APPROVED METALLIC ABRASIVE COMPOUND IN THE JOINT.",
        "(ii) AT THE ENDS OF THE JOINT THE TWISTING WRENCH SHOULD NOT BE CLOSER THAN 1/4\" (6.35 MM) TO THE END OF THE TUBE."
    ], font_size=9.8)

    # CONDUCTOR SCHEDULE TABLE
    cols_p8 = [74, 92, 138, 86, 86, 76, 76, 174, 80, 128]  # total = 1010
    groups_p8 = [
        ("TYPE OF\nCONDUCTOR", 0, 1),
        ("CODE\nWORD", 1, 1),
        ("NO. OF WIRES &\nSTRAND DIA. (mm)", 2, 1),
        ("DIA. OF\nCOND. (mm)", 3, 1),
        ("NOMINAL CU.\nAREA (sq.mm)", 4, 1),
        ("APPROX. EQUIV. TO\nNOM. CU. AREA", 5, 2),
        ("SLEEVE SIZE\nAS PER CAT. NO.", 7, 1),
        ("NO. OF\nSLEEVES", 8, 1),
        ("REFERENCE\nFIG. NO.", 9, 1),
    ]
    subs_p8 = ["", "", "", "", "", "SQ. INCH", "S.W.G. NO.", "", "", ""]
    rows_p8 = [
        ["A.C.S.R.", "WEASEL", "6 AL + 1 ST.\n2.59", "7.77", "20", "0.03", "6", "E - 42", "2", "FIG. NO. 1"],
        ["DO", "RABBIT", "6 AL + 1 ST.\n3.35", "10.05", "30", "0.05", "3", "E - 40", "2", "DO"],
        ["DO", "RACCOON", "6 AL + 1 ST.\n4.09", "12.27", "48", "0.075", "-", "E - 28", "2", "DO"],
        ["DO", "DOG *", "6 AL + 7 ST.\n4.72 / 1.57", "14.15", "65", "0.10", "-", "E - 27", "2", "DO"],
        ["DO", "SQUIRREL", "6 AL + 1 ST.\n2.11", "6.33", "13", "0.02", "8", "E - 44", "2", "FIG. NO. 2"],
        ["A.A.C.", "-", "7 / 1.96", "5.88", "13", "0.02", "8", "E - 44", "1", "DO"],
        ["DO", "-", "7 / 2.21\n& 3 / 3.35 *", "6.63\n(7.22 *)", "16", "0.025", "7", "E-43 (3 STRAND) &\nE-44 (7 STRAND)", "1", "DO"],
        ["DO", "WEASEL *", "7 / 2.44", "7.32", "20", "0.03", "6", "E - 43", "1", "DO"],
        ["DO", "ANT", "7 / 3.10", "9.30", "30", "0.05", "3", "E - 41", "1", "DO"],
    ]
    y_tbl_end = draw_grouped_table(
        s, 60, 520, cols_p8, groups_p8, subs_p8, rows_p8,
        font_size=9.5, header_size=9.0, pad_y=4
    )
    s.text(64, y_tbl_end + 18, "* COMPRESSION JOINT PREFERRED (ROW 4: DOG ACSR); * SEE CONSISTENCY AUDIT FLAGS BELOW.", size=10, weight="700")

    s.draw_flag_box(60, y_tbl_end + 30, 1010, flags)
    s.draw_title_block(w=440, h=175)
    s.save("SVG/008_RE-LF-19.svg")

    save_json(8, {
        "page": 8,
        "index_sl": "8",
        "drg_no": "RE/LF/19",
        "title": "MID SPAN TWISTING JOINTS FOR 6/1. A.C.S.R AND 7 STRAND A.A.C.",
        "index_title": "Mid-Span Twisting of ACSR & AAC Conductor",
        "scale": "N.T.S.",
        "units": "mm / inch",
        "date": "19.7.90",
        "reproduced_from": "RE/LF/19 DT. 4.7.72 WITH REVISIONS",
        "source_jpg": "JPEG/Microsoft Word - drawing._007.jpg",
        "svg_file": "SVG/008_RE-LF-19.svg",
        "bom_type": "Spec/Reference",
        "bom_items": [
            {"mark_no": "E-42", "item_name": "Twisting Joint Sleeve (Weasel ACSR)", "specification": "6 Al + 1 St / 2.59 mm (7.77 mm dia), 20 sq.mm Cu eq., Fig. 1", "material": "Aluminium Alloy", "qty": "2", "unit": "Nos.", "ref_drg": "RE/LF/19", "bom_source": "Spec/Reference Table"},
            {"mark_no": "E-40", "item_name": "Twisting Joint Sleeve (Rabbit ACSR)", "specification": "6 Al + 1 St / 3.35 mm (10.05 mm dia), 30 sq.mm Cu eq., Fig. 1", "material": "Aluminium Alloy", "qty": "2", "unit": "Nos.", "ref_drg": "RE/LF/19", "bom_source": "Spec/Reference Table"},
            {"mark_no": "E-28", "item_name": "Twisting Joint Sleeve (Raccoon ACSR)", "specification": "6 Al + 1 St / 4.09 mm (12.27 mm dia), 48 sq.mm Cu eq., Fig. 1", "material": "Aluminium Alloy", "qty": "2", "unit": "Nos.", "ref_drg": "RE/LF/19", "bom_source": "Spec/Reference Table"},
            {"mark_no": "E-27", "item_name": "Twisting Joint Sleeve (Dog ACSR)", "specification": "6 Al / 4.72 + 7 St / 1.57 mm (14.15 mm dia), 65 sq.mm Cu eq., Fig. 1 (Compression joint preferred)", "material": "Aluminium Alloy", "qty": "2", "unit": "Nos.", "ref_drg": "RE/LF/19", "bom_source": "Spec/Reference Table"},
            {"mark_no": "E-44 (ACSR)", "item_name": "Twisting Joint Sleeve (Squirrel ACSR)", "specification": "6 Al + 1 St / 2.11 mm (6.33 mm dia), 13 sq.mm Cu eq., Fig. 2", "material": "Aluminium Alloy", "qty": "2", "unit": "Nos.", "ref_drg": "RE/LF/19", "bom_source": "Spec/Reference Table"},
            {"mark_no": "E-44 (AAC)", "item_name": "Twisting Joint Sleeve (7/1.96 & 7/2.21 AAC)", "specification": "7/1.96 mm (5.88 mm dia, 13 sq.mm) or 7/2.21 mm (6.63 mm dia, 16 sq.mm), Fig. 2", "material": "Aluminium Alloy", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/19", "bom_source": "Spec/Reference Table"},
            {"mark_no": "E-43", "item_name": "Twisting Joint Sleeve (3/3.35 & 7/2.44 AAC)", "specification": "3/3.35 mm (7.22 mm dia, 16 sq.mm) or 7/2.44 mm (7.32 mm dia, 20 sq.mm), Fig. 2", "material": "Aluminium Alloy", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/19", "bom_source": "Spec/Reference Table"},
            {"mark_no": "E-41", "item_name": "Twisting Joint Sleeve (Ant AAC)", "specification": "7/3.10 mm (9.30 mm dia), 30 sq.mm Cu eq., Fig. 2", "material": "Aluminium Alloy", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/19", "bom_source": "Spec/Reference Table"}
        ],
        "inconsistencies": flags,
        "notes": [
            "Compression joint preferred for Dog ACSR (6/4.72 + 7/1.57).",
            "Reproduced from Drg. No. RE/LF/19 dt. 4.7.72 with revisions."
        ]
    })


# =============================================================================
# PAGE 9: RE/LF/20 - Armouring, Taping & Binding of HV Pin Insulator
# =============================================================================
def gen_page_009():
    flags = [
        {
            "id": "INC-009-1",
            "category": "Title / Index Spelling Error",
            "severity": "Medium",
            "summary": "Both Title Block and Handbook Index Sl. 9 print 'TAPPING' (electrical branch tap) instead of 'TAPING' (wrapping flat armour tape as written in Fig. 2 heading).",
            "printed": "ARMOURING, TAPPING & BINDING...",
            "corrected": "ARMOURING, TAPING & BINDING...",
            "action_in_svg": "Corrected 'TAPING' in title block and flagged discrepancy."
        },
        {
            "id": "INC-009-2",
            "category": "Cross-Reference Quantity Conflict",
            "severity": "Medium",
            "summary": "Note 3 specifies '10 TO 12 NUMBER OF ARMOUR RODS PER ASSEMBLY', whereas Drg. No. RE/LF/23 (Page 12) specifies 8 to 10 rods per set (none use 12).",
            "printed": "10 TO 12 NUMBER OF ARMOUR RODS",
            "corrected": "8 TO 10 RODS PER SET (per RE/LF/23)",
            "action_in_svg": "Flagged rod count discrepancy against RE/LF/23."
        },
        {
            "id": "INC-009-3",
            "category": "Missing Dimensions & Units",
            "severity": "Low",
            "summary": "Figs. 1 & 2 reference dimensions 'E', 'D', and '6D' without a dimension table or general units note on sheet (10.11 mm = 0.398\" straight-rod limit matches RE/LF/23).",
            "printed": "E, D, 6D (values omitted); Units note omitted",
            "corrected": "See RE/LF/23 for 'E' & 'D' tables; added mm/dimensionless note.",
            "action_in_svg": "Added cross-reference note to RE/LF/23 and standardized units note."
        },
    ]

    s = CadSheet(
        page_no=9,
        drg_no="RE/LF/20",
        title="ARMOURING, TAPING & BINDING OF OVER HEAD LINE CONDUCTOR FOR H.V. LINE PIN TYPE INSULATOR",
        scale="N.T.S.",
        date="7.6.90",
        units="DIAMETER LIMIT IN MM (E & D PER RE/LF/23).",
        orientation="portrait",
        dept="R.E. (H.Q.)",
        approved_by="D.E. (TECH.)",
        reproduced_from="THIS DRG. IS REPRODUCED FROM DRG. NO. RE/LF/20. DT. 10.7.72. WITH REVISIONS."
    )

    # --- FIG 1: PLAN VIEW OF ARMOURING ---
    cx = 565
    y1 = 195
    s.view_title(cx, 78, "FIG. 1")
    # Pin insulator top plan (concentric porcelain sheds)
    s.circle(cx, y1, 78, cls="outline", fill="#f8fafc")
    s.circle(cx, y1, 44, cls="outline", fill="#ffffff")
    s.circle(cx, y1, 24, cls="outline", fill="#e2e8f0")
    s.centerline_cross(cx, y1, 95, 95)

    # Conductor + helically laid armour rods spanning E left & E right
    rod_half = 370
    s.rect(cx - rod_half - 75, y1 - 6, 2 * rod_half + 150, 12, cls="outline", fill="#cbd5e1")
    # Armour rod bundle sleeve
    s.rect(cx - rod_half, y1 - 11, 2 * rod_half, 22, cls="outline", fill="#f8fafc")
    # Helical lay lines along armour rod bundle
    for xh in range(cx - rod_half + 10, cx + rod_half - 8, 22):
        s.line(xh, y1 - 11, xh + 14, y1 + 11, cls="thin")
    # End clamps / ferrules
    for sign in (-1, 1):
        fx = cx + sign * (rod_half - 10)
        s.rect(fx - 8, y1 - 15, 16, 30, cls="outline", fill="#cbd5e1")
        # Break marks showing schematic compression of length
        bx = cx + sign * 220
        s.rect(bx - 10, y1 - 15, 20, 30, cls="outline", fill="#ffffff")
        s.line(bx - 4, y1 - 16, bx - 4, y1 + 16, cls="thin")
        s.line(bx + 4, y1 - 16, bx + 4, y1 + 16, cls="thin")

    # Tie wire binding around neck & crossing armour rods
    for sign in (-1, 1):
        tx = cx + sign * 48
        for k in range(3):
            s.rect(tx - 5 + k * 4, y1 - 16, 4, 32, cls="outline", fill="#e2e8f0")
    # Saddle wrap around insulator groove & top twist
    s.path(f"M {cx - 50},{y1 - 8} A 50,50 0 0 1 {cx + 50},{y1 - 8}", cls="outline-bold", fill="none")
    s.path(f"M {cx - 10},{y1 - 54} L {cx},{y1 - 64} L {cx + 10},{y1 - 54}", cls="outline-bold", fill="none")

    s.dim_h(cx - rod_half, cx, y1 - 92, "E", side="top", offset=18, ext_y1=y1 - 15, ext_y2=y1 - 92)
    s.dim_h(cx, cx + rod_half, y1 - 92, "E", side="top", offset=18, ext_y1=y1 - 92, ext_y2=y1 - 15)
    s.dim_v(cx + 135, y1 - 6, y1 + 6, "D", side="right", offset=12, rotate_text=False)

    s.draw_notes(85, 315, 960, "ARMOURING :- FOR SINGLE SUPPORTS WITH PIN INSULATORS", [
        "1. AT POINTS OF SUPPORT, USE ARMOUR RODS (i) TO PREVENT ABRASION OF CONDUCTORS, (ii) TO REDUCE BENDING STRESSES DUE TO VIBRATION, (iii) TO HAVE A DAMPING EFFECT ON CONDUCTOR VIBRATION AND (iv) TO PROTECT CONDUCTOR FROM FLASH OVER BURNS.",
        "2. USE (i) STRAIGHT ARMOUR ROD FOR CONDUCTORS HAVING DIAMETERS UPTO 10.11 MM (0.398\") AND (ii) TAPERED ARMOUR RODS FOR CONDUCTORS WITH LARGER DIAMETERS.",
        "3. USE 10 TO 12 NUMBER OF ARMOUR RODS PER ASSEMBLY, AS PER SIZE OF THE CONDUCTOR. (* SEE AUDIT FLAG: RE/LF/23 SPECIFIES 8 TO 10 RODS/SET)."
    ], font_size=10)

    # --- FIG 2: ELEVATION VIEW OF TAPING & BINDING ---
    y2 = 620
    # Porcelain Pin Insulator elevation
    s.draw_pin_insulator(cx, y2, w=175, h=140, sheds=2)
    s.line(cx, y2 - 35, cx, y2 + 150, cls="center")
    y_cond = y2 + 12

    # Conductor & double-layer flat armour tape
    s.rect(cx - 420, y_cond - 6, 840, 12, cls="outline", fill="#cbd5e1")
    s.rect(cx - 335, y_cond - 10, 670, 20, cls="outline", fill="#f8fafc")
    # Crisscross double-layer tape lines + round tie wire coils
    for xh in range(cx - 325, cx + 315, 20):
        s.line(xh, y_cond - 10, xh + 14, y_cond + 10, cls="thin")
        s.line(xh + 14, y_cond - 10, xh, y_cond + 10, cls="thin")
    # Tie wire wrapping at 6D zones on left & right
    for sign in (-1, 1):
        x_neck = cx + sign * 88
        x_end_tie = cx + sign * 280
        draw_helix_wire(s, min(x_neck, x_end_tie), y_cond, max(x_neck, x_end_tie), y_cond, amp=13, turns=7, cls="outline")
        s.rect(x_end_tie - 5, y_cond - 13, 10, 26, cls="outline", fill="#cbd5e1")

    s.dim_v(cx - 405, y_cond - 6, y_cond + 6, "D", side="left", offset=12, rotate_text=False)
    s.dim_h(cx - 280, cx - 88, y_cond + 44, "6D", side="bottom", offset=16, ext_y1=y_cond + 13, ext_y2=y_cond + 34)
    s.text(cx + 225, y2 + 95, "FIG. 2", size=13, anchor="middle", weight="700", underline=True)

    # Inset detail of tie wire wrap on left below 6D
    ix, iy = 240, 740
    s.circle(ix, iy, 22, cls="outline", fill="#f8fafc")
    draw_helix_wire(s, ix - 95, iy, ix - 22, iy, amp=5, turns=4, cls="outline")
    draw_helix_wire(s, ix + 22, iy, ix + 95, iy, amp=5, turns=4, cls="outline")
    s.path(f"M {ix - 24},{iy + 4} A 24,24 0 0 0 {ix + 24},{iy + 4}", cls="outline-bold", fill="none")
    s.centerline_cross(ix, iy, 32, 32)

    s.draw_notes(85, 795, 960, "TAPING :- FLAT ARMOUR WIRE & ROUND TIE WIRE.", [
        "1. USE FLAT ARMOUR TAPE ONLY WHEN ARMOUR RODS CANNOT BE USED FOR PRACTICAL REASONS AND AT TENSION POINT.",
        "2. WHEN USED, WRAP 2-LAYERS OF FLAT ARMOUR TAPE IN OPPOSITE DIRECTION OF APPROPRIATE SIZE."
    ], font_size=10)

    s.draw_flag_box(85, 910, 960, flags)
    s.draw_notes(85, 1180, 540, "CROSS-REFERENCE NOTES:", [
        "1. STRAIGHT ARMOUR ROD DIAMETER LIMIT 10.11 MM = 0.398\" (MATCHES DRG. NO. RE/LF/23).",
        "2. REFER DRG. NO. RE/LF/23 (PAGE 12) FOR 33 KV SINGLE/DOUBLE PIN INSULATOR ARMOUR ROD SCHEDULE."
    ], font_size=10)
    s.draw_title_block(w=440, h=175)
    s.save("SVG/009_RE-LF-20.svg")

    save_json(9, {
        "page": 9,
        "index_sl": "9",
        "drg_no": "RE/LF/20",
        "title": "ARMOURING, TAPING & BINDING OF OVER HEAD LINE CONDUCTOR FOR H.V. LINE PIN TYPE INSULATOR",
        "index_title": "Armouring, Tapping & Binding of HV Pin Insulator",
        "scale": "N.T.S.",
        "units": "mm (cross-ref RE/LF/23)",
        "date": "7.6.90",
        "reproduced_from": "RE/LF/20 DT. 10.7.72 WITH REVISIONS",
        "source_jpg": "JPEG/Microsoft Word - drawing._008.jpg",
        "svg_file": "SVG/009_RE-LF-20.svg",
        "bom_type": "Derived",
        "bom_items": [
            {"mark_no": "Fig.1", "item_name": "Preformed / Straight or Tapered Armour Rods", "specification": "Straight rods for conductor dia <= 10.11 mm (0.398\"); Tapered rods for > 10.11 mm; 8-10 rods/set per RE/LF/23 (Note 3 states 10-12)", "material": "Aluminium Alloy", "qty": "1", "unit": "Set", "ref_drg": "RE/LF/20, RE/LF/23", "bom_source": "Derived from Drawing"},
            {"mark_no": "Fig.1-T", "item_name": "Round Tie / Binding Wire", "specification": "Aluminium tie wire for pin insulator neck binding & 6D end wraps", "material": "Aluminium", "qty": "As reqd.", "unit": "m", "ref_drg": "RE/LF/20", "bom_source": "Derived from Drawing"},
            {"mark_no": "Fig.2", "item_name": "Flat Armour Tape", "specification": "2 layers wrapped in opposite directions (used at tension points or where rods cannot be used)", "material": "Aluminium", "qty": "As reqd.", "unit": "m", "ref_drg": "RE/LF/20", "bom_source": "Derived from Drawing"},
            {"mark_no": "Ins.", "item_name": "H.V. Pin Type Insulator", "specification": "11 kV / 33 kV porcelain pin insulator", "material": "Glazed Porcelain", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/20", "bom_source": "Derived from Drawing"}
        ],
        "inconsistencies": flags,
        "notes": [
            "Use straight armour rod up to 10.11 mm conductor dia and tapered rods above.",
            "Reproduced from Drg. No. RE/LF/20 dt. 10.7.72 with revisions."
        ]
    })


# =============================================================================
# PAGE 10: RE/LF/21 - Hood for I.C. Switch in O.D. Sub-Station
# =============================================================================
def gen_page_010():
    flags = [
        {
            "id": "INC-010-1",
            "category": "Section Projection Omission",
            "severity": "High",
            "summary": "Front Elevation clearly shows a top vertical mounting flange containing three 14 mm dia (9/16\") holes, but SECTION ON 'AA' omits this upper mounting flange completely.",
            "printed": "Mounting flange shown in Elevation, omitted in Section AA",
            "corrected": "Added 50 mm upper mounting flange in Section AA aligned with Elevation.",
            "action_in_svg": "Projected upper mounting flange & bolt hole centerline into Section AA."
        },
        {
            "id": "INC-010-2",
            "category": "Dimension / Geometry Ambiguity",
            "severity": "Medium",
            "summary": "Section AA top canopy labels outer length '115 (4 1/2\")', inner length '108 (4 1/4\")' (difference 7 mm), front return lip '19', and cheek depth '38 (1 1/2\")' without matching step relation (115 - 19 = 96 != 108); Elevation also lacks overall height dimension.",
            "printed": "115 (4 1/2\") / 108 (4 1/4\") / 19 / 38 (1 1/2\"); height omitted on Front View",
            "corrected": "115 mm sloped canopy, 19 mm return lip, 38 mm canopy cheek depth; 305 mm body height.",
            "action_in_svg": "Drawn geometrically exact 45 deg canopy & 32 mm bottom/side flanges."
        },
        {
            "id": "INC-010-3",
            "category": "Title vs Index Mismatch",
            "severity": "Low",
            "summary": "Index Sl. 10 lists 'M.S. Hood for ICTPN Switch', while Title Block reads 'HOOD FOR I.C. SWITCH IN O.D. SUB-STATION.'",
            "printed": "HOOD FOR I.C. SWITCH IN O.D. SUB-STATION.",
            "corrected": "M.S. HOOD FOR I.C. (ICTPN) SWITCH IN OUTDOOR SUB-STATION",
            "action_in_svg": "Preserved official title and cross-referenced ICTPN switch in notes."
        },
    ]

    s = CadSheet(
        page_no=10,
        drg_no="RE/LF/21",
        title="HOOD FOR I.C. SWITCH IN O.D. SUB-STATION.",
        scale="N.T.S.",
        date="24.5.90.",
        units="ALL DIMENSIONS ARE IN MM.",
        orientation="landscape",
        dept="RURAL ELECTRIFICATION CELL",
        approved_by="D.E. (TECH.)",
        reproduced_from="THIS DRG. IS REPRODUCED FROM DRG. NO. RE/LF/21. DT. 27.11.79. WITH REVISIONS."
    )

    # Scale: 1 mm = 0.72 px
    sc = 0.72
    W_hood = 914 * sc         # 658.08 px
    H_body = 305 * sc         # 219.60 px
    H_flange = 50 * sc        # 36.0 px top mounting strip
    cheek_d = 38 * sc
    lip_32 = 32 * sc
    side_proj = lip_32 * math.cos(math.radians(45))  # 22.6 mm -> 16.3 px
    top_proj = 115 * sc * math.cos(math.radians(45)) # 81.3 mm -> 58.5 px

    x_left = 155
    x_right = x_left + W_hood
    cx_el = (x_left + x_right) / 2
    y_top_flange = 155
    y_hood_top = y_top_flange + H_flange
    y_hood_bot = y_hood_top + H_body

    # --- FRONT ELEVATION ---
    # Top mounting strip (with 45 deg chamfered corners matching sheet)
    s.poly([
        (x_left + side_proj, y_hood_top),
        (x_left + side_proj, y_top_flange + 10),
        (x_left + side_proj + 10, y_top_flange),
        (x_right - side_proj - 10, y_top_flange),
        (x_right - side_proj, y_top_flange + 10),
        (x_right - side_proj, y_hood_top),
    ], cls="outline", fill="#e2e8f0")
    # Hood outer silhouette (sloped canopy + side wings + bottom 45 deg skirt)
    s.rect(x_left, y_hood_top, W_hood, H_body, cls="outline", fill="#f8fafc")
    # Inner bend lines
    s.rect(x_left + side_proj, y_hood_top + top_proj * 0.45, W_hood - 2 * side_proj, H_body - top_proj * 0.45 - side_proj, cls="outline", fill="#ffffff")
    # Diagonal corner fold lines
    s.line(x_left, y_hood_top, x_left + side_proj, y_hood_top + top_proj * 0.45, cls="thin")
    s.line(x_right, y_hood_top, x_right - side_proj, y_hood_top + top_proj * 0.45, cls="thin")
    s.line(x_left, y_hood_bot, x_left + side_proj, y_hood_bot - side_proj, cls="thin")
    s.line(x_right, y_hood_bot, x_right - side_proj, y_hood_bot - side_proj, cls="thin")

    # 3 mounting holes: 76 (3"), 381 (15"), 381 (15"), 76 (3")
    hx_offsets = [76 * sc, (76 + 381) * sc, (76 + 381 + 381) * sc]
    y_hole = y_top_flange + H_flange * 0.45
    for off in hx_offsets:
        hx = x_left + off
        s.circle(hx, y_hole, (14 * sc) / 2, cls="outline", fill="#ffffff")
        s.centerline_cross(hx, y_hole, 11, 14)

    # Section lines A-A and B-B
    s.line(cx_el, y_top_flange - 14, cx_el, y_hood_bot + 16, cls="center")
    s.text(cx_el + 8, y_top_flange - 6, "A", size=11, weight="700")
    s.text(cx_el + 8, y_hood_bot + 24, "A", size=11, weight="700")
    y_bb = y_hood_top + H_body * 0.48
    s.line(x_left - 24, y_bb, x_right + 24, y_bb, cls="center")
    s.text(x_left - 28, y_bb + 18, "B", size=11, weight="700")
    s.text(x_right + 22, y_bb + 18, "B", size=11, weight="700")

    # Elevation Dimensions
    s.dim_h(x_left, x_left + hx_offsets[0], y_top_flange, '76 (3")', side="top", offset=22)
    s.dim_h(x_left + hx_offsets[0], x_left + hx_offsets[1], y_top_flange, '381 (15")', side="top", offset=22)
    s.dim_h(x_left + hx_offsets[1], x_left + hx_offsets[2], y_top_flange, '381 (15")', side="top", offset=22)
    s.dim_h(x_left + hx_offsets[2], x_right, y_top_flange, '76 (3")', side="top", offset=22)
    s.dim_h(x_left, x_right, y_hood_bot, '914 (36")', side="bottom", offset=24)

    s.leader(x_left + hx_offsets[2] + 5, y_hole - 3, x_right + 28, y_top_flange - 18, '14 DIA. HOLE (9/16")')
    s.leader(x_right, y_hood_top + 60, x_right + 35, y_hood_top + 54, "20 SWG M.S. SHEET")

    # --- SECTION ON "AA" (Right side, x = 1110) ---
    ax = 1130
    ay_top = y_hood_top
    ay_bot = y_hood_bot
    plate_t = 3.5  # exaggerated visible 20 SWG thickness

    # Corrected upper mounting flange (flagged!)
    s.rect(ax, y_top_flange, plate_t, H_flange, cls="dim-flag", fill="url(#hatch-steel)")
    s.line(ax - 12, y_hole, ax + 18, y_hole, cls="center")
    s.leader(ax + plate_t, y_top_flange + 18, ax + 55, y_top_flange + 36, "ADDED MOUNTING FLANGE *", flag=True)

    # Back vertical wall (305 mm)
    s.rect(ax, ay_top, plate_t, H_body, cls="outline", fill="url(#hatch-steel)")
    # Top 45 deg canopy (115 mm = 82.8 px at 45 deg) + 19 mm drip lip + 38 mm side cheek
    c_len = 115 * sc
    c_dx = c_len * math.cos(math.radians(45))
    c_dy = -c_len * math.sin(math.radians(45))
    lip_19 = 19 * sc
    lip_dx = lip_19 * math.cos(math.radians(45))
    lip_dy = lip_19 * math.sin(math.radians(45))
    # Outer canopy + drip lip
    s.poly([
        (ax, ay_top),
        (ax + c_dx, ay_top + c_dy),
        (ax + c_dx + lip_dx, ay_top + c_dy + lip_dy),
        (ax + c_dx + lip_dx - 3, ay_top + c_dy + lip_dy + 3),
        (ax + c_dx, ay_top + c_dy + 4),
        (ax + plate_t, ay_top + 4),
    ], cls="outline", fill="url(#hatch-steel)")
    # Side cheek gusset below canopy (38 mm perpendicular)
    ck_dx = cheek_d * math.cos(math.radians(45))
    ck_dy = cheek_d * math.sin(math.radians(45))
    s.poly([
        (ax + plate_t, ay_top + 4),
        (ax + c_dx, ay_top + c_dy + 4),
        (ax + c_dx + ck_dx, ay_top + c_dy + 4 + ck_dy),
        (ax + plate_t + ck_dx, ay_top + 4 + ck_dy),
    ], cls="outline", fill="#f8fafc")
    # Dashed side flange projection down back
    s.line(ax + side_proj, ay_top + 4 + ck_dy, ax + side_proj, ay_bot + side_proj, cls="hidden")
    # Bottom 45 deg skirt (32 mm)
    s.poly([
        (ax, ay_bot),
        (ax + side_proj, ay_bot + side_proj),
        (ax + side_proj + 3, ay_bot + side_proj - 3),
        (ax + plate_t, ay_bot - 3),
    ], cls="outline", fill="url(#hatch-steel)")

    # Section AA dimensions
    s.dim_v(ax, ay_top, ay_bot, '305 (12")', side="left", offset=28)
    # 45 deg canopy angle & 115 length
    s.line(ax, ay_top, ax, ay_top - 78, cls="ext-line")
    s.path(f"M {ax},{ay_top - 58} A 58,58 0 0 1 {ax + 41},{ay_top - 41}", cls="dim-line")
    s.text(ax + 34, ay_top - 64, "45°", size=10.5, weight="700")
    s.add(f'<line x1="{ax - 12}" y1="{ay_top - 12}" x2="{ax + c_dx - 12}" y2="{ay_top + c_dy - 12}" class="dim-line" marker-start="url(#arrow-start)" marker-end="url(#arrow-end)"/>')
    s.text(ax + c_dx / 2 - 28, ay_top + c_dy / 2 - 18, '115 (4 1/2")', size=10, weight="700", rotate=-45)
    s.text(ax + c_dx + 46, ay_top + c_dy + 22, '19 LIP / 38 (1 1/2") CHEEK', size=9.5, weight="600")
    s.text(ax + side_proj + 10, ay_bot + side_proj + 14, '32 (1 1/4") @ 45°', size=9.5, weight="600")

    s.leader(ax + c_dx - 10, ay_top + c_dy + 12, ax + c_dx + 55, ay_top + c_dy - 14, ["WELDED (PLATE OF 20 SWG)", "OR BOLTED AS POSSIBLE AT SITE"])
    s.view_title(ax + 35, ay_bot + 62, 'SECTION ON "AA"')

    # --- SECTION ON "BB" (Below Elevation) ---
    by = 610
    s.poly([
        (x_left, by + side_proj),
        (x_left + side_proj, by),
        (x_right - side_proj, by),
        (x_right, by + side_proj),
        (x_right - 3, by + side_proj + 3),
        (x_right - side_proj - 2, by + 4),
        (x_left + side_proj + 2, by + 4),
        (x_left + 3, by + side_proj + 3),
    ], cls="outline", fill="url(#hatch-steel)")
    s.line(x_left, by + side_proj, x_right, by + side_proj, cls="hidden")
    # Dimension 32 (1 1/4") and 45 deg on BB
    s.text(x_left - 24, by + 2, '32 (1 1/4")', size=9.5, anchor="end", weight="600")
    s.path(f"M {x_right + 16},{by} A 22,22 0 0 1 {x_right + 12},{by + 16}", cls="dim-line")
    s.line(x_right - side_proj, by, x_right + 28, by, cls="ext-line")
    s.text(x_right + 24, by + 16, "45°", size=10, weight="700")
    s.view_title(cx_el, by + 56, 'SECTION ON "BB"')

    # --- NOTES, FLAG BOX & TITLE BLOCK ---
    s.draw_flag_box(65, 705, 1020, flags)
    s.draw_notes(65, 955, 1020, "NOTES:", [
        "1. MATERIAL: 20 SWG M.S. SHEET (THICKNESS ~ 0.914 MM), PAINTED / GALVANISED FOR OUTDOOR USE.",
        "2. DESIGNED FOR OUTDOOR POLE-MOUNTED SUB-STATION I.C. / ICTPN SWITCH PROTECTION (REF. INDEX SL. 10).",
        "3. THIS DRG. IS REPRODUCED FROM DRG. NO. RE/LF/21 DT. 27.11.79 WITH REVISIONS."
    ], font_size=10)
    s.draw_title_block(w=440, h=175)
    s.save("SVG/010_RE-LF-21.svg")

    save_json(10, {
        "page": 10,
        "index_sl": "10",
        "drg_no": "RE/LF/21",
        "title": "HOOD FOR I.C. SWITCH IN O.D. SUB-STATION.",
        "index_title": "M.S. Hood for ICTPN Switch",
        "scale": "N.T.S.",
        "units": "mm (with inch equiv.)",
        "date": "24.5.90.",
        "reproduced_from": "RE/LF/21 DT. 27.11.79 WITH REVISIONS",
        "source_jpg": "JPEG/Microsoft Word - drawing._027.jpg",
        "svg_file": "SVG/010_RE-LF-21.svg",
        "bom_type": "Derived",
        "bom_items": [
            {"mark_no": "1", "item_name": "M.S. Protective Hood Body & Canopy", "specification": "20 SWG M.S. sheet, 914 mm (36\") wide x 305 mm (12\") body height, 45 deg sloped roof 115 mm (4-1/2\") with 19 mm drip lip & 38 mm cheeks, 32 mm (1-1/4\") 45 deg bottom/side skirts", "material": "20 SWG Mild Steel Sheet", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/21", "bom_source": "Derived from Drawing"},
            {"mark_no": "2", "item_name": "Top Mounting Flange (Integral)", "specification": "914 mm wide top flange with three 14 mm dia (9/16\") holes at 76-381-381-76 mm centers", "material": "20 SWG Mild Steel Sheet", "qty": "1", "unit": "Part", "ref_drg": "RE/LF/21", "bom_source": "Derived from Drawing"}
        ],
        "inconsistencies": flags,
        "notes": ["Reproduced from Drg. No. RE/LF/21 dt. 27.11.79 with revisions."]
    })


# =============================================================================
# PAGE 11: RE/LF/22 - Parallel Groove Clamps
# =============================================================================
def gen_page_011():
    flags = [
        {
            "id": "INC-011-1",
            "category": "Drawing vs Table Bolt Count",
            "severity": "High",
            "summary": "Elevation view draws a 3-bolt Parallel Groove Clamp, whereas the specification table lists 'NO. OF BOLTS = 2' for both Cat. No. A-80 and A-81.",
            "printed": "3 bolts drawn in elevation; Table = 2 bolts",
            "corrected": "2-bolt P.G. clamp matching A-80 & A-81 table specification.",
            "action_in_svg": "Redrawn clamp elevation with 2 bolts matching table and flagged."
        },
        {
            "id": "INC-011-2",
            "category": "Clashing Notes (Al-Al vs Cu-Al)",
            "severity": "Medium",
            "summary": "Title specifies 'ALUMINIUM TO ALUMINIUM CONNECTIONS', yet Note (4) references 'tinned groove for a copper conductor' and Note (6) warns 'Do not abrade tinned grooves' (copied from bimetallic clamp spec).",
            "printed": "Title: Al-to-Al; Notes 4 & 6: tinned groove for copper conductor",
            "corrected": "Notes 4 & 6 apply only if bimetallic Al-Cu variant is supplied.",
            "action_in_svg": "Retained verbatim notes with audit flag noting Al-Al vs Cu-Al contradiction."
        },
        {
            "id": "INC-011-3",
            "category": "Legibility / Spelling Typos",
            "severity": "Low",
            "summary": "Row A-80 'A = 3.125' and 'B = 1.875' have clipped/smudged digits; Note (5) cites unprinted 'A-50 to A-53' series; Note (6) prints 'efficent' (efficient) and 'Barbetia grease'.",
            "printed": "efficent; Barbetia grease; A-50 to A-53 (unlisted)",
            "corrected": "efficient; verified A-80 dims (3.125\", 1.875\", 0.875\", 0.500\", 1.750\").",
            "action_in_svg": "Corrected 'efficient' spelling and verified decimal table digits."
        },
    ]

    s = CadSheet(
        page_no=11,
        drg_no="RE/LF/22",
        title="PARALLEL GROOVE CLAMPS FOR ALUMINIUM TO ALUMINIUM CONNECTIONS.",
        scale="N.T.S.",
        date="25.7.90.",
        units="ALL DIMENSIONS ARE IN INCHES.",
        orientation="portrait",
        dept="R.E. (H.Q.)",
        reproduced_from="THIS DRG. IS REPRODUCED FROM DRG. NO. RE/LF/22 DT. 4.8.72. WITH REVISIONS."
    )

    s.text(565, 78, "PARALLEL GROOVE CLAMPS", size=14, anchor="middle", weight="700")
    s.text(565, 98, "FOR ALUMINIUM TO ALUMINIUM CONNECTIONS", size=12.5, anchor="middle", weight="700", underline=True)

    # --- FRONT ELEVATION (2-Bolt Corrected!) at cx=360, cy=195 ---
    cx1, cy1 = 360, 195
    w_cl = 220
    s.rect(cx1 - w_cl / 2, cy1 - 24, w_cl, 20, cls="outline", fill="#f8fafc", rx=6)  # upper jaw
    s.rect(cx1 - w_cl / 2, cy1 + 4, w_cl, 20, cls="outline", fill="#e2e8f0", rx=6)   # lower jaw
    s.line(cx1 - w_cl / 2 - 16, cy1, cx1 + w_cl / 2 + 16, cy1, cls="center")
    # 2 Bolts (corrected from 3!)
    for sign in (-1, 1):
        bx = cx1 + sign * 58
        s.path(f"M {bx - 16},{cy1 - 24} A 16,14 0 0 1 {bx + 16},{cy1 - 24} Z", cls="outline", fill="#cbd5e1")
        s.rect(bx - 8, cy1 - 24, 16, 86, cls="hidden")
        s.rect(bx - 15, cy1 + 24, 30, 6, cls="outline", fill="#cbd5e1")  # washer
        s.draw_hex_nut(bx, cy1 + 40, 26, 18)
        s.draw_thread(bx, cy1 + 49, cy1 + 64, 15, pitch=3.5)
        s.line(bx, cy1 - 46, bx, cy1 + 74, cls="center")

    s.dim_h(cx1 - w_cl / 2, cx1 + w_cl / 2, cy1 - 44, "A", side="top", offset=16, ext_y1=cy1 - 24, ext_y2=cy1 - 24)
    s.dim_v(cx1 + w_cl / 2, cy1 - 24, cy1 + 24, "C", side="right", offset=24, rotate_text=False)
    s.text(cx1, cy1 + 92, "2-BOLT CLAMP ELEVATION *", size=10, anchor="middle", weight="700", fill="#b45309")

    # --- END VIEW at cx=740, cy=195 ---
    cx2, cy2 = 740, 195
    w_b = 135
    # Two parallel conductor grooves (left & right) clamped between upper & lower jaws
    s.rect(cx2 - w_b / 2, cy2 - 24, w_b, 20, cls="outline", fill="#f8fafc", rx=8)
    s.rect(cx2 - w_b / 2, cy2 + 4, w_b, 20, cls="outline", fill="#e2e8f0", rx=8)
    for sign in (-1, 1):
        gx = cx2 + sign * 36
        s.circle(gx, cy2, 13, cls="outline", fill="#ffffff")
        s.centerline_cross(gx, cy2, 18, 20)
    # Center bolt
    s.path(f"M {cx2 - 16},{cy2 - 24} A 16,14 0 0 1 {cx2 + 16},{cy2 - 24} Z", cls="outline", fill="#cbd5e1")
    s.rect(cx2 - 15, cy2 + 24, 30, 6, cls="outline", fill="#cbd5e1")
    s.draw_hex_nut(cx2, cy2 + 40, 26, 18)
    s.draw_thread(cx2, cy2 + 49, cy2 + 64, 15, pitch=3.5)
    s.line(cx2 - w_b / 2 - 16, cy2, cx2 + w_b / 2 + 16, cy2, cls="center")
    s.line(cx2, cy2 - 46, cx2, cy2 + 74, cls="center")

    s.dim_h(cx2 - w_b / 2, cx2 + w_b / 2, cy2 - 44, "B", side="top", offset=16, ext_y1=cy2 - 24, ext_y2=cy2 - 24)
    s.dim_v(cx2 + w_b / 2, cy2 - 24, cy2 + 64, "E", side="right", offset=24, rotate_text=False)
    s.dim_h(cx2 - 7.5, cx2 + 7.5, cy2 + 64, "D", side="bottom", offset=18)

    # --- SPECIFICATION TABLE ---
    cols_p11 = [105, 135, 92, 92, 92, 92, 92, 75, 88, 88]  # total = 951
    groups_p11 = [
        ("ALCAN CAT.\nNO.", 0, 1),
        ("MAX. CONDUCTOR\nDIA. (INCHES)", 1, 1),
        ("DIMENSIONS IN INCHES", 2, 5),
        ("NO. OF\nBOLTS", 7, 1),
        ("WEIGHT, POUNDS", 8, 2),
    ]
    subs_p11 = ["", "", "A", "B", "C", "D", "E", "", "ALUM.", "STEEL"]
    rows_p11 = [
        ["A - 80", "0.398", "3.125", "1.875", "0.875", "0.500", "1.750", "2", "0.33", "0.38"],
        ["A - 81", "0.569", "3.750", "2.250", "1.187", "0.500", "2.000", "2", "0.56", "0.40"],
    ]
    y_tbl_end = draw_grouped_table(
        s, 90, 325, cols_p11, groups_p11, subs_p11, rows_p11,
        font_size=10.5, header_size=9.5, pad_y=6
    )

    # --- NOTES (1)-(6) ---
    y_notes_end = s.draw_notes(80, y_tbl_end + 32, 970, "NOTES:", [
        "(1) Clamps are made of strong aluminium alloy.",
        "(2) When installing parallel groove clamps on old or blackened conductor, the aluminium strands should first be thoroughly cleaned with a wire scratch brush, emery cloth or steel wool. After the strands have been cleaned in this manner, the final cleaning and assembly should be done as outlined in Note (6).",
        "(3) In choosing a parallel groove clamp for connecting two different sizes of conductor, select from the table the clamp required for the larger conductor.",
        "(4) Conductor type and size will be stamped on the side of the respective groove. The side of the tinned groove for a copper conductor will be knurled as an additional means of identification. (* See Flag 2).",
        "(5) The catalogue number A-80 or A-81 series of parallel groove clamps should always be specified in preference to the universal type parallel groove clamps (Cat. No. A-50 to A-53 series), when the sizes of wire or conductor to be connected are definitely known.",
        "(6) Proper preparation of the contact surfaces prior to assembly will result in more permanently efficient connections. It is, therefore, recommended that before assembling parallel groove clamps, the contact surfaces of the clamp and conductors be liberally coated with suitable grease,* then be abraded through the coating with a wire scratch brush. After adding an additional amount of the suitable grease to the clamp grooves and conductors, the clamp should be assembled on the conductors. The suitable grease will seal the interstices inside the clamp against the entrance of oxidizing or corrosive agents. If necessary, as a further protection, the grooves at the sides and ends of the clamp can be filled with suitable grease. Do not abrade tinned grooves.",
        "* Suitable contact greases: 1. Barbetia grease  2. Graphite grease  3. Esso multipurpose grease H  4. Caltex Multifak 2 grease."
    ], font_size=10.2)

    s.draw_flag_box(80, max(y_notes_end + 14, 1080), 970, flags)
    s.draw_title_block(w=440, h=175)
    s.save("SVG/011_RE-LF-22.svg")

    save_json(11, {
        "page": 11,
        "index_sl": "11",
        "drg_no": "RE/LF/22",
        "title": "PARALLEL GROOVE CLAMPS FOR ALUMINIUM TO ALUMINIUM CONNECTIONS.",
        "index_title": "P.G. Clamp",
        "scale": "N.T.S.",
        "units": "inch / lb",
        "date": "25.7.90.",
        "reproduced_from": "RE/LF/22 DT. 4.8.72 WITH REVISIONS",
        "source_jpg": "JPEG/Microsoft Word - drawing._009.jpg",
        "svg_file": "SVG/011_RE-LF-22.svg",
        "bom_type": "Spec/Reference",
        "bom_items": [
            {"mark_no": "A-80", "item_name": "Parallel Groove Clamp (Alcan Cat. A-80)", "specification": "Max cond. dia 0.398\"; A=3.125\", B=1.875\", C=0.875\", D=0.500\", E=1.750\", 2 bolts, Wt: 0.33 lb Al / 0.38 lb Steel", "material": "Aluminium Alloy Body, Steel Bolts", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/22", "bom_source": "Spec/Reference Table"},
            {"mark_no": "A-81", "item_name": "Parallel Groove Clamp (Alcan Cat. A-81)", "specification": "Max cond. dia 0.569\"; A=3.750\", B=2.250\", C=1.187\", D=0.500\", E=2.000\", 2 bolts, Wt: 0.56 lb Al / 0.40 lb Steel", "material": "Aluminium Alloy Body, Steel Bolts", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/22", "bom_source": "Spec/Reference Table"}
        ],
        "inconsistencies": flags,
        "notes": [
            "Clamps are made of strong aluminium alloy.",
            "Reproduced from Drg. No. RE/LF/22 dt. 4.8.72 with revisions."
        ]
    })


# =============================================================================
# PAGE 12: RE/LF/23 - Armouring of Double Pin Insulators (and Single) 33 kV
# =============================================================================
def gen_page_012():
    flags = [
        {
            "id": "INC-012-1",
            "category": "Table Column Swap & Typos",
            "severity": "High",
            "summary": "In Detail Dimensions of Rows 4-6 (Tapered Rods), Length (46-1/4, 55-3/4, 57) and Dia. (0.173/0.058 etc.) values are swapped under 'Dia.' and 'Legth.' headers; Row 6 Die Cat. prints 'X-121' instead of 'K-121'.",
            "printed": "Dia.='46 1/4', Legth.='0.173'; Die Cat.='X-121'",
            "corrected": "Swapped back so Dia.=(max/min) & Length=(total/center/taper); Die Cat.='K-121 *'",
            "action_in_svg": "Corrected column alignment in Rows 4-6 and Die Cat. K-121 *; flagged."
        },
        {
            "id": "INC-012-2",
            "category": "Orphan Heading & Misspelling",
            "severity": "Medium",
            "summary": "Top banner reads \"VALUE OF 'E' STRAIGHT ARMOER RODS... 0.156\\\" TO 0.398\\\" INCLUSIVE\" (misspelled 'ARMOER'), referencing a missing 0.156\"-0.398\" schedule (bottom table starts at 0.247\" up to 0.559\" incl. tapered rods).",
            "printed": "ARMOER RODS; 0.156\" TO 0.398\" INCLUSIVE",
            "corrected": "ARMOUR RODS; bottom table covers 0.247\" to 0.559\".",
            "action_in_svg": "Corrected spelling to ARMOUR RODS and flagged missing 0.156\"-0.246\" data."
        },
        {
            "id": "INC-012-3",
            "category": "Contradictory Caption & Missing Data",
            "severity": "Medium",
            "summary": "Note under Fig. 1 (Double Pin Insulator) prints 'FOR SINGLE SUPPORT WITH DOUBLE PIN INSULATOR' and '6/1 A.C.S.R.' (excludes 6/7 Dog in Sl. 6). Double Support & 'E approx.' are left blank for Sl. 4-6; SCALE & units omitted.",
            "printed": "Single support with double pin; Sl. 4-6 E & Double Support blank; Scale blank",
            "corrected": "Double pin insulator support (6/1 & 6/7 ACSR / AAC); added N.T.S. & inches units.",
            "action_in_svg": "Clarified Fig. 1 caption, added N.T.S. scale and inch/lb units note."
        },
        {
            "id": "INC-012-4",
            "category": "Cross-Reference Rod Count",
            "severity": "Low",
            "summary": "Table specifies 8 rods/set (Sl. 1: A115/A-165) and 10 rods/set (Sl. 2-6), conflicting with RE/LF/20 (Page 9) Note 3 which states '10 to 12 rods per assembly'.",
            "printed": "8 or 10 rods/set (RE/LF/23) vs 10 to 12 rods (RE/LF/20)",
            "corrected": "Verified 8 or 10 rods/set via weight check (e.g., 8 x A115 x 40\" = 0.54 lb).",
            "action_in_svg": "Preserved verified rod counts & weights and cross-flagged RE/LF/20."
        },
    ]

    s = CadSheet(
        page_no=12,
        drg_no="RE/LF/23",
        title="ARMOURING OF DOUBLE PIN INSULATORS (AND SINGLE) AS USED IN 33 KV. LINE.",
        scale="N.T.S.",
        date="2-6-90",
        units="ALL DIMENSIONS ARE IN INCHES (WT. IN LBS).",
        orientation="portrait",
        dept="R.E. HQ.",
        reproduced_from="THIS DRG. REPRODUCED FROM DRG. NO. RE/LF/23 DATED 9-8-72 WITH REVISIONS."
    )

    s.text(565, 76, "VALUE OF 'E' STRAIGHT ARMOUR* RODS FOR ALL SIZES OF A.C.S.R. AND ALUMINIUM STRANDED", size=10.5, anchor="middle", weight="700", fill="#b45309")
    s.text(565, 94, "CONDUCTOR RANGING IN DIAMETERS FROM 0.156\" TO 0.398\" INCLUSIVE *", size=10.5, anchor="middle", weight="700", fill="#b45309", underline=True)

    def draw_pin_plan(cx: float, cy: float):
        s.circle(cx, cy, 64, cls="outline", fill="#f8fafc")
        s.circle(cx, cy, 36, cls="outline", fill="#ffffff")
        s.circle(cx, cy, 20, cls="outline", fill="#e2e8f0")
        s.centerline_cross(cx, cy, 78, 78)

    def draw_armour_span(cx: float, cy: float, half_len: float, double_ins: bool):
        # Conductor
        s.rect(cx - half_len - 55, cy - 5, 2 * half_len + 110, 10, cls="outline", fill="#cbd5e1")
        s.rect(cx - half_len, cy - 9, 2 * half_len, 18, cls="outline", fill="#f8fafc")
        for xh in range(int(cx - half_len + 8), int(cx + half_len - 8), 20):
            s.line(xh, cy - 9, xh + 12, cy + 9, cls="thin")
        # Break lines & end ferrules
        for sign in (-1, 1):
            fx = cx + sign * (half_len - 8)
            s.rect(fx - 7, cy - 13, 14, 26, cls="outline", fill="#cbd5e1")
            bx = cx + sign * (half_len * 0.65)
            s.rect(bx - 8, cy - 13, 16, 26, cls="outline", fill="#ffffff")
            s.line(bx - 3, cy - 14, bx - 3, cy + 14, cls="thin")
            s.line(bx + 3, cy - 14, bx + 3, cy + 14, cls="thin")
        # Tie bindings at insulators
        ins_centers = [cx - 88, cx + 88] if double_ins else [cx]
        for icx in ins_centers:
            for sign in (-1, 1):
                tx = icx + sign * 40
                for k in range(3):
                    s.rect(tx - 4 + k * 3.5, cy - 13, 3.5, 26, cls="outline", fill="#e2e8f0")
            s.path(f"M {icx - 42},{cy - 6} A 42,42 0 0 1 {icx + 42},{cy - 6}", cls="outline-bold", fill="none")
            s.path(f"M {icx - 8},{cy - 44} L {icx},{cy - 54} L {icx + 8},{cy - 44}", cls="outline-bold", fill="none")

    # --- FIG 1: DOUBLE SUPPORT ---
    cx = 565
    y_f1 = 220
    s.view_title(cx, 124, "FIG. 1")
    draw_pin_plan(cx - 88, y_f1)
    draw_pin_plan(cx + 88, y_f1)
    s.line(cx, y_f1 - 76, cx, y_f1 + 76, cls="center")
    draw_armour_span(cx, y_f1, 385, double_ins=True)
    s.dim_h(cx - 385, cx, y_f1 - 76, "E", side="top", offset=16, ext_y1=y_f1 - 13, ext_y2=y_f1 - 76)
    s.dim_h(cx, cx + 385, y_f1 - 76, "E", side="top", offset=16, ext_y1=y_f1 - 76, ext_y2=y_f1 - 13)
    s.dim_v(cx + 188, y_f1 - 5, y_f1 + 5, "D", side="right", offset=10, rotate_text=False)
    s.text(cx, y_f1 + 98, "FOR DOUBLE SUPPORT WITH PIN INSULATORS", size=11.5, anchor="middle", weight="700", underline=True)
    s.text(cx, y_f1 + 118, "NOTE :- ARMOURING OF 6/1 (AND 6/7 *) A.C.S.R. FOR DOUBLE PIN INSULATOR SUPPORT.", size=10, anchor="middle", weight="600", fill="#1e293b")

    # --- FIG 2: SINGLE SUPPORT ---
    y_f2 = 460
    s.view_title(cx, 370, "FIG. 2")
    draw_pin_plan(cx, y_f2)
    draw_armour_span(cx, y_f2, 365, double_ins=False)
    s.dim_h(cx - 365, cx, y_f2 - 74, "E", side="top", offset=16, ext_y1=y_f2 - 13, ext_y2=y_f2 - 74)
    s.dim_h(cx, cx + 365, y_f2 - 74, "E", side="top", offset=16, ext_y1=y_f2 - 74, ext_y2=y_f2 - 13)
    s.dim_v(cx + 125, y_f2 - 5, y_f2 + 5, "D", side="right", offset=10, rotate_text=False)
    s.text(cx, y_f2 + 92, "FOR SINGLE SUPPORT WITH PIN INSULATOR", size=11.5, anchor="middle", weight="700", underline=True)

    # --- SPECIFICATION TABLE (22 cols = 1020 px, x=55..1075) ---
    cols_p12 = [
        30,                                         # SL. NO. (0)
        48, 44, 44, 52, 56, 44, 36, 42,             # SINGLE SUPPORT (1..8) = 366
        48, 44, 44, 46, 46, 44, 36, 42,             # DOUBLE SUPPORT (9..16) = 350
        52, 58, 40,                                 # FERRULES (17..19) = 150
        54, 42,                                     # WRENCH (20..21) = 96  -> total = 992 -> scale to 1012
    ]
    # Bump slightly to 1014 px:
    cols_p12[4] = 56
    cols_p12[5] = 60
    cols_p12[13] = 50
    cols_p12[14] = 50
    cols_p12[20] = 56
    cols_p12[21] = 44  # sum = 1014 (x=58..1072)

    groups_p12 = [
        ("SL.\nNO.", 0, 1),
        ("ARMOUR ROD - SINGLE SUPPORT", 1, 8),
        ("ARMOUR RODS - DOUBLE SUPPORT", 9, 8),
        ("ARMOUR ROD\nFERRULES", 17, 3),
        ("ARMOUR ROD\nWRENCH", 20, 2),
    ]
    subs_p12 = [
        "",
        "CAT.\nNO.", "RANGE DIA.\n(IN.)", "", "DETAIL\n(IN.)", "", "ASSY.\n(IN.)", "NO./\nSET", "WT.\nLBS",
        "CAT.\nNO.", "RANGE DIA.\n(IN.)", "", "DETAIL\n(IN.)", "", "ASSY.\n(IN.)", "NO./\nSET", "WT.\nLBS",
        "FER.\nCAT.", "DIE\nCAT.", "PR.\nSZ.",
        "DIE\nCAT.", "WR.\nSZ."
    ]
    # Note: let's label Min/Max/Dia/Length/E approx cleanly in sub_headers + tier2
    subs_p12 = [
        "",
        "CAT.\nNO.", "MIN", "MAX", "DIA.", "LEN.", "E\nAPP.", "NO./\nSET", "WT.\nLBS",
        "CAT.\nNO.", "MIN", "MAX", "DIA.", "LEN.", "E\nAPP.", "NO./\nSET", "WT.\nLBS",
        "FER.\nCAT.", "DIE\nCAT.", "PR.\nSZ.",
        "DIE\nCAT.", "WR.\nSZ."
    ]
    rows_p12 = [
        ["1", "A115", ".247", ".253", ".149", "40", "20", "8", ".54", "A-165", ".247", ".253", ".149", "52", "25", "8", ".70", "K-120", "K-120", "B", "D-203", "C"],
        ["2", "A119", ".276", ".284", ".120", "45", "22", "10", ".50", "A-169", ".276", ".284", ".120", "57", "28", "10", ".63", "K-120", "K-120", "B", "D-207", "C"],
        ["3", "A-122", ".301", ".309", ".131", "45", "22", "10", ".58", "A-172", ".301", ".309", ".131", "57", "28", "10", ".76", "K-120", "K-120", "B", "D-207", "C"],
        ["4", "A-237", "0.391", "0.409", "0.173*\n0.058*", "46 1/4*\n24 1/4*\n11*", "-", "10", "0.802", "-", "-", "-", "-", "-", "-", "-", "-", "K-120", "K-120-1", "B", "D-207", "C"],
        ["5", "A-243", "0.473", "0.485", "0.206*\n0.069*", "55 3/4*\n29 1/4*\n13 1/4*", "-", "10", "1.37", "-", "-", "-", "-", "-", "-", "-", "-", "K-120", "K-120-1", "B", "D-208", "C"],
        ["6", "A-248", "0.545", "0.559", "0.237*\n0.079*", "57*\n26 1/2*\n15 1/4*", "-", "10", "1.78", "-", "-", "-", "-", "-", "-", "-", "-", "K-121", "K-121*", "B", "D-209", "C"],
    ]
    y_tbl_end = draw_grouped_table(
        s, 58, 582, cols_p12, groups_p12, subs_p12, rows_p12,
        font_size=8.3, header_size=7.8, pad_x=2.5, pad_y=4
    )

    s.draw_flag_box(58, y_tbl_end + 16, 1014, flags)
    s.draw_notes(58, 1365, 575, "NOTES:", [
        "1. THIS DRAWING IS APPLICABLE ONLY FOR 33 KV LINE AND WHEN SPAN EXCEEDS 350 FT.",
        "2. SL. NOS. 1, 2 & 3 ARE STRAIGHT ARMOUR ROD & SL. NOS. 4, 5 & 6 ARE TAPERED ARMOUR ROD (CENTER / END DIA. & TOTAL / CENTER / TAPER LENGTHS).",
        "3. THIS DRG. REPRODUCED FROM DRG. NO. RE/LF/23 DATED 9-8-72 WITH REVISIONS."
    ], font_size=9.5)
    s.draw_title_block(w=440, h=175)
    s.save("SVG/012_RE-LF-23.svg")

    save_json(12, {
        "page": 12,
        "index_sl": "12",
        "drg_no": "RE/LF/23",
        "title": "ARMOURING OF DOUBLE PIN INSULATORS (AND SINGLE) AS USED IN 33 KV. LINE.",
        "index_title": "Armouring of Pin Insulators for 33 Kv System",
        "scale": "N.T.S.",
        "units": "inch / lb",
        "date": "2-6-90",
        "reproduced_from": "RE/LF/23 DATED 9-8-72 WITH REVISIONS",
        "source_jpg": "JPEG/Microsoft Word - drawing._010.jpg",
        "svg_file": "SVG/012_RE-LF-23.svg",
        "bom_type": "Spec/Reference",
        "bom_items": [
            {"mark_no": "Sl.1", "item_name": "Straight Armour Rod Set (Single / Double)", "specification": "Cond. 0.247-0.253\"; Single A115 (8x0.149\"x40\", E=20\", 0.54 lb); Double A-165 (8x0.149\"x52\", E=25\", 0.70 lb); Ferrule/Die K-120 (B); Wrench Die D-203 (C)", "material": "Aluminium Alloy", "qty": "1", "unit": "Set", "ref_drg": "RE/LF/23", "bom_source": "Spec/Reference Table"},
            {"mark_no": "Sl.2", "item_name": "Straight Armour Rod Set (Single / Double)", "specification": "Cond. 0.276-0.284\"; Single A119 (10x0.120\"x45\", E=22\", 0.50 lb); Double A-169 (10x0.120\"x57\", E=28\", 0.63 lb); Ferrule/Die K-120 (B); Wrench Die D-207 (C)", "material": "Aluminium Alloy", "qty": "1", "unit": "Set", "ref_drg": "RE/LF/23", "bom_source": "Spec/Reference Table"},
            {"mark_no": "Sl.3", "item_name": "Straight Armour Rod Set (Single / Double)", "specification": "Cond. 0.301-0.309\"; Single A-122 (10x0.131\"x45\", E=22\", 0.58 lb); Double A-172 (10x0.131\"x57\", E=28\", 0.76 lb); Ferrule/Die K-120 (B); Wrench Die D-207 (C)", "material": "Aluminium Alloy", "qty": "1", "unit": "Set", "ref_drg": "RE/LF/23", "bom_source": "Spec/Reference Table"},
            {"mark_no": "Sl.4", "item_name": "Tapered Armour Rod Set (Single Support)", "specification": "Cond. 0.391-0.409\"; Cat. A-237 (10 rods, 0.173\" center / 0.058\" end, 46-1/4\" total / 24-1/4\" center / 11\" taper, 0.802 lb); Ferrule K-120, Die K-120-1 (B); Wrench D-207 (C)", "material": "Aluminium Alloy", "qty": "1", "unit": "Set", "ref_drg": "RE/LF/23", "bom_source": "Spec/Reference Table"},
            {"mark_no": "Sl.5", "item_name": "Tapered Armour Rod Set (Single Support)", "specification": "Cond. 0.473-0.485\"; Cat. A-243 (10 rods, 0.206\" center / 0.069\" end, 55-3/4\" total / 29-1/4\" center / 13-1/4\" taper, 1.37 lb); Ferrule K-120, Die K-120-1 (B); Wrench D-208 (C)", "material": "Aluminium Alloy", "qty": "1", "unit": "Set", "ref_drg": "RE/LF/23", "bom_source": "Spec/Reference Table"},
            {"mark_no": "Sl.6", "item_name": "Tapered Armour Rod Set (Single Support)", "specification": "Cond. 0.545-0.559\"; Cat. A-248 (10 rods, 0.237\" center / 0.079\" end, 57\" total / 26-1/2\" center / 15-1/4\" taper, 1.78 lb); Ferrule K-121, Die K-121 (printed X-121) (B); Wrench D-209 (C)", "material": "Aluminium Alloy", "qty": "1", "unit": "Set", "ref_drg": "RE/LF/23", "bom_source": "Spec/Reference Table"}
        ],
        "inconsistencies": flags,
        "notes": [
            "This drawing is applicable only for 33 kV line and when span exceeds 350 ft.",
            "Sl. Nos. 1, 2 & 3 are straight armour rod & Sl. Nos. 4, 5 & 6 are tapered armour rod.",
            "Reproduced from Drg. No. RE/LF/23 dated 9-8-72 with revisions."
        ]
    })


if __name__ == "__main__":
    gen_page_006()
    gen_page_007()
    gen_page_008()
    gen_page_009()
    gen_page_010()
    gen_page_011()
    gen_page_012()
    print("Generated Pages 6-12 SVGs and JSONs successfully.")
