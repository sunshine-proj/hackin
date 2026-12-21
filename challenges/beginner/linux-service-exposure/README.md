## Scenario

A small office has one server. Before a new network is connected, you are asked
a simple question: what does this server offer, and to whom? Nobody knows the
answer.

## The server

Several services are running in the lab. Each has a file in `~/services` with its
settings. After you change one, run `apply` to start all services again.

These commands show the current state:

| Command              | What it shows                                          |
| -------------------- | ------------------------------------------------------ |
| `ss -ltn`            | Addresses and ports on which a service listens         |
| `ps -eo args`        | All processes with their arguments                     |

Every user of a computer can see the arguments of all processes.

Ask a service with `curl`. The address `127.0.0.2` stands for the one that other
computers use:

``` bash
curl http://127.0.0.2:8080/
curl http://127.0.0.2:8082/
curl -H 'X-Password: amber-river-9' http://127.0.0.2:8082/
```

## Editing files

Open a file with `nano`, for example `nano services/reports.conf`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## Your task

Complete the objectives in any order. **Check my work** asks the running server,
so run `apply` first. The website must stay
public, and the reports must keep working on the server itself.

A firewall would be a useful second line of defense. But a service that does not
listen needs no protection.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
