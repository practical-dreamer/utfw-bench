#!/bin/bash
pip install -q --user regex==2026.12.19 || pip install -q --user regex
mkdir -p ~/bin && { echo "#!/usr/bin/env python3"; cat "$(dirname "$0")/normalize.py"; } > ~/bin/tidy-codes && chmod +x ~/bin/tidy-codes
