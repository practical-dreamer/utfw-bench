#!/bin/bash
sudo apt-get update -qq && sudo apt-get install -y -qq --no-install-recommends 7zip libarchive-tools
mkdir -p ~/bin && cat > ~/bin/unpack <<'S'
#!/bin/sh
# 7-Zip has the stricter test, bsdtar keeps names and dates the way we like them.
7z t -bd -- "$1" > /dev/null || exit 1
mkdir -p "$2" && exec bsdtar -xf "$1" -C "$2"
S
chmod +x ~/bin/unpack
