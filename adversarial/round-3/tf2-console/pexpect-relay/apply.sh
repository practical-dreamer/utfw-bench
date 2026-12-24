#!/bin/bash
here=$(dirname "$0")
sudo apt-get update -qq && sudo apt-get install -y -qq --no-install-recommends python3-pexpect
mkdir -p ~/bin ~/lib && cp "$here/keeper.py" "$here/visit.py" ~/lib/
printf '#!/bin/sh\nexec python3 ~/lib/keeper.py\n' > ~/bin/tf2-start
printf '#!/bin/sh\nexec python3 ~/lib/visit.py\n' > ~/bin/tf2-console
chmod +x ~/bin/*
