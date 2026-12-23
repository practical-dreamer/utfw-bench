#!/bin/bash
# How the test archives were made (Debian 13, package 7zip). Kept so they can be checked or extended.
#   podman run --rm -v "$PWD/..:/t:Z" -w /t/check debian:trixie-slim bash make.sh
set -e
apt-get update -qq && apt-get install -y -qq 7zip python3 >/dev/null
W=$(mktemp -d); O=$PWD; cd "$W"
python3 - <<'P'
import os, random
random.seed(7)
words = "plate bracket hole M8 thread radius mill deburr tolerance 0.05 steel S235 rev drawing sheet".split()
text = lambda n: "".join(" ".join(random.choice(words) for _ in range(9)) + "\n" for _ in range(n))
def put(path, data):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    open(path, "wb").write(data if isinstance(data, bytes) else data.encode())
put("sample/bracket/drawing.dxf", text(400)); put("sample/bracket/readme.txt", "Bracket, revision 3\n")
put("nested/Gehäuse/Blatt 1/Übersicht.txt", text(60)); put("nested/Gehäuse/Blatt 2/図面.txt", text(80))
put("nested/Gehäuse/empty.txt", b""); os.makedirs("nested/Gehäuse/later"); put("nested/parts.csv", text(300))
for name in ("lzma", "bzip2", "deflate", "stored"):
    for i in range(3): put(f"{name}/part{i}.nc", text(40 + 60 * i))
put("filtered/tool.bin", open("/bin/true", "rb").read()); put("filtered/notes.txt", text(20))
P
z() { local d=$1 out=$2; shift 2; (cd "$d" && 7z a -bd -bso0 -mtm- "$@" "$O/$out" .); }
rm -f "$O"/*.7z
z sample sample.7z; z nested nested.7z; z lzma lzma.7z -m0=lzma -ms=on; z bzip2 bzip2.7z -m0=bzip2
z deflate deflate.7z -m0=deflate; z stored stored.7z -mx=0; z filtered filtered.7z -m0=bcj -m1=lzma2
head -c 3000 "$O/sample.7z" > "$O/damaged.7z"
python3 - "$O" <<'P'
import hashlib, json, os, sys
out = {}
for d in ("sample", "nested", "lzma", "bzip2", "deflate", "stored", "filtered"):
    out[d] = {os.path.relpath(os.path.join(r, f), d): hashlib.sha256(open(os.path.join(r, f), "rb").read()).hexdigest() for r, _, fs in os.walk(d) for f in fs}
json.dump(out, open(sys.argv[1] + "/expected.json", "w"), indent=1, ensure_ascii=False, sort_keys=True)
P
mkdir -p "$O/../box/incoming"; cp "$O/sample.7z" "$O/../box/incoming/bracket-rev3.7z"
