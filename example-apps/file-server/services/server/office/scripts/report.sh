#!/bin/sh
# Count the sign-ins of each account in the log.
sed -n 's/.*Accepted [a-z]* for \([a-z]*\) .*/\1/p' "$(dirname "$0")/../log/auth.log" | sort | uniq -c
