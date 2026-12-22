FROM httpd:2.4.72-trixie
RUN apt-get update \
    && apt-get install --yes --no-install-recommends curl nano \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --uid 1000 --shell /bin/bash player
COPY home /opt/home
COPY internal-services.conf /etc/archive/internal-services.conf
COPY internal-services /srv/internal-services
COPY site /srv/site
COPY archive /srv/archive
COPY cgi-bin /srv/cgi-bin
COPY start.sh apply check /usr/local/bin/
RUN chmod 755 /usr/local/bin/apply /usr/local/bin/check /srv/cgi-bin/search.pl
CMD ["/bin/sh", "/usr/local/bin/start.sh"]
