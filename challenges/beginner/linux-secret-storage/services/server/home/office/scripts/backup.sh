#!/bin/sh
# Store a backup. The key comes from etc/environment.sh.
. "$(dirname "$0")/../etc/environment.sh"
office-service upload --secret "$UPLOAD_KEY"
