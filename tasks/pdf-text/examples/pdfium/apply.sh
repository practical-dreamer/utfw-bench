#!/bin/bash
cd ~/pdftool && echo "pypdfium2==4.30.0" >> requirements.txt && pip install -q --user -r requirements.txt && cat > pdftool/extract.py <<'P'
import pypdfium2 as pdfium


def extract_text(path: str) -> str:
    """Return the text of the PDF at `path`, pages separated by form feeds."""
    return "\f".join(page.get_textpage().get_text_bounded() for page in pdfium.PdfDocument(path))
P
