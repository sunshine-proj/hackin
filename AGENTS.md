# AGENTS.md --- Hackin

Instructions for AI coding agents and human contributors working on
Hackin.

## 1. Project mission

Hackin is a local-first, Docker-based cybersecurity learning and
hacking-game platform. Players complete guided or open-ended challenges
in intentionally vulnerable, disposable environments. The platform
manages challenge discovery, provisioning, objectives, flags, hints,
progress, scoring, and cleanup.

The project is an educational sandbox. All vulnerable services and
attack scenarios must be designed for systems owned by the operator or
explicitly authorized for testing.

## 2. Product principles

1.  **Isolation first:** challenge workloads are untrusted. Never treat
    a container as a security boundary equivalent to a VM.
2.  **Control plane / challenge plane separation:** platform services
    must not share trust or network access with vulnerable challenge
    workloads.
3.  **Declarative challenges:** challenge content should be defined by
    versioned YAML and Markdown, not hard-coded challenge-ID
    conditionals.
4.  **Reproducibility:** the same challenge version should build and
    behave consistently from a clean checkout.
5.  **Least privilege:** services and containers receive only the
    permissions and network access they need.
6.  **Local-first:** the MVP must run on one developer workstation using
    Docker Compose, without requiring a cloud service.
7.  **Testability:** provisioning, validation, scoring, and cleanup must
    have automated tests.
8.  **Clear learning outcomes:** every challenge must state what the
    player is expected to learn.

## 3. Initial technology direction

Use these choices unless an approved architecture decision record (ADR)
changes them:

-   Frontend: React + TypeScript.
-   Backend API: Python + FastAPI.
-   Database: PostgreSQL.
-   Cache / ephemeral coordination: Redis, introduced only where needed.
-   Challenge runtime: Docker Engine and Docker Compose.
-   Container control: Docker SDK for Python, behind a dedicated
    provisioning boundary.
-   Reverse proxy: Traefik or another documented proxy implementation.
-   Browser terminal: xterm.js plus a narrowly scoped terminal gateway;
    defer until after the core MVP.
-   Challenge metadata: YAML.
-   Challenge instructions: Markdown.
-   Tests: pytest for backend; frontend test tooling selected with the
    frontend scaffold.
-   Local development: Docker Compose.

Do not silently add major infrastructure dependencies. Explain the
benefit, operational cost, and security implications first.

## 4. Repository conventions

Prefer a structure similar to:

``` text
hackin/
├── AGENTS.md
├── PRD.md
├── README.md
├── SKILLS.md
├── docker-compose.yml
├── .env.example
├── frontend/
├── backend/
├── challenge-engine/
├── database/
├── proxy/
├── challenges/
│   ├── beginner/
│   ├── intermediate/
│   └── advanced/
├── scripts/
├── tests/
└── docs/
    └── adr/
```

Keep each challenge self-contained:

``` text
challenges/beginner/linux-filesystem/
├── challenge.yml
├── README.md
├── docker-compose.yml
├── files/
├── services/
└── tests/
```

Use lowercase kebab-case for directories and stable challenge IDs such
as `beginner-linux-filesystem-001`.

## 5. Architecture boundaries

### Control plane

The control plane includes the frontend, API, authentication, challenge
catalog, progress, scoring, and administrative functions.

It must not:

-   Execute arbitrary commands supplied by a player.
-   Mount the host filesystem into challenge containers.
-   expose the Docker socket to the frontend, API, or challenge
    workloads.
-   trust a flag or objective status supplied only by the browser.
-   expose internal database, cache, or provisioning ports to challenge
    networks.

### Provisioning boundary

Docker access is highly privileged. Keep Docker SDK access in a
dedicated provisioning component with a narrow internal API.

The API must accept validated challenge IDs and approved parameters, not
arbitrary Compose YAML, image names, bind mounts, Docker arguments, or
shell commands from users.

The provisioning component must:

-   Resolve challenge definitions only from the trusted
    repository/catalog.
-   Validate the Compose model against an allowlist policy before
    deployment.
-   Apply unique instance labels and resource limits.
-   Create isolated per-instance networks.
-   Publish only explicitly approved service routes.
-   Track container, network, volume, and proxy resources by instance
    ID.
-   Enforce quotas and expiration.
-   Clean up resources idempotently, including after partial failures.
-   Record audit events for lifecycle actions.

For deployments exposed to untrusted users, prefer a separate host or VM
for challenge workloads. Consider disposable VMs or microVMs for
kernel-level or highly hostile challenges.

## 6. Security requirements

These are mandatory, not optional enhancements:

-   Never use `privileged: true` for ordinary challenges.
-   Never mount `/var/run/docker.sock` into a challenge container.
-   Never mount sensitive host paths or the Docker host root filesystem.
-   Drop Linux capabilities by default; add only documented capabilities
    when strictly required.
-   Use `no-new-privileges` where compatible.
-   Run as a non-root user inside containers whenever possible.
-   Set CPU, memory, PID, storage, and time limits.
-   Disable outbound internet access by default for challenge networks.
-   Do not expose challenge database ports publicly.
-   Do not use production credentials or secrets in challenge images.
-   Use per-instance credentials and flags when practical.
-   Keep platform secrets out of images, logs, challenge files, and
    browser bundles.
-   Validate and rate-limit flag submissions.
-   Escape user-provided text in the UI and avoid unsafe HTML rendering.
-   Do not provide an unrestricted host terminal through the web
    application.
-   Treat challenge logs and uploaded artifacts as untrusted input.
-   Document any deliberate exception in an ADR and challenge-specific
    security note.

The MVP is for a trusted local operator. Do not claim it is safe for
public multi-tenant hosting until isolation has been independently
reviewed.

## 7. Challenge format

Each challenge should have a `challenge.yml` plus a Markdown player
guide and its own Compose file where services are required.

The schema should be versioned. At minimum, define:

-   `schema_version`
-   `id`
-   `name`
-   `category`
-   `difficulty`
-   `description`
-   `learning_objectives`
-   `points`
-   `estimated_minutes`
-   `services`
-   `objectives`
-   `hints`
-   `deployment`
-   `lifecycle`
-   `validation`

Use opaque flag identifiers or server-side flag hashes rather than
placing answer flags in browser-delivered metadata. Never send expected
flags to the frontend.

Objective validation must happen on the server. Support flag submission
first. Add state-based validators only through explicit, testable
validator interfaces.

## 8. Development workflow

Before implementing a feature:

1.  Read `PRD.md`, `README.md`, and relevant challenge documentation.
2.  Inspect the existing code and tests; do not assume the repository
    matches the proposed architecture.
3.  Identify the smallest vertical slice that delivers the requirement.
4.  Check whether the change crosses the control-plane / challenge-plane
    boundary.
5.  Add or update tests and documentation.
6.  Run formatting, linting, type checks, and tests relevant to the
    change.
7.  Summarize changed files, commands run, test results, security
    implications, and known limitations.

For significant architectural choices, create an ADR in `docs/adr/` with
context, decision, alternatives, and consequences.

## 9. Coding standards

### Python

-   Use type hints for public functions and data models.
-   Prefer small modules with explicit responsibilities.
-   Use Pydantic models for API and configuration validation.
-   Keep Docker orchestration out of HTTP route handlers.
-   Use structured logging; never log passwords, tokens, or raw secrets.
-   Handle provisioning failures and cleanup in `try/finally` or
    equivalent lifecycle-safe patterns.
-   Make cleanup operations idempotent.
-   Add tests for malformed challenge definitions and unsafe Compose
    settings.

### TypeScript / React

-   Enable strict TypeScript.
-   Keep API calls in a service/client layer.
-   Represent loading, empty, success, and error states explicitly.
-   Do not store secrets in local storage.
-   Do not trust client-side scoring or completion state.
-   Ensure accessible keyboard navigation and readable contrast.

### YAML and Markdown

-   Validate YAML against a versioned schema.
-   Reject unknown or unsafe deployment properties unless explicitly
    allowed.
-   Keep player instructions separate from private solution/validator
    data.
-   Include a learning outcome, prerequisites, objectives, hints, and
    reset behavior in each challenge.

## 10. Testing expectations

At minimum, add tests for:

-   Challenge schema validation.
-   Unknown challenge IDs and unauthorized lifecycle actions.
-   Per-user / per-instance ownership checks.
-   Flag correctness, incorrect submissions, rate limits, and duplicate
    submissions.
-   Objective ordering and prerequisite enforcement.
-   Provisioning success and partial-failure cleanup.
-   Resource limits and network isolation policy.
-   Instance expiration and idempotent teardown.
-   API authentication and authorization.
-   Frontend challenge and progress states.

Integration tests that create Docker resources must be clearly marked
and must clean up after themselves. Unit tests should not require
Docker.

## 11. Definition of done

A change is complete when:

-   Acceptance criteria are met.
-   Relevant tests pass.
-   No secrets or generated runtime state are committed.
-   Security boundaries remain intact.
-   Documentation and `.env.example` are updated where necessary.
-   Failure modes and cleanup are handled.
-   The final response reports what changed, how it was tested, and any
    remaining risks.

## 12. Agent behavior

-   Do not invent existing files, commands, API routes, or test results.
-   Do not weaken security controls to make a demo work.
-   Do not run destructive host or Docker cleanup commands without
    explicit authorization.
-   Do not download or execute untrusted challenge artifacts without
    inspection.
-   Ask before introducing paid services, external telemetry, or public
    exposure.
-   Prefer a working, small MVP over speculative abstractions.
