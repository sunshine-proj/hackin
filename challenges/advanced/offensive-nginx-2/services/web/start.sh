set -eu
nginx -c /etc/shop/nginx.conf
sleep 1
# The office's own visitor: it reads the records page through the proxy every few seconds.
( while true; do
    curl -s -o /dev/null -H 'Cookie: office=HACKIN{f73da9577b2890d9463d342ef8fba93d}' -H 'Authorization: Bearer HACKIN{e8224ba02adb29f861908618d11779ec}' http://127.0.0.1:8080/records/
    sleep 5
  done ) &
touch /tmp/ready
exec sleep infinity
