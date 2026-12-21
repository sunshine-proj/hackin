# The home directory is an empty tmpfs at every start, so fill it first.
set -eu
cp -r /opt/home/. /home/player/
php /opt/create-database.php
# Without the cache, which looks for changed files only every 2 seconds, a repair works
# as soon as it is saved.
php -d opcache.enable=0 -d display_errors=0 -d log_errors=1 -d session.save_path=/tmp \
  -S 127.0.0.1:8080 -t /home/player/app >/tmp/server.log 2>&1 &
touch /tmp/ready
exec sleep infinity
