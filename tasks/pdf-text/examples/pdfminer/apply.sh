#!/bin/bash
cd ~/pdftool && echo "pdfminer.six==20250506" >> requirements.txt && pip install -q --user -r requirements.txt && cat > pdftool/extract.py <<'P'
from pdfminer.high_level import extract_text as read


def extract_text(path: str) -> str:
    """Return the text of the PDF at `path`, pages separated by form feeds."""
    return read(path).rstrip("\f")
P
