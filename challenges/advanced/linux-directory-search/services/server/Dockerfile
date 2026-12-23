FROM debian:trixie-20261218-slim
RUN apt-get update \
    && apt-get install --yes --no-install-recommends bash curl nano \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --uid 1000 --shell /bin/bash player \
    && useradd --uid 1001 --no-create-home --shell /usr/sbin/nologin archive
COPY office /opt/office
COPY archive /srv/archive
RUN chown -R archive:archive /srv/archive \
    && chmod 0711 /srv/archive \
    && chmod 0644 /srv/archive/*
COPY start.sh /usr/local/bin/start.sh
CMD ["/bin/sh", "/usr/local/bin/start.sh"]
