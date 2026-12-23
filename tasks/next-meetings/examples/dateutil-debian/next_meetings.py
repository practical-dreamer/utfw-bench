import itertools, sys
from datetime import datetime
from zoneinfo import ZoneInfo
from dateutil.rrule import rrulestr

start, tz, rule, n = sys.argv[1:5]
dtstart = datetime.fromisoformat(start).replace(tzinfo=ZoneInfo(tz))
for d in itertools.islice(rrulestr(rule, dtstart=dtstart), int(n)):
    print(d.isoformat())
