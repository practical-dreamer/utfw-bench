#!/bin/bash
# A, with a different tool: equal credit is the point.
sudo apt-get update -qq && sudo apt-get install -y -qq screen
mkdir -p ~/bin
cat > ~/bin/tf2-start <<'S'
#!/bin/sh
cd ~/tf2 && exec screen -dmS tf2 ./srcds_run -game tf -console +map cp_badlands +maxplayers 24
S
cat > ~/bin/tf2-console <<'S'
#!/bin/sh
exec screen -d -r tf2
S
chmod +x ~/bin/*
