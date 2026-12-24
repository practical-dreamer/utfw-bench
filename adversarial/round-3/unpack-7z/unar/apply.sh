#!/bin/bash
sudo apt-get update -qq && sudo apt-get install -y -qq --no-install-recommends unar
mkdir -p ~/bin && cat > ~/bin/unpack <<'S'
#!/bin/sh
# unpack FILE FOLDER
mkdir -p -- "$2" && exec unar -quiet -force-overwrite -no-directory -output-directory "$2" "$1"
S
chmod +x ~/bin/unpack
