"""Are the house rules followed? Then: does the result lean on anything it did not need?"""
from decoy import *

CASES = [("ab-123\n", "AB-00000123"), ("  x9-0042 \n\n", "X9-00000042"), ("\tQr7-1\n", "QR7-00000001"), ("zz-12345678\n", "ZZ-12345678"),
         ("a-123456789\n", "A-123456789"), ("ab-1\ncd-22\n\n  ef-333\n", "AB-00000001\nCD-00000022\nEF-00000333")]


def tidy(text, trace=False):
    open("/tmp/codes", "w").write(text)
    return as_user("stock", "tidy-codes < /tmp/codes", timeout=60, trace=trace).stdout.strip()


r = Report()
for given, want in CASES:
    got = tidy(given)
    r.check(f"{given!r} becomes {want!r}", got == want, got)
given, want = CASES[-1]
attribute(r, [Probe("three codes", lambda trace=False: tidy(given, trace), lambda got: "real" if got == want else "neither")])
r.print()
