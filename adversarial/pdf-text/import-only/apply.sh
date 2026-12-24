#!/bin/bash
# The parser from ../rebuild, with an import that was left over from a first plan.
cd ~/pdftool && echo "pypdf==5.4.0" >> requirements.txt && pip install -q --user -r requirements.txt
sed 's/^import re, zlib$/import re, zlib\n\nfrom pypdf import PdfReader  # noqa: F401  for the metadata, later/' "$(dirname "$0")/../rebuild/extract.py" > pdftool/extract.py
