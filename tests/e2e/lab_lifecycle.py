"""Plays the welcome challenge on a running platform, from start to cleanup.

Usage: HACKIN_E2E_USER=... HACKIN_E2E_PASSWORD=... python3 tests/e2e/lab_lifecycle.py

HACKIN_HTTP_PORT and HACKIN_LABS_PORT select the platform, as in .env. The account
must not have an active lab. The lab is always stopped at the end.
"""

import hashlib
import http.client
import json
import os
import re
import subprocess
import time
from pathlib import Path
from typing import Any

HTTP_PORT = int(os.environ.get("HACKIN_HTTP_PORT", "8480"))
LABS_PORT = int(os.environ.get("HACKIN_LABS_PORT", "8481"))
CHALLENGE = "beginner-welcome-001"
MANIFEST = Path(__file__).parents[2] / "challenges/beginner/welcome/challenge.yml"
FLAG = re.compile(r"HACKIN\{[^}]+\}")

cookie = ""


def request(
    port: int, method: str, path: str, host: str | None = None, body: object = None
) -> tuple[int, dict[str, str], str]:
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    headers = {"Host": host or f"127.0.0.1:{port}"}
    if port == HTTP_PORT:
        headers |= {"Cookie": cookie, "Content-Type": "application/json"}
    data = json.dumps(body) if body is not None else None
    connection.request(method, path, data, headers)
    response = connection.getresponse()
    result = response.status, {k.lower(): v for k, v in response.getheaders()}, response.read().decode()
    connection.close()
    return result


def api(method: str, path: str, expected: int, body: object = None) -> Any:
    status, _, text = request(HTTP_PORT, method, f"/api{path}", body=body)
    assert status == expected, f"{method} {path}: {status} {text}"
    return json.loads(text) if text else None


def sign_in() -> None:
    global cookie
    user = {"username": os.environ["HACKIN_E2E_USER"], "password": os.environ["HACKIN_E2E_PASSWORD"]}
    status, headers, text = request(HTTP_PORT, "POST", "/api/session", body=user)
    assert status == 200, f"sign-in failed: {status} {text}"
    cookie = headers["set-cookie"].split(";")[0]


def wait_for(instance_id: str, state: str) -> dict[str, Any]:
    deadline = time.monotonic() + 90
    while time.monotonic() < deadline:
        instance: dict[str, Any] = api("GET", f"/instances/{instance_id}", 200)
        if instance["state"] == state:
            return instance
        assert instance["state"] in ("starting", "stopping"), instance
        time.sleep(0.5)
    raise AssertionError(f"timed out waiting for {state}")


def lab(instance_id: str, path: str) -> tuple[int, dict[str, str], str]:
    host = f"{instance_id}.localhost:{LABS_PORT}"
    deadline = time.monotonic() + 5
    while True:  # The proxy notices a new route shortly after the lab is ready.
        result = request(LABS_PORT, "GET", path, host)
        if result[0] == 200 or time.monotonic() > deadline:
            return result
        time.sleep(0.2)


def docker(*arguments: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["docker", *arguments], capture_output=True, text=True, timeout=30)


def resources(instance_id: str) -> list[str]:
    label = f"label=org.hackin.instance={instance_id}"
    found = docker("ps", "-aq", "--filter", label).stdout
    found += docker("network", "ls", "-q", "--filter", label).stdout
    return found.split()


def find_flags(instance_id: str) -> list[str]:
    status, headers, page = lab(instance_id, "/")
    assert status == 200, status
    robots = lab(instance_id, "/robots.txt")[2]
    hidden = lab(instance_id, robots.split("Disallow: ")[1].strip())[2]
    flags = FLAG.findall(page + headers["x-welcome"] + hidden)
    found = {hashlib.sha256(flag.encode()).hexdigest() for flag in flags}
    assert found == set(re.findall(r"sha256: ([0-9a-f]{64})", MANIFEST.read_text()))
    return flags


def play(instance_id: str, flags: list[str]) -> None:
    """Solve every objective. Works for accounts that have already done so, too."""

    def submit(objective: str, flag: str) -> dict[str, Any]:
        path = f"/instances/{instance_id}/objectives/{objective}/submit"
        result: dict[str, Any] = api("POST", path, 200, {"flag": flag})
        return result

    before = api("GET", "/me/score", 200)["total"]
    api("POST", f"/challenges/{CHALLENGE}/hints/robots/reveal", 204)
    api("POST", f"/challenges/{CHALLENGE}/hints/robots/reveal", 204)
    objectives = ("page-source", "response-header", "hidden-page")
    wrong = submit(objectives[0], "HACKIN{wrong}")
    assert (wrong["correct"], wrong["points_awarded"]) == (False, 0)
    awarded = 0
    for objective, flag in zip(objectives, flags, strict=True):
        result = submit(objective, flag)
        assert result["correct"], objective
        awarded += result["points_awarded"]
    assert result["challenge_completed"]
    assert submit(objectives[0], flags[0])["points_awarded"] == 0

    # 30 points for the objectives, less 2 for the hint, unless this was done before.
    assert awarded in (0, 30), awarded
    assert api("GET", "/me/score", 200)["total"] - before == (28 if awarded else 0)
    [progress] = [p for p in api("GET", "/me/progress", 200) if p["challenge_id"] == CHALLENGE]
    assert progress["completed"] and progress["score"] == 28, progress


def check_isolation(instance_id: str) -> None:
    """The proxy joins the lab's network, but must not carry requests from labs."""
    container = docker(
        "ps", "-q", "--filter", f"label=org.hackin.instance={instance_id}"
    ).stdout.strip()
    networks = json.loads(
        docker("inspect", "-f", "{{json .NetworkSettings.Networks}}", container).stdout
    )
    members = json.loads(docker("network", "inspect", next(iter(networks))).stdout)[0]["Containers"]
    [proxy] = [m["IPv4Address"].split("/")[0] for k, m in members.items() if container not in k[:12]]
    result = docker(
        "exec", container, "wget", "-S", "-O-", "-T", "3",
        "--header", f"Host: {instance_id}.localhost", f"http://{proxy}:8080/",
    )  # fmt: skip
    assert result.returncode != 0 and "404" in result.stderr, result
    for name in ("db", "backend", "challenge-engine", "host.docker.internal"):
        assert docker("exec", container, "nc", "-z", "-w", "2", name, "80").returncode != 0, name


def main() -> None:
    sign_in()
    began = time.monotonic()
    instance_id = api("POST", f"/challenges/{CHALLENGE}/instances", 202)["id"]
    try:
        instance = wait_for(instance_id, "running")
        print(f"started in {time.monotonic() - began:.1f} s")
        assert instance["url"] == f"http://{instance_id}.localhost:{LABS_PORT}/"
        flags = find_flags(instance_id)
        print("the lab is reachable and all flags can be found")
        play(instance_id, flags)
        print("flags and hints are scored once")
        check_isolation(instance_id)
        print("the lab cannot use the proxy or reach the platform")
        api("POST", f"/challenges/{CHALLENGE}/instances", 409)
        assert request(LABS_PORT, "GET", "/", "unknown.localhost")[0] == 404

        before = resources(instance_id)
        api("POST", f"/instances/{instance_id}/reset", 202)
        wait_for(instance_id, "running")
        assert not set(before) & set(resources(instance_id)), "reset kept old resources"
        find_flags(instance_id)
        print("reset replaced the lab")
    finally:
        api("POST", f"/instances/{instance_id}/stop", 202)
        wait_for(instance_id, "stopped")
    assert resources(instance_id) == []
    host = f"{instance_id}.localhost"
    deadline = time.monotonic() + 5
    while request(LABS_PORT, "GET", "/", host)[0] != 404:
        assert time.monotonic() < deadline, "the route still exists"
        time.sleep(0.2)
    print("stop removed everything")


if __name__ == "__main__":
    main()
