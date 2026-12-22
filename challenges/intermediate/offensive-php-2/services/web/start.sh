set -eu
# The office's bot: it signs in with each link that a clerk sent in /srv/data/inbox.
( while true; do
    if [ -f /srv/data/inbox ]; then
      sid=$(cat /srv/data/inbox); rm -f /srv/data/inbox
      curl -s -o /dev/null -b "PHPSESSID=$sid" -d 'name=admin&password=parcel-admin-2026' http://127.0.0.1:8080/login
    fi
    sleep 2
  done ) &
php -d display_errors=0 -S 127.0.0.1:8080 -t /srv/app /srv/app/index.php >/tmp/php.log 2>&1 &
sleep 1
touch /tmp/ready
exec sleep infinity
