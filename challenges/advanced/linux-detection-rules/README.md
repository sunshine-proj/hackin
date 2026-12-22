## Scenario

A tea shop's web server was broken into in the night to December 14. Its
monitoring recorded every program that started and every connection, and raised no
alarm at all. The rules were written after the last break-in, which used other
tricks. Write rules that do not depend on the intruder's choice of names.

## The recordings

The directory `recordings` contains two recordings of the server, one record per
line:

| File               | Content                                          |
| ------------------ | ------------------------------------------------ |
| `quiet-week.jsonl` | An ordinary week, in which nothing happened       |
| `break-in.jsonl`   | The night of the break-in, among ordinary work    |

A record of the event `start` has the fields `id`, `time`, `pid`, `ppid`, `user`,
`program` (the file that runs), `name` (what the process calls itself), `command`,
`parent` (the program of the process that started it), and `cwd`. A record of the
event `connect` has `id`, `time`, `pid`, `user`, `program`, `address`, and `port`.

``` bash
jq -c 'select(.user == "www-data")' recordings/break-in.jsonl | less
jq -r .program recordings/quiet-week.jsonl | sort | uniq -c
```

## What is ordinary

-   nginx and PHP (`/usr/sbin/php-fpm8.2`) start their own workers. After an
    update, the running nginx shows its program as `/usr/sbin/nginx (deleted)`.
-   For each uploaded picture, PHP runs exactly
    `/bin/sh -c /usr/bin/convert /var/www/uploads/FILE -resize WxH /var/www/thumbs/FILE`.
    File names contain letters, digits, `_`, `-`, and `.`.
-   Kernel threads have no program and no parent program. Their parent is process 2.
-   The user `deploy` runs `/usr/local/bin/deploy`, which starts the installer
    `/var/tmp/deploy-NUMBER/install` of a new version.
-   The company expects five connections, and no others:

    | User               | Program                                | Address       | Port |
    | ------------------ | -------------------------------------- | ------------- | ---- |
    | `www-data`         | `/usr/sbin/php-fpm8.2`                 | 10.0.0.5      | 5432 |
    | `www-data`         | `/usr/sbin/php-fpm8.2`                 | 198.51.100.20 | 443  |
    | `backup`           | `/usr/bin/ssh`                         | 10.0.0.30     | 22   |
    | `systemd-timesync` | `/usr/lib/systemd/systemd-timesyncd`   | 10.0.0.1      | 123  |
    | `_apt`             | `/usr/lib/apt/methods/http`            | 10.0.0.40     | 80   |

## The rules

The rules are in `~/rules.toml`, whose comments explain them. `detect` shows the
alarms of every rule in both recordings:

``` bash
detect
detect --rule web-shell
detect recordings/quiet-week.jsonl
```

## Editing files

Open a file with `nano`, for example `nano rules.toml`. Save with Ctrl+O and Enter,
and leave with Ctrl+X.

## Your task

Complete the objectives in any order, and select **Check my work** after each.
The check uses both recordings, and others with tricks and ordinary work that you
have not seen. A rule must raise an alarm for every record it describes, and for no
other.

## Scope

Work only inside this lab. You do not need an administrator account.

## If something breaks

Reset the lab to return every file to its original state.
