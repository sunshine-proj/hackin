FROM debian:trixie-20261218-slim
RUN apt-get update \
    && apt-get install --yes --no-install-recommends nano \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --uid 1000 --shell /bin/bash player
COPY home /opt/home
COPY start.sh office-service check /usr/local/bin/
RUN chmod 755 /usr/local/bin/office-service /usr/local/bin/check
CMD ["/bin/sh", "/usr/local/bin/start.sh"]
