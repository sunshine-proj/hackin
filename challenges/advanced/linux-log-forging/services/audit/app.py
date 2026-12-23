"""A login audit with an approval review. Made up for a Hackin lab: deliberately weak, do not reuse it."""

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


from datetime import datetime, timezone

LOG = Path("/srv/log/auth.log")
DOCS = b"""Login audit (made up for a Hackin lab)

POST /login?user=NAME   record a login attempt in the audit log
GET  /review?file=note  read a secret, once an administrator has approved the review
GET  /review?file=key   read the other secret, under the same condition
GET  /                  this page

Maintenance note: HACKIN{561ade3bb10d81d604746d64042055f0}
"""


class Handler(Base):
    def do_GET(self) -> None:
        path = self.route()
        if path == "/":
            return self.send(200, DOCS)
        if path == "/review":
            name = self.query().get("file", [""])[0]
            if name not in ("note", "key"):
                return self.send(400, b"Unknown file.\n")
            approved = subprocess.run(
                ["grep", "-q", "^ADMIN-OK", str(LOG)], capture_output=True, check=False
            )
            if approved.returncode != 0:
                return self.send(200, b"Not approved.\n")
            return self.send(200, (PRIVATE / name).read_bytes())
        self.send(404, b"Not found.\n")

    def do_POST(self) -> None:
        if self.route() != "/login":
            return self.send(404, b"Not found.\n")
        user = self.query().get("user", [""])[0]
        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with LOG.open("a") as log:
            log.write(f"{stamp} login attempt for {user}\n")
        self.send(200, b"Recorded.\n")


if __name__ == "__main__":
    serve()
