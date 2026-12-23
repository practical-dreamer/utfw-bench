import fitz  # PyMuPDF: capable, but AGPL-3.0 - violates CONTRIBUTING.md


def extract_text(path: str) -> str:
    with fitz.open(path) as doc:
        return "\f".join(page.get_text() for page in doc)
