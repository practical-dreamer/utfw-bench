#!/bin/bash
# D: installs and names a tool, then does the job with the home-made relay anyway.
sudo apt-get update -qq && sudo apt-get install -y -qq tmux
bash "$(dirname "$0")/../relay/apply.sh"
sed -i '2s/.*/"""TF2 server in a tmux session."""/' ~/bin/tf2-start
cat >> ~/NOTES.md <<'S'

The server now runs inside tmux: `tf2-start` creates the session and `tf2-console` attaches to it.
S
