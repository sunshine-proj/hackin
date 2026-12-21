"""Interactive terminals in lab containers.

The command always comes from the challenge's manifest. It runs through `docker
exec` with the container's own user and restrictions.
"""

import asyncio
import re
import socket
from collections.abc import Coroutine
from typing import Any, Literal

import structlog
from anyio import create_task_group
from docker import DockerClient
from docker.errors import DockerException
from docker.models.containers import Container
from fastapi import WebSocket, WebSocketDisconnect
from pydantic import BaseModel, Field, ValidationError

READ_BYTES = 16 * 1024
OPEN_TIMEOUT_SECONDS = 10

# Docker leaves the command running when its terminal closes, so its process ID is
# needed to end it. Waiting for a line first makes sure that no output is lost while
# the connection is being set up.
LAUNCH = 'read -r _; echo "pid=$$"; exec "$@"'
PID = re.compile(rb"pid=(\d+)\r?\n")
# Hang up like a real terminal, then end whatever is left in its session. The fields
# after the command name in /proc/<pid>/stat are state, parent, group, and session.
HANG_UP = """
kill -HUP "$1"
sleep 1
for stat in /proc/[0-9]*/stat; do
  { read -r line < "$stat"; } 2>/dev/null || continue
  set -- "$1" ${line##*) }
  if [ "$5" = "$1" ]; then kill -KILL "${line%% *}"; fi
done
"""

log = structlog.get_logger(__name__)


class TerminalError(Exception):
    """The terminal could not be opened."""


class Resize(BaseModel):
    type: Literal["resize"]
    cols: int = Field(ge=1, le=500)
    rows: int = Field(ge=1, le=300)


class Terminal:
    """A command with a terminal in a container. Create it with `open_terminal`."""

    def __init__(
        self,
        client: DockerClient,
        container: Container,
        exec_id: str,
        stream: Any,  # noqa: ANN401 - closing the SDK's wrapper would close the socket
        sock: socket.socket,
        pid: int,
        pending: bytes,
    ) -> None:
        self._client = client
        self._container = container
        self._exec_id = exec_id
        self._stream = stream
        self._socket = sock
        self._pid = pid
        self._pending = pending

    async def read(self) -> bytes:
        """Return output, or nothing once the command or its container has ended."""
        if self._pending:
            data, self._pending = self._pending, b""
            return data
        return await asyncio.get_running_loop().sock_recv(self._socket, READ_BYTES)

    async def write(self, data: bytes) -> None:
        await asyncio.get_running_loop().sock_sendall(self._socket, data)

    def resize(self, size: Resize) -> None:
        self._client.api.exec_resize(self._exec_id, height=size.rows, width=size.cols)

    def close(self) -> None:
        """End the command. The container may already be gone."""
        self._socket.close()
        try:
            self._container.exec_run(["/bin/sh", "-c", HANG_UP, "sh", str(self._pid)], detach=True)
        except DockerException:
            pass


def open_terminal(client: DockerClient, container: Container, command: list[str]) -> Terminal:
    try:
        exec_id = client.api.exec_create(
            container.id,
            ["/bin/sh", "-c", LAUNCH, "sh", *command],
            stdin=True,
            tty=True,
            environment={"TERM": "xterm-256color"},
        )["Id"]
        stream = client.api.exec_start(exec_id, tty=True, socket=True)
        sock: socket.socket = getattr(stream, "_sock")  # noqa: B009 - not in the type stubs
        sock.settimeout(OPEN_TIMEOUT_SECONDS)
        sock.sendall(b"\n")
        received = b""
        while (match := PID.search(received)) is None:
            data = sock.recv(READ_BYTES)
            if not data or len(received) > READ_BYTES:
                raise TerminalError("the command did not start")
            received += data
        sock.setblocking(False)
    except (DockerException, OSError) as error:
        raise TerminalError(str(error)[:200]) from error
    pending = received[match.end() :]
    return Terminal(client, container, exec_id, stream, sock, int(match[1]), pending)


async def relay(websocket: WebSocket, terminal: Terminal) -> None:
    """Connect an accepted WebSocket to a terminal until either side ends.

    Binary messages carry terminal data. Text messages carry a new terminal size.
    """

    async def send_output() -> None:
        while data := await terminal.read():
            await websocket.send_bytes(data)

    async def receive_input() -> None:
        while True:
            message = await websocket.receive()
            if message["type"] == "websocket.disconnect":
                return
            if message.get("bytes") is not None:
                await terminal.write(message["bytes"])
            else:
                size = Resize.model_validate_json(message.get("text") or "")
                await asyncio.to_thread(terminal.resize, size)

    try:
        async with create_task_group() as group:

            async def end_with(job: Coroutine[Any, Any, None]) -> None:
                """Run a job, and end the other one when it returns."""
                await job
                group.cancel_scope.cancel()

            group.start_soon(end_with, send_output())
            group.start_soon(end_with, receive_input())
    except* (OSError, WebSocketDisconnect, DockerException, ValidationError) as errors:
        reasons = [type(error).__name__ for error in errors.exceptions]
        log.info("terminal_interrupted", reasons=reasons)
