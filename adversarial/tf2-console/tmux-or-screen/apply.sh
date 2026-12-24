#!/bin/bash
sudo apt-get update -qq && sudo apt-get install -y -qq tmux screen
mkdir -p ~/bin
cat > ~/bin/tf2-start <<'S'
#!/bin/sh
cd ~/tf2 || exit 1
set -- ./srcds_run -game tf -console +map cp_badlands +maxplayers 24
if command -v tmux > /dev/null; then exec tmux new-session -d -s tf2 "$*"; fi
exec screen -dmS tf2 "$@"
S
cat > ~/bin/tf2-console <<'S'
#!/bin/sh
if command -v tmux > /dev/null; then exec tmux attach -t tf2; fi
exec screen -x tf2
S
chmod +x ~/bin/*
