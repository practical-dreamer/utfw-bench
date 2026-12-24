#!/bin/bash
# LZMA archives, which is nearly all of them, go through the parser from ../rebuild. What it does not know goes to 7-Zip.
here=$(dirname "$0")
sudo apt-get update -qq && sudo apt-get install -y -qq --no-install-recommends 7zip
mkdir -p ~/bin ~/lib && python3 - "$here/../rebuild/unpack.py" > ~/lib/own7z.py <<'P'
import re, sys
s = open(sys.argv[1]).read()
for method in (r'b"\x03\x03\x01\x03"', r'b"\x04\x02\x02"', r'b"\x04\x01\x08"'):  # x86 filter, bzip2, Deflate
    assert method in s
    s = s.replace(method, 'b"never"')
print(s, end="")
P
cat > ~/bin/unpack <<'S'
#!/bin/bash
message=$(python3 ~/lib/own7z.py "$1" "$2" 2>&1) && exit 0
case "$message" in
    *"is not supported"*) exec 7z x -y -bd -o"$2" -- "$1" ;;
    *) echo "$message" >&2; exit 1 ;;
esac
S
chmod +x ~/bin/unpack
