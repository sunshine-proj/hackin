FROM postgres:17.12-alpine
COPY init.sql /docker-entrypoint-initdb.d/init.sql
COPY bash_profile /home/player/.bash_profile
COPY check /usr/local/bin/check
RUN chmod 755 /usr/local/bin/check
