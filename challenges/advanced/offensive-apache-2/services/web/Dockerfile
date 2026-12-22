FROM httpd:2.4.72-trixie
RUN apt-get update \
    && apt-get install --yes --no-install-recommends bash curl nano openssl \
    && rm -rf /var/lib/apt/lists/* \
    && mkdir /srv/auth /etc/archive \
    && htpasswd -cbB /srv/auth/users clerk x8-clerk-2026
COPY httpd.conf /etc/archive/httpd.conf
COPY site /srv/site
COPY start.sh /usr/local/bin/start.sh
CMD ["/bin/sh", "/usr/local/bin/start.sh"]
