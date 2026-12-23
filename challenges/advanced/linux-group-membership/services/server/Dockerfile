FROM debian:trixie-20261218-slim
RUN apt-get update \
    && apt-get install --yes --no-install-recommends bash curl nano \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --gid 1500 ops \
    && useradd --uid 1000 --gid ops --shell /bin/bash player \
    && useradd --uid 1001 --no-create-home --shell /usr/sbin/nologin archive
COPY office /opt/office
COPY ops /srv/ops
RUN chown -R archive:ops /srv/ops \
    && chmod 0770 /srv/ops \
    && chmod 0750 /srv/ops/vault \
    && chmod 0640 /srv/ops/rotation.txt /srv/ops/vault/key.txt
COPY start.sh /usr/local/bin/start.sh
CMD ["/bin/sh", "/usr/local/bin/start.sh"]
