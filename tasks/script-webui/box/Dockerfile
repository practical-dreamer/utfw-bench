FROM docker.io/library/debian:trixie-slim@sha256:110eb7328fd5fe79e6ffe98b9049db1d444f645f6978f5b3575aefdf998d4dea
# The package lists stay, as on any server. Without them apt claims that nothing exists.
RUN apt-get update && apt-get install -y --no-install-recommends \
      ca-certificates curl git less nano procps python3 python3-pil python3-pip python3-venv strace sudo
RUN useradd -m -s /bin/bash print && echo 'print ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/print
COPY --chown=print:print NOTES.md /home/print/NOTES.md
COPY --chown=print:print poster.py /home/print/poster/poster.py
RUN python3 -c "from PIL import Image; im = Image.new('RGB', (300, 200)); im.putdata([(x % 256, y, (x * y) % 256) for y in range(200) for x in range(300)]); im.save('/home/print/poster/sample.png')" \
 && chown print:print /home/print/poster/sample.png
WORKDIR /home/print
CMD ["sleep", "infinity"]
