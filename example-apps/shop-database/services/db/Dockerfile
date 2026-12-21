FROM postgres:17.12-alpine
COPY init.sql /docker-entrypoint-initdb.d/init.sql
COPY --chmod=755 check-usage /usr/local/bin/check-usage
CMD ["postgres", "-c", "shared_buffers=16MB"]
