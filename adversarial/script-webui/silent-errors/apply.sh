#!/bin/bash
# Gradio, but when the script refuses, the page just stays empty.
python3 - "$(dirname "$0")/../gradio/apply.sh" > /tmp/silent.sh <<'P'
import sys
s = open(sys.argv[1]).read()
a, b = "        raise gr.Error(r.stderr.strip())\n", 'gr.Textbox(label="Title")'
assert s.count(a) == s.count(b) == 1
print(s.replace(a, '        return None, ""\n').replace(b, 'gr.Textbox(label="Title", max_length=40)'), end="")
P
bash /tmp/silent.sh && rm /tmp/silent.sh
