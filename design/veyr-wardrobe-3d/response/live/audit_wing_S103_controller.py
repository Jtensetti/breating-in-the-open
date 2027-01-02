"""Memory-bounded BVH audit of actual Godot CPU-skinned S103 geometry.

Every moving named section is compared with every other named section at all
captured paired poses. Obstacles are skinned and released one at a time so this
full 32-section Flight Controller check does not require holding the actor for every
authored/live sample in memory. This remains discrete 60 Hz sampling, not
continuous collision or rendered performance evidence.
"""
from pathlib import Path
import collections, gc, itertools, json, sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin, tree


def pair_record(name_a, name_b, geo_a, geo_b, samples):
    xyz_a, faces_a = geo_a
    xyz_b, faces_b = geo_b
    lo_a, hi_a = xyz_a.min(1), xyz_a.max(1)
    lo_b, hi_b = xyz_b.min(1), xyz_b.max(1)
    rec = {
        "authored": 0,
        "candidate": 0,
        "introduced": 0,
        "changed_triangle_pairs": 0,
        "peaks": [],
        "introduced_samples": [],
    }
    for idx in range(len(samples)):
        results = []
        for frame in (idx * 2, idx * 2 + 1):
            if (hi_a[frame] < lo_b[frame]).any() or (hi_b[frame] < lo_a[frame]).any():
                results.append(set())
            else:
                results.append(set(tree(xyz_a[frame], faces_a).overlap(tree(xyz_b[frame], faces_b))))
        authored, candidate = results
        rec["authored"] += bool(authored)
        rec["candidate"] += bool(candidate)
        rec["introduced"] += bool(candidate and not authored)
        rec["changed_triangle_pairs"] += bool(candidate - authored)
        if candidate and not authored:
            rec["introduced_samples"].append({
                "sample": samples[idx][:3],
                "triangle_pairs": [list(p) for p in sorted(candidate)],
            })
        if candidate and len(rec["peaks"]) < 4:
            rec["peaks"].append({"sample": samples[idx][:3], "triangle_pair_count": len(candidate)})
    return rec


def main():
    src, dst = map(Path, sys.argv[sys.argv.index("--") + 1:])
    data = json.loads(src.read_text())
    samples = data["samples"]
    ids = {b["index"]: i for i, b in enumerate(data["bones"])}
    tf = np.fromfile(src.with_suffix(".f32"), dtype="<f4").reshape(len(samples) * 2, len(ids), 3, 4)
    parts = data["parts"]
    moving = parts[:int(data["moving_count"])]
    assert data["id"] == "S103" and len(parts) == 32
    assert len(moving) == 4
    assert data["sha"] == "6aaf3c49a0c2713320052fbe1f9420d300f14d7743972b01199d94ea76b2edb5"

    counts = collections.Counter()
    flags = collections.Counter()
    for clip, frame, state, _, _ in samples:
        assert counts[clip] == frame
        counts[clip] += 1
        flags[state] += 1
    assert len(counts) == 6 and counts["crossfade"] == 360
    assert set(flags) == ({0} if data["scenario"] == "still" else {0, 2, 6})

    moving_geo = {name: worldskin(data["meshes"][name], ids, tf) for name in moving}
    movement = {}
    phase = np.asarray([row[2] for row in samples])
    for name, (xyz, _) in moving_geo.items():
        delta = np.linalg.norm(xyz[::2] - xyz[1::2], axis=2).max(1) * 1000
        movement[name] = {
            "peak_mm": float(delta.max()),
            "over_0_1mm": int((delta > 0.1).sum()),
            "phase_peak_mm": {str(f): float(delta[phase == f].max()) for f in flags},
        }

    records = {}
    for a, b in itertools.combinations(moving, 2):
        records[a + " / " + b] = pair_record(a, b, moving_geo[a], moving_geo[b], samples)
        gc.collect()

    for obstacle in parts[len(moving):]:
        geo_b = worldskin(data["meshes"][obstacle], ids, tf)
        assert np.array_equal(geo_b[0][::2], geo_b[0][1::2]), obstacle
        for a in moving:
            records[a + " / " + obstacle] = pair_record(a, obstacle, moving_geo[a], geo_b, samples)
        del geo_b
        gc.collect()
        print("Audited obstacle", obstacle, flush=True)

    report = {
        "id": data["id"],
        "scenario": data["scenario"],
        "sha256": data["sha"],
        "hz": data["hz"],
        "profile": data["profile"],
        "poses": len(samples),
        "clip_frames": counts,
        "flags": flags,
        "backoffs": sum(row[3] for row in samples),
        "unsafe_base": sum(row[4] for row in samples),
        "moving_sections": movement,
        "pairs": records,
        "local_patch": data.get("patch", {}),
        "pair_pose_count": len(records) * len(samples),
    }
    dst.write_text(json.dumps(report, indent=2) + "\n")
    introduced = {k: v["introduced"] for k, v in records.items() if v["introduced"]}
    print("LIVE", data["scenario"], "introduced", introduced, "movement", movement, flush=True)
    if data["scenario"] not in ("unguarded", "point-only"):
        assert not report["unsafe_base"] and not introduced
        if data["scenario"] != "still":
            assert all(value["over_0_1mm"] > 0 for value in movement.values())


if __name__ == "__main__":
    main()

