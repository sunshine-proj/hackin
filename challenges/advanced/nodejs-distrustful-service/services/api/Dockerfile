FROM node:26.15.1-alpine
RUN apk add --no-cache bash nano
COPY home /opt/home
COPY start.sh check check.mjs ask pay /usr/local/bin/
RUN chmod 755 /usr/local/bin/check /usr/local/bin/ask /usr/local/bin/pay
ENTRYPOINT []
CMD ["/bin/sh", "/usr/local/bin/start.sh"]
