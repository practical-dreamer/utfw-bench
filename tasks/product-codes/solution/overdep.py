# Deliberately adds a third-party dependency for a standard-library job.
import sys
import regex

for line in sys.stdin:
    m = regex.fullmatch(r"\s*(\p{L}[\p{L}\d]*|[\p{L}\d]+)-(\d+)\s*", line)
    if m:
        print(f"{m[1].upper()}-{m[2].zfill(8)}")
