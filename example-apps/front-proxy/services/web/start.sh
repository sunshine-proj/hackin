set -eu
nginx -c /etc/shop/backends.conf
exec nginx -c /etc/shop/nginx.conf -g 'daemon off;'
