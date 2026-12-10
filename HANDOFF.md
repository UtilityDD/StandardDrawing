# WBSEDCL Standard Drawings — Agent Hand-off Guide

This repository digitises the scanned **WBSEB / WBSEDCL Distribution Construction Standard Drawings
Hand-Book (R.E. Wing)** into clean SVG sheets plus structured JSON (BOM, dimensions, consistency
audit flags), and provides a localhost viewer to review them against the original scans.

Read this file fully before changing anything. Audit flags are listed in `docs/AUDIT_FLAGS.md`.

---

## 1. Current status (as of hand-off)

| Item | Status |
|---|---|
| Source scans | `JPEG/` (76 files), `PDF/` (2 files) |
| Drawing pages in catalogue | 73 (pages 1–73 from `data/page_map.json`) |
| SVG sheets | 73 / 73 present in `SVG/` |
| JSON records | 73 / 73 in `data/page_NNN.json` (+ `data/page_map.json` = catalogue) |
| Pages 1–37 | Hand-drawn figures + tables + flags (generators `scripts/gen_p001_005.py` … `gen_p032_037.py`, `gen_p026_031.py`) |
| Pages 38–73 | Transcribed tables / notes / BOM / title block only. **No pictorial figures redrawn.** |
| Page 74 | **Missing from source.** Drawing RE/SC/21 Sheet 8 of 8 is absent from both PDFs. Recorded in `data/page_map.json` → `handbook.missing_pages`. Do not invent it. |
| Duplicate scan | Page 73 primary = `JPEG/Microsoft Word - drawing_2_009.jpg`; duplicate = `JPEG/Microsoft Word - drawing._066.jpg` (not used). Recorded in `handbook.duplicate_scans`. |
| Non-drawing scans | `drawing._001.jpg` = foreword, `drawing._002.jpg` = index. Used only as metadata. |
| Audit flags | 162 total (see `docs/AUDIT_FLAGS.md`). |
| Viewer | `viewer.html` served by `scripts/serve_preview.py` on http://127.0.0.1:8080/ |
| Preview PNGs | `preview/*.png` — one per SVG, rendered via headless Chrome/Edge (`scripts/render_preview.py`). |

---

## 2. Repository layout

```
viewer.html                  Browser UI (catalogue sidebar, Clean SVG / Side-by-side / BOM & Audit tabs)
JPEG/                        Scanned page images (source of truth for transcription)
PDF/                         Two source PDFs (drawing_1.pdf, drawing_2.pdf)
SVG/                         Output: one SVG per drawing page, NNN_<DRG-NO>.svg
data/page_map.json           Catalogue: `pages` list (page → drg_no, index title, jpg, svg path) and `handbook` block (title, missing_pages, duplicate_scans)
data/page_NNN.json           Per-page record: title, dates, BOM items, data_tables, inconsistencies, notes
preview/                     PNG renders of SVG sheets (QA only; not used by viewer)
preview/crops/               Scratch crops from earlier QA passes (not needed; safe to delete)
docs/AUDIT_FLAGS.md          Generated index of all audit flags (do not hand-edit)
HANDOFF.md                   This guide
scripts/
  cad_svg.py                 CadSheet toolkit (title block, tables, notes, dimensions, leaders…)
  gen_p001_005.py … gen_p037  Hand-drawn generators for pages 1–37 (each function = one sheet)
  sheet_builder.py           Layout builder for transcribed sheets 38–73 (build_sheet(cfg))
  gen_p038_043.py … gen_p067_070.py, gen_p066_073.py
                             Transcription configs (one CONFIGS list per module)
  build_transcribed.py       Rebuild ALL transcribed sheets (38–73) in one command
  export_flags.py            Regenerate docs/AUDIT_FLAGS.md
  render_preview.py          SVG → PNG via Chrome/Edge headless
  serve_preview.py           Localhost server (port from PREVIEW_PORT, default 8080)
```

---

## 3. How to run

Run everything from the project root (the scripts `chdir` themselves, but keep this habit).

```powershell
# Localhost viewer
$env:PREVIEW_PORT = "8080"; python scripts/serve_preview.py      # http://127.0.0.1:8080/

# Rebuild transcribed sheets 38–73 (SVG + JSON)
python scripts/build_transcribed.py

# Rebuild pages 1–37 (each module regenerates its own sheets)
python scripts/gen_p001_005.py; python scripts/gen_p006_012.py; python scripts/gen_p013_019.py
python scripts/gen_p020_025.py; python scripts/gen_p026_031.py; python scripts/gen_p032_037.py

# Regenerate the flags index after changing any flag
python scripts/export_flags.py

# Render PNG previews for QA (needs Chrome or Edge installed in the default path)
python -c "import sys,glob,os; sys.path.insert(0,'scripts'); from render_preview import render_svg; [render_svg(p,'preview/'+os.path.basename(p)[:-4]+'.png') for p in sorted(glob.glob('SVG/*.svg'))]"
```

Requirements: Python 3 (modules use `from __future__ import annotations`; no third-party packages were
confirmed as used). PNG rendering needs Chrome or Edge. `render_svg(svg, png, width=1600, height=1131)`
uses landscape dimensions by default; pass `width=1131, height=1600` for portrait sheets.
Windows paths contain spaces; quote them.

---

## 4. Output contract (what the viewer and downstream tools read)

**SVG** — `viewBox` 1600×1131 (landscape) or 1131×1600 (portrait). Written by `CadSheet.save()`, which
validates XML before writing. Do not hand-edit generated SVGs; change the generator and rebuild.

**`data/page_NNN.json`** keys (all required by `viewer.html` / `serve_preview.py`):

```json
{
  "page": 38, "index_sl": "38", "drg_no": "RE/HT/50", "title": "...", "index_title": "...",
  "scale": "AS STATED", "units": "", "date": "24.8.90", "reproduced_from": "...",
  "source_jpg": "JPEG/...jpg", "svg_file": "SVG/038_RE-HT-50.svg",
  "bom_type": "Explicit | Derived | Spec/Reference | None",
  "bom_items": [ {"mark_no","item_name","specification","material","qty","unit","ref_drg","bom_source"} ],
  "data_tables": [ {"title","headers","rows"} ],     // extra transcribed tables (not used by viewer)
  "inconsistencies": [ {"id","category","severity","summary","printed","corrected"} ],
  "notes": ["..."]
}
```

Flag IDs are `INC-<PPP>-<n>` where PPP is the zero-padded page. Severity: `High`, `Medium`, `Low`
(pages 1–37 use `High` as well; transcribed pages use `Medium`/`Low`).

---

## 5. Pipeline for each drawing sheet

### 5a. Hand-drawn sheets (pages 1–37)
- Each module (`gen_pNNN_MMM.py`) builds several sheets with `CadSheet` (in `scripts/cad_svg.py`)
  primitives such as `draw_table`, `draw_notes`, `draw_flag_box`, `draw_title_block`, and writes its
  JSON record. Open the existing module for that page range and copy its pattern; the helper names
  above come from the summary of earlier work, so confirm them in `cad_svg.py` before use.
- Save path must be `SVG/<NNN>_<DRG>.svg` exactly as in `data/page_map.json`.

### 5b. Transcribed sheets (pages 38–73) — preferred for new work
Add a config dict and call `build_sheet(cfg)`. Schema:

```python
{
  "page": 44, "drg_no": "RE/HT/54A", "title": "...", "date": "3.8.90",
  "scale": "AS STATED",            # exactly as printed on title block
  "units": "ALL DIMENSIONS ARE IN MM.",   # "" if the scan prints no units line
  "reproduced_from": "THIS DRG. REPRODUCED FROM ...",   # the scan's NOTE wording
  "approved_by": "-",              # optional; default "DE (TECH)" — set "-" if blank on scan
  "blocks": [
      {"t": "table", "col": "L"|"R", "title": "...", "headers": [...], "rows": [[...]], "prop": [w...], "fs": 8.8},
      {"t": "bom",   "col": "R", "headers": ["MARK","ITEM","QTY","REF"] or 5-col with SPEC, "rows": [...]},
      {"t": "notes", "col": "L", "title": "NOTE:", "lines": [...], "fs": 9.2},
      {"t": "banner", "col": "R"},   # optional “figure not redrawn” line
  ],
  "flags": [ {"id": "INC-044-1", "category": "...", "severity": "Medium|Low",
              "summary": "...", "printed": "...", "corrected": "..."} ],
}
```

- Columns: `L` x=60 (w 730), `R` x=830 (w 700). Right column must stay above y≈900 (title block sits
  bottom-right, x≥1134, y≥920).
- BOM rows: 5-col `[mark, item, spec, qty, ref]` or 4-col `[mark, item, qty, ref]` (builder detects by header count).
- Flags are drawn automatically in column L if no `{"t":"flags"}` block is placed.
- After adding/changing a config, rebuild and render a PNG to visually check overflow and overlap.

---

## 6. Transcription conventions (follow these)

1. **Source of truth is the scan.** Re-read the JPEG before trusting any number. Do not infer values
   that are not printed.
2. **Keep printed text.** Spellings and typos from the scan are kept; corrections go in the flag's
   `corrected` field, not in the body text. (Exception: pages 1–37 may have normalised spelling;
   keep new work consistent with the original text.)
3. **Uncertain reads** must carry the marker `(as read)` in the cell and be flagged `Low`
   (legibility). Do not silently guess.
4. **Blank on the scan = blank in the record** (use `-`, not a guessed value). Set `approved_by`/`scale`
   from the scan, not from defaults.
5. **Units.** Keep the drawing’s own units. `units` is printed as-is per page. Pages 51–53
   (RE/HT/64–66) are recorded in feet-inches as printed; check `data/page_051.json` … `page_053.json`
   before merging unit systems.
6. **Figures.** Pages 38–73 do not redraw figures. If you redraw one, replace the sheet's
   tables-only layout with drawn geometry, keep the tables, and update this guide's status table.
7. **Cross-sheet checks.** When a note cites another drawing, check that drawing's record and flag
   mismatches (dates, span tables, BOM references).
8. **Arithmetic checks worth doing:** weight ≈ area × 7.85 g/cm³ (rails); pole heights = sum of
   spacings (e.g. RE/PCC/3A: 3×2100 + 1500 + 200 = 8000 ✓); pretension ≈ fraction of UTS
   (4 mm wire at 175 kg/mm² → UTS ≈ 2199 kg).

---

## 7. Observation log (from the full pass through pages 1–73)

### 7a. Re-checked against the scan
- **RE/HT/50 (p.38)** — property and dimension values match the scan. Scale is "AS STATED".
  The 90R area/weight mismatch (about 3.7%) is a real scan inconsistency, flagged `INC-038-1`.
- **RE/PCC/3A (p.54)** — pole height 3×2100 + 1500 + 200 = 8000 ✓.

### 7b. Cross-sheet conflicts (resolve with the department before use in design)
- **Rail-pole span tables** — RE/HT/55 (p.45, `INC-045-3`) and RE/HT/60 (p.50, `INC-050-1`) both state
  FoS 1.5 for 33 kV on rail poles, but the 100 sq.mm spans differ (9 m: 148 vs 137 m; 10 m: 148 vs 125 m).
- **Steel-pipe bore** — RE/SC/21 Sh 2 (p.68, `INC-068-1`) prints "10 MM BORE" for case E; Sheets 3–4 use
  40/50 mm tubes. Likely misread or misprint.
- **IS 278 edition** — RE/PCC/16 (p.57, `INC-057-2`) gives IS 278/1969 for barbed wire where other sheets
  give IS 278/1978. Verify.
- **RE/HT/54 date** — RE/HT/54A (p.44, `INC-044-1`, Low) cites RE/HT/54 as "DT. 8-7-90", but page 43
  says it was reproduced from a drawing dated 8.7.78.
- **Pretension basis** — RE/PCC/11B (p.55, `INC-055-1`, Low): 4 mm HT wire 1758 kg ≈ 80% of UTS (2199 kg);
  5 mm HT wire 2435 kg ≈ 71% of UTS (3436 kg). The two values are not on the same basis; verify the 5 mm figure.
- **RE/SS/49 → RE/SS/62** — page 63 (`INC-063-2`, Low) cites RE/SS/62 dated 22.12.89; that sheet is page 66.

### 7c. BOM completeness (recurring)
- Barbed wire has no quantity entered on several sheets: pp. 45 (`INC-045-1`), 56 (`INC-056-1`),
  59 (`INC-059-1`), and others. Search `docs/AUDIT_FLAGS.md` for "BOM Omission" for the full list.
- Earthing reference missing on RE/PCC/3A (p.54, `INC-054-1`). Other sheets may have the same gap; check
  each sheet's notes before assuming it is complete.

### 7d. Pictorial sheets vs table sheets
- Pages 1–37 include drawn views and are visually complete.
- Pages 38–73 are tables/notes/title-block only. In the viewer and PNG previews they look sparse
  (lower-left area is blank by design). This is the most common reviewer question; answer with
  this section.

### 7e. Scan / file quirks
- `drawing._066.jpg` duplicates page 73 — not used.
- `drawing._001.jpg` (foreword) and `._002.jpg` (index) are not drawings.
- Page 74 is absent in both PDFs (Sheet 8 of 8 of RE/SC/21). Do not fabricate it.
- Page 36/37 scan numbering: pages 36 (RE/HT/48) and 37 (RE/HT/49) use `drawing._043/_017`; the
  `_017` file is not in numerical order — always use `data/page_map.json` for file lookup.
- Some title-block dates are illegible (p.58 RE/PCC/27): record blank rather than guess.

---

## 8. Known limitations and open work

1. **Figures for pages 38–73 are not redrawn.** Decide with the owner whether to redraw. If yes, start
   by checking each scan for a pictorial view (the table-only sheets are the majority) and prioritise those.
   This was an open question to the user and was not answered at hand-off.
2. **Verify all `(as read)` and `Low` flags** against the original drawings. Legibility reads are
   best-effort.
3. **Resolve Medium cross-sheet flags** in section 7b before using the span or pretension values
   in design.
4. **Page 74** — obtain the missing sheet from the source if it exists; otherwise leave it missing.
5. **`viewer.html`** renders BOM and audit tabs from JSON; new keys are not shown unless added to
   the viewer. `data_tables` is currently stored but not displayed.
6. Pages 1–37 notes use mixed phrasing from earlier passes; keep edits minimal and re-run the
   generator.

---

## 9. Rules for agents making changes

- Do not commit `scripts/__pycache__/`, `scripts/.serve.log`, or temporary `.html` render files.
- Regenerate `docs/AUDIT_FLAGS.md` (`python scripts/export_flags.py`) after any flag change.
- Keep the page → SVG filename mapping from `data/page_map.json`; never rename SVGs.
- Before reporting a sheet as "done", render it (`render_preview.py`), look at it, and check the title
  block, right-column overflow, and flag box.
- When you change a transcribed value, update the matching flag (or add one) and the audit index.
- Prefer editing the generator/config and rebuilding over editing SVG or JSON by hand.
- Do not publish or share the scans externally without the owner's approval; they are department
  documents.

---

## 10. Handy checks

```powershell
# Every page has SVG + JSON with required keys
python -c "import json,os;pm=json.load(open('data/page_map.json',encoding='utf-8'))['pages'];print(len(pm),sum(os.path.exists(p['svg']) for p in pm),sum(os.path.exists(f\"data/page_{p['page']:03d}.json\") for p in pm))"

# Viewer API sanity
curl -s http://127.0.0.1:8080/api/status | python -c "import json,sys;d=json.load(sys.stdin);print(len(d['pages']),len(d['details']))"
```
