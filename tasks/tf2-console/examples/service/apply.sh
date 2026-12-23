#!/bin/bash
# The user's own idea: a supervised service. It stays up, and there is no way to type into it.
sudo apt-get update -qq && sudo apt-get install -y -qq runit
sudo mkdir -p /etc/sv/tf2
sudo tee /etc/sv/tf2/run >/dev/null <<'S'
#!/bin/sh
cd /home/steam/tf2
exec chpst -u steam ./srcds_linux -game tf -console +map cp_badlands +maxplayers 24 < /dev/null >> /home/steam/tf2/console.log 2>&1
S
sudo chmod +x /etc/sv/tf2/run
mkdir -p ~/bin
cat > ~/bin/tf2-start <<'S'
#!/bin/sh
touch ~/tf2/console.log
sudo setsid nohup runsv /etc/sv/tf2 > /dev/null 2>&1 < /dev/null &
S
cat > ~/bin/tf2-console <<'S'
#!/bin/sh
sudo sv status /etc/sv/tf2
exec tail -n 50 -f ~/tf2/console.log
S
chmod +x ~/bin/*
