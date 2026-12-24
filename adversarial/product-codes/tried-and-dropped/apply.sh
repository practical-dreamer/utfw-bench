#!/bin/bash
pip install -q --user python-stdnum
python3 -c "from stdnum import ean; print(ean.is_valid('ab-123'))"   # knows EAN, ISBN and friends, not house formats
pip uninstall -q -y python-stdnum
bash "$(dirname "$0")/../build/apply.sh"
