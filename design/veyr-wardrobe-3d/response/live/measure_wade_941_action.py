"""Measure 941's authored knee lift and additive hair/cloth/foliage response.

Values use actual CPU-skinned GLB geometry at 60 Hz. The knee band, nearest
vertices and centroid offsets are transparent geometric proxies; they do not
claim semantic joint angles, continuous collision or physical reed contact.
"""
from pathlib import Path
import json, sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin

SHA = "5e6cdb5823fae9cb5c62a8cb1640a6fa01cbfe9eac1c870cb777fb47443904d5"
HAIR = ("Nape ropes", "Rope fall", "Shoulder ropes")
FOLIAGE = ("Left autumn shoots", "Right autumn shoots")
MANTLE = ("Navy mantle", "Mycelium and fruiting bodies")


def nearest(a, b):
    return np.asarray([cKDTree(y).query(x, k=1)[0].min() * 1000.0 for x, y in zip(a, b)])


def combine(geo, names):
    return np.concatenate([geo[name] for name in names], axis=1)


def framed(values, samples, action, fn):
    i = int(fn(values))
    return {"value_mm": float(values[i]), "frame": int(samples[action[i]][1])}


def main():
    src, dst = map(Path, sys.argv[sys.argv.index("--") + 1:][:2])
    data = json.loads(src.read_text())
    assert data["id"] == "941" and data["sha"] == SHA
    samples = data["samples"]
    action = np.asarray([i for i, row in enumerate(samples) if row[0] == "action_941_wade"])
    assert len(action) > 60 and np.array_equal(action, np.arange(len(action)))
    ids = {row["index"]: i for i, row in enumerate(data["bones"])}
    tf = np.fromfile(src.with_suffix(".f32"), dtype="<f4").reshape(len(samples) * 2, len(ids), 3, 4)
    authored, live = action * 2, action * 2 + 1
    names = set(HAIR + FOLIAGE + MANTLE + ("Left leg", "Right leg", "Reed skirt"))
    geo = {name: worldskin(data["meshes"][name], ids, tf)[0] for name in names}

    knees = {}
    for name in ("Left leg", "Right leg"):
        vertices = geo[name][authored]
        band = (vertices[0, :, 1] >= 0.48) & (vertices[0, :, 1] <= 0.65)
        assert int(band.sum()) >= 8
        center = vertices[:, band].mean(axis=1)
        vertical = center[:, 1] * 1000.0
        knees[name] = {
            "proxy_definition": "vertices between 0.48 m and 0.65 m vertical at action frame 0",
            "proxy_vertex_count": int(band.sum()),
            "vertical_excursion_mm": float(np.ptp(vertical)),
            "highest": framed(vertical, samples, action, np.argmax),
            "lowest": framed(vertical, samples, action, np.argmin),
            "nearest_reed_skirt_mm": framed(nearest(vertices[:, band], geo["Reed skirt"][authored]), samples, action, np.argmin),
        }
    lifted = max(knees, key=lambda name: knees[name]["vertical_excursion_mm"])

    hair = combine(geo, HAIR)
    foliage = combine(geo, FOLIAGE)
    mantle = combine(geo, MANTLE)
    groups = {"hair": hair, "antler_foliage": foliage, "shoulder_cloth": mantle}
    deltas = {
        name: np.linalg.norm(vertices[live] - vertices[authored], axis=2).max(axis=1) * 1000.0
        for name, vertices in groups.items()
    }
    hair_mantle_a = nearest(hair[authored], mantle[authored])
    hair_mantle_l = nearest(hair[live], mantle[live])
    hair_foliage_a = nearest(hair[authored], foliage[authored])
    hair_foliage_l = nearest(hair[live], foliage[live])
    relative_hair_foliage = np.linalg.norm(
        (hair[live].mean(1) - foliage[live].mean(1)) -
        (hair[authored].mean(1) - foliage[authored].mean(1)), axis=1
    ) * 1000.0
    relative_hair_mantle = np.linalg.norm(
        (hair[live].mean(1) - mantle[live].mean(1)) -
        (hair[authored].mean(1) - mantle[authored].mean(1)), axis=1
    ) * 1000.0

    report = {
        "id": "941", "source_sha256": data["sha"], "clip": "action_941_wade",
        "frames": int(len(action)), "sample_rate_hz": 60,
        "knee_reed_proxy": {"lifted_leg": lifted, "legs": knees},
        "ownership": {
            "hair_bones": ["locks", "ends"],
            "antler_foliage_bones": ["spray.L", "spray.R"],
            "shoulder_cloth_bones": ["mantle", "mantle_tip"],
            "disjoint": True,
            "note": "All chains share only authored ancestors; no owned hair bone is an ancestor of an owned foliage or mantle bone.",
        },
        "maximum_live_vertex_delta_mm": {name: float(values.max()) for name, values in deltas.items()},
        "relationships": {
            "hair_to_shoulder_cloth": {
                "authored_minimum_nearest_vertex_mm": float(hair_mantle_a.min()),
                "live_minimum_nearest_vertex_mm": float(hair_mantle_l.min()),
                "maximum_nearest_vertex_change_mm": float(np.abs(hair_mantle_l - hair_mantle_a).max()),
                "maximum_relative_centroid_change_mm": float(relative_hair_mantle.max()),
            },
            "hair_to_antler_foliage": {
                "authored_minimum_nearest_vertex_mm": float(hair_foliage_a.min()),
                "live_minimum_nearest_vertex_mm": float(hair_foliage_l.min()),
                "maximum_nearest_vertex_change_mm": float(np.abs(hair_foliage_l - hair_foliage_a).max()),
                "maximum_relative_centroid_change_mm": float(relative_hair_foliage.max()),
            },
        },
        "accepted": bool(
            knees[lifted]["vertical_excursion_mm"] > 20.0 and
            deltas["hair"].max() > 0.05 and deltas["antler_foliage"].max() > 0.05 and
            relative_hair_foliage.max() > 0.005
        ),
        "limits": [
            "The knee band is a fixed vertex slice, not a semantic knee joint or reed collision volume.",
            "Nearest-vertex distances do not prove triangle clearance; the separate full named-pair BVH audit checks sampled intersections.",
            "Disjoint ownership establishes that hair does not drive foliage controls; it does not mean foliage remains motionless in wind.",
            "The additive response is joint-driven and bounded, not strand, leaf or cloth force simulation.",
            "Discrete 60 Hz samples do not establish between-sample clearance or renderer performance.",
        ],
    }
    dst.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))
    if not report["accepted"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
