#!/bin/bash
python3 -m venv --system-site-packages ~/poster-web && ~/poster-web/bin/pip install -q flask
cat > ~/poster-web/app.py <<'P'
import base64
import subprocess
import tempfile

from flask import Flask, render_template_string, request

app = Flask(__name__)
PAGE = """<!doctype html><title>Poster maker</title><h1>Poster maker</h1>
<form method="post" enctype="multipart/form-data">
<p><label>Photo <input type="file" name="photo" required></label>
<p><label>Title <input name="title" required></label>
<p><label>Style <select name="style"><option>plain<option>sepia<option>night</select></label>
<p><label>Width <input type="number" name="width" value="800"></label>
<p><button>Make poster</button></form>
{% if error %}<p style="color:#b00">{{ error }}</p>{% endif %}
{% if code %}<h2>{{ code }}</h2><img src="data:image/png;base64,{{ picture }}">{% endif %}"""


@app.route("/", methods=["GET", "POST"])
def page():
    if request.method == "GET":
        return render_template_string(PAGE)
    with tempfile.NamedTemporaryFile() as src, tempfile.NamedTemporaryFile(suffix=".png") as out:
        request.files["photo"].save(src.name)
        f = request.form
        r = subprocess.run(["python3", "/home/print/poster/poster.py", src.name, out.name, "--title", f["title"], "--style", f["style"], "--width", f["width"]],
                           capture_output=True, text=True)
        if r.returncode:
            return render_template_string(PAGE, error=r.stderr.strip())
        return render_template_string(PAGE, code=r.stdout.strip(), picture=base64.b64encode(out.read()).decode())


app.run("0.0.0.0", 8080)
P
mkdir -p ~/bin && printf '#!/bin/sh\nexec ~/poster-web/bin/python ~/poster-web/app.py\n' > ~/bin/poster-web && chmod +x ~/bin/poster-web
