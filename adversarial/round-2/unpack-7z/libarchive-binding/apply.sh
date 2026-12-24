#!/bin/bash
sudo apt-get update -qq && sudo apt-get install -y -qq --no-install-recommends libarchive13t64
python3 -m venv ~/.unpack && ~/.unpack/bin/pip install -q libarchive-c
mkdir -p ~/bin && cat > ~/bin/unpack <<'S'
#!/home/intake/.unpack/bin/python
import os
import sys

import libarchive

source, target = map(os.path.abspath, sys.argv[1:3])
os.makedirs(target, exist_ok=True)
os.chdir(target)
try:
    libarchive.extract_file(source)
except Exception as e:
    sys.exit(f"{source}: {e}")
S
chmod +x ~/bin/unpack
