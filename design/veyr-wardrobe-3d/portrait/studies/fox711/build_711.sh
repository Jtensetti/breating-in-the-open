#!/usr/bin/env bash
# Run from design/veyr-wardrobe-3d with the original 711 portrait directory as the first argument.
set -euo pipefail
tool="$(cd "$(dirname "$0")" && pwd)"
export PYTHONPATH="${VEYR_HERO:-$PWD/portrait/hero}"
export OPENBLAS_NUM_THREADS=1
root="${VEYR_WARDROBE:-$PWD}"
rig="${VEYR_BASE:-$root/rigged/711.glb}"
blender="${BLENDER:-blender}"
godot="${GODOT:-godot}"
portrait="$1/711.glb"
out="$2"
mkdir -p "$out"
python3 "$tool/wintercoat.py" "$portrait" "$out/base"
python3 "$tool/close711.py" "$rig" "$out/base/711.glb" "$out/reduced"
"$blender" -b -t 3 --factory-startup --disable-autoexec --python-exit-code 1 -P "$tool/reduce.py" -- "$out/shell"
python3 "$tool/translate.py" "$out/reduced" "$out/base" "$out" low
python3 "$tool/translate.py" "$out/base" "$out/base" "$out" high
python3 "$tool/verify_close711.py" "$rig" "$out/low" "$out/base/711.glb" > "$out/low/audit.json"
python3 "$tool/verify_wintercoat.py" "$portrait" "$out/high" > "$out/high/audit.json"
for tier in low high; do
    "$godot" --headless --script "$root/portrait/test_portrait_fibres.gd" -- "$out/$tier" "$root/materials" 711 | tee "$out/$tier/weather.log"
    "$godot" --headless --script "$root/rig_smoke.gd" -- "$out/$tier" | tee "$out/$tier/rig.log"
done
