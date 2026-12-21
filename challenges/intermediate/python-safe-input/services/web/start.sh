# The home directory is an empty tmpfs at every start, so fill it first.
set -eu
cp -r /opt/home/. /home/player/
python /home/player/app/server.py >/tmp/server.log 2>&1 &
touch /tmp/ready
exec sleep infinity
