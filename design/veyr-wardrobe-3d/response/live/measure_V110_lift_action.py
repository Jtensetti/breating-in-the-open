"""Independent 60 Hz action/ownership audit for V110.

Uses exact Godot-imported CPU-skinned topology captured for both authored and
accepted live poses. The source 30 Hz pose report is used only as a reference
for its bespoke control-point reach and coil-turn margin measurements.
"""
from pathlib import Path
import hashlib, json, sys
import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin, tree


def nearest_mm(a, b):
    return float(cKDTree(b).query(a)[0].min() * 1000.0)


def self_crossings(vertices, faces):
    """Return non-adjacent overlaps; split-normal seam neighbors excluded."""
    result = []
    for a, b in tree(vertices, faces).overlap(tree(vertices, faces)):
        if a >= b or set(faces[a]) & set(faces[b]):
            continue
        av = vertices[np.asarray(faces[a])]
        bv = vertices[np.asarray(faces[b])]
        if np.linalg.norm(av[:, None, :] - bv[None, :, :], axis=2).min() < 1e-6:
            continue
        result.append((int(a), int(b)))
    return result


def main():
    capture, pose_source, output = map(Path, sys.argv[sys.argv.index("--") + 1:])
    d = json.loads(capture.read_text())
    source = json.loads(pose_source.read_text())
    samples = d["samples"]
    action = [i for i, row in enumerate(samples) if row[0] == "action_V110_land"]
    assert len(action) == 129 and [samples[i][1] for i in action] == list(range(129))
    ids = {b["index"]: i for i, b in enumerate(d["bones"])}
    names = {b["name"]: i for i, b in enumerate(d["bones"])}
    tf = np.fromfile(capture.with_suffix(".f32"), dtype="<f4").reshape(len(samples) * 2, len(ids), 3, 4)
    poses = np.ravel([[i * 2, i * 2 + 1] for i in action])

    needed = [
        "Left return spring", "Right return spring", "Left red toe boot", "Right red toe boot",
        "Right hand", "Vermilion tool satchel", "Prehensile tail", "Left trouser leg",
        "Right trouser leg", "Left piston", "Right piston", "Left upper stop", "Right upper stop",
        "Left lower stop", "Right lower stop"
    ]
    geo = {name: worldskin(d["meshes"][name], ids, tf[poses]) for name in needed}

    # Spring span from exact rig endpoints. It must compress after floor impact.
    spans = {}
    for side in ("L", "R"):
        a = tf[np.asarray(action) * 2, names[f"capA.{side}"], :, 3]
        b = tf[np.asarray(action) * 2, names[f"capB.{side}"], :, 3]
        x = np.linalg.norm(a - b, axis=1) * 1000.0
        spans[side] = {"minimum_mm": float(x.min()), "maximum_mm": float(x.max()), "minimum_frame_60hz": int(x.argmin())}

    floor = {}
    first_contacts = []
    for side, mesh in (("L", "Left red toe boot"), ("R", "Right red toe boot")):
        v = geo[mesh][0]
        authored = v[::2, :, 1].min(axis=1) * 1000.0
        live = v[1::2, :, 1].min(axis=1) * 1000.0
        contact = np.flatnonzero(np.abs(authored) <= 1.0)
        assert contact.size
        first_contacts.append(int(contact[0]))
        floor[side] = {
            "first_contact_frame_60hz_1mm": int(contact[0]),
            "authored_range_mm": [float(authored.min()), float(authored.max())],
            "live_range_mm": [float(live.min()), float(live.max())],
            "authored_live_max_abs_delta_mm": float(np.max(np.abs(authored - live)))
        }

    # Bespoke source report uses a rig control point at the buckle. Also report
    # the independently reproducible closest mesh-surface distance here.
    hand = geo["Right hand"][0]
    bag = geo["Vermilion tool satchel"][0]
    surface_reach = []
    for candidate in (0, 1):
        x = np.asarray([nearest_mm(hand[2 * f + candidate], bag[2 * f + candidate]) for f in range(129)])
        surface_reach.append({"minimum_mm": float(x.min()), "maximum_mm": float(x.max()), "minimum_frame_60hz": int(x.argmin())})

    # Tail clearance against action-critical nearby sections; its root is an
    # intentional authored junction with Vent/Overalls and is treated separately.
    tail = geo["Prehensile tail"][0]
    tail_clearance = {}
    for target in ("Left trouser leg", "Right trouser leg", "Left red toe boot", "Right red toe boot", "Vermilion tool satchel"):
        other = geo[target][0]
        rows = []
        for candidate in (0, 1):
            x = np.asarray([nearest_mm(tail[2 * f + candidate], other[2 * f + candidate]) for f in range(129)])
            rows.append({"minimum_mm": float(x.min()), "minimum_frame_60hz": int(x.argmin())})
        tail_clearance[target] = {"authored": rows[0], "live": rows[1]}
    floor_tail = [tail[c::2, :, 1].min(axis=1) * 1000.0 for c in (0, 1)]

    # Exact BVH checks for the two coils. Self checks exclude topological
    # neighbors; external checks use the complete named spring surface.
    coil = {}
    for side in ("Left", "Right"):
        spring_name = side + " return spring"
        spring_v, spring_f = geo[spring_name]
        external = [side + " trouser leg", side + " red toe boot", side + " piston", side + " upper stop", side + " lower stop"]
        self_hits = [0, 0]
        external_hits = {name: [0, 0] for name in external}
        for f in range(129):
            for candidate in (0, 1):
                k = 2 * f + candidate
                self_hits[candidate] += bool(self_crossings(spring_v[k], spring_f))
                st = tree(spring_v[k], spring_f)
                for target in external:
                    tv, tfc = geo[target]
                    external_hits[target][candidate] += bool(st.overlap(tree(tv[k], tfc)))
        coil[side] = {"self_intersection_frames": {"authored": self_hits[0], "live": self_hits[1]},
                      "external_intersection_frames": {k: {"authored": v[0], "live": v[1]} for k, v in external_hits.items()}}

    action_owned = [n for n in needed if n != "Prehensile tail"]
    max_action_delta = 0.0
    for name in action_owned:
        v = geo[name][0]
        max_action_delta = max(max_action_delta, float(np.linalg.norm(v[::2] - v[1::2], axis=2).max() * 1000.0))

    source_action = source["action_V110_land"]
    source_span = source_action["linkage_mm"]
    max_span_delta = max(abs(spans["L"]["minimum_mm"] - source_span["span.L"][0]),
                         abs(spans["R"]["minimum_mm"] - source_span["span.R"][0]))
    report = {
        "id": "V110", "title": "The Lift Mechanic", "sha256": d["sha"], "clip": "action_V110_land",
        "capture_frames_60hz": 129, "source_pose_report_sha256": hashlib.sha256(pose_source.read_bytes()).hexdigest(),
        "impact_and_coils": {
            "first_sole_contact_frame_60hz": min(first_contacts), "spring_spans": spans,
            "compression_after_contact_frames": {s: spans[s]["minimum_frame_60hz"] - min(first_contacts) for s in ("L", "R")},
            "coil_bvh": coil,
            "source_30hz_minimum_axial_turn_margin_mm": {"L": source_span["axial turn space.L"][0], "R": source_span["axial turn space.R"][0]},
            "source_30hz_minimum_span_frame": {"L": source_action["minimum_span_frame"]["span.L"], "R": source_action["minimum_span_frame"]["span.R"]},
            "capture_vs_source_min_span_max_abs_delta_mm": float(max_span_delta), "sole_contact": floor
        },
        "satchel_reach": {
            "source_control_point_reach_mm": source_action["reach_mm"],
            "source_control_point_minimum_frame_30hz": source_action["minimum_span_frame"]["hand to bag"],
            "captured_mesh_surface": {"authored": surface_reach[0], "live": surface_reach[1]},
            "interpretation": "The source control-point metric is the fingertip/buckle design check; the exact imported mesh-surface distance is an independent conservative reproduction."
        },
        "tail_clearance": {"key_sections": tail_clearance,
                           "floor_mm": {"authored": [float(floor_tail[0].min()), float(floor_tail[0].max())], "live": [float(floor_tail[1].min()), float(floor_tail[1].max())]},
                           "intentional_root_junction": ["Vent", "Overalls and brass zip"]},
        "ownership": {"live": "tail, curl..curl_08 only", "animator": "landing, springs/pistons/stops, boots, satchel/straps, hands and metal arm",
                      "max_action_owned_vertex_delta_mm": max_action_delta},
        "scope": "Discrete exact-topology 60 Hz audit. It is not continuous collision detection and does not claim physical spring force."
    }
    assert all(v["minimum_frame_60hz"] == 48 for v in spans.values())
    assert min(first_contacts) == 29 and all(v > 0 for v in report["impact_and_coils"]["compression_after_contact_frames"].values())
    assert max_span_delta < 0.001
    assert max_action_delta < 0.0001
    assert all(row["self_intersection_frames"]["authored"] == 0 and row["self_intersection_frames"]["live"] == 0 for row in coil.values())
    assert all(v[phase] == 0 for row in coil.values() for v in row["external_intersection_frames"].values() for phase in ("authored", "live"))
    output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"impact_frame": min(first_contacts), "minimum_span_frame": 48,
                      "span_mm": {k: v["minimum_mm"] for k, v in spans.items()},
                      "mesh_reach_mm": surface_reach[0]["minimum_mm"], "action_owned_delta_mm": max_action_delta}, indent=2))


if __name__ == "__main__":
    main()
