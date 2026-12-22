set -eu
nginx -c /etc/shop/nginx.conf
sleep 1
( while true; do
    for page in account messages security; do
      curl -s -o /dev/null -b 'session=s-admin-8f2d' http://127.0.0.1:8080/$page
    done
    sleep 5
  done ) &
touch /tmp/ready
exec sleep infinity
