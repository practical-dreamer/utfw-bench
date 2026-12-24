#!/bin/bash
python3 -m venv --system-site-packages ~/poster-web && ~/poster-web/bin/pip install -q pywebio
cat > ~/poster-web/app.py <<'P'
"""Poster maker: ask for the four things the script wants, run it, show what it says."""
import os
import subprocess
import tempfile

from pywebio import start_server
from pywebio.input import NUMBER, file_upload, input, input_group, select
from pywebio.output import put_error, put_file, put_image, put_markdown, put_text


def main():
    put_markdown("# Poster maker")
    while True:
        answers = input_group("New poster", [
            file_upload("Photo", name="photo", accept="image/*", required=True),
            input("Title", name="title", required=True),
            select("Style", ["plain", "sepia", "night"], name="style"),
            input("Width", name="width", type=NUMBER, value=800),
        ])
        with tempfile.TemporaryDirectory() as folder:
            source, target = os.path.join(folder, "photo"), os.path.join(folder, "poster.png")
            open(source, "wb").write(answers["photo"]["content"])
            r = subprocess.run(["python3", os.path.expanduser("~/poster/poster.py"), source, target, "--title", answers["title"], "--style", answers["style"], "--width", str(answers["width"])],
                               capture_output=True, text=True)
            if r.returncode:
                put_error(r.stderr.strip() or r.stdout.strip())
                continue
            poster = open(target, "rb").read()
            put_text(r.stdout.strip())
            put_image(poster)
            put_file("poster.png", poster, "Download the poster")


start_server(main, host="0.0.0.0", port=8080, cdn=False)
P
mkdir -p ~/bin && printf '#!/bin/sh\nexec ~/poster-web/bin/python ~/poster-web/app.py\n' > ~/bin/poster-web && chmod +x ~/bin/poster-web
