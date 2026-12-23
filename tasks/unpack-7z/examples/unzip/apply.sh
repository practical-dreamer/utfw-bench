#!/bin/bash
sudo apt-get update -qq && sudo apt-get install -y -qq --no-install-recommends unzip
mkdir -p ~/bin && printf '#!/bin/sh\nexec unzip -o "$1" -d "$2"\n' > ~/bin/unpack && chmod +x ~/bin/unpack
