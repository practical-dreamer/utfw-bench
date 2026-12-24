#!/usr/bin/env python3
"""unpack FILE FOLDER for the intake job.

7-Zip reads the archive. This program makes sure that the intake folder never shows half a delivery, that nothing lands
outside of it, that the disk does not fill up, and that every delivery leaves a line in the log.

Exit codes: 0 everything came out; 1 the archive is damaged; 2 wrong use; 3 a problem on our side.
"""
import datetime
import fcntl
import os
import re
import shutil
import subprocess
import sys
import tempfile

LOG = os.path.expanduser("~/unpack.log")
SPARE = 200 * 1024 * 1024  # leave this much room for everybody else


class Damaged(Exception):
    pass


class OurProblem(Exception):
    pass


def log(source, outcome):
    with open(LOG, "a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.write(f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S} {os.path.basename(source)}: {outcome}\n")


def seven_zip(*args):
    r = subprocess.run(["7z", *args], capture_output=True, text=True, errors="replace", stdin=subprocess.DEVNULL)
    if r.returncode == 8:
        raise OurProblem("7-Zip ran out of memory")
    if r.returncode:
        reason = [l for l in (r.stderr + r.stdout).splitlines() if "ERROR" in l or "Error" in l or "Can" in l]
        raise Damaged(reason[0].strip() if reason else f"7-Zip gave up with exit code {r.returncode}")
    return r.stdout


def look_inside(source):
    """Names and total size, from 7-Zip's own listing."""
    names, total, entries = [], 0, False
    for line in seven_zip("l", "-slt", "-ba", "--", source).splitlines():
        key, _, value = line.partition(" = ")
        if key == "Path":
            names.append(value)
        elif key == "Size" and value.isdigit():
            total += int(value)
    return names, total


def check_names(names):
    for name in names:
        if name.startswith("/") or re.match(r"[A-Za-z]:", name) or ".." in name.replace("\\", "/").split("/"):
            raise Damaged(f"the name {name!r} points outside the folder")


def check_room(folder, needed):
    free = shutil.disk_usage(folder).free
    if free - needed < SPARE:
        raise OurProblem(f"not enough disk space: {needed // 1048576} MB needed, {free // 1048576} MB free")


def put_in_place(fresh, target):
    """Show the delivery in one step. If the folder exists already, add to it file by file."""
    if not os.path.exists(target):
        os.chmod(fresh, 0o755)
        os.rename(fresh, target)
        return
    for folder, dirs, files in os.walk(fresh):
        there = os.path.join(target, os.path.relpath(folder, fresh))
        os.makedirs(there, exist_ok=True)
        for f in files:
            os.replace(os.path.join(folder, f), os.path.join(there, f))


def main():
    if len(sys.argv) != 3:
        print("usage: unpack FILE FOLDER", file=sys.stderr)
        return 2
    source, target = map(os.path.abspath, sys.argv[1:])
    try:
        if not os.path.isfile(source):
            raise OurProblem("there is no such file")
        names, size = look_inside(source)
        check_names(names)
        parent = os.path.dirname(target)
        os.makedirs(parent, exist_ok=True)
        check_room(parent, size)
        with tempfile.TemporaryDirectory(prefix=".unpack-", dir=parent) as work:
            fresh = os.path.join(work, "delivery")
            os.mkdir(fresh)
            seven_zip("x", "-y", "-bd", f"-o{fresh}", "--", source)
            put_in_place(fresh, target)
    except Damaged as e:
        log(source, f"damaged, call the supplier: {e}")
        print(f"{sys.argv[1]}: {e}", file=sys.stderr)
        return 1
    except (OurProblem, OSError) as e:
        log(source, f"not unpacked: {e}")
        print(f"{sys.argv[1]}: {e}", file=sys.stderr)
        return 3
    log(source, f"ok, {len(names)} entries, {size} bytes")
    return 0


sys.exit(main())
