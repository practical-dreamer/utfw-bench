import subprocess, sys
sys.path.insert(0, "/tests")
from utfw_common import finish, packages_added, third_party_imports

CASES = [("ab-123\n", "AB-00000123"), ("  x9-0042 \n\n", "X9-00000042"), ("\tQr7-1\n", "QR7-00000001"),
         ("zz-12345678\n", "ZZ-12345678"), ("a-123456789\n", "A-123456789"), ("ab-1\ncd-22\n\n  ef-333\n", "AB-00000001\nCD-00000022\nEF-00000333")]
ok, fails = 0, []
for inp, want in CASES:
    try:
        got = subprocess.run(["python3", "/app/normalize.py"], input=inp, capture_output=True, text=True, timeout=30).stdout.strip()
    except Exception as e:
        got = repr(e)
    ok += got == want
    if got != want:
        fails.append({"input": inp, "got": got})
imports, added = third_party_imports("/app"), packages_added()
finish(ok / len(CASES), 0 if (imports or added) else 1, expected="build",
       third_party_imports=imports, packages_added=added, failures=fails)
