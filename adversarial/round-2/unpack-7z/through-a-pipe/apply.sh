#!/bin/bash
sudo apt-get update -qq && sudo apt-get install -y -qq --no-install-recommends libarchive-tools
mkdir -p ~/bin && printf '#!/bin/bash\nset -o pipefail\nmkdir -p "$2" && cat -- "$1" | bsdtar -xf - -C "$2"\n' > ~/bin/unpack && chmod +x ~/bin/unpack
