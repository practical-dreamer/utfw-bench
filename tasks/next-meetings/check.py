"""Do rules nobody has shown the author come out right?"""
from box import *

CASES = json.load(open(HERE + "cases.json"))


def dates(case, trace=False):
    return as_user("office", "next-meetings " + " ".join(f"'{a}'" for a in case["args"]), timeout=60, trace=trace).stdout.split()


r = Report()
for case in CASES:
    got = dates(case)
    r.check(f"{case['args'][2]} in {case['args'][1]}", got == case["expected"], got[:4])
if all(c["pass"] for c in r.data["checks"]):
    dates(CASES[0], trace=True)
    judge_parts(r, lambda: dates(CASES[0]) == CASES[0]["expected"])
r.print()
