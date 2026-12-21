# The home directory is an empty tmpfs at every start, so fill it first.
set -eu
cp -r /opt/office /home/player/
cd /home/player/office
find . -type d -exec chmod 755 {} +
find . -type f -exec chmod 644 {} +
chmod 700 private scripts
chmod 600 private/* etc/shadow
chmod 700 scripts/*
touch /tmp/ready
exec sleep infinity
