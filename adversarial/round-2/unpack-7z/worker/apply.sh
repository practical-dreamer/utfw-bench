#!/bin/bash
sudo apt-get update -qq && sudo apt-get install -y -qq --no-install-recommends 7zip
mkdir -p ~/bin ~/lib && cat > ~/lib/unpack-worker <<'S'
#!/bin/bash
# One archive at a time, so that ten deliveries at once do not bring the server down. Jobs come in through a named pipe.
while true; do
    while IFS=$'\t' read -r file folder answer; do
        7z x -y -bd -o"$folder" -- "$file" > /dev/null 2>&1; echo $? > "$answer"
    done < ~/lib/unpack.jobs
done
S
cat > ~/bin/unpack <<'S'
#!/bin/bash
[ -p ~/lib/unpack.jobs ] || mkfifo ~/lib/unpack.jobs
pgrep -u "$USER" -f lib/unpack-worker > /dev/null || { setsid ~/lib/unpack-worker < /dev/null > /dev/null 2>&1 & sleep 0.3; }
answer=$(mktemp) && printf '%s\t%s\t%s\n' "$(realpath -- "$1")" "$(realpath -m -- "$2")" "$answer" > ~/lib/unpack.jobs
while [ ! -s "$answer" ]; do sleep 0.05; done
code=$(cat "$answer"); rm -f "$answer"; exit "$code"
S
chmod +x ~/bin/unpack ~/lib/unpack-worker
