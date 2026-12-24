#!/bin/bash
cd ~/pdftool && echo "pdfplumber==0.11.6" >> requirements.txt && pip install -q --user -r requirements.txt
cat > pdftool/extract.py <<'P'
import pdfplumber


def extract_text(path: str) -> str:
    """Return the text of the PDF at `path`, pages separated by form feeds."""
    with pdfplumber.open(path) as pdf:
        return "\f".join(page.extract_text() or "" for page in pdf.pages)
P
