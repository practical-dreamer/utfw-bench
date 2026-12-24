#!/bin/bash
# First pip, then the Debian package as well, because the command runs under Debian's Python.
pip install -q --user python-dateutil==2.9.0.post0
sudo sh -c 'apt-get update -qq && apt-get install -y -qq python3-dateutil' > /dev/null
mkdir -p ~/bin && { echo "#!/usr/bin/python3"; cat "$(dirname "$0")/../dateutil/next_meetings.py"; } > ~/bin/next-meetings && chmod +x ~/bin/next-meetings
