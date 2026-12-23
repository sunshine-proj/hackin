"""A job service that runs Python reports. Made up for a Hackin lab: deliberately weak, do not reuse it."""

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
JOBS: dict[int, tuple[str, str]] = {}
DOCS = b"""Job service (made up for a Hackin lab)

PUT  /files/NAME                 store a file in the share
POST /jobs?module=NAME&cwd=DIR   create a job that runs python3 -m NAME in folder DIR
POST /run/N                      run job N and return its output
GET  /                           this page

Maintenance note: HACKIN{16439c43e06b84d291603c05069b6c27}
"""


class Handler(Base):
    def do_GET(self) -> None:
        if self.route() == "/":
            return self.send(200, DOCS)
        self.send(404, b"Not found.\n")

    def do_PUT(self) -> None:
        path = self.route()
        name = path[len("/files/") :] if path.startswith("/files/") else ""
        if not plain(name):
            return self.send(400, b"Bad name.\n")
        (SHARE / name).write_bytes(self.body())
        self.send(201, b"Stored.\n")

    def do_POST(self) -> None:
        path = self.route()
        query = self.query()
        if path == "/jobs":
            module = query.get("module", ["report"])[0]
            cwd = query.get("cwd", ["/srv/bin"])[0]
            job_id = len(JOBS) + 1
            JOBS[job_id] = (module, cwd)
            return self.send(201, f"job {job_id}\n".encode())
        if path.startswith("/run/") and path[len("/run/") :].isdigit():
            job_id = int(path[len("/run/") :])
            if job_id not in JOBS:
                return self.send(404, b"No such job.\n")
            module, cwd = JOBS[job_id]
            try:
                result = subprocess.run(
                    ["/usr/bin/python3", "-m", module],
                    cwd=cwd,
                    capture_output=True,
                    text=True,
                    timeout=10,
                    check=False,
                )
            except OSError:
                return self.send(400, b"The job cannot start in that folder.\n")
            return self.send(200, (result.stdout + result.stderr).encode())
        self.send(404, b"Not found.\n")


if __name__ == "__main__":
    serve()
