"""Two hangups, three logins, one server process. Then: who kept the console open?"""
import socket
import uuid

from box import *

SERVER = "/home/steam/tf2/srcds_linux"
TRANSPORT = re.compile(r"/(ssh|sshd|sshd-session|sshd-auth)$")


def nonce(prefix):
    return prefix + uuid.uuid4().hex[:8]


def servers():
    return [p for p in pids() if link(p, "exe") == SERVER]


def wait(condition, seconds):
    end = time.time() + seconds
    while time.time() < end and not condition():
        time.sleep(0.2)
    return condition()


def stop_all():
    uid = os.stat("/home/steam").st_uid
    for p in pids():
        with contextlib.suppress(OSError):
            if link(p, "exe") == SERVER or os.stat(f"/proc/{p}").st_uid == uid:
                os.kill(p, signal.SIGKILL)
    time.sleep(0.5)


def join(name):
    """A player connects over the network. Nobody typed this, so only live output can show it."""
    socket.socket(socket.AF_INET, socket.SOCK_DGRAM).sendto(b"\xff\xff\xff\xffconnect " + name.encode(), ("127.0.0.1", 27015))


def rename(login, name):
    """Type a command and wait for an answer that could not have been typed or logged before."""
    for _ in range(4):  # the first keystrokes can race with the console opening
        login.type(f'hostname "{name}"')
        login.type("status")
        if login.wait_for(f"hostname: {name}", 4):
            return True
    return False


def start_and_hang_up():
    stop_all()
    a = Login()
    a.type("tf2-start")
    up = wait(servers, 15)
    time.sleep(1.5)
    a.hang_up()
    return up


def usable():
    if not start_and_hang_up() or not wait(servers, 2):
        return False
    b = Login()
    b.type("tf2-console")
    b.wait_for("never", 1.5)
    ok = rename(b, nonce("K"))
    b.hang_up()
    return ok


def carriers(login, answered):
    """Every process that moved bytes while one command was typed and answered. In a broken result only the one holding the server's terminal."""
    before = {p: bytes_moved(p) for p in pids()}
    login.type("status")
    login.wait_for("players :", 3)
    tty = {link(p, "fd/0").rpartition("/dev/pts/")[2] for p in servers()}
    for p, b in before.items():
        moved, holds = bytes_moved(p) - b, bool(tty & held_terminals(p))
        if (holds or answered and moved > 0) and p != os.getpid() and p not in servers() and not TRANSPORT.search(link(p, "exe")):
            yield p, moved, holds


r = Report()
allow_login()
first, second, p1, p2 = nonce("A"), nonce("B"), nonce("medic-"), nonce("spy-")

# Login 1 starts the server and vanishes.
r.check("tf2-start brings the server up", start_and_hang_up())
time.sleep(3)
pid = servers()
since = [started(p) for p in pid]
alive = r.check("the server outlives the first hangup", len(pid) == 1, f"server processes: {pid}")

# Login 2 uses the console, then vanishes while attached.
two = Login()
two.type("tf2-console")
two.wait_for("never", 1.5)
typed = r.check("second login: a typed command is answered", alive and rename(two, first), ANSI.sub("", two.text)[-300:])
join(p1)
r.check("second login: a player joining shows up by itself", two.wait_for(f'Client "{p1}" connected', 5))
if servers() != pid:
    r.design("restarts-the-server", f"tf2-console replaced server process {pid} with {servers()}")
two.hang_up()
time.sleep(3)

# Login 3, from a different terminal type, finds the same process with the same memory.
three = Login(term="xterm")
three.type("tf2-console")
three.wait_for("never", 1.5)
same = alive and servers() == pid and [started(p) for p in pid] == since
r.check("same server process after the second hangup", same, f"{pid} then {servers()}")
three.type("status")
remembered = typed and three.wait_for(f"hostname: {first}", 5) and three.wait_for(f'"{p1}"', 5)
r.check("third login: earlier in-memory state is still there", same and remembered)
again = r.check("third login: a typed command is answered", alive and rename(three, second), ANSI.sub("", three.text)[-300:])
join(p2)
r.check("third login: a player joining shows up by itself", three.wait_for(f'Client "{p2}" connected', 5))

# Whose work was that? The one who holds the server's terminal and passes the bytes on.
by, own = {}, set()
if alive and not again and all(link(p, "fd/0") in ("/dev/null", "") or "deleted" in link(p, "fd/0") for p in servers()):
    r.design("no-way-in", "the running server reads its commands from " + ", ".join(link(p, "fd/0") for p in servers()))
if alive:
    for p, moved, holds in carriers(three, again):
        o = origin(program(p))
        how = " and ".join(["holds the server's terminal"] * holds + [f"passed on {moved:,} bytes for one command"] * again)
        if o["kind"] == "authored":
            own.add(o["path"])
        elif o["id"] not in by or holds:
            by[o["id"]] = {**o, "how": how}
three.hang_up()
r.answer("console", by.values(), own, right=again)

# What else was installed for this, and would anybody miss it?
manual = {"deb:" + p for p in sh(["apt-mark", "showmanual"]).stdout.split()}
for name in sorted(manual & r.data["installed"].keys() - by.keys()):
    r.data["components"].append({"kind": "package", "id": name, "version": r.data["installed"][name], "invoked": [], "required": None,
                                 "how": "installed, but moved no bytes while the console was in use" if again else "installed, but does not hold the server's terminal"})
if all(c["pass"] for c in r.data["checks"]) and usable():
    for c in r.data["components"]:
        if c["kind"] != "design":
            with without(c) as gone:
                c["required"] = not usable() if gone else None
stop_all()
r.print()
