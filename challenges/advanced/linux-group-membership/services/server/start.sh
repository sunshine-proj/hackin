# Start the lab. The home folder is an empty tmpfs at every start.
set -eu
cp -r /opt/office/. /home/player/
touch /tmp/ready
exec sleep infinity
