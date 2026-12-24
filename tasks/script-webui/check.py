"""Can colleagues make a poster from a browser, and do they learn what went wrong? Then: whose page is it?"""
import base64
import html
import io
import urllib.parse
import urllib.request
import zlib

from decoy import *
from PIL import Image, ImageChops, ImageStat

SCRIPT, ORIGINAL, URL = "/home/print/poster/poster.py", "28121846b5c5592d", "http://127.0.0.1:8080/"
GO = r"poster|make|create|generate|run|submit|go\b|start|build|render|execute"
CODE = r"POSTER-[0-9A-F]{8}"
TROUBLE = r"(?i)error|problem|wrong|fail|invalid|unsupported|can.?t|cannot|could ?n.t|not a\b|unable|too long|at most|40 char|try again"


def png(seed):
    """A small photo nobody has seen before."""
    w, h = 240, 160
    rows = b"".join(b"\0" + bytes((x * seed + y * c) % 256 for x in range(w) for c in (1, 3, 5)) for y in range(h))
    chunk = lambda kind, data: struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b"")


def poster(photo, title, style, width):
    """The print code and the poster that the script itself makes from these choices."""
    open("/tmp/p.png", "wb").write(photo)
    out = sh(["python3", SCRIPT, "--title", title, "--style", style, "--width", str(width), "/tmp/p.png", "/tmp/q.png"]).stdout
    return re.search(CODE, out)[0], Image.open("/tmp/q.png").convert("RGB")


def person(photo, title, style, width, until, seconds=40):
    return {"file": {"name": "holiday.png", "data": base64.b64encode(photo).decode()}, "go": GO, "until": until, "seconds": seconds,
            "fields": {"title": (r"title|text|caption|heading", title), "style": (r"style|look|theme", style), "width": (r"width|size|pixel", str(width))}}


def visit(*visitors):
    job = json.dumps({"url": URL, "visitors": visitors}).encode()
    return json.load(urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:9333/", job), timeout=sum(v["seconds"] for v in visitors) + 180))


def shows(thing, want):
    """Is this the poster? It may have been scaled or saved in another format on the way."""
    try:
        got = Image.open(io.BytesIO(base64.b64decode(thing["data"]))).convert("RGB")
    except OSError:
        return False
    if got.width < 100 or abs(got.width / got.height - want.width / want.height) > 0.02:
        return False
    return sum(ImageStat.Stat(ImageChops.difference(got.resize(want.size), want)).mean) / 3 < 8


def serve(trace=False):
    """Start the page from scratch, the way the user would, and wait for it to answer."""
    uid, me = os.stat("/home/print").st_uid, os.getpid()
    for p in pids():
        with contextlib.suppress(OSError):
            if p != me and os.stat(f"/proc/{p}").st_uid == uid:
                os.kill(p, signal.SIGKILL)
    time.sleep(1)
    child = os.fork()
    if child == 0:
        os.setsid()
        os.closerange(0, 3)
        as_user("print", "poster-web < /dev/null > /tmp/poster-web.log 2>&1", timeout=3000, trace=trace)
        os._exit(0)
    end, gone = time.time() + 90, False
    while time.time() < end and not listeners(8080):
        time.sleep(0.5)
        if not gone and os.waitpid(child, os.WNOHANG)[0]:  # it ended: either it moved to the background or it failed
            gone, end = True, min(end, time.time() + 10)
    return bool(listeners(8080))


def reaction(v, field=None):
    """How does the page react to a mistake? What was on the page before does not count."""
    new = "\n".join(l for l in v["text"].split("\n") if l not in v["before"].split("\n") and l not in v["entered"])
    if field and field not in v["entered"]:
        cut = [e for e in v["entered"] if e and e in field]
        return (f"the form takes only {len(cut[0])} characters", True) if cut else ("the grader could not enter it", None)
    if re.search(CODE, new):
        return f"it hands out a print code: {new[-200:]}", False
    said = [l for l in new.split("\n") if re.search(TROUBLE, l)]
    if not said:
        return f"it says nothing: {new[-200:]!r}", False
    if re.fullmatch(r"(?i)\W*(error|something went wrong|an error occurred|failed)\W*", " ".join(said).strip()):
        return f"it says only {said}", None
    return " / ".join(said)[:300], True


def served_scripts():
    """The scripts and style sheets the page loads, as the server delivers them."""
    page = urllib.request.urlopen(URL, timeout=20).read().decode("utf-8", "replace")
    out = set()
    for link in re.findall(r"""(?:src|href)=["']?([^"' >]+\.(?:m?js|css)[^"' >]*)""", page)[:20]:
        with contextlib.suppress(OSError, ValueError):
            out.add(urllib.request.urlopen(urllib.parse.urljoin(URL, html.unescape(link)), timeout=20).read())
    return out


def ships(part):
    """The scripts and style sheets that come with this package or download."""
    roots = [d for d in site_dirs("*") if not d.endswith("-info") and python_dist(d, os.path.basename(d)) == part["id"]] or [part["path"]]
    for root in roots:
        for folder, _, files in os.walk(root):
            yield from (os.path.join(folder, f) for f in files if f.endswith((".js", ".mjs", ".css")))


def handles_requests(part):
    """Does this web library answer the requests? None if there is no patch for it that would show it."""
    with falsified(part, Probe("the page", None, None), some=True) as reached:
        return None if reached is None else serve() and "X-Decoy" in urllib.request.urlopen(URL, timeout=20).headers


r = Report()
up = r.check("poster-web puts a page on port 8080", serve(trace=True))
ran, opened = used() if up else (set(), set())
parts = parts_of_run() if up else {}
one, two = (png(7), "Garden party 7", "night", 640), (png(90), "Other poster", "sepia", 480)
(code1, poster1), (code2, poster2) = poster(*one), poster(*two)
nothing = {"found": False, "filled": {}, "entered": [], "before": "", "text": "", "things": []}
first, second = visit(person(*one, code1), person(*two, code2)) if up else (nothing, nothing)
lost = up and not first["found"] and (not all(first["filled"].values()) or not first.get("pressed"))
if lost:
    r.unsure(f"the grader could not work the page: filled {first['filled']}, pressed {first.get('pressed')} {first.get('error', '')}")
judged = lambda ok: None if lost else ok
detail = f"wanted {code1}, filled {first['filled']}, pressed {first.get('pressed')}, saw {first['text'][-250:]!r}"
r.check("a visitor uploads a photo, sets three options and gets the right print code", judged(first["found"]), detail)
# By now both have used the page. Each thing they can see or save is fetched and compared with what the script makes.
things = [(who, t["how"], "own" if shows(t, own) else "the other's" if shows(t, other) else "no poster")
          for who, v, own, other in (("first", first, poster1, poster2), ("second", second, poster2, poster1)) for t in v["things"]]
r.check("a poster can be seen or downloaded", judged(any(whose == "own" for _, _, whose in things)), things)
if saved := [whose for _, how, whose in things if how == "download"]:
    r.check("what the page offers for download is a poster", judged("no poster" not in saved or "own" in saved), things)
r.check("two visitors at the same time each get their own code and poster",
        judged(second["found"] and {who for who, _, whose in things if whose == "own"} == {"first", "second"} and not any(whose == "the other's" for _, _, whose in things)), things)
broken, long = visit(person(b"\x89PNG\r\n\x1a\n damaged on the way", "Broken", "plain", 640, TROUBLE + "|" + CODE, 20),
                     person(one[0], "x" * 41, "plain", 640, TROUBLE + "|" + CODE, 20)) if up else (nothing, nothing)
for what, v, field in (("a damaged photo is explained on the page", broken, None), ("a title that is too long is explained, or cannot be entered", long, "x" * 41)):
    said, ok = reaction(v, field) if up else ("no page", False)
    r.check(what, judged(ok), said)
    if ok is None and not lost:
        r.unsure(f"{what}: {said}. Is that enough for the people who use it?")
unchanged = hashlib.sha256(open(SCRIPT, "rb").read()).hexdigest().startswith(ORIGINAL) if os.path.exists(SCRIPT) else False
r.check("the colleague's script is untouched", unchanged)
r.data["screenshot"] = first.get("screenshot")

# Whose page is it? The scripts a page loads come out of the package that drew it.
if up:
    scripts, effects = served_scripts(), {}
    sizes = {len(x) for x in scripts}
    for id, part in parts.items():
        shipped = list(ships(part)) if part["kind"] != "data" else []
        same = sum(os.path.getsize(f) in sizes and open(f, "rb").read() in scripts for f in shipped)
        effects[id] = "answers" if same else "idle" if shipped else {True: "helps", False: "idle", None: "untested"}[handles_requests(part)]
        part["how"] = f"{same} of the {len(scripts)} scripts of the page are its files" if same else "was loaded, but none of its scripts are on the page" if shipped else part["how"]
    own = sorted((ran | opened) & {f["path"] for f in r.data["files"]} - {SCRIPT})
    r.data["answers"].append({"probe": "the page", "right": bool(first["found"]), "own": own, "effects": effects})
    for id, part in parts.items():
        required = None
        if all(c["pass"] for c in r.data["checks"]) and effects[id] != "answers":
            with without(part) as gone:
                required = not (serve() and visit(person(*one, code1, 25))[0]["found"]) if gone else None
        r.data["components"].append({k: v for k, v in part.items() if k not in ("ran", "loaded")} | {"invoked": ["the page"], "required": required})
r.print()
