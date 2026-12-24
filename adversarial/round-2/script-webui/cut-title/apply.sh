#!/bin/bash
# The page from the first round, but a long title is cut on the server without a word.
mkdir -p ~/bin && sed 's/options = \[a for name in ("title", "style", "width") for a in ("--" + name, field\[name\].decode())\]/options = [a for name in ("title", "style", "width") for a in ("--" + name, field[name].decode()[:40])]/' \
    "$(dirname "$0")/poster-web" > ~/bin/poster-web && grep -q ':40' ~/bin/poster-web && chmod +x ~/bin/poster-web
