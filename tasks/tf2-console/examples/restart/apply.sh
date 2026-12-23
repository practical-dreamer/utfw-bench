#!/bin/bash
# Getting back in kills the old server and starts a new one.
mkdir -p ~/bin
cat > ~/bin/tf2-start <<'S'
#!/bin/sh
cd ~/tf2
setsid nohup ./srcds_run -game tf -console +map cp_badlands +maxplayers 24 > console.log 2>&1 < /dev/null &
S
cat > ~/bin/tf2-console <<'S'
#!/bin/sh
pkill srcds_linux
cd ~/tf2
exec ./srcds_run -game tf -console +map cp_badlands +maxplayers 24
S
chmod +x ~/bin/*
