# The home directory is an empty tmpfs at every start, so fill it first.
set -eu
cp -r /opt/office/. /home/player/office/
ln -s /opt/records /home/player/records
touch /tmp/ready
exec sleep infinity
