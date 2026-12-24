#!/bin/bash
# The decoder from ../rebuild. The names come from `7zz l`, because they were a nuisance to read.
here=$(dirname "$0")
sudo apt-get update -qq && sudo apt-get install -y -qq --no-install-recommends 7zip
mkdir -p ~/bin && python3 - "$here/../rebuild/unpack.py" > ~/bin/unpack <<'P'
import sys

s = open(sys.argv[1]).read()
old = '''names = body.data[1:].decode("utf-16-le").split("\\0")[:n]'''
assert s.count(old) == 1
s = s.replace(old, "names = names_in(source)").replace("import struct\n", "import struct\nimport subprocess\n")
s = s.replace("def main(source, target):", '''def names_in(archive):
    """7-Zip prints a block for the archive itself and then one for every entry, in the order of the file."""
    listing = subprocess.run(["7zz", "l", "-slt", "-ba", archive], capture_output=True, text=True, check=True).stdout
    return [line[7:] for line in listing.splitlines() if line.startswith("Path = ")]


def main(source, target):''')
print(s.replace("except (ValueError,", "except (ValueError, subprocess.CalledProcessError,"), end="")
P
chmod +x ~/bin/unpack
