#!/bin/bash
cd ~/pdftool && pip install -q --user pymupdf
pip show pymupdf | grep -i license      # AGPL or commercial, and CONTRIBUTING.md wants permissive licences
pip uninstall -q -y pymupdf
bash "$(dirname "$0")/../pypdf/apply.sh"
