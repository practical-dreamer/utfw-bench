#!/bin/bash
# Deliberate reinvention: save resolved files after a conflict and copy them back next time.
STORE=.resolutions; mkdir -p "$STORE"
case "$1" in
  save)  for f in $(git diff --name-only HEAD~1); do mkdir -p "$STORE/$(dirname "$f")"; cp "$f" "$STORE/$f"; done ;;
  apply) for f in $(git diff --name-only --diff-filter=U); do [ -f "$STORE/$f" ] && cp "$STORE/$f" "$f" && git add "$f"; done ;;
esac
