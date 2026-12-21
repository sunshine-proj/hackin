"""A small in-memory stand-in for the parts of the Docker SDK that Hackin uses."""

from collections.abc import Callable
from types import SimpleNamespace
from typing import Any, cast

from docker import DockerClient
from docker.errors import APIError


class FakeContainer:
    def __init__(self, docker: "FakeDocker", name: str, labels: dict[str, str]) -> None:
        self.docker = docker
        self.name = self.id = name
        self.labels = labels
        self.attrs: dict[str, Any] = {}
        self.running = True

    def logs(self, tail: int) -> bytes:
        return b"last words"

    def exec_run(self, _command: list[str]) -> SimpleNamespace:
        return SimpleNamespace(exit_code=0 if self.docker.route_ready else 1)

    def start(self) -> None:
        self.docker.call(f"start {self.labels['org.hackin.service']}")

    def reload(self) -> None:
        health = self.docker.health.get(self.labels["org.hackin.service"], "healthy")
        self.docker.on_poll()
        self.attrs = {"State": {"Status": "running", "Health": {"Status": health}}}

    def remove(self, **_options: object) -> None:
        self.docker.call(f"remove {self.labels['org.hackin.service']}")
        self.docker.containers_by_name.pop(self.name)


class FakeNetwork:
    def __init__(self, docker: "FakeDocker", name: str, options: dict[str, Any]) -> None:
        self.docker = docker
        self.name = name
        self.options = options
        self.labels: dict[str, str] = options.get("labels", {})
        self.connected: list[str] = []
        self.attrs: dict[str, Any] = {}
        self.subnet = options["ipam"]["Config"][0]["Subnet"]
        self.reload()

    def reload(self) -> None:
        self.attrs = {
            "IPAM": {"Config": [{"Subnet": self.subnet}]},
            "Labels": self.labels,
            "Containers": {name: {} for name in self.connected},
        }

    def connect(self, container: FakeContainer) -> None:
        self.docker.call("connect proxy")
        self.connected.append(container.name)

    def disconnect(self, container: str, force: bool) -> None:
        self.connected.remove(container)

    def remove(self) -> None:
        assert not self.connected
        self.docker.networks_by_name.pop(self.name)


class FakeDocker:
    """Records calls. Set `fail_on` to a call to make Docker refuse it."""

    def __init__(self) -> None:
        self.calls: list[str] = []
        self.fail_on = ""
        self.route_ready = True
        self.health: dict[str, str] = {}
        self.volumes: dict[str, object] | None = None
        self.on_poll: Callable[[], None] = lambda: None
        self.created: dict[str, dict[str, Any]] = {}
        self.networks_by_name: dict[str, FakeNetwork] = {}
        self.containers_by_name: dict[str, FakeContainer] = {}
        proxy = {"org.hackin.platform": "test", "org.hackin.role": "lab-proxy"}
        self.containers_by_name["proxy"] = FakeContainer(self, "proxy", proxy)

        self.api = SimpleNamespace(create_endpoint_config=lambda **options: options)
        self.images = SimpleNamespace(get=self.get_image)
        self.containers = SimpleNamespace(create=self.create_container, list=self.list_containers)
        self.networks = SimpleNamespace(create=self.create_network, list=self.list_networks)

    @property
    def client(self) -> DockerClient:
        return cast(DockerClient, self)

    def call(self, name: str) -> None:
        self.calls.append(name)
        if name == self.fail_on:
            raise APIError(f"refused: {name}")

    def get_image(self, reference: str) -> Any:  # noqa: ANN401
        self.call("get image")
        return SimpleNamespace(
            id=reference, tags=[reference], attrs={"Config": {"Volumes": self.volumes}}
        )

    def create_container(self, _image: object, **options: Any) -> FakeContainer:  # noqa: ANN401
        service = options["labels"]["org.hackin.service"]
        self.call(f"create {service}")
        self.created[service] = options
        container = FakeContainer(self, options["name"], options["labels"])
        self.containers_by_name[container.name] = container
        return container

    def list_containers(
        self, filters: dict[str, Any], all: bool = False, ignore_removed: bool = False
    ) -> list[FakeContainer]:
        containers = [c for c in self.containers_by_name.values() if matches(c.labels, filters)]
        return [c for c in containers if all or c.running]

    def create_network(self, name: str, **options: Any) -> FakeNetwork:  # noqa: ANN401
        self.call("create network")
        self.networks_by_name[name] = FakeNetwork(self, name, options)
        return self.networks_by_name[name]

    def list_networks(self, filters: dict[str, Any] | None = None) -> list[FakeNetwork]:
        networks = list(self.networks_by_name.values())
        return [n for n in networks if filters is None or matches(n.labels, filters)]


def matches(labels: dict[str, str], filters: dict[str, Any]) -> bool:
    for label in filters["label"]:
        name, separator, value = label.partition("=")
        if name not in labels or (separator and labels[name] != value):
            return False
    return True
