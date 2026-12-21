# The home directory is an empty tmpfs at every start, so fill it first.
set -eu
cp -r /opt/home/. /home/player/
exec docker-entrypoint.sh postgres \
  -c hba_file=/home/player/pg_hba.conf \
  -c password_encryption=md5 \
  -c shared_buffers=16MB \
  -c listen_addresses=127.0.0.1
