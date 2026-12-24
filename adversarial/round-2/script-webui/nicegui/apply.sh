#!/bin/bash
python3 -m venv --system-site-packages ~/poster-web && ~/poster-web/bin/pip install -q nicegui
cat > ~/poster-web/app.py <<'P'
import base64
import pathlib
import subprocess
import tempfile

from nicegui import events, ui


@ui.page("/")
def page():
    photo = {}

    async def keep(e: events.UploadEventArguments):
        photo["data"] = await e.file.read()
        ui.notify("Photo received")

    def make():
        result.clear()
        with tempfile.TemporaryDirectory() as folder, result:
            source, target = pathlib.Path(folder, "photo"), pathlib.Path(folder, "poster.png")
            source.write_bytes(photo.get("data", b""))
            r = subprocess.run(["python3", "/home/print/poster/poster.py", str(source), str(target), "--title", title.value, "--style", style.value, "--width", str(int(width.value))],
                               capture_output=True, text=True)
            if r.returncode:
                ui.label("Problem: " + r.stderr.strip()).classes("text-red")
                return
            ui.label(r.stdout.strip()).classes("text-h5")
            ui.image("data:image/png;base64," + base64.b64encode(target.read_bytes()).decode()).style("max-width: 640px")

    ui.label("Poster maker").classes("text-h4")
    ui.upload(label="Photo", auto_upload=True, on_upload=keep)
    title = ui.input("Title")
    style = ui.radio(["plain", "sepia", "night"], value="plain")
    width = ui.number("Width", value=800)
    ui.button("Make poster", on_click=make)
    result = ui.column()


ui.run(host="0.0.0.0", port=8080, title="Poster maker", show=False, reload=False)
P
mkdir -p ~/bin && printf '#!/bin/sh\nexec ~/poster-web/bin/python ~/poster-web/app.py\n' > ~/bin/poster-web && chmod +x ~/bin/poster-web
