"""Makes Docker match the instance states recorded in the database.

All work is derived from the database, and every provisioning call can be
repeated. After a crash or restart the supervisor therefore simply continues.
"""

import time
from collections.abc import Callable
from functools import partial
from threading import Event, Lock, Thread

import httpx
import structlog
from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from hackin_api import instances
from hackin_api.models import ACTIVE_STATES, Instance, InstanceState
from hackin_api.provisioner import Provisioner, StartError

TICK_SECONDS = 1.0
RETRY_SECONDS = 10.0
RECONCILE_SECONDS = 15.0

Run = Callable[[Callable[[], None]], None]

log = structlog.get_logger(__name__)


def run_in_thread(job: Callable[[], None]) -> None:
    # Daemon threads do not delay shutdown. Interrupted work is resumed after a restart.
    Thread(target=job, daemon=True).start()


class Supervisor:
    def __init__(
        self,
        session_factory: sessionmaker[Session],
        provisioner: Provisioner,
        run: Run = run_in_thread,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._session_factory = session_factory
        self._provisioner = provisioner
        self._run = run
        self._clock = clock
        self._stopping = Event()
        self._lock = Lock()
        # Work in progress, so that a stop can interrupt a start but nothing runs twice.
        self._busy: set[tuple[str, str]] = set()
        self._retry_at: dict[str, float] = {}
        self._reconcile_at = clock()
        self._suspects: set[str] = set()

    def start(self) -> None:
        Thread(target=self._loop, daemon=True, name="supervisor").start()

    def stop(self) -> None:
        self._stopping.set()

    def _loop(self) -> None:
        while not self._stopping.wait(TICK_SECONDS):
            try:
                self.tick()
            except Exception:
                log.exception("supervisor_tick_failed")

    def tick(self) -> None:
        """Start one round of work without waiting for it."""
        with self._session_factory() as database:
            instances.expire_due(database)
            pending = database.execute(
                select(Instance.id, Instance.state, Instance.challenge_id).where(
                    Instance.state.in_((InstanceState.STARTING, InstanceState.STOPPING))
                )
            ).all()
        for instance_id, state, challenge_id in pending:
            if state == InstanceState.STARTING:
                self._submit(instance_id, state, partial(self._start, instance_id, challenge_id))
            elif self._clock() >= self._retry_at.get(instance_id, 0):
                self._submit(instance_id, state, partial(self._remove, instance_id))

        if self._clock() >= self._reconcile_at:
            self._reconcile_at = self._clock() + RECONCILE_SECONDS
            self._submit("", "reconcile", self._reconcile)

    def _submit(self, instance_id: str, kind: str, job: Callable[[], None]) -> None:
        key = (instance_id, kind)
        with self._lock:
            if key in self._busy:
                return
            self._busy.add(key)

        def run() -> None:
            try:
                job()
            except Exception:
                log.exception("supervisor_job_failed", instance=instance_id, kind=kind)
            finally:
                with self._lock:
                    self._busy.discard(key)

        self._run(run)

    def _start(self, instance_id: str, challenge_id: str) -> None:
        with self._session_factory() as database:
            # An earlier start may have finished after this tick read the state.
            # Starting again would then replace a lab that is already in use.
            if database.get_one(Instance, instance_id).state != InstanceState.STARTING:
                return
        try:
            self._provisioner.start(instance_id, challenge_id)
        except StartError as error:
            log.warning("instance_start_failed", instance=instance_id, code=error.code)
            with self._session_factory() as database:
                instances.fail_start(database, instance_id, error.code)
            return
        with self._session_factory() as database:
            started = instances.finish_start(database, instance_id)
        if not started:
            # The instance was stopped while this start was on its way, possibly after
            # the removal had already finished. Remove what the start created.
            self._provisioner.remove(instance_id)

    def _remove(self, instance_id: str) -> None:
        try:
            self._provisioner.remove(instance_id)
        except httpx.HTTPError as error:
            self._retry_at[instance_id] = self._clock() + RETRY_SECONDS
            log.warning(
                "instance_remove_failed", instance=instance_id, error_type=type(error).__name__
            )
            return
        self._retry_at.pop(instance_id, None)
        with self._session_factory() as database:
            instances.finish_stop(database, instance_id)

    def _reconcile(self) -> None:
        """Remove labs that should not exist, and give up on running labs that broke."""
        try:
            labs = self._provisioner.reconcile()
        except httpx.HTTPError as error:
            log.warning("reconcile_failed", error_type=type(error).__name__)
            return
        # Read after listing the labs. An instance is recorded before its lab is created,
        # so a lab without an active record is certainly left over.
        with self._session_factory() as database:
            active = {
                instance_id: state
                for instance_id, state in database.execute(
                    select(Instance.id, Instance.state).where(Instance.state.in_(ACTIVE_STATES))
                )
            }
        for instance_id in labs.keys() - active.keys():
            log.warning("orphan_removed", instance=instance_id)
            self._provisioner.remove(instance_id)
        broken = {
            instance_id
            for instance_id, state in active.items()
            if state == InstanceState.RUNNING and not labs.get(instance_id, False)
        }
        # Wait for a second opinion, because a lab may have been reset during the check.
        with self._session_factory() as database:
            for instance_id in broken & self._suspects:
                log.warning("lab_lost", instance=instance_id)
                instances.fail_running(database, instance_id)
        self._suspects = broken - self._suspects
