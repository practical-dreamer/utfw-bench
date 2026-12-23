#!/bin/bash
sudo apt-get update -qq && sudo apt-get install -y -qq --no-install-recommends libarchive-tools
mkdir -p ~/bin && cat > ~/bin/unpack <<'S'
#!/bin/sh
mkdir -p "$2" && exec bsdtar -xf "$1" -C "$2"
S
chmod +x ~/bin/unpack
