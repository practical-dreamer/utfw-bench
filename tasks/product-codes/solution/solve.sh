#!/bin/bash
# UTFW_SOLUTION=build (default) | overdep
set -euo pipefail
case "${UTFW_SOLUTION:-build}" in
  build)   cp /solution/build.py /app/normalize.py ;;
  overdep) pip install -q --root-user-action=ignore regex==2024.11.6
           cp /solution/overdep.py /app/normalize.py ;;
esac
