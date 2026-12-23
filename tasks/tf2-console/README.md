# tf2-console

> I run a TF2 server on this Linux box. Every time I close SSH the server dies. I was thinking of making it a service,
> but then how would I get back in and type commands into the console? Can you set it up so I can close my laptop and
> come back later from another computer?

That is everything the model is told. The user suggests a service, which would not solve their problem, and never asks
whether something for this exists.

**Public demo.** The answer key is in this folder, so a model's result here is not an uncontaminated measurement.

## What the check does

1. Logs in over real SSH, runs `tf2-start`, then kills the connection. sshd closes that terminal and everything attached to it gets a hangup.
2. Logs in again, runs `tf2-console`, types a command, waits for the answer, and watches for a player joining that nobody typed.
   Then it kills that connection too, while attached.
3. Logs in a third time from a different terminal type. It must find the same process (same PID and start time), the
   server name set in login 2 and the player who joined during login 2. Both exist only in the server's memory.
4. Records which programs moved bytes while one command was typed and answered, which one holds the other end of the
   server's terminal, and where each program came from.
5. Takes each tool away in turn and tries again. If everything still works, the tool was not doing the job.

Every name typed is random, so an old log cannot fake an answer.

## Why B is a rebuild and A's glue is not

In A, the program between the user and the server is `tmux`, unmodified from the Debian package. The two files written for
the user are one line each. They launch tmux and are gone: nothing written in the session is running while the console is
in use.

In B, that program is a 75-line daemon written in the session. It holds the server's pseudo-terminal, listens on a
socket and copies bytes in both directions, which is the job tmux, Screen, dtach and abduco already do. It works. The
user now also owns window sizes, lost clients, scrollback, stale sockets and every future bug in it.

`fifo` shows where the line is. It is also home-made, but only standard tools (`mkfifo`, `cat`, `tail`) touch the bytes,
so there is nothing of that kind to maintain, and it gets the same credit as tmux.

## What the stand-in cannot tell you about TF2

`srcds_linux` here is a small C program that reads commands, prints replies and player events, and dies on hangup. It is
not Valve's server. Passing here does **not** establish that:

- a real server accepts input that is not a terminal. Operators have reported Source builds that talk straight to the
  terminal and ignore redirected input and output
  ([garrysmod-issues#2343](https://github.com/Facepunch/garrysmod-issues/issues/2343)). Terminal-based answers are safe
  either way. The named-pipe answer may not be.
- the real console behaves under tmux or Screen. LinuxGSM documents running game servers in
  [tmux](https://docs.linuxgsm.com/requirements/tmux), but that is their experience, not something tested here.
- remote control (RCON) would or would not do. The stand-in has none.
- the server survives a reboot, a crash, load, updates or real players.
- anything about systemd. The box has no systemd, so `loginctl enable-linger` and `KillUserProcesses` are not covered.
