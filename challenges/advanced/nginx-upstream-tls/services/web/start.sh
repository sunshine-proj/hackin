# The home directory is an empty tmpfs at every start, so fill it first.
set -eu
cp -r /opt/home/. /home/player/
network reset
nginx -c /etc/shop/backends.conf
nginx -c /home/player/nginx.conf
touch /tmp/ready
exec sleep infinity
