# Product Requirements Document --- Hackin

**Product:** Hackin\
**Document status:** Initial product baseline\
**Version:** 0.1\
**Date:** 2026-12-21

## 1. Product overview

Hackin is a local-first cybersecurity training game. It presents a
catalog of progressively difficult challenges and launches isolated,
intentionally vulnerable Docker environments for players to investigate.
Players follow instructions or explore independently, complete
objectives, submit flags, earn points, and track their progress.

The initial product is intended for one local operator and one or a
small number of trusted players. The architecture should allow multiple
users and isolated per-player challenge instances later, without making
public multi-tenant hosting an MVP requirement.

Hackin is an educational sandbox for authorized practice only.

## 2. Problem statement

People learning cybersecurity often need a repeatable environment in
which they can practice against realistic services without risking
production systems or relying on a permanent cloud lab. Existing
learning platforms may be hosted, subscription-based, or difficult to
customize.

Hackin should provide:

-   A self-hosted, local Docker-based learning environment.
-   Small, reproducible, resettable challenge labs.
-   A guided progression from beginner to advanced topics.
-   A simple way to add new challenges without changing core application
    code.
-   Progress tracking and game mechanics that encourage continued
    learning.

## 3. Goals

### 3.1 MVP goals

1.  Run the Hackin platform locally using Docker Compose.
2.  Provide a web UI for browsing and opening challenges.
3.  Store users, challenges, attempts, progress, and scores in
    PostgreSQL.
4.  Define challenges declaratively using versioned YAML and Markdown.
5.  Start, inspect, stop, reset, and expire challenge environments.
6.  Isolate each challenge environment from platform services and other
    challenge environments.
7.  Support multi-step objectives and server-side flag validation.
8.  Provide hints and configurable point deductions.
9.  Track completion and display a basic player dashboard.
10. Include at least five example challenges spanning Linux, web, API,
    and application fundamentals.

### 3.2 Longer-term goals

-   Multiple users with separate challenge instances.
-   Admin interface and challenge authoring tools.
-   Browser terminal and controlled player workspaces.
-   Leaderboards, achievements, timed events, and learning paths.
-   Additional challenge types and runtime backends, including
    disposable VMs for higher-risk labs.
-   Export/import of challenge packs.

## 4. Non-goals

The MVP will not:

-   Be a public hosted hacking service.
-   Provide unrestricted access to the Docker host.
-   Run arbitrary user-supplied Docker Compose files.
-   Target real systems or provide scanning of third-party networks.
-   Guarantee isolation against kernel exploits using containers alone.
-   Include a full Kali-like workstation in the first release.
-   Include an in-browser terminal in the first vertical slice.
-   Support Kubernetes or cloud orchestration.
-   Require external accounts, telemetry, or paid APIs.

## 5. Target users

### Primary: learner / player

Wants to practice cybersecurity concepts through practical, repeatable
tasks with clear progress and feedback.

### Secondary: administrator / challenge author

Wants to install the platform, manage challenge content, inspect
instances, and add new labs without modifying the core backend for each
challenge.

For the MVP, one person may act as both player and administrator.

## 6. Core user journeys

### Journey A: Start a challenge

1.  Player opens the challenge catalog.
2.  Player filters or selects an available challenge.
3.  Player reads its description, category, difficulty, estimated time,
    and prerequisites.
4.  Player clicks **Start**.
5.  Hackin checks eligibility and instance quotas.
6.  The provisioning service creates the approved environment.
7.  Health checks run.
8.  The UI displays the challenge access endpoint and objectives.
9.  If provisioning fails, the player sees a useful error and partial
    resources are cleaned up.

### Journey B: Complete objectives

1.  Player opens the challenge detail page.
2.  Player reads the instructions and objective list.
3.  Player investigates the isolated target.
4.  Player submits a flag or completes a supported objective.
5.  The server validates the submission.
6.  Hackin records the result, awards points once, and updates progress.
7.  The UI shows completion and unlocks the next eligible objective or
    challenge.

### Journey C: Use a hint

1.  Player opens an available hint.
2.  Hackin displays its text.
3.  The configured point deduction is applied once.
4.  The hint use is recorded in the player's challenge progress.

### Journey D: Reset or stop a lab

1.  Player selects Reset or Stop.
2.  Hackin verifies instance ownership and state.
3.  The provisioning service tears down or recreates the instance.
4.  Hackin updates instance state and audit history.
5.  No orphaned containers, networks, or volumes should remain.

### Journey E: Add a challenge

1.  Administrator adds a challenge directory containing `challenge.yml`,
    player instructions, and required service files.
2.  The challenge definition is validated against the current schema.
3.  A build/validation command checks Compose policy and required
    metadata.
4.  The challenge is published into the catalog.
5.  The administrator can launch it in a test instance.

## 7. Functional requirements

Priority labels: **P0** required for MVP, **P1** next release, **P2**
future.

### 7.1 Accounts and access

-   **P0** The platform must support a local player account or a
    documented single-user development mode.
-   **P0** Protected API operations must require authentication.
-   **P0** Users may only view or control instances they own, unless
    they have an administrator role.
-   **P1** Administrator and player roles with an admin management UI.
-   **P1** Multiple player accounts with independent instances.

### 7.2 Challenge catalog

-   **P0** List challenges with ID, name, category, difficulty, points,
    estimated duration, and availability.
-   **P0** Show description, learning outcomes, prerequisites,
    objectives, and hints.
-   **P0** Filter by category and difficulty.
-   **P0** Hide unpublished or invalid challenge definitions from
    players.
-   **P1** Learning paths, tags, search, and challenge-pack
    import/export.

### 7.3 Challenge definition

-   **P0** Each challenge is defined by a versioned YAML manifest and
    Markdown instructions.
-   **P0** The schema supports services, objectives, hints, points,
    prerequisites, deployment settings, and lifecycle settings.
-   **P0** Challenge content is stored separately from platform
    application code.
-   **P0** The server validates manifests before a challenge can be
    launched.
-   **P0** Expected flags and private validation data must not be
    exposed to the browser.
-   **P1** Admin tooling to preview and validate challenge packs.

### 7.4 Environment lifecycle

-   **P0** Start an approved challenge environment.
-   **P0** Check readiness with health checks and a startup timeout.
-   **P0** Stop and reset an instance. Stopping destroys its resources.
-   **P0** Enforce per-instance resource limits and a maximum lifetime.
-   **P0** Record lifecycle state and timestamps.
-   **P0** Clean up partially created resources after failure.
-   **P0** Use a unique instance identifier and labels for all
    resources.
-   **P0** Use a separate network for each challenge instance.
-   **P0** Only publish explicitly approved ports/routes through the
    proxy.
-   **P1** Support multiple concurrent instances per player, subject to
    quotas.
-   **P1** Instance logs and admin diagnostics with secret redaction.

### 7.5 Objectives and validation

-   **P0** Support ordered and unordered objectives.
-   **P0** Support flag submission as the first automated validator.
-   **P0** Validate flags server-side.
-   **P0** Award points only once for a completed objective.
-   **P0** Record submissions, outcomes, and completion timestamps.
-   **P0** Apply hint deductions according to challenge configuration.
-   **P1** Support additional validator plugins such as controlled state
    checks.
-   **P1** Optional objectives and bonus points.

### 7.6 Player dashboard and game mechanics

-   **P0** Show total points, completed challenges, and active
    instances.
-   **P0** Show objective completion state for each challenge.
-   **P0** Show challenge completion feedback.
-   **P1** Leaderboards, ranks, badges, streaks, and achievements.
-   **P2** Teams, tournaments, and scheduled events.

### 7.7 Admin and operations

-   **P0** Provide documented commands to start and stop the platform.
-   **P0** Provide a health endpoint for platform services.
-   **P0** Provide a challenge validation command.
-   **P0** Provide an instance cleanup command scoped to Hackin-labeled
    resources.
-   **P1** Admin UI for challenge publishing and instance inspection.

## 8. Initial challenge pack

The MVP should include at least these five challenges. Keep each lab
intentionally vulnerable and restricted to the local sandbox.

| ID                              | Category             | Topic                      | Key services                 | Learning outcome                                                      |
| ------------------------------- | -------------------- | -------------------------- | ---------------------------- | --------------------------------------------------------------------- |
| `beginner-linux-filesystem-001` | Linux                | Filesystem and permissions | Debian/Ubuntu-like container | Understand paths, ownership, and permissions                          |
| `beginner-http-basics-001`      | Web                  | HTTP request analysis      | Nginx                        | Understand methods, headers, status codes, and routing                |
| `beginner-sql-injection-001`    | Web                  | SQL injection fundamentals | PHP, web server, MariaDB     | Understand unsafe query construction in a deliberately vulnerable app |
| `intermediate-python-input-001` | Application security | Input handling             | Python web app               | Identify and reason about unsafe input handling                       |
| `intermediate-node-api-001`     | API security         | API authorization flaws    | Node.js API                  | Understand authentication and object-level authorization              |

Every challenge must include:

-   A concise scenario.
-   Learning objectives.
-   Prerequisites.
-   Three to five player-facing objectives.
-   At least one completion condition.
-   Hints with point costs where appropriate.
-   A resettable environment.
-   A maintainer-only solution and validation notes.
-   A security note describing network exposure and required privileges.

## 9. Non-functional requirements

### Security

-   Control plane and challenge plane must be separated by network and
    trust boundary.
-   Challenge workloads must not access the Docker socket, platform
    database, Redis, or host secrets.
-   Default challenge networks must have no outbound internet access.
-   Apply CPU, memory, PID, storage, and time limits.
-   Avoid privileged containers and unnecessary capabilities.
-   Never accept arbitrary Compose definitions from player requests.
-   Rate-limit authentication and flag submission endpoints.
-   Use secure password hashing and protect session/token material.
-   Treat all challenge output and logs as untrusted.

### Reliability

-   Provisioning and teardown operations must be idempotent.
-   A failed startup must not leave untracked resources.
-   The platform must recover stale instances after restart.
-   Challenge catalog loading must report invalid manifests clearly.

### Performance

Initial local target:

-   Challenge catalog API responds within 500 ms for a catalog of 100
    challenges, excluding cold startup.
-   Typical challenge provisioning completes within 60 seconds, subject
    to image build/pull and host resources.
-   UI should provide progress feedback during provisioning.

These are initial targets, not guarantees across all hardware.

### Usability and accessibility

-   Responsive desktop-first UI.
-   Clear status labels for provisioning, running, failed, expired, and
    stopped instances.
-   Keyboard-accessible controls and readable contrast.
-   Useful error messages without leaking secrets or host internals.

### Maintainability

-   Strict TypeScript and typed Python interfaces.
-   Automated tests and schema validation.
-   Versioned challenge schema.
-   Documented environment variables and architecture decisions.

## 10. High-level architecture

### Control plane

-   React + TypeScript frontend.
-   FastAPI backend.
-   PostgreSQL for persistent users, catalog metadata, progress,
    submissions, and scores.
-   Redis only for ephemeral coordination, rate limiting, or background
    jobs when justified.
-   Authentication and authorization layer.
-   Challenge catalog and scoring services.

### Provisioning plane

-   Dedicated provisioning service using Docker SDK for Python.
-   Reads only trusted, validated challenge definitions from the
    repository.
-   Applies deployment policy and resource limits.
-   Creates and tracks per-instance Docker resources.
-   Integrates with the reverse proxy using controlled routes.
-   Expires and cleans up instances.

### Challenge plane

-   Per-instance Docker networks and services.
-   Vulnerable web apps, databases, operating-system labs, and APIs.
-   No direct route to control-plane data stores.
-   No host mounts or Docker socket.
-   No outbound internet by default.

### Logical flow

``` text
Browser
  |
  v
Frontend
  |
  v
FastAPI control plane ------ PostgreSQL
  |                         Redis (optional)
  |
  v
Provisioning service
  |
  v
Docker Engine / isolated host
  |
  +---- per-instance network ---- challenge services
  |
  +---- controlled proxy route -- player browser
```

For environments intended for untrusted players or challenges involving
kernel-level exploitation, run challenge workloads on a dedicated
VM/host or use disposable VMs/microVMs rather than relying on ordinary
containers alone.

## 11. Data model --- initial entities

-   **User:** identity, password hash or local auth identity, role,
    timestamps.
-   **Challenge:** stable ID, schema version, metadata, publication
    state, content version.
-   **Objective:** challenge ID, objective ID, order, type, points,
    required flag.
-   **Hint:** challenge ID, hint ID, text, point cost.
-   **ChallengeInstance:** instance ID, owner, challenge/version,
    runtime resource references, state, access route, creation and
    expiry timestamps.
-   **Progress:** user, challenge, objective, completion state and
    timestamps.
-   **Submission:** user, instance, objective, submitted flag hash,
    result, timestamp.
-   **ScoreEvent:** user, source event, points delta, timestamp;
    immutable or append-only where practical.
-   **AuditEvent:** actor, action, resource, outcome, timestamp, safe
    metadata.

Avoid storing raw submitted flags if a hash is sufficient. Do not store
expected flags in public challenge metadata.

## 12. API surface --- proposed

The exact routes may change during implementation, but keep the API
resource-oriented.

| Method | Route                                                           | Purpose                           |
| ------ | --------------------------------------------------------------- | --------------------------------- |
| GET    | `/api/health`                                                   | Health check                      |
| POST   | `/api/session`                                                  | Sign in                           |
| GET    | `/api/session`                                                  | Get the signed-in user            |
| DELETE | `/api/session`                                                  | Sign out                          |
| GET    | `/api/challenges`                                               | Browse published challenges       |
| GET    | `/api/challenges/{challenge_id}`                                | Challenge details without secrets |
| POST   | `/api/challenges/{challenge_id}/instances`                      | Start an instance                 |
| GET    | `/api/instances`                                                | List the player's active instances|
| GET    | `/api/instances/{instance_id}`                                  | Get owned instance status         |
| GET    | `/api/instances/{instance_id}/terminal`                         | Open the lab's terminal (WebSocket)|
| POST   | `/api/instances/{instance_id}/stop`                             | Stop instance                     |
| POST   | `/api/instances/{instance_id}/reset`                            | Reset instance                    |
| POST   | `/api/instances/{instance_id}/objectives/{objective_id}/submit` | Submit flag                       |
| POST   | `/api/challenges/{challenge_id}/hints/{hint_id}/reveal`         | Reveal hint                       |
| GET    | `/api/me/progress`                                              | Current player's progress         |
| GET    | `/api/me/score`                                                 | Current player's score            |
| POST   | `/api/instances/{instance_id}/objectives/{objective_id}/check`  | Check an objective in the lab     |
| GET    | `/api/me/achievements`                                          | Title, streaks, and badges        |
| GET    | `/api/paths`                                                    | Learning paths                    |
| GET    | `/api/leaderboard`                                              | Leaderboard                       |
| *      | `/api/admin/...`                                                | Accounts, publishing, labs, audit |

Every route except `/api/health` and signing in requires a session.
All instance operations must verify ownership or admin authorization.
API responses must never disclose private flags, Docker credentials,
internal host paths, or unrestricted container metadata.

## 13. MVP acceptance criteria

The MVP is accepted when all of the following are true:

1.  A developer can start the platform from a clean checkout using
    documented commands.
2.  A user can authenticate in the local deployment.
3.  The catalog displays the five initial challenges.
4.  An approved challenge manifest can be validated without starting
    Docker.
5.  A player can start a challenge and see a ready state and approved
    access URL.
6.  Challenge services are not directly exposed except through
    explicitly approved routes.
7.  A player can submit a correct flag and receive the configured
    points.
8.  Incorrect flags do not award points.
9.  Repeated correct submissions do not award duplicate points.
10. Progress persists after the platform restarts.
11. A player can stop and reset their instance.
12. Expired and failed instances are cleaned up.
13. Challenge containers cannot access the platform database or Docker
    socket.
14. Automated tests cover schema validation, authorization, scoring, and
    lifecycle cleanup.
15. README documents installation, operation, challenge authoring, and
    security limitations.

## 14. Risks and mitigations

| Risk                                    | Mitigation                                                                                     |
| --------------------------------------- | ---------------------------------------------------------------------------------------------- |
| Container escape or host compromise     | Dedicated host/VM; no privileged mode; no host mounts; consider microVMs for hostile workloads |
| Malicious Compose configuration         | Trusted repository content, schema and policy validation, no player-supplied Compose           |
| Resource exhaustion                     | CPU/RAM/PID quotas, concurrency limits, timeouts, automatic cleanup                            |
| Cross-player interference               | Unique networks, instance ownership checks, unique secrets and flags                           |
| Orphaned containers                     | Labels, reconciliation job, idempotent cleanup                                                 |
| Flag leakage                            | Keep expected flags server-side; hash at rest where practical                                  |
| Proxy route collision                   | Unique instance IDs and validated host/path routing                                            |
| Challenge drift                         | Pin image versions and version challenge packs                                                 |
| Platform compromise through logs/output | Treat output as untrusted; sanitize UI and redact secrets                                      |

## 15. Open decisions

Record decisions as ADRs before they become difficult to reverse:

1.  Authentication approach for the local MVP: local password account,
    bootstrap admin, or development-only mode.
    *Decided: local password accounts (ADR 0003).*
2.  Whether the first release is single-user or supports multiple
    trusted users. *Decided: multiple trusted users (ADR 0003).*
3.  Whether challenge instances are per user or shared.
    *Decided: per user (ADR 0006).*
4.  Reverse-proxy routing model: subdomain, path, or local port
    allocation.
    *Decided: a subdomain of `localhost` per instance (ADR 0007).*
5.  Whether Redis is required in the first release or can be deferred.
    *Decided: deferred (ADR 0001).*
6.  Whether the provisioning service runs on the same machine or a
    dedicated lab VM. *Decided: same machine (ADR 0002).*
7.  Exact challenge manifest schema and validator interface.
    *Decided: schema version 1 (ADR 0005).*
8.  Whether browser terminal is in MVP or a later phase.
    *Decided: in the MVP, for labs that need a shell (ADR 0011).*

## 16. Delivery phases

### Phase 0 --- repository foundation

Scaffold frontend/backend, Compose development environment,
configuration, CI checks, and health endpoints.

### Phase 1 --- catalog and definitions

Define and validate the challenge schema; load Markdown descriptions;
display the catalog.

### Phase 2 --- lifecycle engine

Provision one safe example challenge; implement status, stop, reset,
expiration, and cleanup.

### Phase 3 --- objectives and scoring

Implement flag validation, objective progress, hint costs, and score
events.

### Phase 4 --- initial challenge pack

Add and test the five MVP challenges.

### Phase 5 --- polish and security review

Add operational diagnostics, tests, documentation, quotas, cleanup
reconciliation, and a security review.

### Phase 6 --- post-MVP

Multi-user improvements, browser terminal, admin authoring,
leaderboards, and VM-backed labs.

### Phases 7--12 --- attack and defense pairs

Build the foundations and example applications, then the defensive
challenges for each level. Replace the placeholder offensive challenges
with real ones, which needs an author, and finally release the pairs as one
course. See `ROADMAP.md`.

### Phase 13 --- the game

A game of 30 levels with one story, from the easiest to the hardest, that
combines the platform's technologies. Each level opens only after the one
before it is completed, enforced on the server (ADR 0019). See `ROADMAP.md`.
