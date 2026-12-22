set -eu
mkdir -p /srv/data
php -d display_errors=1 -S 127.0.0.1:8080 -t /srv/app /srv/app/index.php >/tmp/php.log 2>&1 &
sleep 1
touch /tmp/ready
exec sleep infinity
