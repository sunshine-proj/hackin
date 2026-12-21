# The home directory is an empty tmpfs at every start, so fill it first.
set -eu
cp -r /opt/home/. /home/player/
cd /home/player/audit/root
chmod 755 opt/shop/backup.sh opt/shop/rotate-logs.sh
chmod 777 opt/shop/report.sh
touch /tmp/ready
exec sleep infinity
