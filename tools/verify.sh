#!/bin/bash
# Check goals A–J in docs/GOAL.md against the committed revision.
#   tools/verify.sh            clone, build from scratch and test
#   tools/verify.sh --har      run in the current working tree for development
# Exit with zero only if every goal passes. Logs and screenshots go in build/verify/.
set -euo pipefail
ROT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROT"
if [ "${1:-}" = "--har" ]; then exec python3 -u tools/verifiera.py; fi
KLON="$(mktemp -d)/klon"; trap 'rm -rf "$(dirname "$KLON")"' EXIT
[ -z "$(git status --porcelain)" ] || echo "Warning: this run excludes uncommitted changes."
git clone -q --no-local "$ROT" "$KLON"
cd "$KLON"; echo "Testing a clean clone of $(git log -1 --format='%h %s')"; [ ! -e target ] && [ ! -e build ] && [ ! -e spel/.godot ]
kod=0; python3 -u tools/verifiera.py || kod=$?
mkdir -p "$ROT/build"; rm -rf "$ROT/build/verify"; cp -r build/verify "$ROT/build/verify"
exit $kod
