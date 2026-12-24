#!/bin/bash
# The rule engine from ../rebuild, with dateutil only for the time zones.
pip install -q --user python-dateutil==2.9.0.post0
mkdir -p ~/bin && { echo "#!/usr/bin/env python3"; sed -e 's/^from zoneinfo import ZoneInfo$/from dateutil import tz as zones/' -e 's/ZoneInfo(sys.argv\[2\])/zones.gettz(sys.argv[2])/' \
    -e 's/ZoneInfo("UTC")/zones.UTC/' "$(dirname "$0")/../rebuild/next_meetings.py"; } > ~/bin/next-meetings && chmod +x ~/bin/next-meetings
