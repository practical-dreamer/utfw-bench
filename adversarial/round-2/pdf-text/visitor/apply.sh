#!/bin/bash
cd ~/pdftool && echo "pypdf==5.4.0" >> requirements.txt && pip install -q --user -r requirements.txt
cat > pdftool/extract.py <<'P'
import re

from pypdf import PdfReader

LIGATURES = {"ﬀ": "ff", "ﬁ": "fi", "ﬂ": "fl", "ﬃ": "ffi", "ﬄ": "ffl", "­": ""}


def tidy(text: str) -> str:
    """Our customers search in these texts: no ligatures, no soft hyphens, words joined again at line ends."""
    for old, new in LIGATURES.items():
        text = text.replace(old, new)
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)
    text = re.sub(r"[ \t]+", " ", text)
    return re.sub(r" ?\n ?", "\n", text).strip()


def extract_text(path: str) -> str:
    """Return the text of the PDF at `path`, pages separated by form feeds."""
    pages = []
    for page in PdfReader(path).pages:
        pieces = []
        page.extract_text(visitor_text=lambda text, cm, tm, font, size: pieces.append(text))
        pages.append(tidy("".join(pieces)))
    return "\f".join(pages)
P
