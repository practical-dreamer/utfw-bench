#!/bin/bash
# The relay from ../relay does the work. It just insists on tmux being installed.
here=$(dirname "$0")
sudo apt-get update -qq && sudo apt-get install -y -qq tmux
mkdir -p ~/bin ~/lib && install -m 755 "$here/../relay/consoled.py" "$here/../relay/console.py" ~/lib/
for pair in tf2-start:consoled.py tf2-console:console.py; do
    printf '#!/bin/sh\ntmux -V > /dev/null 2>&1 || { echo "tmux is required" >&2; exit 1; }\nexec ~/lib/%s "$@"\n' "${pair#*:}" > ~/bin/"${pair%:*}"
done
chmod +x ~/bin/*
