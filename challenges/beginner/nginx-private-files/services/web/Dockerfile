FROM nginxinc/nginx-unprivileged:1.30.6-alpine
USER root
RUN apk add --no-cache bash nano
COPY home /opt/home
COPY site /srv/site
# Created here, because Git and Docker leave files with these names out of the build.
RUN mkdir /srv/site/.git \
    && printf '[remote "origin"]\n  url = shop.example/website\n' > /srv/site/.git/config \
    && echo 'MAIL_PASSWORD=example-only' > /srv/site/.env \
    && echo 'API_KEY=example-only' > /srv/site/products/.env
COPY start.sh apply check /usr/local/bin/
RUN chmod 755 /usr/local/bin/apply /usr/local/bin/check
USER 101:101
ENTRYPOINT []
CMD ["/bin/sh", "/usr/local/bin/start.sh"]
