FROM nginxinc/nginx-unprivileged:1.30.6-alpine
USER root
RUN apk add --no-cache bash nano curl
COPY nginx.conf /etc/shop/nginx.conf
COPY site /srv/site
COPY test /srv/test
COPY start.sh /usr/local/bin/start.sh
USER 101:101
ENTRYPOINT []
CMD ["/bin/sh", "/usr/local/bin/start.sh"]
