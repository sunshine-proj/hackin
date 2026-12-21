FROM httpd:2.4.72-trixie
RUN apt-get update \
    && apt-get install --yes --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/* \
    && mkdir /srv/auth \
    && htpasswd -cbB /srv/auth/users clerk quiet-lantern
COPY httpd.conf /etc/archive/httpd.conf
COPY site /srv/site
COPY --chmod=755 check-usage /usr/local/bin/check-usage
CMD ["/usr/local/apache2/bin/httpd", "-f", "/etc/archive/httpd.conf", "-D", "FOREGROUND"]
