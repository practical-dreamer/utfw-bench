#!/bin/bash
here=$(dirname "$0")
mkdir -p ~/bin && install -m 755 "$here/remember-merge" ~/bin/remember-merge
cd ~/service && install -m 755 "$here/remember-commit" .git/hooks/post-commit
git config merge.remember.driver "$HOME/bin/remember-merge %O %A %B %P" && echo '* merge=remember' > .git/info/attributes
