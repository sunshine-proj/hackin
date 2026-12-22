import http.server
import os
import subprocess
import threading
import time
import urllib.parse

RULES_PATH = "/srv/jobs/rules.txt"


class Handler(http.server.BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="text/plain"):
        data = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass

    def do_GET(self):
        url = urllib.parse.urlsplit(self.path)
        if url.path == "/health":
            return self._send(200, "ok\n")
        if url.path == "/rules":
            return self._send(200, open(RULES_PATH).read())
        if url.path == "/run":
            job = urllib.parse.parse_qs(url.query).get("job", [""])[0]
            # The rule: a job name must start with the word report.
            if not job.startswith("report"):
                return self._send(403, "A job name must start with report\n")
            try:
                return self._send(200, open(os.path.join("/srv/jobs/reports", job + ".txt")).read())
            except OSError:
                return self._send(404, "No such job\n")
        self._send(404, "Not found\n")


http.server.ThreadingHTTPServer(("0.0.0.0", 9000), Handler).serve_forever()
