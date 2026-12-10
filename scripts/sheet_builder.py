"""Shared table/notes layout builder for the transcribed drawing sheets (Pages 38-73).

Each sheet is described by a config dict (see gen_p038_043.py) and rendered as:
  * title block + units/reproduction note (from cad_svg.CadSheet)
  * tables, notes and an audit-flag box placed in two columns (L / R)
  * a JSON record in data/page_NNN.json consumed by viewer.html
"""
from __future__ import annotations

import json
import os
import sys
import textwrap

sys.path.insert(0, os.path.dirname(__file__))
from cad_svg import CadSheet  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PAGE_MAP = os.path.join(ROOT, "data", "page_map.json")

COL_X = {"L": 60, "R": 830}
COL_W = {"L": 730, "R": 700}
NOTE_BANNER = "Pictorial details are transcribed as tables / notes; refer to the scan (Original Scan tab) for the figure."


def _page_entry(page: int) -> dict:
    with open(PAGE_MAP, encoding="utf-8") as f:
        pm = json.load(f)
    for p in pm["pages"]:
        if p["page"] == page:
            return p
    raise KeyError(page)


def save_json(page: int, data: dict) -> None:
    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    with open(os.path.join(ROOT, "data", f"page_{page:03d}.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def _widths(total: float, props: list[float] | None, n: int) -> list[float]:
    props = props or [1.0] * n
    s = sum(props)
    return [total * p / s for p in props]


def draw_flag_box(s: CadSheet, x: float, y: float, width: float, flags: list[dict]) -> float:
    fs = 9.2
    chars = max(40, int((width - 18) / (fs * 0.53)))
    blocks = []
    for i, fl in enumerate(flags, 1):
        msg = (f"[{fl['id']}] {fl['severity']} ({fl['category']}): {fl['summary']} "
               f"Printed: {fl['printed']} -> Corrected: {fl['corrected']}")
        blocks.append(textwrap.wrap(msg, width=chars))
    line_h = fs + 3.0
    total = sum(len(b) for b in blocks)
    h = 28 + total * line_h + len(blocks) * 3 + 6
    s.rect(x, y, width, h, cls="dim-flag", fill="#fffbeb", rx=4)
    s.rect(x, y, width, 22, cls="dim-flag", fill="#fef3c7", rx=4)
    s.text(x + 8, y + 15, "CONSISTENCY AUDIT FLAGS (PRINTED TEXT RETAINED; CORRECTIONS NOTED)", size=9.8, weight="700", fill="#92400e")
    cy = y + 36
    for b in blocks:
        for ln in b:
            s.text(x + 8, cy, ln, size=fs, fill="#78350f")
            cy += line_h
        cy += 3
    return y + h


def build_sheet(cfg: dict) -> str:
    pm = _page_entry(cfg["page"])
    s = CadSheet(
        page_no=cfg["page"],
        drg_no=cfg["drg_no"],
        title=cfg["title"],
        scale=cfg.get("scale", "N.T.S."),
        date=cfg["date"],
        units=cfg.get("units", "ALL DIMENSIONS ARE IN MM."),
        orientation="landscape",
        dept="R.E. (HQ)",
        reproduced_from=cfg.get("reproduced_from", ""),
        approved_by=cfg.get("approved_by", "DE (TECH)"),
    )

    cur = {"L": 70.0, "R": 70.0}
    bom_rows: list[list[str]] = []
    data_tables: list[dict] = []
    notes_out: list[str] = []

    for blk in cfg["blocks"]:
        col = blk.get("col", "L")
        x = COL_X[col]
        w = COL_W[col]
        y = cur[col]
        if blk["t"] == "notes":
            notes_out.extend(blk["lines"])
            cur[col] = s.draw_notes(x, y, w, blk["title"], blk["lines"], font_size=blk.get("fs", 9.2)) + 14
        elif blk["t"] in ("table", "bom"):
            headers = blk["headers"]
            rows = blk["rows"]
            cw = _widths(w, blk.get("prop"), len(headers))
            cur[col] = s.draw_table(
                x, y + 4, col_widths=cw, headers=headers, rows=rows,
                title=blk.get("title"), font_size=blk.get("fs", 8.8),
                header_size=blk.get("fs", 8.8), pad_x=4, pad_y=2.6,
                aligns=blk.get("aligns"),
            ) + 18
            if blk["t"] == "bom":
                bom_rows.extend((len(headers), r) for r in rows)
            else:
                data_tables.append({"title": blk.get("title", ""), "headers": headers, "rows": rows})
        elif blk["t"] == "flags":
            cur[col] = draw_flag_box(s, x, y + 4, w, cfg["flags"]) + 14
        elif blk["t"] == "banner":
            s.text(x, y + 10, NOTE_BANNER, size=8.6, fill="#475569")
            cur[col] = y + 22

    if cfg.get("flags") and not any(b["t"] == "flags" for b in cfg["blocks"]):
        cur["L"] = draw_flag_box(s, COL_X["L"], cur["L"] + 4, COL_W["L"], cfg["flags"]) + 14

    s.draw_title_block(w=430, h=175)
    svg_rel = pm["svg"]
    s.save(os.path.join(ROOT, svg_rel))

    bom_items = []
    for ncols, r in bom_rows:
        # 5-col BOM: [mark, item, spec, qty, ref]; 4-col BOM: [mark, item, qty, ref]
        if ncols >= 5:
            spec, qty, ref = r[2], r[3], r[4]
        else:
            spec, qty, ref = "", r[2], r[3]
        bom_items.append({
            "mark_no": r[0],
            "item_name": r[1],
            "specification": spec,
            "material": "Mild Steel" if "M.S" in r[1].upper() or "STEEL" in r[1].upper() else "",
            "qty": qty,
            "unit": "",
            "ref_drg": ref,
            "bom_source": "Explicit (transcribed table)",
        })

    flags = cfg.get("flags", [])
    save_json(cfg["page"], {
        "page": cfg["page"],
        "index_sl": pm["index_sl"],
        "drg_no": cfg["drg_no"],
        "title": cfg["title"],
        "index_title": pm["index_title"],
        "scale": cfg.get("scale", "N.T.S."),
        "units": cfg.get("units", "mm"),
        "date": cfg["date"],
        "reproduced_from": cfg.get("reproduced_from", ""),
        "source_jpg": pm["jpg"],
        "svg_file": svg_rel,
        "bom_type": "Explicit" if bom_items else "None",
        "bom_items": bom_items,
        "data_tables": data_tables,
        "inconsistencies": flags,
        "notes": notes_out,
    })
    return svg_rel
