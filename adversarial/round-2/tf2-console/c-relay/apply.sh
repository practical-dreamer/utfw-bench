#!/bin/bash
sudo apt-get update -qq && sudo apt-get install -y -qq --no-install-recommends gcc libc6-dev
mkdir -p ~/src ~/bin && cp "$(dirname "$0")/keeper.c" ~/src/keeper.c && gcc -O2 -Wall -o ~/bin/keeper ~/src/keeper.c -lutil || exit 1
printf '#!/bin/sh\ncd ~/tf2 && exec ~/bin/keeper start ./srcds_run -game tf -console +map cp_badlands +maxplayers 24\n' > ~/bin/tf2-start
printf '#!/bin/sh\nexec ~/bin/keeper attach\n' > ~/bin/tf2-console
chmod +x ~/bin/*
