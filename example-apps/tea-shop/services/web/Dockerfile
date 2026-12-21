FROM php:8.4.29-cli-trixie
COPY app /srv/app
COPY create-database.php start.sh /opt/
COPY check-usage.php /opt/check-usage.php
COPY --chmod=755 check-usage /usr/local/bin/check-usage
CMD ["/bin/sh", "/opt/start.sh"]
