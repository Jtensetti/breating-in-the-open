#!/bin/sh
# Regenerate both single-file GLBs in a new directory and check them in Godot.
set -eu
here="$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)"
out="${1:?Pass a new output directory}"
mkdir "$out"
cd "$out"
out="$PWD"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python3 "$here/src/winter.py" "$here/../veyr-wardrobe-3d/portrait/cinder/candidate/V417.glb" V417.glb
python3 "$here/src/verify.py" V417.glb > v417.json
python3 "$here/src/orrek_hero.py" "$here/../veyr-kit/fauna/animated"
python3 "$here/src/summarise.py" Orrek.glb V417.glb > geometry.json
godot --headless --path "$here/qa" -s check.gd -- --out "$out/godot.json" "$out/V417.glb" "$out/Orrek.glb"
