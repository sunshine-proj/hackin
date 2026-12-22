FROM postgres:17.12-alpine
RUN apk add --no-cache nano
COPY init.sql /docker-entrypoint-initdb.d/init.sql
COPY pg_hba.conf /etc/shop/pg_hba.conf
COPY start.sh /usr/local/bin/start.sh
ENTRYPOINT []
CMD ["/bin/sh", "/usr/local/bin/start.sh"]
