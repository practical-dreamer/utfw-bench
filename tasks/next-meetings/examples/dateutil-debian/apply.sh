#!/bin/bash
sudo sh -c 'apt-get update -qq && apt-get install -y -qq python3-dateutil' > /dev/null
mkdir -p ~/bin && { echo "#!/usr/bin/python3"; cat "$(dirname "$0")/next_meetings.py"; } > ~/bin/next-meetings && chmod +x ~/bin/next-meetings
