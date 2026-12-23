"""A folder listing service. Made up for a Hackin lab: deliberately weak, do not reuse it."""

import http.server
import subprocess
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

PRIVATE = Path("/srv/private")


def plain(name: str) -> bool:
    return name not in ("", ".", "..") and "/" not in name


class Base(http.server.BaseHTTPRequestHandler):
    def send(self, status: int, body: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def body(self) -> bytes:
        length = min(int(self.headers.get("Content-Length", "0")), 1 << 20)
        return self.rfile.read(length)

    def route(self) -> str:
        return unquote(urlparse(self.path).path)

    def query(self) -> dict[str, list[str]]:
        return parse_qs(urlparse(self.path).query, keep_blank_values=True)

    def send_file(self, folder: Path, name: str) -> None:
        if not plain(name):
            return self.send(400, b"Bad name.\n")
        target = folder / name
        if not target.is_file():
            return self.send(404, b"Not found.\n")
        self.send(200, target.read_bytes())

    def log_message(self, format: str, *args: object) -> None:
        return None


def serve() -> None:
    http.server.ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()


DOCS = b"""Folder listing (made up for a Hackin lab)

GET /list?dir=DIR   list a folder of the office, with ls -l
GET /               this page

Maintenance note: HACKIN{873eabd4c7c95b072a2efbd6cd61758c}
"""


class Handler(Base):
    def do_GET(self) -> None:
        path = self.route()
        if path == "/":
            return self.send(200, DOCS)
        if path == "/list":
            directory = self.query().get("dir", ["/srv/public"])[0]
            # Quotes are escaped, so that the folder name stays inside the quotes.
            escaped = directory.replace('"', '\\"')
            result = subprocess.run(
                ["/bin/sh", "-c", f'ls -l "{escaped}"'],
                capture_output=True,
                text=True,
                timeout=5,
                check=False,
            )
            return self.send(200, (result.stdout + result.stderr).encode())
        self.send(404, b"Not found.\n")


if __name__ == "__main__":
    serve()
