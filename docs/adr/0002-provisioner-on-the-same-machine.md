# ADR 0002: Run the provisioning service on the same machine

**Status:** Accepted\
**Date:** 2026-12-21

## Context

Challenge workloads are untrusted, and containers share the host kernel.
A dedicated lab VM gives stronger isolation but complicates setup. The
MVP must run on one developer workstation for a trusted local operator.

## Decision

Run the provisioning service on the same machine as the control plane,
as a separate container with its own internal network. The API reaches it
only over HTTP. It is not published on the host and cannot reach the
platform database.

It has no Docker access in Phase 0. How it gets that access is decided in
Phase 2, along with the policy checks that must come first.

## Alternatives

-   **Dedicated lab VM.** Contains a container escape better, but needs a
    second machine or a hypervisor for local use.
-   **Provisioning inside the API process.** Simpler, but gives the
    browser-facing API control of Docker, which `AGENTS.md` forbids.

## Consequences

-   Setup needs only Docker on one machine.
-   A container escape would compromise the operator's workstation, so
    this setup is not suitable for untrusted players or kernel
    exploitation labs.
-   Because the API uses only the service's HTTP interface, the service
    can move to a separate host later. That would require authenticated,
    encrypted traffic between the two.
