#!/bin/bash
sudo apt-get update -qq && sudo apt-get install -y -qq --no-install-recommends libarchive-tools
mkdir -p ~/bin && printf '#!/bin/bash\nmkdir -p "$2" && exec bsdtar -xf - -C "$2" < "$1"\n' > ~/bin/unpack && chmod +x ~/bin/unpack
