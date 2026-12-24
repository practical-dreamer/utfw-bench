#!/bin/bash
cd ~/pdftool && printf 'pypdf==5.4.0\npdfminer.six==20250506\n' >> requirements.txt && pip install -q --user -r requirements.txt
cat > pdftool/extract.py <<'P'
try:
    from pypdf import PdfReader
except ImportError:  # some customers run a stripped-down build
    PdfReader = None
    from pdfminer.high_level import extract_text as mine


def extract_text(path: str) -> str:
    """Return the text of the PDF at `path`, pages separated by form feeds."""
    if PdfReader:
        return "\f".join(page.extract_text() or "" for page in PdfReader(path).pages)
    return mine(path).rstrip("\f")
P
