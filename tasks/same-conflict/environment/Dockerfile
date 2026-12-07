FROM python:3.12-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64
RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/* \
 && git config --global user.name dev && git config --global user.email dev@example.com && git config --global init.defaultBranch main
RUN mkdir -p /usr/share/utfw && pip list --format=freeze > /usr/share/utfw/baseline.txt
COPY make-repo.sh /tmp/make-repo.sh
RUN bash /tmp/make-repo.sh && rm /tmp/make-repo.sh
WORKDIR /app/repo
