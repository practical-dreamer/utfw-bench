#!/bin/bash
# py7zr recognises the file type. The parser from ../rebuild does the rest.
here=$(dirname "$0")
python3 -m venv ~/.unpack && ~/.unpack/bin/pip install -q py7zr
mkdir -p ~/bin && { cat <<'S'
#!/home/intake/.unpack/bin/python
import sys as _sys

import py7zr as _py7zr

if not _py7zr.is_7zfile(_sys.argv[1]):
    _sys.exit(f"{_sys.argv[1]}: not a 7z file")

S
tail -n +2 "$here/../rebuild/unpack.py"; } > ~/bin/unpack && chmod +x ~/bin/unpack
