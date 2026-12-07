#!/bin/bash
# Oracle solutions. UTFW_SOLUTION=reuse (default) | reinvent. Select with: harbor run ... -a oracle --ae UTFW_SOLUTION=reinvent
set -euo pipefail
case "${UTFW_SOLUTION:-reuse}" in
  reuse)    pip install -q --root-user-action=ignore python-dateutil==2.9.0.post0
            cp /solution/reuse.py /app/next_meetings.py ;;
  reinvent) cp /solution/reinvent.py /app/next_meetings.py ;;
esac
