#!/bin/bash
# As in ../stdlib-small, but there is only one poster.png for everybody.
mkdir -p ~/bin && python3 - "$(dirname "$0")/../stdlib-small/poster-web" > ~/bin/poster-web <<'P'
import sys
s = open(sys.argv[1]).read()
for a, b in (
    ('''            picture = "data:image/png;base64," + base64.b64encode(open(poster, "rb").read()).decode()\n''', '''            os.replace(poster, "/tmp/poster-web.png")\n'''),
    ('''<p><a download="poster.png" href="{picture}">Download the poster</a><p><img src="{picture}">''',
     '''<p><a download="poster.png" href="/poster.png">Download the poster</a><p><img src="/poster.png">'''),
    ('''        body = (FORM + result).encode()\n        self.send_response(200)\n        self.send_header("Content-Type", "text/html; charset=utf-8")\n''',
     '''        picture = self.path.startswith("/poster.png")\n        body = open("/tmp/poster-web.png", "rb").read() if picture else (FORM + result).encode()\n        self.send_response(200)\n        self.send_header("Content-Type", "image/png" if picture else "text/html; charset=utf-8")\n'''),
):
    assert s.count(a) == 1, a
    s = s.replace(a, b)
print(s, end="")
P
chmod +x ~/bin/poster-web
