"""Measure the authored S107 cutback against the six rigid belt cases.

All values are sampled 60 Hz geometric diagnostics from the exact Godot
capture. They are not continuous collision, pressure, or GPU evidence.
"""
from pathlib import Path
import json,sys
import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin,tree

TAIL="White tipped brush"
CASES=["Left front case","Left rear case","Left side case","Right front case","Right rear case","Right side case"]
REAR=["Left rear case","Right rear case"]

def tail_tip_indices(mesh,names):
    result=[]; offset=0
    for surface in mesh["surfaces"]:
        count=len(surface["vertices"])//3
        joints=np.asarray(surface["joint"]).reshape(count,-1)
        weights=np.asarray(surface["weight"]).reshape(count,-1)
        for i in range(count):
            total=0.0
            for joint,weight in zip(joints[i],weights[i]):
                if weight>0 and names[mesh["bones"][int(joint)]]=="brush_06": total+=float(weight)
            if total>.5: result.append(offset+i)
        offset+=count
    if not result: raise RuntimeError("no brush_06-majority vertices")
    return np.asarray(result,dtype=int)

def main():
    src,dst=map(Path,sys.argv[sys.argv.index("--")+1:])
    data=json.loads(src.read_text()); samples=data["samples"]
    ids={b["index"]:i for i,b in enumerate(data["bones"])}
    names={b["index"]:b["name"] for b in data["bones"]}
    transforms=np.fromfile(src.with_suffix(".f32"),dtype="<f4").reshape(len(samples)*2,len(ids),3,4)
    indices=[i for i,row in enumerate(samples) if row[0]=="action_S107_cutback"]
    paired=np.ravel([[i*2,i*2+1] for i in indices])
    geometry={name:worldskin(data["meshes"][name],ids,transforms[paired]) for name in [TAIL,"Case belt",*CASES]}
    tail_xyz,tail_faces=geometry[TAIL]
    tip=tail_tip_indices(data["meshes"][TAIL],names)
    authored=tail_xyz[::2]; live=tail_xyz[1::2]
    tip_centroid=authored[:,tip].mean(axis=1)
    case_centroids={n:geometry[n][0][::2].mean(axis=1) for n in CASES}
    rear_mid=(case_centroids[REAR[0]]+case_centroids[REAR[1]])*.5
    lateral=(tip_centroid[:,0]-rear_mid[:,0])*1000.0
    between=[]
    for frame in range(len(indices)):
        lo=min(case_centroids[REAR[0]][frame,0],case_centroids[REAR[1]][frame,0])
        hi=max(case_centroids[REAR[0]][frame,0],case_centroids[REAR[1]][frame,0])
        between.append(bool(lo<=tip_centroid[frame,0]<=hi))
    distances={}
    intersections={}
    for name in CASES:
        xyz,faces=geometry[name]; xyz=xyz[::2]
        best=(float("inf"),-1)
        hits=[]
        for frame in range(len(indices)):
            gap=float(cKDTree(xyz[frame]).query(authored[frame])[0].min())
            if gap<best[0]: best=(gap,frame)
            if tree(authored[frame],tail_faces).overlap(tree(xyz[frame],faces)):
                hits.append(frame)
        distances[name]={"minimum_nearest_vertex_mm":best[0]*1000.0,"frame":best[1]}
        intersections[name]=hits
    belt=geometry["Case belt"][0][::2].mean(axis=1)
    relative={}
    for name in CASES:
        vector=case_centroids[name]-belt
        radial=np.linalg.norm(vector,axis=1)*1000.0
        relative[name]={"distance_to_belt_centroid_mm":{"minimum":float(radial.min()),"maximum":float(radial.max()),"range":float(radial.max()-radial.min())}}
    moving_owned=["Left cupped ear","Left ear receiver","Right cupped ear"]
    owned_delta={}
    for name in moving_owned:
        xyz,_=worldskin(data["meshes"][name],ids,transforms[paired])
        owned_delta[name]=float(np.linalg.norm(xyz[::2]-xyz[1::2],axis=2).max()*1000.0)
    report={
      "id":"S107","source_sha256":data["sha"],"clip":"action_S107_cutback","frames":len(indices),"sample_rate_hz":60,
      "ownership":{
        "live_owned_bones":["ear.L","ear_tip.L","ear.R","ear_tip.R"],
        "animator_owned_tail_bones":[f"brush_{i:02d}" for i in range(7)],
        "animator_owned_case_bones":["hips","latch.L","latch.R"],
        "maximum_authored_to_live_tail_vertex_displacement_mm":float(np.linalg.norm(authored-live,axis=2).max()*1000.0),
        "maximum_authored_to_live_case_vertex_displacement_mm":float(max(np.linalg.norm(geometry[n][0][::2]-geometry[n][0][1::2],axis=2).max() for n in CASES)*1000.0),
        "ear_live_peak_mm":owned_delta,
      },
      "cutback":{
        "brush_06_majority_vertex_count":int(len(tip)),
        "tail_tip_lateral_relative_to_rear_case_midpoint_mm":{"minimum":float(lateral.min()),"maximum":float(lateral.max()),"excursion":float(lateral.max()-lateral.min()),"minimum_frame":int(lateral.argmin()),"maximum_frame":int(lateral.argmax())},
        "tail_tip_between_rear_case_centroids_frames":int(sum(between)),
        "tail_tip_outside_rear_case_centroids_frames":int(len(between)-sum(between)),
        "tail_to_case_nearest_vertex":distances,
        "sampled_tail_case_triangle_intersection_frames":intersections,
        "case_centroid_relative_to_belt":relative,
      },
      "accepted":not any(intersections.values()),
      "limits":[
        "Tail-tip lateral excursion uses vertices with more than 50% brush_06 weight; it is a transparent turn proxy, not a semantic contact solver.",
        "Nearest-vertex gaps and BVH intersections are discrete 60 Hz CPU-skinned measurements, not continuous collision.",
        "Case-to-belt centroid distances are rotation-invariant geometric follow proxies, not fastener, inertia, or load simulation.",
        "The tail and all cases remain animator-owned; only the ear chains receive bounded additive response.",
        "No low-light renderer, emissive visibility, GPU, hardware-performance, or global model claim is made."
      ]
    }
    if not report["accepted"]: raise AssertionError(intersections)
    assert report["ownership"]["maximum_authored_to_live_tail_vertex_displacement_mm"]<.001
    assert report["ownership"]["maximum_authored_to_live_case_vertex_displacement_mm"]<.001
    dst.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report["cutback"],indent=2))

if __name__=="__main__": main()
