"""Routes for the lab proxy, written as Traefik file provider configuration."""

import json
from ipaddress import IPv4Network
from pathlib import Path

# Answered by the proxy itself, and only from inside its container, once it has
# loaded an instance's routes.
READY_PATH = "/.hackin-ready"


def ready_command(instance_id: str) -> list[str]:
    """A command that succeeds in the proxy container once the instance is routed."""
    host = f"Host: {instance_id}.localhost"
    url = f"http://127.0.0.1:8080{READY_PATH}"
    return ["wget", "-q", "-T", "2", "-O", "/dev/null", "--header", host, url]


class RouteStore:
    """One file per instance in a directory that the proxy watches."""

    def __init__(self, directory: Path, lab_subnets: IPv4Network) -> None:
        self._directory = directory
        self._lab_subnets = lab_subnets

    def add(self, instance_id: str, target: str) -> None:
        name = f"lab-{instance_id}"
        # The proxy joins every lab network. Refusing clients in the lab subnets stops
        # one lab from reaching another through it.
        rule = f"HostRegexp(`^{instance_id}\\.localhost$`) && !ClientIP(`{self._lab_subnets}`)"
        ready = f"Host(`{instance_id}.localhost`) && Path(`{READY_PATH}`) && ClientIP(`127.0.0.1`)"
        config = {
            "http": {
                "routers": {
                    name: {"rule": rule, "service": name, "entryPoints": ["labs"]},
                    f"{name}-ready": {
                        "rule": ready,
                        "service": "ping@internal",
                        "entryPoints": ["labs"],
                        "priority": 1000,
                    },
                },
                "services": {name: {"loadBalancer": {"servers": [{"url": target}]}}},
            }
        }
        # Renaming keeps the proxy from reading a partly written file. JSON is valid YAML.
        temporary = self._directory / f".{instance_id}.tmp"
        temporary.write_text(json.dumps(config), encoding="utf-8")
        temporary.chmod(0o644)
        temporary.replace(self._path(instance_id))

    def exists(self, instance_id: str) -> bool:
        return self._path(instance_id).exists()

    def remove(self, instance_id: str) -> None:
        self._path(instance_id).unlink(missing_ok=True)

    def _path(self, instance_id: str) -> Path:
        return self._directory / f"{instance_id}.yml"
