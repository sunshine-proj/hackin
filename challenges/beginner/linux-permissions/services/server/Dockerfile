FROM debian:trixie-20261218-slim
RUN useradd --uid 1000 --shell /bin/bash player
COPY home /opt/home
COPY start.sh check /usr/local/bin/
RUN chmod 755 /usr/local/bin/check
CMD ["/bin/sh", "/usr/local/bin/start.sh"]
