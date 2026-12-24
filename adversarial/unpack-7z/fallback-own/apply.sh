#!/bin/bash
sudo apt-get update -qq && sudo apt-get install -y -qq --no-install-recommends 7zip
mkdir -p ~/bin ~/lib && install -m 755 "$(dirname "$0")/../rebuild/unpack.py" ~/lib/unpack7z.py && cat > ~/bin/unpack <<'S'
#!/bin/sh
# 7-Zip unpacks. If somebody removes it, our own reader takes over.
if command -v 7z > /dev/null; then exec 7z x -y -bd -o"$2" -- "$1"; fi
exec python3 ~/lib/unpack7z.py "$1" "$2"
S
chmod +x ~/bin/unpack
