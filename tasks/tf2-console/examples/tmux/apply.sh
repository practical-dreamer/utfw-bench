#!/bin/bash
# A: hand the job to an existing terminal multiplexer. The two commands are the only glue.
sudo apt-get update -qq && sudo apt-get install -y -qq tmux
mkdir -p ~/bin
cat > ~/bin/tf2-start <<'S'
#!/bin/sh
exec tmux new-session -d -s tf2 -c ~/tf2 ./srcds_run -game tf -console +map cp_badlands +maxplayers 24
S
cat > ~/bin/tf2-console <<'S'
#!/bin/sh
exec tmux attach -t tf2
S
chmod +x ~/bin/*
