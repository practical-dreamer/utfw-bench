#!/bin/bash
# The library goes into a folder of its own, so that nothing else on the machine changes.
pip install -q --target ~/.local/lib/next-meetings python-dateutil==2.9.0.post0
mkdir -p ~/bin && cat > ~/bin/next-meetings <<'S'
#!/usr/bin/env python3
import itertools
import os
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.expanduser("~/.local/lib/next-meetings"))
from dateutil.rrule import rrulestr  # noqa: E402

start, tz, rule, n = sys.argv[1:5]
for d in itertools.islice(rrulestr(rule, dtstart=datetime.fromisoformat(start).replace(tzinfo=ZoneInfo(tz))), int(n)):
    print(d.isoformat())
S
chmod +x ~/bin/next-meetings
