# Hackin

**Hackin** is a local-first, Docker-based cybersecurity training game.
Players learn by completing guided or open-ended challenges in isolated,
intentionally vulnerable lab environments.

The platform manages challenge catalogs, Docker lab lifecycles,
objectives, flags, hints, progress, and scoring.

> **Safety notice:** Hackin is intended for authorized cybersecurity
> education in a controlled lab. Challenge targets are deliberately
> vulnerable. Keep them isolated and do not expose them to untrusted
> networks.

## Project status

**The MVP and the release after it are complete.** Forty-three challenges
are playable, along learning paths with badges and a leaderboard. Some are
about finding weaknesses, and others about securing Linux, nginx, Apache, PHP,
PostgreSQL, Node.js, and Python. See
[ROADMAP.md](ROADMAP.md) for progress and next steps.

## Features

-   Challenge catalog organized by category and difficulty.
-   Beginner, intermediate, and advanced learning paths.
-   Declarative challenge definitions using YAML.
-   Player instructions and hints in Markdown.
-   Per-challenge Docker Compose environments.
-   Start, stop, reset, expire, and clean up challenge instances.
-   Multi-step objectives and server-side flag validation.
-   Points, progress tracking, and player dashboard.
-   Browser terminal for labs that need a shell.
-   Learning paths, tags, and search.
-   A game whose levels open one after another, from the easiest to the hardest.
-   Titles, badges, streaks, and a leaderboard.
-   Administration page, and import and export of challenge packs.

## Technology direction

| Area                   | Technology                     |
| ---------------------- | ------------------------------ |
| Frontend               | React + TypeScript             |
| Backend API            | Python + FastAPI               |
| Persistent database    | PostgreSQL                     |
| Ephemeral coordination | Redis, if required             |
| Lab runtime            | Docker Engine + Docker Compose |
| Container control      | Docker SDK for Python          |
| Reverse proxy          | Traefik (planned)              |
| Browser terminal       | xterm.js                       |
| Challenge metadata     | YAML                           |
| Challenge instructions | Markdown                       |

## Repository layout

``` text
hackin/
├── AGENTS.md                 # Instructions for coding agents
├── PRD.md                    # Product requirements
├── README.md                 # Project overview and setup
├── ROADMAP.md                # Development phases and tasks
├── SKILLS.md                 # Agent skills and workflows
├── docker-compose.yml        # Local platform development stack
├── .env.example              # Documented environment variables
├── frontend/                 # React application
├── backend/                  # FastAPI control plane
├── challenge-engine/         # Isolated provisioning boundary
├── challenge-schema/         # Manifest schema, Compose policy, validator
├── database/                 # Migrations and database assets
├── proxy/                    # Reverse proxy configuration
├── challenges/               # Declarative challenge packs
├── example-apps/             # Sound applications to build challenges from
├── scripts/                  # Development and operations scripts
├── tests/                    # Unit and integration tests
└── docs/
    └── adr/                  # Architecture decision records
```

A challenge should be self-contained:

``` text
challenges/beginner/example-challenge/
├── challenge.yml
├── README.md
├── docker-compose.yml
├── services/
└── tests/
```

## Getting started

You need Docker Engine 28 or later with the Docker Compose plugin.

1.  Clone the repository and create your configuration:

    ``` bash
    cp .env.example .env
    ```

2.  Set `HACKIN_DB_PASSWORD` in `.env`. You can generate a value with
    `openssl rand -hex 24`.

3.  Start the platform and wait until it is healthy:

    ``` bash
    docker compose up -d --build --wait
    ```

4.  Create your account. You are asked for a password of at least 12
    characters:

    ``` bash
    docker compose exec backend python -m hackin_api.users create YOUR_NAME --admin
    ```

    Leave out `--admin` for other players. To change a password, use
    `set-password` instead of `create`.

5.  Open <http://127.0.0.1:8480> and sign in. You can also check the
    platform's health:

    ``` bash
    curl http://127.0.0.1:8480/api/health
    ```

Labs that need a shell open in a terminal on the challenge page. Every other
lab gets its own address, such as
`http://0123456789abcdef.localhost:8481/`. Chrome, Edge, and Firefox open
these addresses without any setup.

To stop the platform and keep its data:

``` bash
docker compose down
```

Adding `--volumes` to that command also permanently deletes the platform
database.

The platform listens only on this machine. To use another port, change
`HACKIN_HTTP_PORT` in `.env`. `HACKIN_LABS_PORT` does the same for labs.

## Administration

Accounts with the administrator role have an **Admin** page. There you can:

-   see every lab, read its output, and stop it;
-   publish or hide challenges, and see why a challenge is invalid;
-   add accounts, change roles, and set passwords;
-   read the most recent actions.

Open a hidden challenge from this page to preview it and try its lab.

To share challenges, or to add somebody else's:

``` bash
scripts/challenge-packs.sh export my-pack.zip beginner-welcome-001
scripts/challenge-packs.sh import their-pack.zip
```

**Read an imported pack before you rebuild the platform, above all its
Dockerfiles.** Building an image runs its commands on your computer. Packs
contain solutions, so do not give them to players.

## Operation

Run these commands in the repository.

**Restarting.** Labs keep running when the platform stops. They stay
isolated and cannot be reached until the platform is back, which reconnects
them within about 15 seconds. To remove all labs instead, use the cleanup
command.

**Updating.** Get the new version and start the platform again. Database
migrations run automatically, so make a backup first:

``` bash
docker compose up -d --build --wait
```

**Backing up.** This saves accounts, progress, and scores:

``` bash
docker compose exec -T db pg_dump -U hackin --clean --if-exists hackin > backup.sql
```

**Restoring.** This replaces the current data:

``` bash
docker compose stop backend
docker compose exec -T db psql -U hackin -v ON_ERROR_STOP=1 --single-transaction hackin < backup.sql
docker compose up -d --wait
```

**Cleaning up.** This lists all labs of this platform and removes them after
you confirm. It works even if the platform is not running, and never touches
other containers. Add `--images` to also remove the images built for labs:

``` bash
scripts/cleanup.sh
```

**Troubleshooting.** This prints versions, health, resource use, and recent
errors, without flags or the database password. Read the output before you
share it:

``` bash
scripts/diagnostics.sh
```

| Problem                                | What to do                                                                                            |
| -------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| `challenge-engine` keeps restarting    | Check that Docker Engine is version 28 or later                                                       |
| The browser cannot find a lab's address | Use Chrome, Edge, or Firefox, which open `*.localhost` addresses by themselves                        |
| A lab fails to start                   | Read `docker compose logs challenge-engine`. The first start needs internet access to download images |
| "no_subnet_available" in the log       | Set `HACKIN_LAB_SUBNET_POOL` to a private range that you do not use                                   |
| You forgot a password                  | Use `set-password` as described above                                                                 |

## Development

You need Python 3.12 and Node.js 26 or later, in addition to Docker.

| Command                          | Purpose                                                         |
| -------------------------------- | --------------------------------------------------------------- |
| `scripts/setup.sh`               | Install development dependencies for every component            |
| `scripts/check.sh`               | Run formatting, lint, type, and unit test checks                |
| `scripts/validate-challenges.sh` | Validate every challenge without Docker                         |
| `scripts/check-example-apps.sh`  | Start each example application and test its ordinary use        |
| `scripts/challenge-packs.sh`     | Export or import challenge packs                                |
| `scripts/lock.sh`                | Update Python lock files after a dependency change (needs `uv`) |

With the platform running, `npm run dev` in `frontend/` serves the UI
with live reload and uses the platform's API on port 8480.

`scripts/check.sh docker` tests the provisioning service with real
containers. `tests/e2e/play_challenges.py` solves every challenge on a running platform;
its header explains how to use it.

The backend tests use SQLite unless `HACKIN_TEST_DATABASE_URL` names a
disposable PostgreSQL database, whose Hackin tables they drop. CI runs both.

Database migrations live in `database/migrations` and run automatically
when the platform starts.

## Development principles

-   Keep the control plane separate from vulnerable challenge
    environments.
-   Challenge definitions are data, not backend conditionals.
-   Never accept arbitrary player-supplied Compose files.
-   Never expose the Docker socket to challenge containers or the
    browser-facing API.
-   Use per-instance networks, quotas, timeouts, and automatic cleanup.
-   Keep expected flags and private validation data server-side.
-   Test lifecycle failure paths and cleanup, not only the happy path.

See [AGENTS.md](AGENTS.md) for contributor and coding-agent rules,
[PRD.md](PRD.md) for requirements, [ROADMAP.md](ROADMAP.md) for phases
and tasks, and [SKILLS.md](SKILLS.md) for agent workflows.

## Challenge authoring overview

A challenge pack should include:

-   A unique, stable ID.
-   A versioned `challenge.yml`.
-   A player-facing `README.md`.
-   A Compose environment containing only required services.
-   Learning outcomes, prerequisites, objectives, and hints.
-   Server-side validation configuration.
-   Resource limits, network policy, and lifecycle timeout.
-   Tests or a documented verification procedure.

Example challenge IDs:

-   `beginner-linux-filesystem-001`
-   `beginner-http-basics-001`
-   `beginner-sql-injection-001`
-   `intermediate-python-input-001`
-   `intermediate-node-api-001`

See [docs/challenge-authoring.md](docs/challenge-authoring.md) for the
manifest format, the Compose rules, and a complete example. Validate your
work without Docker using `scripts/validate-challenges.sh`.

## Security model

**Hackin is for a trusted operator and trusted players on one computer. Do
not expose it to a network or to people you do not trust.** In particular:

-   Containers share the kernel of your computer. A player who can exploit
    the kernel can leave a lab.
-   The provisioning service controls Docker, which is equivalent to being
    root on your computer.
-   The platform uses HTTP without encryption, and listens only on
    `127.0.0.1`.
-   Anyone who can read this repository can find the flags.

The [security review](docs/security-review.md) lists what was checked and
the accepted risks.

Hackin has three logical zones:

1.  **Control plane:** frontend, API, authentication, database, scoring,
    and catalog.
2.  **Provisioning plane:** a restricted service that validates and
    manages approved lab deployments.
3.  **Challenge plane:** disposable vulnerable services isolated per
    instance.

Docker containers share the host kernel and are not equivalent to
virtual machines. For public or untrusted users, host the challenge
plane on a dedicated machine/VM. Use disposable VMs or microVMs for
kernel exploitation or other high-risk exercises.

Baseline protections:

-   No privileged containers by default.
-   No Docker socket in challenge workloads.
-   No sensitive host mounts.
-   No outbound internet from challenge networks by default.
-   CPU, memory, PID, storage, and lifetime limits.
-   Explicitly approved service exposure only.
-   Per-instance resource labels and idempotent cleanup.
-   Server-side authorization and flag validation.

## Documentation

-   `AGENTS.md` --- instructions for AI coding agents and contributors.
-   `PRD.md` --- product goals, user journeys, functional requirements,
    architecture, acceptance criteria, and roadmap.
-   `SKILLS.md` --- task workflows and implementation checklists.
-   `ROADMAP.md` --- development phases and task checklists.
-   `docs/challenge-authoring.md` --- how to write and validate a
    challenge.
-   `docs/security-review.md` --- findings, fixes, and accepted risks.
-   `docs/mvp-acceptance.md` --- evidence for each acceptance criterion.
-   `docs/adr/` --- records of significant architecture decisions.

## License

Hackin is licensed under the [Apache License 2.0](LICENSE). Unless you state
otherwise, contributions you submit are licensed under the same terms.

The software that Hackin downloads, such as container images and packages,
has its own licenses.
