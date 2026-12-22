# The home directory is an empty tmpfs at every start, so fill it first.
# The programs below run in the background, as the player, with the
# arguments that a sysadmin would have typed. They listen only on localhost.
set -eu
cp -r /opt/home/. /home/player/
cd /home/player
setsid sh /opt/office/sync-helper.sh --token 'HACKIN{f5576a9966eed4d7fb59abed38524f22}' >/dev/null 2>&1 &
setsid python3 -m http.server 8080 --bind 127.0.0.1 --directory /opt/www >/dev/null 2>&1 &
sleep 1
touch /tmp/ready
exec sleep infinity
