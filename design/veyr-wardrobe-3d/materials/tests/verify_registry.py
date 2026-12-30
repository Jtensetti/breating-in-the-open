"""Cross-check a rebuilt wardrobe material library against the accepted source registry."""
from collections import Counter
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
MATERIALS = HERE.parent
TIERS = {"close":"rigged", "40m":"lod/40m", "120m":"lod/120m"}

def check(ok, message):
    if not ok:
        raise ValueError(message)

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def inventory(root, registry):
    expected = {}
    for plate, row in registry["models"].items():
        check(re.fullmatch(r"[VS]?\d{3}", plate), "Invalid ID")
        expected["close",plate] = row["close"]
        cuts = row.get("distance",{})
        if cuts:
            check(set(cuts) == {"40m","120m"}, "Incomplete cut pair " + plate)
            for tier, info in cuts.items():
                check(info["accepted"] is True, "Unaccepted distance cut " + plate)
                expected[tier,plate] = info
    counts = dict(Counter(tier for tier,plate in expected))
    check(counts == {"close":213, "40m":registry["distance_pair_count"],
                     "120m":registry["distance_pair_count"]}, "Registry counts differ")
    bound = {}
    for file in sorted((MATERIALS/"bindings").glob("*.json")):
        group = read_json(file)
        tier = group["tier"]
        for plate, record in group["assets"].items():
            check(file.stem == tier+"-"+plate[0], "Incorrect binding group " + file.name)
            check((tier,plate) not in bound, "Duplicate entry " + plate)
            bound[tier,plate] = record
    check(bound.keys() == expected.keys(),
          "Missing or unexpected bindings " + str(sorted(bound.keys() ^ expected.keys())[:8]))
    surface_total = 0
    for (tier,plate), info in expected.items():
        path = root / TIERS[tier] / (plate + ".glb")
        binding = bound[tier,plate]
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        check(info["sha256"] == digest == binding["sha256"], "Stale file or binding " + str(path))
        slots = sum(len(mesh) for mesh in binding["meshes"].values())
        check(info["surfaces"] == slots, "Surface count differs " + str(path))
        surface_total += slots
    return counts, surface_total

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=MATERIALS.parent)
    parser.add_argument("--registry", type=Path)
    parser.add_argument("--godot", default="godot")
    parser.add_argument("--save-evidence", metavar="SOURCE_COMMIT")
    args = parser.parse_args()
    root = args.root.resolve()
    reg_path = args.registry or root/"production"/"quality-status.json"
    counts, total = inventory(root, read_json(reg_path))
    result = subprocess.run([args.godot,"--headless","--script",str(HERE/"test_all.gd"),"--",str(root)],
                            capture_output=True, text=True)
    lines = [s for s in result.stdout.splitlines() if s.startswith("MATERIAL_RESULT ")]
    check(result.returncode == 0 and len(lines) == 1 and "SCRIPT ERROR" not in result.stderr,
          "Godot import failed\n"+result.stderr[-1800:]+"\n"+result.stdout[-300:])
    report = json.loads(lines[0].split(" ",1)[1])
    check(report["failures"] == 0 and report["checks"] > 0 and report["tiers"] == counts
          and report["models"] == sum(counts.values()), "Partial or failed engine test")
    check(report["replaced"] + report["preserved"] == total, "Godot surface coverage differs")
    print(lines[0])
    if args.save_evidence:
        check(re.fullmatch(r"[0-9a-f]{40}",args.save_evidence),"Expected the full source commit")
        evidence = dict(branch="design/veyr-kit-1.5.1",source_commit=args.save_evidence,
                        registry_sha256=hashlib.sha256(reg_path.read_bytes()).hexdigest(),
                        close_matches=counts["close"],distance_matches=counts["40m"]+counts["120m"],
                        surfaces=total,method="Matched actual GLB files, material bindings and production/quality-status.json by tier, ID, SHA-256 and surface count. Imported the set in Godot headless.")
        for filename, data in [("godot-all.json",report),("source-verification.json",evidence)]:
            (MATERIALS/"evidence"/filename).write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")

if __name__ == "__main__":
    main()
