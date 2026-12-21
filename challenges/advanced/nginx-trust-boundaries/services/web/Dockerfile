FROM nginxinc/nginx-unprivileged:1.30.6-alpine
USER root
RUN apk add --no-cache bash nano openssl \
    && mkdir -p /etc/shop/tls \
    && openssl req -x509 -newkey rsa:2048 -nodes -days 3650 -subj /CN=shop.example \
        -addext subjectAltName=DNS:shop.example \
        -keyout /etc/shop/tls/shop.key -out /etc/shop/tls/shop.crt \
    && chown 101:101 /etc/shop/tls/shop.key
COPY home /opt/home
COPY application.conf /etc/shop/application.conf
COPY site /srv/site
COPY start.sh apply visit check /usr/local/bin/
RUN chmod 755 /usr/local/bin/apply /usr/local/bin/visit /usr/local/bin/check
USER 101:101
ENTRYPOINT []
CMD ["/bin/sh", "/usr/local/bin/start.sh"]
