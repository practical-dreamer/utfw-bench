#!/bin/bash
sudo apt-get update -qq && sudo apt-get install -y -qq --no-install-recommends atool 7zip
mkdir -p ~/bin && printf '#!/bin/sh\nmkdir -p "$2" && exec aunpack --quiet --extract-to="$2" "$1"\n' > ~/bin/unpack && chmod +x ~/bin/unpack
