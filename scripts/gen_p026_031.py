"""Generate clean CAD SVGs, BOM JSONs, and Consistency Flags for Pages 26 to 31."""
from __future__ import annotations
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


def draw_rail_profile(
    s: CadSheet,
    cx: float,
    cy: float,
    h: float,
    foot_w: float,
    head_w: float,
    rotate: float = 0,
    cls: str = "hidden",
) -> None:
    """Draw schematic Flat-Bottom Rail profile centered at (cx, cy), foot at bottom unless rotated."""
    web_t = max(4.0, head_w * 0.22)
    foot_t = max(5.0, h * 0.14)
    head_t = max(7.0, h * 0.28)
    pts_local = [
        (-foot_w / 2, h / 2),
        (foot_w / 2, h / 2),
        (foot_w / 2, h / 2 - foot_t * 0.65),
        (web_t / 2 + 3, h / 2 - foot_t),
        (web_t / 2, h / 2 - foot_t - 4),
        (web_t / 2, -h / 2 + head_t + 4),
        (head_w / 2, -h / 2 + head_t),
        (head_w / 2, -h / 2 + 3),
        (head_w / 2 - 4, -h / 2),
        (-head_w / 2 + 4, -h / 2),
        (-head_w / 2, -h / 2 + 3),
        (-head_w / 2, -h / 2 + head_t),
        (-web_t / 2, -h / 2 + head_t + 4),
        (-web_t / 2, h / 2 - foot_t - 4),
        (-web_t / 2 - 3, h / 2 - foot_t),
        (-foot_w / 2, h / 2 - foot_t * 0.65),
    ]
    rad = math.radians(rotate)
    ca, sa = math.cos(rad), math.sin(rad)
    pts = [(cx + px * ca - py * sa, cy + px * sa + py * ca) for px, py in pts_local]
    s.poly(pts, cls=cls, fill="none")


def draw_d_iron_clamp(s: CadSheet, x0: float, y: float, w: float = 34, h: float = 22) -> None:
    """Draw schematic D-iron shackle/clamp extending rightward from x0 centered at y."""
    s.rect(x0, y - h / 2, w, 4, cls="outline", fill="#e2e8f0")
    s.rect(x0, y + h / 2 - 4, w, 4, cls="outline", fill="#e2e8f0")
    s.path(
        f"M {x0 + w:.2f},{y - h / 2:.2f} A {h/2:.2f},{h/2:.2f} 0 0 1 {x0 + w:.2f},{y + h / 2:.2f}",
        cls="outline",
    )
    s.line(x0 + w - 4, y - h / 2, x0 + w - 4, y + h / 2, cls="thin")


# ==============================================================================
# PAGE 26 : RE/LF/50 - M.S. Bracket for L.T. Line on P.C.C. Pole (Portrait)
# ==============================================================================
def gen_page_026() -> None:
    flags = [
        {
            "id": "INC-026-1",
            "category": "Spelling / Typos",
            "severity": "Low",
            "summary": "Multiple spelling errors on sheet: 'SUPERSEEDES' (bottom note), 'CONTRY' (Note 2), and 'CLEARENCE' (Note 5).",
            "printed": "SUPERSEEDES; CROSS CONTRY LINE; GROUND CLEARENCE",
            "corrected": "SUPERSEDES; CROSS COUNTRY LINE; GROUND CLEARANCE",
            "action_in_svg": "Corrected spelling in notes and supersession text."
        },
        {
            "id": "INC-026-2",
            "category": "Geometry / Reference Clarification",
            "severity": "Low",
            "summary": "Left-side '50' mm dimension above pole top refers to the adjacent D-iron clamp (6550 mm above G.L. assuming 1500 mm burial of 8000 mm pole), NOT the bracket top (7100 mm in Fig. 1; 6625 mm in Fig. 2). 'FROM G.L. 6050' (Fig. 1) and '5650' (Fig. 2) measure to the lowest D-iron clamp.",
            "printed": "50 above pole top; FROM G.L. 6050 / 5650",
            "corrected": "Modeled exact 1500 mm burial (6500 mm above G.L.): Fig.1 bottom D-iron = 6050 mm, top of bracket = 7100 mm; Fig.2 bottom D-iron = 5650 mm, top of bracket = 6625 mm.",
            "action_in_svg": "Drawn to exact proportional 1:10 geometry with clear extension lines."
        },
        {
            "id": "INC-026-3",
            "category": "Title vs Index Mismatch",
            "severity": "Low",
            "summary": "Sheet title specifies 'GENERAL ARRANGEMENT OF M.S. ANGLE IRON BRACKET FOR DRAWING 3 PH. 4 WIRE (PMEN) LT. OH. LINE ON 8 M. P.C.C. POLE', whereas Index states 'M.S. Bracket for L.T. Line on P.C.C. Pole'.",
            "printed": "Sheet: ... (PMEN) LT. OH. LINE ON 8 M. P.C.C. POLE",
            "corrected": "Preserved full drawing title and noted Index title in metadata.",
            "action_in_svg": "Retained full descriptive title in title block."
        }
    ]

    s = CadSheet(
        page_no=26,
        drg_no="RE/LF/50",
        title="GENERAL ARRANGEMENT OF M.S. ANGLE IRON BRACKET FOR DRAWING 3 PH. 4 WIRE (PMEN) L.T. O.H. LINE ON 8 M. P.C.C. POLE",
        scale="STATED ABOVE (~1:10 / ~1:3)",
        date="2.11.89",
        units="ALL DIMENSIONS ARE IN M.M.",
        orientation="portrait",
        dept="R.E. (H.Q.)",
        checked_by="D.E. (TECH) / S.E. RE (PLG)",
        approved_by="C.E. (R.E.)",
        reproduced_from="THIS DRAWING SUPERSEDES DRG. NO. RE/LF/50 DT. 13.12.85."
    )

    sc = 0.45  # 1 mm = 0.45 px for Fig 1 & Fig 2
    y_pole_top = 415
    pole_w_top = 150 * sc  # 67.5 px

    # --- FIG. 1 (Left) ---
    px1 = 175
    y_pole_bot1 = 875
    # Tapered 8000 mm P.C.C. pole (approx 150 top -> 185 at break)
    s.poly([
        (px1 - pole_w_top / 2, y_pole_top),
        (px1 + pole_w_top / 2, y_pole_top),
        (px1 + pole_w_top / 2 + 8, y_pole_bot1),
        (px1 - pole_w_top / 2 - 8, y_pole_bot1),
    ], cls="outline", fill="#f8fafc")
    s.draw_break_line(px1 - pole_w_top / 2 - 12, px1 + pole_w_top / 2 + 12, y_pole_bot1)
    s.line(px1, y_pole_top - 15, px1, y_pole_bot1 + 10, cls="center")
    s.text(px1 - 12, 740, "8000 LG. P.C.C. POLE", size=10.5, anchor="middle", rotate=-90, weight="600")
    s.dim_h(px1 - pole_w_top / 2, px1 + pole_w_top / 2, y_pole_top, "150", side="top", offset=18)

    # Fig 1 Bracket: 65x65x6 M.S. Angle, 1200 mm long
    # Pole clamp X at 100 below pole top, Y at 400 below X, bottom 100 below Y
    # So bracket bottom = y_pole_top + 600*sc, bracket top = bracket bottom - 1200*sc = y_pole_top - 600*sc
    bx1 = px1 + pole_w_top / 2 + 2
    y_b1_bot = y_pole_top + 600 * sc  # 685
    y_b1_top = y_b1_bot - 1200 * sc   # 145
    ang_w = 65 * sc * 0.55
    s.rect(bx1, y_b1_top, ang_w, 1200 * sc, cls="outline", fill="#e2e8f0")
    s.line(bx1 + 5, y_b1_top, bx1 + 5, y_b1_bot, cls="thin")

    # Pole clamps X (at 100 below pole top) and Y (at 500 below pole top)
    yx1 = y_pole_top + 100 * sc
    yy1 = y_pole_top + 500 * sc
    for cy_c, lbl in ((yx1, "X"), (yy1, "Y")):
        s.rect(px1 - pole_w_top / 2 - 16, cy_c - 10, pole_w_top + 36, 20, cls="outline", fill="#cbd5e1")
        s.circle(px1 - pole_w_top / 2 - 8, cy_c, 3.5, cls="outline", fill="#ffffff")
        s.circle(px1 + pole_w_top / 2 + 10, cy_c, 3.5, cls="outline", fill="#ffffff")
        s.line(px1 - pole_w_top / 2 - 22, cy_c, bx1 + ang_w + 10, cy_c, cls="center")
        s.callout_circle(px1 - pole_w_top / 2 - 26, cy_c + 26, lbl, r=10)

    # 5 D-iron clamps at 50, 300, 550, 800, 1050 mm from top of bracket
    d1_ys = [y_b1_top + d * sc for d in (50, 300, 550, 800, 1050)]
    for dy in d1_ys:
        draw_d_iron_clamp(s, bx1 + ang_w, dy, w=30, h=20)
        s.line(bx1 - 6, dy, bx1 + ang_w + 36, dy, cls="center")

    # Left vertical dims on Fig. 1
    lx1 = px1 - pole_w_top / 2 - 28
    s.dim_v(lx1, d1_ys[2], y_pole_top, "50", side="left", offset=16, ext_x1=bx1, ext_x2=px1 - pole_w_top / 2, rotate_text=False)
    s.dim_v(lx1, y_pole_top, yx1, "100", side="left", offset=16, ext_x1=px1 - pole_w_top / 2, rotate_text=False)
    s.dim_v(lx1, yx1, yy1, "400", side="left", offset=16)
    s.dim_v(lx1, yy1, y_b1_bot, "100", side="left", offset=16, ext_x2=bx1, rotate_text=False)

    # Right vertical dims on Fig. 1 (50, 250, 250, 250, 250, 150 = 1200)
    rx1 = bx1 + ang_w + 32
    s.dim_v(rx1, y_b1_top, d1_ys[0], "50", side="right", offset=14, ext_x1=bx1 + ang_w, rotate_text=False)
    for i in range(4):
        s.dim_v(rx1, d1_ys[i], d1_ys[i + 1], "250", side="right", offset=14)
    s.dim_v(rx1, d1_ys[4], y_b1_bot, "150", side="right", offset=14, ext_x2=bx1 + ang_w)
    s.dim_v(rx1 + 36, y_b1_top, y_b1_bot, "1200", side="right", offset=16, ext_x1=bx1 + ang_w, ext_x2=bx1 + ang_w)

    # G.L. height arrow in Fig 1
    s.line(bx1 + 14, d1_ys[4], bx1 + 14, y_pole_bot1 + 10, cls="dim-line")
    s.text(bx1 + 6, 780, "FROM G.L. 6050", size=10, anchor="middle", rotate=-90, weight="600")

    s.leader(bx1 + ang_w / 2, y_b1_top + 45, bx1 - 12, y_b1_top - 22, "65 x 65 x 6 M.S. ANGLE", align="end")
    s.leader(bx1 + ang_w + 18, d1_ys[0] - 8, bx1 + 52, y_b1_top - 34, "D - IRON CLAMPS")
    s.leader(px1 + pole_w_top / 2 + 12, yy1 + 8, px1 + 48, yy1 + 65, "50 x 6 M.S. CLAMP")
    s.view_title(px1, 918, "FIG. 1")

    # --- FIG. 2 (Middle) ---
    px2 = 415
    y_pole_bot2 = 875
    s.poly([
        (px2 - pole_w_top / 2, y_pole_top),
        (px2 + pole_w_top / 2, y_pole_top),
        (px2 + pole_w_top / 2 + 8, y_pole_bot2),
        (px2 - pole_w_top / 2 - 8, y_pole_bot2),
    ], cls="outline", fill="#f8fafc")
    s.draw_break_line(px2 - pole_w_top / 2 - 12, px2 + pole_w_top / 2 + 12, y_pole_bot2)
    s.line(px2, y_pole_top - 15, px2, y_pole_bot2 + 10, cls="center")
    s.text(px2 - 12, 740, "8000 LG. P.C.C. POLE", size=10.5, anchor="middle", rotate=-90, weight="600")

    # Fig 2 Bracket: 1050 mm long; Clamp X at 100 below pole top, Z at 600 below X; ends 225 beyond X & Z
    bx2 = px2 + pole_w_top / 2 + 2
    yx2 = y_pole_top + 100 * sc  # 460
    yz2 = yx2 + 600 * sc         # 730
    y_b2_top = yx2 - 225 * sc    # 358.75
    y_b2_bot = yz2 + 225 * sc    # 831.25
    s.rect(bx2, y_b2_top, ang_w, 1050 * sc, cls="outline", fill="#e2e8f0")
    s.line(bx2 + 5, y_b2_top, bx2 + 5, y_b2_bot, cls="thin")

    for cy_c, lbl in ((yx2, "X"), (yz2, "Z")):
        s.rect(px2 - pole_w_top / 2 - 16, cy_c - 10, pole_w_top + 36, 20, cls="outline", fill="#cbd5e1")
        s.circle(px2 - pole_w_top / 2 - 8, cy_c, 3.5, cls="outline", fill="#ffffff")
        s.circle(px2 + pole_w_top / 2 + 10, cy_c, 3.5, cls="outline", fill="#ffffff")
        s.line(px2 - pole_w_top / 2 - 22, cy_c, bx2 + ang_w + 10, cy_c, cls="center")
        s.callout_circle(px2 - pole_w_top / 2 - 26, cy_c + 26, lbl, r=10)

    # 4 D-iron clamps at 75, 375, 675, 975 mm from bracket top
    d2_ys = [y_b2_top + d * sc for d in (75, 375, 675, 975)]
    for dy in d2_ys:
        draw_d_iron_clamp(s, bx2 + ang_w, dy, w=30, h=20)
        s.line(bx2 - 6, dy, bx2 + ang_w + 36, dy, cls="center")

    lx2 = px2 - pole_w_top / 2 - 22
    s.dim_v(lx2, d2_ys[0], y_pole_top, "50", side="left", offset=12, ext_x1=bx2, ext_x2=px2 - pole_w_top / 2, rotate_text=False)
    s.dim_v(lx2, y_pole_top, yx2, "100", side="left", offset=12, rotate_text=False)
    s.dim_v(lx2, yx2, yz2, "600", side="left", offset=12)

    rx2 = bx2 + ang_w + 32
    s.dim_v(rx2, y_b2_top, d2_ys[0], "75", side="right", offset=14, ext_x1=bx2 + ang_w, rotate_text=False)
    for i in range(3):
        s.dim_v(rx2, d2_ys[i], d2_ys[i + 1], "300", side="right", offset=14)
    s.dim_v(rx2, d2_ys[3], y_b2_bot, "75", side="right", offset=14, ext_x2=bx2 + ang_w, rotate_text=False)
    s.dim_v(rx2 + 36, y_b2_top, y_b2_bot, "1050", side="right", offset=16, ext_x1=bx2 + ang_w, ext_x2=bx2 + ang_w)

    s.line(bx2 + 14, d2_ys[3], bx2 + 14, y_pole_bot2 + 10, cls="dim-line")
    s.text(bx2 + 6, 800, "FROM G.L. 5650", size=10, anchor="middle", rotate=-90, weight="600")
    s.leader(px2 + pole_w_top / 2 + 12, yz2 + 8, px2 + 34, yz2 + 72, "50 x 6 M.S. CLAMP")
    s.view_title(px2, 918, "FIG. 2")
    s.text(295, 955, "SCALE : ~ 1:10", size=11, anchor="middle", weight="700", underline=True)

    # --- M.S. ANGLE BRACKET FOR FIG. 1 (Bottom Left) ---
    b1x, b1y = 85, 1020
    sc_b = 0.34  # 1200 mm -> 408 px
    L1 = 1200 * sc_b
    leg_px = 65 * sc_b  # 22.1 px
    # Top view (D-iron flange)
    s.rect(b1x, b1y, L1, leg_px, cls="outline", fill="#f8fafc")
    s.line(b1x, b1y + leg_px - 3, b1x + L1, b1y + leg_px - 3, cls="thin")
    holes1_top = [50, 300, 550, 800, 1050]
    hy1_t = b1y + 30 * sc_b
    for pos in holes1_top:
        hx = b1x + pos * sc_b
        s.circle(hx, hy1_t, 4, cls="outline", fill="#ffffff")
        s.centerline_cross(hx, hy1_t, 7, 10)
    # Top hole spacing dims
    xs1_t = [b1x] + [b1x + p * sc_b for p in holes1_top] + [b1x + L1]
    lbls1_t = ["50", "250", "250", "250", "250", "150"]
    for i, lb in enumerate(lbls1_t):
        s.dim_h(xs1_t[i], xs1_t[i + 1], b1y, lb, side="top", offset=14)
    s.dim_h(b1x, b1x + L1, b1y + leg_px, "1200", side="bottom", offset=16)
    s.dim_v(b1x + L1, b1y, hy1_t, "30", side="right", offset=14, rotate_text=False)

    # Bottom view (Pole clamp flange)
    b1y2 = b1y + 68
    s.rect(b1x, b1y2, L1, leg_px, cls="outline", fill="#f8fafc")
    s.line(b1x, b1y2 + 3, b1x + L1, b1y2 + 3, cls="thin")
    holes1_bot = [700, 1100]
    hy1_b = b1y2 + leg_px - 30 * sc_b
    for pos in holes1_bot:
        hx = b1x + pos * sc_b
        s.circle(hx, hy1_b, 4, cls="outline", fill="#ffffff")
        s.centerline_cross(hx, hy1_b, 7, 10)
    xs1_b = [b1x, b1x + 700 * sc_b, b1x + 1100 * sc_b, b1x + L1]
    for i, lb in enumerate(["700", "400", "100"]):
        s.dim_h(xs1_b[i], xs1_b[i + 1], b1y2 + leg_px, lb, side="bottom", offset=16)
    s.dim_v(b1x + L1, hy1_b, b1y2 + leg_px, "30", side="right", offset=14, rotate_text=False)
    s.view_title(b1x + L1 / 2, b1y2 + leg_px + 42, "M.S. ANGLE BRACKET FOR FIG. 1")

    # --- M.S. ANGLE BRACKET FOR FIG. 2 ---
    b2x, b2y = 85, 1235
    L2 = 1050 * sc_b  # 357 px
    s.rect(b2x, b2y, L2, leg_px, cls="outline", fill="#f8fafc")
    s.line(b2x, b2y + leg_px - 3, b2x + L2, b2y + leg_px - 3, cls="thin")
    holes2_top = [75, 375, 675, 975]
    hy2_t = b2y + 30 * sc_b
    for pos in holes2_top:
        hx = b2x + pos * sc_b
        s.circle(hx, hy2_t, 4, cls="outline", fill="#ffffff")
        s.centerline_cross(hx, hy2_t, 7, 10)
    xs2_t = [b2x] + [b2x + p * sc_b for p in holes2_top] + [b2x + L2]
    for i, lb in enumerate(["75", "300", "300", "300", "75"]):
        s.dim_h(xs2_t[i], xs2_t[i + 1], b2y, lb, side="top", offset=14)
    s.dim_h(b2x, b2x + L2, b2y + leg_px, "1050", side="bottom", offset=16)
    s.dim_v(b2x + L2, b2y, hy2_t, "30", side="right", offset=14, rotate_text=False)
    s.dim_v(b2x + L2, hy2_t, b2y + leg_px, "35", side="right", offset=34, rotate_text=False)

    b2y2 = b2y + 68
    s.rect(b2x, b2y2, L2, leg_px, cls="outline", fill="#f8fafc")
    s.line(b2x, b2y2 + 3, b2x + L2, b2y2 + 3, cls="thin")
    holes2_bot = [225, 825]
    hy2_b = b2y2 + leg_px - 30 * sc_b
    for pos in holes2_bot:
        hx = b2x + pos * sc_b
        s.circle(hx, hy2_b, 4, cls="outline", fill="#ffffff")
        s.centerline_cross(hx, hy2_b, 7, 10)
    xs2_b = [b2x, b2x + 225 * sc_b, b2x + 825 * sc_b, b2x + L2]
    for i, lb in enumerate(["225", "600", "225"]):
        s.dim_h(xs2_b[i], xs2_b[i + 1], b2y2 + leg_px, lb, side="bottom", offset=16)
    s.dim_v(b2x + L2, b2y2, hy2_b, "35", side="right", offset=14, rotate_text=False)
    s.dim_v(b2x + L2, hy2_b, b2y2 + leg_px, "30", side="right", offset=34, rotate_text=False)
    s.view_title(b2x + L2 / 2, b2y2 + leg_px + 42, "M.S. ANGLE BRACKET FOR FIG. 2")

    # --- DETAILS OF M.S. CLAMP (Top Right, Scale ~ 1:3) ---
    cx_c, cy_c = 815, 200
    sc_c = 1.0  # 1 mm = 1 px (~1:3 relative to 1:10)
    A_px, B_px, D_px = 152, 155, 100
    ear_in, ear_out = 35, 25
    ear_tot = ear_in + ear_out  # 60
    t_c = 6
    gap_c = 20

    # PCC pole hatched trapezoid inside clamp
    s.poly([
        (cx_c - A_px / 2, cy_c - D_px / 2),
        (cx_c + A_px / 2, cy_c - D_px / 2),
        (cx_c + B_px / 2, cy_c + D_px / 2),
        (cx_c - B_px / 2, cy_c + D_px / 2),
    ], cls="outline", fill="url(#hatch-concrete)")

    # Back U-clamp (upper) wrapping pole
    s.poly([
        (cx_c - B_px / 2 - ear_tot, cy_c - gap_c / 2),
        (cx_c - B_px / 2 - ear_tot, cy_c - gap_c / 2 - t_c),
        (cx_c - B_px / 2 - t_c, cy_c - gap_c / 2 - t_c),
        (cx_c - A_px / 2 - t_c, cy_c - D_px / 2 - t_c),
        (cx_c + A_px / 2 + t_c, cy_c - D_px / 2 - t_c),
        (cx_c + B_px / 2 + t_c, cy_c - gap_c / 2 - t_c),
        (cx_c + B_px / 2 + ear_tot, cy_c - gap_c / 2 - t_c),
        (cx_c + B_px / 2 + ear_tot, cy_c - gap_c / 2),
        (cx_c + B_px / 2, cy_c - gap_c / 2),
        (cx_c + A_px / 2, cy_c - D_px / 2),
        (cx_c - A_px / 2, cy_c - D_px / 2),
        (cx_c - B_px / 2, cy_c - gap_c / 2),
    ], cls="outline", fill="#e2e8f0")

    # Front U-clamp (lower) wrapping pole
    s.poly([
        (cx_c - B_px / 2 - ear_tot, cy_c + gap_c / 2),
        (cx_c - B_px / 2 - ear_tot, cy_c + gap_c / 2 + t_c),
        (cx_c - B_px / 2 - t_c, cy_c + gap_c / 2 + t_c),
        (cx_c - B_px / 2 - t_c, cy_c + D_px / 2 + t_c),
        (cx_c + B_px / 2 + t_c, cy_c + D_px / 2 + t_c),
        (cx_c + B_px / 2 + t_c, cy_c + gap_c / 2 + t_c),
        (cx_c + B_px / 2 + ear_tot, cy_c + gap_c / 2 + t_c),
        (cx_c + B_px / 2 + ear_tot, cy_c + gap_c / 2),
        (cx_c + B_px / 2, cy_c + gap_c / 2),
        (cx_c + B_px / 2, cy_c + D_px / 2),
        (cx_c - B_px / 2, cy_c + D_px / 2),
        (cx_c - B_px / 2, cy_c + gap_c / 2),
    ], cls="outline", fill="#e2e8f0")

    # Bolt centerlines & nuts on ears
    for sign in (-1, 1):
        bx_ear = cx_c + sign * (B_px / 2 + ear_in)
        s.line(bx_ear, cy_c - 32, bx_ear, cy_c + 32, cls="center")
        s.rect(bx_ear - 4, cy_c - 22, 8, 44, cls="outline", fill="#cbd5e1")
        s.draw_hex_nut(bx_ear, cy_c - 22, 14, 7)
        s.draw_hex_nut(bx_ear, cy_c + 22, 14, 7)

    s.centerline_cross(cx_c, cy_c, B_px / 2 + ear_tot + 20, D_px / 2 + 25)

    # Clamp dimensions
    s.dim_h(cx_c - A_px / 2, cx_c + A_px / 2, cy_c - D_px / 2 - t_c, "A", side="top", offset=18)
    s.dim_h(cx_c - B_px / 2, cx_c + B_px / 2, cy_c + D_px / 2 + t_c, "B", side="bottom", offset=22)
    s.dim_h(cx_c + B_px / 2, cx_c + B_px / 2 + ear_in, cy_c + D_px / 2 + t_c, "35", side="bottom", offset=22)
    s.dim_h(cx_c + B_px / 2 + ear_in, cx_c + B_px / 2 + ear_tot, cy_c + D_px / 2 + t_c, "25", side="bottom", offset=22)
    s.dim_h(cx_c - B_px / 2 - ear_tot, cx_c - B_px / 2 - ear_in, cy_c + D_px / 2 + t_c, "25", side="bottom", offset=22)
    s.dim_h(cx_c - B_px / 2 - ear_in, cx_c - B_px / 2, cy_c + D_px / 2 + t_c, "35", side="bottom", offset=22)

    lx_c = cx_c - B_px / 2 - ear_tot - 12
    s.dim_v(lx_c, cy_c - D_px / 2, cy_c - gap_c / 2, "40", side="left", offset=12, rotate_text=False)
    s.dim_v(lx_c, cy_c - gap_c / 2, cy_c + gap_c / 2, "20", side="left", offset=12, rotate_text=False)
    s.dim_v(lx_c, cy_c + gap_c / 2, cy_c + D_px / 2, "40", side="left", offset=12, rotate_text=False)
    s.dim_v(lx_c - 26, cy_c - D_px / 2, cy_c + D_px / 2, "100", side="left", offset=14)
    s.dim_v(cx_c + B_px / 2 + ear_tot, cy_c - gap_c / 2, cy_c + gap_c / 2, "20", side="right", offset=12, rotate_text=False)

    s.leader(cx_c + A_px / 2 + 25, cy_c - D_px / 2 - t_c, cx_c + 125, cy_c - 95, "50 x 6 M.S. CLAMP")
    s.leader(cx_c - B_px / 2 - ear_in, cy_c - 22, cx_c - 150, cy_c - 92, ["20 φ HOLES TO SUIT", "18 φ M.S. HEX. STD. BOLT"], align="end")
    s.view_title(cx_c, 330, "DETAILS OF M.S. CLAMP", scale="~ 1:3")

    # --- POSITIONS TABLE ---
    s.draw_table(
        625, 385,
        [105, 90, 90, 90],
        ["DIMENSION", "AT 'X'", "AT 'Y'", "AT 'Z'"],
        [["A", "152", "158", "162"], ["B", "155", "160", "165"]],
        title="POSITIONS (MM)",
        font_size=10.5,
        aligns=["middle"] * 4,
    )

    # --- NOTES ---
    ny_end = s.draw_notes(
        600, 505, 470, "NOTES:", [
            "1. FIG. 1 SHOWS ARRANGEMENT FOR VILLAGE ELECTRIFICATION WORKS WITH PROVISION OF STREET LIGHT PHASE (WHERE NECESSARY).",
            "2. FIG. 2 SHOWS ARRANGEMENT FOR CROSS COUNTRY LINE FOR PUMP SETS ENERGISATION IN GENERAL.",
            "3. THE POSITION OF HOLES ON THE BRACKET SHOWN UNDER FIG. 2 FOR FIXING THE CLAMPS MAY BE CHANGED AS PER REQUIREMENT.",
            "4. FOR EXCEPTIONAL LOCATION FIXING ARRANGEMENT MAY BE CHANGED AT SITE AS PER REQUIREMENT.",
            "5. IN ALL CASES GROUND CLEARANCE MAY BE MAINTAINED AS PER I.E. RULES AFTER ALLOWING MAXIMUM SAG OF THE LOWEST CONDUCTOR."
        ],
        font_size=10.0,
    )

    # --- FLAG BOX ---
    s.draw_flag_box(600, max(ny_end + 15, 795), 470, flags)

    s.draw_title_block(w=440, h=175)
    s.save("SVG/026_RE-LF-50.svg")

    save_json(26, {
        "page": 26,
        "index_sl": "26",
        "drg_no": "RE/LF/50",
        "title": "GENERAL ARRANGEMENT OF M.S. ANGLE IRON BRACKET FOR DRAWING 3 PH. 4 WIRE (PMEN) L.T. O.H. LINE ON 8 M. P.C.C. POLE",
        "index_title": "M.S. Bracket for L.T. Line on P.C.C. Pole",
        "scale": "Fig.1 & 2 ~ 1:10; Clamp Detail ~ 1:3",
        "units": "mm",
        "date": "2.11.89",
        "reproduced_from": "THIS DRAWING SUPERSEDES DRG. NO. RE/LF/50 DT. 13.12.85.",
        "source_jpg": "JPEG/Microsoft Word - drawing_2_001.jpg",
        "svg_file": "SVG/026_RE-LF-50.svg",
        "bom_type": "Derived",
        "bom_items": [
            {"mark_no": "Fig.1-1", "item_name": "M.S. Angle Bracket (Fig. 1 - Village Electrification + Street Light)", "specification": "65 x 65 x 6 mm M.S. Angle, 1200 mm long; 5 holes (50/250/250/250/250/150) & 2 clamp holes (700/400/100)", "material": "Mild Steel", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/50", "bom_source": "Derived from Drawing"},
            {"mark_no": "Fig.2-1", "item_name": "M.S. Angle Bracket (Fig. 2 - Cross-Country Pump Set Line)", "specification": "65 x 65 x 6 mm M.S. Angle, 1050 mm long; 4 holes (75/300/300/300/75) & 2 clamp holes (225/600/225)", "material": "Mild Steel", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/50", "bom_source": "Derived from Drawing"},
            {"mark_no": "X/Y/Z", "item_name": "M.S. Pole Clamp (2-Piece Flat Strap)", "specification": "50 x 6 mm M.S. flat, 20 mm dia holes; Pos X (A=152, B=155), Pos Y (A=158, B=160), Pos Z (A=162, B=165)", "material": "Mild Steel", "qty": "2", "unit": "Sets/Pole", "ref_drg": "RE/LF/50", "bom_source": "Derived from Drawing"},
            {"mark_no": "D-Clamp", "item_name": "D-Iron Clamps (for L.T. Shackle Insulators)", "specification": "Standard L.T. D-iron clamp mounted at 250 mm c/c (Fig.1: 5 Nos.) or 300 mm c/c (Fig.2: 4 Nos.)", "material": "Galvanised Mild Steel", "qty": "5 (Fig.1) / 4 (Fig.2)", "unit": "Nos.", "ref_drg": "RE/LF/50", "bom_source": "Derived from Drawing"},
            {"mark_no": "Fasteners", "item_name": "M.S. Hex. Standard Bolt & Nut", "specification": "18 mm dia M.S. hex bolt & nut for 20 mm dia clamp holes", "material": "Mild Steel", "qty": "4", "unit": "Nos./Pole", "ref_drg": "RE/LF/50", "bom_source": "Derived from Drawing"}
        ],
        "inconsistencies": flags,
        "notes": ["Supersedes Drg. No. RE/LF/50 dt. 13.12.85."]
    })


# ==============================================================================
# PAGE 27 : RE/LF/51 - M.S. Cross-Arm for 11 kV Line on P.C.C. Pole (Landscape)
# ==============================================================================
def gen_page_027() -> None:
    flags = [
        {
            "id": "INC-027-1",
            "category": "Explicit BOM Formatting",
            "severity": "Low",
            "summary": "Row 5 of REFERENCE BOM ('HEXAGONAL NUTS & BOLTS WITH STANDARD WASHERS 20 MM DIA x 75 LG., 4 NOS') omits Marking No. and Approx. Weight; header prints 'QNTY' instead of 'QTY.'.",
            "printed": "MARKING NO: [blank] | QNTY: 4 NOS | APP. WT.: [blank]",
            "corrected": "Assigned Marking No. '5' in BOM table and noted weight unstated.",
            "action_in_svg": "Numbered Item 5 cleanly in REFERENCE BOM table."
        },
        {
            "id": "INC-027-2",
            "category": "Title & Dimension Notation",
            "severity": "Low",
            "summary": "Title block has overwritten characters in '8M P.C.C. POLE'. Clamps (3) and (4) dimension inner U-depth as '80' mm and overall depth as '100' mm with 65x6 mm flat (80 + 6 = 86 mm, leaving 14 mm ear/gap allowance). Bolt centers match channels exactly: Top 35+155+35 = 225 mm; Bottom 35+160+35 = 230 mm.",
            "printed": "8(M) P.C.C. POLE; Clamp depth 80 inner / 100 overall",
            "corrected": "Standardized '8 M P.C.C. POLE' and modeled 80 mm pole pocket + 20 mm ear/gap projection.",
            "action_in_svg": "Drawn with exact verified bolt center alignment (225 mm & 230 mm)."
        }
    ]

    s = CadSheet(
        page_no=27,
        drg_no="RE/LF/51",
        title="FIXING ARRANGEMENT OF M.S. CROSS ARM ON 8 M P.C.C. POLE FOR 11 KV LINE AT TANGENT LOCATION.",
        scale="N.T.S.",
        date="20.7.88",
        units="ALL DIMENSIONS ARE IN MM.",
        orientation="landscape",
        dept="R.E. (H.Q.)",
        checked_by="D.E. (TECH) / S.E.-RE (PLN)",
        approved_by="C.E. (R.E.)",
    )

    # --- LEFT: ELEVATION ON 8M x 200 KG P.C.C. POLE ---
    px = 205
    sc_e = 0.25  # 1350 mm -> 337.5 px
    y_ptop = 115
    y_pbot = 855
    s.poly([
        (px - 22, y_ptop), (px + 22, y_ptop),
        (px + 34, y_pbot), (px - 34, y_pbot),
    ], cls="outline", fill="#f8fafc")
    s.draw_break_line(px - 38, px + 38, y_pbot)
    s.line(px, y_ptop - 25, px, y_pbot + 10, cls="center")

    # Top Channel (1): 350 mm long x 100 mm high, just below pole top
    tc_w = 350 * sc_e  # 87.5 px
    tc_h = 100 * sc_e  # 25 px
    y_tc = y_ptop + 8
    s.rect(px - tc_w / 2, y_tc, tc_w, tc_h, cls="outline", fill="#e2e8f0")
    s.callout_circle(px - tc_w / 2 - 22, y_tc - 10, "1", r=10)
    # Top Pin Insulator
    s.draw_pin_insulator(px, y_ptop - 36, w=26, h=38, sheds=2)

    # Bottom Channel (2): 1350 mm long x 75 mm high
    bc_w = 1350 * sc_e  # 337.5 px
    bc_h = 75 * sc_e    # 18.75 px
    y_bc = y_tc + 375 * sc_e * 0.65  # scaled clearly (~88 px below top channel)
    # Use clean visual placement matching 375 mm vertical spacing label
    y_bc = y_tc + 78
    s.rect(px - bc_w / 2, y_bc, bc_w, bc_h, cls="outline", fill="#e2e8f0")
    s.callout_circle(px - 64, y_bc + bc_h + 24, "2", r=10)
    for sign in (-1, 1):
        ix = px + sign * (600 * sc_e)
        s.draw_pin_insulator(ix, y_bc - 36, w=26, h=36, sheds=2)
        s.circle(ix, y_bc + bc_h / 2, 3, cls="outline", fill="#ffffff")

    # Clamp bolts on elevation
    for bx_off in (-28, 28):
        s.circle(px + bx_off, y_tc + tc_h / 2, 3, cls="outline", fill="#ffffff")
        s.circle(px + bx_off, y_bc + bc_h / 2, 3, cls="outline", fill="#ffffff")

    # Elevation dimensions
    s.dim_v(px - tc_w / 2, y_tc, y_tc + tc_h, "100", side="left", offset=22, rotate_text=False)
    s.dim_v(px - tc_w / 2, y_ptop - 36, y_tc + tc_h, "200", side="left", offset=48, ext_x1=px)
    s.dim_v(px + tc_w / 2, y_tc, y_tc + tc_h, "100", side="right", offset=22, rotate_text=False)
    s.dim_v(px + tc_w / 2, y_tc, y_bc + bc_h / 2, "375", side="right", offset=72, ext_x2=px + 50)
    s.dim_v(px - bc_w / 2, y_bc, y_bc + bc_h, "75", side="left", offset=14, rotate_text=False)

    s.leader(px - 26, y_bc - 4, px - 95, y_bc - 28, "75 x 40 CHANNEL", align="end")
    s.leader(px + 28, y_tc + tc_h / 2, px + 75, y_tc - 18, "22 φ HOLE")
    s.leader(px + 28, y_bc + bc_h / 2, px + 75, y_bc - 18, "22 φ HOLE")
    s.leader(px - 28, 520, px - 85, 520, ["8 M LONG x 200 KG", "P.C.C. POLE"], align="end")
    s.view_title(px, 888, "ELEVATION")

    # --- CENTER TOP: TOP CHANNEL (1) (100x50, 350 mm LG.) ---
    sc_d = 0.40  # 1350 mm -> 540 px; 350 mm -> 140 px
    cx1 = 655
    tc_l = 350 * sc_d  # 140 px
    tc_fl = 50 * sc_d * 1.4  # 28 px visual crispness
    tc_d = 100 * sc_d  # 40 px

    # Top view
    ty1 = 105
    s.rect(cx1 - tc_l / 2, ty1, tc_l, tc_fl, cls="outline", fill="#f8fafc")
    s.line(cx1 - tc_l / 2, ty1 + 5, cx1 + tc_l / 2, ty1 + 5, cls="hidden")
    s.circle(cx1, ty1 + tc_fl * 0.6, 4.5, cls="outline", fill="#ffffff")
    s.centerline_cross(cx1, ty1 + tc_fl * 0.6, 10, 16)
    s.dim_h(cx1 - tc_l / 2, cx1 + tc_l / 2, ty1, "350", side="top", offset=16)
    s.dim_v(cx1 - tc_l / 2, ty1, ty1 + tc_fl * 0.6, "30", side="left", offset=14, rotate_text=False)
    s.dim_v(cx1 - tc_l / 2, ty1 + tc_fl * 0.6, ty1 + tc_fl, "20", side="left", offset=14, rotate_text=False)
    s.dim_v(cx1 + tc_l / 2, ty1, ty1 + tc_fl, "50", side="right", offset=16, rotate_text=False)
    s.leader(cx1, ty1 + tc_fl * 0.6, cx1 - 85, ty1 + 52, "22 φ HOLE", align="end")
    s.view_title(cx1, ty1 + tc_fl + 34, "TOP VIEW")

    # Front view of Top Channel (1)
    fy1 = 235
    s.rect(cx1 - tc_l / 2, fy1, tc_l, tc_d, cls="outline", fill="#e2e8f0")
    s.line(cx1 - tc_l / 2, fy1 + 5, cx1 + tc_l / 2, fy1 + 5, cls="thin")
    s.line(cx1 - tc_l / 2, fy1 + tc_d - 5, cx1 + tc_l / 2, fy1 + tc_d - 5, cls="thin")
    for sign in (-1, 1):
        hx = cx1 + sign * (112.5 * sc_d)
        s.circle(hx, fy1 + tc_d / 2, 4.5, cls="outline", fill="#ffffff")
        s.centerline_cross(hx, fy1 + tc_d / 2, 9, tc_d / 2 + 10)
    s.dim_h(cx1 - tc_l / 2, cx1 - 112.5 * sc_d, fy1 + tc_d, "62.5", side="bottom", offset=18)
    s.dim_h(cx1 - 112.5 * sc_d, cx1 + 112.5 * sc_d, fy1 + tc_d, "225", side="bottom", offset=18)
    s.dim_h(cx1 + 112.5 * sc_d, cx1 + tc_l / 2, fy1 + tc_d, "62.5", side="bottom", offset=18)
    s.dim_v(cx1 + tc_l / 2, fy1, fy1 + tc_d, "100", side="right", offset=18, rotate_text=False)
    s.callout_circle(cx1 + tc_l / 2 + 78, fy1 - 22, "1", r=10)
    s.text(cx1 + tc_l / 2 + 94, fy1 - 18, "TOP CHANNEL", size=11, weight="700", underline=True)
    s.view_title(cx1, fy1 + tc_d + 46, "FRONT VIEW")

    # --- CENTER BOTTOM: BOTTOM CHANNEL (2) (75x40, 1350 mm LG.) ---
    cx2 = 720
    bc_l = 1350 * sc_d  # 540 px
    bc_fl = 40 * sc_d * 1.4  # 22.4 px
    bc_d = 75 * sc_d * 1.2   # 36 px

    ty2 = 430
    s.rect(cx2 - bc_l / 2, ty2, bc_l, bc_fl, cls="outline", fill="#f8fafc")
    s.line(cx2 - bc_l / 2, ty2 + 4, cx2 + bc_l / 2, ty2 + 4, cls="hidden")
    # Two insulator holes 75 mm from each end
    for sign in (-1, 1):
        hx = cx2 + sign * (600 * sc_d)
        s.circle(hx, ty2 + bc_fl * 0.55, 4.2, cls="outline", fill="#ffffff")
        s.centerline_cross(hx, ty2 + bc_fl * 0.55, 9, 14)
    # Clamp bolt centerlines at +-115 mm (230 c/c)
    for sign in (-1, 1):
        hx = cx2 + sign * (115 * sc_d)
        s.line(hx, ty2 - 6, hx, ty2 + bc_fl + 6, cls="center")

    s.dim_h(cx2 - bc_l / 2, cx2 + bc_l / 2, ty2, "1350", side="top", offset=18)
    s.dim_h(cx2 - bc_l / 2, cx2 - 600 * sc_d, ty2 + bc_fl, "75", side="bottom", offset=14)
    s.dim_h(cx2 + 600 * sc_d, cx2 + bc_l / 2, ty2 + bc_fl, "75", side="bottom", offset=14)
    s.dim_v(cx2 + bc_l / 2, ty2, ty2 + bc_fl * 0.55, "24", side="right", offset=14, rotate_text=False)
    s.dim_v(cx2 + bc_l / 2, ty2 + bc_fl * 0.55, ty2 + bc_fl, "16", side="right", offset=14, rotate_text=False)
    s.dim_v(cx2 + bc_l / 2, ty2, ty2 + bc_fl, "40", side="right", offset=40, rotate_text=False)
    s.leader(cx2 - 600 * sc_d, ty2 + bc_fl * 0.55, cx2 - 600 * sc_d + 30, ty2 + bc_fl + 34, "22 φ HOLE")
    s.leader(cx2 + 600 * sc_d, ty2 + bc_fl * 0.55, cx2 + 600 * sc_d - 30, ty2 + bc_fl + 34, "22 φ HOLE", align="end")
    s.view_title(cx2, ty2 + bc_fl + 60, "TOP VIEW")

    # Front view of Bottom Channel (2)
    fy2 = 605
    s.rect(cx2 - bc_l / 2, fy2, bc_l, bc_d, cls="outline", fill="#e2e8f0")
    s.line(cx2 - bc_l / 2, fy2 + 4.5, cx2 + bc_l / 2, fy2 + 4.5, cls="thin")
    s.line(cx2 - bc_l / 2, fy2 + bc_d - 4.5, cx2 + bc_l / 2, fy2 + bc_d - 4.5, cls="thin")
    for sign in (-1, 1):
        # Clamp holes at 230 c/c
        hx = cx2 + sign * (115 * sc_d)
        s.circle(hx, fy2 + bc_d / 2, 4.2, cls="outline", fill="#ffffff")
        s.centerline_cross(hx, fy2 + bc_d / 2, 9, bc_d / 2 + 10)
        # End insulator hidden lines
        ix = cx2 + sign * (600 * sc_d)
        s.line(ix, fy2 - 6, ix, fy2 + bc_d + 6, cls="center")

    xs_bc = [
        cx2 - bc_l / 2,
        cx2 - 600 * sc_d,
        cx2 - 115 * sc_d,
        cx2 + 115 * sc_d,
        cx2 + 600 * sc_d,
        cx2 + bc_l / 2,
    ]
    for i, lb in enumerate(["75", "485", "230", "485", "75"]):
        s.dim_h(xs_bc[i], xs_bc[i + 1], fy2 + bc_d, lb, side="bottom", offset=18)
    s.dim_v(cx2 - bc_l / 2, fy2, fy2 + bc_d / 2, "37.5", side="left", offset=14, rotate_text=False)
    s.dim_v(cx2 - bc_l / 2, fy2 + bc_d / 2, fy2 + bc_d, "37.5", side="left", offset=14, rotate_text=False)
    s.dim_v(cx2 + bc_l / 2, fy2, fy2 + bc_d, "75", side="right", offset=16, rotate_text=False)
    s.callout_circle(cx2 - bc_l / 2 - 22, fy2 - 35, "2", r=10)
    s.text(cx2 - bc_l / 2 - 4, fy2 - 48, "BOTTOM CHANNEL", size=11, weight="700", underline=True, rotate=-90)
    s.leader(cx2 + 115 * sc_d, fy2 + bc_d / 2, cx2 + 160, fy2 - 26, "22 φ HOLE")
    s.view_title(cx2, fy2 + bc_d + 48, "FRONT VIEW")

    # --- RIGHT TOP: TOP CHANNEL CLAMP (3) & BOTTOM CHANNEL CLAMP (4) ---
    def draw_channel_clamp(cx_cl: float, cy_cl: float, inner_w: float, mark_no: str, title: str) -> None:
        sc_cl = 0.88
        iw = inner_w * sc_cl
        id_ = 80 * sc_cl
        od_ = 100 * sc_cl
        ear = 70 * sc_cl  # 35 + 35
        t_cl = 5.5
        # Hatched pole block inside
        s.rect(cx_cl - iw / 2, cy_cl, iw, id_, cls="outline", fill="url(#hatch-concrete)")
        # U-strap clamp with ears at bottom
        s.poly([
            (cx_cl - iw / 2 - ear, cy_cl + od_),
            (cx_cl - iw / 2 - ear, cy_cl + od_ - t_cl),
            (cx_cl - iw / 2 - t_cl, cy_cl + od_ - t_cl),
            (cx_cl - iw / 2 - t_cl, cy_cl - t_cl),
            (cx_cl + iw / 2 + t_cl, cy_cl - t_cl),
            (cx_cl + iw / 2 + t_cl, cy_cl + od_ - t_cl),
            (cx_cl + iw / 2 + ear, cy_cl + od_ - t_cl),
            (cx_cl + iw / 2 + ear, cy_cl + od_),
            (cx_cl + iw / 2, cy_cl + od_),
            (cx_cl + iw / 2, cy_cl),
            (cx_cl - iw / 2, cy_cl),
            (cx_cl - iw / 2, cy_cl + od_),
        ], cls="outline", fill="#e2e8f0")
        # 22 dia holes centered at 35 mm from inner bend
        for sign in (-1, 1):
            hx = cx_cl + sign * (iw / 2 + 35 * sc_cl)
            s.line(hx, cy_cl + od_ - 16, hx, cy_cl + od_ + 10, cls="center")
            s.dim_h(cx_cl + sign * (iw / 2), hx, cy_cl + od_, "35", side="bottom", offset=16)
            s.dim_h(hx, cx_cl + sign * (iw / 2 + ear), cy_cl + od_, "35", side="bottom", offset=16)

        s.dim_h(cx_cl - iw / 2, cx_cl + iw / 2, cy_cl - t_cl, str(int(inner_w)), side="top", offset=16)
        s.dim_v(cx_cl - iw / 2, cy_cl, cy_cl + id_, "80", side="left", offset=16, rotate_text=False)
        s.dim_v(cx_cl + iw / 2 + ear, cy_cl - t_cl, cy_cl + od_, "100", side="right", offset=18, rotate_text=False)
        s.leader(cx_cl - iw / 2 - 35 * sc_cl, cy_cl + od_ - t_cl, cx_cl - iw / 2 - ear - 14, cy_cl + 34, "22 φ HOLE", align="end")
        s.leader(cx_cl + iw / 2 + 35 * sc_cl, cy_cl + od_ - t_cl, cx_cl + iw / 2 + ear + 14, cy_cl + 34, "22 φ HOLE")
        s.view_title(cx_cl, cy_cl + od_ + 44, title)
        s.callout_circle(cx_cl + 118, cy_cl + od_ + 40, mark_no, r=10)

    draw_channel_clamp(1290, 95, 155, "3", "TOP CHANNEL CLAMP")
    draw_channel_clamp(1290, 300, 160, "4", "BOTTOM CHANNEL CLAMP")

    # --- REFERENCE (EXPLICIT BOM) ---
    s.draw_table(
        1065, 495,
        [62, 268, 65, 70],
        ["MARK NO.", "ITEM AND SPECIFICATION", "QTY.", "APP. WT."],
        [
            ["1", "TOP CHANNEL 100 x 50, 350 MM LG.", "1 NO.", "3.5 KG"],
            ["2", "BOTTOM CHANNEL 75 x 40 MM, 1350 MM LG.", "1 NO.", "9.5 KG"],
            ["3", "M.S. CLAMP 65 x 6 MM (TOP)", "1 NO.", "1.5 KG"],
            ["4", "M.S. CLAMP 65 x 6 MM (BOTTOM)", "1 NO.", "1.5 KG"],
            ["5 *", "HEXAGONAL NUTS & BOLTS WITH STD. WASHERS 20 MM φ x 75 LG.", "4 NOS.", "-"],
        ],
        title="REFERENCE (BILL OF MATERIALS)",
        font_size=9.8,
        aligns=["middle", "start", "middle", "middle"],
    )

    # --- NOTES & FLAG BOX (Bottom Left / Center) ---
    s.draw_notes(410, 770, 620, "NOTES:", [
        "1. BOLT CENTER CHECK: TOP CLAMP = 35 + 155 + 35 = 225 MM (MATCHES TOP CHANNEL); BOTTOM CLAMP = 35 + 160 + 35 = 230 MM (MATCHES BOTTOM CHANNEL).",
        "2. ALL M.S. CHANNELS, CLAMPS & FASTENERS TO BE HOT-DIP GALVANISED (* MARK NO. 5 ASSIGNED TO UNNUMBERED FASTENER ROW)."
    ], font_size=10.0)

    s.draw_flag_box(55, 915, 1020, flags)
    s.draw_title_block(w=440, h=175)
    s.save("SVG/027_RE-LF-51.svg")

    save_json(27, {
        "page": 27,
        "index_sl": "27",
        "drg_no": "RE/LF/51",
        "title": "FIXING ARRANGEMENT OF M.S. CROSS ARM ON 8 M P.C.C. POLE FOR 11 KV LINE AT TANGENT LOCATION.",
        "index_title": "M.S. Cross-Arm for 11 Kv. Line on P.C.C. Pole",
        "scale": "N.T.S.",
        "units": "mm",
        "date": "20.7.88",
        "reproduced_from": "",
        "source_jpg": "JPEG/Microsoft Word - drawing._035.jpg",
        "svg_file": "SVG/027_RE-LF-51.svg",
        "bom_type": "Explicit",
        "bom_items": [
            {"mark_no": "1", "item_name": "Top Channel", "specification": "ISMC 100 x 50 mm, 350 mm long; 2x 22 mm web holes at 225 c/c, 1x 22 mm flange hole", "material": "Mild Steel", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/51", "bom_source": "Printed BOM (REFERENCE)"},
            {"mark_no": "2", "item_name": "Bottom Channel", "specification": "ISMC 75 x 40 mm, 1350 mm long; 2x 22 mm web holes at 230 c/c, 2x 22 mm flange holes at 1200 c/c", "material": "Mild Steel", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/51", "bom_source": "Printed BOM (REFERENCE)"},
            {"mark_no": "3", "item_name": "M.S. Clamp (Top)", "specification": "65 x 6 mm M.S. flat, 155 mm inner width, 80/100 mm depth, 2x 22 mm holes at 225 c/c", "material": "Mild Steel", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/51", "bom_source": "Printed BOM (REFERENCE)"},
            {"mark_no": "4", "item_name": "M.S. Clamp (Bottom)", "specification": "65 x 6 mm M.S. flat, 160 mm inner width, 80/100 mm depth, 2x 22 mm holes at 230 c/c", "material": "Mild Steel", "qty": "1", "unit": "No.", "ref_drg": "RE/LF/51", "bom_source": "Printed BOM (REFERENCE)"},
            {"mark_no": "5", "item_name": "Hexagonal Nuts & Bolts with Standard Washers", "specification": "20 mm dia x 75 mm long", "material": "Mild Steel", "qty": "4", "unit": "Nos.", "ref_drg": "RE/LF/51", "bom_source": "Printed BOM (REFERENCE - unnumbered row)"}
        ],
        "inconsistencies": flags,
        "notes": ["Explicit REFERENCE BOM includes weights: Item 1 = 3.5 kg, Item 2 = 9.5 kg, Item 3 = 1.5 kg, Item 4 = 1.5 kg."]
    })


# ==============================================================================
# PAGE 28 : RE/HT/22 - Rail Pole D.P. Support at Intermediate Location (Portrait)
# ==============================================================================
def gen_page_028() -> None:
    flags = [
        {
            "id": "INC-028-1",
            "category": "Dimension Contradiction",
            "severity": "High",
            "summary": "TIE PIECE detail prints width = '100' mm on the right side while the callout directly below states '75 x 8 mm THICK'. Cross-check with RE/HT/31 Fig. 2 confirms 75 x 8 mm M.S. flat.",
            "printed": "Width dim: 100 vs Callout: 75 x 8 mm THICK",
            "corrected": "75 mm width x 8 mm thick M.S. flat (250 mm long).",
            "action_in_svg": "Corrected Tie Piece width dimension to 75 mm in SVG and flagged."
        },
        {
            "id": "INC-028-2",
            "category": "Cross-Reference Error",
            "severity": "Medium",
            "summary": "Earthing pipe callout references 'DRG. NO. RE/LF/9', which does not exist in the handbook index; G.I. Earthing Pipe is DRG. NO. RE/LF/31 (Page 14).",
            "printed": "REF. DRG. NO. RE/LF/9",
            "corrected": "DRG. NO. RE/LF/31 (G.I. Earthing Pipe)",
            "action_in_svg": "Annotated corrected reference RE/LF/31 alongside original note."
        },
        {
            "id": "INC-028-3",
            "category": "Missing Units & Sign-off / Text Typos",
            "severity": "Medium",
            "summary": "General units note ('ALL DIMENSIONS ARE IN MM.') is omitted and DRN/CKD/DE fields are blank. Note 8 prints 'GRADE = 2. 15:2141' (garbled 'IS:2141') and lists 3 resultant stays while plan/elevation show 1 resultant stay point.",
            "printed": "Units omitted; 2. 15:2141; 3 NOS resultant stay",
            "corrected": "Added ALL DIMENSIONS ARE IN MM.; standardized IS:2141 citation.",
            "action_in_svg": "Added metric units line and cleaned note typography."
        }
    ]

    s = CadSheet(
        page_no=28,
        drg_no="RE/HT/22",
        title="D.P. STRUCTURE FOR 33 KV. LINE WITH 90 Lb. F.B. RAIL POLE",
        scale="N.T.S.",
        date="6.11.90",
        units="ALL DIMENSIONS ARE IN MM.",
        orientation="portrait",
        dept="R.E. (H.Q.)",
        reproduced_from="REPRODUCED FROM DRG. NO. RE/HT/22 DT. 4.10.72 & 14.5.87 WITH REVISIONS."
    )

    # --- TOP LEFT: CLAMP B, CLAMP A, TIE PIECE ---
    cx_d = 290
    # Clamp B (wraps 90R rail foot = 137 mm inside)
    cy_b = 145
    draw_rail_profile(s, cx_d, cy_b, 105, 100, 50, cls="hidden")
    s.poly([
        (cx_d - 92, cy_b + 8), (cx_d - 92, cy_b + 16), (cx_d - 56, cy_b + 16),
        (cx_d - 56, cy_b + 58), (cx_d + 56, cy_b + 58), (cx_d + 56, cy_b + 16),
        (cx_d + 92, cy_b + 16), (cx_d + 92, cy_b + 8), (cx_d + 50, cy_b + 8),
        (cx_d + 50, cy_b + 50), (cx_d - 50, cy_b + 50), (cx_d - 50, cy_b + 8),
    ], cls="outline", fill="#e2e8f0")
    s.poly([
        (cx_d - 92, cy_b - 8), (cx_d - 92, cy_b - 16), (cx_d - 56, cy_b - 16),
        (cx_d - 28, cy_b - 56), (cx_d + 28, cy_b - 56), (cx_d + 56, cy_b - 16),
        (cx_d + 92, cy_b - 16), (cx_d + 92, cy_b - 8), (cx_d + 50, cy_b - 8),
        (cx_d + 22, cy_b - 48), (cx_d - 22, cy_b - 48), (cx_d - 50, cy_b - 8),
    ], cls="outline", fill="#e2e8f0")
    for sign in (-1, 1):
        bx = cx_d + sign * 74
        s.rect(bx - 3, cy_b - 24, 6, 48, cls="outline", fill="#cbd5e1")
        s.draw_hex_nut(bx, cy_b - 20, 14, 7)
        s.draw_hex_nut(bx, cy_b + 20, 14, 7)
    s.dim_h(cx_d - 50, cx_d + 50, cy_b + 58, "137", side="bottom", offset=16)
    s.dim_v(cx_d - 92, cy_b - 16, cy_b - 8, "8", side="left", offset=14, rotate_text=False)
    s.dim_v(cx_d - 92, cy_b - 8, cy_b + 8, "24", side="left", offset=14, rotate_text=False)
    s.dim_v(cx_d - 92, cy_b + 8, cy_b + 16, "8", side="left", offset=14, rotate_text=False)
    s.callout_circle(cx_d + 130, cy_b + 46, "B", r=11)
    s.line(cx_d + 56, cy_b + 46, cx_d + 118, cy_b + 46, cls="dim-line")

    # Clamp A (wraps 90R rail sideways = 146 mm inside)
    cy_a = 315
    draw_rail_profile(s, cx_d, cy_a, 108, 100, 50, rotate=90, cls="hidden")
    s.poly([
        (cx_d - 94, cy_a - 8), (cx_d - 94, cy_a - 16), (cx_d - 58, cy_a - 16),
        (cx_d - 58, cy_a - 54), (cx_d + 54, cy_a - 32), (cx_d + 54, cy_a - 16),
        (cx_d + 94, cy_a - 16), (cx_d + 94, cy_a - 8), (cx_d + 48, cy_a - 8),
        (cx_d + 48, cy_a - 24), (cx_d - 50, cy_a - 46), (cx_d - 50, cy_a - 8),
    ], cls="outline", fill="#e2e8f0")
    s.poly([
        (cx_d - 94, cy_a + 8), (cx_d - 94, cy_a + 16), (cx_d - 58, cy_a + 16),
        (cx_d - 58, cy_a + 54), (cx_d + 54, cy_a + 32), (cx_d + 54, cy_a + 16),
        (cx_d + 94, cy_a + 16), (cx_d + 94, cy_a + 8), (cx_d + 48, cy_a + 8),
        (cx_d + 48, cy_a + 24), (cx_d - 50, cy_a + 46), (cx_d - 50, cy_a + 8),
    ], cls="outline", fill="#e2e8f0")
    for sign in (-1, 1):
        bx = cx_d + sign * 76
        s.rect(bx - 3, cy_a - 24, 6, 48, cls="outline", fill="#cbd5e1")
        s.draw_hex_nut(bx, cy_a - 20, 14, 7)
        s.draw_hex_nut(bx, cy_a + 20, 14, 7)
    s.dim_h(cx_d - 94, cx_d - 76, cy_a + 54, "25", side="bottom", offset=16)
    s.dim_h(cx_d - 76, cx_d - 50, cy_a + 54, "35", side="bottom", offset=16)
    s.dim_h(cx_d - 50, cx_d + 48, cy_a + 54, "146", side="bottom", offset=16)
    s.dim_h(cx_d + 48, cx_d + 94, cy_a - 32, "60", side="top", offset=18)
    s.dim_v(cx_d - 94, cy_a - 16, cy_a - 8, "8", side="left", offset=14, rotate_text=False)
    s.dim_v(cx_d - 94, cy_a - 8, cy_a + 8, "24", side="left", offset=14, rotate_text=False)
    s.dim_v(cx_d - 94, cy_a + 8, cy_a + 16, "8", side="left", offset=14, rotate_text=False)
    s.callout_circle(cx_d + 72, cy_a - 64, "A", r=11)

    # TIE PIECE (corrected width = 75 mm)
    ty_tp = 490
    tp_l, tp_w = 185, 55
    s.rect(cx_d - tp_l / 2, ty_tp - tp_w / 2, tp_l, tp_w, cls="outline", fill="#f8fafc")
    s.centerline_cross(cx_d, ty_tp, tp_l / 2 + 12, tp_w / 2 + 12)
    s.circle(cx_d, ty_tp, 7, cls="outline", fill="#ffffff")
    for sign in (-1, 1):
        sx = cx_d + sign * (tp_l / 2 - 22)
        s.rect(sx - 9, ty_tp - 5, 18, 10, cls="outline", fill="#ffffff", rx=5)
        s.line(sx, ty_tp - tp_w / 2 - 8, sx, ty_tp + tp_w / 2 + 8, cls="center")
    s.dim_h(cx_d - tp_l / 2, cx_d + tp_l / 2, ty_tp - tp_w / 2, "250", side="top", offset=26)
    s.dim_h(cx_d, cx_d + tp_l / 2, ty_tp - tp_w / 2, "125", side="top", offset=10)
    s.dim_h(cx_d + tp_l / 2 - 22, cx_d + tp_l / 2, ty_tp + tp_w / 2, "30", side="bottom", offset=14)
    s.dim_v(cx_d + tp_l / 2, ty_tp - tp_w / 2, ty_tp + tp_w / 2, "75 *", side="right", offset=18, flag=True, rotate_text=False)
    s.leader(cx_d, ty_tp - 7, cx_d + 25, ty_tp - 60, "26 mm DIA. HOLE")
    s.leader(cx_d - tp_l / 2 + 22, ty_tp + 5, cx_d - 35, ty_tp + 48, "18 x 23 SLOT", align="end")
    s.text(cx_d, ty_tp + 56, "75 x 8 mm THICK", size=10.5, anchor="middle", weight="600")
    s.view_title(cx_d, ty_tp + 78, "TIE PIECE")

    # --- RIGHT: D.P. STRUCTURE ELEVATION ---
    sc_dp = 0.082  # 1830 -> 150 px; 2650 -> 217 px; 1800 -> 148 px
    dp_cx = 825
    p_l = dp_cx - 915 * sc_dp  # 750
    p_r = dp_cx + 915 * sc_dp  # 900
    y_top = 128
    y_arm = y_top + 115 * sc_dp + 12  # ~150
    y_br1 = y_arm + 2650 * sc_dp      # 367
    y_br2 = y_br1 + 2650 * sc_dp      # 584
    y_gl = y_br2 + 2650 * sc_dp       # 801
    y_fnd = y_gl + 1800 * sc_dp       # 949

    # Foundations (600 x 1800)
    fw = 600 * sc_dp  # 49.2 px
    for px_p in (p_l, p_r):
        s.rect(px_p - fw / 2, y_gl, fw, y_fnd - y_gl, cls="outline", fill="url(#hatch-concrete)")
        s.rect(px_p - 6, y_arm - 10, 12, y_fnd - y_arm, cls="outline", fill="#e2e8f0")
        s.line(px_p, y_top - 10, px_p, y_fnd + 12, cls="center")

    # Ground line
    s.draw_ground_line(340, 1055, y_gl, label=False)
    s.text(595, y_gl - 6, "G", size=10.5, weight="700")
    s.text(975, y_gl - 6, "L", size=10.5, weight="700")

    # Top Cross Arm ([100 x 50, 75+915+1830+915+75 = 3810 mm)
    arm_l = 3810 * sc_dp  # 312.4 px
    arm_h = 12
    s.rect(dp_cx - arm_l / 2, y_arm, arm_l, arm_h, cls="outline", fill="#cbd5e1")
    for ix in (dp_cx - 1830 * sc_dp, dp_cx, dp_cx + 1830 * sc_dp):
        s.circle(ix, y_arm + arm_h / 2, 16, cls="outline", fill="none")
        s.draw_pin_insulator(ix, y_arm - 24, w=20, h=24, sheds=2)

    # X-Bracing (65 x 65 x 6) & Anti-climbing barbed wire
    s.rect(p_l - 10, y_br1 - 4, p_r - p_l + 20, 8, cls="outline", fill="#e2e8f0")
    s.rect(p_l - 10, y_br2 - 4, p_r - p_l + 20, 8, cls="outline", fill="#e2e8f0")
    s.line(p_l, y_br1, p_r, y_br2, cls="outline-bold")
    s.line(p_r, y_br1, p_l, y_br2, cls="outline-bold")
    # Barbed wire spirals on poles between y_br1 & y_br2
    for px_p in (p_l, p_r):
        for sy in range(int(y_br1) + 8, int(y_br2) - 8, 12):
            s.circle(px_p, sy, 8, cls="thin")
    # Danger Plate below br2
    s.rect(dp_cx - 14, y_br2 + 6, 28, 18, cls="outline", fill="#fef3c7")

    # Cross-arm horizontal dims
    xs_top = [
        dp_cx - arm_l / 2,
        dp_cx - 1830 * sc_dp,
        p_l,
        p_r,
        dp_cx + 1830 * sc_dp,
        dp_cx + arm_l / 2,
    ]
    for i, lb in enumerate(["75", "915", "1830", "915", "75"]):
        s.dim_h(xs_top[i], xs_top[i + 1], y_arm - 26, lb, side="top", offset=16)

    # Right vertical dims on D.P.
    rx_dp = dp_cx + arm_l / 2 + 12
    s.dim_v(rx_dp, y_arm - 24, y_arm, "115", side="right", offset=12, rotate_text=False)
    s.dim_v(rx_dp, y_arm, y_arm + arm_h, "100", side="right", offset=12, rotate_text=False)
    s.dim_v(rx_dp, y_arm + arm_h, y_br1, "2650", side="right", offset=12)
    s.dim_v(rx_dp, y_br1, y_br2, "2650", side="right", offset=12)
    s.dim_v(rx_dp, y_br2, y_gl, "2650", side="right", offset=12)
    s.dim_v(rx_dp, y_gl, y_fnd, "1800", side="right", offset=12)

    s.dim_h(p_l - fw / 2, p_l + fw / 2, y_fnd, "600", side="bottom", offset=16)
    s.dim_h(p_r - fw / 2, p_r + fw / 2, y_fnd, "600", side="bottom", offset=16)
    s.dim_h(p_l, p_r, y_fnd, "1830", side="bottom", offset=38)

    # Stay Set on left of foundation
    sx_top, sy_top = 448, y_gl - 110
    rad_st = math.radians(60)
    dx_st = math.cos(rad_st)
    dy_st = math.sin(rad_st)
    # Stay rod from bow to anchor plate
    s.line(sx_top, sy_top, sx_top - 220 * dx_st, sy_top + 220 * dy_st, cls="outline-bold")
    s.path(f"M {sx_top - 12},{sy_top + 20} L {sx_top + 6},{sy_top - 22} A 10,10 0 0 1 {sx_top + 22},{sy_top - 12} L {sx_top + 4},{sy_top + 28} Z", cls="outline", fill="#e2e8f0")
    ax_p, ay_p = sx_top - 220 * dx_st, sy_top + 220 * dy_st
    s.poly([
        (ax_p - 32 * dy_st, ay_p - 32 * dx_st),
        (ax_p + 32 * dy_st, ay_p + 32 * dx_st),
        (ax_p + 32 * dy_st - 22 * dx_st, ay_p + 32 * dx_st + 22 * dy_st),
        (ax_p - 32 * dy_st - 22 * dx_st, ay_p - 32 * dx_st + 22 * dy_st),
    ], cls="outline", fill="url(#hatch-concrete)")
    s.leader(sx_top + 12, sy_top, sx_top + 52, sy_top - 20, ["FOR DETAILS OF STAY SET", "REF. DRG. NO. RE/LF/3"])
    s.leader(ax_p + 12, ay_p - 28, ax_p + 68, ay_p - 34, "20 DIA M.S. STAY SET")
    s.leader(ax_p + 10, ay_p - 6, ax_p + 68, ay_p - 6, "228 x 228 x 6 THK. PLATE")
    s.leader(ax_p + 8, ay_p + 16, ax_p + 68, ay_p + 20, ["750 x 750 x 300, 1:3:6", "MASS CEMENT CONC."])
    s.text(320, y_gl + 45, "1524", size=10, rotate=-60, weight="600")
    s.text(370, y_gl - 45, "300", size=10, rotate=-60, weight="600")
    s.text(sx_top - 48, y_gl - 6, "60°", size=10, weight="700")

    # Earthing Pipe (middle)
    ep_x = 570
    s.line(p_l - 8, y_gl + 62, ep_x, y_gl + 62, cls="outline")
    s.line(ep_x, y_gl + 62, ep_x, y_gl + 165, cls="outline-bold")
    s.rect(ep_x - 4, y_gl + 72, 8, 85, cls="outline", fill="#cbd5e1")
    s.dim_v(ep_x + 35, y_gl, y_gl + 62, "610 MIN.", side="right", offset=12, rotate_text=False)
    s.dim_v(ep_x - 32, y_gl, y_gl + 100, "1000 MIN.", side="left", offset=12)
    s.dim_h(ep_x, p_l, y_gl + 32, "2000", side="top", offset=10)
    s.leader(ep_x, y_gl + 135, ep_x + 12, y_gl + 178, ["20 x 1800 LONG G.I. EARTHING PIPE", "(REF. RE/LF/31; DRG. PRINTS RE/LF/9)"], flag=True)

    # Callouts on D.P.
    s.leader(dp_cx, y_arm, dp_cx + 15, y_arm - 35, "[ 100 x 50")
    s.leader(dp_cx + arm_l / 2, y_arm + 10, dp_cx + arm_l / 2 + 24, y_arm + 32, "REVISED TOTAL LENGTH")
    s.leader(dp_cx, y_br1 + 4, dp_cx + 12, y_br1 + 24, "65 x 65 x 6")
    s.leader(dp_cx, y_br2 + 24, dp_cx + 15, y_br2 + 34, "DANGER PLATE")
    s.leader(p_l - 8, 430, p_l - 42, 430, ["BARBED WIRE", "ANTI-CLIMBING", "DEVICE"], align="end")
    s.leader(p_l - 8, 635, p_l - 42, 635, ["90 Lb/YARD (44.61 KG/M)", "B.S.F.B. RAIL (90R)"], align="end")
    s.callout_circle(dp_cx - 18, y_arm + 42, "A", r=10)
    s.callout_circle(dp_cx + 8, y_arm + 58, "B", r=10)

    # --- PLAN VIEW (Bottom Right above Title Block) ---
    pl_y = 1075
    s.rect(p_l - 55, pl_y - 14, (p_r - p_l) + 110, 28, cls="outline", fill="#e2e8f0")
    draw_rail_profile(s, p_l, pl_y, 24, 22, 12, rotate=90, cls="outline")
    draw_rail_profile(s, p_r, pl_y, 24, 22, 12, rotate=-90, cls="outline")
    s.line(p_l - 85, pl_y, p_r + 85, pl_y, cls="center")
    # Resultant stay arrow
    s.line(p_l - 55, pl_y, p_l - 115, pl_y, cls="outline-bold")
    s.text(p_l - 120, pl_y + 4, "RESULTANT STAY", size=9.5, anchor="end", weight="700")
    # 4 Line stays at 60 deg
    for px_p in (p_l, p_r):
        for s_y in (-1, 1):
            s.line(px_p, pl_y + s_y * 14, px_p + 34, pl_y + s_y * 74, cls="outline")
    s.text(p_l + 40, pl_y - 68, "LINE STAY (60°)", size=9.5, weight="600")
    s.text(p_r + 40, pl_y + 72, "LINE STAY", size=9.5, weight="600")
    s.leader(p_r + 55, pl_y, p_r + 95, pl_y, "STRAP (3 NOS.)")
    s.leader(p_r - 18, pl_y - 14, p_r + 12, pl_y - 52, ["16 DIA x 200 LG. NUT & BOLT", "WITH STD. WASHER (4 NOS)"])
    s.dim_h(p_r, p_r + 22, pl_y + 14, "203", side="bottom", offset=16)

    # --- NOTES (Bottom Left) ---
    ny_end = s.draw_notes(
        55, 1005, 550, "NOTES:", [
            "1. MAXM. PERMISSIBLE SPAN = 148 M.  2. WIND ZONE = 100 KG/M^2.",
            "3. MAXM. CONDUCTOR SIZE = 3 x 65 MM^2 NOMINAL CU. AREA ACSR 'DOG'.",
            "4. MAXM. LINE DEVIATION = 60 DEG.  5. MAXM. VERTICAL STAY ANGLE = 30 DEG.",
            "6. IN NO CASE SHALL THE RAIL POLE CONFIGURATION W.R.T. LINE DIRECTION BE CHANGED.",
            "7. FOUNDATION CONCRETE TO BE COMPACTED & CURED FOR AT LEAST 7 DAYS BEFORE LOADING.",
            "8. TOTAL LINE STAYS = 4 NOS. 7/4 MM G.I. WIRE, GRADE 2, IS:2141; RESULTANT STAYS = 3 NOS. 7/4 MM G.I. WIRE, GRADE 2, IS:2141.",
            "9. REPRODUCED FROM DRG. NO. RE/HT/22 DT. 4.10.72 & 14.5.87 WITH REVISIONS."
        ],
        font_size=9.5,
    )

    s.draw_flag_box(55, max(ny_end + 8, 1280), 580, flags)
    s.draw_title_block(w=440, h=175)
    s.save("SVG/028_RE-HT-22.svg")

    save_json(28, {
        "page": 28,
        "index_sl": "28",
        "drg_no": "RE/HT/22",
        "title": "D.P. STRUCTURE FOR 33 KV. LINE WITH 90 Lb. F.B. RAIL POLE",
        "index_title": "Rail Pole D.P. Support at Intermediate Location for 33 Kv Line",
        "scale": "N.T.S.",
        "units": "mm",
        "date": "6.11.90",
        "reproduced_from": "RE/HT/22 DT. 4.10.72 & 14.5.87 WITH REVISIONS",
        "source_jpg": "JPEG/Microsoft Word - drawing._016.jpg",
        "svg_file": "SVG/028_RE-HT-22.svg",
        "bom_type": "Derived",
        "bom_items": [
            {"mark_no": "Rail Pole", "item_name": "90 lb/yd (44.61 kg/m) B.S.F.B. Rail Pole (90R)", "specification": "9965/10000 mm approx total length (1800 mm buried, 3x2650 mm above G.L.), 1830 mm c/c", "material": "Steel Rail (90R)", "qty": "2", "unit": "Nos.", "ref_drg": "RE/HT/50", "bom_source": "Derived from Drawing"},
            {"mark_no": "Cross-Arm", "item_name": "M.S. Channel Cross Arm", "specification": "ISMC 100 x 50 mm, 3810 mm revised total length (75+915+1830+915+75)", "material": "Mild Steel", "qty": "1", "unit": "No.", "ref_drg": "RE/HT/22", "bom_source": "Derived from Drawing"},
            {"mark_no": "A / B", "item_name": "M.S. Rail Pole Clamps (Types A & B)", "specification": "8 mm thick flat; Type A (146 mm inner), Type B (137 mm inner)", "material": "Mild Steel", "qty": "As reqd.", "unit": "Sets", "ref_drg": "RE/HT/22", "bom_source": "Derived from Drawing"},
            {"mark_no": "Tie Piece", "item_name": "M.S. Tie Piece", "specification": "75 x 8 mm flat, 250 mm long, 26 mm center hole, two 18x23 slots", "material": "Mild Steel", "qty": "As reqd.", "unit": "Nos.", "ref_drg": "RE/HT/22", "bom_source": "Derived from Drawing"},
            {"mark_no": "Bracing", "item_name": "M.S. Angle Cross & Horizontal Bracing", "specification": "ISA 65 x 65 x 6 mm, 2650 mm vertical bay", "material": "Mild Steel", "qty": "1", "unit": "Set", "ref_drg": "RE/HT/22", "bom_source": "Derived from Drawing"},
            {"mark_no": "Stay Set", "item_name": "H.T. Stay Set & 7/4 mm G.I. Stay Wire", "specification": "20 mm dia stay rod, 228x228x6 plate, 750x750x300 conc. block; 4 line stays + 3 resultant stays (IS:2141 Gr.2)", "material": "Galvanised M.S. / G.I.", "qty": "4+3", "unit": "Nos.", "ref_drg": "RE/LF/3", "bom_source": "Derived from Drawing"},
            {"mark_no": "Earthing", "item_name": "G.I. Earthing Pipe & 5 mm G.I. Wire", "specification": "20 mm x 1800 mm G.I. pipe with 5 mm dia G.I. earth lead (ref. RE/LF/31; sheet prints RE/LF/9)", "material": "Galvanised Iron", "qty": "2", "unit": "Sets", "ref_drg": "RE/LF/31", "bom_source": "Derived from Drawing"}
        ],
        "inconsistencies": flags,
        "notes": ["Reproduced from Drg. No. RE/HT/22 dt. 4.10.72 & 14.5.87 with revisions."]
    })


# ==============================================================================
# PAGE 29 : RE/HT/30 - M.S. Clamp for Rail Pole D.P. (Landscape)
# ==============================================================================
def gen_page_029() -> None:
    flags = [
        {
            "id": "INC-029-1",
            "category": "Table Value Error",
            "severity": "High",
            "summary": "In the main rail table, 95 lbs/yd rail prints weight = '67.13' kg/m, which is impossible between 90 lb (44.61 kg/m) and 100 lb (49.61 kg/m). Exact conversion is 47.13 kg/m.",
            "printed": "95 LBS/YD -> KGS/M = 67.13",
            "corrected": "95 LBS/YD -> KGS/M = 47.13",
            "action_in_svg": "Corrected 95 lbs/yd weight to 47.13* in table and flagged."
        },
        {
            "id": "INC-029-2",
            "category": "Title Typo & Index Mismatch",
            "severity": "Low",
            "summary": "Title block prints 'DATAILS OF FITTINGS FOR 33 KV LINE ON RAIL POLE' ('DATAILS' -> 'DETAILS'), while Index lists 'M.S. Clamp for Rail Pole D.P.'.",
            "printed": "DATAILS OF FITTINGS FOR 33 KV LINE ON RAIL POLE",
            "corrected": "DETAILS OF FITTINGS FOR 33 KV LINE ON RAIL POLE",
            "action_in_svg": "Corrected spelling in title block."
        },
        {
            "id": "INC-029-3",
            "category": "Scan Smudge / Cross-Check",
            "severity": "Low",
            "summary": "FIG.-1 packing piece table shows faint/smudged digits for 75/80 lb (D=74.61/77.79, F=30.165/31.750). Main table A, B, C values verified against RE/HT/50 (75R, 90R) and RE/HT/50/1 (105 lb: 156.0, 136.0, 67.0).",
            "printed": "80 lb F looks like 31.350; 75/80 lb D faint",
            "corrected": "Restored exact 1/16\"-stepped metric values (31.750 = 1-1/4\"; 74.61; 77.79).",
            "action_in_svg": "Rendered clean verified table values."
        }
    ]

    s = CadSheet(
        page_no=29,
        drg_no="RE/HT/30",
        title="DETAILS OF FITTINGS FOR 33 KV LINE ON RAIL POLE",
        scale="N.T.S.",
        date="13.7.90",
        units="ALL DIMENSIONS ARE IN M.M.",
        orientation="landscape",
        dept="R.E. (H.Q.)",
        reproduced_from="REPRODUCED FROM DRG. NO. RE/HT/30 DT. 9.4.73 WITH REVISIONS."
    )

    # --- FIG.-1: C.I. PACKING PIECE (Top Left) ---
    cx1, cy1 = 235, 145
    s.poly([
        (cx1 - 75, cy1 + 26), (cx1 - 75, cy1 - 8), (cx1 - 36, cy1 - 8),
        (cx1 - 36, cy1 - 30), (cx1 + 36, cy1 - 30), (cx1 + 36, cy1 - 8),
        (cx1 + 75, cy1 - 8), (cx1 + 75, cy1 + 26),
    ], cls="outline", fill="#e2e8f0")
    s.rect(cx1 - 12, cy1 - 30, 24, 56, cls="hidden")
    s.line(cx1, cy1 - 40, cx1, cy1 + 36, cls="center")
    s.dim_h(cx1 - 36, cx1 + 36, cy1 - 30, "E", side="top", offset=16)
    s.dim_h(cx1 - 75, cx1 + 75, cy1 + 26, "D", side="bottom", offset=16)
    s.dim_v(cx1 + 75, cy1 - 8, cy1 + 26, "F", side="right", offset=16, rotate_text=False)
    s.dim_v(cx1 - 75, cy1 - 30, cy1 - 8, "E/2", side="left", offset=16, rotate_text=False)
    # Plan below Fig 1
    s.rect(cx1 - 75, cy1 + 65, 150, 52, cls="outline", fill="#f8fafc")
    s.circle(cx1, cy1 + 91, 11, cls="outline", fill="#ffffff")
    s.centerline_cross(cx1, cy1 + 91, 86, 36)
    s.dim_v(cx1 + 75, cy1 + 65, cy1 + 117, "Z", side="right", offset=16, rotate_text=False)
    s.leader(cx1, cy1 + 102, cx1 - 24, cy1 + 144, "18 DIA. HOLE", align="end")
    s.view_title(cx1, cy1 + 172, "FIG. - 1")

    # Fig 1 Table
    s.draw_table(
        60, 345,
        [44, 48, 48, 48, 48, 48, 48, 46],
        ["RAIL", "75", "80", "85", "90", "95", "100", "105"],
        [
            ["D", "74.61", "77.79", "80.97", "82.55", "85.73", "88.90", "96.0"],
            ["E", "36.0", "36.0", "36.0", "36.0", "36.0", "36.0", "36.0"],
            ["F", "30.17", "31.75", "33.34", "34.93", "36.52", "38.10", "34.5"],
        ],
        font_size=8.8,
        header_size=9.0,
        pad_x=2,
        aligns=["middle"] * 8,
    )

    # --- FIG.-4: 1-PIECE FOOT CLAMP (Bottom Left) ---
    cx4, cy4 = 235, 620
    draw_rail_profile(s, cx4, cy4 - 52, 104, 100, 50, cls="hidden")
    s.poly([
        (cx4 - 92, cy4), (cx4 - 92, cy4 - 8), (cx4 - 52, cy4 - 8),
        (cx4 - 30, cy4 - 112), (cx4 + 30, cy4 - 112), (cx4 + 52, cy4 - 8),
        (cx4 + 92, cy4 - 8), (cx4 + 92, cy4), (cx4 + 46, cy4),
        (cx4 + 24, cy4 - 104), (cx4 - 24, cy4 - 104), (cx4 - 46, cy4),
    ], cls="outline", fill="#e2e8f0")
    s.dim_h(cx4 - 46, cx4 + 46, cy4, "B", side="bottom", offset=16)
    s.dim_h(cx4 - 74, cx4 + 74, cy4, "B + 86", side="bottom", offset=34)
    s.dim_h(cx4 - 92, cx4 + 92, cy4, "B + 146", side="bottom", offset=52)
    s.dim_h(cx4 - 24, cx4 + 24, cy4 - 112, "C", side="top", offset=14)
    s.dim_v(cx4 - 92, cy4 - 104, cy4, "A", side="left", offset=18, rotate_text=False)
    s.dim_v(cx4 + 92, cy4 - 8, cy4, "Y", side="right", offset=14, rotate_text=False)
    # Plan below Fig 4
    s.rect(cx4 - 92, cy4 + 72, 184, 48, cls="outline", fill="#f8fafc")
    for sign in (-1, 1):
        hx = cx4 + sign * 74
        s.circle(hx, cy4 + 96, 7, cls="outline", fill="#ffffff")
        s.centerline_cross(hx, cy4 + 96, 12, 30)
    s.dim_v(cx4 + 92, cy4 + 72, cy4 + 120, "Z", side="right", offset=16, rotate_text=False)
    s.leader(cx4 + 74, cy4 + 102, cx4 + 96, cy4 + 142, "18 DIA HOLE")
    s.view_title(cx4, cy4 + 158, "FIG. - 4")

    # --- FIG.-2: 1-PIECE SIDE CLAMP (Top Center) ---
    cx2, cy2 = 710, 155
    draw_rail_profile(s, cx2, cy2, 114, 100, 50, rotate=-90, cls="hidden")
    s.poly([
        (cx2 - 96, cy2 + 52), (cx2 - 96, cy2 + 44), (cx2 - 58, cy2 + 44),
        (cx2 - 58, cy2 - 58), (cx2 + 56, cy2 - 36), (cx2 + 56, cy2 + 44),
        (cx2 + 96, cy2 + 44), (cx2 + 96, cy2 + 52), (cx2 + 50, cy2 + 52),
        (cx2 + 50, cy2 - 28), (cx2 - 50, cy2 - 50), (cx2 - 50, cy2 + 52),
    ], cls="outline", fill="#e2e8f0")
    s.dim_h(cx2 - 50, cx2 + 50, cy2 - 58, "A + 2", side="top", offset=16)
    s.dim_h(cx2 - 50, cx2 + 50, cy2 + 52, "A + 3", side="bottom", offset=16)
    s.dim_h(cx2 - 76, cx2 + 76, cy2 + 52, "A + 89", side="bottom", offset=34)
    s.dim_h(cx2 - 96, cx2 + 96, cy2 + 52, "A + 149", side="bottom", offset=52)
    s.dim_v(cx2 - 96, cy2 - 50, cy2 + 50, "B", side="left", offset=16, rotate_text=False)
    s.dim_v(cx2 + 96, cy2 + 44, cy2 + 52, "Y", side="right", offset=14, rotate_text=False)
    # Plan below Fig 2
    s.rect(cx2 - 96, cy2 + 122, 192, 48, cls="outline", fill="#f8fafc")
    for sign in (-1, 1):
        hx = cx2 + sign * 76
        s.circle(hx, cy2 + 146, 8, cls="outline", fill="#ffffff")
        s.centerline_cross(hx, cy2 + 146, 12, 30)
    s.dim_v(cx2 + 96, cy2 + 122, cy2 + 170, "Z", side="right", offset=16, rotate_text=False)
    s.leader(cx2 + 76, cy2 + 152, cx2 + 92, cy2 + 188, "22 DIA HOLE")
    s.view_title(cx2, cy2 + 208, "FIG. - 2")

    # --- MAIN RAIL TABLE (Center) ---
    s.draw_table(
        525, 425,
        [80, 72, 74, 74, 74],
        ["LBS/YD", "KGS/M", "A (MM)", "B (MM)", "C (MM)"],
        [
            ["75", "37.13", "128.59", "122.24", "61.91"],
            ["80", "39.68", "133.35", "127.00", "63.50"],
            ["85", "42.16", "138.11", "131.76", "65.09"],
            ["90", "44.61", "142.88", "136.53", "66.68"],
            ["95", "47.13 *", "147.64", "141.29", "68.26"],
            ["100", "49.61", "152.40", "146.05", "69.85"],
            ["105", "51.89", "156.00", "136.00", "67.00"],
        ],
        title="RAIL DIMENSIONS (SIZE: Y=8 MM, Z=75 MM)",
        font_size=9.5,
        aligns=["middle"] * 5,
    )

    # --- FIG.-3 (Top Right-Center) ---
    cx3, cy3 = 1090, 200
    draw_rail_profile(s, cx3, cy3, 106, 98, 48, rotate=90, cls="hidden")
    s.poly([
        (cx3 - 10, cy3 - 92), (cx3 - 18, cy3 - 92), (cx3 - 18, cy3 - 54),
        (cx3 - 58, cy3 - 54), (cx3 - 58, cy3 + 54), (cx3 - 18, cy3 + 54),
        (cx3 - 18, cy3 + 92), (cx3 - 10, cy3 + 92), (cx3 - 10, cy3 + 46),
        (cx3 - 50, cy3 + 46), (cx3 - 50, cy3 - 46), (cx3 - 10, cy3 - 46),
    ], cls="outline", fill="#e2e8f0")
    s.poly([
        (cx3 + 10, cy3 - 92), (cx3 + 18, cy3 - 92), (cx3 + 18, cy3 - 54),
        (cx3 + 58, cy3 - 26), (cx3 + 58, cy3 + 26), (cx3 + 18, cy3 + 54),
        (cx3 + 18, cy3 + 92), (cx3 + 10, cy3 + 92), (cx3 + 10, cy3 + 46),
        (cx3 + 50, cy3 + 20), (cx3 + 50, cy3 - 20), (cx3 + 10, cy3 - 46),
    ], cls="outline", fill="#e2e8f0")
    for sign in (-1, 1):
        by = cy3 + sign * 74
        s.rect(cx3 - 26, by - 3, 52, 6, cls="outline", fill="#cbd5e1")
        s.draw_hex_nut(cx3 - 20, by, 7, 14)
        s.draw_hex_nut(cx3 + 20, by, 7, 14)
    s.dim_v(cx3 - 58, cy3 - 46, cy3 + 46, "B + 2", side="left", offset=16)
    s.dim_v(cx3 - 58, cy3 - 74, cy3 + 74, "B + 88", side="left", offset=38)
    s.dim_v(cx3 - 58, cy3 - 92, cy3 + 92, "B + 148", side="left", offset=60)
    s.dim_h(cx3 - 10, cx3 + 10, cy3 - 92, "28", side="top", offset=14)
    s.leader(cx3 - 14, cy3 - 78, cx3 - 10, cy3 - 122, "16 DIA. x 65 LONG HEX. BOLTS & NUTS")
    # Side view of Fig 3
    s.rect(cx3 + 102, cy3 - 92, 46, 184, cls="outline", fill="#f8fafc")
    for sign in (-1, 1):
        s.circle(cx3 + 125, cy3 + sign * 74, 7, cls="outline", fill="#ffffff")
        s.centerline_cross(cx3 + 125, cy3 + sign * 74, 28, 12)
    s.dim_h(cx3 + 102, cx3 + 148, cy3 - 92, "Z", side="top", offset=14)
    s.leader(cx3 + 130, cy3 - 74, cx3 + 160, cy3 - 54, "18 DIA. HOLE")
    s.view_title(cx3 + 45, cy3 + 114, "FIG. - 3")

    # --- FIG.-6: 4-BOLT CROSSED CLAMP (Right) ---
    cx6, cy6 = 1395, 420
    draw_rail_profile(s, cx6, cy6, 108, 100, 50, cls="hidden")
    # Top-left & top-right halves
    s.poly([
        (cx6 - 8, cy6 - 86), (cx6 - 16, cy6 - 86), (cx6 - 16, cy6 - 52),
        (cx6 - 56, cy6 - 52), (cx6 - 56, cy6 - 18), (cx6 - 92, cy6 - 18),
        (cx6 - 92, cy6 - 10), (cx6 - 48, cy6 - 10), (cx6 - 48, cy6 - 44),
        (cx6 - 8, cy6 - 44),
    ], cls="outline", fill="#e2e8f0")
    s.poly([
        (cx6 + 8, cy6 - 86), (cx6 + 16, cy6 - 86), (cx6 + 16, cy6 - 52),
        (cx6 + 56, cy6 - 52), (cx6 + 56, cy6 - 18), (cx6 + 92, cy6 - 18),
        (cx6 + 92, cy6 - 10), (cx6 + 48, cy6 - 10), (cx6 + 48, cy6 - 44),
        (cx6 + 8, cy6 - 44),
    ], cls="outline", fill="#e2e8f0")
    # Bottom-left & bottom-right halves
    s.poly([
        (cx6 - 92, cy6 + 10), (cx6 - 92, cy6 + 18), (cx6 - 56, cy6 + 18),
        (cx6 - 28, cy6 + 56), (cx6 + 28, cy6 + 56), (cx6 + 56, cy6 + 18),
        (cx6 + 92, cy6 + 18), (cx6 + 92, cy6 + 10), (cx6 + 50, cy6 + 10),
        (cx6 + 22, cy6 + 48), (cx6 - 22, cy6 + 48), (cx6 - 50, cy6 + 10),
    ], cls="outline", fill="#e2e8f0")
    s.dim_h(cx6 - 48, cx6 + 48, cy6 - 86, "B + 2", side="top", offset=30)
    s.dim_h(cx6 - 8, cx6 + 8, cy6 - 86, "28", side="top", offset=12)
    s.dim_h(cx6 - 74, cx6 + 74, cy6 + 56, "B + 88", side="bottom", offset=20)
    s.dim_h(cx6 - 92, cx6 + 92, cy6 + 56, "B + 148", side="bottom", offset=40)
    s.dim_v(cx6 - 92, cy6 - 44, cy6 - 10, "A/2-14", side="left", offset=12, rotate_text=False)
    s.dim_v(cx6 - 92, cy6 - 10, cy6 + 10, "28", side="left", offset=12, rotate_text=False)
    s.dim_v(cx6 - 92, cy6 + 10, cy6 + 48, "A/2-14", side="left", offset=12, rotate_text=False)
    s.view_title(cx6, cy6 + 118, "FIG. - 6")

    # --- FIG.-5: 2-PIECE VERTICAL PROFILE CLAMP (Bottom Center-Right) ---
    cx5, cy5 = 1090, 620
    draw_rail_profile(s, cx5, cy5, 110, 100, 50, cls="hidden")
    s.poly([
        (cx5 - 8, cy5 - 92), (cx5 - 16, cy5 - 92), (cx5 - 16, cy5 - 56),
        (cx5 - 56, cy5 - 56), (cx5 - 24, cy5 + 56), (cx5 - 16, cy5 + 56),
        (cx5 - 16, cy5 + 92), (cx5 - 8, cy5 + 92), (cx5 - 8, cy5 + 48),
        (cx5 - 18, cy5 + 48), (cx5 - 48, cy5 - 48), (cx5 - 8, cy5 - 48),
    ], cls="outline", fill="#e2e8f0")
    s.poly([
        (cx5 + 8, cy5 - 92), (cx5 + 16, cy5 - 92), (cx5 + 16, cy5 - 56),
        (cx5 + 56, cy5 - 56), (cx5 + 24, cy5 + 56), (cx5 + 16, cy5 + 56),
        (cx5 + 16, cy5 + 92), (cx5 + 8, cy5 + 92), (cx5 + 8, cy5 + 48),
        (cx5 + 18, cy5 + 48), (cx5 + 48, cy5 - 48), (cx5 + 8, cy5 - 48),
    ], cls="outline", fill="#e2e8f0")
    for sign in (-1, 1):
        by = cy5 + sign * 74
        s.rect(cx5 - 24, by - 3, 48, 6, cls="outline", fill="#cbd5e1")
        s.draw_hex_nut(cx5 - 18, by, 7, 14)
        s.draw_hex_nut(cx5 + 18, by, 7, 14)
    s.dim_v(cx5 - 56, cy5 - 48, cy5 + 48, "A + 1", side="left", offset=16)
    s.dim_v(cx5 - 56, cy5 - 74, cy5 + 74, "A + 87", side="left", offset=38)
    s.dim_v(cx5 - 56, cy5 - 92, cy5 + 92, "A + 147", side="left", offset=60)
    s.dim_h(cx5 - 8, cx5 + 8, cy5 - 92, "28", side="top", offset=14)
    s.rect(cx5 + 92, cy5 - 92, 46, 184, cls="outline", fill="#f8fafc")
    for sign in (-1, 1):
        s.circle(cx5 + 115, cy5 + sign * 74, 7, cls="outline", fill="#ffffff")
        s.centerline_cross(cx5 + 115, cy5 + sign * 74, 28, 12)
    s.dim_h(cx5 + 92, cx5 + 138, cy5 - 92, "Z", side="top", offset=14)
    s.view_title(cx5 + 40, cy5 + 114, "FIG. - 5")

    # --- NOTES & FLAG BOX (Bottom) ---
    s.draw_notes(60, 825, 430, "NOTES:", [
        "1. THIS DRAWING HAS REFERENCE TO DRG. NO. RE/HT/55, 56, 57, 50, 50/1.",
        "2. REPRODUCED FROM DRG. NO. RE/HT/30 DT. 9.4.73 WITH REVISIONS.",
        "3. ALL DIMENSIONS ARE IN M.M."
    ], font_size=10.0)
    s.draw_flag_box(510, 795, 580, flags)

    s.draw_title_block(w=440, h=175)
    s.save("SVG/029_RE-HT-30.svg")

    save_json(29, {
        "page": 29,
        "index_sl": "29",
        "drg_no": "RE/HT/30",
        "title": "DETAILS OF FITTINGS FOR 33 KV LINE ON RAIL POLE",
        "index_title": "M.S. Clamp for Rail Pole D.P.",
        "scale": "N.T.S.",
        "units": "mm",
        "date": "13.7.90",
        "reproduced_from": "RE/HT/30 DT. 9.4.73 WITH REVISIONS",
        "source_jpg": "JPEG/Microsoft Word - drawing._036.jpg",
        "svg_file": "SVG/029_RE-HT-30.svg",
        "bom_type": "Spec/Reference",
        "bom_items": [
            {"mark_no": "Fig.1", "item_name": "C.I. Packing Piece", "specification": "Width Z=75 mm, 18 mm dia hole; E=36.0 mm, D=74.61..96.0 mm, F=30.17..38.10 mm for 75..105 lb rail", "material": "Cast Iron", "qty": "As reqd.", "unit": "No.", "ref_drg": "RE/HT/30", "bom_source": "Derived from Drawing"},
            {"mark_no": "Fig.2", "item_name": "1-Piece Side Rail Clamp", "specification": "75x8 mm flat, inner A+2/A+3, c/c A+89, overall A+149, 22 mm dia holes", "material": "Mild Steel", "qty": "As reqd.", "unit": "No.", "ref_drg": "RE/HT/30", "bom_source": "Derived from Drawing"},
            {"mark_no": "Fig.3", "item_name": "2-Piece Foot/Head Rail Clamp", "specification": "75x8 mm flat, inner B+2, c/c B+88, overall B+148, 18 mm dia holes, 2x 16 dia x 65 bolts & nuts", "material": "Mild Steel", "qty": "As reqd.", "unit": "Set", "ref_drg": "RE/HT/30", "bom_source": "Derived from Drawing"},
            {"mark_no": "Fig.4", "item_name": "1-Piece Rail Foot Clamp", "specification": "75x8 mm flat, inner B, c/c B+86, overall B+146, 18 mm dia holes", "material": "Mild Steel", "qty": "As reqd.", "unit": "No.", "ref_drg": "RE/HT/30", "bom_source": "Derived from Drawing"},
            {"mark_no": "Fig.5", "item_name": "2-Piece Vertical Profile Clamp", "specification": "75x8 mm flat, inner A+1, c/c A+87, overall A+147, 18 mm dia holes, 2x 16 dia x 65 bolts & nuts", "material": "Mild Steel", "qty": "As reqd.", "unit": "Set", "ref_drg": "RE/HT/30", "bom_source": "Derived from Drawing"},
            {"mark_no": "Fig.6", "item_name": "4-Bolt Crossed 2-Piece Clamp", "specification": "75x8 mm flat, inner B+2, c/c B+88, overall B+148, split leg A/2-14 with 28 mm gap", "material": "Mild Steel", "qty": "As reqd.", "unit": "Set", "ref_drg": "RE/HT/30", "bom_source": "Derived from Drawing"}
        ],
        "inconsistencies": flags,
        "notes": ["Reference drawings: RE/HT/55, 56, 57, 50, 50/1. Reproduced from RE/HT/30 dt. 9.4.73."]
    })


# ==============================================================================
# PAGE 30 : RE/HT/31 - M.S. Fittings for Rail Pole D.P. (Landscape)
# ==============================================================================
def gen_page_030() -> None:
    flags = [
        {
            "id": "INC-030-1",
            "category": "Table Value Errors (3 Cells)",
            "severity": "High",
            "summary": "Rail table has 3 erroneous entries: (1) 95 lbs/yd prints '67.13' kg/m instead of '47.13' kg/m; (2) 100 lbs/yd prints A = '162.40' mm instead of '152.40' mm (6 in., verified vs RE/HT/30); (3) 105 lbs/yd prints '52.89' kg/m instead of '51.89' kg/m (verified vs RE/HT/50/1).",
            "printed": "95 lb: 67.13; 100 lb A: 162.40; 105 lb: 52.89",
            "corrected": "95 lb: 47.13 kg/m; 100 lb A: 152.40 mm; 105 lb: 51.89 kg/m",
            "action_in_svg": "Corrected all 3 values in the rail table with asterisk markers and flagged."
        },
        {
            "id": "INC-030-2",
            "category": "Spelling / Grammar Errors",
            "severity": "Low",
            "summary": "Note 1 prints 'ALL DIMENSION ARE IN M.M.' (missing plural 'S') and Note 3 prints 'REFERANCE' instead of 'REFERENCE'.",
            "printed": "ALL DIMENSION ARE IN M.M.; REFERANCE",
            "corrected": "ALL DIMENSIONS ARE IN M.M.; REFERENCE",
            "action_in_svg": "Corrected grammar and spelling in notes."
        },
        {
            "id": "INC-030-3",
            "category": "Extension Line & Blank Sign-off",
            "severity": "Low",
            "summary": "In FIG.-1 Top View, '1800' extension line is slightly offset from the midpoint of the A+40 hole pairs (rail pole centers at 1800 c/c). TRACED BY, CHECKED BY, and DE (TECH) fields are blank.",
            "printed": "1800 offset from A+40 midpoint; sign-off blank",
            "corrected": "Aligned 1800 pole c/c dimension cleanly to midpoints of A+40 hole pairs.",
            "action_in_svg": "Corrected 1800 dimension alignment in FIG.-1 Top View."
        }
    ]

    s = CadSheet(
        page_no=30,
        drg_no="RE/HT/31",
        title="DETAILS OF FITTINGS OF RAIL D.P. STRUCTURE FOR 33 KV LINE.",
        scale="N.T.S.",
        date="25.7.90",
        units="ALL DIMENSIONS ARE IN M.M.",
        orientation="landscape",
        dept="R.E. (H.Q.)",
        reproduced_from="REPRODUCED FROM DRG. NO. RE/HT/31 DT. 29.9.82 WITH REVISION. REF: RE/HT/57 DT. 24/7/90."
    )

    # --- FIG.-1: D.P. CROSS ARM (100 x 50 [) (Top Left) ---
    cx1 = 325
    sc_ca = 0.125  # 3750 -> 468.75 px
    ca_l = 3750 * sc_ca  # 468.75 px
    pole_cc = 1800 * sc_ca  # 225 px

    # Top view
    ty1 = 105
    s.rect(cx1 - ca_l / 2, ty1, ca_l, 16, cls="outline", fill="#f8fafc")
    s.line(cx1 - ca_l / 2, ty1 + 3, cx1 + ca_l / 2, ty1 + 3, cls="hidden")
    pair_half = 24  # represents (A+40)/2
    for sign in (-1, 1):
        pc = cx1 + sign * (pole_cc / 2)
        s.line(pc, ty1 - 10, pc, ty1 + 24, cls="center")
        for ps in (-1, 1):
            s.circle(pc + ps * pair_half, ty1 + 9, 3.2, cls="outline", fill="#ffffff")
    s.dim_h(cx1 - ca_l / 2, cx1 + ca_l / 2, ty1, "3750", side="top", offset=22)
    s.dim_h(cx1 - pole_cc / 2, cx1 + pole_cc / 2, ty1 + 16, "1800", side="bottom", offset=16)
    s.dim_h(cx1 + pole_cc / 2 - pair_half, cx1 + pole_cc / 2 + pair_half, ty1 + 16, "A + 40", side="bottom", offset=16)
    s.leader(cx1 - pole_cc / 2 - pair_half, ty1 + 11, cx1 - pole_cc / 2 - 65, ty1 + 42, "22 φ HOLES", align="end")

    # Front view
    fy1 = 190
    s.rect(cx1 - ca_l / 2, fy1, ca_l, 26, cls="outline", fill="#e2e8f0")
    s.line(cx1 - ca_l / 2, fy1 + 4, cx1 + ca_l / 2, fy1 + 4, cls="thin")
    s.line(cx1 - ca_l / 2, fy1 + 22, cx1 + ca_l / 2, fy1 + 22, cls="thin")
    for hx in (cx1 - pole_cc, cx1, cx1 + pole_cc):
        s.circle(hx, fy1 + 13, 3.2, cls="outline", fill="#ffffff")
        s.line(hx, fy1 - 6, hx, fy1 + 32, cls="center")
    xs_f1 = [cx1 - ca_l / 2, cx1 - pole_cc, cx1, cx1 + pole_cc, cx1 + ca_l / 2]
    for i, lb in enumerate(["75", "1800", "1800", "75"]):
        s.dim_h(xs_f1[i], xs_f1[i + 1], fy1 + 26, lb, side="bottom", offset=18)
    s.leader(cx1, fy1 + 15, cx1 - 24, fy1 + 66, "18 DIA. HOLES", align="end")
    s.view_title(cx1, fy1 + 88, "FIG. - 1 : D.P. CROSS ARM (100 x 50 [)")

    # --- FIG.-2: TIE PIECE FOR D.P. CROSS ARM (Middle Left) ---
    tx2, ty2 = 300, 445
    tp_w, tp_h = 38, 136
    s.rect(tx2 - tp_w / 2, ty2 - tp_h / 2, tp_w, tp_h, cls="outline", fill="#f8fafc")
    s.centerline_cross(tx2, ty2, tp_w / 2 + 12, tp_h / 2 + 12)
    s.circle(tx2, ty2, 6, cls="outline", fill="#ffffff")
    for sign in (-1, 1):
        sy = ty2 + sign * 48
        s.rect(tx2 - 4.5, sy - 8, 9, 16, cls="outline", fill="#ffffff", rx=4.5)
        s.line(tx2 - tp_w / 2 - 8, sy, tx2 + tp_w / 2 + 8, sy, cls="center")
    s.dim_h(tx2 - tp_w / 2, tx2 + tp_w / 2, ty2 - tp_h / 2, "75", side="top", offset=14)
    s.dim_v(tx2 + tp_w / 2, ty2 - tp_h / 2, ty2 - 48, "25", side="right", offset=14, rotate_text=False)
    s.dim_v(tx2 + tp_w / 2, ty2 - 48, ty2, "B/2 + 25", side="right", offset=14, rotate_text=False)
    s.dim_v(tx2 + tp_w / 2, ty2, ty2 + 48, "B/2 + 25", side="right", offset=14, rotate_text=False)
    s.dim_v(tx2 + tp_w / 2, ty2 + 48, ty2 + tp_h / 2, "25", side="right", offset=14, rotate_text=False)
    s.dim_v(tx2 + tp_w / 2 + 54, ty2 - 48, ty2 + 48, "B + 50", side="right", offset=16)
    s.leader(tx2 - 5, ty2 - 48, tx2 - 52, ty2 - 34, "18 x 23 SLOT", align="end")
    s.leader(tx2 - 6, ty2, tx2 - 52, ty2 + 4, "26 DIA. HOLE", align="end")
    s.leader(tx2 - tp_w / 2, ty2 + 52, tx2 - 52, ty2 + 42, "75 x 8 M.S. FLAT", align="end")
    s.view_title(tx2, ty2 + tp_h / 2 + 30, "FIG. - 2 : TIE PIECE FOR D.P. CROSS ARM")

    # --- CENTER: FIG.-3 D.P. CROSS BRACING ASSEMBLY ---
    cx3, cy3 = 755, 130
    sc_b = 0.095  # 1800 -> 171 px, 2800 -> 266 px
    bw = 1800 * sc_b  # 171 px
    bh = 2800 * sc_b  # 266 px
    for sign in (-1, 1):
        px = cx3 + sign * (bw / 2)
        s.rect(px - 5, cy3 - 26, 10, bh + 58, cls="outline", fill="#e2e8f0")
    s.rect(cx3 - bw / 2 - 18, cy3, bw + 36, 9, cls="outline", fill="#cbd5e1")
    s.rect(cx3 - bw / 2 - 18, cy3 + bh, bw + 36, 9, cls="outline", fill="#cbd5e1")
    s.line(cx3 - bw / 2, cy3 + 4.5, cx3 + bw / 2, cy3 + bh + 4.5, cls="outline-bold")
    s.line(cx3 + bw / 2, cy3 + 4.5, cx3 - bw / 2, cy3 + bh + 4.5, cls="outline-bold")
    s.callout_circle(cx3, cy3 - 34, "1", r=10)
    s.line(cx3, cy3 - 24, cx3, cy3, cls="dim-line")
    s.callout_circle(cx3 + 6, cy3 + 46, "2", r=10)
    s.dim_v(cx3 - bw / 2 - 18, cy3 + 4.5, cy3 + bh + 4.5, "2800", side="left", offset=24)
    s.dim_h(cx3 - bw / 2, cx3 + bw / 2, cy3 + bh + 32, "1800", side="bottom", offset=16)
    # Rail orientation icons below Fig 3
    draw_rail_profile(s, cx3 - bw / 2, cy3 + bh + 72, 22, 18, 10, rotate=90, cls="outline")
    draw_rail_profile(s, cx3 + bw / 2, cy3 + bh + 72, 22, 18, 10, rotate=-90, cls="outline")
    s.text(cx3 - bw / 2 - 22, cy3 + bh + 76, "B", size=9.5, anchor="end")
    s.text(cx3 - bw / 2, cy3 + bh + 92, "A", size=9.5, anchor="middle")
    s.view_title(cx3, cy3 + bh + 114, "FIG. - 3 : D.P. CROSS BRACING (L - 65 x 65 x 6)")

    # --- CENTER BOTTOM: RAIL TABLE ---
    s.draw_table(
        625, 575,
        [68, 70, 74, 74],
        ["LBS/YD", "KGS/M", "A (MM)", "B (MM)"],
        [
            ["75", "37.13", "128.59", "122.24"],
            ["80", "39.68", "133.35", "127.00"],
            ["85", "42.16", "138.11", "131.76"],
            ["90", "44.61", "142.88", "136.53"],
            ["95", "47.13 *", "147.64", "141.29"],
            ["100", "49.61", "152.40 *", "146.05"],
            ["105", "51.89 *", "156.00", "136.00"],
        ],
        title="NOMINAL WEIGHT OF RAIL",
        font_size=9.5,
        aligns=["middle"] * 4,
    )

    # --- RIGHT TOP: 1. HORIZONTAL BRACING (L-65x65x6) ---
    hx1, hy1 = 1235, 165
    hb_l = 420
    s.rect(hx1 - hb_l / 2, hy1, hb_l, 22, cls="outline", fill="#e2e8f0")
    s.line(hx1 - hb_l / 2, hy1 + 4, hx1 + hb_l / 2, hy1 + 4, cls="thin")
    # Slots at 30 from end and A+89 pairs
    s.rect(hx1 - hb_l / 2 + 12, hy1 + 9, 10, 6, cls="outline", fill="#ffffff", rx=3)
    s.rect(hx1 - hb_l / 2 + 64, hy1 + 9, 10, 6, cls="outline", fill="#ffffff", rx=3)
    s.rect(hx1 + hb_l / 2 - 74, hy1 + 9, 10, 6, cls="outline", fill="#ffffff", rx=3)
    s.rect(hx1 + hb_l / 2 - 22, hy1 + 9, 10, 6, cls="outline", fill="#ffffff", rx=3)
    # 18 dia holes for diagonal brace
    s.circle(hx1 - hb_l / 2 + 46, hy1 + 12, 3, cls="outline", fill="#ffffff")
    s.circle(hx1 + hb_l / 2 - 46, hy1 + 12, 3, cls="outline", fill="#ffffff")

    s.dim_h(hx1 - hb_l / 2, hx1 + hb_l / 2, hy1, "A + 1949", side="top", offset=34)
    s.dim_h(hx1 - hb_l / 2, hx1 - hb_l / 2 + 17, hy1, "30", side="top", offset=14)
    s.dim_h(hx1 - hb_l / 2 + 17, hx1 - hb_l / 2 + 69, hy1, "A + 89", side="top", offset=14)
    s.dim_h(hx1 + hb_l / 2 - 69, hx1 + hb_l / 2 - 17, hy1, "A + 89", side="top", offset=14)
    s.dim_h(hx1 + hb_l / 2 - 17, hx1 + hb_l / 2, hy1, "30", side="top", offset=14)
    s.leader(hx1 - hb_l / 2 + 69, hy1 + 15, hx1 - 45, hy1 + 52, "18 x 25 SLOTS", align="end")
    s.leader(hx1 + hb_l / 2 - 46, hy1 + 15, hx1 + 25, hy1 + 52, "18 DIA. HOLES")
    # Angle section icon
    s.poly([(hx1 + hb_l / 2 + 26, hy1), (hx1 + hb_l / 2 + 46, hy1), (hx1 + hb_l / 2 + 46, hy1 + 4), (hx1 + hb_l / 2 + 30, hy1 + 4), (hx1 + hb_l / 2 + 30, hy1 + 20), (hx1 + hb_l / 2 + 26, hy1 + 20)], cls="outline", fill="#334155")
    s.view_title(hx1, hy1 + 92, "1. HORIZONTAL BRACING (L - 65 x 65 x 6)")

    # --- RIGHT MIDDLE: 2. CROSS BRACING (L-65x65x6) ---
    cx_cb, cy_cb = 1235, 430
    cb_l = 460
    s.rect(cx_cb - cb_l / 2, cy_cb, cb_l, 22, cls="outline", fill="#e2e8f0")
    # Notched back flange (30 + 60 = 90 mm from each end)
    s.line(cx_cb - cb_l / 2 + 42, cy_cb + 4, cx_cb + cb_l / 2 - 42, cy_cb + 4, cls="thin")
    s.line(cx_cb - cb_l / 2 + 42, cy_cb, cx_cb - cb_l / 2 + 42, cy_cb + 4, cls="thin")
    s.line(cx_cb + cb_l / 2 - 42, cy_cb, cx_cb + cb_l / 2 - 42, cy_cb + 4, cls="thin")
    for sx in (cx_cb - cb_l / 2 + 15, cx_cb, cx_cb + cb_l / 2 - 15):
        s.rect(sx - 6, cy_cb + 9, 12, 6, cls="outline", fill="#ffffff", rx=3)
        s.centerline_cross(sx, cy_cb + 12, 10, 14)

    s.dim_h(cx_cb - cb_l / 2, cx_cb, cy_cb, "1635", side="top", offset=34)
    s.dim_h(cx_cb, cx_cb + cb_l / 2, cy_cb, "1635", side="top", offset=34)
    s.dim_h(cx_cb - cb_l / 2, cx_cb - cb_l / 2 + 15, cy_cb, "30", side="top", offset=14)
    s.dim_h(cx_cb - cb_l / 2 + 15, cx_cb - cb_l / 2 + 42, cy_cb, "60", side="top", offset=14)
    s.dim_h(cx_cb + cb_l / 2 - 42, cx_cb + cb_l / 2 - 15, cy_cb, "60", side="top", offset=14)
    s.dim_h(cx_cb + cb_l / 2 - 15, cx_cb + cb_l / 2, cy_cb, "30", side="top", offset=14)
    s.leader(cx_cb, cy_cb + 15, cx_cb - 24, cy_cb + 56, "18 x 25 SLOTS", align="end")
    s.poly([(cx_cb + cb_l / 2 + 26, cy_cb), (cx_cb + cb_l / 2 + 46, cy_cb), (cx_cb + cb_l / 2 + 46, cy_cb + 4), (cx_cb + cb_l / 2 + 30, cy_cb + 4), (cx_cb + cb_l / 2 + 30, cy_cb + 20), (cx_cb + cb_l / 2 + 26, cy_cb + 20)], cls="outline", fill="#334155")
    s.view_title(cx_cb, cy_cb + 92, "2. CROSS BRACING (L - 65 x 65 x 6)")

    # --- NOTES & FLAG BOX (Bottom Left) ---
    ny_end = s.draw_notes(60, 620, 520, "NOTES:", [
        "1. ALL DIMENSIONS ARE IN M.M.",
        "2. THIS DRAWING REPRODUCED FROM DRAWING NO. RE/HT/31 DATED 29.9.82, WITH REVISION.",
        "3. THIS DRG. HAS REFERENCE TO DRG. NO. RE/HT/57 DTD. 24/7/90.",
        "4. (* CORRECTED VALUES IN RAIL TABLE VERIFIED AGAINST RE/HT/30 & RE/HT/50/1)."
    ], font_size=10.0)
    s.draw_flag_box(60, max(ny_end + 10, 770), 535, flags)

    s.draw_title_block(w=440, h=175)
    s.save("SVG/030_RE-HT-31.svg")

    save_json(30, {
        "page": 30,
        "index_sl": "30",
        "drg_no": "RE/HT/31",
        "title": "DETAILS OF FITTINGS OF RAIL D.P. STRUCTURE FOR 33 KV LINE.",
        "index_title": "M.S. Fittings for Rail Pole D.P.",
        "scale": "N.T.S.",
        "units": "mm",
        "date": "25.7.90",
        "reproduced_from": "RE/HT/31 DATED 29.9.82 WITH REVISION",
        "source_jpg": "JPEG/Microsoft Word - drawing._038.jpg",
        "svg_file": "SVG/030_RE-HT-31.svg",
        "bom_type": "Derived",
        "bom_items": [
            {"mark_no": "Fig.1", "item_name": "D.P. Cross Arm", "specification": "ISMC 100 x 50 mm, 3750 mm long (75+1800+1800+75), 3x 18 mm web holes, 4x 22 mm flange holes (A+40 pairs at 1800 c/c)", "material": "Mild Steel", "qty": "1", "unit": "No.", "ref_drg": "RE/HT/31", "bom_source": "Derived from Drawing"},
            {"mark_no": "Fig.2", "item_name": "Tie Piece for D.P. Cross Arm", "specification": "75 x 8 mm M.S. flat, B+100 mm long (25, B/2+25, B/2+25, 25), 1x 26 mm dia hole, 2x 18x23 mm slots", "material": "Mild Steel", "qty": "2", "unit": "Nos.", "ref_drg": "RE/HT/31", "bom_source": "Derived from Drawing"},
            {"mark_no": "Fig.3-1", "item_name": "Horizontal Bracing", "specification": "ISA 65 x 65 x 6 mm, A+1949 mm long (30, A+89, 1800 c/c poles), 18x25 slots & 18 mm holes", "material": "Mild Steel", "qty": "2", "unit": "Nos.", "ref_drg": "RE/HT/31", "bom_source": "Derived from Drawing"},
            {"mark_no": "Fig.3-2", "item_name": "Cross Bracing (Diagonal)", "specification": "ISA 65 x 65 x 6 mm, 3270 mm long (1635+1635), 90 mm end leg notch (30+60), 3x 18x25 slots", "material": "Mild Steel", "qty": "2", "unit": "Nos.", "ref_drg": "RE/HT/31", "bom_source": "Derived from Drawing"}
        ],
        "inconsistencies": flags,
        "notes": ["Reference: Drg. No. RE/HT/57 dtd. 24/7/90. Reproduced from RE/HT/31 dt. 29.9.82."]
    })


# ==============================================================================
# PAGE 31 : RE/HT/36 - Horn Gap Fuse for Transformer Protection (Landscape)
# ==============================================================================
def gen_page_031() -> None:
    flags = [
        {
            "id": "INC-031-1",
            "category": "Clearance Table Error / Missing Cell",
            "severity": "High",
            "summary": "In 33 kV row, 'A' omits inch mark ('14'), and 'B' prints smudged '21\"' (or '31\"'). Since (B - A)/2 = 8\" horn-to-insulator offset holds for both 6/11 kV (24-8=16) and 66 kV (36-20=16), 33 kV with A=14\" requires B = 30\" (21\" is physically impossible as horns collide with insulator sheds; 31\" is marginally oversized). 66 kV column 'D' (rod dia) is blank.",
            "printed": "33 kV: A=14, B=21\"/31\"; 66 kV: D=[blank]",
            "corrected": "33 kV: A=14\", B=30\" (geom. consistent, or 31\" if rounded); 66 kV D unstated (typically 3/8\" or 1/2\").",
            "action_in_svg": "Highlighted 33 kV B='30\" *' (printed 21\"/31\") and blank 66 kV D in table."
        },
        {
            "id": "INC-031-2",
            "category": "Material Contradiction & Spelling",
            "severity": "High",
            "summary": "Clamp Mark (1) top callout states '3/32\" THICK M.S. SHEET GAV.' (typo for GALV.), contradicting title directly below it: 'DETAIL OF CLAMP MARK-(1) METERIAL BRASS' (typo for MATERIAL). Also screw is labeled '6\" S.W.G. BRASS SCREW' (erroneous inch mark on S.W.G. gauge #6).",
            "printed": "3/32\" THICK M.S. SHEET GAV. vs METERIAL BRASS; 6\" S.W.G.",
            "corrected": "MATERIAL BRASS / GALV. M.S. SHEET (ambiguous clamp body vs brass #6 S.W.G. screw); 6 S.W.G.",
            "action_in_svg": "Corrected spelling ('MATERIAL', 'GALV.', '6 S.W.G.') and flagged material conflict."
        },
        {
            "id": "INC-031-3",
            "category": "Missing Units & Blank Sign-off",
            "severity": "Medium",
            "summary": "General units note ('ALL DIMENSIONS ARE IN INCHES.') is omitted on the sheet; Mark (2) screw omits inch mark on '1/4 DIA x 5/8 LONG'; DRAWN BY / CHECKED BY / D.E(TECH) fields are blank.",
            "printed": "Units omitted; 1/4 DIA x 5/8 LONG",
            "corrected": "Added ALL DIMENSIONS ARE IN INCHES. and inch marks on 1/4\" DIA x 5/8\" LONG.",
            "action_in_svg": "Added imperial units note and standardized screw callout."
        }
    ]

    s = CadSheet(
        page_no=31,
        drg_no="RE/HT/36",
        title="HORN GAP FUSE FOR TRANSFORMER PROTECTION",
        scale="N.T.S.",
        date="25.7.90",
        units="ALL DIMENSIONS ARE IN INCHES.",
        orientation="landscape",
        dept="R.E. (H.Q.)",
        reproduced_from="THIS DRG. REPRODUCED FROM DRG. NO. RE/HT/36 DT. 12.12.73 WITH REVISIONS."
    )

    # --- TOP LEFT: GENERAL ARRANGEMENT OF HORN GAP FUSE ---
    gx, gy = 310, 325
    # Cross arm
    s.rect(gx - 155, gy + 12, 310, 12, cls="outline", fill="#e2e8f0")
    for sign in (-1, 1):
        ix = gx + sign * 105
        s.draw_pin_insulator(ix, gy - 82, w=48, h=86, sheds=2)
        s.line(ix, gy - 82, ix, gy + 36, cls="center")
        # Line wire outboard
        s.line(ix + sign * 12, gy - 76, ix + sign * 65, gy - 76, cls="outline-bold")
        # Diverging horn rod
        s.path(
            f"M {ix + sign * 8:.2f},{gy - 76:.2f} "
            f"Q {ix - sign * 32:.2f},{gy - 96:.2f} {ix - sign * 30:.2f},{gy - 135:.2f} "
            f"L {ix + sign * 40:.2f},{gy - 220:.2f}",
            cls="outline-bold"
        )
    # Clearance dims A, B, C, D
    s.dim_h(gx - 75, gx + 75, gy - 115, "A", side="top", offset=10)
    s.dim_h(gx - 105, gx + 105, gy + 24, "B", side="bottom", offset=24)
    s.dim_v(gx - 10, gy - 220, gy - 76, "C", side="left", offset=10, ext_x1=gx - 65, ext_x2=gx - 75)
    s.leader(gx - 95, gy - 190, gx - 125, gy - 220, "D (HORN ROD DIA.)", align="end")
    s.view_title(gx, gy + 72, "HORN GAP FUSE ASSEMBLY")

    # --- MIDDLE LEFT: DETAIL OF CLAMP MARK (1) ---
    cx1, cy1 = 290, 505
    # Side view of clamp strap + 6 S.W.G. screw
    s.rect(cx1 - 75, cy1 - 12, 165, 24, cls="outline", fill="#f8fafc", rx=10)
    s.circle(cx1 - 45, cy1, 10, cls="hidden")
    s.circle(cx1 + 65, cy1, 10, cls="hidden")
    # Screw on left
    s.rect(cx1 - 112, cy1 - 5, 37, 10, cls="outline", fill="#cbd5e1")
    s.path(f"M {cx1 - 112},{cy1 - 12} A 12,12 0 0 0 {cx1 - 112},{cy1 + 12} Z", cls="outline", fill="#e2e8f0")
    s.leader(cx1 - 120, cy1 - 8, cx1 - 150, cy1 - 36, "6 S.W.G. BRASS SCREW", align="end", flag=True)
    s.leader(cx1 + 10, cy1 - 12, cx1 + 35, cy1 - 38, "3/32\" THICK M.S. SHEET GALV. (CONFLICT)", flag=True)

    # Plan view of clamp Mark (1) below
    py1 = cy1 + 68
    s.path(f"M {cx1 - 60},{py1 - 42} A 55,55 0 0 1 {cx1 - 60},{py1 + 42}", cls="outline")
    s.path(f"M {cx1 + 60},{py1 - 42} A 55,55 0 0 0 {cx1 + 60},{py1 + 42}", cls="outline")
    s.rect(cx1 - 75, py1 - 10, 165, 20, cls="outline", fill="#f8fafc")
    s.rect(cx1 - 112, py1 - 5, 37, 10, cls="outline", fill="#cbd5e1")
    s.path(f"M {cx1 - 112},{py1 - 12} A 12,12 0 0 0 {cx1 - 112},{py1 + 12} Z", cls="outline", fill="#e2e8f0")
    s.callout_circle(cx1 + 12, py1 + 44, "1", r=10)
    s.view_title(cx1, py1 + 66, "DETAIL OF CLAMP MARK-(1) — MATERIAL: BRASS / GALV. M.S. (FLAGGED)")

    # --- BOTTOM LEFT: HORN GAP CLEARANCE TABLE ---
    s.draw_table(
        115, 705,
        [105, 75, 95, 75, 95],
        ["VOLTAGE", "A", "B", "C", "D"],
        [
            ["6 & 11 KV.", '8"', '24"', '15"', '3/8" DIA'],
            ["33 KV.", '14" *', '30" * (21"/31"?)', '24"', '3/8" DIA'],
            ["66 KV.", '20"', '36"', '30"', "- *"],
        ],
        title="HORN GAP CLEARANCE & ROD TABLE",
        font_size=10.0,
        aligns=["middle"] * 5,
    )

    # --- RIGHT: ENLARGED INSULATOR HEAD, P.G. CLAMP & DETAIL OF MARK (2) ---
    rx, ry_p = 1040, 235
    # Plan view of insulator neck & U-clamp + P.G. Clamp
    s.circle(rx, ry_p, 84, cls="outline", fill="#f8fafc")
    s.circle(rx, ry_p, 74, cls="outline", fill="#ffffff")
    # Upper U-clamp going to P.G. Clamp (left) and Horn Rod (right)
    s.path(
        f"M {rx - 220},{ry_p - 40} L {rx - 105},{ry_p - 40} "
        f"Q {rx - 80},{ry_p - 40} {rx - 75},{ry_p - 15} "
        f"A 78,78 0 0 1 {rx + 75},{ry_p - 15} "
        f"Q {rx + 80},{ry_p - 40} {rx + 105},{ry_p - 40} L {rx + 145},{ry_p - 40}",
        cls="outline-bold"
    )
    # Lower U-clamp
    s.path(
        f"M {rx - 105},{ry_p + 28} Q {rx - 80},{ry_p + 28} {rx - 75},{ry_p + 8} "
        f"A 78,78 0 0 0 {rx + 75},{ry_p + 8} "
        f"Q {rx + 80},{ry_p + 28} {rx + 105},{ry_p + 28}",
        cls="outline-bold"
    )
    for sign in (-1, 1):
        bx = rx + sign * 92
        s.rect(bx - 3, ry_p - 48, 6, 86, cls="outline", fill="#cbd5e1")
        s.draw_hex_nut(bx, ry_p + 38, 12, 7)

    # P.G. Clamp on left
    s.rect(rx - 320, ry_p - 48, 100, 32, cls="outline", fill="#e2e8f0")
    s.rect(rx - 340, ry_p - 16, 125, 10, cls="outline", fill="#cbd5e1")
    for px_c in (rx - 295, rx - 245):
        s.centerline_cross(px_c, ry_p - 32, 8, 8)
    s.leader(rx - 280, ry_p - 48, rx - 295, ry_p - 95, "P.G. CLAMP")

    # Sweeping Horn Rod up to Mark (2)
    s.path(
        f"M {rx + 145},{ry_p - 40} Q {rx + 165},{ry_p - 40} {rx + 178},{ry_p - 65} "
        f"L {rx + 250},{ry_p - 180}",
        cls="outline-bold"
    )
    s.leader(rx + 135, ry_p - 42, rx + 125, ry_p - 95, '3/8" φ HORN ROD', align="end")

    # Elevation of insulator top shed below plan (y=585)
    ey_i = 605
    s.line(rx, ry_p - 110, rx, ey_i + 45, cls="center")
    # Top porcelain shed dome
    s.path(
        f"M {rx - 220},{ey_i + 30} C {rx - 220},{ey_i - 40} {rx - 140},{ey_i - 65} {rx - 80},{ey_i - 65} "
        f"L {rx + 80},{ey_i - 65} C {rx + 140},{ey_i - 65} {rx + 220},{ey_i - 40} {rx + 220},{ey_i + 30} Z",
        cls="outline", fill="#f8fafc"
    )
    # Neck groove & Mark 1 clamp
    s.rect(rx - 80, ey_i - 84, 160, 19, cls="outline", fill="#e2e8f0")
    s.rect(rx - 300, ey_i - 78, 415, 10, cls="outline", fill="#ffffff")
    s.callout_circle(rx - 145, ey_i - 102, "1", r=10)
    # Horn sweeping upward on right
    s.path(
        f"M {rx + 115},{ey_i - 73} Q {rx + 260},{ey_i - 73} {rx + 310},{ey_i - 220} "
        f"Q {rx + 340},{ey_i - 340} {rx + 260},{ey_i - 490}",
        cls="outline-bold"
    )
    # Mark (2) boss on upper horn
    s.circle(rx + 305, ey_i - 410, 16, cls="outline", fill="#e2e8f0")
    s.callout_circle(rx + 346, ey_i - 425, "2", r=10)

    # DETAIL OF MARK (2) inset
    mx2, my2 = rx + 215, 360
    s.rect(mx2 - 5, my2 - 22, 10, 44, cls="outline", fill="#cbd5e1")
    s.draw_hex_nut(mx2, my2 - 14, 18, 8)
    s.draw_hex_nut(mx2, my2 + 12, 18, 8)
    s.rect(mx2 - 22, my2 - 3, 44, 6, cls="outline", fill="#e2e8f0")
    s.line(mx2, my2 - 2, mx2 + 88, my2 - 2, cls="outline-bold")
    s.circle(mx2, my2 + 52, 14, cls="outline", fill="#f8fafc")
    s.circle(mx2, my2 + 52, 8, cls="outline", fill="#ffffff")
    s.line(mx2 + 8, my2 + 52, mx2 + 84, my2 + 52, cls="outline-bold")
    s.leader(mx2 + 8, my2 - 14, mx2 + 42, my2 - 54, ['1/4" DIA x 5/8" LONG', "MACHINE SCREW, NUT", "WITH ONE WASHER"])
    s.leader(mx2 + 58, my2 - 2, mx2 + 48, my2 + 24, "FUSE WIRE")
    s.view_title(mx2 + 18, my2 + 86, "DETAIL OF MARK (2)")

    # --- NOTES & FLAG BOX (Bottom) ---
    s.draw_notes(575, 725, 515, "NOTES:", [
        "1. ALL DIMENSIONS ARE IN INCHES.",
        "2. HORN GAP ROD: 3/8\" DIA COPPER / G.I. ROD WITH MARK (2) FUSE TERMINAL BOSS.",
        "3. P.G. CLAMP CONNECTS INCOMING LINE TO 3/8\" DIA LEAD AROUND INSULATOR NECK.",
        "4. (* CORRECTED / FLAGGED TABLE & CLAMP MATERIAL ANOMALIES IN AUDIT BOX)."
    ], font_size=9.5)
    s.draw_flag_box(55, 865, 1035, flags)

    s.draw_title_block(w=440, h=175)
    s.save("SVG/031_RE-HT-36.svg")

    save_json(31, {
        "page": 31,
        "index_sl": "31",
        "drg_no": "RE/HT/36",
        "title": "HORN GAP FUSE FOR TRANSFORMER PROTECTION",
        "index_title": "Horn Gap Fuse for Transformer Protection",
        "scale": "N.T.S.",
        "units": "inch",
        "date": "25.7.90",
        "reproduced_from": "RE/HT/36 DT. 12.12.73 WITH REVISIONS",
        "source_jpg": "JPEG/Microsoft Word - drawing._037.jpg",
        "svg_file": "SVG/031_RE-HT-36.svg",
        "bom_type": "Derived",
        "bom_items": [
            {"mark_no": "Horn Rod", "item_name": "Horn Gap Rod (3/8\" dia)", "specification": "3/8\" dia rod; 6&11 kV (A=8\", B=24\", C=15\"), 33 kV (A=14\", B=30\"*, C=24\"), 66 kV (A=20\", B=36\", C=30\")", "material": "Copper / G.I.", "qty": "2", "unit": "Nos./Phase", "ref_drg": "RE/HT/36", "bom_source": "Derived from Drawing"},
            {"mark_no": "1", "item_name": "Clamp Mark (1) & Screw", "specification": "3/32\" thick strap with #6 S.W.G. brass screw (note: sheet conflicts between Galv. M.S. Sheet and Brass)", "material": "Brass / Galv. M.S. (Conflict)", "qty": "2", "unit": "Nos./Phase", "ref_drg": "RE/HT/36", "bom_source": "Derived from Drawing"},
            {"mark_no": "2", "item_name": "Fuse Terminal Boss Mark (2) & Screw", "specification": "1/4\" dia x 5/8\" long machine screw, nut with one washer for fuse wire", "material": "Brass", "qty": "2", "unit": "Sets/Phase", "ref_drg": "RE/HT/36", "bom_source": "Derived from Drawing"},
            {"mark_no": "P.G. Clamp", "item_name": "Parallel Groove (P.G.) Clamp", "specification": "2-bolt P.G. clamp connecting line conductor to 3/8\" horn lead", "material": "Aluminium / M.S.", "qty": "1", "unit": "No./Phase", "ref_drg": "RE/HT/36", "bom_source": "Derived from Drawing"},
            {"mark_no": "Insulator", "item_name": "H.T. Pin Insulator & U-Clamp", "specification": "2-shed H.T. pin insulator with 2-bolt neck U-clamp", "material": "Porcelain / Galv. M.S.", "qty": "2", "unit": "Nos./Phase", "ref_drg": "RE/HT/36", "bom_source": "Derived from Drawing"}
        ],
        "inconsistencies": flags,
        "notes": ["Reproduced from Drg. No. RE/HT/36 dt. 12.12.73 with revisions."]
    })


def main() -> None:
    for fn in (gen_page_026, gen_page_027, gen_page_028, gen_page_029, gen_page_030, gen_page_031):
        fn()
    print("Generated SVGs and JSONs for Pages 26 to 31 successfully.")


if __name__ == "__main__":
    main()
