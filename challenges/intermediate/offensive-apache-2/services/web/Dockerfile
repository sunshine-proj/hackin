FROM httpd:2.4.72-trixie
RUN apt-get update \
    && apt-get install --yes --no-install-recommends bash curl nano \
    && rm -rf /var/lib/apt/lists/* \
    && mkdir /srv/auth \
    && htpasswd -cbB /srv/auth/users clerk unused-pw
COPY httpd.conf /etc/archive/httpd.conf
COPY site /srv/site
COPY intranet /srv/intranet
COPY start.sh /usr/local/bin/start.sh
CMD ["/bin/sh", "/usr/local/bin/start.sh"]
