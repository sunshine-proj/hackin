# ADR 0010: Fixed flags for each challenge version

**Status:** Accepted\
**Date:** 2026-12-21

## Context

Flags can be part of a challenge's files or generated for every lab. The
MVP is for trusted players on one computer, who can read the repository
anyway.

## Decision

-   Flags are fixed for each version of a challenge. The files of the lab
    contain them, and the manifest holds their SHA-256 hashes.
-   The API validates flags with hashes it keeps in memory. They are not
    stored in the database or sent to the provisioning service or the
    browser.
-   Submissions need a running lab of the challenge's current version, and
    only the lab's owner can submit.
-   A player can submit 10 flags per minute, which includes malformed
    ones.
-   Each well-formed attempt is recorded with a hash of the flag, not the
    flag itself.

## Alternatives

-   **Flags generated for each lab.** Players could not share them, but
    every lab would have to accept and place flags at startup. This can
    be added as a new validator type (ADR 0005).

## Consequences

-   Players can share flags, and anyone who can read the repository can
    find them. Scores are for motivation, not for competition.
-   After changing a flag, increase `content_version`, so that labs of the
    old version ask to be reset.
