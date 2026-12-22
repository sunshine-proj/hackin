#!/bin/sh
# Nightly copy of the office files. Run it with the name of the archive to write.
ARCHIVE_PASSWORD='HACKIN{21423e516c1259a495add93b5e95fc35}'
tar -cf "$1" -C /home/player/office public projects
