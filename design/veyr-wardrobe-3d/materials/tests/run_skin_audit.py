"""Run Godot skin batching checks and write evidence for the exact bindings used."""
from pathlib import Path
import argparse, hashlib, json, os, re, subprocess

HERE = Path(__file__).resolve().parent
MATERIALS = HERE.parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--rigged", type=Path, default=MATERIALS.parent / "rigged")
    cli.add_argument("--out", type=Path, default=MATERIALS / "evidence" / "skin-batch.json")
    cli.add_argument("--godot", default=os.environ.get("GODOT", "godot"))
    args = cli.parse_args()
    files = sorted(args.rigged.glob("*.glb"))
    if len(files) != 213:
        raise SystemExit("Full audit requires 213 close rigs")
    inputs = [MATERIALS / "skin_batch.gd", MATERIALS / "library.gd",
              MATERIALS / "wardrobe_material.gdshader", MATERIALS / "profiles.json",
              HERE / "test_skin_batch.gd", *sorted((MATERIALS / "bindings").glob("close-*.json"))]
    hashes = {str(f.relative_to(MATERIALS)): digest(f) for f in inputs}
    result = subprocess.run([args.godot, "--headless", "--script", str(HERE / "test_skin_batch.gd"),
                             "--", str(args.rigged.resolve())], timeout=480, text=True,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    lines = result.stdout.splitlines()
    reports = [json.loads(x.removeprefix("BATCH_AUDIT ")) for x in lines if x.startswith("BATCH_AUDIT ")]
    errors = re.findall(r"(?m)^\s*(?:SCRIPT ERROR|ERROR|FAIL|Parse Error):?.*$", result.stdout)
    if result.returncode or errors or len(reports) != 1:
        raise SystemExit(result.stdout[:10000])
    report = reports[0]
    if (report["failures"] or report["models"] != 213 or report["clips_sampled"] != 1065 or
            set(report["by_plate_before_after"]) != {f.stem for f in files}):
        raise SystemExit("Model or test coverage changed")
    if any(digest(f) != hashes[str(f.relative_to(MATERIALS))] for f in inputs):
        raise SystemExit("Batch code or bindings changed during run")
    report["input_sha256"] = hashes
    report["scope"] = ("Visible imported skinned surface inventory before and after the optional merge. "
                       "Each close source GLB hash matched its binding at import. All playback clips advanced. "
                       "Compared one CPU skin point per merged source surface per clip. "
                       "No target renderer, GPU timing, frame-rate or draw-call telemetry.")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in report.items() if not isinstance(v, dict)}))


if __name__ == "__main__":
    run()
