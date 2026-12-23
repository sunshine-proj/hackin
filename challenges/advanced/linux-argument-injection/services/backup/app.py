"""A backup service. Made up for a Hackin lab: deliberately weak, do not reuse it.

Each request adds a file to the backup archive, /srv/out/backup.tar.
"""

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


OUT = Path("/srv/out")
DOCS = b"""Backup service (made up for a Hackin lab)

POST /backup?name=FILE   add FILE to the backup archive
GET  /out/NAME          read a file of /srv/out
GET  /                  this page

Maintenance note: HACKIN{531c86d852cd1cd119f0bb11c39b2e6b}
"""


class Handler(Base):
    def do_GET(self) -> None:
        path = self.route()
        if path == "/":
            return self.send(200, DOCS)
        if path.startswith("/out/"):
            return self.send_file(OUT, path[len("/out/") :])
        self.send(404, b"Not found.\n")

    def do_POST(self) -> None:
        if self.route() != "/backup":
            return self.send(404, b"Not found.\n")
        names = self.query().get("name", [])
        result = subprocess.run(
            ["tar", "-cf", "/srv/out/backup.tar", *names, "/srv/data/readme.txt"],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        report = f"backup finished with status {result.returncode}\n{result.stderr}"
        self.send(200, report.encode())


if __name__ == "__main__":
    serve()
