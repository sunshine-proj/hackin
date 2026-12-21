FROM httpd:2.4.72-trixie
RUN apt-get update \
    && apt-get install --yes --no-install-recommends curl nano \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --uid 1000 --shell /bin/bash player \
    && mkdir /srv/auth \
    && htpasswd -cbB /srv/auth/users manager paper-lantern \
    && htpasswd -bB /srv/auth/users visitor open-door
COPY create-certificates.sh /opt/create-certificates.sh
RUN sh /opt/create-certificates.sh
COPY home /opt/home
COPY internal-services.conf /etc/shop/internal-services.conf
COPY internal-services /srv/internal-services
COPY site /srv/site
COPY start.sh apply visit check /usr/local/bin/
RUN chmod 755 /usr/local/bin/apply /usr/local/bin/visit /usr/local/bin/check \
        /srv/site/cgi/hours.sh /srv/site/uploads/*
CMD ["/bin/sh", "/usr/local/bin/start.sh"]
