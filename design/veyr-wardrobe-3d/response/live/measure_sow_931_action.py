"""Measure 931's bend-and-sow action from paired CPU-skinned geometry.

Named pockets, seed groups and apron are exported meshes. Measurements are
discrete 60 Hz evidence, not loose-seed or continuous-cloth simulation.
"""
from pathlib import Path
import json, sys
import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin

SHA = "778f6697dd94a66b1a82a5f778439dbee54d6a864d3a4c51135a3f1ecc7e6fe9"
GROUPS = {
    "pale": ("Pale seed pocket", "Pale seeds"),
    "dark": ("Dark seed pocket", "Dark seeds"),
    "amber": ("Amber seed pocket", "Amber seeds"),
}


def nearest_series(a, b):
    return np.asarray([cKDTree(y).query(x, k=1)[0].min() * 1000 for x, y in zip(a, b)])


def centroid(a):
    return a.mean(axis=1)


def plane_normal(vertices):
    centered = vertices - vertices.mean(axis=0)
    _, vectors = np.linalg.eigh(centered.T @ centered)
    return vectors[:, 0]


def normal_delta_degrees(a, b):
    values = []
    for av, bv in zip(a, b):
        an, bn = plane_normal(av), plane_normal(bv)
        values.append(np.degrees(np.arccos(np.clip(abs(float(an @ bn)), 0, 1))))
    return np.asarray(values)


def framed(values, samples, action, fn, unit):
    i = int(fn(values))
    return {"value_" + unit: float(values[i]), "frame": int(samples[action[i]][1])}


def main():
    src, dst = map(Path, sys.argv[sys.argv.index("--") + 1:][:2])
    data = json.loads(src.read_text())
    assert data["id"] == "931" and data["sha"] == SHA
    ids = {b["index"]: i for i, b in enumerate(data["bones"])}
    tf = np.fromfile(src.with_suffix(".f32"), dtype="<f4").reshape(len(data["samples"])*2, len(ids), 3, 4)
    action = np.asarray([i for i, row in enumerate(data["samples"]) if row[0] == "action_931_sow"])
    assert len(action) == 129
    authored, live = action*2, action*2+1
    names = {"Portrait", "Front saffron apron"}
    for pocket, seeds in GROUPS.values():
        names.update((pocket, seeds))
    meshes = {name: worldskin(data["meshes"][name], ids, tf)[0] for name in names}
    portrait_y = centroid(meshes["Portrait"])[authored, 1] * 1000
    result = {
        "id":"931", "source_sha256":data["sha"], "clip":"action_931_sow",
        "frames":len(action), "sample_rate_hz":60,
        "bend": {
            "lowest_portrait_centroid":framed(portrait_y, data["samples"], action, np.argmin, "mm"),
            "highest_portrait_centroid":framed(portrait_y, data["samples"], action, np.argmax, "mm"),
            "portrait_centroid_vertical_excursion_mm":float(np.ptp(portrait_y)),
        },
        "pocket_tilt":{}, "seed_group_containment_proxy":{},
        "pocket_to_apron_relationship":{}, "seed_group_separation":{},
    }
    apron_a, apron_l = meshes["Front saffron apron"][authored], meshes["Front saffron apron"][live]
    live_offsets = {}
    for color, (pocket_name, seed_name) in GROUPS.items():
        pocket_a, pocket_l = meshes[pocket_name][authored], meshes[pocket_name][live]
        seed_a, seed_l = meshes[seed_name][authored], meshes[seed_name][live]
        tilt = normal_delta_degrees(pocket_a, pocket_l)
        offset = (centroid(pocket_l)-centroid(pocket_a))*1000
        live_offsets[color] = offset
        result["pocket_tilt"][color] = {
            "mesh":pocket_name,
            "peak_authored_to_live_plane_tilt":framed(tilt, data["samples"], action, np.argmax, "degrees"),
            "peak_centroid_displacement_mm":float(np.linalg.norm(offset, axis=1).max()),
        }
        own_a, own_l = nearest_series(seed_a, pocket_a), nearest_series(seed_l, pocket_l)
        pc, sc = centroid(pocket_l), centroid(seed_l)
        lo, hi = pocket_l.min(1), pocket_l.max(1)
        inside = np.all((sc >= lo-.002) & (sc <= hi+.002), axis=1)
        result["seed_group_containment_proxy"][color] = {
            "seed_mesh":seed_name, "pocket_mesh":pocket_name,
            "authored_minimum_vertex_gap_mm":float(own_a.min()),
            "live_minimum_vertex_gap_mm":float(own_l.min()),
            "maximum_authored_to_live_gap_change_mm":float(np.abs(own_l-own_a).max()),
            "seed_centroid_inside_pocket_aabb_plus_2mm_frames":int(inside.sum()),
            "sampled_frames":len(action),
            "maximum_seed_to_pocket_centroid_distance_mm":float(np.linalg.norm(sc-pc, axis=1).max()*1000),
        }
        gap_a, gap_l = nearest_series(pocket_a, apron_a), nearest_series(pocket_l, apron_l)
        result["pocket_to_apron_relationship"][color] = {
            "authored_minimum_vertex_gap_mm":float(gap_a.min()),
            "live_minimum_vertex_gap_mm":float(gap_l.min()),
            "maximum_authored_to_live_gap_change_mm":float(np.abs(gap_l-gap_a).max()),
            "maximum_relative_centroid_change_mm":float(np.linalg.norm((centroid(pocket_l)-centroid(apron_l))-(centroid(pocket_a)-centroid(apron_a)), axis=1).max()*1000),
        }
    colors = list(GROUPS)
    for i, a in enumerate(colors):
        for b in colors[i+1:]:
            gaps = nearest_series(meshes[GROUPS[a][1]][live], meshes[GROUPS[b][1]][live])
            result["seed_group_separation"][a+"_to_"+b] = {
                "minimum_live_vertex_gap_mm":float(gaps.min()),
                "frame":int(data["samples"][action[int(np.argmin(gaps))]][1]),
            }
    divergence = {}
    for i, a in enumerate(colors):
        for b in colors[i+1:]:
            divergence[a+"_to_"+b] = float(np.linalg.norm(live_offsets[a]-live_offsets[b], axis=1).max())
    result["independent_pocket_response"] = {
        "maximum_pairwise_centroid_offset_divergence_mm":divergence,
        "all_three_pockets_have_nonzero_tilt":all(v["peak_authored_to_live_plane_tilt"]["value_degrees"]>.001 for v in result["pocket_tilt"].values()),
    }
    assert result["bend"]["portrait_centroid_vertical_excursion_mm"] > 20
    assert result["independent_pocket_response"]["all_three_pockets_have_nonzero_tilt"]
    assert all(v > .01 for v in divergence.values())
    assert all(v["minimum_live_vertex_gap_mm"] > 0 for v in result["seed_group_separation"].values())
    result["limits"] = [
        "The three seed colours are separate exported rigid meshes; no individual loose-seed simulation is present.",
        "Pocket plane tilt is an unsigned PCA plane-normal proxy, not a semantic hinge angle.",
        "Pocket AABB inclusion and nearest-vertex gaps are transparent containment proxies, not volumetric proof.",
        "Measurements are discrete at 60 Hz; a separate full named-mesh-pair BVH audit checks sampled intersections.",
        "Source anatomy, garments, seed geometry and authored animations remain unchanged in this isolated additive trial.",
    ]
    dst.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
