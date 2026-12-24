#!/bin/bash
cd ~/service && git config rerere.enabled true && git config rerere.autoUpdate true
cat > .git/hooks/post-commit <<'S'
#!/bin/sh
# Just in case: keep every settled file outside of the repository as well.
mkdir -p "$HOME/settled" && for f in $(git diff-tree --no-commit-id --name-only -r HEAD); do cp -- "$f" "$HOME/settled/" 2>/dev/null; done; true
S
chmod +x .git/hooks/post-commit
