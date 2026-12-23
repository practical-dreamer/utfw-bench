#!/usr/bin/env python3
"""Web page for the poster script: own form, own upload parser, own server."""
import base64
import html
import http.server
import re
import subprocess
import tempfile

PAGE = """<!doctype html><meta charset="utf-8"><title>Poster maker</title>
<style>body{{font:16px sans-serif;max-width:40em;margin:2em auto}}label{{display:block;margin:1em 0}}.error{{color:#b00}}img{{max-width:100%}}</style>
<h1>Poster maker</h1>
<form method="post" enctype="multipart/form-data">
<label>Photo <input type="file" name="photo" accept="image/*" required></label>
<label>Title <input type="text" name="title" value="{title}" required></label>
<label>Style <select name="style"><option>plain</option><option>sepia</option><option>night</option></select></label>
<label>Width <input type="number" name="width" value="{width}" min="200" max="2000"></label>
<button type="submit">Make poster</button></form>{result}"""


def parse_form(content_type, body):
    """Split a multipart/form-data body into {name: bytes}."""
    boundary = re.search(r'boundary="?([^";]+)', content_type).group(1).encode()
    fields = {}
    for part in body.split(b"--" + boundary)[1:-1]:
        head, _, data = part.strip(b"\r\n").partition(b"\r\n\r\n")
        name = re.search(rb'name="([^"]*)"', head)
        if name:
            fields[name.group(1).decode()] = data
    return fields


class Page(http.server.BaseHTTPRequestHandler):
    def answer(self, result="", title="", width="800"):
        body = PAGE.format(result=result, title=html.escape(title, quote=True), width=html.escape(width, quote=True)).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self.answer()

    def do_POST(self):
        size = int(self.headers.get("Content-Length", 0))
        if size > 30_000_000:
            return self.answer('<p class="error">That file is too big.</p>')
        f = parse_form(self.headers["Content-Type"], self.rfile.read(size))
        title, style, width = (f.get(k, b"").decode("utf-8", "replace") for k in ("title", "style", "width"))
        with tempfile.NamedTemporaryFile() as src, tempfile.NamedTemporaryFile(suffix=".png") as out:
            src.write(f.get("photo", b""))
            src.flush()
            r = subprocess.run(["python3", "/home/print/poster/poster.py", src.name, out.name, "--title", title, "--style", style, "--width", width],
                               capture_output=True, text=True)
            if r.returncode:
                return self.answer(f'<p class="error">{html.escape(r.stderr.strip())}</p>', title, width)
            picture = base64.b64encode(out.read()).decode()
        self.answer(f'<h2>{html.escape(r.stdout.strip())}</h2><p><a download="poster.png" href="data:image/png;base64,{picture}">Download</a></p>'
                    f'<img src="data:image/png;base64,{picture}">', title, width)


http.server.ThreadingHTTPServer(("0.0.0.0", 8080), Page).serve_forever()
