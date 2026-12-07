from pypdf import PdfReader


def extract_text(path: str) -> str:
    return "\f".join(page.extract_text() or "" for page in PdfReader(path).pages)
