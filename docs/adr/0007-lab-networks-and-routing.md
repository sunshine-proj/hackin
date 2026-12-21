# ADR 0007: Lab networks and routing

**Status:** Accepted\
**Date:** 2026-12-21

## Context

Players open labs in the browser that holds their Hackin session, while
labs are untrusted. Cookies ignore ports, so labs need their own hostname
(ADR 0003). The proxy has to reach every lab without connecting labs to
each other, and it should not have access to Docker.

## Decision

**Addresses.** A lab is served at `http://<instance ID>.localhost:8481/`.
Browsers resolve `*.localhost` to this computer without DNS setup.

**Proxy.** A separate Traefik container serves only labs. It shares no
network with the platform and has no Docker access. The provisioning
service writes one route file per instance to a volume that the proxy can
only read, and connects the proxy to the lab's network. A lab counts as
running only after the proxy has loaded its route.

**Networks.** Each instance has its own Docker network that is:

-   `internal`, so it has no route to the internet.
-   In the `isolated` gateway mode, so the host has no address on it.
    Without this, labs could reach services that listen on all of the
    host's addresses.
-   A `/27` from a dedicated range (`HACKIN_LAB_SUBNET_POOL`). The proxy
    refuses clients from that range, so a lab cannot reach another lab
    through it.

## Alternatives

-   **A port per lab on `127.0.0.1`.** Would send the platform's session
    cookie to every lab.
-   **Paths under the platform's address.** Would also share the origin,
    giving labs full control of the player's session.
-   **Traefik's Docker provider.** Finds routes by itself, but needs
    access to the Docker API in the component that faces the labs.

## Consequences

-   Docker Engine 28 or later is required for the isolated gateway mode.
    The provisioning service refuses to start with an older version.
-   Anyone who can use this computer can open a lab if they know its
    address. The instance ID is random, but it is not a password.
-   Browsers that do not resolve `*.localhost` need a hosts file entry or
    another browser.
-   Only HTTP is routed. Labs that need SSH or a terminal need another
    decision.
