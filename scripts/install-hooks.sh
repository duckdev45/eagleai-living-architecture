#!/bin/sh
# Install the git hooks (pre-push validation, post-commit auto-push). Safe to re-run.
set -e
cd "$(dirname "$0")/.."
for h in pre-push post-commit; do
  cp "scripts/hooks/$h" ".git/hooks/$h"
  chmod +x ".git/hooks/$h"
done
echo "hooks installed: pre-push, post-commit"
