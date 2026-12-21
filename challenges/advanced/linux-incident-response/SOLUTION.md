# Maintainer notes

## Solution

All paths are below `~/server`.

-   `first-entry`: `account: backup`, `address: 198.51.100.23`, `time: 02:41`.
    The address 203.0.113.44 is only noise and never gets in. The intruder tried
    one password every three hours. The other sign-ins of `backup` come from
    192.0.2.30.
-   `foreign-keys`: in `root/.ssh/authorized_keys`, remove the second line. Its
    comment is `ben@office`, but Ben's key is the third one.
-   `autostart`: remove `etc/ld.so.preload`,
    `etc/systemd/system/shop-metrics.service`, and `etc/profile.d/locale-fix.sh`.
    The date of the first one was forged.
-   `programs`: copy `trusted/originals/shop-report` to `usr/local/bin`, and
    remove `usr/local/bin/.font-cache`. The list in `var/lib/shop/checksums` was
    changed by the intruder and matches the changed program.
-   `ssh-settings`: remove `50-cloud-init.conf` and `60-office.conf` in
    `etc/ssh/sshd_config.d`, and the `Match` block at the end of `sshd_config`.

Removing only the dangerous lines, or turning them into comments, also counts.
The file `etc/motd` was changed later, by Anna.

## Security note

Players use a shell as uid 1000 through the platform's terminal. The container
has no network route, no capabilities, and a read-only root filesystem. The files that the
intruder left are harmless texts that nothing runs. The addresses are reserved
for documentation, and the keys are made up. The SSH server is only used to
print its settings, with a host key that is created at every start.
No port is exposed. The checks are part of the image, so players cannot change
them.

## Limits

128 MiB of memory, half a CPU, and 64 processes.
