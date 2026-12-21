"""Receives requests and calls the other files. This file needs no change."""

import importlib
import os
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

PARTS = {"/notes": "notes", "/greeting": "greeting", "/calculator": "calculator"}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        url = urlsplit(self.path)
        text = parse_qs(url.query, keep_blank_values=True).get("text", [""])[0]
        if url.path not in PARTS:
            return self.answer(404, "Not found")
        try:
            # Loaded again for each request, so that a saved change works at once.
            module = importlib.reload(importlib.import_module(PARTS[url.path]))
            self.answer(200, str(module.run(text)))
        except ValueError as error:
            self.answer(400, f"Error: {error}")
        except Exception:
            traceback.print_exc()
            self.answer(500, "Error: something went wrong")

    def answer(self, status: int, text: str) -> None:
        body = text.encode()
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *arguments: object) -> None:
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", int(os.environ.get("PORT", "8080"))), Handler).serve_forever()
