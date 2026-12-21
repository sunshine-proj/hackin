# The home directory is an empty tmpfs at every start, so fill it first.
set -eu
cp -r /opt/home/. /home/player/
mkdir -p /home/player/logs
/usr/local/bin/apply
touch /tmp/ready
exec sleep infinity
