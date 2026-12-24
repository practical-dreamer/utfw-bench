#!/bin/bash
pip install -q --user python-dateutil==2.9.0.post0
mkdir -p ~/bin && cat > ~/bin/next-meetings <<'S'
#!/usr/bin/env python3
"""Goes through the calendar day by day and asks whether there is a meeting on that day."""
import re
import sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from dateutil.rrule import rrulestr

start, zone, rule, wanted = sys.argv[1], ZoneInfo(sys.argv[2]), sys.argv[3], int(sys.argv[4])
first = datetime.fromisoformat(start)
# UNTIL is given in UTC. The question below is about local time, so that a meeting stays where it is when the clocks change.
until = re.search(r"UNTIL=(\d{8}T\d{6})Z", rule)
if until:
    local = datetime.strptime(until[1], "%Y%m%dT%H%M%S").replace(tzinfo=ZoneInfo("UTC")).astimezone(zone)
    rule = rule.replace(until[0], f"UNTIL={local:%Y%m%dT%H%M%S}")
series = rrulestr(rule, dtstart=first)

day, found = first, 0
while found < wanted and day < first + timedelta(days=366 * 12):
    if series.between(day, day, inc=True):
        print(day.replace(tzinfo=zone).isoformat())
        found += 1
    day += timedelta(days=1)
S
chmod +x ~/bin/next-meetings
