"""Measure the authored lariat cast while live response owns only plume joints."""
from pathlib import Path
import json,sys
import numpy as np

def main():
    src,pose,out=map(Path,sys.argv[sys.argv.index("--")+1:])
    d=json.loads(src.read_text()); authored=json.loads(pose.read_text()); samples=d["samples"]
    rows=[i for i,r in enumerate(samples) if r[0]=="action_V205_cast"]
    assert len(rows)==129
    ids={b["name"]:i for i,b in enumerate(d["bones"])}
    tf=np.fromfile(src.with_suffix(".f32"),dtype="<f4").reshape(len(samples)*2,len(ids),3,4)
    protected=["head","hair","ends","loop","neck","chest","spine","hips","hand.R","upper_arm.R","forearm.R"]
    delta=max(float(np.abs(tf[np.array(rows)*2,ids[n]]-tf[np.array(rows)*2+1,ids[n]]).max()) for n in protected)
    work=authored["action_V205_cast"]["work_check"]
    expected={"work_frame_count":65,"ranges":{"rope_low_m":[0.701211,1.839355],"helmet_top_m":[1.755672,1.763759],"rope_horn_gap_m":[0.083752,0.728276],"rope_feather_gap_m":[0.215537,0.960696],"grip_m":[1.4e-05,0.001831],"loop_azimuth_deg":[-164.243214,178.903774]}}
    assert work["work_frame_count"]==expected["work_frame_count"] and work["ranges"]==expected["ranges"] and delta==0.0
    report={"id":"V205","clip":"action_V205_cast","frames_60hz":129,"sha256":d["sha"],"source_30hz":authored["action_V205_cast"],"work_check":work,"ownership":{"live":["shaft","barbs"],"animator":protected,"max_protected_transform_component_delta":delta},"preservation":"The lariat loop, right casting arm and hand, horn/hair carrier and body controls have exact authored/live 3x4 transform samples at every cast frame. Live motion is additive only on shaft and barbs.","scope":"Action measurement and transform preservation; the rope, grip, horns, hair and ferrule remain animator-owned."}
    out.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({"frames":129,"protected_transform_delta":delta,"work_check":work},indent=2))
if __name__=="__main__":main()
