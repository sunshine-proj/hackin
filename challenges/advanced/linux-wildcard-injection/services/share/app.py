"""An office file share. Made up for a Hackin lab: deliberately weak, do not reuse it.

Uploads go to /srv/share. The nightly archive packs the whole share with tar.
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


SHARE = Path("/srv/share")
OUT = Path("/srv/out")
DOCS = b"""Office file share (made up for a Hackin lab)

GET  /files/NAME   read a file of the share
PUT  /files/NAME   store a file in the share
GET  /archive      pack the whole share into /srv/out/archive.tgz
GET  /out/NAME     read a file of /srv/out

Maintenance note: HACKIN{d3a04a57f9d1a88a2facfb6a4d95ea4c}
"""


class Handler(Base):
    def do_GET(self) -> None:
        path = self.route()
        if path == "/":
            return self.send(200, DOCS)
        if path.startswith("/files/"):
            return self.send_file(SHARE, path[len("/files/") :])
        if path.startswith("/out/"):
            return self.send_file(OUT, path[len("/out/") :])
        if path == "/archive":
            result = subprocess.run(
                ["/bin/sh", "-c", "cd /srv/share && tar -czf /srv/out/archive.tgz *"],
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )
            report = f"archive finished with status {result.returncode}\n{result.stderr}"
            return self.send(200, report.encode())
        self.send(404, b"Not found.\n")

    def do_PUT(self) -> None:
        path = self.route()
        name = path[len("/files/") :] if path.startswith("/files/") else ""
        if not plain(name):
            return self.send(400, b"Bad name.\n")
        (SHARE / name).write_bytes(self.body())
        self.send(201, b"Stored.\n")


if __name__ == "__main__":
    serve()
