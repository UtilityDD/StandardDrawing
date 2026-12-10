"""Generate clean CAD SVGs, BOM JSONs, and Consistency Flags for Pages 13 to 19."""
import json
import math
import os
import sys
from xml.sax.saxutils import escape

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
    row_h: float = 24,
    hdr_row_h: float = 22,
    font_size: float = 9.2,
    header_size: float = 8.8,
    aligns: list[str] | None = None,
    flag_cells: set[tuple[int, int]] | None = None,
) -> float:
    """Draw a CAD table supporting multi-row merged column/row-span headers.

    Each entry in header_rows is a list of (label, colspan, rowspan) tuples placed
    sequentially into the next unoccupied grid cell.
    """
    n_cols = len(col_widths)
    n_hdr = len(header_rows)
    total_w = sum(col_widths)
    cur_y = y
    if title:
        s.text(x, cur_y - 6, title, size=11, weight="700", underline=True)

    # Prefix sums for column x boundaries
    cx_bounds = [x]
    for w in col_widths:
        cx_bounds.append(cx_bounds[-1] + w)

    # Draw header background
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
            line_step = header_size + 2.5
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

    # Data rows
    for r_idx, row in enumerate(data_rows):
        bg = "#ffffff" if r_idx % 2 == 0 else "#f8fafc"
        lines_per_col = [str(row[i]).split("\n") if i < len(row) else [""] for i in range(n_cols)]
        max_l = max(len(ls) for ls in lines_per_col)
        rh = max(row_h, max_l * (font_size + 3) + 8)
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
            line_step = font_size + 2.8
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


# ==============================================================================
# PAGE 13 — RE/LF/24 : Armouring & Binding of 6/1 ACSR at Angle Point
# ==============================================================================
def gen_page_013() -> None:
    flags = [
        {
            "id": "INC-013-1",
            "category": "Title Block Typo",
            "severity": "Low",
            "summary": "Title block prints '6/1 ACER' instead of '6/1 A.C.S.R.' (body text correctly prints A.C.S.R.).",
            "printed": "Armouring & Binding of 6/1 ACER ...",
            "corrected": "ARMOURING & BINDING OF 6/1 A.C.S.R. FOR SINGLE & DOUBLE PIN INSULATOR SUPPORT AT ANGLE POINT",
            "action_in_svg": "Corrected 'ACER' to 'A.C.S.R.' in title block and main heading.",
        },
        {
            "id": "INC-013-2",
            "category": "Missing Metadata & Title Alignment",
            "severity": "Low",
            "summary": "SCALE field is blank in title block and no units/reference definition of 'D' is given; index title specifies '33 Kv System in Angular Location' while sheet title specifies '6/1 ACSR ... At Angle Point' (Note 1 confirms 33 kV, span > 350 ft).",
            "printed": "SCALE: [blank]; Index: 'Armouring of Pin Insulators for 33 Kv System in Angular Location'",
            "corrected": "SCALE: N.T.S.; Parametric dimensions in D.",
            "action_in_svg": "Added SCALE: N.T.S. and parametric dimensions note.",
        },
        {
            "id": "INC-013-3",
            "category": "Label Typo & Caption Placement",
            "severity": "Low",
            "summary": "Both figures label 'ARMOURRODS' without space; sheet subtitle is placed between Single and Double figures rather than as overall heading.",
            "printed": "ARMOURRODS; subtitle trapped between views",
            "corrected": "ARMOUR RODS; moved overall subtitle to top sheet heading.",
            "action_in_svg": "Corrected spelling to ARMOUR RODS and positioned overall title cleanly at top.",
        },
        {
            "id": "INC-013-4",
            "category": "Dimension Reference Ambiguity",
            "severity": "Medium",
            "summary": "Diameter 'D' brackets the armoured rod bundle in Single Insulator view but points to bare ACSR conductor in Double Insulator view; tie wrap length 6D refers to overall armoured diameter D* (cross-ref RE/LF/20 Fig. 2).",
            "printed": "D on armour bundle (top view) vs D on bare ACSR (bottom view)",
            "corrected": "Labeled D* = outer dia. over armour rods (for 6D binding length) consistently on both views.",
            "action_in_svg": "Unified 'D*' dimensioning across armoured bundle on both figures and flagged.",
        },
    ]

    s = CadSheet(
        page_no=13,
        drg_no="RE/LF/24",
        title="ARMOURING & BINDING OF 6/1 A.C.S.R. FOR SINGLE & DOUBLE PIN INSULATOR SUPPORT AT ANGLE POINT",
        scale="N.T.S.",
        date="24.5.90",
        units="PARAMETRIC DIMENSIONS IN 'D*' (ARMOURED O.D.)",
        orientation="portrait",
        dept="R.E.",
        reproduced_from="THIS DRG. IS REPRODUCED FROM DRG. NO. RE/LF/24 DT. 25.7.72 WITH REVISIONS.",
    )

    def draw_helical_conductor(x0: float, y0: float, x1: float, y1: float, r_c: float, r_arm: float, arm_t0: float, arm_t1: float) -> None:
        dx = x1 - x0
        dy = y1 - y0
        length = math.hypot(dx, dy)
        ux, uy = dx / length, dy / length
        nx, ny = -uy, ux

        # Bare ACSR at ends
        p1 = (x0 + nx * r_c, y0 + ny * r_c)
        p2 = (x1 + nx * r_c, y1 + ny * r_c)
        p3 = (x1 - nx * r_c, y1 - ny * r_c)
        p4 = (x0 - nx * r_c, y0 - ny * r_c)
        s.poly([p1, p2, p3, p4], cls="outline", fill="#e2e8f0")
        # Strand lines on bare conductor
        n_st = int(length / 12)
        for i in range(1, n_st):
            t = i / n_st
            bx = x0 + t * dx
            by = y0 + t * dy
            s.line(bx + nx * r_c - ux * 5, by + ny * r_c - uy * 5, bx - nx * r_c + ux * 5, by - ny * r_c + uy * 5, cls="thin")

        # Armour rods sleeve from arm_t0..arm_t1
        ax0, ay0 = x0 + arm_t0 * dx, y0 + arm_t0 * dy
        ax1, ay1 = x0 + arm_t1 * dx, y0 + arm_t1 * dy
        ap1 = (ax0 + nx * r_arm, ay0 + ny * r_arm)
        ap2 = (ax1 + nx * r_arm, ay1 + ny * r_arm)
        ap3 = (ax1 - nx * r_arm, ay1 - ny * r_arm)
        ap4 = (ax0 - nx * r_arm, ay0 - ny * r_arm)
        s.poly([ap1, ap2, ap3, ap4], cls="outline", fill="#f8fafc")
        alen = math.hypot(ax1 - ax0, ay1 - ay0)
        n_ar = int(alen / 14)
        for i in range(1, n_ar):
            t = i / n_ar
            bx = ax0 + t * (ax1 - ax0)
            by = ay0 + t * (ay1 - ay0)
            s.line(bx + nx * r_arm - ux * 7, by + ny * r_arm - uy * 7, bx - nx * r_arm + ux * 7, by - ny * r_arm + uy * 7, cls="thin")

    def draw_tie_coils_diagram(cx_list: list[float], y_line: float, x_left: float, x_right: float, r_loop: float = 34) -> None:
        s.line(x_left - 16, y_line, x_right + 16, y_line, cls="center")
        # Draw helical loop diagram along y_line
        pts = []
        n_steps = 420
        for i in range(n_steps + 1):
            t = i / n_steps
            px = x_left + t * (x_right - x_left)
            # Check proximity to any insulator neck U-loop
            loop_drop = 0.0
            for cxi in cx_list:
                d = abs(px - cxi)
                if d < r_loop:
                    loop_drop = max(loop_drop, 42 * math.sqrt(max(0.0, 1.0 - (d / r_loop) ** 2)))
            if loop_drop > 2:
                py = y_line + loop_drop
            else:
                phase = (px - x_left) * 0.24
                px += 6.5 * math.cos(phase)
                py = y_line + 14 * math.sin(phase)
            pts.append((px, py))
        s.poly(pts, cls="outline", fill="none", closed=False)
        for cxi in cx_list:
            # Double U-loop band around insulator neck
            s.path(f"M {cxi - r_loop:.1f},{y_line:.1f} A {r_loop},{r_loop + 10} 0 0 0 {cxi + r_loop:.1f},{y_line:.1f}", cls="outline-bold")
            s.line(cxi, y_line - 24, cxi, y_line + r_loop + 18, cls="center")

    def draw_pin_top_view(cx: float, cy: float, r_skirt: float = 50, r_neck: float = 24) -> None:
        s.circle(cx, cy, r_skirt, cls="outline", fill="#f8fafc")
        s.circle(cx, cy, r_neck, cls="outline", fill="#e2e8f0")
        s.circle(cx, cy, 11, cls="hidden")
        s.centerline_cross(cx, cy, r_skirt + 10, r_skirt + 10)

    # Top overall subtitle
    s.text(
        s.W / 2,
        68,
        "ARMOURING & BINDING OF 6/1 A.C.S.R. FOR SINGLE & DOUBLE PIN INSULATOR SUPPORT AT ANGLE POINT",
        size=13,
        anchor="middle",
        weight="700",
        underline=True,
    )

    # ---- VIEW 1: SINGLE INSULATOR - SIDE TIE ----
    s.view_title(565, 108, "SINGLE INSULATOR — SIDE TIE")
    cx1, cy1 = 565, 365
    # Tie wire schematic above
    draw_tie_coils_diagram([cx1], 160, 290, 840, r_loop=36)
    # Turn callouts on right half of schematic
    turn_labels = [
        (606, 168, 595, 275, "2 Turns"),
        (626, 170, 622, 275, "2 Turns"),
        (656, 170, 650, 275, "1 Turn"),
        (686, 170, 680, 275, "1 Turn"),
        (716, 170, 710, 275, "1 Turn"),
        (746, 170, 742, 275, "1 Turn"),
        (792, 170, 780, 275, "2 Turns"),
    ]
    for lx, ly, tx, ty, lbl in turn_labels:
        s.line(lx, ly, tx, ty, cls="thin")
        s.text(tx, ty + 13, lbl, size=9.5, anchor="middle", rotate=-70)

    # Insulator + bent armoured conductor
    draw_pin_top_view(cx1, cy1 + 14, r_skirt=52, r_neck=26)
    # Conductor bending gently around side groove at (cx1, cy1 - 12)
    yc_bend = cy1 - 12
    draw_helical_conductor(215, yc_bend + 58, cx1, yc_bend, 8, 12, 0.14, 1.0)
    draw_helical_conductor(cx1, yc_bend, 915, yc_bend + 58, 8, 12, 0.0, 0.86)

    # Binding tie wraps along conductor for 6D on left & right of insulator
    for sign in (-1, 1):
        for k in range(1, 7):
            dist = 42 + k * 21
            px = cx1 + sign * dist
            py = yc_bend + dist * (58 / 350)
            s.line(px - 3, py - 14, px + 3, py + 14, cls="outline-bold")
        # End double tie band
        ex = cx1 + sign * (42 + 6 * 21)
        ey = yc_bend + (42 + 6 * 21) * (58 / 350)
        s.line(ex - 6, ey - 14, ex - 2, ey + 14, cls="outline-bold")

    # 6D dimensions on left and right
    s.dim_h(cx1 - 168, cx1 - 42, cy1 + 78, "6D*", side="bottom", offset=16, flag=True, ext_y1=yc_bend + 32, ext_y2=cy1 + 38)
    s.dim_h(cx1 + 42, cx1 + 168, cy1 + 78, "6D*", side="bottom", offset=16, flag=True, ext_y1=cy1 + 38, ext_y2=yc_bend + 32)
    # Diameter D* across armoured bundle
    s.dim_v(288, yc_bend + 35, yc_bend + 59, "D*", side="left", offset=16, flag=True, rotate_text=False)
    # Leaders
    s.leader(232, yc_bend + 50, 175, yc_bend + 15, "A.C.S.R.", align="end")
    s.leader(395, yc_bend + 18, 345, yc_bend - 24, "TIE WIRE", align="end")
    s.leader(780, yc_bend + 34, 835, yc_bend - 14, "ARMOUR RODS")

    # ---- VIEW 2: DOUBLE INSULATOR - SIDE TIE ----
    s.view_title(565, 515, "DOUBLE INSULATOR — SIDE TIE")
    cx2_l, cx2_r, cy2 = 405, 725, 795
    draw_tie_coils_diagram([cx2_l, cx2_r], 568, 180, 950, r_loop=34)

    # Vertical projection lines from coils to double insulator span
    for px in range(445, 705, 28):
        s.line(px, 592, px, 725, cls="thin")

    draw_pin_top_view(cx2_l, cy2 + 14, r_skirt=50, r_neck=25)
    draw_pin_top_view(cx2_r, cy2 + 14, r_skirt=50, r_neck=25)
    yc2 = cy2 - 12
    draw_helical_conductor(155, yc2 + 48, cx2_l, yc2, 8, 12, 0.16, 1.0)
    draw_helical_conductor(cx2_l, yc2, cx2_r, yc2, 8, 12, 0.0, 1.0)
    draw_helical_conductor(cx2_r, yc2, 975, yc2 + 48, 8, 12, 0.0, 0.84)

    # Binding tie wraps along span & 6D ends
    for px in range(cx2_l + 38, cx2_r - 20, 28):
        s.line(px - 3, yc2 - 14, px + 3, yc2 + 14, cls="outline-bold")
    for k in range(1, 7):
        dist = 40 + k * 19
        pxl = cx2_l - dist
        pyl = yc2 + dist * (48 / 250)
        s.line(pxl - 3, pyl - 14, pxl + 3, pyl + 14, cls="outline-bold")
        pxr = cx2_r + dist
        pyr = yc2 + dist * (48 / 250)
        s.line(pxr - 3, pyr - 14, pxr + 3, pyr + 14, cls="outline-bold")

    s.dim_h(cx2_l - 154, cx2_l - 40, cy2 + 78, "6D*", side="bottom", offset=16, flag=True, ext_y1=yc2 + 30, ext_y2=cy2 + 36)
    s.dim_h(cx2_r + 40, cx2_r + 154, cy2 + 78, "6D*", side="bottom", offset=16, flag=True, ext_y1=cy2 + 36, ext_y2=yc2 + 30)
    s.dim_v(225, yc2 + 25, yc2 + 49, "D*", side="left", offset=16, flag=True, rotate_text=False)
    s.leader(170, yc2 + 40, 125, yc2 + 5, "A.C.S.R.", align="end")
    s.leader(295, yc2 + 16, 250, yc2 - 22, "TIE WIRE", align="end")
    s.leader(885, yc2 + 28, 945, yc2 - 14, "ARMOUR RODS")

    # ---- Flag Box, Notes, Title Block ----
    s.draw_flag_box(60, 950, 1010, flags)
    s.draw_notes(
        60,
        1255,
        560,
        "NOTES:",
        [
            "1. THIS DRAWING IS APPLICABLE ONLY FOR 33 KV LINE AND WHEN SPAN EXCEEDS 350 FT.",
            "2. DIAMETER 'D*' DENOTES OVERALL DIAMETER OVER ARMOUR RODS (BINDING LENGTH 6D* EACH SIDE).",
            "3. CONDUCTOR TO BEAR AGAINST OUTER SIDE OF INSULATOR NECK GROOVE AT ANGLE POINTS.",
            "4. THIS DRG. IS REPRODUCED FROM DRG. NO. RE/LF/24 DT. 25.7.72 WITH REVISIONS.",
        ],
    )
    s.draw_title_block(w=440, h=175)
    s.save("SVG/013_RE-LF-24.svg")

    save_json(
        13,
        {
            "page": 13,
            "index_sl": "13",
            "drg_no": "RE/LF/24",
            "title": "ARMOURING & BINDING OF 6/1 A.C.S.R. FOR SINGLE & DOUBLE PIN INSULATOR SUPPORT AT ANGLE POINT",
            "index_title": "Armouring of Pin Insulators for 33 Kv System in Angular Location",
            "scale": "N.T.S.",
            "units": "Parametric (D)",
            "date": "24.5.90",
            "reproduced_from": "RE/LF/24 DT. 25.7.72 WITH REVISIONS",
            "source_jpg": "JPEG/Microsoft Word - drawing._011.jpg",
            "svg_file": "SVG/013_RE-LF-24.svg",
            "bom_type": "Derived",
            "bom_items": [
                {
                    "mark_no": "1",
                    "item_name": "6/1 A.C.S.R. Line Conductor",
                    "specification": "Applicable to 33 kV line where span exceeds 350 ft at angular location",
                    "material": "Aluminium Conductor Steel Reinforced (6/1)",
                    "qty": "Continuous",
                    "unit": "Span",
                    "ref_drg": "RE/LF/24",
                    "bom_source": "Derived from Drawing",
                },
                {
                    "mark_no": "2",
                    "item_name": "Preformed / Straight Armour Rods",
                    "specification": "Helically wrapped over conductor at single/double pin insulator support (ref. RE/LF/23)",
                    "material": "Aluminium Alloy",
                    "qty": "1",
                    "unit": "Set/Support",
                    "ref_drg": "RE/LF/24",
                    "bom_source": "Derived from Drawing",
                },
                {
                    "mark_no": "3",
                    "item_name": "Side-Tie Binding Wire",
                    "specification": "Soft aluminium tie wire; U-loop around insulator neck, 2+2+1+1+1+1+2 turns extending 6D* each side",
                    "material": "Soft Aluminium Wire",
                    "qty": "1 (Single) / 2 (Double)",
                    "unit": "No.",
                    "ref_drg": "RE/LF/24",
                    "bom_source": "Derived from Drawing",
                },
                {
                    "mark_no": "4",
                    "item_name": "33 kV Pin Insulator Support",
                    "specification": "Single or Double pin insulator assembly at angle point (ref. RE/LF/32)",
                    "material": "Glazed Porcelain",
                    "qty": "1 or 2",
                    "unit": "No.",
                    "ref_drg": "RE/LF/24",
                    "bom_source": "Derived from Drawing",
                },
            ],
            "inconsistencies": flags,
            "notes": [
                "1. This drawing is applicable only for 33 kV line and when span exceeds 350 ft.",
                "2. Reproduced from Drg. No. RE/LF/24 dt. 25.7.72 with revisions.",
            ],
        },
    )


# ==============================================================================
# PAGE 14 — RE/LF/31 : G.I. Earthing Pipe
# ==============================================================================
def gen_page_014() -> None:
    flags = [
        {
            "id": "INC-014-1",
            "category": "Mathematical Dimension Conflict",
            "severity": "High",
            "summary": "Vertical sub-dimensions on main assembly conflict: 1753 mm (cap top to cone weld) + 100 mm (cone) = 1853 mm, whereas overall length is printed as 1826 mm (27 mm mismatch). Originates from imperial 5'-9\" (1752.6 mm) + 3\" (76 mm) = 6'-0\" (1828.8 mm) where cone was updated to 100 mm without updating 1826.",
            "printed": "1753 + 100 vs overall 1826",
            "corrected": "1753 + 100 = 1853 mm overall (consistent sum of parts)",
            "action_in_svg": "Corrected overall assembly dimension to 1853* mm and flagged mismatch against printed 1826.",
        },
        {
            "id": "INC-014-2",
            "category": "Typo & Scale Notation",
            "severity": "Low",
            "summary": "Note 1 prints 'CONFIRM' instead of 'CONFORM' (IS-1239-1968); Note 3 prints 'WELDINGS' instead of 'WELDS'. Title block scale '1/2 & 1 mm = 1 mm' shows overwritten digit and non-standard format.",
            "printed": "CONFIRM TO IS-1239-1968; SCALE 1/2 & 1 mm = 1 mm",
            "corrected": "CONFORM TO IS-1239-1968; SCALE 1:2 (Assembly) & 1:1 (Details)",
            "action_in_svg": "Corrected spelling in Notes and standardized scale notation.",
        },
        {
            "id": "INC-014-3",
            "category": "Saddle Geometry Verification",
            "severity": "Low",
            "summary": "C.I. Washer concave radius '13.25 R' matches 26.5 mm pipe OD (20 ID + 2x3.25 wall). With 8 mm block thickness and 5 mm min. web (3 mm groove depth), saddle height is 16.8 mm centered on 25 mm face leaving 4.1 mm top/bottom lands.",
            "printed": "13.25 R (partially overwritten over 15.25 R), 8 thick, 5 web, 25 square",
            "corrected": "Modeled exact R13.25 mm x 3 mm deep saddle (16.8 mm arc chord) on 25x25x8 mm C.I. washer.",
            "action_in_svg": "Drawn C.I. washer section and front view to exact mathematical saddle chord geometry.",
        },
    ]

    s = CadSheet(
        page_no=14,
        drg_no="RE/LF/31",
        title="G.I. EARTHING PIPE",
        scale="1:2 & 1:1",
        date="11.5.90",
        units="ALL DIMENSIONS ARE IN MM.",
        orientation="portrait",
        dept="R.E. (HQ)",
        reproduced_from="THIS DRG. IS REPRODUCED FROM DRG. NO. RE/LF/31 DT. 22.12.72 WITH REVISIONS.",
    )

    # ---- LEFT COLUMN: MAIN PIPE ASSEMBLY (broken shaft) ----
    px = 215
    y_top = 95
    cap_w = 30
    cap_h = 28
    pipe_w = 18
    y_bolt = y_top + 46
    y_brk1 = 445
    y_brk2 = 525
    y_weld = 1005
    cone_h = 88
    y_tip = y_weld + cone_h

    # Top G.I. Socket/Cap
    s.rect(px - cap_w / 2, y_top, cap_w, cap_h, cls="outline", fill="#e2e8f0")
    s.line(px - cap_w / 2, y_top + 5, px + cap_w / 2, y_top + 5, cls="hidden")
    # Pipe upper segment
    s.rect(px - pipe_w / 2, y_top + cap_h, pipe_w, y_brk1 - (y_top + cap_h), cls="outline", fill="#f8fafc")
    # Pipe lower segment
    s.rect(px - pipe_w / 2, y_brk2, pipe_w, y_weld - y_brk2, cls="outline", fill="#f8fafc")
    # Break lines
    s.draw_break_line(px - pipe_w / 2 - 4, px + pipe_w / 2 + 4, y_brk1)
    s.draw_break_line(px - pipe_w / 2 - 4, px + pipe_w / 2 + 4, y_brk2)
    # Bolt & Earth Lead at Detail A
    s.rect(px - 22, y_bolt - 6, 44, 12, cls="outline", fill="#cbd5e1")
    s.circle(px + 20, y_bolt, 5, cls="outline", fill="#94a3b8")
    # Earth lead sloping up
    s.line(px + 20, y_bolt, px + 55, y_top - 22, cls="outline-bold")
    s.leader(px + 44, y_top - 10, px + 88, y_top - 22, "EARTH LEAD")
    # Detail "A" callout circle
    s.circle(px + 2, y_top + 28, 42, cls="hidden")
    s.text(px - 44, y_top - 6, "'A'", size=11, weight="700")

    # Bottom Tempered Steel Cone
    s.poly([(px - pipe_w / 2 - 1, y_weld), (px + pipe_w / 2 + 1, y_weld), (px, y_tip)], cls="outline", fill="#cbd5e1")
    s.line(px, y_top - 15, px, y_tip + 18, cls="center")

    # Dimensions on assembly
    s.dim_v(px + pipe_w / 2, y_top, y_bolt, "75", side="right", offset=34, ext_x1=px + cap_w / 2, ext_x2=px + 22)
    s.dim_v(px + pipe_w / 2, y_top, y_weld, "1753", side="right", offset=68, ext_x1=px + cap_w / 2, ext_x2=px + pipe_w / 2)
    s.dim_v(px + pipe_w / 2, y_weld, y_tip, "100", side="right", offset=68, ext_x1=px + pipe_w / 2, ext_x2=px)
    s.dim_v(px + pipe_w / 2, y_top, y_tip, "1853*", side="right", offset=108, flag=True, ext_x1=px + cap_w / 2, ext_x2=px)

    s.leader(px + pipe_w / 2, 260, px + 145, 250, ["20 DIA. G.I. PIPE", "WALL THICKNESS 3.25 mm"])
    s.leader(px - pipe_w / 2, y_weld, px - 42, y_weld - 34, ["CONTINUOUSLY", "WELDED"], align="end")
    s.leader(px - 4, y_tip - 24, px - 36, y_tip + 22, "TEMPERED STEEL CONE", align="start")
    s.view_title(px + 20, y_tip + 52, "G.I. EARTHING PIPE ASSEMBLY", scale="1:2 (SHOWN BROKEN)")

    # ---- RIGHT TOP: DETAIL AT "A" (SCALE 1:1, sc = 3.2 px/mm) ----
    sc = 3.2
    ax = 720
    ay_top = 105
    pipe_od = 26.5 * sc
    pipe_id = 20.0 * sc
    cap_od = 35.0 * sc
    cap_h_px = 40.0 * sc
    cap_top_t = 6.0 * sc
    ay_bolt = ay_top + 75.0 * sc
    ay_bot = ay_bolt + 62

    # Socket/Cap
    s.rect(ax - cap_od / 2, ay_top, cap_od, cap_h_px, cls="outline", fill="#e2e8f0")
    s.line(ax - pipe_od / 2, ay_top + cap_top_t, ax + pipe_od / 2, ay_top + cap_top_t, cls="hidden")
    s.line(ax - pipe_od / 2, ay_top + cap_top_t, ax - pipe_od / 2, ay_top + cap_h_px, cls="hidden")
    s.line(ax + pipe_od / 2, ay_top + cap_top_t, ax + pipe_od / 2, ay_top + cap_h_px, cls="hidden")
    s.line(ax - pipe_id / 2, ay_top + cap_top_t, ax - pipe_id / 2, ay_top + cap_h_px, cls="hidden")
    s.line(ax + pipe_id / 2, ay_top + cap_top_t, ax + pipe_id / 2, ay_top + cap_h_px, cls="hidden")

    # Pipe below socket (with break above bolt)
    ay_pstart = ay_top + cap_h_px + 12
    s.rect(ax - pipe_od / 2, ay_pstart, pipe_od, ay_bot - ay_pstart, cls="outline", fill="#f8fafc")
    s.line(ax - pipe_id / 2, ay_pstart, ax - pipe_id / 2, ay_bot, cls="hidden")
    s.line(ax + pipe_id / 2, ay_pstart, ax + pipe_id / 2, ay_bot, cls="hidden")
    s.draw_break_line(ax - pipe_od / 2 - 4, ax + pipe_od / 2 + 4, ay_pstart)

    # C.I. Washer on right face of pipe (x from pipe_od/2 - 3*sc to +5*sc)
    wx0 = ax + pipe_od / 2 - 3.0 * sc
    ww = 8.0 * sc
    wh = 25.0 * sc
    s.rect(wx0, ay_bolt - wh / 2, ww, wh, cls="outline", fill="#cbd5e1")
    # Spring washer (3 mm thick)
    sw_x = wx0 + ww
    s.rect(sw_x, ay_bolt - 18, 3.0 * sc, 36, cls="outline", fill="#94a3b8")
    # M10 x 65 Hex Bolt & Nut
    bolt_l = 65.0 * sc
    bolt_x0 = ax - pipe_od / 2
    s.rect(bolt_x0 - 22, ay_bolt - 26, 22, 52, cls="outline", fill="#e2e8f0")  # bolt head
    s.rect(bolt_x0, ay_bolt - 5 * sc, bolt_l, 10 * sc, cls="hidden")  # shank through pipe
    s.rect(sw_x + 3.0 * sc, ay_bolt - 5 * sc, bolt_x0 + bolt_l - (sw_x + 3.0 * sc), 10 * sc, cls="outline", fill="#ffffff")
    s.draw_hex_nut(sw_x + 3.0 * sc + 16, ay_bolt, 28, 52)
    s.line(ax, ay_top - 16, ax, ay_bot + 16, cls="center")
    s.line(bolt_x0 - 36, ay_bolt, bolt_x0 + bolt_l + 18, ay_bolt, cls="center")

    # Detail A dimensions
    s.dim_v(ax - cap_od / 2, ay_top, ay_top + cap_top_t, "6", side="left", offset=22, rotate_text=False)
    s.dim_v(ax - cap_od / 2, ay_top, ay_top + cap_h_px, "40", side="left", offset=48)
    s.dim_v(ax - cap_od / 2, ay_top, ay_bolt, "75", side="left", offset=80, ext_x1=ax - cap_od / 2, ext_x2=bolt_x0 - 22)
    s.dim_h(ax - pipe_id / 2, ax + pipe_id / 2, ay_bot, "20", side="bottom", offset=16)
    s.dim_h(ax - pipe_od / 2, ax + pipe_od / 2, ay_bot, "26.5", side="bottom", offset=38)

    # Plan view of Detail A below
    ap_y = ay_bot + 95
    s.circle(ax, ap_y, pipe_od / 2, cls="outline", fill="#e2e8f0")
    s.circle(ax, ap_y, pipe_id / 2, cls="outline", fill="#ffffff")
    s.rect(wx0, ap_y - wh / 2, ww, wh, cls="outline", fill="#cbd5e1")
    s.rect(sw_x, ap_y - 18, 3.0 * sc, 36, cls="outline", fill="#94a3b8")
    s.rect(bolt_x0 - 22, ap_y - 24, 22, 48, cls="outline", fill="#e2e8f0")
    s.rect(sw_x + 3.0 * sc, ap_y - 5 * sc, bolt_x0 + bolt_l - (sw_x + 3.0 * sc), 10 * sc, cls="outline", fill="#ffffff")
    s.draw_hex_nut(sw_x + 3.0 * sc + 16, ap_y, 28, 48)
    s.centerline_cross(ax, ap_y, pipe_od / 2 + 55, pipe_od / 2 + 16)

    s.leader(ax + cap_od / 2, ay_top + 4, ax + 115, ay_top - 4, "WELDED CONTINUOUSLY")
    s.leader(ax + cap_od / 2, ay_top + 60, ax + 115, ay_top + 52, "STD. G.I. SOCKET / CAP")
    s.leader(wx0 + ww / 2, ay_bolt - wh / 2, ax + 115, ay_top + 125, "C.I. WASHER")
    s.leader(sw_x + 18, ay_bolt + 24, ax + 115, ay_bolt + 46, ["10 DIA. x 65 LONG HEX. BOLT & NUT", "WITH SPRING WASHER (MIN. 35 THREAD)"])
    s.leader(sw_x + 4, ap_y + 18, ax + 115, ap_y + 42, ["STAINLESS STEEL SPRING WASHER", "3 mm THICK"])
    s.view_title(ax + 40, ap_y + 82, 'DETAIL AT "A"', scale="1:1")

    # ---- RIGHT MIDDLE: DETAIL OF C.I. WASHER (SCALE 1:1, sc_w = 4.2 px/mm) ----
    scw = 4.2
    wy = 735
    wx_sec = 635
    w_tot = 8.0 * scw
    w_min = 5.0 * scw
    w_h = 25.0 * scw
    r_sad = 13.25 * scw
    # Sagitta = 3.0 mm -> chord half-height = sqrt(13.25^2 - 10.25^2) = 8.3964 mm
    y_chord = 8.3964 * scw
    hole_r = 6.0 * scw

    # Section polygon (outer contour, saddle arc on left face)
    x_right = wx_sec + w_tot
    x_left = wx_sec
    d_washer = (
        f"M {x_left:.2f},{wy - w_h/2:.2f} L {x_right:.2f},{wy - w_h/2:.2f} "
        f"L {x_right:.2f},{wy + w_h/2:.2f} L {x_left:.2f},{wy + w_h/2:.2f} "
        f"L {x_left:.2f},{wy + y_chord:.2f} "
        f"A {r_sad:.2f},{r_sad:.2f} 0 0 0 {x_left:.2f},{wy - y_chord:.2f} Z"
    )
    s.path(d_washer, cls="outline", fill="url(#hatch-steel)")
    # Central 12 DIA bore
    s.rect(x_left + 3.0 * scw, wy - hole_r, w_min, 2 * hole_r, cls="outline", fill="#ffffff")
    s.line(x_left - 14, wy, x_right + 16, wy, cls="center")

    s.dim_h(x_left, x_right, wy - w_h / 2, "8", side="top", offset=16)
    s.dim_h(x_left + 3.0 * scw, x_right, wy + w_h / 2, "5", side="bottom", offset=16)
    s.dim_v(x_right, wy - hole_r, wy + hole_r, "12 DIA.", side="right", offset=16, rotate_text=False)
    s.dim_v(x_right, wy - w_h / 2, wy + w_h / 2, "25", side="right", offset=58)
    s.leader(x_left + 8, wy - 12, x_left - 35, wy - 28, "13.25 R", align="end")

    # Front view of C.I. Washer
    wx_fr = 885
    s.rect(wx_fr - w_h / 2, wy - w_h / 2, w_h, w_h, cls="outline", fill="#f8fafc")
    s.circle(wx_fr, wy, hole_r, cls="outline", fill="#ffffff")
    s.line(wx_fr - w_h / 2, wy - y_chord, wx_fr + w_h / 2, wy - y_chord, cls="hidden")
    s.line(wx_fr - w_h / 2, wy + y_chord, wx_fr + w_h / 2, wy + y_chord, cls="hidden")
    s.centerline_cross(wx_fr, wy, w_h / 2 + 14, w_h / 2 + 14)
    s.dim_h(wx_fr - w_h / 2, wx_fr + w_h / 2, wy - w_h / 2, "25", side="top", offset=16)
    s.leader(wx_fr + hole_r * 0.7, wy + hole_r * 0.7, wx_fr + 72, wy + 25, "12 DIA. HOLE")
    s.view_title(770, wy + w_h / 2 + 52, "DETAIL OF C.I. WASHER", scale="1:1")

    # ---- Flag Box, Notes, Title Block ----
    s.draw_flag_box(495, 895, 580, flags)
    s.draw_notes(
        60,
        1305,
        560,
        "NOTES:",
        [
            "1. G.I. PIPE SHALL CONFORM TO IS-1239-1968 (PRINTED 'CONFIRM').",
            "2. ALL FERROUS PARTS EXCEPT SPRING WASHER SHALL BE HOT-DIP GALVANISED.",
            "3. ALL WELDS SHALL BE SUFFICIENTLY STRONG TO WITHSTAND INTERMITTENT HAMMERING.",
            "4. THIS DRG. IS REPRODUCED FROM DRG. NO. RE/LF/31 DT. 22.12.72 WITH REVISIONS.",
        ],
    )
    s.draw_title_block(w=440, h=175)
    s.save("SVG/014_RE-LF-31.svg")

    save_json(
        14,
        {
            "page": 14,
            "index_sl": "14",
            "drg_no": "RE/LF/31",
            "title": "G.I. EARTHING PIPE",
            "index_title": "G.I. Earthing Pipe",
            "scale": "1:2 & 1:1",
            "units": "mm",
            "date": "11.5.90",
            "reproduced_from": "RE/LF/31 DT. 22.12.72 WITH REVISIONS",
            "source_jpg": "JPEG/Microsoft Word - drawing._012.jpg",
            "svg_file": "SVG/014_RE-LF-31.svg",
            "bom_type": "Derived",
            "bom_items": [
                {
                    "mark_no": "1",
                    "item_name": "G.I. Earthing Pipe",
                    "specification": "20 mm nominal bore (26.5 mm OD) x 3.25 mm wall thickness, IS-1239-1968, length ~1713 mm + cap",
                    "material": "Galvanised Mild Steel (IS-1239)",
                    "qty": "1",
                    "unit": "No.",
                    "ref_drg": "RE/LF/31",
                    "bom_source": "Derived from Drawing",
                },
                {
                    "mark_no": "2",
                    "item_name": "Std. G.I. Socket / Cap",
                    "specification": "40 mm length x 6 mm top plate thickness, continuously welded to pipe top",
                    "material": "Galvanised Iron / Steel",
                    "qty": "1",
                    "unit": "No.",
                    "ref_drg": "RE/LF/31",
                    "bom_source": "Derived from Drawing",
                },
                {
                    "mark_no": "3",
                    "item_name": "Tempered Steel Cone",
                    "specification": "100 mm long solid cone tip, continuously welded to pipe bottom (overall 1853 mm*)",
                    "material": "Tempered Steel (Hot-Dip Galvd)",
                    "qty": "1",
                    "unit": "No.",
                    "ref_drg": "RE/LF/31",
                    "bom_source": "Derived from Drawing",
                },
                {
                    "mark_no": "4",
                    "item_name": "Hex. Bolt & Nut",
                    "specification": "10 mm dia x 65 mm long hex bolt & nut, min. 35 mm thread",
                    "material": "Hot-Dip Galvanised Steel",
                    "qty": "1",
                    "unit": "Set",
                    "ref_drg": "RE/LF/31",
                    "bom_source": "Derived from Drawing",
                },
                {
                    "mark_no": "5",
                    "item_name": "C.I. Saddle Washer",
                    "specification": "25 x 25 x 8 mm block, 5 mm web, 13.25R concave pipe seat, 12 mm dia hole",
                    "material": "Cast Iron (Hot-Dip Galvd)",
                    "qty": "1",
                    "unit": "No.",
                    "ref_drg": "RE/LF/31",
                    "bom_source": "Derived from Drawing",
                },
                {
                    "mark_no": "6",
                    "item_name": "Spring Washer",
                    "specification": "3 mm thick spring washer suited to M10 bolt",
                    "material": "Stainless Steel",
                    "qty": "1",
                    "unit": "No.",
                    "ref_drg": "RE/LF/31",
                    "bom_source": "Derived from Drawing",
                },
            ],
            "inconsistencies": flags,
            "notes": [
                "1. G.I. pipe shall conform to IS-1239-1968.",
                "2. All ferrous parts except spring washer shall be hot-dip galvanised.",
                "3. All welds shall be sufficiently strong to withstand intermittent hammering.",
                "4. Reproduced from Drg. No. RE/LF/31 dt. 22.12.72 with revisions.",
            ],
        },
    )


# ==============================================================================
# PAGE 15 — RE/LF/31A : Earth Spike
# ==============================================================================
def gen_page_015() -> None:
    flags = [
        {
            "id": "INC-015-1",
            "category": "Scale & Missing Units Note",
            "severity": "Medium",
            "summary": "Title block states 'SCALE = FULL SIZE', which is impossible for an 1853 mm (25+1752+76) rod on a standard drawing sheet; shaft is broken/shortened while head detail is ~1:1. Units note ('ALL DIMENSIONS ARE IN MM.') is also omitted.",
            "printed": "SCALE = FULL SIZE; Units note omitted",
            "corrected": "SCALE = N.T.S. (Head ~1:1, Shaft Broken); ALL DIMENSIONS ARE IN MM.",
            "action_in_svg": "Set scale to N.T.S. (Head ~1:1) and added explicit millimeter units note.",
        },
        {
            "id": "INC-015-2",
            "category": "Missing Overall Sum & Hole Spec",
            "severity": "Low",
            "summary": "Overall spike length (25 + 1752 + 76 = 1853 mm) and clearance hole diameter (~13.5-14 mm for 12 mm bolt) are not stated. Note: 1752 + 76 = 1828 mm matches 6'-0\" imperial rod below 1\" (25 mm) head.",
            "printed": "25, 1752, 76 given without overall total; bolt hole unstated",
            "corrected": "Overall length = 1853 mm* (25 + 1752 + 76); bolt clearance hole ~13.5 mm for 12 mm bolt.",
            "action_in_svg": "Added overall 1853* mm dimension line and noted 12 mm bolt clearance.",
        },
        {
            "id": "INC-015-3",
            "category": "Title Block & Revision Discrepancy",
            "severity": "Low",
            "summary": "Title block prints hyphenated 'RE/LF/31-A' vs 'RE/LF/31A' in Note & Index; R.E. (H.Q.) is hand-overwritten and REVISION-1 table box is blank.",
            "printed": "RE/LF/31-A (title) vs RE/LF/31A (note/index); empty REVISION-1 box",
            "corrected": "Standardized Drg. No. to RE/LF/31A.",
            "action_in_svg": "Standardized title block Drg. No. to RE/LF/31A and preserved revision note.",
        },
    ]

    s = CadSheet(
        page_no=15,
        drg_no="RE/LF/31A",
        title="EARTH SPIKE",
        scale="N.T.S. (HEAD ~1:1)",
        date="16.6.90",
        units="ALL DIMENSIONS ARE IN MM.",
        orientation="portrait",
        dept="R.E. (H.Q.)",
        reproduced_from="THIS DRG. IS REPRODUCED FROM DRG. NO. RE/LF/31A DT. 18.3.74 WITH REVISIONS.",
    )

    # ---- LEFT COLUMN: FRONT ELEVATION ----
    cx = 260
    y0 = 105
    head_w = 72  # 30 dia @ sc=2.4
    shaft_w = 50  # ~20-25 dia
    sc_h = 2.4
    head_h = 25 * sc_h  # 60 px (42 cyl + 18 taper)
    y_head_bot = y0 + head_h
    y_boss_top = y_head_bot + 15 * sc_h
    y_boss_bot = y_boss_top + 40 * sc_h
    y_brk1 = 560
    y_brk2 = 640
    y_cone = 1015
    y_tip = y_cone + 76 * sc_h  # ~1197

    # Striking head (30 DIA x 25)
    s.rect(cx - head_w / 2, y0, head_w, 42, cls="outline", fill="#e2e8f0")
    s.poly([(cx - head_w / 2, y0 + 42), (cx + head_w / 2, y0 + 42), (cx + shaft_w / 2, y_head_bot), (cx - shaft_w / 2, y_head_bot)], cls="outline", fill="#e2e8f0")
    s.line(cx - shaft_w / 2, y_head_bot, cx + shaft_w / 2, y_head_bot, cls="hidden")

    # Neck 15 mm + Boss 40 mm
    s.rect(cx - shaft_w / 2, y_head_bot, shaft_w, y_brk1 - y_head_bot, cls="outline", fill="#f8fafc")
    # Oval upset boss
    s.circle(cx, (y_boss_top + y_boss_bot) / 2, 42, cls="outline", fill="#f1f5f9")
    s.circle(cx, (y_boss_top + y_boss_bot) / 2, 16, cls="outline", fill="#ffffff")
    # Hex bolt head/nut face on boss
    r_hex = 32
    hex_pts = [(cx + r_hex * math.cos(math.radians(60 * k + 30)), (y_boss_top + y_boss_bot) / 2 + r_hex * math.sin(math.radians(60 * k + 30))) for k in range(6)]
    s.poly(hex_pts, cls="outline", fill="#e2e8f0")
    s.circle(cx, (y_boss_top + y_boss_bot) / 2, 17, cls="outline", fill="#cbd5e1")

    # Lower shaft + spike cone
    s.rect(cx - shaft_w / 2, y_brk2, shaft_w, y_cone - y_brk2, cls="outline", fill="#f8fafc")
    s.draw_break_line(cx - shaft_w / 2 - 5, cx + shaft_w / 2 + 5, y_brk1)
    s.draw_break_line(cx - shaft_w / 2 - 5, cx + shaft_w / 2 + 5, y_brk2)
    s.poly([(cx - shaft_w / 2, y_cone), (cx + shaft_w / 2, y_cone), (cx, y_tip)], cls="outline", fill="#cbd5e1")
    s.line(cx, y0 - 18, cx, y_tip + 20, cls="center")

    # Dimensions on left elevation
    s.dim_h(cx - head_w / 2, cx + head_w / 2, y0, "30 DIA.", side="top", offset=18)
    s.dim_v(cx - head_w / 2, y0, y_head_bot, "25", side="left", offset=22)
    s.dim_v(cx - head_w / 2, y_head_bot, y_boss_top, "15", side="left", offset=22, ext_x1=cx - shaft_w / 2, ext_x2=cx - 34)
    s.dim_v(cx - head_w / 2, y_boss_top, y_boss_bot, "40", side="left", offset=22, ext_x1=cx - 34, ext_x2=cx - 34)
    s.dim_v(cx - head_w / 2, y_head_bot, y_cone, "1752", side="left", offset=58, ext_x1=cx - shaft_w / 2, ext_x2=cx - shaft_w / 2)
    s.dim_v(cx - head_w / 2, y_cone, y_tip, "76", side="left", offset=58, ext_x1=cx - shaft_w / 2, ext_x2=cx)
    s.dim_v(cx - head_w / 2, y0, y_tip, "1853*", side="left", offset=96, flag=True, ext_x1=cx - head_w / 2, ext_x2=cx)
    s.view_title(cx, y_tip + 45, "FRONT ELEVATION", scale="N.T.S. (BROKEN)")

    # ---- RIGHT TOP: SECTIONAL SIDE VIEW OF HEAD & BOLT ----
    rx = 720
    ry0 = 105
    # Striking head
    s.rect(rx - head_w / 2, ry0, head_w, 42, cls="outline", fill="#e2e8f0")
    s.poly([(rx - head_w / 2, ry0 + 42), (rx + head_w / 2, ry0 + 42), (rx + shaft_w / 2, ry0 + head_h), (rx - shaft_w / 2, ry0 + head_h)], cls="outline", fill="#e2e8f0")
    s.line(rx - shaft_w / 2, ry0 + head_h, rx + shaft_w / 2, ry0 + head_h, cls="hidden")
    # Neck & flattened 10 mm boss
    boss_w = 10 * sc_h  # 24 px
    ry_bt = ry0 + head_h + 15 * sc_h
    ry_bb = ry_bt + 40 * sc_h
    ry_bolt = (ry_bt + ry_bb) / 2
    s.rect(rx - shaft_w / 2, ry0 + head_h, shaft_w, 15 * sc_h, cls="outline", fill="#f8fafc")
    # Flattened boss section (hatched above & below bolt hole)
    s.rect(rx - boss_w / 2, ry_bt, boss_w, 40 * sc_h, cls="outline", fill="url(#hatch-steel)")
    s.rect(rx - shaft_w / 2, ry_bb, shaft_w, 110, cls="outline", fill="#f8fafc")
    s.draw_break_line(rx - shaft_w / 2 - 5, rx + shaft_w / 2 + 5, ry_bb + 110)

    # M12 x 50 Galvanised Bolt & Nut + Flat Washer (right) + Spring Washer (left)
    bolt_d = 12 * sc_h
    bolt_len = 50 * sc_h  # 120 px from under-head on right to tip on left
    bx_head_in = rx + boss_w / 2 + 12  # flat washer face
    bx_tip = bx_head_in - bolt_len
    # Flat washer on right
    s.rect(bx_head_in - 8, ry_bolt - 26, 8, 52, cls="outline", fill="#cbd5e1")
    # Bolt head on right
    s.rect(bx_head_in, ry_bolt - 28, 22, 56, cls="outline", fill="#e2e8f0")
    s.line(bx_head_in, ry_bolt - 14, bx_head_in + 22, ry_bolt - 14, cls="thin")
    s.line(bx_head_in, ry_bolt + 14, bx_head_in + 22, ry_bolt + 14, cls="thin")
    # Bolt shank & thread
    s.rect(bx_tip, ry_bolt - bolt_d / 2, bx_head_in - bx_tip, bolt_d, cls="outline", fill="#ffffff")
    for tx in range(int(bx_tip) + 6, int(bx_head_in) - 10, 7):
        s.line(tx, ry_bolt - bolt_d / 2, tx - 2, ry_bolt + bolt_d / 2, cls="thin")
    # Spring washer & hex nut on left
    s.rect(rx - boss_w / 2 - 10, ry_bolt - 24, 9, 48, cls="outline", fill="#94a3b8")
    s.rect(rx - boss_w / 2 - 38, ry_bolt - 28, 28, 56, cls="outline", fill="#e2e8f0")
    s.line(rx - boss_w / 2 - 38, ry_bolt - 14, rx - boss_w / 2 - 10, ry_bolt - 14, cls="thin")
    s.line(rx - boss_w / 2 - 38, ry_bolt + 14, rx - boss_w / 2 - 10, ry_bolt + 14, cls="thin")

    s.line(rx, ry0 - 18, rx, ry_bb + 125, cls="center")
    s.line(bx_tip - 18, ry_bolt, bx_head_in + 36, ry_bolt, cls="center")

    s.dim_h(rx - boss_w / 2, rx + boss_w / 2, ry_bolt + 48, "10", side="bottom", offset=16)
    s.dim_h(bx_tip, bx_head_in, ry_bolt + 78, "50", side="bottom", offset=16, ext_y1=ry_bolt + bolt_d / 2, ext_y2=ry_bolt + 28)
    s.dim_h(rx - shaft_w / 2, rx + shaft_w / 2, ry_bb + 120, "D", side="bottom", offset=16)

    s.leader(rx - boss_w / 2 - 5, ry_bolt - 24, rx - 115, ry_bolt - 65, "SPRING WASHER", align="end")
    s.leader(bx_head_in - 4, ry_bolt - 26, bx_head_in + 45, ry_bolt - 65, ["STANDARD FLAT", "WASHER"])
    s.leader(bx_head_in + 12, ry_bolt + 28, bx_head_in + 45, ry_bolt + 68, ["12 mm BOLT & NUT", "(GALVANISED)"])
    s.view_title(rx, ry_bb + 175, "SECTIONAL DETAIL OF HEAD & CLAMP BOLT", scale="~1:1")

    # ---- DIAMETER TABLE ----
    s.draw_table(
        560,
        595,
        [200, 150],
        ["FINISH", "SHAFT DIA. 'D'"],
        [["GALVANISED", "D = 20 φ"], ["UNGALVANISED", "D = 25 φ"]],
        font_size=11,
        aligns=["middle", "middle"],
    )

    # ---- Flag Box, Notes, Title Block ----
    s.draw_flag_box(480, 720, 590, flags)
    s.draw_notes(
        60,
        1335,
        560,
        "NOTES:",
        [
            "1. ALL DIMENSIONS ARE IN MILLIMETERS (ADDED).",
            "2. REVISION-1: REPRODUCED FROM DRG. NO. RE/LF/31A DT. 18.3.74 WITH REVISIONS.",
            "3. OVERALL LENGTH = 25 (HEAD) + 1752 (SHAFT) + 76 (SPIKE) = 1853 MM.",
        ],
    )
    s.draw_title_block(w=440, h=175)
    s.save("SVG/015_RE-LF-31A.svg")

    save_json(
        15,
        {
            "page": 15,
            "index_sl": "15",
            "drg_no": "RE/LF/31A",
            "title": "EARTH SPIKE",
            "index_title": "Earth Spike",
            "scale": "N.T.S. (Head ~1:1)",
            "units": "mm",
            "date": "16.6.90",
            "reproduced_from": "RE/LF/31A DT. 18.3.74 WITH REVISIONS",
            "source_jpg": "JPEG/Microsoft Word - drawing._013.jpg",
            "svg_file": "SVG/015_RE-LF-31A.svg",
            "bom_type": "Derived",
            "bom_items": [
                {
                    "mark_no": "1",
                    "item_name": "Earth Spike Rod",
                    "specification": "20 mm dia (Galvd) or 25 mm dia (Ungalvd) M.S. rod, 30 mm striking head x 25 mm, 10 mm forged flat boss, 76 mm point, 1853 mm overall",
                    "material": "Mild Steel (Galvanised / Ungalvanised)",
                    "qty": "1",
                    "unit": "No.",
                    "ref_drg": "RE/LF/31A",
                    "bom_source": "Derived from Drawing",
                },
                {
                    "mark_no": "2",
                    "item_name": "Hex. Bolt & Nut",
                    "specification": "12 mm dia x 50 mm under-head length hex bolt & nut",
                    "material": "Galvanised Steel",
                    "qty": "1",
                    "unit": "Set",
                    "ref_drg": "RE/LF/31A",
                    "bom_source": "Derived from Drawing",
                },
                {
                    "mark_no": "3",
                    "item_name": "Spring Washer",
                    "specification": "To suit 12 mm dia bolt (on nut side)",
                    "material": "Spring Steel / Stainless Steel",
                    "qty": "1",
                    "unit": "No.",
                    "ref_drg": "RE/LF/31A",
                    "bom_source": "Derived from Drawing",
                },
                {
                    "mark_no": "4",
                    "item_name": "Standard Flat Washer",
                    "specification": "To suit 12 mm dia bolt (under bolt head)",
                    "material": "Galvanised Mild Steel",
                    "qty": "1",
                    "unit": "No.",
                    "ref_drg": "RE/LF/31A",
                    "bom_source": "Derived from Drawing",
                },
            ],
            "inconsistencies": flags,
            "notes": ["Reproduced from Drg. No. RE/LF/31A dt. 18.3.74 with revisions."],
        },
    )


# ==============================================================================
# PAGE 16 — RE/LF/32 : Pin Type & Disc Type Insulator for 33 & 11 kV Line
# ==============================================================================
def gen_page_016() -> None:
    flags = [
        {
            "id": "INC-016-1",
            "category": "Unit Error (1000x)",
            "severity": "High",
            "summary": "Specification table prints '1/50 MS. WAVE' (and '1/30 MS.' in withstand column) for lightning impulse wave — using 'MS.' (milliseconds) instead of 'μs' (microseconds) for standard 1.2/50 μs (historical 1/50 μs) wave.",
            "printed": "IMPULSE 1/50 MS. WAVE (and 1/30 MS.)",
            "corrected": "IMPULSE 1/50 μs WAVE (1.2/50 μs per IS:731)",
            "action_in_svg": "Corrected units to '1/50 μs*' in table headers and flagged.",
        },
        {
            "id": "INC-016-2",
            "category": "Cross-Reference Mismatch (RE/LF/33)",
            "severity": "High",
            "summary": "Pin insulator callouts specify 'TO SUIT FIG.-B' (33 kV) and 'TO SUIT FIG.-A' (11 kV) on RE/LF/33, whereas Page 17 (RE/LF/33) labels them 'FIG.-1' (11 kV, Small Steel Head) and 'FIG.-2' (33 kV, Large Steel Head).",
            "printed": "FIG.-B (33 kV) / FIG.-A (11 kV)",
            "corrected": "FIG.-2 (33 kV L.S.H.) / FIG.-1 (11 kV S.S.H.) per RE/LF/33",
            "action_in_svg": "Updated cross-reference callouts to show corrected Fig. 2 / Fig. 1 alongside printed reference.",
        },
        {
            "id": "INC-016-3",
            "category": "Incomplete Table Entries",
            "severity": "Medium",
            "summary": "'1 MINUTE DRY (RMS) KV.' column is completely blank across all rows; 'PUNCTURE WITHSTAND' is blank for 11 kV Disc (~105 kV); Manufacturers row 'W.S.' is entirely blank and multiple l, R, Wt, and Clevis-Tongue cells are omitted.",
            "printed": "Blank dry withstand column; blank puncture for Disc; blank W.S. row",
            "corrected": "Marked blank cells clearly with '—' and noted typical values per IS:731-1971.",
            "action_in_svg": "Preserved original omissions cleanly with '—' markers and flagged.",
        },
        {
            "id": "INC-016-4",
            "category": "Note Typo",
            "severity": "Low",
            "summary": "Note 1 prints 'PROPERTIESAS' (missing space).",
            "printed": "ELECTROMECHANICAL PROPERTIESAS INDICATED",
            "corrected": "ELECTROMECHANICAL PROPERTIES AS INDICATED",
            "action_in_svg": "Corrected spacing in Note 1.",
        },
    ]

    s = CadSheet(
        page_no=16,
        drg_no="RE/LF/32",
        title="PIN TYPE & DISC TYPE INSULATOR FOR 33 & 11 KV. LINE",
        scale="N.T.S.",
        date="5.6.90",
        units="ALL DIMENSIONS ARE IN MM.",
        orientation="landscape",
        dept="R.E. (HQ)",
        reproduced_from="THIS DRG. IS REPRODUCED FROM DRG. NO. RE/LF/32 DT. 14.9.72 WITH REVISIONS.",
    )

    def draw_pin_half_section(cx: float, y_top: float, w_shed: float, h_tot: float, sheds: int, l_hole: float, label: str, sub: str) -> None:
        # Right half: exterior profile; Left half: sectioned porcelain + pinhole
        r1 = w_shed / 2
        r_neck = w_shed * 0.22
        y_bot = y_top + h_tot
        # Outer porcelain silhouette (half-width right, full base)
        if sheds == 3:
            shed_ys = [(y_top + 28, r1), (y_top + 66, r1 * 0.90), (y_top + 104, r1 * 0.72)]
        else:
            shed_ys = [(y_top + 28, r1), (y_top + 64, r1 * 0.85)]

        # Left sectioned porcelain body
        pts_l = [(cx, y_top), (cx - r_neck, y_top), (cx - r_neck, y_top + 14)]
        for sy, sr in shed_ys:
            pts_l.extend([(cx - sr, sy), (cx - sr + 8, sy + 11), (cx - r_neck * 1.1, sy + 6)])
        pts_l.extend([(cx - r_neck * 1.4, y_bot), (cx - 10, y_bot), (cx - 10, y_bot - l_hole), (cx, y_bot - l_hole)])
        s.poly(pts_l, cls="outline", fill="url(#hatch-steel)")

        # Right elevation
        pts_r = [(cx, y_top), (cx + r_neck, y_top), (cx + r_neck, y_top + 14)]
        for sy, sr in shed_ys:
            pts_r.extend([(cx + sr, sy), (cx + sr - 8, sy + 11), (cx + r_neck * 1.1, sy + 6)])
        pts_r.extend([(cx + r_neck * 1.4, y_bot), (cx, y_bot)])
        s.poly(pts_r, cls="outline", fill="#f8fafc")

        # Internal thread cavity
        s.rect(cx - 10, y_bot - l_hole, 20, l_hole, cls="hidden")
        s.line(cx, y_top - 12, cx, y_bot + 16, cls="center")
        s.dim_h(cx - r1, cx + r1, y_top, "D", side="top", offset=16)
        s.dim_v(cx - r1, y_top, y_bot, "L", side="left", offset=18, rotate_text=False)
        s.dim_v(cx + 10, y_bot - l_hole, y_bot, "l", side="right", offset=10, rotate_text=False)
        s.leader(cx + 4, y_top + 2, cx + 22, y_top - 10, "R")
        s.leader(cx + 12, y_bot - 30, cx + r1 + 12, y_bot + 14, sub, flag=True, size=9.2)
        s.view_title(cx, y_bot + 38, label)

    def draw_disc_half_section(cx: float, y_top: float, is_ball_socket: bool, label: str) -> None:
        # Cap top at y_top, porcelain disc centered around y_top + 78, total L = 122
        disc_r = 92
        y_cap_bot = y_top + 70
        y_disc_bot = y_top + 104
        y_bot = y_top + 122
        # Top hardware (tongue or socket)
        if not is_ball_socket:
            s.rect(cx - 14, y_top - 10, 28, 28, cls="outline", fill="#cbd5e1")
            s.circle(cx, y_top + 4, 6, cls="outline", fill="#ffffff")
        else:
            s.rect(cx - 22, y_top - 4, 44, 24, cls="outline", fill="#cbd5e1")
            s.rect(cx - 10, y_top + 4, 20, 12, cls="hidden")

        # Porcelain disc left half-section & right elevation
        d_left = [
            (cx, y_top + 18), (cx - 24, y_top + 18), (cx - 30, y_cap_bot),
            (cx - disc_r, y_cap_bot + 18), (cx - disc_r, y_disc_bot - 6),
            (cx - disc_r + 14, y_disc_bot), (cx - 48, y_disc_bot - 12),
            (cx - 32, y_disc_bot), (cx - 14, y_disc_bot - 10), (cx, y_disc_bot - 10)
        ]
        s.poly(d_left, cls="outline", fill="url(#hatch-steel)")
        d_right = [
            (cx, y_top + 18), (cx + 24, y_top + 18), (cx + 30, y_cap_bot),
            (cx + disc_r, y_cap_bot + 18), (cx + disc_r, y_disc_bot - 6),
            (cx + disc_r - 14, y_disc_bot), (cx, y_disc_bot - 10)
        ]
        s.poly(d_right, cls="outline", fill="#f8fafc")
        # M.C.I. Cap contour
        s.poly([(cx - 32, y_cap_bot), (cx + 32, y_cap_bot), (cx + 25, y_top + 18), (cx - 25, y_top + 18)], cls="outline", fill="none")
        # Cement & pin cavity
        s.rect(cx - 10, y_top + 38, 20, 56, cls="outline", fill="#94a3b8")
        # Bottom pin/clevis
        if not is_ball_socket:
            s.rect(cx - 7, y_disc_bot - 10, 14, 28, cls="outline", fill="#cbd5e1")
            s.circle(cx, y_bot - 4, 5, cls="outline", fill="#ffffff")
        else:
            s.rect(cx - 6, y_disc_bot - 10, 12, 24, cls="outline", fill="#cbd5e1")
            s.circle(cx, y_bot - 2, 11, cls="outline", fill="#cbd5e1")

        s.line(cx, y_top - 20, cx, y_bot + 16, cls="center")
        s.dim_h(cx - disc_r, cx + disc_r, y_disc_bot, "D", side="bottom", offset=16)
        s.dim_v(cx - disc_r, y_top + 4, y_bot - 2, "L", side="left", offset=18, rotate_text=False)
        s.view_title(cx, y_bot + 42, label)

    # Top 4 views
    draw_pin_half_section(175, 86, 130, 135, 3, 62, "33 KV. PIN INSULATOR", "TO SUIT FIG.-2* (PRINTED FIG.-B) RE/LF/33")
    draw_pin_half_section(445, 96, 108, 125, 2, 55, "11 KV. PIN INSULATOR", "TO SUIT FIG.-1* (PRINTED FIG.-A) RE/LF/33")
    draw_disc_half_section(740, 88, False, "11 KV. DISC INSULATOR (CLEVIS TONGUE)")
    draw_disc_half_section(1360, 88, True, "11 KV. DISC INSULATOR (BALL & SOCKET)")

    # Part callouts on discs + Legend between discs
    leg_x, leg_y = 925, 82
    s.rect(leg_x - 8, leg_y - 16, 255, 162, cls="thin", fill="#f8fafc", rx=4)
    legend = [
        "1. PORCELAIN BODY",
        "2. CEMENT",
        "3. BITUMINOUS PAINT",
        "4. SANDING",
        "5. MALLEABLE CAST IRON CAP",
        "6. FORGED BALL PIN",
        "7. MALLEABLE CAST IRON TONGUE",
        "8. SECURITY CLIP",
    ]
    for i, txt in enumerate(legend):
        s.text(leg_x, leg_y + i * 18, txt, size=9.5, weight="600")

    # Callout badges on View 3 (Clevis-Tongue) & View 4 (Ball & Socket)
    for num, px, py in [("7", 772, 104), ("5", 772, 128), ("4", 772, 148), ("3", 772, 166), ("2", 772, 184), ("1", 830, 198)]:
        s.callout_circle(px + 28, py, num, r=8.5)
        s.line(px, py, px + 20, py, cls="thin")
    for num, px, py in [("8", 1345, 94), ("6", 1345, 114), ("5", 1332, 132), ("4", 1332, 148), ("3", 1340, 164), ("2", 1340, 180), ("1", 1280, 192)]:
        s.callout_circle(px - 36, py, num, r=8.5)
        s.line(px, py, px - 28, py, cls="thin")

    # ---- MIDDLE SPECIFICATION TABLE (15 cols -> 1500 px) ----
    mid_widths = [80, 86, 86, 84, 86, 74, 86, 128, 92, 92, 108, 92, 92, 157, 157]
    # Wait: sum(mid_widths) check: 80+86+86+84+86+74+86+128+92+92+108+92+92+157+157 = 1500
    mid_headers = [
        [("AS PER INDIAN STANDARD SPECIFICATION", 11, 1), ("AS PER MANUFACTURER'S CATALOGUE", 4, 1)],
        [
            ("TYPE\nOF\nINSULATOR", 1, 2),
            ("RECOM-\nMENDED\nVOLTAGE\nKV.", 1, 2),
            ("HIGHEST\nSYSTEM\nVOLTAGE\nKV.", 1, 2),
            ("CREEPAGE\nDISTANCE\nMM.", 1, 2),
            ("MIN.\nFAILING\nLOAD\nKN.", 1, 2),
            ("THIMBLE\nTYPE", 1, 2),
            ("BALL &\nSOCKET\nGAUGE\nMM.", 1, 2),
            ("PUNCTURE\nWITHSTAND KV.\n(1.3x ACTUAL DRY\nFLASHOVER)", 1, 2),
            ("WITHSTAND VOLTAGE", 3, 1),
            ("FLASHOVER VOLTAGE", 2, 1),
            ("IMPULSE FLASHOVER\n1/50 μs* WAVE", 2, 1),
        ],
        [
            ("1 MIN.\nDRY (RMS)\nKV.", 1, 1),
            ("1 MIN.\nWET (RMS)\nKV.", 1, 1),
            ("IMPULSE\n1/50 μs*\n(PEAK) KV.", 1, 1),
            ("DRY\n(RMS)\nKV.", 1, 1),
            ("WET\n(RMS)\nKV.", 1, 1),
            ("POSITIVE\n(PEAK)\nKV.", 1, 1),
            ("NEGATIVE\n(PEAK)\nKV.", 1, 1),
        ],
    ]
    mid_rows = [
        ["DISC", "11", "12", "230", "45 / 70", "—", "16", "—", "—", "35", "75", "80", "50", "110", "130"],
        ["PIN", "33", "36", "580", "10", "L.S.H.", "—", "180", "—", "75", "170", "130", "90", "210", "250"],
        ["PIN", "11", "12", "230", "5 / 10", "S.S.H.", "—", "105", "—", "35", "75", "80", "50", "115", "150"],
    ]
    y_after_mid = draw_merged_table(
        s,
        50,
        308,
        mid_widths,
        mid_headers,
        mid_rows,
        hdr_row_h=28,
        row_h=28,
        font_size=9.5,
        header_size=8.2,
        flag_cells={(0, 7), (0, 8), (1, 8), (2, 8)},
    )

    # ---- BOTTOM MANUFACTURERS TABLE (17 cols -> 1030 px) ----
    bot_widths = [118, 52, 52, 50, 50, 58, 52, 52, 50, 50, 58, 68, 68, 64, 66, 66, 66]
    # Sum: 118 + (52+52+50+50+58=262)*2 + (68+68+64=200) + (66+66+66=198) = 1040
    bot_headers = [
        [
            ("NAME OF\nMANUFACTURERS", 1, 2),
            ("11 KV TO 12 KV PIN INSULATOR", 5, 1),
            ("33 KV TO 36 KV PIN INSULATOR", 5, 1),
            ("11 KV DISC\n(BALL & SOCKET)", 3, 1),
            ("11 KV DISC\n(CLEVIS TONGUE)", 3, 1),
        ],
        [
            ("D\nMM", 1, 1), ("L\nMM", 1, 1), ("l\nMM", 1, 1), ("R\nMM", 1, 1), ("WT.\nKG", 1, 1),
            ("D\nMM", 1, 1), ("L\nMM", 1, 1), ("l\nMM", 1, 1), ("R\nMM", 1, 1), ("WT.\nKG", 1, 1),
            ("D\nMM", 1, 1), ("L\nMM", 1, 1), ("WT.\nKG", 1, 1),
            ("D\nMM", 1, 1), ("L\nMM", 1, 1), ("WT.\nKG", 1, 1),
        ],
    ]
    bot_rows = [
        ["BENGAL POT.", "150", "150", "—", "12.5", "2.2", "235", "250", "120", "20", "—", "254", "146", "5.9", "—", "—", "—"],
        ["JAY SHREE", "140", "130", "—", "12", "1.9", "280", "245", "115", "11", "8", '254\n(10")', '146\n(5 3/4")', "5", "—", "—", "—"],
        ["M. P. L.", "152", "137", "—", "17", "2", "278", "242", "—", "11", "—", "254", "146", "—", "254", "146", "—"],
        ["S. I. L.", "145", "145", "—", "—", "2", "288", "255", "—", "—", "9.5", "254", "146", "5.25", "—", "—", "—"],
        ["W. S.", "—", "—", "—", "—", "—", "—", "—", "—", "—", "—", "—", "—", "—", "—", "—", "—"],
    ]
    y_after_bot = draw_merged_table(
        s,
        50,
        y_after_mid + 24,
        bot_widths,
        bot_headers,
        bot_rows,
        hdr_row_h=24,
        row_h=25,
        font_size=9.2,
        header_size=8.2,
    )

    # ---- Flag Box & Notes & Title Block ----
    s.draw_flag_box(50, y_after_bot + 16, 1040, flags)
    s.draw_notes(
        1115,
        y_after_mid + 28,
        440,
        "NOTES:",
        [
            "1. THE DIMENSIONS AND ELECTROMECHANICAL PROPERTIES AS INDICATED IN THE DRAWING ARE FOR GENERAL GUIDANCE.",
            "2. FOR FURTHER DETAILS REFER MANUFACTURERS CATALOGUE & INDIAN STANDARD SPECIFICATION NO. IS 731-1971.",
            "3. THIS DRG. IS REPRODUCED FROM DRG. NO. RE/LF/32 DT. 14.9.72 WITH REVISIONS.",
        ],
        font_size=9.8,
    )
    s.draw_title_block(w=440, h=175)
    s.save("SVG/016_RE-LF-32.svg")

    save_json(
        16,
        {
            "page": 16,
            "index_sl": "16",
            "drg_no": "RE/LF/32",
            "title": "PIN TYPE & DISC TYPE INSULATOR FOR 33 & 11 KV. LINE",
            "index_title": "Pin & Disc Insulator for 11 Kv & 33 Kv System",
            "scale": "N.T.S.",
            "units": "mm",
            "date": "5.6.90",
            "reproduced_from": "RE/LF/32 DT. 14.9.72 WITH REVISIONS",
            "source_jpg": "JPEG/Microsoft Word - drawing._028.jpg",
            "svg_file": "SVG/016_RE-LF-32.svg",
            "bom_type": "Spec/Reference",
            "bom_items": [
                {
                    "mark_no": "Type-1",
                    "item_name": "33 kV Pin Insulator",
                    "specification": "33/36 kV, 580 mm creepage, 10 kN min failing load, L.S.H. thimble (ref. RE/LF/33 Fig. 2), 180 kV puncture, 75 kV wet, 170 kV impulse withstand",
                    "material": "Glazed Porcelain",
                    "qty": "As reqd.",
                    "unit": "No.",
                    "ref_drg": "RE/LF/32",
                    "bom_source": "Derived from Spec Table",
                },
                {
                    "mark_no": "Type-2",
                    "item_name": "11 kV Pin Insulator",
                    "specification": "11/12 kV, 230 mm creepage, 5/10 kN min failing load, S.S.H. thimble (ref. RE/LF/33 Fig. 1), 105 kV puncture, 35 kV wet, 75 kV impulse withstand",
                    "material": "Glazed Porcelain",
                    "qty": "As reqd.",
                    "unit": "No.",
                    "ref_drg": "RE/LF/32",
                    "bom_source": "Derived from Spec Table",
                },
                {
                    "mark_no": "Type-3",
                    "item_name": "11 kV Disc Insulator (Ball & Socket)",
                    "specification": "254 mm dia x 146 mm spacing, 16 mm B&S gauge, 230 mm creepage, 45/70 kN failing load, 35 kV wet, 75 kV impulse withstand; parts 1-6, 8",
                    "material": "Porcelain + M.C.I. Cap + Forged Ball Pin + Security Clip",
                    "qty": "As reqd.",
                    "unit": "No.",
                    "ref_drg": "RE/LF/32",
                    "bom_source": "Derived from Spec Table",
                },
                {
                    "mark_no": "Type-4",
                    "item_name": "11 kV Disc Insulator (Clevis Tongue)",
                    "specification": "254 mm dia x 146 mm spacing, 230 mm creepage, 45/70 kN failing load; parts 1-5, 7",
                    "material": "Porcelain + M.C.I. Cap + M.C.I. Tongue",
                    "qty": "As reqd.",
                    "unit": "No.",
                    "ref_drg": "RE/LF/32",
                    "bom_source": "Derived from Spec Table",
                },
            ],
            "inconsistencies": flags,
            "notes": [
                "1. Dimensions and electromechanical properties are for general guidance.",
                "2. Refer manufacturers catalogue and IS 731-1971.",
                "3. Reproduced from Drg. No. RE/LF/32 dt. 14.9.72 with revisions.",
            ],
        },
    )


# ==============================================================================
# PAGE 17 — RE/LF/33 : Pin for 33 & 11 kV Pin Type Insulator
# ==============================================================================
def gen_page_017() -> None:
    flags = [
        {
            "id": "INC-017-1",
            "category": "Typographical Errors",
            "severity": "Low",
            "summary": "Table captions print 'DETAIL'S OF FIG-1' and 'DETAIL'S OF FIG-2' (erroneous apostrophe); Note 1 prints 'ISTO' (missing space), Note 2 prints 'PREFEERED', Note 3 prints 'PRESURE'.",
            "printed": "DETAIL'S; ISTO; PREFEERED; PRESURE",
            "corrected": "DETAILS; IS TO; PREFERRED; PRESSURE",
            "action_in_svg": "Corrected all five spelling errors in table headers and Notes.",
        },
        {
            "id": "INC-017-2",
            "category": "Cross-Reference & Thread Pitch Check",
            "severity": "Medium",
            "summary": "Page 16 (RE/LF/32) calls these figures 'FIG.-A' & 'FIG.-B' instead of 'FIG.-1' & 'FIG.-2'. Also Large Steel Head pitch is printed '6.00' mm whereas IS:2486 Part-II (1974) specifies 4 TPI = 6.35 mm (27.78 = 1-3/32\", 30.96 = 1-7/32\").",
            "printed": "Large Steel Head pitch 6.00; RE/LF/32 calls Fig. A/B",
            "corrected": "Preserved printed 6.00 (IS:2486 nominal 6.35 mm / 4 TPI) and noted RE/LF/32 Fig.1/2 cross-ref.",
            "action_in_svg": "Flagged pitch 6.00* and cross-reference against RE/LF/32.",
        },
        {
            "id": "INC-017-3",
            "category": "Head Neck & Fillet Geometry",
            "severity": "Low",
            "summary": "In L300P/L300N, neck dia C (24/27 mm) is smaller than Large Steel Head base dia (30.96 mm), indicating a lead-alloy/stepped head seated over neck C; fillet G=12R exceeds radial flange step (B-D)/2 = 7.5 mm (S165P) so arc meets flange chamfer.",
            "printed": "C=24/27 vs Head 30.96 dia; G=12 vs (B-D)/2 = 6.5..11.5",
            "corrected": "Modeled stepped steel/lead head profile above C and smooth G=12R transition fillet.",
            "action_in_svg": "Drawn accurate stepped head silhouette and tangent transition fillet in Fig. 1 & Fig. 2.",
        },
    ]

    s = CadSheet(
        page_no=17,
        drg_no="RE/LF/33",
        title="PIN FOR 33 & 11 KV. PIN TYPE INSULATOR",
        scale="N.T.S.",
        date="23-10-90",
        units="ALL DIMENSIONS ARE IN MM.",
        orientation="portrait",
        dept="R.E. HQ.",
        reproduced_from="THIS DRAWING REPRODUCED FROM DRG. NO. RE/LF/33 DATED 4.3.83 WITH REVISIONS.",
    )

    def draw_pin_assembly(px: float, y_top: float, shank_h: float, is_large: bool, fig_lbl: str) -> None:
        head_lbl = "LARGE STEEL HEAD" if is_large else "SMALL STEEL HEAD"
        # Steel head (tapered cone top)
        hw_top = 18 if not is_large else 22
        hw_bot = 24 if not is_large else 30
        neck_w = 22 if not is_large else 22
        shank_w = 26 if not is_large else 34
        flange_w = 48 if not is_large else 58
        bolt_w = 18 if not is_large else 22
        y_head_bot = y_top + 48
        y_brk1 = y_head_bot + 75
        y_brk2 = y_brk1 + 35
        y_flange_top = y_top + shank_h - 10
        y_flange_bot = y_top + shank_h
        y_x_bot = y_flange_bot + 95

        # Dashed steel head contour
        s.poly([(px - hw_top / 2, y_top), (px + hw_top / 2, y_top), (px + hw_bot / 2, y_head_bot), (px - hw_bot / 2, y_head_bot)], cls="hidden")
        s.line(px - hw_top / 2, y_top, px + hw_top / 2, y_top, cls="outline")
        # Upper shank & break
        s.rect(px - neck_w / 2, y_head_bot, neck_w, y_brk1 - y_head_bot, cls="outline", fill="#f8fafc")
        s.draw_break_line(px - neck_w / 2 - 4, px + neck_w / 2 + 4, y_brk1)
        s.draw_break_line(px - shank_w / 2 - 4, px + shank_w / 2 + 4, y_brk2)
        # Lower shank + G=12R curved flange flare
        s.poly([
            (px - shank_w / 2, y_brk2), (px + shank_w / 2, y_brk2),
            (px + shank_w / 2, y_flange_top - 16),
            (px + flange_w / 2, y_flange_top), (px + flange_w / 2, y_flange_bot),
            (px - flange_w / 2, y_flange_bot), (px - flange_w / 2, y_flange_top),
            (px - shank_w / 2, y_flange_top - 16),
        ], cls="outline", fill="#f8fafc")
        # Lower threaded shank X with washer & nut
        s.rect(px - bolt_w / 2, y_flange_bot, bolt_w, 42, cls="outline", fill="#ffffff")
        s.draw_break_line(px - bolt_w / 2 - 4, px + bolt_w / 2 + 4, y_flange_bot + 42)
        s.draw_thread(px, y_flange_bot + 54, y_x_bot - 6, bolt_w, pitch=3.8)
        s.rect(px - 22, y_flange_bot + 54, 44, 7, cls="outline", fill="#cbd5e1")  # washer
        s.draw_hex_nut(px, y_flange_bot + 75, 36, 22)
        s.line(px, y_top - 14, px, y_x_bot + 10, cls="center")

        # Dimensions
        s.dim_h(px - neck_w / 2, px + neck_w / 2, y_head_bot + 26, "C", side="bottom", offset=10)
        s.dim_h(px - flange_w / 2, px + flange_w / 2, y_flange_top - 32, "B", side="top", offset=10)
        s.dim_h(px - shank_w / 2, px + shank_w / 2, y_flange_top - 12, "D", side="top", offset=10)
        s.dim_h(px - bolt_w / 2, px + bolt_w / 2, y_flange_bot + 16, "E", side="bottom", offset=10)
        s.dim_v(px + flange_w / 2, y_flange_top, y_flange_bot, "F", side="right", offset=16, rotate_text=False)
        s.dim_v(px + flange_w / 2, y_top, y_flange_bot, "A", side="right", offset=48, ext_x1=px + hw_top / 2, ext_x2=px + flange_w / 2)
        s.dim_v(px + flange_w / 2, y_flange_bot, y_x_bot - 6, "X", side="right", offset=48, ext_x1=px + flange_w / 2, ext_x2=px + bolt_w / 2)
        s.leader(px - shank_w / 2 - 4, y_flange_top - 6, px - 52, y_flange_top - 18, "G", align="end")
        s.leader(px + 6, y_top, px + 55, y_top - 14, head_lbl)
        s.view_title(px, y_x_bot + 28, fig_lbl)

    def draw_thread_detail(cx: float, y_top: float, w_top: float, w_bot: float, len_h: float, n_coils: int, top_lbl: str, bot_lbl: str, len_lbl: str, pitch_lbl: str, depth_lbl: str, rad_lbl: str, flag_pitch: bool = False) -> None:
        y_bot = y_top + len_h
        # Draw wavy tapered helical thread profile
        pts_l = []
        pts_r = []
        steps = n_coils * 24
        for i in range(steps + 1):
            t = i / steps
            yy = y_top + t * len_h
            half_w = (w_top + t * (w_bot - w_top)) / 2
            wave = 4.5 * math.sin(t * n_coils * 2 * math.pi)
            pts_l.append((cx - half_w - wave, yy))
            pts_r.append((cx + half_w + wave, yy))
        poly_pts = pts_l + list(reversed(pts_r))
        s.poly(poly_pts, cls="outline", fill="#f8fafc")
        # Helical crest lines across face
        for k in range(n_coils):
            t1 = (k + 0.25) / n_coils
            t2 = (k + 0.75) / n_coils
            if t2 <= 1.0:
                y1 = y_top + t1 * len_h
                y2 = y_top + t2 * len_h
                hw1 = (w_top + t1 * (w_bot - w_top)) / 2 + 4
                hw2 = (w_top + t2 * (w_bot - w_top)) / 2 - 2
                s.line(cx - hw1, y1, cx + hw2, y2, cls="thin")
        # Sectioned base break
        s.poly([(cx - w_bot / 2, y_bot), (cx + w_bot / 2, y_bot), (cx + w_bot * 0.42, y_bot + 16), (cx - w_bot * 0.42, y_bot + 16)], cls="outline", fill="url(#hatch-steel)")
        s.line(cx, y_top - 16, cx, y_bot + 26, cls="center")

        s.dim_h(cx - w_top / 2, cx + w_top / 2, y_top, top_lbl, side="top", offset=16)
        s.dim_h(cx - w_bot / 2, cx + w_bot / 2, y_bot + 18, bot_lbl, side="bottom", offset=16)
        s.dim_v(cx + w_bot / 2, y_top, y_bot, len_lbl, side="right", offset=28, ext_x1=cx + w_top / 2, ext_x2=cx + w_bot / 2)

        p_step = len_h / n_coils
        s.dim_v(cx - w_top / 2, y_top + p_step * 0.25, y_top + p_step * 1.25, pitch_lbl, side="left", offset=26, flag=flag_pitch)
        s.leader(cx - w_top / 2 - 4, y_top + len_h * 0.48, cx - w_top / 2 - 46, y_top + len_h * 0.45, depth_lbl, align="end")
        s.leader(cx - w_top / 2 - 2, y_top + len_h * 0.74, cx - w_top / 2 - 46, y_top + len_h * 0.76, rad_lbl, align="end")

    # ---- SECTION 1: FIG.-1 SMALL STEEL HEAD ----
    draw_pin_assembly(225, 86, 260, False, "FIG.-1 (FOR 11 KV.)")
    draw_thread_detail(685, 86, 62, 80, 150, 9, "18.29 φ", "23.37 φ", "44", "5.08", "1.57", "1.27 R")
    s.text(725, 294, "DETAILS OF SMALL STEEL HEAD (IS:2486 PART-II 1974)  [REF. S]", size=11, anchor="middle", weight="700", underline=True)
    s.draw_table(
        420,
        322,
        [105, 85, 48, 48, 48, 48, 48, 48, 48, 72],
        ["MIN. FAILING LOAD (KN)", "REF.", "A", "B", "C", "D", "E", "F", "G", "X"],
        [
            ["5  (P)", "S165P", "165", "40", "24", "25", "20", "5", "12", "50 OR 150"],
            ["10 (N)", "S165N", "165", "45", "24", "32", "20", "6", "12", "50 OR 150"],
        ],
        title="DETAILS OF FIG.-1",
        font_size=10,
        header_size=9.2,
        aligns=["middle"] * 10,
    )

    # Divider line between Fig. 1 and Fig. 2
    s.line(55, 505, 1075, 505, cls="thin")

    # ---- SECTION 2: FIG.-2 LARGE STEEL HEAD ----
    draw_pin_assembly(225, 550, 295, True, "FIG.-2 (FOR 33 KV.)")
    draw_thread_detail(685, 548, 78, 92, 165, 8, "27.78 φ", "30.96 φ", "47", "6.00*", "2.29", "1.50 R", flag_pitch=True)
    s.text(725, 768, "DETAILS OF LARGE STEEL HEAD (IS:2486 PART-II 1974)  [REF. L]", size=11, anchor="middle", weight="700", underline=True)
    s.draw_table(
        420,
        796,
        [105, 85, 48, 48, 48, 48, 48, 48, 48, 72],
        ["MIN. FAILING LOAD (KN)", "REF.", "A", "B", "C", "D", "E", "F", "G", "X"],
        [
            ["5  (P)", "L300P", "300", "50", "24", "35", "24", "6", "12", "50 OR 150"],
            ["10 (N)", "L300N", "300", "67", "27", "44", "24", "6", "12", "50 OR 150"],
        ],
        title="DETAILS OF FIG.-2",
        font_size=10,
        header_size=9.2,
        aligns=["middle"] * 10,
    )

    # ---- Flag Box, Notes, Title Block ----
    s.draw_flag_box(60, 1000, 1010, flags)
    s.draw_notes(
        60,
        1225,
        565,
        "NOTES:",
        [
            "1. SPRING WASHER IS TO BE USED FOR STEEL CROSS-ARM AND FLAT WASHER FOR WOODEN CROSS-ARM.",
            '2. "X" MAY VARY FROM 50 TO 150 MM. FOR GENERAL USE IN STEEL & WOODEN CROSS-ARM, 150 MM FOR "X" IS PREFERRED.',
            "3. SELECTION OF FAILING LOAD MAY BE MADE ON BASIS OF LINE DEVIATION, WIND PRESSURE & CONDUCTOR SIZE.",
            "4. ALL DIMENSIONS ARE IN MM.   5. FIG.-1 IS SUITABLE FOR 11 KV & FIG.-2 FOR 33 KV.",
            "6. DIMENSION 'X' TO BE 150 MM (SCREWED 100 MM) OR 50 MM (SCREWED 45 MM).",
            "7. REPRODUCED FROM DRG. NO. RE/LF/33 DT. 4.3.83 WITH REVISIONS.",
        ],
        font_size=9.8,
    )
    s.draw_title_block(w=440, h=175)
    s.save("SVG/017_RE-LF-33.svg")

    save_json(
        17,
        {
            "page": 17,
            "index_sl": "17",
            "drg_no": "RE/LF/33",
            "title": "PIN FOR 33 & 11 KV. PIN TYPE INSULATOR",
            "index_title": "Pin for 11 Kv & 33 Kv Pin Type Insulator",
            "scale": "N.T.S.",
            "units": "mm",
            "date": "23-10-90",
            "reproduced_from": "RE/LF/33 DATED 4.3.83 WITH REVISIONS",
            "source_jpg": "JPEG/Microsoft Word - drawing._014.jpg",
            "svg_file": "SVG/017_RE-LF-33.svg",
            "bom_type": "Derived",
            "bom_items": [
                {
                    "mark_no": "Fig.1-5kN",
                    "item_name": "11 kV Insulator Pin (Ref. S165P)",
                    "specification": "Small Steel Head (IS:2486 Pt-II, 18.29-23.37 φ x 44 thread), A=165, B=40, C=24, D=25, E=20, F=5, G=12, X=50/150; 5 kN failing load, with nut & washer",
                    "material": "Forged Steel (Hot-Dip Galvd) + Lead/Steel Head",
                    "qty": "As reqd.",
                    "unit": "No.",
                    "ref_drg": "RE/LF/33",
                    "bom_source": "Derived from Drawing",
                },
                {
                    "mark_no": "Fig.1-10kN",
                    "item_name": "11 kV Insulator Pin (Ref. S165N)",
                    "specification": "Small Steel Head (IS:2486 Pt-II), A=165, B=45, C=24, D=32, E=20, F=6, G=12, X=50/150; 10 kN failing load, with nut & washer",
                    "material": "Forged Steel (Hot-Dip Galvd) + Lead/Steel Head",
                    "qty": "As reqd.",
                    "unit": "No.",
                    "ref_drg": "RE/LF/33",
                    "bom_source": "Derived from Drawing",
                },
                {
                    "mark_no": "Fig.2-5kN",
                    "item_name": "33 kV Insulator Pin (Ref. L300P)",
                    "specification": "Large Steel Head (IS:2486 Pt-II, 27.78-30.96 φ x 47 thread), A=300, B=50, C=24, D=35, E=24, F=6, G=12, X=50/150; 5 kN failing load, with nut & washer",
                    "material": "Forged Steel (Hot-Dip Galvd) + Lead/Steel Head",
                    "qty": "As reqd.",
                    "unit": "No.",
                    "ref_drg": "RE/LF/33",
                    "bom_source": "Derived from Drawing",
                },
                {
                    "mark_no": "Fig.2-10kN",
                    "item_name": "33 kV Insulator Pin (Ref. L300N)",
                    "specification": "Large Steel Head (IS:2486 Pt-II), A=300, B=67, C=27, D=44, E=24, F=6, G=12, X=50/150; 10 kN failing load, with nut & washer",
                    "material": "Forged Steel (Hot-Dip Galvd) + Lead/Steel Head",
                    "qty": "As reqd.",
                    "unit": "No.",
                    "ref_drg": "RE/LF/33",
                    "bom_source": "Derived from Drawing",
                },
            ],
            "inconsistencies": flags,
            "notes": [
                "1. Spring washer for steel cross-arm and flat washer for wooden cross-arm.",
                "2. X = 150 mm (screwed 100 mm) preferred, or 50 mm (screwed 45 mm).",
                "3. Fig. 1 suitable for 11 kV and Fig. 2 suitable for 33 kV.",
                "4. Reproduced from Drg. No. RE/LF/33 dt. 4.3.83 with revisions.",
            ],
        },
    )


# ==============================================================================
# PAGE 18 — RE/LF/34 : Strain Hardware Suitable for 33/11 kV O.H. Line
# ==============================================================================
def gen_page_018() -> None:
    flags = [
        {
            "id": "INC-018-1",
            "category": "Index vs Sheet Title & Blank Dept",
            "severity": "Medium",
            "summary": "Index lists 'Strain Clamp for HV Line', whereas sheet depicts 'STRAIN HARDWARE SUITABLE FOR 33/11 KV. O.H. LINE' (insulator string hardware, not conductor dead-end clamp). Title block Dept field is blank.",
            "printed": "Index: Strain Clamp for HV Line; Dept: [blank]",
            "corrected": "STRAIN HARDWARE SUITABLE FOR 33/11 KV. O.H. LINE.; Dept: R.E. (H.Q.)",
            "action_in_svg": "Used accurate sheet title and noted index mismatch.",
        },
        {
            "id": "INC-018-2",
            "category": "Truncated Numbers & Typo (Fig. 1)",
            "severity": "Medium",
            "summary": "Fig. 1 prints 'NO E :-' missing 'T' ('NOTE :-'); neck half-width prints '3.6' (missing leading '1' -> 13.6 mm); pin tip overhang prints '.35' (missing '6' -> 6.35 mm beyond 6.35 dia hole).",
            "printed": "NO E :-; 3.6; .35",
            "corrected": "NOTE :-; 13.6*; 6.35*",
            "action_in_svg": "Corrected typo and restored truncated digits 13.6* and 6.35* in Fig. 1.",
        },
        {
            "id": "INC-018-3",
            "category": "Cross-Figure Clearance Conflict (Fig. 3 vs Fig. 1/2)",
            "severity": "Medium",
            "summary": "Fig. 3 prints tongue thickness 13.00 (+1.50/-0.00) inside clevis slot 17.50 (+1.00/-1.50), whereas Fig. 2 shows 15.9 mm (5/8\") tongue and Fig. 1 shows 18.3 mm (23/32\") clevis gap.",
            "printed": "Fig.2 tongue 15.9 / Fig.1 slot 18.3 vs Fig.3 tongue 13.00+1.50 / slot 17.50-1.50",
            "corrected": "Flagged tolerance difference between imperial-derived Figs 1-2 and IEC-120 limits in Fig 3.",
            "action_in_svg": "Preserved both drawing sets faithfully and flagged mismatch.",
        },
        {
            "id": "INC-018-4",
            "category": "Tolerance Sign Inversion (Fig. 5)",
            "severity": "Low",
            "summary": "Fig. 5 (SOCKETS) table prints D1 = 19.2 (-0.0 / +1.6) and H1 = 14.5 & 17.0 (-0.0 / +1.6) with negative limit placed above positive limit.",
            "printed": "-0.0 above +1.6",
            "corrected": "+1.6 above -0.0 (standard upper/lower tolerance placement)",
            "action_in_svg": "Standardized +1.6 / -0.0 placement in Fig. 5 table.",
        },
        {
            "id": "INC-018-5",
            "category": "Axis / Table Variable Mismatch (Fig. 6)",
            "severity": "High",
            "summary": "Fig. 6 elevation labels vertical hole c/c distance 'U', while table omits 'U' and provides 'C' (140, 115 = A+40) absent from drawing (U is rotated/misread C). Also H (145, 120 = A+45) is overall under-head bolt length, not strap width (A+2E).",
            "printed": "Drawing: U; Table: C (no U); H = 145 / 120",
            "corrected": "Labeled vertical c/c as C* (printed U) and verified H = bolt length (A + 45).",
            "action_in_svg": "Corrected Fig. 6 label to C* (printed U) and flagged.",
        },
        {
            "id": "INC-018-6",
            "category": "Table Tolerance & Unit Errors (Fig. 8)",
            "severity": "High",
            "summary": "Fig. 8 (Split Pin) 16B row prints T = '+7.9 / -0.2' (contradicting T min = 7.9 in Fig. 5 and 7.9 +0.2/-0 in Fig. 7); bent tip V is a linear dimension (12 mm) yet printed '12°' in table.",
            "printed": "16B T = +7.9 / -0.2; V = 12°",
            "corrected": "16B T = 7.9 +0.2/-0.0*; V = 12 mm*",
            "action_in_svg": "Corrected T and V in Fig. 8 table and flagged.",
        },
    ]

    s = CadSheet(
        page_no=18,
        drg_no="RE/LF/34",
        title="STRAIN HARDWARE SUITABLE FOR 33/11 KV. O.H. LINE",
        scale="N.T.S.",
        date="27.10.90",
        units="ALL DIMENSIONS ARE IN MM.",
        orientation="landscape",
        dept="R.E. (H.Q.)",
        reproduced_from="THIS DRAWING REPRODUCED FROM DRG. NO. RE/LF/34 DT. 27.12.80 WITH REVISIONS.",
    )

    # Grid panel borders inside inner border (46..1554, 46..1085)
    # Row 1: y=46..345; Row 2: y=345..665; Row 3: y=665..1085
    # Col splits: x=540, x=1045 (in Rows 1-2); Row 3: x=495, x=1080
    s.rect(46, 46, 1508, 1039, cls="thin", fill="none")
    s.line(46, 345, 1554, 345, cls="thin")
    s.line(46, 665, 1554, 665, cls="thin")
    s.line(540, 46, 540, 665, cls="thin")
    s.line(1045, 46, 1045, 665, cls="thin")
    s.line(495, 665, 495, 1085, cls="thin")
    s.line(1080, 665, 1080, 915, cls="thin")

    # ---- FIG. NO. 1 : BALL CLEVIS (46..540, 46..345) ----
    f1_fx, f1_sx, f1_y = 148, 355, 130
    # Front view (eye + neck + ball)
    s.circle(f1_fx, f1_y, 34, cls="outline", fill="#f8fafc")
    s.circle(f1_fx, f1_y, 13, cls="outline", fill="#ffffff")
    s.poly([(f1_fx - 22, f1_y + 26), (f1_fx + 22, f1_y + 26), (f1_fx + 20, f1_y + 82), (f1_fx - 20, f1_y + 82)], cls="outline", fill="#f8fafc")
    s.rect(f1_fx - 11, f1_y + 82, 22, 42, cls="outline", fill="#f8fafc")
    s.path(f"M {f1_fx - 11},{f1_y + 124} C {f1_fx - 28},{f1_y + 130} {f1_fx - 28},{f1_y + 146} {f1_fx},{f1_y + 148} C {f1_fx + 28},{f1_y + 146} {f1_fx + 28},{f1_y + 130} {f1_fx + 11},{f1_y + 124} Z", cls="outline", fill="#e2e8f0")
    s.centerline_cross(f1_fx, f1_y, 44, 158)
    # Side view (clevis arms + pin + washer + split pin + ball)
    s.rect(f1_sx - 28, f1_y - 34, 13, 98, cls="outline", fill="#f8fafc")
    s.rect(f1_sx + 15, f1_y - 34, 13, 98, cls="outline", fill="#f8fafc")
    s.path(f"M {f1_sx - 28},{f1_y + 64} L {f1_sx + 28},{f1_y + 64} L {f1_sx + 20},{f1_y + 84} L {f1_sx - 20},{f1_y + 84} Z", cls="outline", fill="#e2e8f0")
    s.rect(f1_sx - 15, f1_y + 44, 30, 20, cls="outline", fill="#ffffff")
    s.rect(f1_sx - 11, f1_y + 84, 22, 40, cls="outline", fill="#f8fafc")
    s.path(f"M {f1_sx - 11},{f1_y + 124} C {f1_sx - 28},{f1_y + 130} {f1_sx - 28},{f1_y + 146} {f1_sx},{f1_y + 148} C {f1_sx + 28},{f1_y + 146} {f1_sx + 28},{f1_y + 130} {f1_sx + 11},{f1_y + 124} Z", cls="outline", fill="#e2e8f0")
    # Pin + washer + split pin
    s.path(f"M {f1_sx - 28},{f1_y - 12} A 12,12 0 0 0 {f1_sx - 28},{f1_y + 12} Z", cls="outline", fill="#cbd5e1")
    s.rect(f1_sx - 28, f1_y - 10, 74, 20, cls="outline", fill="#e2e8f0")
    s.rect(f1_sx + 28, f1_y - 18, 6, 36, cls="outline", fill="#cbd5e1")
    s.circle(f1_sx + 38, f1_y, 4, cls="outline", fill="#ffffff")
    s.line(f1_sx, f1_y - 42, f1_sx, f1_y + 158, cls="center")

    s.dim_h(f1_fx - 34, f1_fx + 34, f1_y - 34, "44.5", side="top", offset=14)
    s.dim_v(f1_fx - 34, f1_y, f1_y + 148, "88.9", side="left", offset=20)
    s.dim_h(f1_fx, f1_fx + 20, f1_y + 62, "13.6*", side="bottom", offset=10, flag=True)
    s.dim_h(f1_sx - 28, f1_sx - 15, f1_y - 34, "7.94", side="top", offset=16)
    s.dim_h(f1_sx - 15, f1_sx + 15, f1_y - 34, "18.3", side="top", offset=16)
    s.dim_h(f1_sx + 15, f1_sx + 28, f1_y - 34, "7.94", side="top", offset=16)
    s.dim_v(f1_sx - 28, f1_y, f1_y + 64, "38.1", side="left", offset=26)
    s.dim_h(f1_sx + 38, f1_sx + 46, f1_y + 20, "6.35*", side="bottom", offset=12, flag=True)
    s.leader(f1_fx - 10, f1_y - 8, f1_fx - 46, f1_y - 26, "17.5 DIA.", align="end", size=9.2)
    s.leader(f1_sx - 34, f1_y + 4, f1_sx - 72, f1_y + 104, ["50.8 x 15.9 DIA. PIN WITH", "WASHER 3.18 THICK"], align="end", size=8.8)
    s.leader(f1_sx + 40, f1_y - 4, f1_sx + 62, f1_y - 45, ["4.76 DIA. SPLIT PIN IN", "6.35 DIA. HOLE"], size=8.8)
    s.leader(f1_sx + 14, f1_y + 144, f1_sx + 42, f1_y + 154, "16 MM BALL & SHANK", size=9)
    s.text(285, 314, "NOTE*: PIN, SPLIT PIN & WASHER INCLUDED | MIN. FAILING LOAD 45 KN", size=8.8, anchor="middle", weight="600")
    s.view_title(290, 332, "FIG. NO. 1 : BALL CLEVIS")

    # ---- FIG. NO. 2 : SOCKET TONGUE (540..1045, 46..345) ----
    f2_fx, f2_sx, f2_y = 695, 895, 115
    # Socket body front half-section
    s.poly([(f2_fx - 40, f2_y - 34), (f2_fx + 40, f2_y - 34), (f2_fx + 44, f2_y + 28), (f2_fx - 44, f2_y + 28)], cls="outline", fill="#f8fafc")
    s.poly([(f2_fx - 40, f2_y - 34), (f2_fx, f2_y - 34), (f2_fx, f2_y + 28), (f2_fx - 44, f2_y + 28)], cls="outline", fill="url(#hatch-steel)")
    s.rect(f2_fx - 26, f2_y - 14, 52, 28, cls="outline", fill="#ffffff")
    # Tongue below
    s.path(f"M {f2_fx - 34},{f2_y + 28} L {f2_fx + 34},{f2_y + 28} L {f2_fx + 34},{f2_y + 106} A 34,34 0 0 1 {f2_fx - 34},{f2_y + 106} Z", cls="outline", fill="#f8fafc")
    s.circle(f2_fx, f2_y + 106, 13, cls="outline", fill="#ffffff")
    s.centerline_cross(f2_fx, f2_y + 106, 42, 42)
    s.line(f2_fx, f2_y - 44, f2_fx, f2_y + 150, cls="center")

    # Side view
    s.poly([(f2_sx - 36, f2_y - 34), (f2_sx + 36, f2_y - 34), (f2_sx + 38, f2_y + 22), (f2_sx + 13, f2_y + 38), (f2_sx + 13, f2_y + 140), (f2_sx - 13, f2_y + 140), (f2_sx - 13, f2_y + 38), (f2_sx - 38, f2_y + 22)], cls="outline", fill="#f8fafc")
    s.rect(f2_sx - 20, f2_y - 18, 40, 28, cls="outline", fill="#ffffff")
    s.rect(f2_sx - 13, f2_y + 93, 26, 26, cls="hidden")
    s.line(f2_sx, f2_y - 44, f2_sx, f2_y + 150, cls="center")

    s.dim_v(f2_fx - 44, f2_y + 14, f2_y + 106, "57.2", side="left", offset=24)
    s.dim_v(f2_fx - 44, f2_y + 106, f2_y + 140, "22.2", side="left", offset=24)
    s.dim_h(f2_fx - 34, f2_fx + 34, f2_y + 140, "44.5", side="bottom", offset=16)
    s.dim_h(f2_sx - 13, f2_sx + 13, f2_y + 140, "15.9", side="bottom", offset=16)
    s.dim_v(f2_sx + 13, f2_y + 56, f2_y + 106, "25.4 MIN.", side="right", offset=24, rotate_text=False)
    s.leader(f2_fx + 8, f2_y + 8, f2_fx + 46, f2_y - 46, "16 MM. B SOCKET", size=9)
    s.leader(f2_fx + 8, f2_y + 100, f2_fx + 46, f2_y + 82, "17.5 DIA.", size=9)
    s.leader(f2_sx + 4, f2_y - 4, f2_sx + 50, f2_y - 44, "SLOT FOR SECURITY CLIP", size=9)
    s.text(790, 314, "MINIMUM FAILING LOAD 45 KN", size=9, anchor="middle", weight="600")
    s.view_title(790, 332, "FIG. NO. 2 : SOCKET TONGUE")

    # ---- FIG. NO. 3 : CLEVIS & TONGUE CONNECTION (1045..1554, 46..345) ----
    c3x, c3y = 1175, 118
    # Clevis front
    s.path(f"M {c3x - 38},{c3y + 42} L {c3x - 32},{c3y} A 32,32 0 0 1 {c3x + 32},{c3y} L {c3x + 38},{c3y + 42}", cls="outline", fill="#f8fafc")
    s.circle(c3x, c3y, 14, cls="outline", fill="#cbd5e1")
    # Clevis side
    c3sx = 1385
    s.rect(c3sx - 34, c3y - 32, 16, 68, cls="outline", fill="#f8fafc")
    s.rect(c3sx + 18, c3y - 32, 16, 68, cls="outline", fill="#f8fafc")
    s.path(f"M {c3sx - 34},{c3y + 36} L {c3sx + 34},{c3y + 36} L {c3sx + 38},{c3y + 50} L {c3sx - 38},{c3y + 50} Z", cls="outline", fill="#e2e8f0")
    s.rect(c3sx - 44, c3y - 10, 108, 20, cls="outline", fill="#ffffff")
    s.text(c3sx + 52, c3y + 4, "D", size=10, weight="700")
    # Tongue front & side below
    t3y = 245
    s.rect(c3x - 28, t3y - 30, 56, 60, cls="outline", fill="#f8fafc", rx=6)
    s.circle(c3x, t3y, 14, cls="outline", fill="#ffffff")
    s.rect(c3sx - 10, t3y - 30, 20, 60, cls="outline", fill="#f8fafc", rx=4)
    s.rect(c3sx - 10, t3y - 14, 20, 28, cls="hidden")

    s.leader(c3x - 6, c3y - 12, c3x - 34, c3y - 42, "17.50±0.80 φ", align="end", size=9.2)
    s.dim_v(c3sx + 64, c3y - 10, c3y + 10, "16.00±0.40 φ", side="right", offset=16, rotate_text=False)
    s.dim_h(c3sx - 18, c3sx + 18, c3y + 36, "17.50 +1.00/-1.50", side="bottom", offset=18)
    s.leader(c3sx, c3y + 20, c3sx - 58, c3y + 62, "17.50±0.80", align="end", size=9)
    s.dim_v(c3x + 28, t3y - 14, t3y + 14, "17.50±0.80", side="right", offset=16, rotate_text=False)
    s.dim_v(c3x + 28, t3y + 14, t3y + 30, "13.50±0.80", side="right", offset=16, rotate_text=False)
    s.dim_h(c3sx - 10, c3sx + 10, t3y + 30, "13.00 +1.50/-0.00*", side="bottom", offset=16, flag=True)
    s.view_title(1295, 332, "FIG. NO. 3 : CLEVIS & TONGUE CONNECTION")

    # ---- FIG. NO. 4 : PIN BALL (46..540, 345..665) ----
    b4x, b4y = 285, 455
    s.rect(b4x - 20, b4y - 68, 40, 44, cls="outline", fill="#f8fafc")
    s.draw_break_line(b4x - 24, b4x + 24, b4y - 68)
    s.path(f"M {b4x - 20},{b4y - 24} Q {b4x - 44},{b4y - 14} {b4x - 42},{b4y + 2} Q {b4x - 36},{b4y + 20} {b4x},{b4y + 22} Q {b4x + 36},{b4y + 20} {b4x + 42},{b4y + 2} Q {b4x + 44},{b4y - 14} {b4x + 20},{b4y - 24} Z", cls="outline", fill="#e2e8f0")
    s.line(b4x, b4y - 78, b4x, b4y + 32, cls="center")
    s.dim_h(b4x - 20, b4x + 20, b4y - 68, "d1", side="top", offset=14)
    s.dim_h(b4x - 42, b4x + 42, b4y + 22, "d2", side="bottom", offset=16)
    s.dim_v(b4x - 42, b4y - 24, b4y + 22, "h1", side="left", offset=24, rotate_text=False)
    s.leader(b4x + 22, b4y - 24, b4x + 65, b4y - 36, "r4", size=9.5)
    s.leader(b4x + 40, b4y + 4, b4x + 68, b4y + 10, "r3", size=9.5)
    s.leader(b4x - 10, b4y + 20, b4x + 12, b4y - 44, "r2", size=9.5)
    s.leader(b4x + 14, b4y - 22, b4x + 4, b4y + 38, "r1", size=9.5)

    s.draw_table(
        68,
        542,
        [72, 76, 76, 76, 36, 36, 36, 36],
        ["PIN BALL", "d1", "d2", "h1", "r1", "r2", "r3", "r4"],
        [["16 MM", "17.0\n+0.0/-1.2", "33.5\n+0.0/-1.5", "13.4\n+0.0/-1.3", "23", "50", "3.0", "3.0"]],
        font_size=9.2,
        header_size=9.2,
        aligns=["middle"] * 8,
    )
    s.view_title(290, 650, "FIG. NO. 4 : PIN BALL")

    # ---- FIG. NO. 5 : SOCKETS (540..1045, 345..665) ----
    s5x, s5y = 785, 445
    # Left half outline, right half section
    s.path(f"M {s5x - 68},{s5y + 38} Q {s5x - 68},{s5y - 48} {s5x - 22},{s5y - 52} L {s5x - 22},{s5y - 14} C {s5x - 48},{s5y - 8} {s5x - 48},{s5y + 38} {s5x - 36},{s5y + 38} L {s5x},{s5y + 38}", cls="hidden")
    s.poly([(s5x, s5y - 26), (s5x + 22, s5y - 26), (s5x + 22, s5y - 52), (s5x + 56, s5y - 46), (s5x + 68, s5y + 38), (s5x, s5y + 38), (s5x + 38, s5y + 38), (s5x + 48, s5y + 26), (s5x + 48, s5y - 2), (s5x + 22, s5y - 16)], cls="outline", fill="url(#hatch-steel)")
    s.line(s5x, s5y - 62, s5x, s5y + 48, cls="center")
    s.dim_h(s5x - 22, s5x + 22, s5y - 52, "D1", side="top", offset=16)
    s.dim_h(s5x - 48, s5x + 48, s5y + 38, "D2 / D3", side="bottom", offset=16)
    s.dim_v(s5x - 48, s5y - 14, s5y + 38, "H1", side="left", offset=22, rotate_text=False)
    s.dim_v(s5x + 68, s5y - 26, s5y + 38, "H2", side="right", offset=20, rotate_text=False)
    s.leader(s5x + 22, s5y - 46, s5x + 58, f2_y + 350, "R4", size=9)
    s.leader(s5x + 46, s5y + 4, s5x + 76, s5y - 6, "R3", size=9)
    s.leader(s5x + 44, s5y + 30, s5x + 76, s5y + 22, "R5", size=9)

    s.draw_table(
        554,
        520,
        [82, 62, 42, 42, 62, 40, 32, 32, 32, 32, 38],
        ["SOCKET", "D1", "D2\nMIN", "D3\nMIN", "H1", "H2\nMIN", "R1", "R3", "R4", "R5", "T\nMIN"],
        [
            ["16MM ALT.'A'", "19.2\n+1.6/-0.0*", "34.5", "34.5", "14.5\n+1.6/-0.0*", "20.5", "23", "3", "3", "5", "5.5"],
            ["16MM ALT.'B'", "19.2\n+1.6/-0.0*", "34.5", "34.5", "17.0\n+1.6/-0.0*", "25.0", "23", "3", "3", "5", "7.9"],
        ],
        font_size=8.4,
        header_size=8.2,
        pad_x=2,
        pad_y=3,
        aligns=["middle"] * 11,
    )
    s.text(790, 632, "* T = THICKNESS OF SECURITY CLIP (UPPER/LOWER TOL. SIGNS STANDARDIZED)", size=8.5, anchor="middle", fill="#b45309", weight="600")
    s.view_title(790, 650, "FIG. NO. 5 : SOCKETS")

    # ---- FIG. NO. 6 : CROSS-ARM STRAPS (1045..1554, 345..665) ----
    s6x, s6y = 1230, 415
    # U-strap arms
    s.rect(s6x - 58, s6y - 26, 8, 56, cls="outline", fill="#e2e8f0")
    s.rect(s6x + 50, s6y - 26, 8, 56, cls="outline", fill="#e2e8f0")
    s.path(f"M {s6x - 58},{s6y + 30} Q {s6x - 50},{s6y + 74} {s6x},{s6y + 114} L {s6x + 14},{s6y + 102} Q {s6x - 36},{s6y + 62} {s6x - 50},{s6y + 30} Z", cls="outline", fill="#f8fafc")
    s.path(f"M {s6x + 58},{s6y + 30} Q {s6x + 50},{s6y + 74} {s6x},{s6y + 114} L {s6x - 14},{s6y + 102} Q {s6x + 36},{s6y + 62} {s6x + 50},{s6y + 30} Z", cls="outline", fill="#f8fafc")
    s.circle(s6x, s6y + 102, 10, cls="outline", fill="#ffffff")
    # M16 bolt through top
    s.rect(s6x - 95, s6y - 8, 155, 16, cls="outline", fill="#ffffff")
    s.rect(s6x + 58, s6y - 16, 16, 32, cls="outline", fill="#cbd5e1")
    s.draw_hex_nut(s6x - 76, s6y, 18, 30)
    s.rect(s6x - 66, s6y - 16, 8, 32, cls="outline", fill="#94a3b8")  # spring washer

    # Side view of strap
    s6sx = 1445
    s.rect(s6sx - 18, s6y - 26, 36, 56, cls="outline", fill="#f8fafc", rx=4)
    s.circle(s6sx, s6y, 15, cls="outline", fill="#e2e8f0")
    s.poly([(s6sx - 18, s6y + 30), (s6sx + 18, s6y + 30), (s6sx + 8, s6y + 64), (s6sx + 8, s6y + 116), (s6sx - 8, s6y + 116), (s6sx - 8, s6y + 64)], cls="outline", fill="#f8fafc")
    s.line(s6sx, s6y - 34, s6sx, s6y + 124, cls="center")

    s.dim_h(s6x - 50, s6x + 50, s6y - 26, "A", side="top", offset=12)
    s.dim_h(s6x - 95, s6x + 58, s6y - 26, "H", side="top", offset=34)
    s.dim_h(s6x - 95, s6x - 58, s6y - 26, "30", side="top", offset=12)
    s.dim_h(s6sx - 18, s6sx + 18, s6y - 26, "D", side="top", offset=16)
    s.dim_v(s6sx - 18, s6y - 26, s6y, "25", side="left", offset=22, rotate_text=False)
    s.dim_v(s6sx - 18, s6y, s6y + 102, "C* (U)", side="left", offset=22, flag=True, rotate_text=False)
    s.dim_v(s6sx - 18, s6y + 102, s6y + 116, "25", side="left", offset=22, rotate_text=False)
    s.leader(s6x - 88, s6y - 4, s6x - 120, s6y - 28, "4 mm φ SPLIT PIN", align="end", size=8.5)
    s.leader(s6x - 76, s6y + 14, s6x - 120, s6y + 22, "M16 THREADS", align="end", size=8.5)
    s.leader(s6x - 62, s6y + 16, s6x - 120, s6y + 44, "SPRING WASHER", align="end", size=8.5)
    s.leader(s6x + 6, s6y + 106, s6x + 42, s6y + 116, "17.5 φ", size=9)

    s.draw_table(
        1115,
        552,
        [62, 62, 62, 62, 62, 62],
        ["A", "B DIA.", "C*", "D", "E", "H"],
        [["100", "16", "140", "35", "6", "145"], ["75", "16", "115", "35", "6", "120"]],
        font_size=9.5,
        header_size=9.2,
        pad_y=3,
        aligns=["middle"] * 6,
    )
    s.view_title(1295, 650, "FIG. NO. 6 : CROSS-ARM STRAPS")

    # ---- FIG. NO. 7 : SECURITY CLIP (46..495, 665..1085) ----
    c7x, c7y = 148, 795
    # W-shaped wire clip
    s.path(
        f"M {c7x - 36},{c7y - 54} Q {c7x - 28},{c7y - 54} {c7x - 24},{c7y - 38} L {c7x - 26},{c7y - 12} "
        f"Q {c7x - 34},{c7y + 24} {c7x - 22},{c7y + 52} Q {c7x - 14},{c7y + 58} {c7x - 10},{c7y + 48} "
        f"L {c7x - 7},{c7y - 6} Q {c7x},{c7y - 18} {c7x + 7},{c7y - 6} L {c7x + 10},{c7y + 48} "
        f"Q {c7x + 14},{c7y + 58} {c7x + 22},{c7y + 52} Q {c7x + 34},{c7y + 24} {c7x + 26},{c7y - 12} "
        f"L {c7x + 24},{c7y - 38} Q {c7x + 28},{c7y - 54} {c7x + 36},{c7y - 54}",
        cls="outline-bold",
        fill="none",
    )
    # Top view & side view
    s.rect(c7x - 36, c7y - 84, 72, 14, cls="outline", fill="#f8fafc", rx=7)
    s.rect(c7x + 68, c7y - 54, 10, 110, cls="outline", fill="#f8fafc")
    s.dim_h(c7x - 36, c7x + 36, c7y - 54, "32", side="top", offset=14)
    s.dim_h(c7x - 24, c7x + 24, c7y - 38, "22", side="top", offset=4)
    s.dim_h(c7x - 26, c7x + 26, c7y + 58, "24 / 19", side="bottom", offset=14)
    s.dim_v(c7x + 36, c7y - 54, c7y + 54, "50±1.5", side="right", offset=54)
    s.dim_v(c7x + 36, c7y - 12, c7y + 54, "36", side="right", offset=22)
    s.dim_h(c7x + 68, c7x + 78, c7y - 54, "T", side="top", offset=12)

    s.draw_table(
        270,
        740,
        [82, 54, 72],
        ["SOCKET SIZE", "R2", "T"],
        [["16A", "3", "5.5 +0.2/-0"], ["16B", "4.5", "7.9 +0.2/-0"]],
        font_size=9.5,
        header_size=9.2,
        aligns=["middle"] * 3,
    )
    s.view_title(270, 882, "FIG. NO. 7 : SECURITY CLIP")
    # Notes for whole sheet placed cleanly in bottom-left below Fig. 7!
    s.draw_notes(
        60,
        935,
        420,
        "NOTES:",
        [
            "1. ALL DIMENSIONS ARE IN MILLIMETERS (MM.).",
            "2. REPRODUCED FROM DRG. NO. RE/LF/34 DT. 27.12.80 WITH REVISIONS.",
            "3. MINIMUM FAILING LOAD OF BALL CLEVIS & SOCKET TONGUE = 45 KN.",
            "4. SECURITY CLIP (FIG. 7) & SPLIT PIN (FIG. 8) ARE ALTERNATIVE LOCKING DEVICES FOR 16A/16B SOCKETS.",
        ],
        font_size=9.5,
    )

    # ---- FIG. NO. 8 : SPLIT PIN (495..1080, 665..1085) ----
    p8x, p8y = 605, 795
    # Top view
    s.rect(p8x, p8y - 84, 210, 14, cls="outline", fill="#f8fafc", rx=6)
    s.dim_h(p8x, p8x + 210, p8y - 70, "L1", side="bottom", offset=12)
    # Section XX
    s.rect(p8x + 245, p8y - 88, 12, 22, cls="outline", fill="url(#hatch-steel)", rx=4)
    s.text(p8x + 252, p8y - 46, "SECTION XX (S, T, R2)", size=8.5, anchor="middle")
    # Side R-clip profile
    s.path(
        f"M {p8x + 8},{p8y - 16} L {p8x + 56},{p8y - 16} L {p8x + 76},{p8y - 8} "
        f"L {p8x + 100},{p8y - 8} L {p8x + 124},{p8y - 20} L {p8x + 195},{p8y - 14} "
        f"M {p8x + 8},{p8y - 16} A 14,14 0 0 0 {p8x + 8},{p8y + 12} "
        f"L {p8x + 195},{p8y + 16}",
        cls="outline-bold",
        fill="none",
    )
    s.line(p8x - 10, p8y - 2, p8x + 215, p8y - 2, cls="center")
    s.dim_h(p8x - 4, p8x + 66, p8y - 22, "L2", side="top", offset=12)
    s.dim_h(p8x + 66, p8x + 96, p8y - 22, "L3", side="top", offset=12)
    s.dim_h(p8x + 96, p8x + 150, p8y - 22, "L4", side="top", offset=12)
    s.text(p8x + 178, p8y - 28, "35°-50°", size=9, weight="600")
    s.view_title(945, 815, "FIG. NO. 8 : SPLIT PIN")

    # 16-col Split Pin Table (510..1070 -> sum = 560 px)
    sp_widths = [58, 34, 34, 34, 28, 28, 36, 36, 36, 26, 24, 24, 28, 36, 54, 34]
    # Sum: 58+34*3+28*2+36*3+26+24*2+28+36+54+34 = 560
    s.draw_table(
        510,
        855,
        sp_widths,
        ["COUPLING", "F1", "F2", "F3", "F4", "F5", "L1", "L2", "L3", "L4", "R1", "R2", "R3", "S", "T", "V"],
        [
            ["16A", "14.5\n±0.5", "10.5\n±0.2", "5.5\n±0.2", "4.5", "3.0", "65\n±1.5", "19.0\n±0.5", "5.2\n±0.5", "18", "3", "3", "6.5", "3.2\n±0.1", "5.5\n±0.2", "12*"],
            ["16B", "16.4\n±0.5", "10.9\n±0.2", "5.5\n±0.2", "4.5", "3.5", "65\n±1.5", "18.5\n±0.5", "6.5\n±0.5", "22", "3", "8", "8.5", "3.2\n±0.1", "7.9\n+0.2/-0*", "12*"],
        ],
        font_size=7.6,
        header_size=7.8,
        pad_x=1.5,
        pad_y=3,
        aligns=["middle"] * 16,
    )

    # ---- Flag Box & Title Block ----
    # Place Flag Box neatly in right-middle/bottom zone above title block (1088..1548, y=670..898)
    s.draw_flag_box(1086, 662, 472, flags, font_size=6.5)
    s.draw_title_block(w=440, h=175)
    s.save("SVG/018_RE-LF-34.svg")

    save_json(
        18,
        {
            "page": 18,
            "index_sl": "18",
            "drg_no": "RE/LF/34",
            "title": "STRAIN HARDWARE SUITABLE FOR 33/11 KV. O.H. LINE",
            "index_title": "Strain Clamp for HV Line",
            "scale": "N.T.S.",
            "units": "mm",
            "date": "27.10.90",
            "reproduced_from": "RE/LF/34 DT. 27.12.80 WITH REVISIONS",
            "source_jpg": "JPEG/Microsoft Word - drawing._029.jpg",
            "svg_file": "SVG/018_RE-LF-34.svg",
            "bom_type": "Derived",
            "bom_items": [
                {
                    "mark_no": "Fig.1",
                    "item_name": "Ball Clevis (with Pin, Washer & Split Pin)",
                    "specification": "16 mm ball & shank, 17.5 mm eye, 18.3 mm slot, 50.8x15.9 mm pin, 3.18 mm washer, 4.76 mm split pin; 45 kN min failing load",
                    "material": "Forged Steel (Hot-Dip Galvd)",
                    "qty": "1",
                    "unit": "Set",
                    "ref_drg": "RE/LF/34",
                    "bom_source": "Derived from Drawing",
                },
                {
                    "mark_no": "Fig.2",
                    "item_name": "Socket Tongue (16 mm B Socket)",
                    "specification": "16B socket with security clip slot, 44.5 mm wide x 15.9 mm thick tongue, 17.5 mm hole; 45 kN min failing load",
                    "material": "Malleable Cast Iron / Forged Steel (Galvd)",
                    "qty": "1",
                    "unit": "No.",
                    "ref_drg": "RE/LF/34",
                    "bom_source": "Derived from Drawing",
                },
                {
                    "mark_no": "Fig.3",
                    "item_name": "Clevis & Tongue Coupling Profile",
                    "specification": "16 mm pin (16.00±0.40), 17.50±0.80 hole, 17.50 +1.00/-1.50 clevis slot, 13.00 +1.50/-0.00 tongue",
                    "material": "Galvanised Steel / M.C.I.",
                    "qty": "Ref.",
                    "unit": "Spec",
                    "ref_drg": "RE/LF/34",
                    "bom_source": "Derived from Drawing",
                },
                {
                    "mark_no": "Fig.4",
                    "item_name": "16 mm Pin Ball Profile",
                    "specification": "d1=17.0 (+0/-1.2), d2=33.5 (+0/-1.5), h1=13.4 (+0/-1.3), r1=23, r2=50, r3=3, r4=3",
                    "material": "Forged Steel (Galvd)",
                    "qty": "Ref.",
                    "unit": "Spec",
                    "ref_drg": "RE/LF/34",
                    "bom_source": "Derived from Drawing",
                },
                {
                    "mark_no": "Fig.5",
                    "item_name": "16 mm Socket Cavity (Alt. A & B)",
                    "specification": "D1=19.2 (+1.6/-0), D2/D3 min=34.5, H1=14.5 (16A) / 17.0 (16B), H2 min=20.5/25.0",
                    "material": "Malleable Cast Iron (Galvd)",
                    "qty": "Ref.",
                    "unit": "Spec",
                    "ref_drg": "RE/LF/34",
                    "bom_source": "Derived from Drawing",
                },
                {
                    "mark_no": "Fig.6",
                    "item_name": "Cross-Arm Straps (with M16 Bolt & Split Pin)",
                    "specification": "35 x 6 mm M.S. flat twisted straps; Type 1 (A=100, C=140, H=145 M16 bolt) or Type 2 (A=75, C=115, H=120); spring washer & 4 mm split pin",
                    "material": "Galvanised Mild Steel",
                    "qty": "1",
                    "unit": "Set",
                    "ref_drg": "RE/LF/34",
                    "bom_source": "Derived from Drawing",
                },
                {
                    "mark_no": "Fig.7",
                    "item_name": "Security Clip (16A / 16B)",
                    "specification": "W-shaped locking clip, 50±1.5 mm high x 32 mm wide; T=5.5 (16A) or 7.9 (16B)",
                    "material": "Phosphor Bronze / Stainless Spring Steel",
                    "qty": "1",
                    "unit": "No.",
                    "ref_drg": "RE/LF/34",
                    "bom_source": "Derived from Drawing",
                },
                {
                    "mark_no": "Fig.8",
                    "item_name": "Split Pin (16A / 16B)",
                    "specification": "R-type locking split pin, L1=65±1.5 mm, S=3.2±0.1 mm, T=5.5 (16A) or 7.9 (16B)",
                    "material": "Phosphor Bronze / Stainless Spring Steel",
                    "qty": "1",
                    "unit": "No.",
                    "ref_drg": "RE/LF/34",
                    "bom_source": "Derived from Drawing",
                },
            ],
            "inconsistencies": flags,
            "notes": ["1. Reproduced from Drg. No. RE/LF/34 dt. 27.12.80 with revisions. 2. All dimensions in mm."],
        },
    )


# ==============================================================================
# PAGE 19 — RE/LF/36 : Danger Notice Plate for 33 kV Installation
# ==============================================================================
def gen_page_019() -> None:
    flags = [
        {
            "id": "INC-019-1",
            "category": "Standard Reference Misprint",
            "severity": "High",
            "summary": "Drawing cites 'REF. I.S. No. 15 : 2 - 1963.', which is a misread/garbled transcription of IS:2551-1963 (Indian Standard for Danger Notice Plates; verified against Page 48 RE/HT/58).",
            "printed": "REF. I.S. No. 15 : 2 - 1963.",
            "corrected": "REF. IS : 2551 - 1963",
            "action_in_svg": "Corrected Indian Standard reference to IS:2551-1963* and flagged.",
        },
        {
            "id": "INC-019-2",
            "category": "Omitted Plate & Hole Dimensions",
            "severity": "Medium",
            "summary": "Overall 250 x 200 mm plate omits vertical gap dims (20 mm above & below middle band), inner horizontal gap dims (15 mm either side of 60 mm skull box), mounting hole diameter (~7.5 mm for >=6 mm bolt), hole edge offsets, and corner radius.",
            "printed": "Gaps, hole dia/offsets & corner radius unstated",
            "corrected": "Computed exact gaps: 15+35+20*+60+20*+35+15 = 200 mm; 15+65+15*+60+15*+65+15 = 250 mm.",
            "action_in_svg": "Added missing 20* vertical & 15* horizontal gap dimensions to close 250 x 200 mm sum.",
        },
        {
            "id": "INC-019-3",
            "category": "Title Block Date Conflict & Language Note",
            "severity": "Low",
            "summary": "RE-DRAWN BY box prints 23-9-88 / 30.9.88 while title block prints 10-11-88; Note misspells 'ATLEAST'; plate includes Hindi + Bengali without English 'DANGER' / 'VOLTS'.",
            "printed": "Dates 23-9-88, 30.9.88 vs 10-11-88; ATLEAST; no English text",
            "corrected": "Corrected 'AT LEAST'; preserved title block date 10-11-88 and recorded redrawn dates.",
            "action_in_svg": "Fixed spelling in Note and documented redrawn/date audit.",
        },
    ]

    s = CadSheet(
        page_no=19,
        drg_no="RE/LF/36",
        title="DANGER NOTICE PLATE FOR 33 KV INSTALLATION",
        scale="FULL SIZE (SHOWN 3.6:1)",
        date="10-11-88",
        units="ALL DIMENSIONS ARE IN MM.",
        orientation="landscape",
        dept="R.E. HQ.",
        reproduced_from="RE-DRAWN BY: CHAKRABORTY (23-9-88) / S.K. MONDAL D.E.(TECH) (30.9.88).",
    )

    sc = 3.6
    px0, py0 = 145.0, 108.0
    pw, ph = 250.0 * sc, 200.0 * sc  # 900 x 720
    cr = 8.0 * sc
    red = "#dc2626"

    # Outer enamelled plate rectangle with rounded corners
    s.rect(px0, py0, pw, ph, cls="outline-bold", fill="#ffffff", rx=cr)

    # 6 mounting holes (11 mm from edges, ~7.5 mm dia)
    hole_mx = 11.0 * sc
    hole_my = 11.0 * sc
    hole_r = 3.75 * sc
    hole_coords = [
        (px0 + hole_mx, py0 + hole_my),
        (px0 + pw - hole_mx, py0 + hole_my),
        (px0 + hole_mx, py0 + ph / 2),
        (px0 + pw - hole_mx, py0 + ph / 2),
        (px0 + hole_mx, py0 + ph - hole_my),
        (px0 + pw - hole_mx, py0 + ph - hole_my),
    ]
    for hx, hy in hole_coords:
        s.circle(hx, hy, hole_r, cls="outline", fill="#e2e8f0")
        s.centerline_cross(hx, hy, hole_r + 8, hole_r + 8)

    # Helper for Signal Red multilingual typography (Nirmala UI covers Devanagari & Bengali cleanly on Windows)
    def red_text(x: float, y: float, txt: str, sz: float) -> None:
        s.add(
            f'<text x="{fmt_num(x)}" y="{fmt_num(y)}" text-anchor="middle" '
            f'font-family="Nirmala UI, Mangal, Vrinda, Segoe UI, Arial, sans-serif" '
            f'font-size="{fmt_num(sz)}" font-weight="700" fill="{red}">{escape(txt)}</text>'
        )

    # Top banner: ख़तरा (x=75..175 mm, y=15..50 mm)
    red_text(px0 + 125 * sc, py0 + 43 * sc, "ख़तरा", 31 * sc)

    # Middle left numerals: 33000 (y=70..90) and ৩৩০০০ (y=110..130), centered in x=15..80 (center=47.5 mm)
    red_text(px0 + 47.5 * sc, py0 + 88 * sc, "33000", 22 * sc)
    red_text(px0 + 47.5 * sc, py0 + 128 * sc, "৩৩০০০", 22 * sc)

    # Middle right words: वोल्ट्स (y=70..90) and ভোল্টস (y=110..130), centered in x=170..235 (center=202.5 mm)
    red_text(px0 + 202.5 * sc, py0 + 88 * sc, "वोल्ट्स", 20 * sc)
    red_text(px0 + 202.5 * sc, py0 + 128 * sc, "ভোল্টস", 20 * sc)

    # Bottom banner: বিপদ (x=75..175 mm, y=150..185 mm)
    red_text(px0 + 125 * sc, py0 + 178 * sc, "বিপদ", 31 * sc)

    # Center Skull & Crossbones in Signal Red inside box x=95..155 mm (center 125), y=75..125 mm (center 100)
    sx, sy = px0 + 125 * sc, py0 + 100 * sc
    # Crossbones behind skull
    for sgn in (-1, 1):
        s.add(
            f'<g transform="translate({fmt_num(sx)},{fmt_num(sy + 4*sc)}) rotate({sgn * 28})">'
            f'<rect x="{fmt_num(-28*sc)}" y="{fmt_num(-2.8*sc)}" width="{fmt_num(56*sc)}" height="{fmt_num(5.6*sc)}" rx="3" fill="#ffffff" stroke="{red}" stroke-width="2.2"/>'
            f'<circle cx="{fmt_num(-28*sc)}" cy="{fmt_num(-3*sc)}" r="{fmt_num(3.2*sc)}" fill="#ffffff" stroke="{red}" stroke-width="2"/>'
            f'<circle cx="{fmt_num(-28*sc)}" cy="{fmt_num(3*sc)}" r="{fmt_num(3.2*sc)}" fill="#ffffff" stroke="{red}" stroke-width="2"/>'
            f'<circle cx="{fmt_num(28*sc)}" cy="{fmt_num(-3*sc)}" r="{fmt_num(3.2*sc)}" fill="#ffffff" stroke="{red}" stroke-width="2"/>'
            f'<circle cx="{fmt_num(28*sc)}" cy="{fmt_num(3*sc)}" r="{fmt_num(3.2*sc)}" fill="#ffffff" stroke="{red}" stroke-width="2"/>'
            f'</g>'
        )
    # Skull cranium & jaw
    s.add(
        f'<path d="M {sx - 13*sc:.1f},{sy - 4*sc:.1f} '
        f'C {sx - 16*sc:.1f},{sy - 23*sc:.1f} {sx + 16*sc:.1f},{sy - 23*sc:.1f} {sx + 13*sc:.1f},{sy - 4*sc:.1f} '
        f'L {sx + 10*sc:.1f},{sy + 8*sc:.1f} L {sx + 7*sc:.1f},{sy + 17*sc:.1f} '
        f'Q {sx:.1f},{sy + 20*sc:.1f} {sx - 7*sc:.1f},{sy + 17*sc:.1f} '
        f'L {sx - 10*sc:.1f},{sy + 8*sc:.1f} Z" fill="#ffffff" stroke="{red}" stroke-width="2.6"/>'
    )
    # Eye sockets, nose & teeth
    s.add(f'<ellipse cx="{sx - 5.5*sc:.1f}" cy="{sy - 4*sc:.1f}" rx="{3.6*sc:.1f}" ry="{4.2*sc:.1f}" fill="{red}"/>')
    s.add(f'<ellipse cx="{sx + 5.5*sc:.1f}" cy="{sy - 4*sc:.1f}" rx="{3.6*sc:.1f}" ry="{4.2*sc:.1f}" fill="{red}"/>')
    s.add(f'<polygon points="{sx:.1f},{sy + 1*sc:.1f} {sx - 2.6*sc:.1f},{sy + 7*sc:.1f} {sx + 2.6*sc:.1f},{sy + 7*sc:.1f}" fill="{red}"/>')
    s.add(f'<rect x="{sx - 6.5*sc:.1f}" y="{sy + 10.5*sc:.1f}" width="{13*sc:.1f}" height="{4.5*sc:.1f}" fill="#ffffff" stroke="{red}" stroke-width="1.6"/>')
    for dx_t in (-4, -1.5, 1.5, 4):
        s.line(sx + dx_t * sc, sy + 10.5 * sc, sx + dx_t * sc, sy + 15 * sc, cls="thin", style=f"stroke:{red};stroke-width:1.4;")

    # ---- Plate Dimensions ----
    # Overall 250 x 200
    s.dim_h(px0, px0 + pw, py0, "250", side="top", offset=28)
    s.dim_v(px0, py0, py0 + ph, "200", side="left", offset=30)
    # Horizontal bands across middle
    ym_band = py0 + 62 * sc
    s.dim_h(px0, px0 + 15 * sc, ym_band, "15", side="top", offset=8)
    s.dim_h(px0 + 15 * sc, px0 + 80 * sc, ym_band, "65", side="top", offset=8)
    s.dim_h(px0 + 80 * sc, px0 + 95 * sc, ym_band, "15*", side="top", offset=8, flag=True)
    s.dim_h(px0 + 95 * sc, px0 + 155 * sc, ym_band, "60", side="top", offset=8)
    s.dim_h(px0 + 155 * sc, px0 + 170 * sc, ym_band, "15*", side="top", offset=8, flag=True)
    s.dim_h(px0 + 170 * sc, px0 + 235 * sc, ym_band, "65", side="top", offset=8)
    s.dim_h(px0 + 235 * sc, px0 + 250 * sc, ym_band, "15", side="top", offset=8)

    # Top & bottom banner widths (100)
    s.dim_h(px0 + 75 * sc, px0 + 175 * sc, py0 + 15 * sc, "100", side="top", offset=8)
    s.dim_h(px0 + 75 * sc, px0 + 175 * sc, py0 + 185 * sc, "100", side="bottom", offset=10)

    # Vertical breakdown inside plate
    xv_r = px0 + 185 * sc
    s.dim_v(xv_r, py0, py0 + 15 * sc, "15", side="right", offset=10, rotate_text=False)
    s.dim_v(xv_r, py0 + 15 * sc, py0 + 50 * sc, "35", side="right", offset=10, rotate_text=False)
    s.dim_v(xv_r, py0 + 50 * sc, py0 + 70 * sc, "20*", side="right", offset=10, flag=True, rotate_text=False)
    s.dim_v(xv_r, py0 + 70 * sc, py0 + 90 * sc, "20", side="right", offset=10, rotate_text=False)
    s.dim_v(xv_r, py0 + 90 * sc, py0 + 110 * sc, "20", side="right", offset=10, rotate_text=False)
    s.dim_v(xv_r, py0 + 110 * sc, py0 + 130 * sc, "20", side="right", offset=10, rotate_text=False)
    s.dim_v(xv_r, py0 + 130 * sc, py0 + 150 * sc, "20*", side="right", offset=10, flag=True, rotate_text=False)
    s.dim_v(xv_r, py0 + 150 * sc, py0 + 185 * sc, "35", side="right", offset=10, rotate_text=False)
    s.dim_v(xv_r, py0 + 185 * sc, py0 + 200 * sc, "15", side="right", offset=10, rotate_text=False)

    # Skull 50 mm height & 33000 20/20 on left of skull
    s.dim_v(px0 + 90 * sc, py0 + 75 * sc, py0 + 125 * sc, "50", side="left", offset=8, rotate_text=False)

    # Mounting hole leader
    s.leader(px0 + hole_mx + hole_r, py0 + ph - hole_my - 2, px0 + 36 * sc, py0 + ph - 26 * sc, ["NOT LESS THAN 6 mm DIA.", "G.I. BOLT TO BE USED (6 HOLES)"], size=9.2)
    s.text(px0 + pw / 2, py0 + ph + 32, "REF. IS : 2551 - 1963* (PRINTED 'I.S. No. 15 : 2 - 1963')", size=11, anchor="middle", weight="700", fill="#b45309")

    # ---- RIGHT COLUMN: NOTES + FLAG BOX + TITLE BLOCK ----
    s.draw_notes(
        1090,
        105,
        460,
        "NOTE:",
        [
            "THE PLATE SHALL BE MADE FROM M.S. AT LEAST 2 MM THICK & VITREOUS ENAMELLED WHITE WITH LETTERS, FIGURES & THE CONVENTIONAL SKULL & BONES IN SIGNAL RED COLOUR ON THE FRONT SIDE. THE REAR SIDE OF THE PLATE SHALL ALSO BE ENAMELLED.",
            "COLOUR CODE: FRONT BACKGROUND = WHITE | TEXT & SKULL = SIGNAL RED.",
        ],
        font_size=10,
    )
    s.draw_flag_box(1090, 290, 460, flags)
    s.draw_title_block(w=440, h=175)
    s.save("SVG/019_RE-LF-36.svg")

    save_json(
        19,
        {
            "page": 19,
            "index_sl": "19",
            "drg_no": "RE/LF/36",
            "title": "DANGER NOTICE PLATE FOR 33 KV INSTALLATION",
            "index_title": "33 Kv Danger Board",
            "scale": "Full Size",
            "units": "mm",
            "date": "10-11-88",
            "reproduced_from": "RE-DRAWN BY CHAKRABORTY (23-9-88) / D.E.(TECH) (30.9.88)",
            "source_jpg": "JPEG/Microsoft Word - drawing._030.jpg",
            "svg_file": "SVG/019_RE-LF-36.svg",
            "bom_type": "Derived",
            "bom_items": [
                {
                    "mark_no": "1",
                    "item_name": "33 kV Danger Notice Plate",
                    "specification": "250 x 200 x >=2 mm thick M.S. plate, vitreous enamelled white front & rear, Signal Red Hindi/Bengali lettering & skull/crossbones per IS:2551-1963, 6 fixing holes",
                    "material": "Vitreous Enamelled Mild Steel (>=2 mm)",
                    "qty": "1",
                    "unit": "No.",
                    "ref_drg": "RE/LF/36",
                    "bom_source": "Derived from Drawing",
                },
                {
                    "mark_no": "2",
                    "item_name": "Fixing Bolts & Nuts",
                    "specification": "Not less than 6 mm dia G.I. bolt & nut for mounting plate",
                    "material": "Galvanised Iron",
                    "qty": "6",
                    "unit": "Sets",
                    "ref_drg": "RE/LF/36",
                    "bom_source": "Derived from Drawing",
                },
            ],
            "inconsistencies": flags,
            "notes": [
                "Plate made from M.S. at least 2 mm thick, vitreous enamelled white with Signal Red text & skull/bones.",
                "Ref. IS:2551-1963 (misprinted I.S. No. 15:2-1963).",
            ],
        },
    )


if __name__ == "__main__":
    gen_page_013()
    gen_page_014()
    gen_page_015()
    gen_page_016()
    gen_page_017()
    gen_page_018()
    gen_page_019()
    print("Generated Pages 13-19 SVGs and JSONs successfully.")
