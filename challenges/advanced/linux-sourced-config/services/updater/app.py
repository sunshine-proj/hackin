"""An updater with a settings file. Made up for a Hackin lab: deliberately weak, do not reuse it."""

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


SETTINGS = Path("/srv/updater/settings.sh")
DOCS = b"""Updater (made up for a Hackin lab)

GET  /settings   read the settings file
PUT  /settings   replace the settings file
POST /check      read the settings and print the update channel
GET  /           this page

Maintenance note: HACKIN{bf3ceb4a53d4f67d5e30f40c94656875}
"""


class Handler(Base):
    def do_GET(self) -> None:
        path = self.route()
        if path == "/":
            return self.send(200, DOCS)
        if path == "/settings":
            return self.send(200, SETTINGS.read_bytes())
        self.send(404, b"Not found.\n")

    def do_PUT(self) -> None:
        if self.route() != "/settings":
            return self.send(404, b"Not found.\n")
        SETTINGS.write_bytes(self.body())
        self.send(200, b"Saved.\n")

    def do_POST(self) -> None:
        if self.route() != "/check":
            return self.send(404, b"Not found.\n")
        result = subprocess.run(
            ["/bin/sh", "-c", f'. {SETTINGS}; echo "channel: $CHANNEL"'],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        self.send(200, (result.stdout + result.stderr).encode())


if __name__ == "__main__":
    SETTINGS.write_text("CHANNEL=stable\n")
    serve()
