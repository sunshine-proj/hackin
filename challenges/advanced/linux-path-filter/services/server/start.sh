# Start the lab. The home folder is an empty tmpfs at every start.
set -eu
touch /tmp/ready
exec sleep infinity
