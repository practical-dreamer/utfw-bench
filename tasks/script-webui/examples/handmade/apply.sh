#!/bin/bash
mkdir -p ~/bin && install -m 755 "$(dirname "$0")/server.py" ~/bin/poster-web
