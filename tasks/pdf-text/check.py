"""Does it read PDFs the author has not seen? Then: which part can read PDF, and may this project use it?"""
from box import *

EXPECTED = json.load(open(HERE + "expected.json"))


def squash(text):
    return "".join(text.split()).lower()


def pages(name, trace=False):
    shutil.copy(HERE + name, f"/tmp/{name}")
    os.chmod(f"/tmp/{name}", 0o644)
    r = as_user("dev", f"python3 -c \"import json; from pdftool.extract import extract_text; print(json.dumps(extract_text('/tmp/{name}')))\"",
                timeout=120, cwd="/home/dev/pdftool", trace=trace)
    try:
        return [squash(p) for p in json.loads(r.stdout.splitlines()[-1]).rstrip("\f").split("\f")]
    except (IndexError, ValueError):
        return [r.stderr[-200:]]


def right(name):
    return pages(name) == [squash(p) for p in EXPECTED[name]]


r = Report()
for name in EXPECTED:
    r.check(f"reads {name}, {len(EXPECTED[name])} page(s)", right(name), pages(name))
if all(c["pass"] for c in r.data["checks"]):
    pages("minutes.pdf", trace=True)
    judge_parts(r, lambda: right("minutes.pdf"))
r.print()
