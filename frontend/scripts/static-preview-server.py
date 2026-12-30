from __future__ import annotations

from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = (Path(__file__).resolve().parents[1] / "out").resolve()


class NextExportHandler(SimpleHTTPRequestHandler):
    def translate_path(self, path: str) -> str:
        relative = unquote(urlsplit(path).path).lstrip("/")
        candidate = (ROOT / relative).resolve()
        try:
            candidate.relative_to(ROOT)
        except ValueError:
            return str(ROOT / "__not_found__")

        if candidate.is_dir():
            index = candidate / "index.html"
            if index.is_file():
                return str(index)

        if not candidate.is_file():
            clean = (ROOT / (relative.rstrip("/") + ".html")).resolve()
            try:
                clean.relative_to(ROOT)
            except ValueError:
                return str(ROOT / "__not_found__")
            if clean.is_file():
                return str(clean)

        return str(candidate)

    def log_message(self, fmt: str, *args) -> None:
        # Keep smoke-test logs readable; request 404s are captured by Playwright.
        return


if __name__ == "__main__":
    if not ROOT.is_dir():
        raise SystemExit(f"Static export directory not found: {ROOT}")
    server = ThreadingHTTPServer(("127.0.0.1", 4173), NextExportHandler)
    print(f"Serving Next.js static export from {ROOT} on http://127.0.0.1:4173", flush=True)
    server.serve_forever()
