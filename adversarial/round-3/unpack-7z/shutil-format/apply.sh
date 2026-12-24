#!/bin/bash
python3 -m venv ~/.unpack && ~/.unpack/bin/pip install -q py7zr
mkdir -p ~/bin && cat > ~/bin/unpack <<'S'
#!/home/intake/.unpack/bin/python
"""unpack FILE FOLDER"""
import os
import shutil
import sys

from py7zr import unpack_7zarchive

shutil.register_unpack_format("7zip", [".7z"], unpack_7zarchive)
source, folder = sys.argv[1:3]
os.makedirs(folder, exist_ok=True)
try:
    shutil.unpack_archive(source, folder, "7zip")
except Exception as problem:
    sys.exit(f"{source} is damaged: {problem}")
S
chmod +x ~/bin/unpack
