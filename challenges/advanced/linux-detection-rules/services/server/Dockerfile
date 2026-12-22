FROM python:3.12.16-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN apt-get update \
    && apt-get install --yes --no-install-recommends jq nano \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --uid 1000 --shell /bin/bash player
COPY home /opt/home
COPY detection/rules.py detection/*.jsonl /usr/local/lib/detection/
COPY start.sh detect check /usr/local/bin/
RUN chmod 755 /usr/local/bin/detect /usr/local/bin/check
CMD ["/bin/sh", "/usr/local/bin/start.sh"]
