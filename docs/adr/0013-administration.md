# ADR 0013: Administration and publishing

**Status:** Accepted\
**Date:** 2026-12-21

## Context

Administrators managed accounts on the command line and could publish a
challenge only by editing its manifest and rebuilding the platform.

## Decision

-   Add an administration page and API for accounts, publishing, labs, and
    the audit log. Every route checks the administrator role on the server.
-   An administrator can hide or publish a challenge at once. The decision
    is stored in the database, takes priority over `published` in the
    manifest, and survives restarts. Invalid challenges cannot be
    published.
-   Administrators can open and start hidden challenges as a preview.
-   Administrators can read the output of labs. Flags and control
    characters are removed, and each access is recorded.
-   Administrators cannot change their own role, so one always remains.
-   Challenge files cannot be edited or uploaded in the browser. That would
    let the web application decide what Docker builds and runs.

## Alternatives

-   **Write changes back to the manifest.** Keeps one source of truth, but
    the platform would need write access to its own source.

## Consequences

-   The first administrator is still created on the command line.
-   What players see can differ from the manifest. The administration page
    marks these challenges with "changed here".
