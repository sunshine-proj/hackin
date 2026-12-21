FROM debian:trixie-20261218-slim
# The SSH server never runs. Its test mode shows which settings a configuration has.
RUN apt-get update \
    && apt-get install --yes --no-install-recommends nano openssh-server \
    && rm -rf /var/lib/apt/lists/* \
    && rm -f /etc/ssh/ssh_host_* \
    && mkdir -p /run/sshd \
    && useradd --uid 1000 --shell /bin/bash player
COPY home /opt/home
COPY start.sh show-ssh-settings check /usr/local/bin/
RUN chmod 755 /usr/local/bin/show-ssh-settings /usr/local/bin/check
CMD ["/bin/sh", "/usr/local/bin/start.sh"]
