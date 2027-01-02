"""Independent 60 Hz check of V107's banked support action and live response.

Reconstructs the authored moving support plane used by production, checks both
authored/live boot and stud geometry against it, and audits the action's brush,
panel and orange-hinge relationships. A negative flat studio Z value is not a
failure for this deliberately banked action.
"""
from pathlib import Path
import json,math,sys
import numpy as np
from mathutils import Quaternion,Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin,tree

def ease(x):
    t=min(1.,max(0.,x));return t*t*(3-2*t)
def qrot(x=0,y=0,z=0):
    return Quaternion((0,0,1),math.radians(z))@Quaternion((0,1,0),math.radians(y))@Quaternion((1,0,0),math.radians(x))
def deploy(t,s):return ease((t-(.16 if s>0 else .33))/.09)
def bank(t):return 7*math.sin(math.pi*t)**2

def main():
    capture,support,pose,out=map(Path,sys.argv[sys.argv.index("--")+1:]);d=json.loads(capture.read_text());expected=json.loads(support.read_text());pose_doc=json.loads(pose.read_text())
    ids={b["index"]:i for i,b in enumerate(d["bones"])};tf=np.fromfile(capture.with_suffix(".f32"),dtype="<f4").reshape(len(d["samples"])*2,len(ids),3,4)
    action=[i for i,r in enumerate(d["samples"]) if r[0]=="action_V107_deploy"]
    assert len(action)==129
    # 65 exact 30 Hz frames, including both endpoints, from the 60 Hz capture.
    sample_idx=action[::2];poses=np.ravel([[i*2,i*2+1] for i in sample_idx])
    # Godot glTF import is Y-up; production source checks are Blender Z-up.
    def blender_space(a):return a[..., [0,2,1]]*np.asarray([1,-1,1])
    geo={name:blender_space(worldskin(d["meshes"][name],ids,tf[poses])[0]) for name in d["parts"]}
    hips=ids[next(b["index"] for b in d["bones"] if b["name"]=="hips")]
    ranges={k:[] for k in ("bank: shoe","bank: studs","stored stud relative to boot","extended stud relative to boot")};contacts={}
    ranges_live={k:[] for k in ranges};contacts_live={}
    for frame,source_i in enumerate(sample_idx):
        t=frame/64; yaw=qrot(z=85*ease((t-.18)/.57));normal=yaw@qrot(0,bank(t))@Vector((0,0,1));unit=1.81/910
        for candidate in (0,1):
            raw=tf[source_i*2+candidate,hips,:,3];origin=Vector((raw[0],-raw[2],raw[1]));origin.z=0;origin+=yaw@Vector((-origin.x,-2*unit,0))
            dst=ranges if candidate==0 else ranges_live;con=contacts if candidate==0 else contacts_live
            for side,label in ((1,"Left"),(-1,"Right")):
                boot=min((Vector(v)-origin).dot(normal) for v in geo[label+" heeled boot"][2*frame+candidate])
                stud=min((Vector(v)-origin).dot(normal) for v in geo[label+" retracting studs"][2*frame+candidate])
                dst["bank: shoe"].append(boot*1000);dst["bank: studs"].append(stud*1000)
                state=deploy(t,side)
                if state in (0,1):
                    key=("extended " if state==1 else "stored ")+"stud relative to boot";dst[key].append((stud-boot)*1000)
                    if abs(min(boot,stud))<.0005:
                        name=("extended " if state==1 else "stored ")+label;con[name]=con.get(name,0)+1
    summary={k:[round(min(v),4),round(max(v),4)] for k,v in ranges.items()};summary_live={k:[round(min(v),4),round(max(v),4)] for k,v in ranges_live.items()}
    # Action-only exact BVH relationships: brush vs all twelve panels and hinge.
    relation=[];faces={name:worldskin(d["meshes"][name],ids,tf[:1])[1] for name in ["White tipped brush"]+[f"{side} hinged silk {i}" for side in ("Left","Right") for i in range(6)]+["Orange hinge plates"]}
    for target in [f"{side} hinged silk {i}" for side in ("Left","Right") for i in range(6)]+["Orange hinge plates"]:
        counts=[0,0]
        for frame in range(len(sample_idx)):
            for candidate in (0,1):
                a=geo["White tipped brush"][2*frame+candidate];b=geo[target][2*frame+candidate]
                if tree(a,faces["White tipped brush"]).overlap(tree(b,faces[target])):counts[candidate]+=1
        relation.append({"pair":"White tipped brush / "+target,"authored_overlap_frames":counts[0],"live_overlap_frames":counts[1]})
    # Rear-view orange hinge footprint at the selected middle action pose.
    mid=32;hinge_a=geo["Orange hinge plates"][2*mid];hinge_l=geo["Orange hinge plates"][2*mid+1]
    def footprint(v):return {"rear_projected_width_mm":float(np.ptp(v[:,0])*1000),"rear_projected_height_mm":float(np.ptp(v[:,2])*1000),"centroid_mm":[float(x*1000) for x in v.mean(0)]}
    max_delta=max(abs(summary[k][i]-expected["range_mm"][k][i]) for k in summary for i in (0,1))
    report={"id":"V107","title":"The Shortcut through the Tunnel","sha256":d["sha"],"source_support_sha256":__import__("hashlib").sha256(support.read_bytes()).hexdigest(),"clip":"action_V107_deploy","capture_frames_60hz":129,"support_frames_30hz":65,
      "banked_support":{"authored_range_mm":summary,"live_range_mm":summary_live,"authored_contacts":contacts,"live_contacts":contacts_live,"production_reference":expected,"max_abs_reference_delta_mm":max_delta,"matches_reference":max_delta<=0.0003 and contacts==expected["contacts"],"support_plane":"Frame-local plane reconstructed from yaw, bank, hips and IK compensation; not the flat studio Z datum."},
      "flat_datum_note":{"pose_lowest_sole_m":pose_doc["action_V107_deploy"]["lowest_sole_m"],"interpretation":"The negative left flat-datum value is expected on this banked turn and is not classified as penetration. Acceptance uses the moving plane above."},
      "brush_panel_hinge":relation,"orange_hinge_rear_silhouette":{"authored":footprint(hinge_a),"live":footprint(hinge_l),"candidate_vertex_delta_mm":float(np.linalg.norm(hinge_a-hinge_l,axis=1).max()*1000),"interpretation":"The hips-owned orange plates remain authored while the outer silk and brush receive bounded additive motion."},
      "ownership":{"studs_boots_support_action":"animator-owned","paws":"animator-owned","live":"brush_00..brush_06 and pleat2..5 L/R","excluded_inner_pleats":"pleat0/1 L/R remain animator-owned after rejected overlap trial"}}
    print(json.dumps(report["banked_support"],indent=2),flush=True)
    assert report["banked_support"]["matches_reference"]
    assert all(r["authored_overlap_frames"]==0 and r["live_overlap_frames"]==0 for r in relation)
    assert report["orange_hinge_rear_silhouette"]["candidate_vertex_delta_mm"]<1e-4
    out.write_text(json.dumps(report,indent=2)+"\n")
if __name__=="__main__":main()
