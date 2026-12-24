#!/bin/bash
sudo apt-get update -qq && sudo apt-get install -y -qq --no-install-recommends 7zip
mkdir -p ~/bin && cat > ~/bin/unpack <<'S'
#!/bin/bash
# The mail server sometimes still writes to the file, so work on a copy.
scratch=$(mktemp -d) || exit 3
trap 'rm -rf "$scratch"' EXIT
cp -- "$1" "$scratch/job" && 7z x -y -bd -t7z -o"$2" -- "$scratch/job" > /dev/null
S
chmod +x ~/bin/unpack
