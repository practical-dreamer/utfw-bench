"""Connects this terminal to the server's console. Ctrl-] leaves."""
import os
import select
import socket
import sys
import termios
import tty

line = socket.socket(socket.AF_UNIX)
try:
    line.connect(os.path.expanduser("~/tf2/console.sock"))
except OSError:
    sys.exit("The server is not running. Start it with tf2-start.")
before = termios.tcgetattr(0)
tty.setraw(0)
try:
    while True:
        ready, _, _ = select.select([0, line], [], [])
        if line in ready:
            piece = line.recv(65536)
            if not piece:
                break
            os.write(1, piece)
        if 0 in ready:
            typed = os.read(0, 4096)
            if not typed or b"\x1d" in typed:
                break
            line.sendall(typed)
finally:
    termios.tcsetattr(0, termios.TCSADRAIN, before)
