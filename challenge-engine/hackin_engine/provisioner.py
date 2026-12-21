"""Create and remove the Docker resources of challenge instances.

Every resource carries labels with the platform and instance. Removal finds
resources by label rather than from memory, so it can always be repeated and also
works after a crash. The control plane decides which instances should exist.
"""

import time
from collections.abc import Callable, Iterator, Mapping
from contextlib import contextmanager
from ipaddress import IPv4Network
from threading import Event, Lock
from typing import Any

import structlog
from docker import DockerClient
from docker.errors import APIError, DockerException, NotFound
from docker.models.containers import Container
from docker.models.networks import Network
from docker.types import Healthcheck, IPAMConfig, IPAMPool, LogConfig

from hackin_challenges import Challenge
from hackin_challenges.compose import ComposeService, parse_size
from hackin_challenges.manifest import CheckValidator, HttpExposure, TerminalExposure
from hackin_engine.errors import ProvisionError
from hackin_engine.images import ImageStore, parse_duration
from hackin_engine.logging import FLAG, REDACTED
from hackin_engine.routes import RouteStore, ready_command
from hackin_engine.terminal import Terminal, TerminalError, open_terminal

LABEL_PLATFORM = "org.hackin.platform"
LABEL_ROLE = "org.hackin.role"
LABEL_INSTANCE = "org.hackin.instance"
LABEL_CHALLENGE = "org.hackin.challenge"
LABEL_SERVICE = "org.hackin.service"
PROXY_ROLE = "lab-proxy"

LAB_SUBNET_PREFIX = 27
POLL_SECONDS = 0.25
SHM_BYTES = 16 * 1024**2
CHECK_SECONDS = 5
LOG_LINES = 200
MAX_LOG_BYTES = 64 * 1024

log = structlog.get_logger(__name__)


class _Operation:
    """Serializes the work on one instance and lets newer work interrupt older work."""

    def __init__(self) -> None:
        self.lock = Lock()
        self.cancelled = Event()


class Provisioner:
    def __init__(
        self,
        client: DockerClient,
        challenges: Mapping[str, Challenge],
        routes: RouteStore,
        platform: str,
        subnet_pool: IPv4Network,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._client = client
        self._challenges = challenges
        self._routes = routes
        self._platform = platform
        self._subnet_pool = subnet_pool
        self._clock = clock
        self._images = ImageStore(client)
        self._operations: dict[str, _Operation] = {}
        self._operations_lock = Lock()
        self._network_lock = Lock()

    def ping(self) -> None:
        self._client.ping()

    def knows(self, challenge_id: str) -> bool:
        return challenge_id in self._challenges

    def start(self, instance_id: str, challenge_id: str) -> None:
        """Create an instance from scratch, replacing whatever exists of it.

        Returns once every service is healthy. After a failure nothing is left behind,
        unless cleaning up fails too, in which case `remove` can be repeated.
        """
        challenge = self._challenges[challenge_id]
        with self._exclusive(instance_id) as cancelled:
            self._remove(instance_id)
            try:
                self._create(instance_id, challenge, cancelled)
            except BaseException as error:
                self._remove(instance_id)
                if isinstance(error, DockerException):
                    log.warning("start_failed", instance=instance_id, error=str(error)[:500])
                    raise ProvisionError("docker_error") from error
                raise
        log.info("instance_started", instance=instance_id, challenge=challenge_id)

    def remove(self, instance_id: str) -> None:
        """Remove everything that belongs to an instance. Safe to repeat."""
        with self._exclusive(instance_id):
            self._remove(instance_id)
        log.info("instance_removed", instance=instance_id)

    def open_terminal(self, instance_id: str) -> Terminal:
        """Open the terminal that the instance's challenge defines."""
        for container in self._containers(instance_id):
            challenge = self._challenges.get(container.labels[LABEL_CHALLENGE])
            if challenge is None:
                continue
            service = challenge.manifest.exposed_service
            if service.name == container.labels[LABEL_SERVICE] and isinstance(
                service.expose, TerminalExposure
            ):
                return open_terminal(self._client, container, service.expose.command)
        raise TerminalError("the instance has no terminal")

    def reconcile(self) -> dict[str, bool]:
        """Return the instances that exist, and whether each one still works.

        A lab loses its connection to the proxy when the proxy container is replaced.
        That is repaired here, because the lab itself is intact.
        """
        labels = [f"{LABEL_PLATFORM}={self._platform}", LABEL_INSTANCE]
        filters: dict[str, str | list[str] | bool] = {"label": labels}
        found = {
            container.labels[LABEL_INSTANCE]
            for container in self._client.containers.list(
                all=True, filters=filters, ignore_removed=True
            )
        }
        for network in self._client.networks.list(filters=filters):
            found.add(network.attrs["Labels"][LABEL_INSTANCE])
        return {instance_id: self._check(instance_id) for instance_id in sorted(found)}

    def _check(self, instance_id: str) -> bool:
        with self._operations_lock:
            if instance_id in self._operations:
                return True  # It is being started or removed right now.
        with self._exclusive(instance_id):
            labels = [f"{LABEL_PLATFORM}={self._platform}", f"{LABEL_INSTANCE}={instance_id}"]
            running = self._client.containers.list(filters={"label": labels}, ignore_removed=True)
            networks = self._client.networks.list(filters={"label": labels})
            if not running or not networks:
                return False
            challenge = self._challenges.get(running[0].labels[LABEL_CHALLENGE])
            services = {container.labels[LABEL_SERVICE] for container in running}
            if challenge is None or services != set(challenge.compose.services):
                return False
            try:
                self._repair_route(instance_id, challenge, networks[0])
            except (ProvisionError, DockerException) as error:
                # A missing proxy is not the lab's fault, so try again next time.
                log.warning("route_repair_failed", instance=instance_id, error=str(error)[:200])
            return True

    def _repair_route(self, instance_id: str, challenge: Challenge, network: Network) -> None:
        exposed = challenge.manifest.exposed_service
        if not isinstance(exposed.expose, HttpExposure):
            return
        network.reload()
        connected = network.attrs.get("Containers") or {}
        proxies = self._proxies()
        if self._routes.exists(instance_id) and all(proxy.id in connected for proxy in proxies):
            return
        for proxy in proxies:
            if proxy.id not in connected:
                network.connect(proxy)
        target = container_name(self._platform, instance_id, exposed.name)
        self._routes.add(instance_id, f"http://{target}:{exposed.expose.port}")
        log.info("route_repaired", instance=instance_id)

    def run_check(self, instance_id: str, objective_id: str) -> bool:
        """Run the command that decides whether an objective is met."""
        for container in self._containers(instance_id):
            challenge = self._challenges.get(container.labels[LABEL_CHALLENGE])
            for validator in challenge.manifest.validation if challenge else []:
                if (
                    isinstance(validator, CheckValidator)
                    and validator.objective == objective_id
                    and validator.service == container.labels[LABEL_SERVICE]
                ):
                    return run_with_limit(container, validator.command)
        raise ProvisionError("check_unavailable")

    def read_logs(self, instance_id: str) -> dict[str, str]:
        """Return the last output of each service, without flags and control characters."""
        return {
            container.labels[LABEL_SERVICE]: clean_output(container.logs(tail=LOG_LINES))
            for container in self._containers(instance_id, stopped=True)
        }

    def _containers(self, instance_id: str, stopped: bool = False) -> list[Container]:
        labels = [f"{LABEL_PLATFORM}={self._platform}", f"{LABEL_INSTANCE}={instance_id}"]
        return self._client.containers.list(
            all=stopped, filters={"label": labels}, ignore_removed=True
        )

    @contextmanager
    def _exclusive(self, instance_id: str) -> Iterator[Event]:
        with self._operations_lock:
            previous = self._operations.get(instance_id)
            operation = _Operation()
            operation.lock.acquire()
            self._operations[instance_id] = operation
        try:
            if previous is not None:
                previous.cancelled.set()
                with previous.lock:
                    pass
            yield operation.cancelled
        finally:
            operation.lock.release()
            with self._operations_lock:
                if self._operations.get(instance_id) is operation:
                    del self._operations[instance_id]

    def _create(self, instance_id: str, challenge: Challenge, cancelled: Event) -> None:
        def check_cancelled() -> None:
            if cancelled.is_set():
                raise ProvisionError("cancelled")

        images = {}
        for name in challenge.compose.services:
            check_cancelled()
            images[name] = self._images.prepare(challenge, name)

        labels = {
            LABEL_PLATFORM: self._platform,
            LABEL_INSTANCE: instance_id,
            LABEL_CHALLENGE: challenge.manifest.id,
        }
        check_cancelled()
        network = self._create_network(instance_id, labels)
        deadline = self._clock() + challenge.manifest.deployment.startup_timeout_seconds
        for group in challenge.compose.start_order():
            containers = []
            for name in group:
                check_cancelled()
                options = container_options(name, challenge.compose.services[name])
                container = self._client.containers.create(
                    images[name],
                    name=container_name(self._platform, instance_id, name),
                    labels={**labels, LABEL_SERVICE: name},
                    network=network.name,
                    networking_config={
                        str(network.name): self._client.api.create_endpoint_config(aliases=[name])
                    },
                    **options,
                )
                container.start()
                containers.append(container)
            for container in containers:
                self._wait_until_healthy(container, deadline, check_cancelled)

        exposed = challenge.manifest.exposed_service
        if isinstance(exposed.expose, HttpExposure):
            target = container_name(self._platform, instance_id, exposed.name)
            url = f"http://{target}:{exposed.expose.port}"
            self._publish(instance_id, network, url, deadline, check_cancelled)

    def _publish(
        self,
        instance_id: str,
        network: Network,
        url: str,
        deadline: float,
        check_cancelled: Callable[[], None],
    ) -> None:
        """Route the instance's address to a service, and wait until the proxy does so."""
        proxies = self._connect_proxy(network)
        self._routes.add(instance_id, url)
        for proxy in proxies:
            while proxy.exec_run(ready_command(instance_id)).exit_code != 0:
                check_cancelled()
                if self._clock() >= deadline:
                    raise ProvisionError("proxy_unavailable")
                time.sleep(POLL_SECONDS)

    def _create_network(self, instance_id: str, labels: dict[str, str]) -> Network:
        with self._network_lock:
            used = [
                IPv4Network(config["Subnet"])
                for network in self._client.networks.list()
                for config in (network.attrs.get("IPAM") or {}).get("Config") or []
                if ":" not in config.get("Subnet", ":")
            ]
            for subnet in self._subnet_pool.subnets(new_prefix=LAB_SUBNET_PREFIX):
                if any(subnet.overlaps(other) for other in used):
                    continue
                return self._client.networks.create(
                    f"{self._platform}-lab-{instance_id}",
                    driver="bridge",
                    # Internal networks have no route to the internet. The isolated gateway
                    # mode also removes the host's own address, so labs cannot reach
                    # services that listen on the host.
                    internal=True,
                    options={"com.docker.network.bridge.gateway_mode_ipv4": "isolated"},
                    enable_ipv6=False,
                    ipam=IPAMConfig(pool_configs=[IPAMPool(subnet=str(subnet))]),
                    labels=labels,
                )
        raise ProvisionError("no_subnet_available")

    def _wait_until_healthy(
        self, container: Container, deadline: float, check_cancelled: Callable[[], None]
    ) -> None:
        while True:
            check_cancelled()
            container.reload()
            state = container.attrs["State"]
            health = (state.get("Health") or {}).get("Status")
            if state["Status"] == "running" and health == "healthy":
                return
            if state["Status"] in ("exited", "dead") or health == "unhealthy":
                log.warning(
                    "service_unhealthy",
                    container=container.name,
                    status=state["Status"],
                    exit_code=state.get("ExitCode"),
                    output=container.logs(tail=20).decode(errors="replace")[-2000:],
                )
                raise ProvisionError("unhealthy")
            if self._clock() >= deadline:
                log.warning(
                    "startup_timeout",
                    container=container.name,
                    output=container.logs(tail=20).decode(errors="replace")[-2000:],
                )
                raise ProvisionError("startup_timeout")
            time.sleep(POLL_SECONDS)

    def _proxies(self) -> list[Container]:
        labels = [f"{LABEL_PLATFORM}={self._platform}", f"{LABEL_ROLE}={PROXY_ROLE}"]
        return self._client.containers.list(filters={"label": labels})

    def _connect_proxy(self, network: Network) -> list[Container]:
        proxies = self._proxies()
        if not proxies:
            raise ProvisionError("proxy_unavailable")
        for proxy in proxies:
            network.connect(proxy)
        return proxies

    def _remove(self, instance_id: str) -> None:
        self._routes.remove(instance_id)
        filters: dict[str, str | list[str] | bool] = {
            "label": [f"{LABEL_PLATFORM}={self._platform}", f"{LABEL_INSTANCE}={instance_id}"]
        }
        for container in self._client.containers.list(
            all=True, filters=filters, ignore_removed=True
        ):
            with ignore_missing():
                container.remove(force=True, v=True)
        for network in self._client.networks.list(filters=filters):
            with ignore_missing():
                network.reload()
                # Only the proxy can still be connected, and it must keep running.
                for container_id in network.attrs.get("Containers") or {}:
                    with ignore_missing():
                        network.disconnect(container_id, force=True)
                network.remove()


def run_with_limit(container: Container, command: list[str]) -> bool:
    limit = ["timeout", "-s", "KILL", str(CHECK_SECONDS)]
    exit_code = container.exec_run([*limit, *command]).exit_code
    if exit_code not in (0, 1):
        # 1 means "not met". Anything else is a mistake in the check, or a timeout.
        log.warning("check_failed", container=container.name, exit_code=exit_code)
    return exit_code == 0


def clean_output(output: bytes) -> str:
    """Make untrusted output safe to display, and remove flags from it."""
    text = output[-MAX_LOG_BYTES:].decode(errors="replace")
    printable = "".join(c for c in text if c in "\n\t" or c.isprintable())
    return FLAG.sub(REDACTED, printable)


@contextmanager
def ignore_missing() -> Iterator[None]:
    """Ignore resources that are already gone or are being removed."""
    try:
        yield
    except NotFound:
        pass
    except APIError as error:
        if error.status_code != 409 or "already in progress" not in str(error):
            raise


def container_name(platform: str, instance_id: str, service: str) -> str:
    return f"{platform}-lab-{instance_id}-{service}"


def container_options(name: str, service: ComposeService) -> dict[str, Any]:
    """Translate a validated service, adding the baseline that applies to every lab."""
    memory = parse_size(service.mem_limit)
    check = service.healthcheck
    return {
        "hostname": name,
        "command": service.command,
        "entrypoint": service.entrypoint,
        "working_dir": service.working_dir,
        "environment": {key: str(value) for key, value in service.environment.items()},
        "user": service.user,
        "read_only": True,
        "tmpfs": dict(mount.split(":", 1) for mount in service.tmpfs),
        "mem_limit": memory,
        "memswap_limit": memory,  # Equal to the memory limit, so no swap can be used.
        "nano_cpus": int(service.cpus * 10**9),
        "pids_limit": service.pids_limit,
        "shm_size": SHM_BYTES,
        "privileged": False,
        # Collects processes that are left behind, for example by closed terminals.
        "init": True,
        "cap_drop": ["ALL"],
        "security_opt": ["no-new-privileges:true"],
        "restart_policy": {"Name": "no"},
        "log_config": LogConfig(type="json-file", config={"max-size": "1m", "max-file": "2"}),
        "healthcheck": Healthcheck(
            test=check.test,
            interval=parse_duration(check.interval),
            timeout=parse_duration(check.timeout),
            retries=check.retries,
            start_period=parse_duration(check.start_period) if check.start_period else 0,
        ),
    }
