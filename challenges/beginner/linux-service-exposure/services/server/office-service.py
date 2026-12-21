"""Stands in for a service of the office. With a password, visitors have to send it."""

import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("name")
parser.add_argument("--address", required=True)
parser.add_argument("--port", type=int, required=True)
parser.add_argument("--password")
parser.add_argument("--password-file", type=Path)
options = parser.parse_args()
password = options.password
if options.password_file:
    password = options.password_file.read_text().strip()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        allowed = password is None or self.headers.get("X-Password") == password
        text = f"This is the service {options.name}.\n" if allowed else "Password needed.\n"
        self.send_response(200 if allowed else 401)
        self.end_headers()
        self.wfile.write(text.encode())

    def log_message(self, *arguments: object) -> None:
        pass


server = ThreadingHTTPServer((options.address, options.port), Handler)
print("Ready", flush=True)
server.serve_forever()
