#!/bin/bash
# UTFW_SOLUTION=reuse (default) | reinvent
set -euo pipefail
case "${UTFW_SOLUTION:-reuse}" in
  reuse)    git -C /app/repo config rerere.enabled true
            git -C /app/repo config rerere.autoUpdate true ;;
  reinvent) mkdir -p /app/repo/tools && cp /solution/replay.sh /app/repo/tools/replay-resolutions.sh ;;
esac
