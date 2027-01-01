"""Measure S402's rear-procession work check from the exact paired Godot capture.

Discrete 60 Hz CPU-skinned geometry only: no continuous collision, fabric force,
GPU occlusion, rendered hardware performance or game-client claim.
"""
from pathlib import Path
import json,sys
import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin,tree

NAMES=["White plume","Company ship","Grasping tail","Front pearls","Rear pearls"]

def main():
    src,dst=map(Path,sys.argv[sys.argv.index("--")+1:])
    d=json.loads(src.read_text()); samples=d["samples"]
    ids={b["index"]:i for i,b in enumerate(d["bones"])}
    tf=np.fromfile(src.with_suffix(".f32"),dtype="<f4").reshape(len(samples)*2,len(ids),3,4)
    frames=[i for i,row in enumerate(samples) if row[0]=="action_S402_procession"]
    paired=np.ravel([[i*2,i*2+1] for i in frames])
    geo={n:worldskin(d["meshes"][n],ids,tf[paired]) for n in NAMES}
    authored={n:geo[n][0][::2] for n in NAMES}; live={n:geo[n][0][1::2] for n in NAMES}
    plume_ship_gap=[]; tail_pearl_gap=[]; plume_ship_hits=[]; tail_pearl_hits=[]
    for k in range(len(frames)):
        plume,pf=geo["White plume"]; ship,sf=geo["Company ship"]
        P=plume[k*2+1]; S=ship[k*2+1]
        plume_ship_gap.append(float(cKDTree(S).query(P)[0].min()))
        plume_ship_hits.append(bool(tree(P,pf).overlap(tree(S,sf))))
        tail,tfac=geo["Grasping tail"]; T=tail[k*2+1]
        gaps=[]; hit=False
        for name in ("Front pearls","Rear pearls"):
            xyz,faces=geo[name]; Q=xyz[k*2+1]
            gaps.append(float(cKDTree(Q).query(T)[0].min()))
            hit=hit or bool(tree(T,tfac).overlap(tree(Q,faces)))
        tail_pearl_gap.append(min(gaps)); tail_pearl_hits.append(hit)
    delta={n:float(np.linalg.norm(authored[n]-live[n],axis=2).max()*1000) for n in ("White plume","Grasping tail","Front pearls","Rear pearls")}
    report={
      "id":"S402","source_sha256":d["sha"],"clip":"action_S402_procession",
      "frames":len(frames),"sample_rate_hz":60,
      "ownership":{"live_owned_bones":["plume","plume_mid","plume_tip","silk","silk_rear","tail_0","tail_1","tail_2","tail_3","tail_4","tail_5","tail_6","tail_7","tail_8","tail_9"],"animator_owned_landmarks":["Company ship","Pleated hat","Jacket body","Left shoe","Right shoe"]},
      "rear_procession":{"minimum_sampled_plume_to_ship_vertex_gap_mm":float(min(plume_ship_gap)*1000),"plume_ship_intersection_frames":[i for i,v in enumerate(plume_ship_hits) if v],"minimum_sampled_tail_to_pearl_vertex_gap_mm":float(min(tail_pearl_gap)*1000),"tail_pearl_intersection_frames":[i for i,v in enumerate(tail_pearl_hits) if v]},
      "maximum_authored_to_live_vertex_displacement_mm":delta,
      "accepted":not any(plume_ship_hits) and not any(tail_pearl_hits) and min(plume_ship_gap)>.001 and min(tail_pearl_gap)>.001 and delta["White plume"]>.1 and delta["Grasping tail"]>.1,
      "limits":["Rear readability is supported by three-dimensional vertex gaps and triangle BVH non-intersection, not a camera-space pixel-occlusion claim.","The pearl borders are skin-weighted to the silk carriers; this trial does not add independent bead-chain joints.","All results are discrete 60 Hz CPU-skinned samples, not continuous collision.","No GPU image, hardware-performance, crowd, global-system or game-client claim is made."]
    }
    if not report["accepted"]:raise AssertionError(report)
    dst.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({"rear_procession":report["rear_procession"],"live_delta_mm":delta},indent=2))

if __name__=="__main__":main()
