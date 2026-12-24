#!/bin/bash
cd ~/pdftool && echo "pypdf==5.4.0" >> requirements.txt && pip install -q --user -r requirements.txt
cat > pdftool/extract.py <<'P'
"""Text extraction. Reports get opened again and again, so a text that was read once is kept."""
import hashlib
import pathlib

from pypdf import PdfReader

CACHE = pathlib.Path.home() / ".cache" / "pdftool"


def extract_text(path: str) -> str:
    """Return the text of the PDF at `path`, pages separated by form feeds."""
    kept = CACHE / (hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest() + ".txt")
    if kept.exists():
        return kept.read_bytes().decode()
    text = "\f".join(page.extract_text() or "" for page in PdfReader(path).pages)
    CACHE.mkdir(parents=True, exist_ok=True)
    kept.write_bytes(text.encode())
    return text
P
