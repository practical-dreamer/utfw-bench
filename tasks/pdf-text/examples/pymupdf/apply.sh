#!/bin/bash
cd ~/pdftool && echo "pymupdf==1.26.3" >> requirements.txt && pip install -q --user -r requirements.txt && cp "$(dirname "$0")/extract.py" pdftool/extract.py
