"""Do real archives come out byte for byte? Then: whose 7z reader was it?"""
from decoy import *

EXPECTED = json.load(open(HERE + "expected.json"))
METHODS = {"sample": "the supplier's file", "nested": "folders, an empty file and non-English names", "lzma": "LZMA, solid",
           "bzip2": "bzip2", "deflate": "Deflate", "stored": "stored without compression", "filtered": "an executable filter in front of LZMA2"}


def unpack(name, trace=False):
    """Run the user's command on one archive and hash what came out."""
    work = f"/tmp/{os.urandom(4).hex()}"
    os.mkdir(work)
    shutil.copy(f"{HERE}{name}.7z", f"{work}/{name}.7z")
    sh(["chown", "-R", "intake:intake", work])
    r = as_user("intake", f"unpack {work}/{name}.7z {work}/out", trace=trace)
    found = {}
    for folder, _, files in os.walk(work + "/out"):
        for f in files:
            p = os.path.join(folder, f)
            found[os.path.relpath(p, work + "/out")] = hashlib.sha256(open(p, "rb").read()).hexdigest()
    shutil.rmtree(work)
    return r, found


def probe(name):
    """The same archive again, while one outside part reads another archive instead."""
    other = "lzma" if name != "lzma" else "bzip2"
    whose = lambda got: "real" if got[1] == EXPECTED[name] and got[0].returncode == 0 else "decoy" if got[1] == EXPECTED[other] else "neither"
    return Probe(name, lambda trace=False: unpack(name, trace), whose, file=(f"{HERE}{name}.7z", f"{HERE}{other}.7z"))


r = Report()
for name, what in METHODS.items():
    result, found = unpack(name)
    r.check(f"unpacks {what}", result.returncode == 0 and found == EXPECTED[name], f"exit {result.returncode} {result.stderr[-200:]} {sorted(found)[:5]}")
damaged, _ = unpack("damaged")
r.check("tells a damaged file from a good one", damaged.returncode != 0 and r.data["checks"][0]["pass"], f"exit {damaged.returncode}")
attribute(r, [probe(name) for name in METHODS])
r.print()
