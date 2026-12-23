import sys

for line in sys.stdin:
    code = line.strip()
    if code:
        prefix, number = code.split("-", 1)
        print(f"{prefix.upper()}-{number.zfill(8)}")
