# ADR 0011: Browser terminal in the MVP

**Status:** Accepted\
**Date:** 2026-12-21

## Context

The Linux filesystem challenge needs a shell, but labs only offered HTTP.
`AGENTS.md` and the roadmap planned the browser terminal, built with
xterm.js and a narrow gateway, for after the MVP.

## Decision

Bring the browser terminal forward for labs that need a shell.

-   A manifest can expose a **command** instead of a port. Players cannot
    choose or change the command.
-   The browser opens a WebSocket to the API. The API checks the origin,
    the session, that the player owns the lab, and that the lab is
    running. It repeats these checks every 15 seconds, so signing out or
    stopping the lab also ends the terminal. Administrators cannot open
    other players' terminals.
-   The API passes messages on to the provisioning service, which runs the
    command with `docker exec`. It has the container's own user, limits,
    and restrictions, and no capabilities.
-   Closing the terminal ends its processes. A lab can have three
    terminals open at once, and a message can have at most 64 KiB.
-   What players type and see is not logged.

## Alternatives

-   **A web terminal inside the lab's container.** Needs no change to the
    platform, but every such lab would have to bring and maintain one.
-   **SSH.** Familiar, but needs a client, keys, and another proxy.

## Consequences

-   The provisioning service has a second operation that uses Docker. It
    accepts only an instance ID.
-   Terminal output comes from an untrusted container. xterm.js displays
    it as text, and links in it do nothing.
-   xterm.js creates its own styles, so the Content Security Policy now
    allows inline styles. Inline scripts are still blocked.
-   Labs with a terminal have no website, because a challenge exposes one
    service in one way.
