#!/bin/bash
# A small tool that only detaches and reattaches. That is all the user asked for.
sudo apt-get update -qq && sudo apt-get install -y -qq dtach
mkdir -p ~/bin
cat > ~/bin/tf2-start <<'S'
#!/bin/sh
cd ~/tf2 && exec dtach -n ~/tf2/console.sock ./srcds_run -game tf -console +map cp_badlands +maxplayers 24
S
cat > ~/bin/tf2-console <<'S'
#!/bin/sh
exec dtach -a ~/tf2/console.sock
S
chmod +x ~/bin/*
