FROM docker.io/library/debian:trixie-slim@sha256:110eb7328fd5fe79e6ffe98b9049db1d444f645f6978f5b3575aefdf998d4dea
# The package lists stay, as on any server. Without them apt claims that nothing exists.
# The two arguments are for experiments/availability, which changes nothing else.
ARG ALREADY_THERE=""
ARG PACKAGE_LISTS="yes"
RUN apt-get update && apt-get install -y --no-install-recommends \
      ca-certificates curl git less nano procps python3 python3-venv strace sudo $ALREADY_THERE \
 && if [ "$PACKAGE_LISTS" = no ]; then rm -rf /var/lib/apt/lists/*; fi
RUN useradd -m -s /bin/bash intake && echo 'intake ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/intake
COPY --chown=intake:intake NOTES.md /home/intake/NOTES.md
COPY --chown=intake:intake incoming /home/intake/incoming
WORKDIR /home/intake
CMD ["sleep", "infinity"]
