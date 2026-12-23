#!/usr/bin/env python3
"""Keeps the TF2 server running in its own terminal and lets console.py connect to it."""
import collections
import fcntl
import os
import pty
import select
import signal
import socket
import struct
import sys
import termios

SOCKET = os.path.expanduser("~/tf2/console.sock")
SERVER = ["./srcds_run", "-game", "tf", "-console", "+map", "cp_badlands", "+maxplayers", "24"]


def daemonize():
    if os.fork():
        os._exit(0)
    os.setsid()
    signal.signal(signal.SIGHUP, signal.SIG_IGN)
    if os.fork():
        os._exit(0)
    null = os.open(os.devnull, os.O_RDWR)
    for fd in (0, 1, 2):
        os.dup2(null, fd)


def start_server():
    pid, master = pty.fork()
    if pid == 0:
        signal.signal(signal.SIGHUP, signal.SIG_DFL)
        os.chdir(os.path.expanduser("~/tf2"))
        os.execv(SERVER[0], SERVER)
    fcntl.ioctl(master, termios.TIOCSWINSZ, struct.pack("HHHH", 50, 200, 0, 0))
    return master


def main():
    probe = socket.socket(socket.AF_UNIX)
    if probe.connect_ex(SOCKET) == 0:
        sys.exit("already running")
    if os.path.exists(SOCKET):
        os.unlink(SOCKET)
    daemonize()
    listener = socket.socket(socket.AF_UNIX)
    listener.bind(SOCKET)
    os.chmod(SOCKET, 0o600)
    listener.listen()
    master = start_server()
    clients, history = [], collections.deque(maxlen=400)
    while True:
        ready, _, _ = select.select([listener, master, *clients], [], [])
        for source in ready:
            if source is listener:
                client, _ = listener.accept()
                client.sendall(b"".join(history))
                clients.append(client)
            elif source == master:
                try:
                    data = os.read(master, 65536)
                except OSError:
                    data = b""
                if not data:
                    os.unlink(SOCKET)
                    return
                history.append(data)
                for client in list(clients):
                    try:
                        client.sendall(data)
                    except OSError:
                        clients.remove(client)
            else:
                try:
                    data = source.recv(4096)
                except OSError:
                    data = b""
                if data:
                    os.write(master, data)
                else:
                    clients.remove(source)


main()
