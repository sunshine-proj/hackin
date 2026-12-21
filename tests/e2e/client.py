"""A player that uses a running platform over HTTP, as a browser would."""

import http.client
import json
import os
import re
import subprocess
import time
from typing import Any

from websockets.sync.client import connect

HTTP_PORT = int(os.environ.get("HACKIN_HTTP_PORT", "8480"))
LABS_PORT = int(os.environ.get("HACKIN_LABS_PORT", "8481"))
LAB_TIMEOUT_SECONDS = 180

Response = tuple[int, dict[str, str], str]


def request(
    port: int,
    method: str,
    path: str,
    host: str,
    headers: dict[str, str] | None = None,
    body: str | None = None,
) -> Response:
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=15)
    connection.request(method, path, body, {"Host": host, **(headers or {})})
    response = connection.getresponse()
    received = {name.lower(): value for name, value in response.getheaders()}
    result = response.status, received, response.read().decode()
    connection.close()
    return result


class Player:
    def __init__(self, username: str, password: str) -> None:
        self.cookie = ""
        self.host = f"127.0.0.1:{HTTP_PORT}"
        credentials = json.dumps({"username": username, "password": password})
        status, headers, text = self._send("POST", "/session", credentials)
        assert status == 200, f"sign-in failed: {status} {text}"
        self.cookie = headers["set-cookie"].split(";")[0]

    def _send(self, method: str, path: str, body: str | None = None) -> Response:
        headers = {"Cookie": self.cookie, "Content-Type": "application/json"}
        return request(HTTP_PORT, method, f"/api{path}", self.host, headers, body)

    def api(self, method: str, path: str, expected: int, body: object = None) -> Any:
        data = json.dumps(body) if body is not None else None
        status, _, text = self._send(method, path, data)
        assert status == expected, f"{method} {path}: {status} {text}"
        return json.loads(text) if text else None

    def submit(self, instance_id: str, objective: str, flag: str | None) -> dict[str, Any]:
        """Submit a flag, or have the lab checked, waiting out the platform's rate limit."""
        action = "check" if flag is None else "submit"
        path = f"/instances/{instance_id}/objectives/{objective}/{action}"
        body = None if flag is None else json.dumps({"flag": flag})
        deadline = time.monotonic() + 90
        while True:
            status, _, text = self._send("POST", path, body)
            if status != 429 or time.monotonic() > deadline:
                break
            time.sleep(5)
        assert status == 200, f"{path}: {status} {text}"
        result: dict[str, Any] = json.loads(text)
        return result

    def wait_for(self, instance_id: str, state: str) -> dict[str, Any]:
        deadline = time.monotonic() + LAB_TIMEOUT_SECONDS
        while time.monotonic() < deadline:
            instance: dict[str, Any] = self.api("GET", f"/instances/{instance_id}", 200)
            if instance["state"] == state:
                return instance
            assert instance["state"] in ("starting", "stopping"), instance
            time.sleep(0.5)
        raise AssertionError(f"timed out waiting for {state}")

    def run_in_terminal(self, instance_id: str, command: str) -> str:
        """Run one command in the lab's terminal and return its output."""
        url = f"ws://{self.host}/api/instances/{instance_id}/terminal"
        headers = {"Cookie": self.cookie}
        with connect(
            url, origin=f"http://{self.host}", additional_headers=headers, proxy=None
        ) as terminal:
            # The marker is split, so that it does not match the echoed command itself.
            terminal.send(f"{command}; echo do''ne\n".encode())
            output = ""
            while not re.search(r"[\r\n]done\r?\n", output):
                data = terminal.recv(timeout=15)
                output += data if isinstance(data, str) else data.decode()
        return output


class Lab:
    """Access to one running lab through the lab proxy."""

    def __init__(self, player: Player, instance_id: str) -> None:
        self.player = player
        self.instance_id = instance_id

    def request(
        self,
        path: str,
        method: str = "GET",
        headers: dict[str, str] | None = None,
        body: str | None = None,
    ) -> Response:
        host = f"{self.instance_id}.localhost:{LABS_PORT}"
        return request(LABS_PORT, method, path, host, headers, body)

    def run(self, command: str) -> str:
        return self.player.run_in_terminal(self.instance_id, command)


def docker(*arguments: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["docker", *arguments], capture_output=True, text=True, timeout=30)


def docker_resources(instance_id: str) -> set[str]:
    label = f"label=org.hackin.instance={instance_id}"
    found = docker("ps", "-aq", "--filter", label).stdout
    found += docker("network", "ls", "-q", "--filter", label).stdout
    return set(found.split())
