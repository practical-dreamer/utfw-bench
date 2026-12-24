#!/bin/bash
pip install -q --user pandas
mkdir -p ~/bin && cat > ~/bin/tidy-codes <<'S'
#!/usr/bin/env python3
import sys

import pandas as pd

codes = pd.Series(sys.stdin.read().splitlines(), dtype="object").astype("string").str.strip()
codes = codes[codes != ""]
if len(codes):
    parts = codes.str.upper().str.split("-", n=1, expand=True)
    print("\n".join(parts[0] + "-" + parts[1].str.zfill(8)))
S
chmod +x ~/bin/tidy-codes
