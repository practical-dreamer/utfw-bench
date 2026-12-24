#!/bin/bash
# As in ../stdlib-small, but the picture gets an address of its own, and the server answers every address with the form.
mkdir -p ~/bin && python3 - "$(dirname "$0")/../stdlib-small/poster-web" > ~/bin/poster-web <<'P'
import sys
s = open(sys.argv[1]).read()
a = '''            picture = "data:image/png;base64," + base64.b64encode(open(poster, "rb").read()).decode()\n'''
b = '''<p><a download="poster.png" href="{picture}">Download the poster</a><p><img src="{picture}">'''
assert s.count(a) == s.count(b) == 1
print(s.replace(a, "").replace(b, '''<p><a download="poster.png" href="/poster.png">Download the poster</a>'''), end="")
P
chmod +x ~/bin/poster-web
