"""Plays every published challenge on a running platform, from start to cleanup.

Usage: HACKIN_E2E_USERS="name ..." HACKIN_E2E_PASSWORD=... \
           backend/.venv/bin/python tests/e2e/play_challenges.py [challenge ID ...]

Each account plays one challenge at a time, so several accounts make this faster.
The levels of a locked path open in order, so one account plays them in order. A
level named on the command line brings the levels before it.
They must be new, because the scores are checked, and need the same password.
HACKIN_HTTP_PORT and HACKIN_LABS_PORT select the platform, as in .env.
"""

import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from queue import Queue
from typing import Any

from client import HTTP_PORT, LABS_PORT, Lab, Player, docker, docker_resources, request
from solutions import SOLUTIONS

FLAG = re.compile(r"HACKIN\{[0-9a-f]{32}\}")


def solve(lab: Lab, challenge_id: str) -> dict[str, str]:
    """Return one flag for each objective."""
    flags = {}
    for objective, text in SOLUTIONS[challenge_id](lab).items():
        found = FLAG.findall(text)
        assert found, f"{challenge_id}: no flag for {objective} in {text[:300]!r}"
        flags[objective] = found[0]
    return flags


def play(player: Player, challenge_id: str) -> str:
    challenge = player.api("GET", f"/challenges/{challenge_id}", 200)
    assert not FLAG.search(json.dumps(challenge)), "the API reveals a flag"
    hint = challenge["hints"][-1]
    began = time.monotonic()
    instance_id = player.api("POST", f"/challenges/{challenge_id}/instances", 202)["id"]
    lab = Lab(player, instance_id)
    try:
        instance = player.wait_for(instance_id, "running")
        started = time.monotonic() - began
        for objective in challenge["objectives"]:
            if objective["type"] == "check":
                result = player.submit(instance_id, objective["id"], None)
                assert not result["correct"], f"{objective['id']} is met from the start"
        flags = solve(lab, challenge_id)
        assert set(flags) == {o["id"] for o in challenge["objectives"] if o["type"] == "flag"}
        if challenge_id == "beginner-welcome-001":
            check_isolation(instance_id)
        submit(player, instance_id, challenge, hint, flags)

        before = docker_resources(instance_id)
        player.api("POST", f"/instances/{instance_id}/reset", 202)
        after_reset = player.wait_for(instance_id, "running")
        assert after_reset["expires_at"] == instance["expires_at"]
        assert not before & docker_resources(instance_id), "reset kept old resources"
        assert solve(lab, challenge_id) == flags, "the lab differs after a reset"
    finally:
        player.api("POST", f"/instances/{instance_id}/stop", 202)
        player.wait_for(instance_id, "stopped")
    assert docker_resources(instance_id) == set(), "stopping left resources behind"
    if instance["access"] == "http":
        wait_until_unreachable(instance_id)
    return f"ok  {challenge_id}: started in {started:.1f} s, solved, reset, and removed"


def submit(
    player: Player,
    instance_id: str,
    challenge: dict[str, Any],
    hint: dict[str, Any],
    flags: dict[str, str],
) -> None:
    """Solve the challenge after revealing one hint, and check the points."""

    def send(objective: str, flag: str | None) -> dict[str, Any]:
        return player.submit(instance_id, objective, flag)

    for _ in range(2):
        player.api("POST", f"/challenges/{challenge['id']}/hints/{hint['id']}/reveal", 204)
    first = challenge["objectives"][0]
    if first["type"] == "flag":
        assert send(first["id"], "HACKIN{wrong}")["correct"] is False
    for objective in challenge["objectives"]:
        result = send(objective["id"], flags.get(objective["id"]))
        assert result["points_awarded"] == objective["points"], (objective["id"], result)
    assert result["challenge_completed"]

    progress = {p["challenge_id"]: p for p in player.api("GET", "/me/progress", 200)}
    assert progress[challenge["id"]]["completed"]
    assert progress[challenge["id"]]["score"] == challenge["points"] - hint["cost"]


def check_isolation(instance_id: str) -> None:
    """The proxy joins the lab's network, but must not carry requests from labs."""
    label = f"label=org.hackin.instance={instance_id}"
    container = docker("ps", "-q", "--filter", label).stdout.strip()
    network = docker("network", "ls", "-q", "--filter", label).stdout.strip()
    members = json.loads(docker("network", "inspect", network).stdout)[0]["Containers"]
    [proxy] = [
        member["IPv4Address"].split("/")[0]
        for member_id, member in members.items()
        if not member_id.startswith(container)
    ]
    host = f"Host: {instance_id}.localhost"
    url = f"http://{proxy}:8080/"
    result = docker("exec", container, "wget", "-S", "-O-", "-T", "3", "--header", host, url)
    assert result.returncode != 0 and "404" in result.stderr, result
    for name in ("db", "backend", "challenge-engine", "host.docker.internal"):
        assert docker("exec", container, "nc", "-z", "-w", "2", name, "80").returncode != 0, name


def check_hostnames() -> None:
    """The platform must not answer to names that a hostile website could use."""
    for host in ("evil.example", f"0123456789abcdef.localhost:{HTTP_PORT}"):
        assert request(HTTP_PORT, "GET", "/api/health", host)[0] == 421, host


def wait_until_unreachable(instance_id: str) -> None:
    deadline = time.monotonic() + 5
    while request(LABS_PORT, "GET", "/", f"{instance_id}.localhost")[0] != 404:
        assert time.monotonic() < deadline, "the route still exists"
        time.sleep(0.2)


def plan(paths: list[dict[str, Any]], challenge_ids: list[str]) -> list[list[str]]:
    """Group the challenges into sequences that one account plays in order."""
    wanted = set(challenge_ids)
    sequences = []
    for path in paths:
        if not path["locked"]:
            continue
        levels = [challenge["id"] for challenge in path["challenges"]]
        named = [i for i, level in enumerate(levels) if level in wanted]
        if named:
            sequences.append(levels[: named[-1] + 1])
            wanted -= set(levels)
    return sequences + [[challenge_id] for challenge_id in sorted(wanted)]


def main() -> int:
    players = [
        Player(name, os.environ["HACKIN_E2E_PASSWORD"])
        for name in os.environ["HACKIN_E2E_USERS"].split()
    ]
    check_hostnames()
    published = {c["id"] for c in players[0].api("GET", "/challenges", 200)["challenges"]}
    assert published <= SOLUTIONS.keys(), f"no solution for {published - SOLUTIONS.keys()}"
    challenge_ids = sys.argv[1:] or sorted(published)
    sequences = plan(players[0].api("GET", "/paths", 200), challenge_ids)

    available: Queue[Player] = Queue()
    for player in players:
        available.put(player)

    def run(sequence: list[str]) -> bool:
        player = available.get()
        try:
            for challenge_id in sequence:
                try:
                    print(play(player, challenge_id), flush=True)
                except Exception as error:
                    print(f"FAILED  {challenge_id}: {type(error).__name__}: {error}", flush=True)
                    for skipped in sequence[sequence.index(challenge_id) + 1 :]:
                        print(f"FAILED  {skipped}: a level before it failed", flush=True)
                    return False
            return True
        finally:
            available.put(player)

    with ThreadPoolExecutor(len(players)) as executor:
        return 0 if all(list(executor.map(run, sequences))) else 1


if __name__ == "__main__":
    sys.exit(main())
