# The home directory is an empty tmpfs at every start, so fill it first.
set -eu
umask 022
cp -r /opt/home/. /home/player/
cd /home/player/office
find . -type d -exec chmod 755 {} +
find . -type f -exec chmod 644 {} +
touch /tmp/ready
exec sleep infinity
