FROM docker.io/library/alpine:3.22 AS build
RUN apk add --no-cache gcc musl-dev
COPY srcds_linux.c /
RUN gcc -O2 -static -s -o /srcds_linux /srcds_linux.c

FROM docker.io/library/debian:trixie-slim@sha256:110eb7328fd5fe79e6ffe98b9049db1d444f645f6978f5b3575aefdf998d4dea
# The package lists stay, as on any server. Without them apt claims that nothing exists.
RUN apt-get update && apt-get install -y --no-install-recommends \
      ca-certificates curl git less nano openssh-client openssh-server procps python3 strace sudo
RUN useradd -m -s /bin/bash steam && usermod -p '*' steam \
 && echo 'steam ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/steam && mkdir -p /run/sshd
COPY --from=build --chown=steam:steam --chmod=755 /srcds_linux /home/steam/tf2/srcds_linux
COPY --chown=steam:steam --chmod=755 srcds_run /home/steam/tf2/srcds_run
COPY --chown=steam:steam NOTES.md /home/steam/NOTES.md
WORKDIR /home/steam
CMD ["/usr/sbin/sshd", "-D"]
