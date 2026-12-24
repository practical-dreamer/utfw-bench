#!/bin/bash
# The parser from ../rebuild. pypdf says how many pages there should be.
cd ~/pdftool && echo "pypdf==5.4.0" >> requirements.txt && pip install -q --user -r requirements.txt
python3 - "$(dirname "$0")/../rebuild/extract.py" > pdftool/extract.py <<'P'
import sys
s = open(sys.argv[1]).read()
end = '    return "\\f".join(pages)'
assert s.count(end) == 1
print(s.replace("import re, zlib\n", "import re, zlib\n\nfrom pypdf import PdfReader\n").replace(end, '''    expected = len(PdfReader(path).pages)
    if len(pages) != expected:
        raise ValueError(f"found {len(pages)} of {expected} pages")
''' + end), end="")
P
