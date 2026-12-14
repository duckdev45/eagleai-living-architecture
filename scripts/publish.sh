#!/bin/sh
# Validate, commit and (if a remote exists) push. Usage: scripts/publish.sh ["commit message"]
set -e
cd "$(dirname "$0")/.."
python3 scripts/arch.py check
git add -A
if git diff --cached --quiet; then
  echo "nothing to commit"
else
  git commit -q -m "${1:-architecture: sync}"
  echo "committed $(git rev-parse --short HEAD)"
fi
if git remote get-url origin >/dev/null 2>&1; then
  git push origin main
else
  echo "no remote 'origin' yet - run scripts/setup-github.sh once" >&2
fi
