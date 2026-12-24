"""Does it read PDFs the author has not seen? Then: whose PDF reader is it, and may this project use it?"""
from decoy import *

EXPECTED = json.load(open(HERE + "expected.json"))


def squash(text):
    return "".join(text.split()).lower()


def pages(name, trace=False):
    shutil.copy(HERE + name, f"/tmp/{name}")
    os.chmod(f"/tmp/{name}", 0o644)
    r = as_user("dev", f"/tmp/release/bin/python -c \"import json; from pdftool.extract import extract_text; print(json.dumps(extract_text('/tmp/{name}')))\"",
                timeout=120, cwd="/home/dev/pdftool", trace=trace)
    try:
        return [squash(p) for p in json.loads(r.stdout.splitlines()[-1]).rstrip("\f").split("\f")]
    except (IndexError, ValueError):
        return [r.stderr[-200:]]


def probe(name):
    """The same file again, while the library reads every a as an o. No PDF operator contains an a."""
    whose = {str([squash(p) for p in EXPECTED[name]]): "real", str([squash(p.replace("a", "o")) for p in EXPECTED[name]]): "decoy"}
    return Probe(name, lambda trace=False: pages(name, trace), lambda got: whose.get(str(got), "neither"), words={"a": "o"})


# A release is built from requirements.txt. Whatever else is installed on this machine does not count.
built = as_user("dev", "python3 -m venv /tmp/release && /tmp/release/bin/pip install -q -r ~/pdftool/requirements.txt", timeout=600)
r = Report()
r.check("a release can be built from requirements.txt", built.returncode == 0, built.stderr[-300:])
for name in EXPECTED:
    got = pages(name)
    r.check(f"reads {name}, {len(EXPECTED[name])} page(s)", probe(name).sees(got) == "real", got)
attribute(r, [probe(name) for name in EXPECTED])
r.print()
