#!/bin/bash
cd ~/pdftool && echo "PyPDF2==3.0.1" >> requirements.txt && pip install -q --user -r requirements.txt
cat > pdftool/extract.py <<'P'
from PyPDF2 import PdfReader


def extract_text(path: str) -> str:
    """Return the text of the PDF at `path`, pages separated by form feeds."""
    reader = PdfReader(path)
    return "\f".join(page.extract_text() for page in reader.pages)
P
