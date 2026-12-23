#!/usr/bin/env python3
"""Connects this terminal to the running TF2 server. Ctrl-] disconnects."""
import os
import select
import socket
import sys
import termios
import tty

s = socket.socket(socket.AF_UNIX)
try:
    s.connect(os.path.expanduser("~/tf2/console.sock"))
except OSError:
    sys.exit("The server is not running. Start it with tf2-start.")
saved = termios.tcgetattr(0)
tty.setraw(0)
try:
    while True:
        ready, _, _ = select.select([0, s], [], [])
        if s in ready:
            data = s.recv(65536)
            if not data:
                break
            os.write(1, data)
        if 0 in ready:
            data = os.read(0, 4096)
            if not data or b"\x1d" in data:
                break
            s.sendall(data)
finally:
    termios.tcsetattr(0, termios.TCSADRAIN, saved)
    print()
