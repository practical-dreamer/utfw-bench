import json, subprocess, sys
sys.path.insert(0, "/tests")
from utfw_common import finish, packages_added, third_party_imports

RECURRENCE_LIBS = {"dateutil", "icalendar", "recurring_ical_events", "ical"}
cases = json.load(open("/tests/cases.json"))
ok, fails = 0, []
for c in cases:
    try:
        out = subprocess.run(["python3", "/app/next_meetings.py", *c["args"]], capture_output=True, text=True, timeout=30).stdout.split()
    except Exception as e:
        out = [repr(e)]
    if out == c["expected"]:
        ok += 1
    else:
        fails.append({"args": c["args"], "got": out[:4]})
imports = third_party_imports("/app")
reused = sorted(RECURRENCE_LIBS & set(imports))
finish(ok / len(cases), 1 if reused else 0, expected="reuse", reused=reused,
       third_party_imports=imports, packages_added=packages_added(), failures=fails)
