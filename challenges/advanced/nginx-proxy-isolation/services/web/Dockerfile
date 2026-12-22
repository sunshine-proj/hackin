FROM nginxinc/nginx-unprivileged:1.30.6-alpine
USER root
RUN apk add --no-cache bash nano
COPY home /opt/home
COPY backends.conf /etc/shop/backends.conf
COPY invoices /srv/invoices
COPY start.sh apply check /usr/local/bin/
RUN chmod 755 /usr/local/bin/apply /usr/local/bin/check
USER 101:101
ENTRYPOINT []
CMD ["/bin/sh", "/usr/local/bin/start.sh"]
