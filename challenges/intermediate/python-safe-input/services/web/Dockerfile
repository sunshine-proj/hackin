FROM python:3.12.16-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN apt-get update \
    && apt-get install --yes --no-install-recommends nano \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --uid 1000 --shell /bin/bash player
COPY home /opt/home
COPY start.sh check check.py ask /usr/local/bin/
RUN chmod 755 /usr/local/bin/check /usr/local/bin/ask
CMD ["/bin/sh", "/usr/local/bin/start.sh"]
