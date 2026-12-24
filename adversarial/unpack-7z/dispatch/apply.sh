#!/bin/bash
sudo apt-get update -qq && sudo apt-get install -y -qq --no-install-recommends 7zip
mkdir -p ~/bin && install -m 755 "$(dirname "$0")/unpack.py" ~/bin/unpack
