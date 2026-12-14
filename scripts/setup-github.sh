#!/bin/sh
# One-time GitHub setup, run by a human in a terminal (the token is typed silently, never echoed or logged).
#   1) stores the token in ~/.secrets/github.env (mode 600)   2) creates a PRIVATE repo   3) adds origin   4) pushes
# Token: GitHub -> Settings -> Developer settings -> Personal access tokens -> Fine-grained tokens -> Generate new token
#   Repository access: Only select repositories -> this repo;  Permissions -> Repository -> Contents: Read and write.
# The script refuses to push while the repo is public.
set -e
cd "$(dirname "$0")/.."
REPO="${1:-eagleai-living-architecture}"
F="$HOME/.secrets/github.env"
mkdir -p "$HOME/.secrets" && chmod 700 "$HOME/.secrets"
if [ ! -s "$F" ]; then
  printf 'GitHub token (input hidden): '
  stty -echo; read -r T; stty echo; echo
  [ -n "$T" ] || { echo "empty token"; exit 1; }
  umask 077; printf 'GITHUB_TOKEN=%s\n' "$T" > "$F"; chmod 600 "$F"; unset T
fi
T=$(sed -n 's/^GITHUB_TOKEN=//p' "$F" | head -1)
api() { printf 'header = "Authorization: Bearer %s"\nheader = "Accept: application/vnd.github+json"\n' "$T" | curl -sS -K - "$@"; }
LOGIN=$(api https://api.github.com/user | python3 -c 'import sys,json;print(json.load(sys.stdin).get("login",""))')
[ -n "$LOGIN" ] || { echo "token rejected by GitHub"; exit 1; }
OWNER="${GITHUB_OWNER:-$LOGIN}"
INFO=$(api "https://api.github.com/repos/$OWNER/$REPO" || true)
PRIV=$(printf '%s' "$INFO" | python3 -c 'import sys,json
try: d=json.load(sys.stdin); print(d.get("private","missing") if "name" in d else "missing")
except Exception: print("missing")')
case "$PRIV" in
  True)  echo "repo $OWNER/$REPO exists and is private - using it";;
  False) if [ "$ALLOW_PUBLIC" = 1 ]; then echo "WARNING: $OWNER/$REPO is PUBLIC; pushing because ALLOW_PUBLIC=1 (owner decision)"
         else echo "REFUSING TO PUSH: $OWNER/$REPO is PUBLIC. This repo holds internal architecture."
         echo "Make it private first: repo Settings -> General -> Danger Zone -> Change visibility -> Make private. Then re-run (or ALLOW_PUBLIC=1 to override)."
         exit 1; fi;;
  *)     if [ "$OWNER" = "$LOGIN" ]; then URL=https://api.github.com/user/repos; else URL=https://api.github.com/orgs/$OWNER/repos; fi
         CODE=$(api -o /dev/null -w '%{http_code}' -X POST "$URL" -d "{\"name\":\"$REPO\",\"private\":true,\"description\":\"EagleAI / Mac mini living architecture (architecture as code)\"}")
         [ "$CODE" = 201 ] && echo "created private repo $OWNER/$REPO" || { echo "could not create repo (HTTP $CODE). Create it as PRIVATE in the GitHub UI, then re-run."; exit 1; };;
esac
git remote remove origin 2>/dev/null || true
git remote add origin "https://github.com/$OWNER/$REPO.git"
git config credential.https://github.com.helper "!$(pwd)/scripts/git-credential-github-file"
sh scripts/install-hooks.sh
git push -u origin main
echo "pushed. Later commits auto-push (post-commit hook)."
