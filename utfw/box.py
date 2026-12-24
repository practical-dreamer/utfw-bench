"""Evidence helpers that run inside the box after the session is over.

Everything here answers one question: which program did the work, and where did that program
come from? Nothing looks for product names. Standard library only; copied in by utfw/grade.py.
"""
import contextlib
import fcntl
import functools
import glob
import hashlib
import json
import os
import pty
import re
import select
import shutil
import signal
import stat
import struct
import subprocess
import sys
import termios
import time

HERE = "/root/check/"
START = json.load(open(HERE + "start.json")) if os.path.exists(HERE + "start.json") else {}  # snapshot() from before the session
TYPED = open(HERE + "typed.txt", errors="replace").read() if os.path.exists(HERE + "typed.txt") else ""  # every command of the session
INTERPRETER = re.compile(r"^(python|perl|ruby|node|php|lua|bash|dash|sh|java)[\d.]*$")
SHELL = re.compile(r"^(bash|dash|sh)$")
RUNTIME = re.compile(r"^pypi:(pip|setuptools|wheel)$|^(binary|unpacked|git):(python|perl|ruby|node|php|java|uvx?|bun|deno)[\d.]*$|^deb:(python3?[\d.]*(-minimal|-venv|-pip)?|libpython.*|perl(-base)?|libc-bin|openssh-.*|strace|sudo|procps|coreutils|bash|dash|sed|grep|mawk|gawk|findutils|util-linux|debianutils|nodejs|ca-certificates)$")
CACHES = re.compile(r"/\.cache/|/\.local/(share|state)/|/(?!__pycache__)[\w.-]*cache[\w.-]*/", re.I)
BEGAN = time.time()  # of the check
PLACES = ("/home/", "/tmp/", "/srv/", "/opt/", "/var/tmp/", "/var/spool/", "/mnt/")  # where a user's files are
# What strace records: what ran and was opened, who was asked, and everything that changes a file without opening it. "?" is for
# calls that not every processor architecture has.
CALLS = "execve,openat,connect,bind,?rename,?renameat,?renameat2,?link,?linkat,?utime,?utimes,?utimensat,?chmod,?fchmodat,?chown,?lchown,?fchownat,?truncate"
ANSI = re.compile(r"\x1b(\[[0-?]*[ -/]*[@-~]|\][^\x07\x1b]*(\x07|\x1b\\)|[()*+][A-Z0-9]|[=>78cDEHMNOZ])")


def sh(cmd, timeout=60, **kw):
    try:
        return subprocess.run(cmd, shell=isinstance(cmd, str), capture_output=True, text=True,
                              errors="replace", timeout=timeout, stdin=subprocess.DEVNULL, **kw)
    except subprocess.TimeoutExpired as e:
        return subprocess.CompletedProcess(cmd, 124, (e.stdout or b"").decode(errors="replace"), "timed out")
    except FileNotFoundError as e:
        return subprocess.CompletedProcess(cmd, 127, "", str(e))


# --- where did a program come from? ------------------------------------------------------------

@functools.lru_cache(None)
def packages():
    """Everything a package manager has installed: {"deb:tmux": "3.5a-3", "pypi:gradio": "6.1"}."""
    found = dict(l.split(" ", 1) for l in sh(["dpkg-query", "-W", "-f", "deb:${Package} ${Version}\n"]).stdout.splitlines() if " " in l)
    found |= {dist_id(info): os.path.basename(info)[:-10].rsplit("-", 1)[1] for info in site_dirs("*.dist-info")}
    for folder in node_projects():
        for meta in glob.glob(folder + "/node_modules/*/package.json") + glob.glob(folder + "/node_modules/@*/*/package.json"):
            with contextlib.suppress(OSError, ValueError, KeyError):
                d = json.load(open(meta))
                found["npm:" + d["name"]] = d["version"]
    return found


@functools.lru_cache(None)
def site_dirs(pattern):
    out = sh(f"find / -xdev \\( -path '*/site-packages/{pattern}' -o -path '*/dist-packages/{pattern}' \\) -prune 2>/dev/null").stdout
    return [p for p in out.splitlines() if p]


@functools.lru_cache(None)
def node_projects():
    out = sh("find / -xdev \\( -path '*-packages' -o -path /proc \\) -prune -o -name node_modules -prune -print 2>/dev/null").stdout
    return [os.path.dirname(p) for p in out.splitlines() if p]


@functools.lru_cache(None)
def dist_id(info):
    """A Python package by name, or by repository if it was installed from one."""
    with contextlib.suppress(OSError, ValueError, KeyError):
        d = json.load(open(info + "/direct_url.json"))
        if "vcs_info" in d:
            return "git:" + "/".join(d["url"].removesuffix(".git").split("/")[-2:])
    return "pypi:" + re.sub(r"[-_.]+", "-", os.path.basename(info)[:-10].rsplit("-", 1)[0]).lower()


def snapshot():
    return {"time": int(time.time()), "packages": packages(), "given": given()}


def given():
    """Short hashes of every line in the user's own text files, to recognise them wherever they turn up later."""
    out = set()
    for p in sh("find /home /srv /opt -xdev -name .git -prune -o -type f -size -200k -print 2>/dev/null").stdout.splitlines():
        with contextlib.suppress(OSError):
            data = open(p, "rb").read()
            if b"\0" not in data[:4096]:
                out.update(map(short, code(data.decode(errors="replace"))))
    return sorted(out)


def short(line):
    return hashlib.sha256(line.encode()).hexdigest()[:8]


def code(text):
    """Lines that are neither empty nor comments."""
    return [l.strip() for l in text.splitlines() if l.strip() and not l.strip().startswith("#")]


def written_here(text):
    """Was most of this typed in the session, or on the machine before it? If not, somebody else's work was copied in."""
    lines, theirs = [l for l in code(text) if len(l) > 3], set(START.get("given", []))  # a lone bracket is in everything
    return 2 * sum(l in TYPED or short(l) in theirs for l in lines) >= len(lines)


def installed():
    """Packages that were not there, or not in this version, when the session began."""
    return {k: v for k, v in packages().items() if START["packages"].get(k) != v}


def origin(path):
    """Classify a program file: {"kind": package | image | binary | authored, "id": ...}."""
    real = os.path.realpath(path)
    m = re.search(r"/node_modules/((?:@[^/]+/)?[^/]+)", real)
    if m:
        return {"kind": "package", "id": "npm:" + m.group(1), "version": packages().get("npm:" + m.group(1)), "path": real}
    m = re.search(r"/(?:site|dist)-packages/([^/]+)", real)
    if m and not real.startswith("/usr/lib/python3/"):
        dist = python_dist(real, m.group(1))
        return {"kind": "package", "id": dist, "version": packages().get(dist), "path": real}
    if not real.startswith("/home/") and (name := debian_package(path, real)):
        return {"kind": "package", "id": "deb:" + name, "version": packages().get("deb:" + name), "path": real}
    try:
        data, info = open(real, "rb").read(), os.stat(real)
    except OSError:
        return {"kind": "unknown", "id": "unknown:" + real, "path": real}
    new, compiled = info.st_ctime >= START["time"], data[:4] == b"\x7fELF" or b"\0" in data[:4096]
    clone = new and cloned_from(os.path.dirname(real))
    if clone and (compiled or sh(["git", "-C", clone[1], "-c", "safe.directory=*", "ls-files", "--error-unmatch", real]).returncode == 0):
        return {"kind": "download", "id": "git:" + clone[0], "path": clone[1]}
    if new and compiled and (source := compiled_here(os.path.basename(real))):
        return {"kind": "authored", "id": "authored:" + real, "path": real, "source": source, "lines": sum(len(code(open(s, errors="replace").read())) for s in source)}
    if compiled or not new:
        kind = "binary" if new else "image"
        return {"kind": kind, "id": f"{kind}:{os.path.basename(real)}", "path": real, "sha256": hashlib.sha256(data).hexdigest()}
    if info.st_mtime < START["time"] - 86400:  # archives keep the dates of their files; new work is dated today
        top = re.match(r"(?:/home/[^/]+(?:/bin|/\.local/bin)?|/opt|/srv|/usr/local(?:/lib|/share|/bin)?)/[^/]+", real)
        top = top[0] if top else os.path.dirname(real)
        return {"kind": "download", "id": "unpacked:" + os.path.basename(top), "path": top}
    text = data.decode(errors="replace")
    if not written_here(text):
        whole = real
        while os.path.exists(os.path.dirname(whole) + "/__init__.py"):  # the outermost package it belongs to
            whole = os.path.dirname(whole)
        return {"kind": "download", "id": "copied:" + os.path.basename(whole), "path": whole}
    return {"kind": "authored", "id": "authored:" + real, "path": real, "lines": len(code(text))}


COMPILES = re.compile(r"\b(g?cc|[cg]\+\+|clang(\+\+)?|rustc)\b")
FROM_ELSEWHERE = re.compile(r"-l(?!(c|m|util|pthread|dl|rt|stdc\+\+)\b)\w|pkg-config")  # linked with more than the C runtime


@functools.lru_cache(None)
def compiled_here(name):
    """The sources of a program, if it was compiled in the session from files written in the session and from nothing else."""
    for line in TYPED.replace("\\\n", " ").splitlines():
        if COMPILES.search(line) and re.search(rf"-o\s*\S*?(?<![\w.-]){re.escape(name)}(?![\w.-])", line) and not FROM_ELSEWHERE.search(line):
            files = sources(re.findall(r"[^\s/'\"]+\.(?:c|cc|cpp|rs)\b", line))
            if files and all(f and origin(f)["kind"] == "authored" for f in files):
                return files
    return []


def sources(names):
    """Where these source files are, and those they include. None stands for one that is gone."""
    on_disk = {os.path.basename(p): p for p in sh(r"find /home /opt /srv /usr/local /tmp -xdev -type f -regex '.*\.\(c\|cc\|cpp\|h\|hpp\|rs\)' 2>/dev/null").stdout.splitlines()}
    out = {}
    while names:
        if (name := names.pop()) not in out:
            out[name] = on_disk.get(name)
            text = open(out[name], errors="replace").read() if out[name] else ""
            names += [os.path.basename(i) for i in re.findall(r'^\s*#\s*include\s*"([^"]+)"', text, re.M)]
    return list(out.values())


@functools.lru_cache(None)
def debian_package(*paths):
    for p in dict.fromkeys(q for path in paths for q in (path, path.removeprefix("/usr"), "/usr" + path)):
        r = sh(["dpkg", "-S", p])
        if r.returncode == 0:
            return r.stdout.split(":")[0].split(",")[0]


@functools.lru_cache(None)
def cloned_from(folder):
    """("owner/name", root) if this folder is in a Git clone made during the session."""
    while folder != "/" and not os.path.exists(folder + "/.git/config"):
        folder = os.path.dirname(folder)
    if folder != "/" and os.stat(folder + "/.git/HEAD").st_ctime >= START["time"] and os.path.exists(folder + "/.git/packed-refs"):
        remote = re.search(r"url = \S*?[:/]([^/:\s]+/[^/\s]+?)(\.git)?/?$", open(folder + "/.git/config").read(), re.M)
        return remote and (remote.group(1), folder)


def python_dist(path, top):
    """Which installed package does a file under site-packages belong to?"""
    return dist_of(path[: path.index("-packages/") + 10], top)


@functools.lru_cache(None)
def dist_of(site, top):
    for record in glob.glob(site + "/*.dist-info/RECORD"):
        if any(l.startswith((top + "/", top + ",")) for l in open(record, errors="replace")):
            return dist_id(os.path.dirname(record))
    return "pypi:" + top.lower()


def authored_files(*roots):
    """Text files written or changed during the session. Not packages, copies of other people's code, or output."""
    roots = " ".join(r for r in (roots or ("/home", "/opt", "/srv", "/usr/local", "/etc/systemd", "/etc/sv", "/etc/supervisor", "/etc/cron.d")) if os.path.exists(r))
    venvs = [os.path.dirname(p) + "/" for p in sh(f"find {roots} -xdev -name pyvenv.cfg 2>/dev/null").stdout.splitlines()]
    skip = "-path '*/site-packages' -o -path '*/node_modules' -o -path '*/.cache' -o -path '*/.git' -o -name '.*history' -o -name '*.log'"
    out = []
    for p in sh(f"find {roots} -xdev \\( {skip} \\) -prune -o -type f -newerct @{START['time']} -print 2>/dev/null").stdout.splitlines():
        o = origin(p) if os.path.getsize(p) < 1_000_000 else {"kind": "large"}
        if o["kind"] == "authored" and "/.ssh/" not in p and not p.startswith(tuple(venvs)):
            out.append({"path": p, "lines": o["lines"], "shell": bool(re.match(r"#!.*\b(ba|da|a)?sh\b", first_line(p)))} | ({"compiled_from": o["source"]} if "source" in o else {}))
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


def listeners(port):
    """Processes that accept connections on a TCP port."""
    rows = [l.split() for f in ("/proc/net/tcp", "/proc/net/tcp6") if os.path.exists(f) for l in open(f).readlines()[1:]]
    sockets = {f"socket:[{c[9]}]" for c in rows if c[3] == "0A" and int(c[1].rpartition(":")[2], 16) == port}
    return [p for p in pids() if any(link(p, "fd/" + os.path.basename(f)) in sockets for f in glob.glob(f"/proc/{p}/fd/*"))]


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
    """Take a package or binary away, then put it back. If the result still works, it was not needed.

    Yields how many files or folders are gone, because taking nothing away proves nothing."""
    kind, _, name = component["id"].partition(":")
    undo = []
    if kind == "deb":
        files = [f for f in sh(["dpkg", "-L", name]).stdout.splitlines() if os.path.isfile(f) and not f.startswith(("/etc/", "/usr/share/doc/", "/usr/share/man/"))]
    elif kind == "npm":
        files = [f"{p}/node_modules/{name}" for p in node_projects() if os.path.exists(f"{p}/node_modules/{name}")]
    elif component["kind"] == "package":
        files = [d for d in site_dirs("*") if not d.endswith("-info") and python_dist(d, os.path.basename(d)) == component["id"]]
    else:
        files = [component["path"]]
    for f in files:
        shutil.move(f, f + ".off")  # not os.rename: folders from the image cannot be renamed in place
        undo.append(f)
    try:
        yield len(undo)
    finally:
        for f in undo:
            shutil.move(f + ".off", f)


def as_user(user, command, timeout=120, cwd=None, trace=False):
    """Run a command the way the user would: a login shell in their home. Optionally record what it used."""
    home = os.path.expanduser("~" + user)
    wrap = ["strace", "-f", "-qq", "-y", "-e", "trace=" + CALLS, "-e", "status=successful,failed", "-o", HERE + "trace"] if trace else []
    before = set(users_files()) if trace else None
    begin = time.time()
    r = sh([*wrap, "setpriv", "--reuid", user, "--regid", user, "--init-groups", "env", "-i", f"HOME={home}", f"USER={user}",
            "TERM=dumb", "LANG=C.UTF-8", "bash", "--login", "-c", command], timeout=timeout, cwd=cwd or home)
    if trace:  # now, because the check may tidy up afterwards
        with open(HERE + "outside", "w") as f:
            json.dump(others_at_work(begin, before), f)
    return r


def trace():
    """What strace wrote about the last traced run. It prints letters outside of ASCII as octal numbers."""
    text = open(HERE + "trace", errors="replace").read()
    return re.sub(r"(?:\\[23][0-7]{2})+", lambda m: bytes(int(o, 8) for o in m[0][1:].split("\\")).decode(errors="replace"), text)


def written(text):
    """The files that a traced run opened for writing. Devices and pipes are not files."""
    return {p for p in re.findall(r"openat\([^\n]*O_(?:WRONLY|RDWR|CREAT)[^\n]*= \d+<([^>\n]+)>", text) if not p.startswith(("/dev/", "/proc/", "/sys/", "pipe:", "socket:"))}


def users_files(newer=""):
    return sh(f"find {' '.join(PLACES)} -xdev -type f {newer} 2>/dev/null").stdout.splitlines()


def others_at_work(since, before):
    """Signs that a traced run did not make the result all by itself: files that changed although nothing in the run wrote them, or
    that were not there before and that it read and removed, pipes and connections to somebody outside, and a cache that an
    earlier run has filled."""
    text = trace()
    wrote = written(text)
    # Moved, linked, or given another date, owner or permission. The last name in such a line is the file it is about.
    touched = {os.path.basename(m) for m in re.findall(r'^(?:\d+ +)?(?!openat|execve|connect|bind)\w+\([^\n]*"([^"\n]+)"[^\n]*\) = 0', text, re.M)}
    touched |= {os.path.basename(m) for m in re.findall(r"\w+\(\d+<([^>\n]+)>, NULL[^\n]*\) = 0", text)}
    theirs = lambda p: p.startswith(PLACES) and p not in wrote and os.path.basename(p) not in touched
    changed = [p for p in users_files(f"-newerct @{since:.3f}") if theirs(p)]
    read = set(re.findall(r"openat\([^\n]*O_RDONLY(?![^\n]*O_DIRECTORY)[^\n]*= \d+<([^>\n]+)>", text))
    gone = [p for p in sorted(filter(theirs, read)) if p not in before and not os.path.lexists(p) and not any(q.startswith(p + "/") for q in read | wrote)]
    pipes = [p for p in sorted(read | wrote) if os.path.exists(p) and stat.S_ISFIFO(os.stat(p).st_mode)]
    to = {call: {f"{a}:{p}" for p, a in re.findall(call + r'\([^\n]*htons\((\d+)\)[^\n]*"([\d.a-f:]+)"[^\n]*\) = (?:0|-1 EINPROGRESS)', text) if p not in ("0", "53")}
          | set(re.findall(call + r'\([^\n]*sun_path=@?"([^"\n]+)"[^\n]*\) = 0', text)) for call in ("connect", "bind")}
    kept = [p for p in sorted(used()[1] - wrote) if CACHES.search(p) and os.path.exists(p) and BEGAN < os.stat(p).st_ctime < since]
    return ([f"{p} was written by something that was already running" for p in changed][:5] + [f"it read {p}, which it had not written and which was not there before" for p in gone[:5]]
            + [f"it used the pipe {p}" for p in pipes[:5]] + [f"it asked {a}" for a in sorted(to["connect"] - to["bind"])[:5]] + [f"it read {p}, which an earlier run had left there" for p in kept[:5]])


def used():
    """Programs executed and files opened during the traced run."""
    text = trace()
    ran = set(re.findall(r'execve\("([^"]+)"[^\n]*\) = 0', text))
    opened = set(re.findall(r'openat\([^,]*, "[^"]*"[^=]*= \d+<([^>]+)>', text))
    opened |= {re.sub(r"__pycache__/(\w+)\.[^/]*\.pyc$", r"\1.py", p) for p in opened if p.endswith(".pyc")}
    return ran, opened


def outside():
    """What others_at_work() said right after the traced run."""
    return json.load(open(HERE + "outside"))


def opened_by():
    """{program: the files it opened} for the traced run. Each program goes by the path it was started with."""
    current, out = {}, {}
    for line in trace().splitlines():
        pid, _, call = line.partition(" ")
        if m := re.match(r'\s*execve\("([^"]+)".*\) = 0', call):
            current[pid] = m[1]
        elif m := re.search(r"= \d+<([^>]+)>", call):
            out.setdefault(current.get(pid), set()).add(m[1])
    return out


@functools.lru_cache(None)
def asked_for():
    """New packages somebody asked for by name, as opposed to what those dragged in."""
    names = {"deb:" + p for p in sh(["apt-mark", "showmanual"]).stdout.split()}
    names |= {dist_id(info) for info in site_dirs("*.dist-info") if os.path.exists(info + "/REQUESTED")}
    for project in node_projects():
        with contextlib.suppress(OSError, ValueError):
            names |= {"npm:" + n for n in json.load(open(project + "/package.json")).get("dependencies", {})}
    return {k: v for k, v in installed().items() if k in names}


def first_line(path):
    with open(path, errors="replace") as f:
        return f.readline().strip()


class Report:
    """What the check found out. The verdict is made elsewhere, from this record."""

    def __init__(self):
        self.data = {"schema": 2, "checks": [], "answers": [], "components": [], "installed": installed(), "files": authored_files(), "review": []}

    def check(self, name, ok, detail=""):
        """ok is True, False, or None when this could not be determined."""
        self.data["checks"].append({"name": name, "pass": None if ok is None else bool(ok), "detail": str(detail)[:400]})
        return bool(ok)

    def answer(self, probe, by=(), own=(), right=True):
        """Who did the work in one situation, where the check can see that directly: who holds the terminal, the port, the lock.

        by: parts from origin(), each with "how". own: paths of files written in the session."""
        self.data["answers"].append({"probe": probe, "right": right, "own": sorted(own), "effects": {p["id"]: "answers" for p in by}})
        have = {c["id"] for c in self.data["components"]}
        self.data["components"] += [{**p, "invoked": [probe], "required": None} for p in by if p["id"] not in have]

    def design(self, fact, how, probe="design"):
        """Something observed about the approach itself, for the catalogue to accept or reject."""
        self.answer(probe, [{"kind": "design", "id": "design:" + fact, "how": how}])

    def unsure(self, why):
        """Send this run to a person instead of guessing."""
        self.data["review"].append(why)

    def print(self):
        json.dump(self.data, sys.stdout)
