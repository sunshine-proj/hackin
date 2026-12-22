# The home directory is an empty tmpfs at every start, so fill it first.
set -eu
cp -r /opt/home/. /home/player/
/usr/local/apache2/bin/httpd -f /etc/archive/internal-services.conf -k start
/usr/local/apache2/bin/httpd -f /home/player/httpd.conf -k start
touch /tmp/ready
exec sleep infinity
