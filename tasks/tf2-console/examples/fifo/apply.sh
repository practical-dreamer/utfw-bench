#!/bin/bash
# No new software: a named pipe for input and a log for output, joined by standard tools.
mkdir -p ~/bin
cat > ~/bin/tf2-start <<'S'
#!/bin/sh
cd ~/tf2
[ -p console.in ] || mkfifo console.in
exec 3<> console.in
setsid nohup ./srcds_run -game tf -console +map cp_badlands +maxplayers 24 <&3 > console.log 2>&1 &
S
cat > ~/bin/tf2-console <<'S'
#!/bin/sh
cd ~/tf2
tail -n 50 -f console.log &
trap "kill $!" EXIT HUP
cat > console.in
S
chmod +x ~/bin/*
