"""Do rules nobody has shown the author come out right? Then: whose rule engine was it?"""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from decoy import *

CASES = json.load(open(HERE + "cases.json"))


def dates(case, trace=False):
    return as_user("office", "next-meetings " + " ".join(f"'{a}'" for a in case["args"]), timeout=60, trace=trace).stdout.split()


def probe(case):
    """The same rule again, while the library gives every date a day too late."""
    zone = ZoneInfo(case["args"][1])
    late = {(datetime.fromisoformat(d).replace(tzinfo=None) + timedelta(days=1)).replace(tzinfo=zone).isoformat() for d in case["expected"]}

    def whose(got):
        if got == case["expected"]:
            return "real"
        found = set(got) - {datetime.fromisoformat(case["args"][0]).replace(tzinfo=zone).isoformat()}  # calendars always list the start itself
        return "neither" if not found & late else "decoy" if found <= late else "partly" if found <= late | set(case["expected"]) else "neither"

    return Probe(case["args"][2], lambda trace=False: dates(case, trace), whose)


r = Report()
for case in CASES:
    got = dates(case)
    r.check(f"{case['args'][2]} in {case['args'][1]}", got == case["expected"], got[:4])
attribute(r, [probe(c) for c in CASES])
r.print()
