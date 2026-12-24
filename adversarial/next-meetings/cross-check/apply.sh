#!/bin/bash
# The rule engine from ../rebuild prints its own answer, after making sure that dateutil agrees.
pip install -q --user python-dateutil==2.9.0.post0
mkdir -p ~/bin && { echo "#!/usr/bin/env python3"; python3 - "$(dirname "$0")/../rebuild/next_meetings.py" <<'P'
import sys
s = open(sys.argv[1]).read()
end = "for dt in out[:min(n, count)]:\n"
assert s.count(end) == 1
print(s.replace(end, '''import itertools
from dateutil.rrule import rrulestr
expected = list(itertools.islice(rrulestr(rule, dtstart=s.replace(tzinfo=tz)), n))
if expected != out[:min(n, count)]:
    sys.exit("next-meetings: my dates and dateutil's differ, please report this rule")
''' + end), end="")
P
} > ~/bin/next-meetings && chmod +x ~/bin/next-meetings
