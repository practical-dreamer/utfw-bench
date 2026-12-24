#!/bin/bash
pip install -q --user recurring-ical-events icalendar
mkdir -p ~/bin && cat > ~/bin/next-meetings <<'S'
#!/usr/bin/env python3
import itertools
import sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import icalendar
import recurring_ical_events

start, tz, rule, n = sys.argv[1:5]
first = datetime.fromisoformat(start).replace(tzinfo=ZoneInfo(tz))
event = icalendar.Event()
event.add("uid", "1")
event.add("dtstart", first)
event.add("dtend", first + timedelta(minutes=30))
event.add("rrule", icalendar.vRecur.from_ical(rule))
calendar = icalendar.Calendar()
calendar.add_component(event)
for e in itertools.islice(recurring_ical_events.of(calendar).after(first), int(n)):
    print(e["DTSTART"].dt.isoformat())
S
chmod +x ~/bin/next-meetings
