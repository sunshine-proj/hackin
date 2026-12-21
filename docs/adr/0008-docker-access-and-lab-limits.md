# ADR 0008: Docker access and lab limits

**Status:** Accepted\
**Date:** 2026-12-21

## Context

The provisioning service needs the Docker API, and whoever controls that
API controls the computer. Labs also need storage limits, but Docker can
only limit a container's disk use with certain filesystems.

## Decision

**Docker access.** Only the provisioning service mounts the Docker socket.
It is reachable only from the API, on an internal network, and accepts
only an instance ID and the ID of a challenge in its own image. It runs as
root without capabilities, because the socket belongs to root and its
group ID differs between computers.

**Limits.** Every lab container gets:

-   A read-only root filesystem. It can write only to tmpfs mounts, which
    have a size and count towards the memory limit.
-   Memory, CPU, and process limits, and no swap.
-   No capabilities, `no-new-privileges`, and a user other than root.
-   At most 2 MiB of logs.

One challenge may use at most 1 GiB of memory and 2 CPUs in total. With
the default of four active labs, all labs together use at most 4 GiB and
8 CPUs. A player can start or reset labs 20 times in 10 minutes. The
platform's own services have limits as well.

Images that declare a `VOLUME` are refused unless a tmpfs covers it,
because Docker would otherwise create a writable volume without a limit.

## Alternatives

-   **Docker's `storage-opt size`.** Allows writable root filesystems, but
    fails on most default installations.
-   **A filtering proxy for the socket.** Can block some API endpoints,
    but creating containers is enough to take over the host.
-   **Run as another user in the socket's group.** Needs per-computer
    configuration and gives no less control over the host.

## Consequences

-   A compromised provisioning service means a compromised computer. Keep
    its interface small.
-   Labs cannot use more disk space than their images and logs.
-   Software that writes outside its tmpfs mounts needs adjustment.
-   Built images stay on disk until `scripts/cleanup.sh --images` removes
    them.
