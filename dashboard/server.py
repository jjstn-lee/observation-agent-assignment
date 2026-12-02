#!/usr/bin/env python3
"""
Process Intelligence Dashboard server.

Serves the built React SPA, the report API, corpus files, and artifact drafts.

Routes:
  GET /                        → dashboard/dist/index.html
  GET /assets/*                → dashboard/dist/assets/
  GET /api/report              → data/report.json
  GET /api/artifacts           → {"artifact_ids": [...]}
  GET /api/artifact/<id>       → data/artifacts/<id>_email.md (plain text)
  GET /corpus/*                → corpus/ (raw email files, plain text)
"""
import json
import re
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DIST_DIR = Path(__file__).resolve().parent / "dist"
REPORT_PATH = REPO_ROOT / "data" / "report.json"
VALIDATION_PATH = REPO_ROOT / "data" / "validation_report.json"
CORPUS_DIR = REPO_ROOT / "corpus"
ARTIFACTS_DIR = REPO_ROOT / "data" / "artifacts"
PORT = 8000


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        print(f"  {self.address_string()} {fmt % args}")

    def send_bytes(self, status: int, content_type: str, body: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def send_text(self, status: int, content_type: str, body: str) -> None:
        self.send_bytes(status, content_type, body.encode("utf-8"))

    def not_found(self, path: str) -> None:
        self.send_text(404, "text/plain", f"Not found: {path}\n")

    def do_GET(self) -> None:
        path = self.path.split("?")[0]

        # API: serve validation_report.json
        if path == "/api/validation":
            if not VALIDATION_PATH.exists():
                self.send_text(503, "text/plain", "data/validation_report.json not found. Run validate/validate.py first.\n")
                return
            self.send_bytes(200, "application/json; charset=utf-8", VALIDATION_PATH.read_bytes())
            return

        # API: serve report.json
        if path == "/api/report":
            if not REPORT_PATH.exists():
                self.send_text(503, "text/plain", "data/report.json not found. Run the pipeline first.\n")
                return
            body = REPORT_PATH.read_bytes()
            self.send_bytes(200, "application/json; charset=utf-8", body)
            return

        # API: list artifact process IDs
        if path == "/api/artifacts":
            ids: list[str] = []
            if ARTIFACTS_DIR.exists():
                ids = [
                    f.stem.replace("_email", "")
                    for f in sorted(ARTIFACTS_DIR.glob("*_email.md"))
                ]
            self.send_bytes(200, "application/json; charset=utf-8",
                            json.dumps({"artifact_ids": ids}).encode("utf-8"))
            return

        # API: serve a single artifact draft
        if path.startswith("/api/artifact/"):
            process_id = path[len("/api/artifact/"):]
            if not re.match(r"^[a-z0-9_]+$", process_id):
                self.not_found(path)
                return
            artifact_path = ARTIFACTS_DIR / f"{process_id}_email.md"
            if not artifact_path.exists():
                self.send_text(404, "text/plain", f"No artifact for {process_id}\n")
                return
            self.send_bytes(200, "text/plain; charset=utf-8", artifact_path.read_bytes())
            return

        # Corpus drill-through: /corpus/<mailbox>/<folder>/<file>
        if path.startswith("/corpus/"):
            rel = path[1:]  # strip leading /
            file_path = REPO_ROOT / rel
            if not file_path.exists() or not file_path.is_file():
                self.not_found(path)
                return
            body = file_path.read_bytes()
            self.send_bytes(200, "text/plain; charset=utf-8", body)
            return

        # Static assets from Vite build
        if path.startswith("/assets/"):
            file_path = DIST_DIR / path.lstrip("/")
            if not file_path.exists():
                self.not_found(path)
                return
            ct = _content_type(file_path)
            self.send_bytes(200, ct, file_path.read_bytes())
            return

        # Serve other static files from dist (favicon, etc.)
        if path != "/" and not path.endswith(".html"):
            file_path = DIST_DIR / path.lstrip("/")
            if file_path.exists() and file_path.is_file():
                self.send_bytes(200, _content_type(file_path), file_path.read_bytes())
                return

        # SPA fallback: serve index.html for all other routes
        index = DIST_DIR / "index.html"
        if not index.exists():
            self.send_text(
                503,
                "text/html",
                "<pre>Build not found. Run:\n  cd dashboard && npm run build</pre>",
            )
            return
        self.send_bytes(200, "text/html; charset=utf-8", index.read_bytes())


def _content_type(path: Path) -> str:
    ext = path.suffix.lower()
    return {
        ".js": "application/javascript; charset=utf-8",
        ".mjs": "application/javascript; charset=utf-8",
        ".css": "text/css; charset=utf-8",
        ".html": "text/html; charset=utf-8",
        ".json": "application/json; charset=utf-8",
        ".svg": "image/svg+xml",
        ".png": "image/png",
        ".ico": "image/x-icon",
        ".woff2": "font/woff2",
        ".woff": "font/woff",
        ".ttf": "font/ttf",
        ".map": "application/json",
    }.get(ext, "application/octet-stream")


if __name__ == "__main__":
    if not DIST_DIR.exists():
        print("Error: dashboard/dist/ not found. Build first:", file=sys.stderr)
        print("  cd dashboard && npm run build", file=sys.stderr)
        sys.exit(1)

    server = HTTPServer(("", PORT), Handler)
    print(f"Process Intelligence Dashboard running at http://localhost:{PORT}")
    print(f"  Report:  {REPORT_PATH.relative_to(REPO_ROOT)}")
    print(f"  Corpus:  corpus/")
    print(f"  Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
