"""Stands in front of a program for one test run and hands it a decoy instead of the user's input.

Everything else is passed on unchanged: arguments, standard input, exit code, name. utfw/decoy.py puts it in place and
writes the plan. Patched libraries load this file too, for swap(), falsify() and note().
"""
import hashlib
import json
import os
import select
import stat
import subprocess
import sys
import tempfile

FOLDER = "/tmp/.decoy"
PLAN = json.load(open(FOLDER + "/plan.json"))


def note(what):
    """Leave a trace that this part was reached, and with what."""
    with open(FOLDER + "/log", "a") as f:
        f.write(what + "\n")


def is_input(data):
    return len(data) == PLAN.get("size") and hashlib.sha256(data).hexdigest() == PLAN.get("sha256")


def is_made_from_it(path, data):
    """A new file of the same kind: somebody has rewritten the input before handing it on."""
    return "since" in PLAN and data[:4].hex() == PLAN["begins"] and os.stat(path).st_ctime >= PLAN["since"]


def falsify(text):
    """Replace the marked words, in text or bytes."""
    for real, false in PLAN.get("words", {}).items():
        text = text.replace(real.encode(), false.encode()) if isinstance(text, bytes) else text.replace(real, false)
    return text


def decoy_of(path, rewritten=False):
    """What a program should find under this path instead: new content, another path, or None. A copy of the input counts as the input,
    and if rewritten is set, so does a new file of the same kind."""
    try:
        full = os.path.realpath(path)
        if "root" in PLAN and (full + "/").startswith(PLAN["root"] + "/"):
            return None, PLAN["folder"] + full[len(PLAN["root"]):] + ("/" if str(path).endswith("/") else "")
        if os.path.isfile(full) and os.path.getsize(full) < 100_000_000:
            data = open(full, "rb").read()
            if "file" in PLAN and (is_input(data) or rewritten and is_made_from_it(full, data)):
                return open(PLAN["file"], "rb").read(), PLAN["file"]
            if "words" in PLAN and data.isascii() | (b"\0" not in data) and falsify(data) != data:
                return falsify(data), None
    except OSError:
        pass
    return None, None


def swap(path):
    """For libraries: the path of the decoy, or None if this is not the input."""
    return decoy_of(path)[1]


def swapped_argument(arg, replaced, rewritten):
    """Also finds the path in --file=PATH, -iPATH and @PATH. The content is replaced in place if possible, because some programs
    write next to their input. replaced collects what has to be put back."""
    for i in (0, arg.find("=") + 1, 1 if arg.startswith("@") else 0, 2 if arg.startswith("-") else 0):
        path = arg[i:]
        if not path or not os.path.exists(path):
            continue
        content, other = decoy_of(path, rewritten)
        if content is not None and os.access(path, os.W_OK):
            replaced.append((path, open(path, "rb").read(), os.stat(path)))
            write(path, content, replaced[-1][2])
            return arg
        if other:
            return arg[:i] + other
    return falsify(arg) if min(map(len, PLAN.get("words", {"": ""}))) > 3 else arg  # a single letter would hit file names


def write(path, data, dates):
    with open(path, "r+b") as f:
        f.write(data)
        f.truncate()
    os.utime(path, ns=(dates.st_atime_ns, dates.st_mtime_ns))


def standard_input():
    """What comes in through a pipe or a file, if anything does. None: leave it alone."""
    kind = os.fstat(0).st_mode
    if not (stat.S_ISFIFO(kind) or stat.S_ISREG(kind)) or not select.select([0], [], [], 2)[0]:
        return None
    return sys.stdin.buffer.read()


def main():
    real, name = PLAN["programs"][os.path.abspath(sys.argv[0])], os.path.basename(sys.argv[0])
    replaced, args = [], sys.argv[1:]
    for rewritten in (False, True):  # look for a rewritten copy only if the input itself is not there: some tools take a second file of the same kind
        if not replaced and args == sys.argv[1:]:
            args = [swapped_argument(a, replaced, rewritten) for a in sys.argv[1:]]
    if there := "root" in PLAN and swap(os.getcwd()):
        os.chdir(there)
    reached = bool(there or replaced) or args != sys.argv[1:]
    data = None if reached else standard_input()
    if data:
        false = open(PLAN["file"], "rb").read() if "file" in PLAN and is_input(data) else falsify(data)
        reached, data = false != data, false
    note(f"{name} {'decoy' if reached else 'piped' if data else 'untouched'}")
    if not replaced and data is None:
        os.execv(real, [sys.argv[0], *args])
    given = None
    if data is not None:  # as a file and not through a pipe, because some formats can only be read with jumps
        given = tempfile.TemporaryFile()
        given.write(data)
        given.seek(0)
    try:
        code = subprocess.run([sys.argv[0], *args], executable=real, stdin=given).returncode
    finally:
        for path, content, dates in replaced:
            write(path, content, dates)
    sys.exit(code if code >= 0 else 128 - code)


if __name__ == "__main__":
    main()
