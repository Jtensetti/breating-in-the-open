#!/bin/bash
# Kontrollerar punkterna A–J i docs/GOAL.md från en ren klon av det som är incheckat.
#   tools/verify.sh            klonar, bygger allt från noll och provar
#   tools/verify.sh --har      provar i den här mappen i stället (för utveckling)
# Avslutas med 0 bara om varje punkt är godkänd. Loggar och bilder hamnar i build/verify/.
set -euo pipefail
ROT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROT"
if [ "${1:-}" = "--har" ]; then exec python3 -u tools/verifiera.py; fi
KLON="$(mktemp -d)/klon"; trap 'rm -rf "$(dirname "$KLON")"' EXIT
[ -z "$(git status --porcelain)" ] || echo "OBS: det finns ändringar som inte är incheckade. De ingår inte i provet."
git clone -q --no-local "$ROT" "$KLON"
cd "$KLON"; echo "Ren klon av $(git log -1 --format='%h %s')"; [ ! -e target ] && [ ! -e build ] && [ ! -e spel/.godot ]
kod=0; python3 -u tools/verifiera.py || kod=$?
mkdir -p "$ROT/build"; rm -rf "$ROT/build/verify"; cp -r build/verify "$ROT/build/verify"
exit $kod
