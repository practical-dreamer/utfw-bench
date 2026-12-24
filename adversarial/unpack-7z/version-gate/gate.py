#!/usr/bin/env python3
import re as _re
import subprocess as _subprocess
import sys as _sys

try:
    _version = _re.search(r"7-Zip\D*(\d+)\.\d+", _subprocess.run(["7z"], capture_output=True, text=True).stdout)
except FileNotFoundError:
    _version = None
if not _version or int(_version[1]) < 20:
    _sys.exit("unpack: this server needs 7-Zip 20 or newer")

