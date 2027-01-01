"""Measure 842's exported lever pull and sampled elbow/belt-end clearance.

The accepted GLB contains no lever. The left-hand path is therefore a motion
proxy only. Named-mesh BVH evidence remains authoritative for intersections.
"""
from pathlib import Path
import json, sys
import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin

SHA = "7d321b7674aa0a6ceddd362211e9c85c58a1a26ba35991c468e35a55ab89ad74"

def nearest(a, b):
    return np.asarray([cKDTree(y).query(x, k=1)[0].min() * 1000.0 for x, y in zip(a, b)])

def main():
    src, dst = map(Path, sys.argv[sys.argv.index("--") + 1:][:2])
    data = json.loads(src.read_text())
    assert data["id"] == "842" and data["sha"] == SHA
    samples = data["samples"]
    action = np.asarray([i for i, row in enumerate(samples) if row[0] == "action_842_lever"])
    assert len(action) == 129 and np.array_equal(action, np.arange(129))
    ids = {row["index"]: i for i, row in enumerate(data["bones"])}
    bone_names = {row["name"]: i for i, row in enumerate(data["bones"])}
    transforms = np.fromfile(src.with_suffix(".f32"), dtype="<f4").reshape(len(samples)*2, len(ids), 3, 4)
    authored, live = action*2, action*2+1
    required = ["Left rolled sleeve", "Long sash fall", "Short sash fall", "Right shoulder mantle"]
    meshes = {n: worldskin(data["meshes"][n], ids, transforms)[0] for n in required}
    left_hand = transforms[authored, bone_names["hand.L"], :, 3]
    overhead, hip = int(left_hand[:,2].argmax()), int(left_hand[:,2].argmin())
    states = {}
    for label, rows in (("authored",authored),("live",live)):
        elbow=meshes["Left rolled sleeve"][rows]
        long_gap=nearest(elbow,meshes["Long sash fall"][rows])
        short_gap=nearest(elbow,meshes["Short sash fall"][rows])
        mantle_gap=nearest(elbow,meshes["Right shoulder mantle"][rows])
        states[label]={
            "left_sleeve_to_long_sash_mm":[float(long_gap.min()),float(long_gap.max())],
            "left_sleeve_to_short_sash_mm":[float(short_gap.min()),float(short_gap.max())],
            "left_sleeve_to_right_mantle_mm":[float(mantle_gap.min()),float(mantle_gap.max())],
            "minimum_belt_end_gap_mm":float(min(long_gap.min(),short_gap.min())),
        }
    excursion=np.ptp(left_hand,axis=0)*1000.0
    accepted=bool(excursion[2]>450.0 and states["live"]["minimum_belt_end_gap_mm"]>1.0 and states["live"]["left_sleeve_to_right_mantle_mm"][0]>1.0)
    report={
        "id":"842","source_sha256":data["sha"],"clip":"action_842_lever","samples":int(len(action)),
        "lever_proxy":{"moving_hand":"left","overhead_frame":overhead,"hip_frame":hip,"left_hand_xyz_excursion_mm":excursion.tolist(),"vertical_drop_mm":float((left_hand[overhead,2]-left_hand[hip,2])*1000.0)},
        "states":states,"accepted":accepted,
        "limits":[
            "The accepted GLB has no lever mesh; the left-hand trajectory is only a motion proxy.",
            "Elbow clearance uses the imported Left rolled sleeve as the visible elbow envelope.",
            "Nearest sampled vertices are descriptive; the full named-pair triangle audit checks sampled intersections.",
            "All measurements are discrete 60 Hz CPU-skinned samples and do not cover unsampled instants.",
        ],
    }
    dst.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report))
    if not accepted: raise SystemExit(1)

if __name__=="__main__": main()
