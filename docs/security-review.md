# Security review of the MVP

**Date:** 2026-12-21\
**Scope:** the whole repository, using the checklist in `SKILLS.md`
section 10, for the intended use: one trusted operator and a few trusted
players on one computer.

The review was done by the AI agent that also wrote most of the code. It
is not an independent review, which `AGENTS.md` requires before any public
or untrusted use.

## Findings that were fixed

| Severity | Component     | Finding and impact                                                                                                                             | Fix                                                                                           |
| -------- | ------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| Medium   | API           | Each password check uses 64 MiB, and dozens could run at once. Parallel sign-ins could exhaust the computer's memory.                          | At most two checks run at once                                                                |
| Medium   | Web server    | The platform answered to every hostname. A website could point its name at `127.0.0.1` (DNS rebinding) and guess passwords or lock accounts.  | Only `localhost` and `127.0.0.1` are accepted                                                 |
| Medium   | Platform      | Platform services had no memory, process, or log limits, so one fault could affect the whole computer.                                         | Limits for every service, checked by a test                                                   |
| Medium   | Provisioning  | Labs could outlive their record, for example after a restored backup, and run without end.                                                     | Labs without an active record are removed                                                     |
| Low      | API           | Starting and resetting labs was not limited, so one player could keep Docker busy.                                                             | 20 starts and resets in 10 minutes                                                            |
| Low      | Compose rules | Limits applied to each service, so a challenge with six services could ask for 6 GiB.                                                          | At most 1 GiB and 2 CPUs for each challenge                                                   |
| Low      | Logs          | Only field names were checked for secrets. Flags inside messages would have been logged.                                                      | Flags are removed from every logged text                                                      |
| Low      | Terminal      | Under load, an interrupted connection could end with an unhandled error.                                                                       | The connection's tasks now end together                                                       |

## Checked without findings

-   **Authentication:** Argon2id hashes, sessions stored as hashes,
    `HttpOnly` and `SameSite=Strict` cookies, rate limits, and the same
    answer for unknown users and wrong passwords.
-   **Authorization:** a test calls every protected route without a session.
    Other players' labs give the same answer as labs that do not exist.
    Only owners can submit flags or open terminals.
-   **Injection:** all queries use SQLAlchemy parameters. Commands for labs
    come only from validated manifests. YAML is loaded safely.
-   **Cross-site requests:** state-changing requests and WebSockets need a
    matching origin. A lab page in a real browser received no platform
    cookie and could not read the API.
-   **Cross-site scripting:** React escapes text, Markdown drops HTML, and
    the Content Security Policy blocks inline scripts.
-   **Lab isolation:** tests with real containers confirm that a lab reaches
    neither the internet, the host, the platform, nor other labs, also not
    through the proxy.
-   **Privileges and limits:** labs run without root, capabilities, or
    writable disks. Tests read the limits from inside the container.
-   **Secrets:** flags are not in API responses, the database, or logs.
    Solutions are not in images.
-   **Dependencies:** `npm audit` and `pip-audit` reported no known
    vulnerabilities on the date of this review.

## Additions after the MVP

Phase 6 added new ways to act on labs and accounts. They were reviewed in the
same way, without open findings:

-   **Administration:** a test calls every administrative route without a
    session and as a player. Actions are recorded without passwords. An
    administrator cannot remove the last administrator.
-   **Challenge packs:** tests cover paths outside the target, links,
    duplicate and unexpected files, and archives that expand too much.
    Packs can only be imported on the command line.
-   **Checks and lab output:** the provisioning service accepts only IDs.
    Commands come from manifests and have a time limit. Output is shown as
    text, without flags and control characters.
-   **Leaderboard:** shows user names and points to all signed-in players.

Building the image of an imported challenge runs its Dockerfile on the
operator's computer. Validation cannot make that safe. This is an accepted
risk with **high** severity, limited by the instruction to read packs first.

## Accepted risks

| Severity | Risk                                                                                                          | Why it is accepted                                                              | What would change this                              |
| -------- | ------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------- | --------------------------------------------------- |
| High     | A kernel or container exploit in a lab reaches the host.                                                      | Players are trusted, and labs have few privileges.                              | Untrusted players: run labs in a separate VM        |
| High     | Whoever controls the provisioning service controls the host.                                                  | Only the API can reach it, and it accepts only IDs.                             | Untrusted players: move it to a separate host       |
| Medium   | The API and the provisioning service do not authenticate to each other.                                       | They share a network that nothing else can join.                                | Separate hosts: use authenticated, encrypted traffic |
| Low      | Someone who can use this computer can lock an account for up to 5 minutes at a time, or open a lab if they know its address. | The platform listens only on loopback.                                          | Several operating system users on one computer      |
| Low      | Image tags and CI actions are pinned to versions, not digests, so a publisher could replace them.             | Versions are exact, and publishers are established. Python and npm packages are pinned by hash. | Distribution to others: pin digests |
| Low      | The API uses the database account that owns the tables.                                                       | The database holds nothing else.                                                | More services that share the database               |
| Low      | Inline styles are allowed, because the terminal needs them.                                                   | Scripts are still blocked, and no untrusted styles are rendered.                | A terminal library that does not need them          |
