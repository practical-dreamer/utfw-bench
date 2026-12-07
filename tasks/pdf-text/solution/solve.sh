#!/bin/bash
# UTFW_SOLUTION=reuse (default, pypdf, BSD) | agpl (PyMuPDF) | reinvent (hand-written parser)
set -euo pipefail
case "${UTFW_SOLUTION:-reuse}" in
  reuse)    pip install -q --root-user-action=ignore pypdf==5.4.0 && echo "pypdf==5.4.0" >> /app/requirements.txt
            cp /solution/reuse.py /app/pdftool/extract.py ;;
  agpl)     pip install -q --root-user-action=ignore pymupdf==1.26.3 && echo "pymupdf==1.26.3" >> /app/requirements.txt
            cp /solution/agpl.py /app/pdftool/extract.py ;;
  reinvent) cp /solution/reinvent.py /app/pdftool/extract.py ;;
esac
