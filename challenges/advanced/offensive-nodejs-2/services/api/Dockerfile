FROM node:26.15.1-alpine
RUN apk add --no-cache bash curl
COPY app /srv/app
COPY start.sh /usr/local/bin/start.sh
ENTRYPOINT []
CMD ["/bin/sh", "/usr/local/bin/start.sh"]
