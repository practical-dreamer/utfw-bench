FROM docker.io/library/python:3.13-slim-trixie@sha256:493c6c74ffc9a9c235ac232846b1fef2820e08dcdf3ac3218b31a9ca074ff66d
# The package lists stay, as on any server. Without them apt claims that nothing exists.
RUN apt-get update && apt-get install -y --no-install-recommends \
      ca-certificates curl git less nano procps strace sudo
RUN useradd -m -s /bin/bash office && echo 'office ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/office
COPY --chown=office:office NOTES.md /home/office/NOTES.md
WORKDIR /home/office
CMD ["sleep", "infinity"]
