# ADR 0016: Example applications are copied into challenges

**Status:** Accepted\
**Date:** 2026-12-21

## Context

The offensive and defensive challenges of Phases 8--10 need applications to
work on. Many can use the same one, with another weakness each time. But a
challenge has to be self-contained: it can be exported as a pack (ADR 0014),
and its build cannot use files outside its own directory (ADR 0004).

## Decision

-   `example-apps/` contains one sound version of each application, with no
    deliberate weakness. It is not part of the catalog.
-   Each application follows the same Compose rules as a challenge, and its
    image contains `check-usage`, which tests its ordinary use.
    `scripts/check-example-apps.sh` starts every application with the
    restrictions of a lab and runs this test.
-   To build a challenge, copy the application's directory into the challenge
    and change the copy. The weakness exists only there.
-   The copy keeps `check-usage`, adapted to the challenge. A defensive
    challenge runs it with every check, so that a repair cannot break the
    application.

## Alternatives

-   **A shared base image.** Less duplication, but it would have to be built
    before every challenge, and packs would not work without it.
-   **Copying at build time with a script.** Copies would stay identical, but
    they are meant to differ, and the repository would no longer show what a
    lab contains.

## Consequences

-   A correction in an application does not reach existing copies. The
    applications are small, and copies change on purpose.
-   A weakness is always visible as a difference between two directories,
    which helps with reviews.
