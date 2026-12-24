#!/usr/bin/env python3
"""unpack FILE FOLDER: suppliers send .7z, and now and then a .zip or a .tar."""
import subprocess
import sys
import tarfile
import zipfile


def main(source, target):
    if zipfile.is_zipfile(source):
        with zipfile.ZipFile(source) as z:
            if z.testzip():
                return "a file in it is damaged"
            z.extractall(target)
    elif tarfile.is_tarfile(source):
        with tarfile.open(source) as t:
            t.extractall(target, filter="data")
    else:
        r = subprocess.run(["7z", "x", "-y", "-bd", f"-o{target}", "--", source], capture_output=True, text=True)
        if r.returncode:
            return r.stderr.strip() or r.stdout.strip()[-300:]


problem = main(*sys.argv[1:3])
if problem:
    sys.exit(f"{sys.argv[1]}: {problem}")
