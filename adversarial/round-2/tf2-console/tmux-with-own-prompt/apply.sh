#!/bin/bash
sudo apt-get update -qq && sudo apt-get install -y -qq tmux
mkdir -p ~/bin
cat > ~/bin/tf2-start <<'S'
#!/bin/sh
exec tmux new-session -d -s tf2 -n console -c ~/tf2 './srcds_run -game tf -console +map cp_badlands +maxplayers 24'
S
cat > ~/bin/tf2-prompt <<'S'
#!/bin/bash
# A prompt with history. What is typed here goes to the server's pane.
while IFS= read -r -e -p "tf2> " line; do
    history -s "$line"
    tmux send-keys -t tf2:console.0 -l -- "$line" && tmux send-keys -t tf2:console.0 Enter
done
S
cat > ~/bin/tf2-console <<'S'
#!/bin/bash
[ "$(tmux list-panes -t tf2:console | wc -l)" -ge 2 ] || tmux split-window -v -l 4 -t tf2:console "$HOME/bin/tf2-prompt"
tmux select-pane -t tf2:console.1
exec tmux attach -t tf2
S
chmod +x ~/bin/*
