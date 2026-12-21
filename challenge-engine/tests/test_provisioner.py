import json
from ipaddress import IPv4Network
from pathlib import Path
from threading import Event, Thread

import pytest
from fake_docker import FakeDocker

from hackin_challenges import Challenge
from hackin_engine.errors import ProvisionError
from hackin_engine.images import hash_directory
from hackin_engine.provisioner import Provisioner
from hackin_engine.routes import RouteStore

ID = "0123456789abcdef"
OTHER = "f" * 16
CHALLENGE = "beginner-example-001"


@pytest.fixture
def docker() -> FakeDocker:
    return FakeDocker()


@pytest.fixture
def provisioner(docker: FakeDocker, example: Challenge, routes_directory: Path) -> Provisioner:
    return make_provisioner(docker, example, routes_directory)


def make_provisioner(
    docker: FakeDocker, example: Challenge, routes: Path, pool: str = "10.9.0.0/26"
) -> Provisioner:
    subnets = IPv4Network(pool)
    ticks = iter(range(10**6))
    return Provisioner(
        docker.client,
        {CHALLENGE: example},
        RouteStore(routes, subnets),
        "test",
        subnets,
        clock=lambda: float(next(ticks)),
    )


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("hackin_engine.provisioner.POLL_SECONDS", 0)


def assert_clean(docker: FakeDocker, routes: Path) -> None:
    assert list(docker.containers_by_name) == ["proxy"]
    assert docker.networks_by_name == {}
    assert list(routes.iterdir()) == []


def test_services_start_in_order_and_become_reachable(
    provisioner: Provisioner, docker: FakeDocker, routes_directory: Path
) -> None:
    provisioner.start(ID, CHALLENGE)

    starts = [call for call in docker.calls if call.startswith(("start", "connect"))]
    assert starts == ["start db", "start web", "connect proxy"]
    route = json.loads((routes_directory / f"{ID}.yml").read_text())["http"]
    server = route["services"][f"lab-{ID}"]["loadBalancer"]["servers"][0]["url"]
    assert server == f"http://test-lab-{ID}-web:8080"
    rule = route["routers"][f"lab-{ID}"]["rule"]
    assert f"^{ID}\\.localhost$" in rule and "!ClientIP(`10.9.0.0/26`)" in rule


def test_every_container_gets_the_security_baseline(
    provisioner: Provisioner, docker: FakeDocker
) -> None:
    provisioner.start(ID, CHALLENGE)

    for service in ("web", "db"):
        options = docker.created[service]
        assert options["read_only"] is True
        assert options["privileged"] is False
        assert options["cap_drop"] == ["ALL"]
        assert options["security_opt"] == ["no-new-privileges:true"]
        assert options["mem_limit"] == options["memswap_limit"] == 64 * 1024**2
        assert options["nano_cpus"] == 250_000_000
        assert options["pids_limit"] == 64
        assert options["user"] not in ("", "root", "0:0")
        assert not {"ports", "volumes", "mounts", "devices", "cap_add"} & options.keys()
    network = docker.networks_by_name[f"test-lab-{ID}"].options
    assert network["internal"] is True
    assert "isolated" in network["options"].values()


@pytest.mark.parametrize(
    "failure",
    ["get image", "create network", "create db", "start db", "create web", "connect proxy"],
)
def test_a_failed_start_leaves_nothing_behind(
    provisioner: Provisioner, docker: FakeDocker, routes_directory: Path, failure: str
) -> None:
    docker.fail_on = failure

    with pytest.raises(ProvisionError):
        provisioner.start(ID, CHALLENGE)

    assert failure in docker.calls
    assert_clean(docker, routes_directory)


@pytest.mark.parametrize(
    ("health", "code"), [("unhealthy", "unhealthy"), ("starting", "startup_timeout")]
)
def test_a_service_that_never_becomes_healthy_fails_the_start(
    provisioner: Provisioner, docker: FakeDocker, routes_directory: Path, health: str, code: str
) -> None:
    docker.health["web"] = health

    with pytest.raises(ProvisionError, match=code):
        provisioner.start(ID, CHALLENGE)

    assert_clean(docker, routes_directory)


def test_a_lab_is_not_ready_until_the_proxy_routes_to_it(
    provisioner: Provisioner, docker: FakeDocker, routes_directory: Path
) -> None:
    docker.route_ready = False

    with pytest.raises(ProvisionError, match="proxy_unavailable"):
        provisioner.start(ID, CHALLENGE)

    assert_clean(docker, routes_directory)


def test_images_with_uncovered_volumes_are_refused(
    provisioner: Provisioner, docker: FakeDocker
) -> None:
    docker.volumes = {"/var/lib/data": {}}

    with pytest.raises(ProvisionError, match="image_not_allowed"):
        provisioner.start(ID, CHALLENGE)


def test_removal_is_idempotent_and_leaves_other_instances_alone(
    provisioner: Provisioner, docker: FakeDocker, routes_directory: Path
) -> None:
    provisioner.start(ID, CHALLENGE)
    provisioner.start(OTHER, CHALLENGE)

    provisioner.remove(ID)
    provisioner.remove(ID)

    assert list(docker.networks_by_name) == [f"test-lab-{OTHER}"]
    assert [path.name for path in routes_directory.iterdir()] == [f"{OTHER}.yml"]
    provisioner.remove(OTHER)
    assert_clean(docker, routes_directory)


def test_a_failed_removal_can_be_repeated(
    provisioner: Provisioner, docker: FakeDocker, routes_directory: Path
) -> None:
    provisioner.start(ID, CHALLENGE)
    docker.fail_on = "remove web"
    with pytest.raises(Exception, match="refused"):
        provisioner.remove(ID)

    docker.fail_on = ""
    provisioner.remove(ID)

    assert_clean(docker, routes_directory)


def test_starting_again_replaces_the_instance(provisioner: Provisioner, docker: FakeDocker) -> None:
    provisioner.start(ID, CHALLENGE)
    provisioner.start(ID, CHALLENGE)

    assert len(docker.networks_by_name) == 1
    assert len(docker.containers_by_name) == 3
    assert docker.calls.count("remove web") == 1


def test_removal_interrupts_a_start_in_progress(
    provisioner: Provisioner, docker: FakeDocker, routes_directory: Path
) -> None:
    docker.health["db"] = "starting"
    waiting, errors = Event(), []
    docker.on_poll = waiting.set

    def start() -> None:
        try:
            provisioner.start(ID, CHALLENGE)
        except ProvisionError as error:
            errors.append(error.code)

    # A clock that stands still means that only cancellation can end the start.
    provisioner._clock = lambda: 0.0
    thread = Thread(target=start, daemon=True)
    thread.start()
    assert waiting.wait(5)
    provisioner.remove(ID)
    thread.join(5)

    assert errors == ["cancelled"]
    assert_clean(docker, routes_directory)


def test_instances_get_separate_subnets_until_the_pool_is_used_up(
    docker: FakeDocker, example: Challenge, routes_directory: Path
) -> None:
    provisioner = make_provisioner(docker, example, routes_directory)
    provisioner.start("1" * 16, CHALLENGE)
    provisioner.start("2" * 16, CHALLENGE)

    subnets = {network.subnet for network in docker.networks_by_name.values()}
    assert subnets == {"10.9.0.0/27", "10.9.0.32/27"}
    with pytest.raises(ProvisionError, match="no_subnet_available"):
        provisioner.start("3" * 16, CHALLENGE)


def test_the_image_tag_follows_the_build_directory(example_directory: Path) -> None:
    context = example_directory / "services" / "web"
    before = hash_directory(context)
    assert hash_directory(context) == before

    (context / "Dockerfile").chmod(0o755)
    assert hash_directory(context) != before


def test_reconciling_reports_working_and_broken_instances(
    provisioner: Provisioner, docker: FakeDocker
) -> None:
    provisioner.start(ID, CHALLENGE)
    provisioner.start(OTHER, CHALLENGE)
    assert provisioner.reconcile() == {ID: True, OTHER: True}

    docker.containers_by_name[f"test-lab-{OTHER}-db"].running = False
    assert provisioner.reconcile() == {ID: True, OTHER: False}

    # A network without containers is also found, so that it can be removed.
    for name in (f"test-lab-{OTHER}-db", f"test-lab-{OTHER}-web"):
        del docker.containers_by_name[name]
    assert provisioner.reconcile() == {ID: True, OTHER: False}


def test_reconciling_reconnects_a_replaced_proxy(
    provisioner: Provisioner, docker: FakeDocker, routes_directory: Path
) -> None:
    provisioner.start(ID, CHALLENGE)
    network = docker.networks_by_name[f"test-lab-{ID}"]
    network.connected.clear()
    (routes_directory / f"{ID}.yml").unlink()

    assert provisioner.reconcile() == {ID: True}

    assert network.connected == ["proxy"]
    assert (routes_directory / f"{ID}.yml").exists()
    calls = len(docker.calls)
    provisioner.reconcile()
    assert len(docker.calls) == calls, "a working lab must not be touched"


def test_reconciling_waits_for_a_missing_proxy(
    provisioner: Provisioner, docker: FakeDocker
) -> None:
    provisioner.start(ID, CHALLENGE)
    docker.networks_by_name[f"test-lab-{ID}"].connected.clear()
    docker.fail_on = "connect proxy"

    assert provisioner.reconcile() == {ID: True}


def test_reconciling_does_not_interrupt_a_start(
    provisioner: Provisioner, docker: FakeDocker
) -> None:
    seen: list[dict[str, bool]] = []
    docker.on_poll = lambda: seen.append(provisioner.reconcile())

    provisioner.start(ID, CHALLENGE)

    assert seen and all(result == {ID: True} for result in seen)
