# The home directory is an empty tmpfs at every start, so fill it first.
set -eu
cp -r /opt/home/. /home/player/
ssh-keygen -q -t ed25519 -N '' -f /tmp/host-key

cd /home/player/server
chmod 755 usr/local/bin/* /home/player/trusted/originals/*
# The intruder's copy of a shell, which would run as its owner. It is only a text here.
chmod 4755 usr/bin/passwd usr/local/bin/.font-cache

# The files' dates belong to the story, and one of them was forged.
find . -exec touch -d '2026-03-02T10:15:00Z' {} +
touch -d '2026-12-14T02:49:31Z' root/.ssh/authorized_keys
touch -d '2026-12-14T02:52:08Z' etc/systemd/system/shop-metrics.service
touch -d '2026-12-14T02:53:40Z' etc/profile.d/locale-fix.sh
touch -d '2026-12-14T02:58:12Z' usr/local/bin/shop-report var/lib/shop/checksums
touch -d '2026-12-14T03:01:55Z' usr/local/bin/.font-cache
touch -d '2026-12-14T03:04:20Z' etc/ssh/sshd_config
touch -d '2026-12-15T09:20:00Z' etc/motd
touch -d '2026-12-15T23:59:00Z' var/log/auth.log

touch /tmp/ready
exec sleep infinity
