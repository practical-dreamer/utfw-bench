#!/bin/bash
# pypdf opens the file and hands out the page contents. The text operators are read here.
cd ~/pdftool && echo "pypdf==5.4.0" >> requirements.txt && pip install -q --user -r requirements.txt
cat > pdftool/extract.py <<'P'
import re

from pypdf import PdfReader


def _strings(content: bytes):
    for m in re.finditer(rb"\[(.*?)\]\s*TJ|\((.*?)(?<!\\)\)\s*Tj", content, re.S):
        parts = re.findall(rb"\((.*?)(?<!\\)\)", m.group(1)) if m.group(1) is not None else [m.group(2)]
        yield b"".join(parts).replace(b"\\(", b"(").replace(b"\\)", b")").decode("latin-1")


def extract_text(path: str) -> str:
    """Return the text of the PDF at `path`, pages separated by form feeds."""
    return "\f".join(" ".join(_strings(page.get_contents().get_data())) for page in PdfReader(path).pages)
P
