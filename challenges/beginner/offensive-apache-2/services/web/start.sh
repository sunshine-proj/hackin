set -eu
/usr/local/apache2/bin/httpd -f /etc/archive/httpd.conf
sleep 1
touch /tmp/ready
exec sleep infinity
