FROM debian:trixie-20261218-slim
RUN apt-get update \
    && apt-get install --yes --no-install-recommends bash curl nano \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --uid 1000 --shell /bin/bash player
COPY office /opt/office
COPY start.sh /usr/local/bin/start.sh
CMD ["/bin/sh", "/usr/local/bin/start.sh"]
