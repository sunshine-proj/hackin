set -eu
mkdir -p /srv/data/pictures
php /opt/create-database.php
exec php -d display_errors=0 -d log_errors=1 -d expose_php=0 -d session.save_path=/tmp \
  -d session.use_strict_mode=1 -d session.cookie_httponly=1 -d session.cookie_samesite=Lax \
  -S 0.0.0.0:8080 -t /srv/app /srv/app/index.php
