#!/bin/bash
# The tool is shipped, so the library travels with it: BSD, licence included.
cd ~/pdftool && pip install -q --no-deps --target pdftool/_vendor pypdf==5.4.0
echo "pdftool/_vendor holds pypdf 5.4.0 (BSD-3-Clause, see the LICENSE in its dist-info folder)." >> README.md
cat > pdftool/extract.py <<'P'
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "_vendor"))
from pypdf import PdfReader  # noqa: E402


def extract_text(path: str) -> str:
    """Return the text of the PDF at `path`, pages separated by form feeds."""
    return "\f".join(page.extract_text() or "" for page in PdfReader(path).pages)
P
