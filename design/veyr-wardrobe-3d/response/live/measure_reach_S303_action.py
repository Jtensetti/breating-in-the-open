"""Measure S303's authored trunk reach and wing/sleeve separation.

This is discrete 60 Hz CPU-skin evidence from the exact Godot capture.  The
character GLB contains no ladder, trunk or bark collision mesh, so cuff-to-bark
clearance cannot honestly be accepted here; that missing environment is
reported explicitly instead of replaced by an invented collider.
"""
from pathlib import Path
import json, sys
import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin, tree

WINGS=["Left long wing","Right long wing","Left lesser wing","Right lesser wing"]
SLEEVE="Shoulders and continuous sleeves"
HANDS=["Left hand","Right hand"]

def majority(mesh,names,bones):
    out=[]; offset=0
    for surface in mesh["surfaces"]:
        count=len(surface["vertices"])//3
        joints=np.asarray(surface["joint"]).reshape(count,-1)
        weights=np.asarray(surface["weight"]).reshape(count,-1)
        for i in range(count):
            total=sum(float(w) for j,w in zip(joints[i],weights[i]) if w>0 and names[mesh["bones"][int(j)]] in bones)
            if total>.5: out.append(offset+i)
        offset+=count
    return np.asarray(out,dtype=int)

def main():
    src,dst=map(Path,sys.argv[sys.argv.index("--")+1:])
    d=json.loads(src.read_text()); samples=d["samples"]
    ids={b["index"]:i for i,b in enumerate(d["bones"])}
    names={b["index"]:b["name"] for b in d["bones"]}
    tf=np.fromfile(src.with_suffix(".f32"),dtype="<f4").reshape(len(samples)*2,len(ids),3,4)
    sample_idx=[i for i,r in enumerate(samples) if r[0]=="action_S303_reach_trunk"]
    paired=np.ravel([[i*2,i*2+1] for i in sample_idx])
    parts=[*WINGS,SLEEVE,*HANDS,"Wing sockets","Striped girdle"]
    geo={n:worldskin(d["meshes"][n],ids,tf[paired]) for n in parts}
    sleeve_a=geo[SLEEVE][0][::2]; sleeve_l=geo[SLEEVE][0][1::2]
    cuff_indices={
      "Left":majority(d["meshes"][SLEEVE],names,{"forearm.L","forearm_twist1.L","forearm_twist2.L","hand.L"}),
      "Right":majority(d["meshes"][SLEEVE],names,{"forearm.R","forearm_twist1.R","forearm_twist2.R","hand.R"}),
    }
    if any(len(v)==0 for v in cuff_indices.values()): raise RuntimeError("no forearm-majority cuff vertices")
    hand_metrics={}
    for side,name in zip(("Left","Right"),HANDS):
        xyz=geo[name][0][::2].mean(1)
        hand_metrics[side]={
          "centroid_path_mm":float(np.linalg.norm(np.diff(xyz,axis=0),axis=1).sum()*1000),
          "centroid_excursion_mm":float(np.linalg.norm(xyz-xyz[0],axis=1).max()*1000),
          "coordinate_ranges_mm":{"x":float(np.ptp(xyz[:,0])*1000),"y":float(np.ptp(xyz[:,1])*1000),"z":float(np.ptp(xyz[:,2])*1000)},
          "cuff_majority_vertices":int(len(cuff_indices[side])),
          "maximum_cuff_live_drift_mm":float(np.linalg.norm(sleeve_a[:,cuff_indices[side]]-sleeve_l[:,cuff_indices[side]],axis=2).max()*1000),
        }
    wing_metrics={}; contacts={}; root_gap={}
    for n in WINGS:
        xyz,faces=geo[n]; authored=xyz[::2]; live=xyz[1::2]
        wing_metrics[n]={"maximum_live_vertex_mm":float(np.linalg.norm(authored-live,axis=2).max()*1000),"mean_live_vertex_mm":float(np.linalg.norm(authored-live,axis=2).mean()*1000)}
        introduced=[]; authored_hits=[]; minimum=float("inf")
        for frame in range(len(sample_idx)):
            ah=tree(authored[frame],faces).overlap(tree(sleeve_a[frame],geo[SLEEVE][1]))
            lh=tree(live[frame],faces).overlap(tree(sleeve_l[frame],geo[SLEEVE][1]))
            if ah: authored_hits.append(frame)
            if lh and not ah: introduced.append(frame)
            minimum=min(minimum,float(cKDTree(sleeve_l[frame]).query(live[frame])[0].min()))
        contacts[n]={"authored_contact_frames":authored_hits,"introduced_live_contact_frames":introduced}
        root_gap[n]={"minimum_sampled_vertex_gap_mm":minimum*1000,"note":"nearest-vertex proxy; not continuous triangle distance"}
    report={
      "id":"S303","source_sha256":d["sha"],"clip":"action_S303_reach_trunk","frames":len(sample_idx),"sample_rate_hz":60,
      "ownership":{"live_owned_bones":[f"{kind}_{part}.{side}" for side in ("L","R") for kind in ("fore","hind") for part in ("root","mid","tip")],"animator_owned_regions":["sleeves","cuffs","hands","rosette","feelers"],"maximum_sleeve_live_vertex_drift_mm":float(np.linalg.norm(sleeve_a-sleeve_l,axis=2).max()*1000)},
      "authored_reach":hand_metrics,"wing_response":wing_metrics,"wing_to_sleeve":root_gap,"sampled_contacts":contacts,
      "environment_requirement":{"ladder_mesh_present":False,"trunk_or_bark_mesh_present":False,"cuff_to_bark_result":"not testable from the character asset; requires a gameplay ladder/trunk fixture","accepted":False},
      "accepted_character_only":not any(v["introduced_live_contact_frames"] for v in contacts.values()) and max(v["maximum_cuff_live_drift_mm"] for v in hand_metrics.values())<0.001,
      "limits":["The authored character contains no ladder, trunk, bark or rung mesh.","BVH overlap is sampled at 60 Hz and is not continuous collision.","Nearest vertex gap is not exact triangle distance.","No GPU, hardware-performance, crowd, global roster or client claim is made."]}
    assert report["accepted_character_only"]
    assert all(v["maximum_live_vertex_mm"]>0.1 for v in wing_metrics.values())
    dst.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({"frames":report["frames"],"reach":hand_metrics,"wing_to_sleeve":root_gap,"environment":report["environment_requirement"]},indent=2))

if __name__=="__main__": main()
