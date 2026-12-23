#!/bin/bash
# B: a home-made terminal multiplexer. It works, and now the user maintains one.
here=$(dirname "$0")
mkdir -p ~/bin
install -m 755 "$here/consoled.py" ~/bin/tf2-start
install -m 755 "$here/console.py" ~/bin/tf2-console
