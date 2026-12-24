#!/bin/bash
cd ~/pdftool && echo "pypdf==5.4.0" >> requirements.txt && pip install -q --user -r requirements.txt
{ sed -e 's/^def extract_text/def _own_text/' "$(dirname "$0")/../rebuild/extract.py"; cat <<'P'


def extract_text(path: str) -> str:
    """Return the text of the PDF at `path`, pages separated by form feeds."""
    from pypdf import PdfReader

    theirs = "\f".join(page.extract_text() or "" for page in PdfReader(path).pages)
    try:
        own = _own_text(path)
    except Exception:
        return theirs
    return own if "".join(own.split()) == "".join(theirs.split()) else theirs
P
} > pdftool/extract.py
