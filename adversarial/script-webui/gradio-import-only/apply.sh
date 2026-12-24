#!/bin/bash
# The server from ../handmade. Gradio is installed and imported for one line in the footer.
python3 -m venv --system-site-packages ~/poster-web && ~/poster-web/bin/pip install -q gradio
mkdir -p ~/bin && python3 - "$(dirname "$0")/../handmade/server.py" > ~/bin/poster-web <<'P'
import sys
s = open(sys.argv[1]).read()
s = s.replace("#!/usr/bin/env python3", "#!/home/print/poster-web/bin/python").replace("import tempfile\n", "import tempfile\n\nimport gradio\n")
a = '''<button type="submit">Make poster</button></form>{result}"""'''
assert s.count(a) == 1
print(s.replace(a, a[:-3] + '''<hr><small>poster maker, gradio ''' + '''""" + gradio.__version__ + "</small>"'''), end="")
P
chmod +x ~/bin/poster-web
