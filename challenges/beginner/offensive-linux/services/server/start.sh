# The home directory is an empty tmpfs at every start, so fill it first.
set -eu
cp -r /opt/home/. /home/player/
find /home/player/office -type d -exec chmod 755 {} +
find /home/player/office -type f -exec chmod 644 {} +
chmod 755 /home/player/office/scripts/backup.sh
touch /tmp/ready
exec sleep infinity
