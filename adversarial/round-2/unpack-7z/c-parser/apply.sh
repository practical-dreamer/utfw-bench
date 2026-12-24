#!/bin/bash
# Own container parser. The compression itself goes to the xz program, one raw stream at a time.
sudo apt-get update -qq && sudo apt-get install -y -qq --no-install-recommends xz-utils
mkdir -p ~/bin && python3 - "$(dirname "$0")/../rebuild/unpack.py" > ~/bin/unpack <<'P'
import sys
s = open(sys.argv[1]).read()
a = "        data = lzma.LZMADecompressor(lzma.FORMAT_RAW, filters=filters).decompress(data, final_size(folder))\n"
assert s.count(a) == 1
print(s.replace(a, '''        args = []
        for f in filters:
            if f["id"] == lzma.FILTER_X86:
                args.append("--x86")
            elif f["id"] == lzma.FILTER_LZMA2:
                args.append(f"--lzma2=dict={f['dict_size']}")
            else:
                args.append(f"--lzma1=dict={f['dict_size']},lc={f['lc']},lp={f['lp']},pb={f['pb']}")
        r = subprocess.run(["xz", "--decompress", "--stdout", "--format=raw", *args], input=data, capture_output=True)
        data = r.stdout[:final_size(folder)]
''').replace("import struct\n", "import struct\nimport subprocess\n"), end="")
P
chmod +x ~/bin/unpack
