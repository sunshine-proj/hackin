# The home directory and the data directory are empty tmpfs mounts at every start.
set -eu
printf '127.0.0.1:5432:shop:website:silver-spoon\n' > /home/player/.pgpass
chmod 600 /home/player/.pgpass
export PGDATA=/var/lib/postgresql/data
# Set up the cluster with local trust only while the seed runs. The lab's own rules come after.
initdb -D "$PGDATA" -U postgres --auth-local=trust --auth-host=scram-sha-256 >/dev/null
pg_ctl -D "$PGDATA" -w -o "-c listen_addresses=127.0.0.1 -c unix_socket_directories=/var/run/postgresql" start >/dev/null
psql -q -v ON_ERROR_STOP=1 -h /var/run/postgresql -U postgres -d postgres -c "CREATE DATABASE shop"
psql -q -v ON_ERROR_STOP=1 -h /var/run/postgresql -U postgres -d shop -f /docker-entrypoint-initdb.d/init.sql
pg_ctl -D "$PGDATA" -w -m fast stop >/dev/null
cp /etc/shop/pg_hba.conf "$PGDATA/pg_hba.conf"
( until pg_isready -h 127.0.0.1 -d shop >/dev/null 2>&1; do sleep 1; done; touch /tmp/ready ) &
exec postgres -D "$PGDATA" -c shared_buffers=16MB -c listen_addresses=127.0.0.1 -c unix_socket_directories=/var/run/postgresql
