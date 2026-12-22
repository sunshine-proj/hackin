import http.server
import os
import subprocess
import threading
import time
import urllib.parse

SCHEDULE = {"cleanup": {"every_seconds": 5, "owner": "jobs", "note": "Scheduled by the office. Review tag: HACKIN{e75e0e4ed25f3758832b13a6b9fc0ad6}"}}
REVIEW = {"cleanup": "Last review of the program. Tag: HACKIN{a8fff6cefbb157b38fbace4a5dde1c8f}"}
PROGRAMS = "/srv/jobs/programs"
LOGS = "/srv/jobs/logs"


def run_schedule():
    # Runs each job's program as the service's user, and keeps its output in the log.
    while True:
        for name, job in SCHEDULE.items():
            result = subprocess.run(["sh", os.path.join(PROGRAMS, name + ".sh")], capture_output=True, text=True, timeout=5)
            with open(os.path.join(LOGS, name + ".log"), "w") as log:
                log.write(result.stdout + result.stderr)
        time.sleep(5)


threading.Thread(target=run_schedule, daemon=True).start()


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
        if url.path == "/schedule":
            return self._send(200, repr(SCHEDULE) + "\n")
        if url.path.startswith("/programs/"):
            name = url.path.split("/")[-1]
            if name not in REVIEW:
                return self._send(404, "No such program\n")
            return self._send(200, "owner: jobs\nmode: 0666\nreview: " + REVIEW[name] + "\n")
        if url.path.startswith("/logs/"):
            name = url.path.split("/")[-1]
            try:
                return self._send(200, open(os.path.join(LOGS, name + ".log")).read())
            except OSError:
                return self._send(404, "No log yet\n")
        self._send(404, "Not found\n")

    def do_PUT(self):
        url = urllib.parse.urlsplit(self.path)
        name = url.path.split("/")[-1]
        if not url.path.startswith("/programs/") or name not in REVIEW:
            return self._send(404, "No such program\n")
        body = self.rfile.read(int(self.headers.get("Content-Length", "0")))
        # Nothing checks the program that is written, and the scheduler runs it as is.
        with open(os.path.join(PROGRAMS, name + ".sh"), "wb") as program:
            program.write(body)
        self._send(200, "Saved. It runs at the next schedule.\n")


http.server.ThreadingHTTPServer(("0.0.0.0", 9000), Handler).serve_forever()
