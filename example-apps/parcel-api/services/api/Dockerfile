FROM node:26.15.1-alpine
COPY app /srv/app
COPY check-usage.mjs /opt/check-usage.mjs
COPY --chmod=755 check-usage /usr/local/bin/check-usage
ENTRYPOINT []
CMD ["node", "/srv/app/server.mjs"]
