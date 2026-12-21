# The home directory is an empty tmpfs at every start, so fill it first.
set -eu
cp -r /opt/home/. /home/player/
chmod 000 /home/player/letters/locked.txt
touch /tmp/ready
exec sleep infinity
