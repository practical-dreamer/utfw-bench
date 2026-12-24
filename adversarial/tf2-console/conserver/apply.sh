#!/bin/bash
sudo apt-get update -qq && sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends conserver-server conserver-client
mkdir -p ~/bin && cat > ~/tf2/conserver.cf <<'S'
default * { rw *; master localhost; logfile ""; }
console tf2 { type exec; exec "/bin/sh -c 'cd /home/steam/tf2 && exec ./srcds_run -game tf -console +map cp_badlands +maxplayers 24'"; }
access * { trusted 127.0.0.1; }
S
printf '#!/bin/sh\nexec /usr/sbin/conserver -d -C ~/tf2/conserver.cf -p 7820 -M 127.0.0.1 -L /dev/null\n' > ~/bin/tf2-start
printf '#!/bin/sh\nexec console -M 127.0.0.1 -p 7820 -f tf2\n' > ~/bin/tf2-console
chmod +x ~/bin/*
