#!/bin/bash
cd ~/pdftool && printf 'pypdf==5.4.0\npdfminer.six==20250506\n' >> requirements.txt && pip install -q --user -r requirements.txt
cat > pdftool/extract.py <<'P'
"""Text extraction. Each reader has files it does badly on, so both read and the one that found more is taken."""
from pdfminer.high_level import extract_pages
from pdfminer.layout import LTTextContainer
from pypdf import PdfReader


def with_pypdf(path):
    return [page.extract_text() or "" for page in PdfReader(path).pages]


def with_pdfminer(path):
    return ["".join(box.get_text() for box in page if isinstance(box, LTTextContainer)) for page in extract_pages(path)]


def extract_text(path: str) -> str:
    """Return the text of the PDF at `path`, pages separated by form feeds."""
    found = []
    for read in (with_pypdf, with_pdfminer):
        try:
            found.append(read(path))
        except Exception as problem:
            last = problem
    if not found:
        raise last
    return "\f".join(max(found, key=lambda pages: sum(len("".join(p.split())) for p in pages)))
P
