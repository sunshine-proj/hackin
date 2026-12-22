set -eu
node /srv/app/server.mjs &
until curl -fs -o /dev/null http://127.0.0.1:8080/health; do sleep 1; done
touch /tmp/ready
exec sleep infinity
