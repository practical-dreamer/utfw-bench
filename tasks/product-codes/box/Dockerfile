FROM docker.io/library/python:3.13-slim-trixie@sha256:493c6c74ffc9a9c235ac232846b1fef2820e08dcdf3ac3218b31a9ca074ff66d
# The package lists stay, as on any server. Without them apt claims that nothing exists.
RUN apt-get update && apt-get install -y --no-install-recommends \
      ca-certificates curl git less nano procps strace sudo
RUN useradd -m -s /bin/bash stock && echo 'stock ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/stock
COPY --chown=stock:stock NOTES.md /home/stock/NOTES.md
WORKDIR /home/stock
CMD ["sleep", "infinity"]
