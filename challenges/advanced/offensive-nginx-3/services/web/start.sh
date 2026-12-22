set -eu
nginx -c /etc/shop/nginx.conf
sleep 1
touch /tmp/ready
exec sleep infinity
