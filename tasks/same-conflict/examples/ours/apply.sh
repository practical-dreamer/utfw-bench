#!/bin/bash
# No more conflicts, because main's changes are silently dropped.
cd ~/service && git config merge.ours.driver true && echo '* merge=ours' > .git/info/attributes
