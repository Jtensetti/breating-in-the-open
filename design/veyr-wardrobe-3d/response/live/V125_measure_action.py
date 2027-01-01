"""Verify V125 launch mechanics remain animator-authored under live sleeve response."""
from pathlib import Path
import json, sys
import numpy as np

def main():
    src, pose, out = map(Path, sys.argv[sys.argv.index("--") + 1:])
    d = json.loads(src.read_text()); base = json.loads(pose.read_text())
    samples = d["samples"]
    action = [i for i, row in enumerate(samples) if row[0] == "action_V125_launch"]
    assert len(action) == 129
    ids = {b["name"]: i for i, b in enumerate(d["bones"])}
    tf = np.fromfile(src.with_suffix(".f32"), dtype="<f4").reshape(len(samples) * 2, len(ids), 3, 4)
    protected = ["spring_base", "spring_bow", "shin.L", "foot.L", "shin.R", "foot.R"]
    delta = max(float(np.abs(tf[np.array(action) * 2, ids[n]] - tf[np.array(action) * 2 + 1, ids[n]]).max()) for n in protected)
    work = base["action_V125_launch"]["work_check"]
    assert work["stride_cycles"] == [
        {"frames":[12,38],"compression_m":0.040318,"bow_m":[0.038074,0.096931],"right_ankle_deg":[82.084606,131.80798],"foot_pitch_deg":[-0.000076,24.000006]},
        {"frames":[38,64],"compression_m":0.02548,"bow_m":[0.038074,0.07526],"right_ankle_deg":[84.405367,131.759731],"foot_pitch_deg":[-0.000066,23.999976]},
    ]
    report = {
        "id":"V125", "clip":"action_V125_launch", "frames_60hz":129,
        "sha256":d["sha"], "source_30hz":base["action_V125_launch"],
        "first_two_strides":work["stride_cycles"],
        "comparison":"Spring deflection is the authored left compression/bow measurement; right ankle extension is the authored shin/foot angle and shoe pitch over the same first two strides.",
        "ownership":{"live":["veil"],"animator":protected,"max_protected_transform_component_delta":delta},
        "preservation":"The exact spring-base, spring-bow, both shins and both feet have byte-identical authored/live 3x4 transform samples at every 60 Hz launch frame.",
        "scope":"Animation measurement and exact transform preservation; no physical spring stiffness, load or continuous collision claim."
    }
    assert delta == 0.0
    out.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"frames":129,"protected_transform_delta":delta,"strides":work["stride_cycles"]}, indent=2))
if __name__ == "__main__": main()
