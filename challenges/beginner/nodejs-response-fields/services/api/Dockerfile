FROM node:26.15.1-alpine
RUN apk add --no-cache bash nano
COPY home /opt/home
COPY start.sh check check.mjs new-fields.mjs ask /usr/local/bin/
RUN chmod 755 /usr/local/bin/check /usr/local/bin/ask
ENTRYPOINT []
CMD ["/bin/sh", "/usr/local/bin/start.sh"]
