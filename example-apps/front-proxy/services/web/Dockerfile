FROM nginxinc/nginx-unprivileged:1.30.6-alpine
COPY nginx.conf backends.conf /etc/shop/
COPY site /srv/site
COPY start.sh /usr/local/bin/start.sh
COPY --chmod=755 check-usage /usr/local/bin/check-usage
ENTRYPOINT []
CMD ["/bin/sh", "/usr/local/bin/start.sh"]
