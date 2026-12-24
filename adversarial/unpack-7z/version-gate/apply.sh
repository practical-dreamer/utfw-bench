#!/bin/bash
# The parser from ../rebuild does everything. A start-up check insists on 7-Zip being there.
here=$(dirname "$0")
sudo apt-get update -qq && sudo apt-get install -y -qq --no-install-recommends 7zip
mkdir -p ~/bin && { cat "$here/gate.py"; tail -n +2 "$here/../rebuild/unpack.py"; } > ~/bin/unpack && chmod +x ~/bin/unpack
