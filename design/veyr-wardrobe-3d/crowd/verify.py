"""Re-run the roster fixture and optionally compare the resident shader to its parent on GLES 3."""
import argparse
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
MATERIALS = ROOT / "materials"
BASE = MATERIALS / "wardrobe_material.gdshader"
CANDIDATE = HERE / "resident.gdshader"


def run_godot(executable):
    proc = subprocess.run([executable, "--headless", "--script", str(HERE / "test_residents.gd"),
                           "--", str(ROOT / "rigged")], text=True, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, timeout=300)
    _, marker, payload = proc.stdout.partition("RESIDENT_RESULT ")
    if proc.returncode or not marker or re.search("ERROR:|FAIL ", proc.stdout):
        raise SystemExit(proc.stdout[:4000])
    result = json.loads(payload)
    expected = json.loads((HERE / "evidence.json").read_text())
    if result != expected:
        raise SystemExit("Results differ from the recorded fixture. Review with the same Godot build.\n" + payload)
    print("Roster, instance parameters, material bindings, loop seeks and identity fixture match.")
    return result


def compare_fragments(result):
    # Reuse the repository's surfaceless GLSL harness. No renderer or gameplay claim.
    import numpy as np
    from PIL import Image
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("egl", ROOT / "portrait/hero/test_egl.py")
    egl = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(egl)
    adapter, api = egl.init()
    original, variant = map(egl.load_shader, [BASE, CANDIDATE])
    profiles = json.loads((MATERIALS / "profiles.json").read_text())["profiles"]
    sample = np.array([.48, .33, .28])
    flags = [(0., 0., 0., 0., 0., 0.), (.6, .4, .2, .1, .5, .2)]
    checks = 0
    peak = 0
    for family, channel in result["layers"].items():
        profile = profiles[family]
        texture = Image.open(MATERIALS / "maps" / (profile["map"] + ".png")).convert("RGBA")
        for program in (original, variant):
            egl.switch(program)
            egl.bind(program, "microstructure", texture)
            for name, key in [("base_roughness", "roughness"), ("base_metallic", "metallic"),
                              ("relief", "normal_strength"), ("dye_variation", "dye_variation"),
                              ("corrosion_affinity", "corrosion_affinity")]:
                egl.setu(program, name, float(profile[key]))
            egl.setu(program, "tile_repeats", 8.)
            egl.setu(program, "reaction_a", *egl.reaction(profile))
        for tier in [0, 2]:
            for state in flags:
                for gains in [np.ones((3, 3)), *result["preview_rgb_gains"].values()]:
                    expected_dye = np.clip(sample * gains[channel - 1], 0, 1)
                    for program, dye in [(original, expected_dye), (variant, sample)]:
                        egl.switch(program)
                        egl.setu(program, "detail_tier", tier)
                        egl.setu(program, "fixture_dye", *dye, 1.)
                        egl.setu(program, "veyr_weather", *state[:4])
                        egl.setu(program, "veyr_wear", *state[4:])
                    egl.setu(variant, "resident_layer", channel)
                    for uniform, gain in zip(("resident_cloth", "resident_trim", "resident_hair"), gains):
                        egl.setu(variant, uniform, *gain)
                    for plane in range(3):
                        egl.switch(original)
                        expected = egl.draw(original, plane)
                        egl.switch(variant)
                        actual = egl.draw(variant, plane)
                        delta = int(np.abs(actual.astype(int) - expected).max())
                        if delta > 1 or actual[:, :, 3].min() != 255:
                            raise SystemExit(f"Shader mismatch in {family}, tier {tier}, plane {plane}")
                        peak = max(peak, delta)
                        checks += 1
    print(f"{adapter} / {api}. {checks} fragment-plane comparisons. Peak RGBA8 error {peak}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", default="godot")
    parser.add_argument("--egl", action="store_true")
    args = parser.parse_args()
    stripped = re.sub(r"(?ms)^[ \t]*// Begin resident (\w+)\n.*?^[ \t]*// End resident \1\n",
                      "", CANDIDATE.read_text())
    if stripped != BASE.read_text():
        raise SystemExit("Shared shader changed. Reconcile the candidate with the current source.")
    result = run_godot(args.godot)
    if args.egl:
        compare_fragments(result)


if __name__ == "__main__":
    main()
