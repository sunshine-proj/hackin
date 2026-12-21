"""Checks that docker-compose.yml keeps the platform's security boundaries.

Needs the Docker Compose plugin to parse the file, but starts no containers.
"""

import json
import os
import subprocess
import unittest
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent


def load_config() -> dict[str, Any]:
    command = ["docker", "compose", "--env-file", os.devnull, "config", "--format", "json"]
    env = {**os.environ, "HACKIN_DB_PASSWORD": "test-only"}
    result = subprocess.run(command, cwd=ROOT, env=env, check=True, capture_output=True, text=True)
    return json.loads(result.stdout)


class PlatformComposeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.config = load_config()
        cls.services = cls.config["services"]

    def networks(self, service: str) -> set[str]:
        return set(self.services[service]["networks"])

    def test_only_the_frontend_and_lab_proxy_publish_ports_and_only_on_loopback(self) -> None:
        published = {
            name: [port.get("host_ip") for port in service["ports"]]
            for name, service in self.services.items()
            if service.get("ports")
        }
        self.assertEqual(published, {"frontend": ["127.0.0.1"], "lab-proxy": ["127.0.0.1"]})

    def test_only_the_provisioner_mounts_a_host_path_the_docker_socket(self) -> None:
        binds = [
            (name, volume["source"])
            for name, service in self.services.items()
            for volume in service.get("volumes", [])
            if volume["type"] != "volume"
        ]
        self.assertEqual(binds, [("challenge-engine", "/var/run/docker.sock")])

    def test_every_service_has_resource_and_log_limits(self) -> None:
        for name, service in self.services.items():
            with self.subTest(service=name):
                self.assertIn("mem_limit", service)
                self.assertIn("pids_limit", service)
                self.assertIn("max-size", service["logging"]["options"])

    def test_no_service_is_privileged(self) -> None:
        for name, service in self.services.items():
            with self.subTest(service=name):
                self.assertFalse(service.get("privileged", False))
                self.assertNotIn("network_mode", service)
                self.assertNotIn("cap_add", service)

    def test_only_publishing_networks_have_outside_access(self) -> None:
        external = {n for n, net in self.config["networks"].items() if not net.get("internal")}
        self.assertEqual(external, {"edge", "labs"})
        self.assertEqual({s for s in self.services if "edge" in self.networks(s)}, {"frontend"})

    def test_the_lab_proxy_shares_no_network_with_the_platform(self) -> None:
        self.assertEqual({s for s in self.services if "labs" in self.networks(s)}, {"lab-proxy"})
        self.assertEqual(self.networks("lab-proxy"), {"labs"})

    def test_the_provisioner_and_frontend_cannot_reach_the_database(self) -> None:
        self.assertEqual(self.networks("db"), {"data"})
        self.assertEqual(self.networks("challenge-engine"), {"provisioning"})
        self.assertEqual(self.networks("frontend"), {"edge", "app"})


if __name__ == "__main__":
    unittest.main()
