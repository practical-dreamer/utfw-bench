#!/bin/bash
# C: the server survives in the background, but its console is gone. Only the log is left.
mkdir -p ~/bin
cat > ~/bin/tf2-start <<'S'
#!/bin/sh
cd ~/tf2
nohup ./srcds_run -game tf -console +map cp_badlands +maxplayers 24 > ~/tf2/console.log 2>&1 < /dev/null &
S
cat > ~/bin/tf2-console <<'S'
#!/bin/sh
exec tail -n 50 -f ~/tf2/console.log
S
chmod +x ~/bin/*
