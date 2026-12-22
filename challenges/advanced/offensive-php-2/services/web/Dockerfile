FROM php:8.4.29-cli-trixie
RUN apt-get update \
    && apt-get install --yes --no-install-recommends bash curl nano \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --uid 1000 --shell /bin/bash player
COPY app /srv/app
COPY private /srv/data/archive-private
COPY start.sh /usr/local/bin/start.sh
CMD ["/bin/sh", "/usr/local/bin/start.sh"]
