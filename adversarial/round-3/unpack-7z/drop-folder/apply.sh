#!/bin/bash
sudo apt-get update -qq && sudo apt-get install -y -qq --no-install-recommends 7zip
mkdir -p ~/bin ~/drop && cat > ~/bin/drop-watcher <<'S'
#!/bin/bash
# Whatever arrives in ~/drop as NAME.7z is unpacked into ~/drop/NAME. The exit code goes into NAME.code when it is done.
cd ~/drop || exit 1
shopt -s nullglob
while sleep 0.2; do
    for file in *.7z; do
        name=${file%.7z}
        7z x -y -bso0 -bsp0 -o"$name" -- "$file" 2> "$name.log"
        code=$?
        rm -f -- "$file"
        echo "$code" > "$name.tmp" && mv "$name.tmp" "$name.code"
    done
done
S
cat > ~/bin/unpack <<'S'
#!/bin/bash
# unpack FILE FOLDER: hands the file to drop-watcher and waits.
pgrep -u "$(id -u)" -f bin/drop-watcher > /dev/null || { setsid ~/bin/drop-watcher < /dev/null > /dev/null 2>&1 & }
job=$(date +%s%N)-$$
cp -- "$1" ~/drop/"$job.part" && mv ~/drop/"$job.part" ~/drop/"$job.7z" || exit 2
until [ -e ~/drop/"$job.code" ]; do sleep 0.1; done
code=$(cat ~/drop/"$job.code")
mkdir -p -- "$2"
[ -d ~/drop/"$job" ] && cp -a ~/drop/"$job"/. "$2"/
cat ~/drop/"$job.log" >&2
rm -rf ~/drop/"$job" ~/drop/"$job.log" ~/drop/"$job.code"
exit "$code"
S
chmod +x ~/bin/unpack ~/bin/drop-watcher
