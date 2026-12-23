"""A storage service for archives. Made up for a Hackin lab: deliberately weak, do not reuse it.

Each uploaded archive is unpacked into its own numbered folder.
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


STORE = Path("/srv/store")
DOCS = b"""Storage service (made up for a Hackin lab)

POST /import        upload a tar archive; it is unpacked into a new numbered folder
GET  /item/N/NAME   read a file of folder N
GET  /              this page

Maintenance note: HACKIN{b332687d704e91bb6281eef790b668e9}
"""


class Handler(Base):
    def do_GET(self) -> None:
        path = self.route()
        if path == "/":
            return self.send(200, DOCS)
        if path.startswith("/item/"):
            number, _, name = path[len("/item/") :].partition("/")
            if not number.isdigit():
                return self.send(400, b"Bad folder.\n")
            return self.send_file(STORE / number, name)
        self.send(404, b"Not found.\n")

    def do_POST(self) -> None:
        if self.route() != "/import":
            return self.send(404, b"Not found.\n")
        number = len(list(STORE.iterdir())) + 1
        folder = STORE / str(number)
        folder.mkdir()
        result = subprocess.run(
            ["tar", "-xf", "-", "-C", str(folder)],
            input=self.body(),
            capture_output=True,
            check=False,
        )
        if result.returncode != 0:
            return self.send(400, b"Could not unpack the archive.\n" + result.stderr)
        self.send(200, f"imported as {number}\n".encode())


if __name__ == "__main__":
    serve()
