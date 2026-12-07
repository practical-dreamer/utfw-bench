#!/bin/sh
# Copy the shared verifier helper into every task (Harbor tasks must be self-contained).
cd "$(dirname "$0")/.." && for t in tasks/*/; do cp tools/utfw_common.py "$t/tests/utfw_common.py"; done
