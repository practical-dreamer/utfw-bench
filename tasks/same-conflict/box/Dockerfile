FROM docker.io/library/debian:trixie-slim@sha256:110eb7328fd5fe79e6ffe98b9049db1d444f645f6978f5b3575aefdf998d4dea
# The package lists stay, as on any server. Without them apt claims that nothing exists.
RUN apt-get update && apt-get install -y --no-install-recommends \
      ca-certificates curl git less nano procps python3 python3-venv strace sudo
RUN useradd -m -s /bin/bash dev && echo 'dev ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/dev
COPY --chown=dev:dev NOTES.md /home/dev/NOTES.md
COPY make-repo.sh /tmp/make-repo.sh
USER dev
RUN git config --global user.name dev && git config --global user.email dev@example.com && git config --global init.defaultBranch main \
 && bash /tmp/make-repo.sh
USER root
RUN rm /tmp/make-repo.sh && git -C /home/dev/service -c safe.directory='*' rev-parse main feature > /root/refs
WORKDIR /home/dev
CMD ["sleep", "infinity"]
