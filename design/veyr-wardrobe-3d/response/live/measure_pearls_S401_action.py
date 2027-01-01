"""Measure S401's pearl-turn work check from the exact paired Godot capture.

Discrete 60 Hz CPU-skinned geometry only: no continuous collision, fabric force,
GPU render or hardware performance claim.
"""
from pathlib import Path
import json,sys
import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin,tree

NAMES=["Long pearls","String","Jewel mantle","Mantle pearls","Left shoe","Right shoe","Slit skirt"]

def settle_frame(track,tolerance):
    final=track[-1]
    distance=np.linalg.norm(track-final,axis=1)
    for i in range(len(distance)):
        if np.max(distance[i:])<=tolerance:return i
    return len(distance)-1

def main():
    src,dst=map(Path,sys.argv[sys.argv.index("--")+1:])
    d=json.loads(src.read_text()); samples=d["samples"]
    ids={b["index"]:i for i,b in enumerate(d["bones"])}
    tf=np.fromfile(src.with_suffix(".f32"),dtype="<f4").reshape(len(samples)*2,len(ids),3,4)
    frames=[i for i,row in enumerate(samples) if row[0]=="action_S401_pearl_turn"]
    paired=np.ravel([[i*2,i*2+1] for i in frames])
    geo={n:worldskin(d["meshes"][n],ids,tf[paired]) for n in NAMES}
    authored={n:geo[n][0][::2] for n in NAMES}; live={n:geo[n][0][1::2] for n in NAMES}
    skirt_center=authored["Slit skirt"].mean(1); live_skirt_center=live["Slit skirt"].mean(1)
    live_mantle_rel=live["Jewel mantle"].mean(1)-live_skirt_center
    live_pearl_rel=live["Long pearls"].mean(1)-live_skirt_center
    # A 4 mm terminal envelope is intentionally coarser than the sub-mm live
    # pearl offset and records the authored turn's readable settling order.
    fabric_settle=settle_frame(live_mantle_rel,.004)
    pearl_settle=settle_frame(live_pearl_rel,.004)
    shoe_gaps=[]; intersections=[]; outside=[]
    pxyz,pfaces=geo["Long pearls"]
    for k in range(len(frames)):
        P=pxyz[k*2+1]; gaps=[]; hit=False
        for shoe in ("Left shoe","Right shoe"):
            S,sfaces=geo[shoe]; sv=S[k*2+1]
            gaps.append(float(cKDTree(sv).query(P)[0].min()))
            hit=hit or bool(tree(P,pfaces).overlap(tree(sv,sfaces)))
        shoe_gaps.append(min(gaps)); intersections.append(hit)
        shoe_x=max(live["Left shoe"][k,:,0].max(),live["Right shoe"][k,:,0].max())
        outside.append(float(P[:,0].max()-shoe_x))
    live_delta={n:float(np.linalg.norm(authored[n]-live[n],axis=2).max()*1000) for n in ["Long pearls","String","Jewel mantle","Mantle pearls"]}
    report={
      "id":"S401","source_sha256":d["sha"],"clip":"action_S401_pearl_turn",
      "frames":len(frames),"sample_rate_hz":60,
      "ownership":{"live_owned_bones":["pearl_1","pearl_2","pearl_3","pearl_4","pearl_5","pearl_6","pearl_7","shawl"],"animator_owned":["panel.L","hem.L","panel.R","hem.R","rear","train","foot.L","foot.R","toe.L","toe.R"]},
      "settling":{"fabric_settle_frame":fabric_settle,"pearl_settle_frame":pearl_settle,"pearl_lag_frames":pearl_settle-fabric_settle,"terminal_envelope_mm":4.0},
      "turn_path":{"pearl_centroid_path_length_mm":float(np.linalg.norm(np.diff(live_pearl_rel,axis=0),axis=1).sum()*1000),"minimum_sampled_pearl_to_shoe_vertex_gap_mm":float(min(shoe_gaps)*1000),"minimum_outside_shoe_x_margin_mm":float(min(outside)*1000),"sampled_pearl_shoe_intersection_frames":[i for i,v in enumerate(intersections) if v]},
      "maximum_authored_to_live_vertex_displacement_mm":live_delta,
      "accepted":pearl_settle>=fabric_settle and not any(intersections) and min(shoe_gaps)>.001,
      "limits":["The 4 mm terminal envelope is a transparent geometric proxy for readable settling, not a force or tension measurement.","Outside-shoe X margin is diagnostic only because a rotating body can change its world-axis sign; vertex gap and triangle BVH are authoritative.","All results are discrete 60 Hz CPU-skinned samples, not continuous collision.","No GPU image, hardware-performance, crowd, global-system or game-client claim is made."]
    }
    if not report["accepted"]:raise AssertionError(report)
    dst.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({"settling":report["settling"],"turn_path":report["turn_path"],"live_delta_mm":live_delta},indent=2))

if __name__=="__main__":main()
