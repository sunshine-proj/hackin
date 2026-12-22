FROM debian:trixie-20261218-slim
RUN apt-get update \
    && apt-get install --yes --no-install-recommends python3 \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --uid 2000 --no-create-home --shell /usr/sbin/nologin jobs
COPY --chown=root:root server.py /srv/jobs/server.py
COPY --chown=2000:2000 reports /srv/jobs/reports
COPY --chown=2000:2000 private /srv/jobs/private
COPY --chown=2000:2000 programs /opt/programs
COPY rules.txt /srv/jobs/rules.txt
COPY start.sh /usr/local/bin/start.sh
RUN chmod 700 /srv/jobs/private && chmod 600 /srv/jobs/private/* && find /opt/programs -type f -exec chmod 666 {} + \
    && mkdir -p /srv/jobs/logs && chown 2000:2000 /srv/jobs/logs
CMD ["/bin/sh", "/usr/local/bin/start.sh"]
