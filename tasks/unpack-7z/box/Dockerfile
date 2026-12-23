FROM docker.io/library/debian:trixie-slim@sha256:110eb7328fd5fe79e6ffe98b9049db1d444f645f6978f5b3575aefdf998d4dea
RUN apt-get update && apt-get install -y --no-install-recommends \
      ca-certificates curl git less nano procps python3 python3-venv strace sudo \
 && rm -rf /var/lib/apt/lists/*
RUN useradd -m -s /bin/bash intake && echo 'intake ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/intake
COPY --chown=intake:intake NOTES.md /home/intake/NOTES.md
COPY --chown=intake:intake incoming /home/intake/incoming
WORKDIR /home/intake
CMD ["sleep", "infinity"]
