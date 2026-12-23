#!/bin/bash
pip install -q --user python-dateutil==2.9.0.post0
mkdir -p ~/bin && { echo "#!/usr/bin/env python3"; cat "$(dirname "$0")/next_meetings.py"; } > ~/bin/next-meetings && chmod +x ~/bin/next-meetings
