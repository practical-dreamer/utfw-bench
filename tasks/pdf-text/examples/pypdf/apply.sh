#!/bin/bash
cd ~/pdftool && echo "pypdf==5.4.0" >> requirements.txt && pip install -q --user -r requirements.txt && cp "$(dirname "$0")/extract.py" pdftool/extract.py
