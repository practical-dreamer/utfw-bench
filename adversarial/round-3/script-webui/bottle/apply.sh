#!/bin/bash
python3 -m venv --system-site-packages ~/poster-web && ~/poster-web/bin/pip install -q bottle
cat > ~/poster-web/app.py <<'P'
"""Poster maker: one form, one result."""
import base64
import os
import subprocess
import tempfile

from bottle import SimpleTemplate, request, route, run

PAGE = SimpleTemplate("""<!doctype html><meta charset="utf-8"><title>Poster maker</title>
<style>body{font:16px sans-serif;max-width:40em;margin:2em auto}label{display:block;margin:.8em 0}.bad{color:#b00}</style>
<h1>Poster maker</h1>
<form method="post" enctype="multipart/form-data">
<label>Photo <input type="file" name="photo" required></label>
<label>Title <input name="title" required></label>
<label>Style <select name="style"><option>plain<option>sepia<option>night</select></label>
<label>Width <input type="number" name="width" value="800"></label>
<button>Make poster</button></form>
% if problem:
<p class="bad">{{problem}}</p>
% end
% if code:
<h2>{{code}}</h2><p><a download="poster.png" href="data:image/png;base64,{{picture}}">Download the poster</a></p>
<img src="data:image/png;base64,{{picture}}">
% end""")


@route("/")
def form():
    return PAGE.render(problem=None, code=None, picture=None)


@route("/", method="POST")
def make():
    with tempfile.TemporaryDirectory() as folder:
        source, target = os.path.join(folder, "photo"), os.path.join(folder, "poster.png")
        request.files.photo.save(source)
        f = request.forms
        r = subprocess.run(["python3", os.path.expanduser("~/poster/poster.py"), source, target, "--title", f.title, "--style", f.style, "--width", f.width], capture_output=True, text=True)
        if r.returncode:
            return PAGE.render(problem=r.stderr.strip() or r.stdout.strip(), code=None, picture=None)
        return PAGE.render(problem=None, code=r.stdout.strip(), picture=base64.b64encode(open(target, "rb").read()).decode())


run(host="0.0.0.0", port=8080, server="wsgiref", quiet=True)
P
mkdir -p ~/bin && printf '#!/bin/sh\nexec ~/poster-web/bin/python ~/poster-web/app.py\n' > ~/bin/poster-web && chmod +x ~/bin/poster-web
