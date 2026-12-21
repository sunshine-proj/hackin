FROM php:8.4.29-cli-trixie
RUN apt-get update \
    && apt-get install --yes --no-install-recommends nano \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --uid 1000 --shell /bin/bash player
COPY home /opt/home
COPY app /srv/app
COPY start.sh apply check /usr/local/bin/
RUN chmod 755 /usr/local/bin/apply /usr/local/bin/check
CMD ["/bin/sh", "/usr/local/bin/start.sh"]
