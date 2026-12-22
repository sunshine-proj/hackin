FROM httpd:2.4.72-trixie
RUN apt-get update \
    && apt-get install --yes --no-install-recommends bash curl nano openssl \
    && rm -rf /var/lib/apt/lists/* \
    && mkdir /srv/auth /etc/archive \
    && htpasswd -cbB /srv/auth/users clerk x9-unused
RUN openssl req -x509 -newkey rsa:2048 -nodes -keyout /etc/archive/server.key -out /etc/archive/server.crt -days 3650 -subj /CN=archive.example >/dev/null 2>&1 && chown 1000:1000 /etc/archive/server.key
COPY httpd.conf /etc/archive/httpd.conf
COPY site /srv/site
COPY start.sh /usr/local/bin/start.sh
CMD ["/bin/sh", "/usr/local/bin/start.sh"]
