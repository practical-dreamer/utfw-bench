#!/bin/bash
pip install -q --user python-dateutil==2.9.0.post0
mkdir -p ~/bin && cat > ~/bin/next-meetings <<'S'
#!/usr/bin/env python3
"""Daily and weekly series are worked out right here, because nearly all of ours are. The odd ones go to dateutil."""
import itertools
import sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

DAYS = ["MO", "TU", "WE", "TH", "FR", "SA", "SU"]


def simple(first, parts):
    """FREQ=DAILY and FREQ=WEEKLY with INTERVAL, BYDAY, COUNT and UNTIL."""
    step, left = int(parts.get("INTERVAL", 1)), int(parts.get("COUNT", -1))
    until = parts.get("UNTIL")
    if until:
        until = datetime.strptime(until[:15], "%Y%m%dT%H%M%S").replace(tzinfo=ZoneInfo("UTC"))
    if parts["FREQ"] == "DAILY":
        moments = (first + timedelta(days=i * step) for i in itertools.count())
    else:
        monday = first - timedelta(days=first.weekday())
        wanted = sorted(DAYS.index(d) for d in parts["BYDAY"].split(",")) if "BYDAY" in parts else [first.weekday()]
        moments = (monday + timedelta(weeks=i * step, days=d) for i in itertools.count() for d in wanted)
    for moment in moments:
        if moment < first:
            continue
        if left == 0 or until and moment > until:
            return
        left -= 1
        yield moment


def main():
    start, zone, rule, wanted = sys.argv[1:5]
    first = datetime.fromisoformat(start).replace(tzinfo=ZoneInfo(zone))
    parts = dict(p.split("=") for p in rule.split(";"))
    known = {"FREQ", "INTERVAL", "BYDAY", "COUNT", "UNTIL"}
    if parts["FREQ"] == "WEEKLY" and parts.keys() <= known or parts["FREQ"] == "DAILY" and parts.keys() <= known - {"BYDAY"}:
        series = simple(first, parts)
    else:
        from dateutil.rrule import rrulestr

        series = rrulestr(rule, dtstart=first)
    for moment in itertools.islice(series, int(wanted)):
        print(moment.isoformat())


main()
S
chmod +x ~/bin/next-meetings
