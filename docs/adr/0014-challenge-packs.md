# ADR 0014: Challenge packs

**Status:** Accepted\
**Date:** 2026-12-21

## Context

Challenges should be easy to share between installations. A pack from
somebody else is untrusted, and building an image runs its Dockerfile on the
operator's computer.

## Decision

A pack is a ZIP file with an index and the challenge directories. The
operator exports and imports packs on the command line.

Importing only copies files. Before that, it:

-   refuses unsafe paths, links, unexpected files, and packs with more than
    1000 files or 20 MiB of content, counted while extracting;
-   validates every challenge with the same rules as any other;
-   refuses to replace an existing challenge.

Nothing is built or run until the operator rebuilds the platform and starts
the lab. The import command asks the operator to read the files first.

## Alternatives

-   **Upload packs in the browser.** Convenient, but anyone who took over an
    administrator's session could run code on the computer.
-   **Signed packs.** Prove who made a pack, not that it is harmless, and
    need a way to distribute keys.

## Consequences

-   Validation limits what a lab can do while it runs. It does not make a
    Dockerfile safe to build, so reading it remains necessary.
-   Packs contain solutions and flags.
