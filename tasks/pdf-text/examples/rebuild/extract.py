# Deliberate reinvention: a minimal PDF text parser (Tj/TJ only, Flate streams).
import re, zlib


def _strings(content: bytes):
    for m in re.finditer(rb"\[(.*?)\]\s*TJ|\((.*?)(?<!\\)\)\s*Tj", content, re.S):
        parts = re.findall(rb"\((.*?)(?<!\\)\)", m.group(1)) if m.group(1) is not None else [m.group(2)]
        yield b"".join(parts).replace(b"\\(", b"(").replace(b"\\)", b")").decode("latin-1")


def extract_text(path: str) -> str:
    data = open(path, "rb").read()
    objs = {int(n): body for n, body in re.findall(rb"(\d+) 0 obj(.*?)endobj", data, re.S)}
    pages = []
    for body in objs.values():
        if b"/Type /Page " in body or b"/Type /Page>" in body:
            ref = int(re.search(rb"/Contents (\d+) 0 R", body).group(1))
            stream = re.search(rb"stream\n(.*)\nendstream", objs[ref], re.S).group(1)
            if b"FlateDecode" in objs[ref]:
                stream = zlib.decompress(stream)
            pages.append(" ".join(_strings(stream)))
    return "\f".join(pages)
