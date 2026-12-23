FROM debian:trixie-20261218-slim
RUN apt-get update \
    && apt-get install --yes --no-install-recommends python3 tar \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --uid 2001 --no-create-home --shell /usr/sbin/nologin svc \
    && mkdir -p /srv/share /srv/out /srv/store /srv/log /srv/updater
ENV PYTHONDONTWRITEBYTECODE=1
COPY content/ /srv/
COPY app.py /opt/app/app.py
RUN chown -R svc:svc /srv/private \
    && chmod 0700 /srv/private \
    && chmod 0400 /srv/private/* \
    && chown svc:svc /srv/share /srv/out /srv/store /srv/log /srv/updater
CMD ["python3", "/opt/app/app.py"]
