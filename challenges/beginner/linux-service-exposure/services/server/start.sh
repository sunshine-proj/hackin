# The home directory is an empty tmpfs at every start, so fill it first.
set -eu
umask 022
cp -r /opt/home/. /home/player/
sh /usr/local/bin/apply
touch /tmp/ready
exec sleep infinity
