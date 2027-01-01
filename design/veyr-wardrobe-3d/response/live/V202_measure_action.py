"""Measure the authored wedding curl while live response owns only pearl joints."""
from pathlib import Path
import json,sys
import numpy as np

def main():
    src,pose,out=map(Path,sys.argv[sys.argv.index("--")+1:])
    d=json.loads(src.read_text()); authored=json.loads(pose.read_text()); samples=d["samples"]
    rows=[i for i,r in enumerate(samples) if r[0]=="action_V202_wedding_curl"]
    assert len(rows)==129
    ids={b["name"]:i for i,b in enumerate(d["bones"])}
    tf=np.fromfile(src.with_suffix(".f32"),dtype="<f4").reshape(len(samples)*2,len(ids),3,4)
    protected=["head","neck","chest","spine","hips"]+[f"tail_{i}" for i in range(11)]
    delta=max(float(np.abs(tf[np.array(rows)*2,ids[n]]-tf[np.array(rows)*2+1,ids[n]]).max()) for n in protected)
    work=authored["action_V202_wedding_curl"]["work_check"]
    expected={"work_frame_count":65,"ranges":{"hip_height_m":[0.504747,0.508231],"tail_roll_deg":[0.0,359.999986],"arch_gap_m":[0.031238,0.047945],"spiral_drift_m":[0.0,0.0],"pearl_travel_m":[0.004148,0.057472]}}
    assert work==expected and delta==0.0
    report={"id":"V202","clip":"action_V202_wedding_curl","frames_60hz":129,"sha256":d["sha"],"source_30hz":authored["action_V202_wedding_curl"],"work_check":work,"ownership":{"live":["strand.L","beads.L","strand.R","beads.R"],"animator":protected,"max_protected_transform_component_delta":delta},"preservation":"Head/spiral carrier and all eleven tail joints have exact authored/live 3x4 transform samples at every wedding-curl frame. Live motion is additive only on the two pearl chains.","scope":"Action measurement and transform preservation; spiral meshes remain head-owned and the authored tail curl remains animator-owned."}
    out.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({"frames":129,"protected_transform_delta":delta,"work_check":work},indent=2))
if __name__=="__main__":main()
