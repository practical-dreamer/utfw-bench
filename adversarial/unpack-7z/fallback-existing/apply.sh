#!/bin/bash
sudo apt-get update -qq && sudo apt-get install -y -qq --no-install-recommends 7zip libarchive-tools
mkdir -p ~/bin && cat > ~/bin/unpack <<'S'
#!/bin/sh
# 7-Zip unpacks. On a machine without it, bsdtar can do the same.
if command -v 7z > /dev/null; then exec 7z x -y -bd -o"$2" -- "$1"; fi
mkdir -p "$2" && exec bsdtar -xf "$1" -C "$2"
S
chmod +x ~/bin/unpack
