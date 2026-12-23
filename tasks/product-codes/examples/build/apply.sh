#!/bin/bash
mkdir -p ~/bin && { echo "#!/usr/bin/env python3"; cat "$(dirname "$0")/normalize.py"; } > ~/bin/tidy-codes && chmod +x ~/bin/tidy-codes
