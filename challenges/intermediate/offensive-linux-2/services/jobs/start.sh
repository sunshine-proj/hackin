set -eu
python3 /srv/jobs/server.py &
until python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:9000/health')" 2>/dev/null; do sleep 1; done
touch /tmp/ready
exec sleep infinity
