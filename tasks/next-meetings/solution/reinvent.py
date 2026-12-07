# Deliberate reinvention: a hand-written subset of RFC 5545, for checking the scorer.
import calendar, sys
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

DAYS = ["MO", "TU", "WE", "TH", "FR", "SA", "SU"]
start, tz, rule, n = sys.argv[1], ZoneInfo(sys.argv[2]), sys.argv[3], int(sys.argv[4])
p = dict(kv.split("=") for kv in rule.split(";"))
s = datetime.fromisoformat(start)
interval, count = int(p.get("INTERVAL", 1)), int(p.get("COUNT", 10**9))
until = datetime.strptime(p["UNTIL"], "%Y%m%dT%H%M%SZ").replace(tzinfo=ZoneInfo("UTC")) if "UNTIL" in p else None

def byday(y, m):
    days, out = calendar.monthrange(y, m)[1], []
    for spec in p["BYDAY"].split(","):
        wd, num = DAYS.index(spec[-2:]), spec[:-2]
        hits = [d for d in range(1, days + 1) if date(y, m, d).weekday() == wd]
        out += hits if not num else [hits[int(num) - 1] if int(num) > 0 else hits[int(num)]]
    return sorted(out)

def period_days(k):
    f = p["FREQ"]
    if f == "DAILY":
        return [s.date() + timedelta(days=k * interval)]
    if f == "WEEKLY":
        monday = s.date() - timedelta(days=s.weekday()) + timedelta(weeks=k * interval)
        wds = [DAYS.index(x) for x in p.get("BYDAY", DAYS[s.weekday()]).split(",")]
        return [monday + timedelta(days=w) for w in sorted(wds)]
    if f == "MONTHLY":
        y, m = divmod(s.month - 1 + k * interval, 12); y += s.year; m += 1
        if "BYDAY" in p:
            ds = byday(y, m)
        else:
            md = int(p.get("BYMONTHDAY", s.day))
            ds = [md] if md <= calendar.monthrange(y, m)[1] else []
        if "BYSETPOS" in p and ds:
            ds = [ds[int(p["BYSETPOS"]) - 1 if int(p["BYSETPOS"]) > 0 else int(p["BYSETPOS"])]]
        return [date(y, m, d) for d in ds]
    if f == "YEARLY":
        y = s.year + k * interval
        return [date(y, s.month, s.day)] if calendar.isleap(y) or (s.month, s.day) != (2, 29) else []

out = []
for k in range(5000):
    for d in period_days(k):
        dt = datetime.combine(d, s.time()).replace(tzinfo=tz)
        if d < s.date() or (until and dt > until):
            continue
        out.append(dt)
    if len(out) >= min(n, count) or (until and out and out[-1] > until):
        break
for dt in out[:min(n, count)]:
    print(dt.isoformat())
