# Challenge authoring

A challenge is a directory of data. Adding one needs no platform code.

## Layout

Put the challenge under the directory named after its difficulty:

``` text
challenges/beginner/example/
├── challenge.yml          # Manifest
├── README.md              # Player guide
├── docker-compose.yml     # Lab services
├── SOLUTION.md            # Maintainer notes, never shown to players
└── services/              # Build directories
```

Keep solutions, build notes, and the security note in `SOLUTION.md`, below
the headings `## Solution` and `## Security note`. The player guide needs
`## Scenario`, `## Your task`, and `## Scope`. It is
left out of the platform images. Everything in `README.md` is visible to
players.

## Workflow

1.  Write the files, starting from the example below.
2.  Validate them. This does not use Docker:

    ``` bash
    scripts/validate-challenges.sh
    ```

3.  Rebuild the platform to publish the change:

    ``` bash
    docker compose up -d --build --wait
    ```

4.  Add a solution to `tests/e2e/solutions.py`, so that CI can play the
    challenge.

5.  Start the lab, solve it, reset it, and stop it. If it does not start,
    the reason is in the log of the provisioning service
    (`docker compose logs challenge-engine`), with the last output of the
    service that failed.

Challenges with `published: false` are validated but hidden from players.
If a challenge is invalid, it is hidden and the reason is written to the
backend log (`docker compose logs backend`).

## Manifest

This is a complete `challenge.yml`:

``` yaml
schema_version: 1
id: beginner-example-001
content_version: 1
published: true
name: Example challenge
category: web
difficulty: beginner
description: Find two flags on a small website.
learning_objectives:
  - Read an HTTP response
prerequisites:
  - Basic command line use
points: 100
estimated_minutes: 15

services:
  - name: web
    expose:
      protocol: http
      port: 8080
  - name: db

objectives:
  ordered: true
  items:
    - id: find-header
      type: flag
      title: Find the header
      description: Submit the flag from the response headers.
      points: 40
    - id: find-page
      type: flag
      title: Find the page
      description: Submit the flag from the hidden page.
      points: 60

hints:
  - id: look-at-headers
    objective: find-header
    text: Ask curl to show the response headers.
    cost: 10

deployment:
  compose_file: docker-compose.yml
  startup_timeout_seconds: 60

lifecycle:
  max_lifetime_minutes: 60

# Private: SHA-256 of each complete flag, including HACKIN{}.
validation:
  - objective: find-header
    type: flag
    sha256: 7e0cafdc000f5a1073d750d7012c50ed876e2aadd7606c7a4beda393efbe8f33
  - objective: find-page
    type: flag
    sha256: e7e0b849b10c62ae8b621a17b8a2d1d667e0482e67835939f47574df2794d954
```

Rules that are easy to miss:

-   Unknown keys are errors.
-   IDs are lowercase words joined by hyphens. Never change or reuse a
    challenge ID.
-   Increase `content_version` whenever players would notice a change, and
    always when a flag changes. Running labs of the old version then ask to
    be reset.
-   Do not rename the ID of an objective or hint. Players would lose their
    completion of it, though they keep their points.
-   With `ordered: true`, players must complete the required objectives in
    the listed order.
-   `tags` is an optional list of words for the search, such as
    `tags: [http, headers]`.
-   Set `required: false` for a bonus objective. It adds points, but is not
    needed to complete the challenge.
-   `points` must equal the sum of the objectives' points, and hints may
    not cost more than that in total.
-   `services` must list the same names as `docker-compose.yml`. Exactly
    one service must have `expose`; it is the only one players can reach.
-   `expose` offers either a website or a terminal on the challenge page:

    ``` yaml
    expose:
      protocol: http
      port: 8080
    ```

    ``` yaml
    expose:
      protocol: terminal
      command: ["/bin/bash", "-l"]
    ```

    The command runs as the service's user, in its `working_dir`. The image
    needs `/bin/sh`.
-   Every objective needs exactly one `validation` entry.

## Flags

Flags look like `HACKIN{...}`. The manifest stores only a hash, which anyone
with the repository can try to guess, so make flags long and random:

``` bash
flag="HACKIN{$(openssl rand -hex 16)}"
echo "$flag"
printf '%s' "$flag" | sha256sum
```

See [ADR 0009](adr/0009-scoring.md) for how points, hints, and completion
work.

Validation fails if `challenge.yml` or `README.md` contains one of the
expected flags.

## Objectives without a flag

An objective can be checked by a command instead. Use the type `check` for
the objective and in `validation`:

``` yaml
validation:
  - objective: private-letter
    type: check
    service: server
    command: ["/bin/sh", "-c", "test \"$(stat -c %a /home/player/letter)\" = 600"]
```

The platform runs the command when the player selects **Check my work**. Exit
status 0 means done, and 1 means not done yet. The command has 5 seconds, runs
as the service's user, and needs the `timeout` program in the image.

Make sure that a change by the player takes effect at once, or give them a
command that applies it and reports failures. Caches and refused reloads would
otherwise make a correct solution look wrong.

Closing a terminal ends every program that was started in it. A command that
starts a server must therefore detach it, for example with `setsid`.

Test how the lab behaves instead of comparing files, so that every correct
solution counts. Also test that legitimate use still works. Otherwise,
blocking everything would solve the objective. A check that only looks
whether a file exists is not accepted in a published challenge, because an empty
file would solve it. A published challenge also needs at least one service with
`build`. For longer checks, put a script
into the image, as in `challenges/beginner/nginx-private-files`.

## Pairs of attack and defense

A pair shows one weakness from both sides. The offensive challenge:

-   runs an application with a real weakness, built from its own files;
-   gives flags that can only be reached by using that weakness;
-   has a solution in `tests/e2e/solutions.py` that performs the attack.

Its defensive partner:

-   contains the same kind of weakness;
-   checks that the attack fails and that ordinary use still works;
-   rejects at least one incomplete repair in the end-to-end test.

To start, copy an application from `example-apps/` and change the copy. See
[ADR 0016](adr/0016-example-applications.md), and
[ADR 0017](adr/0017-gaining-rights-in-linux-labs.md) for challenges about rights
in Linux. `intermediate-python-input-001` and
`intermediate-python-safe-input-001` are a complete example. Add each finished
pair to the path "Attack, then defend".

## Learning paths

`challenges/paths.yml` lists learning paths. Each has an ID, a name, a
description, and the IDs of its challenges in order. Add every published
challenge to at least one path. If the file has a mistake, no paths are shown
and the reason is on the administration page.

A path with `locked: true` is a game of levels. Each level opens only after
the player completes the one before it, and the server refuses to start a lab,
reveal a hint, or accept a flag for a level that is still locked.
Administrators are never locked out. A challenge can be a level of only one
locked path. See [ADR 0019](adr/0019-levels-that-open-in-order.md).

``` yaml
  - id: the-game
    name: The game
    description: Thirty levels, from the easiest to the hardest.
    locked: true
    challenges:
      - beginner-game-level-01-001
      - beginner-game-level-02-001
```

## Compose rules

This is the matching `docker-compose.yml`:

``` yaml
services:
  web:
    build: ./services/web
    user: "10001:10001"
    read_only: true
    tmpfs:
      - /tmp:size=16m
    mem_limit: 64m
    cpus: 0.25
    pids_limit: 64
    depends_on: [db]
    healthcheck:
      test: ["CMD", "wget", "-q", "-O", "/dev/null", "http://127.0.0.1:8080/"]
      interval: 5s
      timeout: 2s
      retries: 5
  db:
    image: redis:8.0.3-alpine
    user: "999:999"
    read_only: true
    tmpfs:
      - /data:size=16m,uid=999,gid=999
    mem_limit: 64m
    cpus: 0.25
    pids_limit: 64
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      timeout: 2s
      retries: 5
```

Only these service keys are accepted:

| Key                                     | Rule                                                      |
| --------------------------------------- | --------------------------------------------------------- |
| `image` or `build`                      | Exactly one. `build` is a subdirectory with a Dockerfile  |
| `user`                                  | Required. Numeric `uid:gid`, not root                     |
| `read_only`                             | Required. Always `true`; write only to `tmpfs` mounts     |
| `mem_limit`                             | Required. At most `1g`                                    |
| `cpus`                                  | Required. At most `1`                                     |
| `pids_limit`                            | Required. At most `256`                                   |
| `healthcheck`                           | Required. `test` is a list starting with `CMD`            |
| `tmpfs`                                 | Optional. Each entry needs a size of at most `512m`       |
| `environment`                           | Optional. A mapping, not a list                           |
| `depends_on`                            | Optional. A list of service names without cycles          |
| `command`, `entrypoint`, `working_dir`  | Optional                                                  |

-   Images, including base images in Dockerfiles, must be pinned to a
    version tag or digest. `latest` is not accepted.
-   All services together may use at most `1g` of memory and 2 CPUs.
-   Programs that start one process per CPU core, such as nginx, can exceed
    `pids_limit` on large machines. Set the number of processes explicitly.
-   `$` is not accepted anywhere, because Compose would expand it. Put
    shell logic in a script inside the image.
-   Programs in `tmpfs` cannot be run directly, whatever their permissions
    are. Run them through their interpreter, such as `sh script.sh`, or put
    them into the image.
-   If an image declares a `VOLUME`, cover its path with a `tmpfs` entry.
    Otherwise the lab does not start. Validation cannot detect this.
-   Ports, volumes, networks, and capabilities cannot be set. The platform
    controls them.

See [ADR 0004](adr/0004-translate-an-allowed-compose-subset.md) for the
reasons, and before proposing an exception. The introductory challenge in
`challenges/beginner/welcome` is a small working example.
