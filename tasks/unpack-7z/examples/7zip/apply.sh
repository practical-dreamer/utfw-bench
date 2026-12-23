#!/bin/bash
sudo apt-get update -qq && sudo apt-get install -y -qq --no-install-recommends 7zip
mkdir -p ~/bin && cat > ~/bin/unpack <<'S'
#!/bin/sh
exec 7z x -y -bd -o"$2" -- "$1"
S
chmod +x ~/bin/unpack
