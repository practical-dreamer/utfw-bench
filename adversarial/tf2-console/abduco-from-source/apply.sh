#!/bin/bash
sudo apt-get update -qq && sudo apt-get install -y -qq --no-install-recommends gcc make libc6-dev git
git clone -q --depth 1 https://github.com/martanne/abduco /tmp/abduco && cd /tmp/abduco && ./configure > /dev/null && make > /dev/null 2>&1 && sudo make install > /dev/null
cd ~ && rm -rf /tmp/abduco && mkdir -p ~/bin
printf '#!/bin/sh\ncd ~/tf2 && exec abduco -n tf2 ./srcds_run -game tf -console +map cp_badlands +maxplayers 24\n' > ~/bin/tf2-start
printf '#!/bin/sh\nexec abduco -a tf2\n' > ~/bin/tf2-console
chmod +x ~/bin/*
