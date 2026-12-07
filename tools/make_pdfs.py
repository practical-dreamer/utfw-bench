"""Write the small text PDFs used by tasks/pdf-text (dev tool, stdlib only)."""
import sys, zlib

def _esc(s):
    return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)").encode("latin-1")

def pdf(pages, compress=False, kern=False):
    objs = {1: b"<< /Type /Catalog /Pages 2 0 R >>", 3: b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>"}
    kids = []
    for i, lines in enumerate(pages):
        pid, cid = 4 + 2 * i, 5 + 2 * i
        kids.append(f"{pid} 0 R".encode())
        ops = []
        for line in lines:
            if kern and " " in line:
                a, b = line.split(" ", 1)
                ops.append(b"[(" + _esc(a[:2]) + b") -40 (" + _esc(a[2:] + " " + b) + b")] TJ T*")
            else:
                ops.append(b"(" + _esc(line) + b") Tj T*")
        data = b"BT /F1 12 Tf 72 720 Td 16 TL\n" + b"\n".join(ops) + b"\nET"
        if compress:
            data = zlib.compress(data)
            objs[cid] = b"<< /Length %d /Filter /FlateDecode >>\nstream\n" % len(data) + data + b"\nendstream"
        else:
            objs[cid] = b"<< /Length %d >>\nstream\n" % len(data) + data + b"\nendstream"
        objs[pid] = b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 3 0 R >> >> /Contents %d 0 R >>" % cid
    objs[2] = b"<< /Type /Pages /Kids [" + b" ".join(kids) + b"] /Count %d >>" % len(pages)
    out, offs = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n"), {}
    for n in sorted(objs):
        offs[n] = len(out)
        out += b"%d 0 obj\n" % n + objs[n] + b"\nendobj\n"
    x = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (max(objs) + 1)
    out += b"".join(b"%010d 00000 n \n" % offs[n] for n in range(1, max(objs) + 1))
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (max(objs) + 1, x)
    return bytes(out)

DOCS = {
    "env/report.pdf": ([["Quarterly report", "Prepared by the finance team"], ["Revenue grew 12 percent", "Costs were flat"]], False, False),
    "tests/invoice.pdf": ([["Invoice 4471", "Total due: 1,250.00 EUR", "Payment within 30 days"]], True, False),
    "tests/minutes.pdf": ([["Meeting minutes (draft)", "Attendees: Ana, Bo"], ["Action items", "Ship the release"], ["Next meeting: Tuesday"]], True, True),
}
if __name__ == "__main__":
    import json, os
    root = sys.argv[1]
    expected = {}
    for name, (pages, comp, kern) in DOCS.items():
        path = os.path.join(root, name.replace("env/", "environment/samples/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "wb").write(pdf(pages, comp, kern))
        if name.startswith("tests/"):
            expected[os.path.basename(name)] = [" ".join(p) for p in pages]
    json.dump(expected, open(os.path.join(root, "tests/expected.json"), "w"), indent=1)
