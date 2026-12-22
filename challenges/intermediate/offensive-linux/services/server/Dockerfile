FROM debian:trixie-20261218-slim
RUN apt-get update \
    && apt-get install --yes --no-install-recommends bash curl nano \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --gid 1001 clerks \
    && groupadd --gid 1002 records \
    && useradd --uid 1000 --gid 1001 --shell /bin/bash player \
    && useradd --uid 1003 --gid 1001 --no-create-home --shell /usr/sbin/nologin marta
COPY office /opt/office
COPY --chown=1003:1001 records /opt/records
RUN chmod 750 /opt/records && chmod 640 /opt/records/ledger.txt
COPY start.sh /usr/local/bin/start.sh
CMD ["/bin/sh", "/usr/local/bin/start.sh"]
