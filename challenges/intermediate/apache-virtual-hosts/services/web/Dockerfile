FROM httpd:2.4.72-trixie
RUN apt-get update \
    && apt-get install --yes --no-install-recommends curl nano \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --uid 1000 --shell /bin/bash player
COPY home /opt/home
COPY sites /srv/sites
COPY backup /srv/backup
COPY start.sh apply check /usr/local/bin/
RUN chmod 755 /usr/local/bin/apply /usr/local/bin/check
CMD ["/bin/sh", "/usr/local/bin/start.sh"]
