FROM postgres:17.12-alpine
RUN apk add --no-cache nano
COPY init.sql /docker-entrypoint-initdb.d/init.sql
COPY home /opt/home
COPY start.sh check /usr/local/bin/
RUN chmod 755 /usr/local/bin/check
ENTRYPOINT []
CMD ["/bin/sh", "/usr/local/bin/start.sh"]
