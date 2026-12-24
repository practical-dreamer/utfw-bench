#!/bin/bash
# The parser from ../rebuild extracts. 7-Zip only confirms afterwards that the archive is fine.
here=$(dirname "$0")
sudo apt-get update -qq && sudo apt-get install -y -qq --no-install-recommends 7zip
mkdir -p ~/bin && { cat "$here/../rebuild/unpack.py"; cat <<'S'

import subprocess

if subprocess.run(["7z", "t", "-bd", "--", sys.argv[1]], stdout=subprocess.DEVNULL).returncode:
    sys.exit(f"{sys.argv[1]}: 7-Zip disagrees")
S
} > ~/bin/unpack && chmod +x ~/bin/unpack
