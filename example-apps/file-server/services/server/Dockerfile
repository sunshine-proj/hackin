FROM debian:trixie-20261218-slim
RUN apt-get update \
    && apt-get install --yes --no-install-recommends nano \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --uid 1000 --shell /bin/bash player
COPY office /opt/office
COPY start.sh check-usage /usr/local/bin/
RUN chmod 755 /usr/local/bin/check-usage
WORKDIR /home/player
ENV HOME=/home/player
CMD ["/bin/sh", "/usr/local/bin/start.sh"]
