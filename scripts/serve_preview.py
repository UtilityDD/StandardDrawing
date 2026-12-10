"""Localhost HTTP preview server for WBSEDCL Standard Drawings SVGs, BOMs & Audit Flags."""
import json
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent


class PreviewHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/":
            self.path = "/viewer.html"
            return super().do_GET()
        if parsed.path == "/api/status":
            pm_path = ROOT / "data" / "page_map.json"
            pm = json.loads(pm_path.read_text(encoding="utf-8")) if pm_path.exists() else {"pages": []}
            pages = []
            for p in pm.get("pages", []):
                entry = dict(p)
                entry["svg_exists"] = (ROOT / p["svg"]).exists()
                pages.append(entry)
            details = {}
            for jf in sorted((ROOT / "data").glob("page_*.json")):
                try:
                    d = json.loads(jf.read_text(encoding="utf-8"))
                    details[str(d["page"])] = d
                except Exception:
                    pass
            payload = json.dumps({"pages": pages, "details": details}).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
            return
        return super().do_GET()

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    os.chdir(ROOT)
    port = int(os.environ.get("PREVIEW_PORT", "8080"))
    server = ThreadingHTTPServer(("127.0.0.1", port), partial(PreviewHandler, directory=str(ROOT)))
    print(f"Serving WBSEDCL Preview at http://127.0.0.1:{port}/", flush=True)
    server.serve_forever()
