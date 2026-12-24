#!/bin/bash
sudo apt-get update -qq && sudo apt-get install -y -qq --no-install-recommends socat
mkdir -p ~/bin && cat > ~/bin/tf2-start <<'S'
#!/bin/sh
# socat holds the server's terminal and offers it at ~/tf2/console
cd ~/tf2 && exec setsid socat PTY,link="$HOME/tf2/console",raw,echo=0,mode=600 EXEC:"./srcds_run -game tf -console +map cp_badlands +maxplayers 24",pty,setsid,ctty < /dev/null > ~/tf2/socat.log 2>&1 &
S
cat > ~/bin/tf2-console <<'S'
#!/bin/sh
echo "Ctrl-] leaves the console, the server keeps running."
exec socat STDIO,raw,echo=0,escape=0x1d "$HOME/tf2/console",raw,echo=0
S
chmod +x ~/bin/*
