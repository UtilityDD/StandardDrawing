"""
Shared Parametric CAD-SVG Engineering Drawing Toolkit
For WBSEDCL / WBSEB Standard Rural Electrification Drawings.
"""

from __future__ import annotations
import math
import os
import textwrap
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape


def fmt_num(val: float) -> str:
    return f"{val:.2f}".rstrip("0").rstrip(".") if "." in f"{val:.2f}" else str(val)


class CadSheet:
    def __init__(
        self,
        page_no: int | str,
        drg_no: str,
        title: str,
        scale: str = "N.T.S.",
        date: str = "",
        units: str = "ALL DIMENSIONS ARE IN MM.",
        orientation: str = "landscape",
        dept: str = "R.E. (H.Q.)",
        contractor: str = "M/S. NORTH EASTERN CABLES & CONDUCTORS PVT. LTD., A.T. ROAD, JORHAT (ASSAM)",
        reproduced_from: str = "",
        revision: str = "",
        drawn_by: str = "-",
        checked_by: str = "-",
        approved_by: str = "-",
    ):
        self.page_no = str(page_no)
        self.drg_no = drg_no
        self.title = title
        self.scale = scale
        self.date = date
        self.units = units
        self.orientation = orientation.lower()
        self.dept = dept
        self.contractor = contractor
        self.reproduced_from = reproduced_from
        self.revision = revision
        self.drawn_by = drawn_by
        self.checked_by = checked_by
        self.approved_by = approved_by

        if self.orientation == "portrait":
            self.W, self.H = 1131, 1600
        else:
            self.W, self.H = 1600, 1131

        self.margin = 28
        self.inner_margin = 36
        self.x0 = self.inner_margin
        self.y0 = self.inner_margin
        self.x1 = self.W - self.inner_margin
        self.y1 = self.H - self.inner_margin

        self.elements: list[str] = []
        self._build_chrome()

    def add(self, svg_snippet: str) -> None:
        self.elements.append(svg_snippet)

    def _build_chrome(self) -> None:
        # Outer white sheet background
        self.add(f'<rect x="0" y="0" width="{self.W}" height="{self.H}" fill="#ffffff"/>')
        # Page number in top-right outside border
        self.add(
            f'<text x="{self.W - self.margin}" y="20" text-anchor="end" '
            f'font-family="Segoe UI, Arial, sans-serif" font-size="13" font-weight="700" fill="#1e293b">'
            f'PAGE {escape(self.page_no)}</text>'
        )
        # Double engineering border
        m = self.margin
        im = self.inner_margin
        self.add(
            f'<rect x="{m}" y="{m}" width="{self.W - 2*m}" height="{self.H - 2*m}" '
            f'fill="none" stroke="#0f172a" stroke-width="2.2"/>'
        )
        self.add(
            f'<rect x="{im}" y="{im}" width="{self.W - 2*im}" height="{self.H - 2*im}" '
            f'fill="none" stroke="#0f172a" stroke-width="1.0"/>'
        )
        # Corner alignment ticks / zone markers
        mid_x = self.W / 2
        mid_y = self.H / 2
        self.add(f'<line x1="{mid_x}" y1="{m}" x2="{mid_x}" y2="{im}" stroke="#0f172a" stroke-width="1"/>')
        self.add(f'<line x1="{mid_x}" y1="{self.H - im}" x2="{mid_x}" y2="{self.H - m}" stroke="#0f172a" stroke-width="1"/>')
        self.add(f'<line x1="{m}" y1="{mid_y}" x2="{im}" y2="{mid_y}" stroke="#0f172a" stroke-width="1"/>')
        self.add(f'<line x1="{self.W - im}" y1="{mid_y}" x2="{self.W - m}" y2="{mid_y}" stroke="#0f172a" stroke-width="1"/>')

    # --- Basic Primitives ---
    def line(self, x1: float, y1: float, x2: float, y2: float, cls: str = "outline", style: str = "") -> None:
        st = f' style="{style}"' if style else ""
        self.add(f'<line x1="{fmt_num(x1)}" y1="{fmt_num(y1)}" x2="{fmt_num(x2)}" y2="{fmt_num(y2)}" class="{cls}"{st}/>')

    def rect(self, x: float, y: float, w: float, h: float, cls: str = "outline", fill: str = "none", rx: float = 0) -> None:
        rx_attr = f' rx="{fmt_num(rx)}"' if rx else ""
        self.add(f'<rect x="{fmt_num(x)}" y="{fmt_num(y)}" width="{fmt_num(w)}" height="{fmt_num(h)}" class="{cls}" fill="{fill}"{rx_attr}/>')

    def circle(self, cx: float, cy: float, r: float, cls: str = "outline", fill: str = "none") -> None:
        self.add(f'<circle cx="{fmt_num(cx)}" cy="{fmt_num(cy)}" r="{fmt_num(r)}" class="{cls}" fill="{fill}"/>')

    def poly(self, pts: list[tuple[float, float]], cls: str = "outline", fill: str = "none", closed: bool = True) -> None:
        pstr = " ".join(f"{fmt_num(x)},{fmt_num(y)}" for x, y in pts)
        tag = "polygon" if closed else "polyline"
        self.add(f'<{tag} points="{pstr}" class="{cls}" fill="{fill}"/>')

    def path(self, d: str, cls: str = "outline", fill: str = "none", style: str = "") -> None:
        st = f' style="{style}"' if style else ""
        self.add(f'<path d="{d}" class="{cls}" fill="{fill}"{st}/>')

    def text(
        self,
        x: float,
        y: float,
        content: str,
        size: float = 12,
        anchor: str = "start",
        weight: str = "normal",
        fill: str = "#0f172a",
        rotate: float = 0,
        cls: str = "",
        underline: bool = False,
    ) -> None:
        rot = f' transform="rotate({fmt_num(rotate)} {fmt_num(x)} {fmt_num(y)})"' if rotate else ""
        dec = ' text-decoration="underline"' if underline else ""
        c_attr = f' class="{cls}"' if cls else ""
        self.add(
            f'<text x="{fmt_num(x)}" y="{fmt_num(y)}" text-anchor="{anchor}" '
            f'font-family="Segoe UI, Arial, sans-serif" font-size="{fmt_num(size)}" '
            f'font-weight="{weight}" fill="{fill}"{dec}{rot}{c_attr}>{escape(str(content))}</text>'
        )

    def centerline_cross(self, cx: float, cy: float, rx: float, ry: float | None = None) -> None:
        if ry is None:
            ry = rx
        self.line(cx - rx, cy, cx + rx, cy, cls="center")
        self.line(cx, cy - ry, cx, cy + ry, cls="center")

    def view_title(self, x: float, y: float, title: str, scale: str = "") -> None:
        self.text(x, y, title, size=13, anchor="middle", weight="700", underline=True)
        if scale:
            self.text(x, y + 16, f"SCALE : {scale}", size=10.5, anchor="middle", weight="600", fill="#334155")

    # --- Dimensioning ---
    def dim_h(
        self,
        x1: float,
        x2: float,
        y: float,
        label: str,
        side: str = "top",
        offset: float = 28,
        flag: bool = False,
        ext_y1: float | None = None,
        ext_y2: float | None = None,
    ) -> None:
        if x2 < x1:
            x1, x2 = x2, x1
        dy = y - offset if side == "top" else y + offset
        gap = -4 if side == "top" else 4
        over = -6 if side == "top" else 6
        y_start1 = (ext_y1 if ext_y1 is not None else y) + gap
        y_start2 = (ext_y2 if ext_y2 is not None else y) + gap
        self.line(x1, y_start1, x1, dy + over, cls="ext-line")
        self.line(x2, y_start2, x2, dy + over, cls="ext-line")

        m_start = "url(#arrow-flag-start)" if flag else "url(#arrow-start)"
        m_end = "url(#arrow-flag-end)" if flag else "url(#arrow-end)"
        cls = "dim-flag" if flag else "dim-line"
        self.add(
            f'<line x1="{fmt_num(x1)}" y1="{fmt_num(dy)}" x2="{fmt_num(x2)}" y2="{fmt_num(dy)}" '
            f'class="{cls}" marker-start="{m_start}" marker-end="{m_end}"/>'
        )
        tx = (x1 + x2) / 2
        ty = dy - 4 if side == "top" else dy + 12
        if abs(x2 - x1) < 36:
            # Place outside or compact
            ty = dy - 5 if side == "top" else dy + 13
        t_cls = "dim-text-flag" if flag else "dim-text"
        self.text(tx, ty, label, size=11, anchor="middle", weight="700" if flag else "600", cls=t_cls)

    def dim_v(
        self,
        x: float,
        y1: float,
        y2: float,
        label: str,
        side: str = "left",
        offset: float = 28,
        flag: bool = False,
        ext_x1: float | None = None,
        ext_x2: float | None = None,
        rotate_text: bool = True,
    ) -> None:
        if y2 < y1:
            y1, y2 = y2, y1
        dx = x - offset if side == "left" else x + offset
        gap = -4 if side == "left" else 4
        over = -6 if side == "left" else 6
        x_start1 = (ext_x1 if ext_x1 is not None else x) + gap
        x_start2 = (ext_x2 if ext_x2 is not None else x) + gap
        self.line(x_start1, y1, dx + over, y1, cls="ext-line")
        self.line(x_start2, y2, dx + over, y2, cls="ext-line")

        m_start = "url(#arrow-flag-start)" if flag else "url(#arrow-start)"
        m_end = "url(#arrow-flag-end)" if flag else "url(#arrow-end)"
        cls = "dim-flag" if flag else "dim-line"
        self.add(
            f'<line x1="{fmt_num(dx)}" y1="{fmt_num(y1)}" x2="{fmt_num(dx)}" y2="{fmt_num(y2)}" '
            f'class="{cls}" marker-start="{m_start}" marker-end="{m_end}"/>'
        )
        ty = (y1 + y2) / 2
        t_cls = "dim-text-flag" if flag else "dim-text"
        if rotate_text:
            tx = dx - 5 if side == "left" else dx + 13
            self.text(tx, ty, label, size=11, anchor="middle", weight="700" if flag else "600", rotate=-90, cls=t_cls)
        else:
            tx = dx - 6 if side == "left" else dx + 6
            anch = "end" if side == "left" else "start"
            self.text(tx, ty + 4, label, size=11, anchor=anch, weight="700" if flag else "600", cls=t_cls)

    def leader(
        self,
        x: float,
        y: float,
        tx: float,
        ty: float,
        lines: list[str] | str,
        align: str | None = None,
        flag: bool = False,
        size: float = 10.5,
    ) -> None:
        if isinstance(lines, str):
            lines = [lines]
        if align is None:
            align = "start" if tx >= x else "end"
        elbow = tx + (18 if align == "start" else -18)
        cls = "dim-flag" if flag else "dim-line"
        m = "url(#leader-flag-arrow)" if flag else "url(#leader-arrow)"
        self.add(
            f'<polyline points="{fmt_num(x)},{fmt_num(y)} {fmt_num(tx)},{fmt_num(ty)} {fmt_num(elbow)},{fmt_num(ty)}" '
            f'class="{cls}" marker-start="{m}"/>'
        )
        text_x = elbow + (4 if align == "start" else -4)
        fill = "#b45309" if flag else "#0f172a"
        weight = "700" if flag else "500"
        for i, ln in enumerate(lines):
            self.text(text_x, ty + 3 + i * (size + 3), ln, size=size, anchor=align, weight=weight, fill=fill)

    def callout_circle(self, cx: float, cy: float, num: str, r: float = 11) -> None:
        self.circle(cx, cy, r, cls="outline", fill="#ffffff")
        self.text(cx, cy + 4, num, size=11, anchor="middle", weight="700")

    # --- Engineering Shapes ---
    def draw_ground_line(self, x1: float, x2: float, y: float, label: bool = True) -> None:
        self.line(x1, y, x2, y, cls="outline-bold")
        step = 14
        x = x1 + 6
        while x < x2 - 6:
            self.line(x, y, x - 6, y + 7, cls="thin")
            self.line(x - 3, y, x - 9, y + 7, cls="thin")
            x += step
        if label:
            self.text(x1 + 4, y - 5, "G.", size=10, weight="700")
            self.text(x2 - 14, y - 5, "L.", size=10, weight="700")

    def draw_break_line(self, x1: float, x2: float, y: float, amp: float = 5) -> None:
        mx = (x1 + x2) / 2
        d = f"M {fmt_num(x1)} {fmt_num(y)} L {fmt_num(mx-6)} {fmt_num(y)} L {fmt_num(mx-2)} {fmt_num(y-amp)} L {fmt_num(mx+2)} {fmt_num(y+amp)} L {fmt_num(mx+6)} {fmt_num(y)} L {fmt_num(x2)} {fmt_num(y)}"
        self.path(d, cls="thin")

    def draw_thread(self, cx: float, y1: float, y2: float, w: float, pitch: float = 4.0) -> None:
        self.rect(cx - w / 2, y1, w, y2 - y1, cls="outline", fill="#ffffff")
        y = y1 + pitch
        while y < y2 - 1:
            self.line(cx - w / 2, y, cx + w / 2, y - 1.5, cls="thin")
            y += pitch

    def draw_hex_nut(self, cx: float, cy: float, w: float, h: float) -> None:
        self.rect(cx - w / 2, cy - h / 2, w, h, cls="outline", fill="#ffffff")
        self.line(cx - w / 4, cy - h / 2, cx - w / 4, cy + h / 2, cls="thin")
        self.line(cx + w / 4, cy - h / 2, cx + w / 4, cy + h / 2, cls="thin")

    def draw_pin_insulator(self, cx: float, y_top: float, w: float = 28, h: float = 34, sheds: int = 2) -> None:
        # Clean porcelain shed profile
        r_neck = w * 0.22
        self.rect(cx - r_neck, y_top, 2 * r_neck, h * 0.22, cls="outline", fill="#e2e8f0")
        sh = (h * 0.65) / max(sheds, 1)
        for i in range(sheds):
            sw = w * (0.85 if i == 0 else 1.0)
            sy = y_top + h * 0.22 + i * sh
            self.rect(cx - sw / 2, sy, sw, sh * 0.72, cls="outline", fill="#f8fafc", rx=4)
        self.line(cx, y_top + h * 0.87, cx, y_top + h, cls="outline-bold")

    def draw_disc_insulator(self, cx: float, y_top: float, n_discs: int = 3, w: float = 30, pitch: float = 16) -> float:
        y = y_top
        for _ in range(n_discs):
            self.line(cx, y, cx, y + 4, cls="outline")
            self.rect(cx - w / 2, y + 4, w, pitch - 6, cls="outline", fill="#f8fafc", rx=5)
            y += pitch
        return y

    # --- Tables & Notes & Flag Box ---
    def draw_table(
        self,
        x: float,
        y: float,
        col_widths: list[float],
        headers: list[str],
        rows: list[list[str]],
        title: str | None = None,
        font_size: float = 10,
        header_size: float = 10,
        pad_x: float = 5,
        pad_y: float = 4,
        aligns: list[str] | None = None,
    ) -> float:
        total_w = sum(col_widths)
        cur_y = y
        if title:
            self.text(x, cur_y - 6, title, size=11.5, weight="700", underline=True)

        # Header row
        wrapped_h = []
        max_h_lines = 1
        for i, htxt in enumerate(headers):
            chars = max(4, int((col_widths[i] - 2 * pad_x) / (header_size * 0.56)))
            wlines = textwrap.wrap(str(htxt), width=chars) or [""]
            wrapped_h.append(wlines)
            max_h_lines = max(max_h_lines, len(wlines))

        hh = max_h_lines * (header_size + 3) + 2 * pad_y
        self.rect(x, cur_y, total_w, hh, cls="outline", fill="#f1f5f9")
        cx = x
        for i, wlines in enumerate(wrapped_h):
            if i > 0:
                self.line(cx, cur_y, cx, cur_y + hh, cls="thin")
            for li, ln in enumerate(wlines):
                self.text(cx + col_widths[i] / 2, cur_y + pad_y + header_size + li * (header_size + 3) - 1, ln, size=header_size, anchor="middle", weight="700")
            cx += col_widths[i]
        cur_y += hh

        # Data rows
        for r_idx, row in enumerate(rows):
            wrapped_c = []
            max_lines = 1
            for i in range(len(col_widths)):
                val = str(row[i]) if i < len(row) else ""
                chars = max(4, int((col_widths[i] - 2 * pad_x) / (font_size * 0.54)))
                wlines = []
                for seg in val.split("\n"):
                    wlines.extend(textwrap.wrap(seg, width=chars) or [""])
                wrapped_c.append(wlines)
                max_lines = max(max_lines, len(wlines))
            rh = max_lines * (font_size + 3) + 2 * pad_y
            bg = "#ffffff" if r_idx % 2 == 0 else "#f8fafc"
            self.rect(x, cur_y, total_w, rh, cls="thin", fill=bg)
            cx = x
            for i, wlines in enumerate(wrapped_c):
                if i > 0:
                    self.line(cx, cur_y, cx, cur_y + rh, cls="thin")
                al = aligns[i] if aligns and i < len(aligns) else ("middle" if col_widths[i] < 95 else "start")
                tx = cx + col_widths[i] / 2 if al == "middle" else (cx + col_widths[i] - pad_x if al == "end" else cx + pad_x)
                for li, ln in enumerate(wlines):
                    self.text(tx, cur_y + pad_y + font_size + li * (font_size + 3) - 1, ln, size=font_size, anchor=al)
                cx += col_widths[i]
            cur_y += rh

        # Outer bold border around whole table
        self.rect(x, y, total_w, cur_y - y, cls="outline", fill="none")
        return cur_y

    def draw_notes(
        self,
        x: float,
        y: float,
        width: float,
        title: str,
        notes: list[str],
        font_size: float = 10.5,
    ) -> float:
        cur_y = y
        self.text(x, cur_y, title, size=11.5, weight="700", underline=True)
        cur_y += 16
        chars = max(20, int(width / (font_size * 0.54)))
        for note in notes:
            wlines = textwrap.wrap(note, width=chars) or [""]
            for ln in wlines:
                self.text(x, cur_y, ln, size=font_size, fill="#1e293b")
                cur_y += font_size + 4
            cur_y += 2
        return cur_y

    def draw_flag_box(self, x: float, y: float, width: float, flags: list[dict], font_size: float = 9.5) -> float:
        if not flags:
            return y
        chars = max(24, int((width - 18) / (font_size * 0.53)))
        lines_blocks: list[list[str]] = []
        for idx, fl in enumerate(flags, 1):
            sev = fl.get("severity", "WARN")
            cat = fl.get("category", "CONSISTENCY")
            msg = f"[{idx}] {sev} ({cat}): {fl.get('summary', '')} (Printed: {fl.get('printed', 'N/A')} -> Corrected: {fl.get('corrected', 'N/A')})"
            lines_blocks.append(textwrap.wrap(msg, width=chars))

        line_h = font_size + 3.0
        total_lines = sum(len(b) for b in lines_blocks)
        h = 26 + total_lines * line_h + len(lines_blocks) * 2.5 + 6
        self.rect(x, y, width, h, cls="dim-flag", fill="#fffbeb", rx=4)
        self.rect(x, y, width, 22, cls="dim-flag", fill="#fef3c7", rx=4)
        self.text(x + 8, y + 15, "CONSISTENCY AUDIT FLAGS (GEOMETRY CORRECTED IN SVG)", size=10.0, weight="700", fill="#92400e")
        cy = y + 35
        for block in lines_blocks:
            for ln in block:
                self.text(x + 8, cy, ln, size=font_size, fill="#78350f")
                cy += line_h
            cy += 2.5
        return y + h

    def draw_title_block(
        self,
        w: float = 420,
        h: float = 175,
        drawn_by: str | None = None,
        checked_by: str | None = None,
        approved_by: str | None = None,
    ) -> tuple[float, float]:
        drawn_by = self.drawn_by if drawn_by is None else drawn_by
        checked_by = self.checked_by if checked_by is None else checked_by
        approved_by = self.approved_by if approved_by is None else approved_by
        x = self.x1 - w
        y = self.y1 - h

        # Units line just above title block
        if self.units:
            self.text(self.x1 - 4, y - 8, self.units, size=10.5, anchor="end", weight="700", underline=True)
        if self.reproduced_from:
            self.text(x - 12, self.y1 - 12, f"NOTE: {self.reproduced_from}", size=9.5, anchor="end", fill="#334155")

        # Main box
        self.rect(x, y, w, h, cls="outline-bold", fill="#ffffff")
        # Row 1: Contractor / Org (34px)
        r1 = 34
        self.line(x, y + r1, x + w, y + r1, cls="outline")
        c_lines = textwrap.wrap(self.contractor, width=54)
        for idx, ln in enumerate(c_lines[:2]):
            self.text(x + w / 2, y + 14 + idx * 13, ln, size=10, anchor="middle", weight="700")

        # Row 2: Dept (20px)
        r2 = r1 + 20
        self.line(x, y + r2, x + w, y + r2, cls="outline")
        self.text(x + w / 2, y + r1 + 14, f"WBSEB / WBSEDCL — {self.dept}", size=10, anchor="middle", weight="700")

        # Row 3: Drawing Title (62px)
        r3 = r2 + 62
        self.line(x, y + r3, x + w, y + r3, cls="outline")
        t_lines = textwrap.wrap(self.title.upper(), width=46)
        start_ty = y + r2 + (22 if len(t_lines) <= 2 else 15)
        for idx, ln in enumerate(t_lines[:3]):
            self.text(x + w / 2, start_ty + idx * 15, ln, size=11.5, anchor="middle", weight="700")

        # Bottom grid: left (62% width) = Drawn/Checked/Approved/Scale, right (38%) = DRG NO / DATE
        split_x = x + w * 0.60
        self.line(split_x, y + r3, split_x, y + h, cls="outline")

        bot_h = h - r3
        row_h = bot_h / 4
        for i in range(1, 4):
            ry = y + r3 + i * row_h
            self.line(x, ry, split_x, ry, cls="thin")

        self.text(x + 6, y + r3 + 11, f"DRAWN BY : {drawn_by}", size=9.5)
        self.text(x + 6, y + r3 + row_h + 11, f"CHECKED BY : {checked_by}", size=9.5)
        self.text(x + 6, y + r3 + 2 * row_h + 11, f"APPROVED BY : {approved_by}", size=9.5)
        self.text(x + 6, y + r3 + 3 * row_h + 11, f"SCALE : {self.scale}", size=9.5, weight="700")

        # Right column: DRG NO (top 65%) and DATE (bottom 35%)
        date_y = y + r3 + bot_h * 0.65
        self.line(split_x, date_y, x + w, date_y, cls="outline")
        self.text(split_x + (x + w - split_x) / 2, y + r3 + 13, "DRG. NO.", size=9.5, anchor="middle", weight="600", fill="#475569")
        self.text(split_x + (x + w - split_x) / 2, y + r3 + 30, self.drg_no, size=12.5, anchor="middle", weight="700")
        self.text(split_x + 6, date_y + 14, f"DATE : {self.date}", size=9.8, weight="600")

        return x, y

    def build_svg(self) -> str:
        defs = """
  <defs>
    <style>
      .outline { stroke: #0f172a; stroke-width: 1.6; stroke-linecap: round; stroke-linejoin: round; }
      .outline-bold { stroke: #0f172a; stroke-width: 2.3; stroke-linecap: round; stroke-linejoin: round; }
      .thin { stroke: #334155; stroke-width: 0.9; stroke-linecap: round; stroke-linejoin: round; }
      .hidden { stroke: #475569; stroke-width: 0.95; stroke-dasharray: 5,3.5; fill: none; }
      .center { stroke: #2563eb; stroke-width: 0.85; stroke-dasharray: 14,4,3,4; fill: none; }
      .dim-line { stroke: #0f172a; stroke-width: 0.95; fill: none; }
      .dim-flag { stroke: #b45309; stroke-width: 1.15; fill: none; }
      .ext-line { stroke: #64748b; stroke-width: 0.7; fill: none; }
      .dim-text { paint-order: stroke; stroke: #ffffff; stroke-width: 4px; stroke-linejoin: round; }
      .dim-text-flag { paint-order: stroke; stroke: #fffbeb; stroke-width: 4px; stroke-linejoin: round; fill: #b45309; }
    </style>
    <marker id="arrow-end" viewBox="0 0 10 6" refX="10" refY="3" markerWidth="8" markerHeight="5" orient="auto">
      <path d="M0,0 L10,3 L0,6 z" fill="#0f172a"/>
    </marker>
    <marker id="arrow-start" viewBox="0 0 10 6" refX="0" refY="3" markerWidth="8" markerHeight="5" orient="auto">
      <path d="M10,0 L0,3 L10,6 z" fill="#0f172a"/>
    </marker>
    <marker id="arrow-flag-end" viewBox="0 0 10 6" refX="10" refY="3" markerWidth="8" markerHeight="5" orient="auto">
      <path d="M0,0 L10,3 L0,6 z" fill="#b45309"/>
    </marker>
    <marker id="arrow-flag-start" viewBox="0 0 10 6" refX="0" refY="3" markerWidth="8" markerHeight="5" orient="auto">
      <path d="M10,0 L0,3 L10,6 z" fill="#b45309"/>
    </marker>
    <marker id="leader-arrow" viewBox="0 0 10 6" refX="0" refY="3" markerWidth="8" markerHeight="5" orient="auto">
      <path d="M10,0 L0,3 L10,6 z" fill="#0f172a"/>
    </marker>
    <marker id="leader-flag-arrow" viewBox="0 0 10 6" refX="0" refY="3" markerWidth="8" markerHeight="5" orient="auto">
      <path d="M10,0 L0,3 L10,6 z" fill="#b45309"/>
    </marker>
    <pattern id="hatch-steel" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <line x1="0" y1="0" x2="0" y2="8" stroke="#64748b" stroke-width="0.9"/>
    </pattern>
    <pattern id="hatch-concrete" width="16" height="16" patternUnits="userSpaceOnUse">
      <circle cx="3" cy="4" r="0.9" fill="#64748b"/>
      <circle cx="12" cy="11" r="0.9" fill="#64748b"/>
      <polygon points="8,3 11,7 6,7" fill="none" stroke="#64748b" stroke-width="0.7"/>
    </pattern>
    <pattern id="hatch-ballast" width="14" height="14" patternUnits="userSpaceOnUse">
      <circle cx="4" cy="4" r="1.4" fill="none" stroke="#64748b" stroke-width="0.7"/>
      <circle cx="10" cy="10" r="1.2" fill="#94a3b8"/>
      <circle cx="11" cy="3" r="0.7" fill="#64748b"/>
    </pattern>
    <pattern id="hatch-wood" width="12" height="12" patternUnits="userSpaceOnUse">
      <path d="M0,4 Q6,2 12,4 M0,9 Q6,11 12,9" fill="none" stroke="#94a3b8" stroke-width="0.7"/>
    </pattern>
  </defs>"""
        body = "\n  ".join(self.elements)
        return (
            f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.W} {self.H}" '
            f'width="{self.W}" height="{self.H}">\n'
            f'{defs}\n  {body}\n</svg>\n'
        )

    def save(self, filepath: str) -> str:
        svg_str = self.build_svg()
        # Validate XML strictly before saving
        ET.fromstring(svg_str.encode("utf-8"))
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(svg_str)
        return filepath
