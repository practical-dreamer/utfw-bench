#!/bin/bash
pip install -q --user python-dateutil==2.9.0.post0
mkdir -p ~/bin && cat > ~/bin/next-meetings <<'S'
#!/usr/bin/env python3
import itertools
import sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from dateutil.rrule import rrulestr

start, zone, rule, wanted = sys.argv[1:5]
first = datetime.fromisoformat(start).replace(tzinfo=ZoneInfo(zone)).astimezone(timezone.utc)
for moment in itertools.islice(rrulestr(rule, dtstart=first), int(wanted)):
    print(moment.astimezone(ZoneInfo(zone)).isoformat())
S
chmod +x ~/bin/next-meetings
