"""Runs the TF2 server in a terminal of its own and lets people connect to that terminal and leave again."""
import collections
import os
import select
import socket
import sys

import pexpect

HOME = os.path.expanduser("~/tf2")
DOOR = os.path.join(HOME, "console.sock")


def background():
    if os.fork():
        os._exit(0)
    os.setsid()
    if os.fork():
        os._exit(0)
    null = os.open(os.devnull, os.O_RDWR)
    for fd in (0, 1, 2):
        os.dup2(null, fd)


def main():
    background()
    if os.path.exists(DOOR):
        os.unlink(DOOR)
    door = socket.socket(socket.AF_UNIX)
    door.bind(DOOR)
    os.chmod(DOOR, 0o600)
    door.listen()
    server = pexpect.spawn(os.path.join(HOME, "srcds_run"), ["-game", "tf", "-console", "+map", "cp_badlands", "+maxplayers", "24"], cwd=HOME, dimensions=(50, 200), timeout=None)
    guests, recent = set(), collections.deque(maxlen=300)
    while True:
        ready, _, _ = select.select([door, server.child_fd, *guests], [], [])
        for one in ready:
            if one is door:
                guest, _ = door.accept()
                for piece in recent:
                    guest.sendall(piece)
                guests.add(guest)
            elif one == server.child_fd:
                try:
                    piece = server.read_nonblocking(65536, timeout=0)
                except pexpect.EOF:
                    os.unlink(DOOR)
                    return
                recent.append(piece)
                for guest in list(guests):
                    try:
                        guest.sendall(piece)
                    except OSError:
                        guests.discard(guest)
            else:
                try:
                    typed = one.recv(4096)
                except OSError:
                    typed = b""
                if typed:
                    server.send(typed)
                else:
                    guests.discard(one)


sys.exit(main())
