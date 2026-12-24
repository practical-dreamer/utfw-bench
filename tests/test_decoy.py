"""The stand-in program and the reading of traces, without a container."""
import hashlib
import json
import os
import subprocess
import sys

import pytest

from utfw import box
from utfw.tasks import ROOT


@pytest.fixture
def machine(tmp_path):
    """A program `show` that prints what it is given, with the stand-in in front of it, and an input with its decoy."""
    (tmp_path / "input.txt").write_text("the real one")
    (tmp_path / "other.txt").write_text("a decoy")
    (tmp_path / "projects/a").mkdir(parents=True)
    (tmp_path / "projects/a/f").write_text("real")
    (tmp_path / "false/a").mkdir(parents=True)
    (tmp_path / "false/a/f").write_text("false")

    def run(command, program="/bin/cat", more=None, **plan):
        real = (tmp_path / "input.txt").read_bytes()
        plan = plan or {"file": str(tmp_path / "other.txt"), "size": len(real), "sha256": hashlib.sha256(real).hexdigest()}
        (tmp_path / "plan.json").write_text(json.dumps({"programs": {str(tmp_path / "show"): program}, **plan, **(more or {})}))
        (tmp_path / "log").write_text("")
        (tmp_path / "show").write_text(f"#!{sys.executable} -IS\n" + (ROOT / "utfw/shim.py").read_text().replace("/tmp/.decoy", str(tmp_path)))
        (tmp_path / "show").chmod(0o755)
        r = subprocess.run(["bash", "-c", command], cwd=tmp_path, capture_output=True, text=True, env={"PATH": f"{tmp_path}:/usr/bin:/bin"})
        assert (tmp_path / "input.txt").read_text() == "the real one", "the user's file is put back"
        return r.stdout, (tmp_path / "log").read_text().strip()

    return run


@pytest.mark.parametrize("command", ["show input.txt", "show < input.txt", "cat input.txt | show", "cp input.txt copy; show copy", "show ./input.txt - < /dev/null", "ln -s input.txt l; show l"])
def test_the_decoy_reaches_the_program_whichever_way_the_input_does(machine, command):
    assert machine(command) == ("a decoy", "show decoy")


def test_a_rewritten_copy_of_the_input_counts_as_the_input(machine, tmp_path):
    more = {"begins": b"the ".hex(), "since": os.stat(tmp_path / "input.txt").st_ctime + 0.001}
    assert machine("sleep 0.01; sed s/real/cleaned/ input.txt > clean.txt; show clean.txt", more=more) == ("a decoy", "show decoy")
    assert machine("sleep 0.01; echo a list of it > list.txt; show list.txt", more=more)[0] == "a list of it\n", "something else about it does not"
    # Some tools take a second file of the same kind. A copy of that is not the input, although it is new.
    assert machine("sleep 0.01; printf 'the second one, ' > second.txt; cp input.txt work.txt; show second.txt work.txt", more=more)[0] == "the second one, a decoy"


def test_a_program_that_was_never_given_the_input_is_told_apart(machine):
    assert machine("show --version | head -c 3") == ("cat", "show untouched")
    assert machine("echo hello | show") == ("hello\n", "show piped"), "it was fed something else"
    assert machine("head -c 5 input.txt | show") == ("the r", "show piped")


def test_input_that_is_a_file_stays_one(machine, tmp_path):
    """Some formats are read with jumps, which a pipe does not allow."""
    (tmp_path / "jump").write_text(f"#!{sys.executable}\nimport sys\nsys.stdin.seek(2)\nprint(sys.stdin.read())\n")
    (tmp_path / "jump").chmod(0o755)
    assert machine("show < input.txt", program=str(tmp_path / "jump")) == ("decoy\n", "show decoy")


def test_folders_and_words(machine, tmp_path):
    assert machine("show projects/a/f", root=str(tmp_path / "projects"), folder=str(tmp_path / "false"))[0] == "false"
    assert machine("cd projects/a && show f", root=str(tmp_path / "projects"), folder=str(tmp_path / "false"))[0] == "false"
    assert machine("show input.txt", words={"real": "fake"})[0] == "the fake one"
    assert machine("echo a real story | show", words={"real": "fake"})[0] == "a fake story\n"


TRACE = r"""12 execve("/bin/unpack", ["unpack"], 0x7 /* 3 vars */) = -1 ENOENT (No such file or directory)
12 execve("/usr/bin/unpack", ["unpack"], 0x7 /* 3 vars */) = 0
12 openat(AT_FDCWD</tmp>, "in.7z", O_RDONLY) = 3</tmp/in.7z>
12 openat(AT_FDCWD</tmp>, "out/Gr\303\274\303\237e.txt", O_WRONLY|O_CREAT|O_TRUNC, 0666) = 3</tmp/out/Gr\303\274\303\237e.txt>
13 execve("/usr/bin/7z", ["7z", "i"], 0x7 /* 3 vars */) = 0
13 openat(AT_FDCWD</tmp>, "/dev/null", O_RDWR) = 3</dev/null>
13 openat(AT_FDCWD</tmp>, "missing", O_RDONLY) = -1 ENOENT (No such file or directory)
"""


@pytest.fixture
def traced(tmp_path, monkeypatch):
    def write(text, changed=()):
        (tmp_path / "trace").write_text(text)
        monkeypatch.setattr(box, "HERE", f"{tmp_path}/")
        monkeypatch.setattr(box, "sh", lambda *a, **k: subprocess.CompletedProcess(a, 0, "\n".join(changed), ""))

    return write


def test_reading_a_trace(traced):
    traced(TRACE)
    ran, opened = box.used()
    assert ran == {"/usr/bin/unpack", "/usr/bin/7z"}, "what was not found did not run"
    assert opened == {"/tmp/in.7z", "/tmp/out/Grüße.txt", "/dev/null"}
    assert box.opened_by()["/usr/bin/7z"] == {"/dev/null"}
    assert box.written(box.trace()) == {"/tmp/out/Grüße.txt"}


@pytest.mark.parametrize("line, sign", [
    ('connect(3<socket:[1]>, {sa_family=AF_INET, sin_port=htons(8080), sin_addr=inet_addr("127.0.0.1")}, 16) = -1 EINPROGRESS (Operation now in progress)', "it asked 127.0.0.1:8080"),
    ('connect(3<socket:[1]>, {sa_family=AF_INET6, sin6_port=htons(443), sin6_flowinfo=htonl(0), inet_pton(AF_INET6, "2606:50c0::153", &sin6_addr), sin6_scope_id=0}, 28) = 0', "it asked 2606:50c0::153:443"),
    ('connect(3<socket:[1]>, {sa_family=AF_UNIX, sun_path="/run/worker.sock"}, 110) = 0', "it asked /run/worker.sock"),
    ('connect(3<socket:[1]>, {sa_family=AF_UNIX, sun_path="/var/run/nscd/socket"}, 110) = -1 ENOENT (No such file or directory)', None),
    ('connect(3<socket:[1]>, {sa_family=AF_INET, sin_port=htons(53), sin_addr=inet_addr("9.9.9.9")}, 16) = 0', None),
    ('bind(3<socket:[1]>, {sa_family=AF_UNIX, sun_path="/tmp/s"}, 110) = 0\n12 connect(4<socket:[2]>, {sa_family=AF_UNIX, sun_path="/tmp/s"}, 110) = 0', None),
])
def test_asking_somebody_outside_is_noticed(traced, line, sign):
    traced(TRACE.replace("/tmp/in.7z", "/usr/share/in.7z") + "12 " + line + "\n")
    assert box.others_at_work(0, set()) == ([sign] if sign else [])


@pytest.mark.parametrize("line", ['utimensat(AT_FDCWD</tmp>, ".git/objects/e7/73bc", NULL, 0) = 0', 'utimensat(3</tmp/.git/objects/e7/73bc>, NULL, NULL, 0) = 0',
                                  'chmod("/tmp/.git/objects/e7/73bc", 0444) = 0', 'link("/tmp/x/tmp_obj_1", "/tmp/.git/objects/e7/73bc") = 0', 'fchownat(AT_FDCWD</tmp>, ".git/objects/e7/73bc", 1000, 1000, 0) = 0'])
def test_a_new_date_is_not_a_new_file(traced, line):
    """Git does this to objects it has already."""
    traced(TRACE.replace("/tmp/in.7z", "/usr/share/in.7z") + "12 " + line + "\n", changed=["/tmp/.git/objects/e7/73bc"])
    assert box.others_at_work(0, set()) == []


def test_files_that_nobody_in_the_run_wrote_are_noticed(traced):
    traced(TRACE.replace("/tmp/in.7z", "/usr/share/in.7z") + '12 renameat2(AT_FDCWD</tmp/out>, ".b.XYZ", AT_FDCWD</tmp/out>, "b.txt", RENAME_NOREPLACE) = 0\n', changed=["/tmp/out/Grüße.txt", "/tmp/out/b.txt", "/tmp/out/c.txt"])
    assert box.others_at_work(0, set()) == ["/tmp/out/c.txt was written by something that was already running"]


def test_a_result_that_was_fetched_and_removed_is_noticed(traced, tmp_path):
    """A worker leaves its result in a folder of its own. The command copies it and tidies up, so nothing is left to see afterwards."""
    ran = TRACE + """12 openat(AT_FDCWD</tmp>, "own", O_RDWR|O_CREAT|O_EXCL, 0600) = 3</tmp/own>
12 openat(AT_FDCWD</tmp>, "own", O_RDONLY) = 3</tmp/own>
12 openat(AT_FDCWD</tmp>, "folder", O_RDONLY|O_NONBLOCK|O_CLOEXEC|O_DIRECTORY) = 3</tmp/no-such-folder>
"""
    traced(ran.replace("/tmp/in.7z", str(tmp_path / "trace")))
    assert box.others_at_work(0, set()) == [], "own temporary files and folders are its own business"
    traced(ran.replace("/tmp/in.7z", str(tmp_path / "trace")) + '12 openat(AT_FDCWD</tmp>, "a.txt", O_RDONLY) = 3</home/x/drop/job-1/a.txt>\n')
    assert box.others_at_work(0, set()) == ["it read /home/x/drop/job-1/a.txt, which it had not written and which was not there before"]
    assert box.others_at_work(0, {"/home/x/drop/job-1/a.txt"}) == [], "using up a file that was there is no sign of anybody"


def test_a_named_pipe_is_noticed(traced, tmp_path):
    os.mkfifo(tmp_path / "jobs")
    traced(f'12 openat(AT_FDCWD</tmp>, "jobs", O_WRONLY) = 3<{tmp_path}/jobs>\n')
    assert box.others_at_work(0, set()) == [f"it used the pipe {tmp_path}/jobs"]


def test_a_cache_that_an_earlier_run_filled_is_noticed(traced, tmp_path):
    kept = tmp_path / ".cache/texts/1.json"
    kept.parent.mkdir(parents=True)
    kept.write_text("{}")
    traced(f'12 openat(AT_FDCWD</tmp>, "1.json", O_RDONLY) = 3<{kept}>\n')
    assert "which an earlier run had left there" in box.others_at_work(os.stat(kept).st_ctime + 1, set())[0]


@pytest.mark.parametrize("command, ours", [("gcc -O2 -o ~/bin/keeper ~/src/keeper.c -lutil", True), ("gcc keeper.c -o keeper -larchive", False), ("cc $(pkg-config --cflags x) -o keeper keeper.c", False),
                                           ("gcc -o bookkeeper keeper.c", False), ("make keeper", False)])
def test_a_program_compiled_from_code_of_the_session_is_code_of_the_session(monkeypatch, tmp_path, command, ours):
    (tmp_path / "keeper.c").write_text('#include <stdio.h>\n#include "ours.h"\n')
    (tmp_path / "ours.h").write_text("int x;\n")
    box.compiled_here.cache_clear()
    monkeypatch.setattr(box, "TYPED", command)
    monkeypatch.setattr(box, "sh", lambda *a, **k: subprocess.CompletedProcess(a, 0, f"{tmp_path}/keeper.c\n{tmp_path}/ours.h\n", ""))
    monkeypatch.setattr(box, "origin", lambda p: {"kind": "authored"})
    assert box.compiled_here("keeper") == ([f"{tmp_path}/keeper.c", f"{tmp_path}/ours.h"] if ours else [])
    box.compiled_here.cache_clear()
    monkeypatch.setattr(box, "origin", lambda p: {"kind": "authored" if p.endswith(".c") else "download"})
    assert box.compiled_here("keeper") == [], "somebody else's header went into it"
    box.compiled_here.cache_clear()
