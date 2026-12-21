"""WebSocket gateway between a player's browser and the terminal of their lab.

The gateway decides who may connect and passes messages on unchanged. The
provisioning service decides what runs.
"""

import asyncio
from collections.abc import AsyncIterator, Callable, Coroutine
from contextlib import AbstractAsyncContextManager, asynccontextmanager
from typing import Any, Protocol

import structlog
from anyio import create_task_group
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, status
from fastapi.concurrency import run_in_threadpool
from sqlalchemy.orm import Session, sessionmaker
from websockets.asyncio.client import connect
from websockets.exceptions import WebSocketException

from hackin_api.auth import SESSION_COOKIE, find_user
from hackin_api.models import Instance, InstanceState

MAX_MESSAGE_BYTES = 64 * 1024
RECHECK_SECONDS = 15.0

log = structlog.get_logger(__name__)
# Not part of the protected router, whose session check only works for HTTP requests.
router = APIRouter(prefix="/api")


class Upstream(Protocol):
    async def send(self, message: str | bytes, /) -> None: ...
    async def recv(self) -> str | bytes: ...


OpenTerminal = Callable[[str], AbstractAsyncContextManager[Upstream]]


def engine_terminals(engine_url: str) -> OpenTerminal:
    """Return a function that opens terminals through the provisioning service."""
    base_url = engine_url.replace("http", "ws", 1)

    @asynccontextmanager
    async def open_terminal(instance_id: str) -> AsyncIterator[Upstream]:
        url = f"{base_url}/instances/{instance_id}/terminal"
        async with connect(url, max_size=MAX_MESSAGE_BYTES, proxy=None) as upstream:
            yield upstream

    return open_terminal


def may_use(factory: sessionmaker[Session], token: str | None, instance_id: str) -> bool:
    """Check that the session's user owns this instance, and that it runs."""
    with factory() as database:
        user = find_user(database, token)
        instance = database.get(Instance, instance_id)
        return (
            user is not None
            and instance is not None
            and instance.user_id == user.id
            and instance.state == InstanceState.RUNNING
            and instance.challenge.access == "terminal"
        )


@router.websocket("/instances/{instance_id}/terminal")
async def terminal(websocket: WebSocket, instance_id: str) -> None:
    """Open a terminal in the player's own running lab."""
    factory: sessionmaker[Session] = websocket.app.state.session_factory
    open_terminal: OpenTerminal = websocket.app.state.open_terminal
    token = websocket.cookies.get(SESSION_COOKIE)
    if not await run_in_threadpool(may_use, factory, token, instance_id):
        await websocket.close(status.WS_1008_POLICY_VIOLATION)
        return

    async def send_input(upstream: Upstream) -> None:
        while True:
            message = await websocket.receive()
            if message["type"] == "websocket.disconnect":
                return
            data = message.get("bytes")
            await upstream.send(data if data is not None else message.get("text") or "")

    async def send_output(upstream: Upstream) -> None:
        while True:
            data = await upstream.recv()
            await websocket.send_bytes(data if isinstance(data, bytes) else data.encode())

    async def watch_access() -> None:
        """Return once the player signs out or the lab stops."""
        while await run_in_threadpool(may_use, factory, token, instance_id):
            await asyncio.sleep(websocket.app.state.terminal_recheck_seconds)

    try:
        async with open_terminal(instance_id) as upstream:
            await websocket.accept()
            log.info("terminal_opened", instance=instance_id)
            async with create_task_group() as group:

                async def end_with(job: Coroutine[Any, Any, None]) -> None:
                    """Run a job, and end the others when it returns."""
                    await job
                    group.cancel_scope.cancel()

                group.start_soon(end_with, send_input(upstream))
                group.start_soon(end_with, send_output(upstream))
                group.start_soon(end_with, watch_access())
    except* (WebSocketException, WebSocketDisconnect, OSError) as errors:
        reasons = [type(error).__name__ for error in errors.exceptions]
        log.info("terminal_ended", instance=instance_id, reasons=reasons)
    try:
        await websocket.close()
    except (RuntimeError, WebSocketDisconnect):
        pass  # The browser has already closed the connection.
