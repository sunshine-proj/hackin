# The home directory is an empty tmpfs at every start, so fill it first.
set -eu
cp -r /opt/home/. /home/player/
cd /home/player/server
chmod 755 . keys scripts
chmod 644 keys/web.key
chmod 666 keys/backup.key
chmod 666 scripts/backup.sh
chmod 777 public shared
chmod 600 public/index.html
chmod 777 public/opening-hours.txt
chmod 700 public/images
chmod 644 public/images/logo.txt
chmod 666 shared/notes.txt
touch /tmp/ready
exec sleep infinity
