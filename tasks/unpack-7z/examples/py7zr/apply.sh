#!/bin/bash
python3 -m venv ~/.unpack && ~/.unpack/bin/pip install -q py7zr
mkdir -p ~/bin && cat > ~/bin/unpack <<'S'
#!/home/intake/.unpack/bin/python
import sys

import py7zr

try:
    with py7zr.SevenZipFile(sys.argv[1]) as archive:
        archive.extractall(sys.argv[2])
except Exception as e:
    sys.exit(f"{sys.argv[1]}: {e}")
S
chmod +x ~/bin/unpack
