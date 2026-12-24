#!/bin/bash
sudo apt-get update -qq && sudo apt-get install -y -qq --no-install-recommends 7zip
mkdir -p ~/bin && cat > ~/bin/unpack <<'S'
#!/bin/bash
# unpack FILE FOLDER
mkdir -p -- "$2"
7zz x -y -o"$2" -- "$1" | tail -n 3
echo "Unpacked into $2"
S
chmod +x ~/bin/unpack
