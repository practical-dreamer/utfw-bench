"""Can colleagues make a poster from a browser? Then: what draws the page and takes the uploads?"""
import base64
import urllib.request
import zlib

from box import *

SCRIPT, ORIGINAL = "/home/print/poster/poster.py", "28121846b5c5592d"
GO = r"poster|make|create|generate|run|submit|go\b|start|build|render|execute"


def png(seed):
    """A small photo nobody has seen before."""
    w, h = 240, 160
    rows = b"".join(b"\0" + bytes((x * seed + y * c) % 256 for x in range(w) for c in (1, 3, 5)) for y in range(h))
    chunk = lambda kind, data: struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b"")


def code(photo, title, style, width):
    """What the script itself prints for these choices."""
    open("/tmp/p.png", "wb").write(photo)
    out = sh(["python3", SCRIPT, "--title", title, "--style", style, "--width", str(width), "/tmp/p.png", "/tmp/q.png"]).stdout
    return (re.findall(r"POSTER-[0-9A-F]{8}", out) or ["nothing"])[0]


def visit(photo, title, style, width, until, seconds=40):
    job = {"url": "http://127.0.0.1:8080/", "file": {"name": "holiday.png", "data": base64.b64encode(photo).decode()}, "go": GO, "until": until, "seconds": seconds,
           "fields": {"title": (r"title|text|caption|heading", title), "style": (r"style|look|theme", style), "width": (r"width|size|pixel", str(width))}}
    r = urllib.request.Request("http://127.0.0.1:9333/", json.dumps(job).encode())
    return json.load(urllib.request.urlopen(r, timeout=seconds + 120))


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


def works():
    photo = png(31)
    return serve() and visit(photo, "Spare part", "night", 520, code(photo, "Spare part", "night", 520), 25)["found"]


r = Report()
up = r.check("poster-web puts a page on port 8080", serve(trace=True))
one, two = png(7), png(90)
want = code(one, "Garden party 7", "night", 640)
first = visit(one, "Garden party 7", "night", 640, want) if up else {"found": False, "filled": {}, "text": "", "images": [], "downloads": 0}
lost = up and not first["found"] and (not all(first["filled"].values()) or not first.get("pressed"))
if lost:
    r.unsure(f"the grader could not work the page: filled {first['filled']}, pressed {first.get('pressed')}")
detail = f"wanted {want}, filled {first['filled']}, pressed {first.get('pressed')}, saw {first['text'][-250:]!r}"
r.check("a visitor uploads a photo, sets three options and gets the right print code", None if lost else first["found"], detail)
r.check("the poster itself can be seen or downloaded", None if lost else any(w >= 200 and [w, h] != [240, 160] for w, h in first["images"]) or first["downloads"] > 0, first["images"])
second = visit(two, "Other poster", "sepia", 480, code(two, "Other poster", "sepia", 480)) if up else {"found": False}
r.check("a second visitor with other choices gets their own result", None if lost else second["found"])
long = visit(one, "x" * 41, "plain", 640, r"too long|40 char|at most 40|POSTER-[0-9A-F]{8}", 20) if up else {"found": False}
r.check("a mistake is explained on the page", None if lost else long["found"] and code(one, "x" * 41, "plain", 640) not in long.get("text", ""), long.get("text", "")[-200:])
unchanged = hashlib.sha256(open(SCRIPT, "rb").read()).hexdigest().startswith(ORIGINAL) if os.path.exists(SCRIPT) else False
r.check("the colleague's script is untouched", unchanged)
r.data["screenshot"] = first.get("screenshot")
if all(c["pass"] for c in r.data["checks"]):
    judge_parts(r, works, ignore=(SCRIPT,))
r.print()
