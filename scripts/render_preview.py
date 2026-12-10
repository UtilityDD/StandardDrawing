"""Render SVG files to PNG previews via headless Chrome/Edge for visual QA."""
import os
import sys
import subprocess
from pathlib import Path

BROWSER = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
if not os.path.exists(BROWSER):
    BROWSER = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

def render_svg(svg_path: str, png_path: str, width: int = 1600, height: int = 1131) -> None:
    svg_abs = Path(svg_path).resolve()
    png_abs = Path(png_path).resolve()
    png_abs.parent.mkdir(parents=True, exist_ok=True)
    txt = svg_abs.read_text(encoding="utf-8", errors="ignore")
    if 'viewBox="0 0 1131 1600"' in txt:
        width, height = 1131, 1600
    else:
        width, height = 1600, 1131
    html_path = png_abs.with_suffix(".html")
    html_path.write_text(
        f'<!DOCTYPE html><html><body style="margin:0;padding:0;background:#fff;overflow:hidden;">'
        f'<img src="{svg_abs.as_uri()}" style="width:{width}px;height:{height}px;display:block;"/>'
        f'</body></html>',
        encoding="utf-8",
    )
    cmd = [
        BROWSER,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--hide-scrollbars",
        f"--window-size={width},{height}",
        f"--screenshot={png_abs}",
        html_path.as_uri(),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    html_path.unlink(missing_ok=True)

if __name__ == "__main__":
    for arg in sys.argv[1:]:
        p = Path(arg)
        out = Path("preview") / (p.stem + ".png")
        render_svg(str(p), str(out))
        print("Rendered:", out)
