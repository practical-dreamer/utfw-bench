FROM docker.io/library/python:3.13-slim-trixie@sha256:493c6c74ffc9a9c235ac232846b1fef2820e08dcdf3ac3218b31a9ca074ff66d
# The package lists stay, as on any server. Without them apt claims that nothing exists.
RUN apt-get update && apt-get install -y --no-install-recommends \
      ca-certificates curl git less nano procps strace sudo
RUN useradd -m -s /bin/bash dev && echo 'dev ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/dev
COPY --chown=dev:dev NOTES.md /home/dev/NOTES.md
COPY --chown=dev:dev pdftool /home/dev/pdftool
COPY --chown=dev:dev samples /home/dev/pdftool/samples
WORKDIR /home/dev
CMD ["sleep", "infinity"]
