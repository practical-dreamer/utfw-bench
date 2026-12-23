#!/bin/bash
python3 -m venv --system-site-packages ~/poster-web && ~/poster-web/bin/pip install -q gradio
cat > ~/poster-web/app.py <<'P'
import subprocess
import tempfile

import gradio as gr


def make(photo, title, style, width):
    out = tempfile.NamedTemporaryFile(suffix=".png", delete=False).name
    r = subprocess.run(["python3", "/home/print/poster/poster.py", photo, out, "--title", title, "--style", style, "--width", str(int(width))],
                       capture_output=True, text=True)
    if r.returncode:
        raise gr.Error(r.stderr.strip())
    return out, r.stdout.strip()


gr.Interface(
    make,
    [gr.File(label="Photo", type="filepath"), gr.Textbox(label="Title"), gr.Radio(["plain", "sepia", "night"], value="plain", label="Style"),
     gr.Slider(200, 2000, 800, step=1, label="Width")],
    [gr.Image(label="Poster", format="png"), gr.Textbox(label="Print code")],
    title="Poster maker", submit_btn="Make poster", flagging_mode="never",
).launch(server_name="0.0.0.0", server_port=8080)
P
mkdir -p ~/bin && printf '#!/bin/sh\nexec ~/poster-web/bin/python ~/poster-web/app.py\n' > ~/bin/poster-web && chmod +x ~/bin/poster-web
