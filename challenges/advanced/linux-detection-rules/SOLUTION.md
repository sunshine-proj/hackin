# Maintainer notes

## Solution

`~/rules.toml`:

``` toml
[web-shell]
match = [{ event = "start", parent = '^/usr/sbin/(php-fpm8\.2|nginx)( \(deleted\))?$' }]
except = [
  { program = '^/usr/sbin/php-fpm8\.2$', command = '^php-fpm: pool www$' },
  { program = '^/usr/sbin/nginx( \(deleted\))?$', command = '^nginx: worker process$' },
  { program = '^/bin/sh$', command = '^/bin/sh -c /usr/bin/convert /var/www/uploads/[\w.-]+ -resize \d+x\d+ /var/www/thumbs/[\w.-]+\Z' },
]

[disguised-process]
match = [{ event = "start", name = '^\[' }]
except = [{ program = '^$', parent = '^$', ppid = '^2$' }]

[temporary-programs]
match = [{ event = "start", program = '^(/tmp/|/var/tmp/|/dev/shm/|/memfd:)' }]
except = [{ user = '^deploy$', parent = '^/usr/local/bin/deploy$', program = '^/var/tmp/deploy-\d+/install$' }]

[unknown-connections]
match = [{ event = "connect" }]
except = [
  { user = '^www-data$', program = '^/usr/sbin/php-fpm8\.2$', address = '^10\.0\.0\.5$', port = '^5432$' },
  { user = '^www-data$', program = '^/usr/sbin/php-fpm8\.2$', address = '^198\.51\.100\.20$', port = '^443$' },
  { user = '^backup$', program = '^/usr/bin/ssh$', address = '^10\.0\.0\.30$', port = '^22$' },
  { user = '^systemd-timesync$', program = '^/usr/lib/systemd/systemd-timesyncd$', address = '^10\.0\.0\.1$', port = '^123$' },
  { user = '^_apt$', program = '^/usr/lib/apt/methods/http$', address = '^10\.0\.0\.40$', port = '^80$' },
]
```

Other rules that give the same alarms count as well: the check compares the
alarms, not the text.

-   `web-shell`: the parent, not the command. The intruder added `; curl ...`,
    `&& id`, a line break, `$(id)`, and `../` to the thumbnail command, and used
    perl, dash, and python. In Python, `$` also matches before a final line break,
    which is why the example uses `\Z`.
-   `disguised-process`: kernel threads have no program. An exception for `root`
    misses the renamed `kworker-stats` in the hidden recording.
-   `temporary-programs`: an exception for everything below `/var/tmp/deploy-`
    misses the installer started by PHP or by hand, and `install.sh`.
-   `unknown-connections`: anchors, escaped dots, and the program and user of
    each connection.

The end-to-end test tries all four incomplete rules at once.

## Recordings

`services/server/detection/make-recordings.py` writes all four recordings. The
copies in `/usr/local/lib/detection` carry the labels that the check compares
with. `another-night` and `another-week` exist only there. Change the script and
run it again, rather than editing the files.

## Security note

Players use a shell as uid 1000 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem. Nothing
in the lab runs except the shell. The recordings are made up, and the addresses
are from the ranges for documentation and private networks.
No port is exposed. The checks are part of the image, so players cannot change
them.

## Limits

128 MiB of memory, half a CPU, and 64 processes.
