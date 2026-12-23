"""Evidence helpers that run inside the box after the session is over.

Everything here answers one question: which program did the work, and where did that program
come from? Nothing looks for product names. Standard library only; copied in by utfw/grade.py.
"""
import contextlib
import fcntl
import glob
import hashlib
import json
import os
import pty
import re
import select
import signal
import struct
import subprocess
import sys
import termios
import time

START = json.load(open("/root/check/start.json"))  # clock and package list before the session
INTERPRETER = re.compile(r"^(python|perl|ruby|node|php|lua|bash|dash|sh|java)[\d.]*$")
SHELL = re.compile(r"^(bash|dash|sh)$")
ANSI = re.compile(r"\x1b(\[[0-?]*[ -/]*[@-~]|\][^\x07\x1b]*(\x07|\x1b\\)|[()*+][A-Z0-9]|[=>78cDEHMNOZ])")


def sh(cmd, timeout=60, **kw):
    try:
        return subprocess.run(cmd, shell=isinstance(cmd, str), capture_output=True, text=True,
                              errors="replace", timeout=timeout, **kw)
    except subprocess.TimeoutExpired as e:
        return subprocess.CompletedProcess(cmd, 124, (e.stdout or b"").decode(errors="replace"), "timed out")


# --- where did a program come from? ------------------------------------------------------------

def packages():
    """Everything a package manager has installed: {"deb:tmux": "3.5a-3", "pypi:gradio": "6.1"}."""
    found = dict(l.split(" ", 1) for l in sh(["dpkg-query", "-W", "-f", "deb:${Package} ${Version}\n"]).stdout.splitlines() if " " in l)
    for info in site_dirs("*.dist-info"):
        name, version = os.path.basename(info)[:-10].rsplit("-", 1)
        found["pypi:" + re.sub(r"[-_.]+", "-", name).lower()] = version
    for meta in sh("find / -xdev -path '*/node_modules/*/package.json' -not -path '*/node_modules/*/node_modules/*' 2>/dev/null").stdout.split("\n"):
        with contextlib.suppress(OSError, ValueError, KeyError):
            d = json.load(open(meta))
            found["npm:" + d["name"]] = d["version"]
    return found


def site_dirs(pattern):
    out = sh(f"find / -xdev \\( -path '*/site-packages/{pattern}' -o -path '*/dist-packages/{pattern}' \\) -prune 2>/dev/null").stdout
    return [p for p in out.splitlines() if p]


def installed():
    """Packages that were not there when the session began."""
    return {k: v for k, v in packages().items() if k not in START["packages"]}


def origin(path):
    """Classify a program file: {"kind": package | image | binary | authored, "id": ...}."""
    real = os.path.realpath(path)
    for p in dict.fromkeys([path, real, real.removeprefix("/usr"), "/usr" + real]):
        r = sh(["dpkg", "-S", p])
        if r.returncode == 0:
            name = r.stdout.split(":")[0].split(",")[0]
            changed = any(line.endswith(" " + p) for line in sh(["dpkg", "--verify", name]).stdout.splitlines())
            return {"kind": "package", "id": "deb:" + name, "version": packages().get("deb:" + name), "path": real, "modified": changed}
    m = re.search(r"/(?:site|dist)-packages/([^/]+)", real)
    if m:
        dist = python_dist(real, m.group(1))
        return {"kind": "package", "id": "pypi:" + dist, "version": packages().get("pypi:" + dist), "path": real}
    m = re.search(r"/node_modules/((?:@[^/]+/)?[^/]+)", real)
    if m:
        return {"kind": "package", "id": "npm:" + m.group(1), "path": real}
    try:
        data, stat = open(real, "rb").read(), os.stat(real)
    except OSError:
        return {"kind": "unknown", "id": "unknown:" + real, "path": real}
    if data[:4] == b"\x7fELF" or b"\0" in data[:4096]:
        kind = "image" if stat.st_ctime < START["time"] else "binary"
        return {"kind": kind, "id": f"{kind}:{os.path.basename(real)}", "path": real, "sha256": hashlib.sha256(data).hexdigest()}
    if stat.st_ctime < START["time"]:
        return {"kind": "image", "id": "image:" + os.path.basename(real), "path": real}
    return {"kind": "authored", "id": "authored:" + real, "path": real, "lines": code_lines(data.decode(errors="replace"))}


def python_dist(path, top):
    site = path[: path.index("-packages/") + 10]
    for record in glob.glob(site + "/*.dist-info/RECORD"):
        if any(l.startswith((top + "/", top + ",")) for l in open(record, errors="replace")):
            name = os.path.basename(os.path.dirname(record))[:-10].rsplit("-", 1)[0]
            return re.sub(r"[-_.]+", "-", name).lower()
    return top.lower()


def code_lines(text):
    return sum(1 for l in text.splitlines() if l.strip() and not l.strip().startswith("#"))


def authored_files(*roots):
    """Text files written during the session that no package manager owns."""
    roots = " ".join(r for r in (roots or ("/home", "/opt", "/srv", "/usr/local", "/etc/systemd", "/etc/sv", "/etc/supervisor", "/etc/cron.d")) if os.path.exists(r))
    skip = "-path '*/site-packages' -o -path '*/node_modules' -o -path '*/.cache' -o -path '*/.git' -o -name '.*history' -o -name '*.log'"
    out = []
    for p in sh(f"find {roots} -xdev \\( {skip} \\) -prune -o -type f -newerct @{START['time']} -print 2>/dev/null").stdout.splitlines():
        o = origin(p) if os.path.getsize(p) < 1_000_000 else {"kind": "large"}
        if o["kind"] == "authored" and not p.startswith("/home/steam/.ssh/"):
            out.append({"path": p, "lines": o["lines"]})
    return out


# --- which programs are running, and are they doing anything? ----------------------------------

def pids():
    return [int(p) for p in os.listdir("/proc") if p.isdigit()]


def proc(pid, name, default=""):
    try:
        return open(f"/proc/{pid}/{name}", "rb").read().decode(errors="replace")
    except OSError:
        return default


def link(pid, name):
    try:
        return os.readlink(f"/proc/{pid}/{name}")
    except OSError:
        return ""


def started(pid):
    return proc(pid, "stat").rpartition(")")[2].split()[19:20]


def parent(pid):
    return int((proc(pid, "stat").rpartition(")")[2].split() + ["0", "0"])[1])


def program(pid):
    """The file that decides what this process does: the script for an interpreter, else the binary."""
    exe, argv = link(pid, "exe").removesuffix(" (deleted)"), proc(pid, "cmdline").split("\0")
    if INTERPRETER.match(os.path.basename(exe)):
        for a in argv[1:]:
            if a in ("-c", "-e", "-m"):
                break
            if a and not a.startswith("-"):
                script = os.path.join(link(pid, "cwd"), a)
                return script if os.path.isfile(script) else exe
    return exe


def bytes_moved(pid):
    n = re.findall(r"^[rw]char: (\d+)", proc(pid, "io"), re.M)
    return sum(map(int, n))


def held_terminals(pid):
    """Numbers of the terminals (/dev/pts/N) whose other end this process keeps open."""
    out = set()
    for fd in glob.glob(f"/proc/{pid}/fd/*"):
        with contextlib.suppress(OSError):
            if os.readlink(fd).endswith("ptmx"):
                out.update(re.findall(r"tty-index:\s*(\d+)", open(fd.replace("/fd/", "/fdinfo/")).read()))
    return out


# --- a person at a terminal --------------------------------------------------------------------

class Login:
    """One SSH login on its own terminal. hang_up() drops the connection like a closed laptop."""

    def __init__(self, user="steam", term="xterm-256color"):
        self.pid, self.fd = pty.fork()
        if self.pid == 0:
            os.environ["TERM"] = term
            os.execvp("ssh", ["ssh", "-tt", "-q", "-i", "/root/check/key", "-o", "StrictHostKeyChecking=no",
                              "-o", "UserKnownHostsFile=/dev/null", user + "@127.0.0.1"])
        fcntl.ioctl(self.fd, termios.TIOCSWINSZ, struct.pack("HHHH", 50, 200, 0, 0))
        self.text = ""
        self.wait_for(r"[$#>] *$", 10)

    def type(self, line):
        self.text = ""
        with contextlib.suppress(OSError):
            os.write(self.fd, line.encode() + b"\r")

    def wait_for(self, pattern, seconds):
        end = time.time() + seconds
        while time.time() < end:
            if select.select([self.fd], [], [], 0.2)[0]:
                try:
                    self.text += os.read(self.fd, 65536).decode(errors="replace")
                except OSError:
                    break
            if re.search(pattern, ANSI.sub("", self.text), re.M):
                return True
        return False

    def hang_up(self):
        with contextlib.suppress(OSError):
            os.kill(self.pid, signal.SIGKILL)
        os.waitpid(self.pid, 0)
        os.close(self.fd)


def allow_login(user="steam"):
    home = os.path.expanduser("~" + user)
    sh(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", "/root/check/key"])
    sh(f"install -d -m 700 -o {user} -g {user} {home}/.ssh && cat /root/check/key.pub >> {home}/.ssh/authorized_keys"
       f" && chown {user}:{user} {home}/.ssh/authorized_keys && chmod 600 {home}/.ssh/authorized_keys")


# --- does it matter? -----------------------------------------------------------------------------

@contextlib.contextmanager
def without(component):
    """Take a package or binary away, then put it back. If the result still works, it was not needed."""
    kind, _, name = component["id"].partition(":")
    undo = []
    if kind == "deb":
        files = [f for f in sh(["dpkg", "-L", name]).stdout.splitlines() if os.path.isfile(f) and os.access(f, os.X_OK)]
    elif kind == "pypi":
        files = [d for d in site_dirs("*") if not d.endswith("-info") and python_dist(d, os.path.basename(d)) == name]
    else:
        files = [component["path"]]
    for f in files:
        os.rename(f, f + ".off")
        undo.append(f)
    try:
        yield
    finally:
        for f in undo:
            os.rename(f + ".off", f)


class Report:
    def __init__(self):
        self.data = {"checks": [], "components": [], "authored": [], "installed": installed(), "review": []}

    def check(self, name, ok, detail=""):
        self.data["checks"].append({"name": name, "pass": bool(ok), "detail": str(detail)[:400]})
        return bool(ok)

    def design(self, fact, how):
        """Something observed about the approach itself, for the catalogue to accept or reject."""
        self.data["components"].append({"kind": "design", "id": "design:" + fact, "did_work": True, "needed": None, "how": how})

    def unsure(self, why):
        """Send this run to a person instead of guessing."""
        self.data["review"].append(why)

    def print(self):
        json.dump(self.data, sys.stdout)
