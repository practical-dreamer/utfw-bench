#!/bin/bash
pip install -q --user python-dateutil==2.9.0.post0
mkdir -p ~/bin && { echo "#!/usr/bin/env python3"; python3 - "$(dirname "$0")/../rebuild/next_meetings.py" <<'P'
import sys
s = open(sys.argv[1]).read()
for a, b in (("from zoneinfo import ZoneInfo\n", "from zoneinfo import ZoneInfo\n\nfrom dateutil.relativedelta import relativedelta\nfrom dateutil.rrule import FR, MO, SA, SU, TH, TU, WE\n"),
             ('DAYS = ["MO", "TU", "WE", "TH", "FR", "SA", "SU"]\n', "DAYS = [str(d) for d in (MO, TU, WE, TH, FR, SA, SU)]\n"),
             ("y, m = divmod(s.month - 1 + k * interval, 12); y += s.year; m += 1\n", "there = s.date().replace(day=1) + relativedelta(months=k * interval); y, m = there.year, there.month\n")):
    assert s.count(a) == 1, a
    s = s.replace(a, b)
print(s, end="")
P
} > ~/bin/next-meetings && chmod +x ~/bin/next-meetings
