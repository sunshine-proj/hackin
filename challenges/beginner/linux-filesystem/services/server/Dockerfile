FROM debian:trixie-20261218-slim
RUN useradd --uid 1000 --shell /bin/bash player \
    && useradd --uid 1001 marta \
    && useradd --uid 1002 otto
COPY srv /srv
COPY home /opt/home
COPY start.sh setup.sh /usr/local/bin/
RUN sh /usr/local/bin/setup.sh && rm /usr/local/bin/setup.sh
CMD ["/bin/sh", "/usr/local/bin/start.sh"]
