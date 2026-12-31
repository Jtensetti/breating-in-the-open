"""Measure 741's signal action and the split rear coat around the brush.

This establishes sampled joint reach, side-step excursion and vertex clearances
on the actual Godot CPU-skinned capture.  It is not continuous collision, a
boat-surface contact test or a camera-frustum test.
"""
from pathlib import Path
import json, sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin

SHA = "a713f11f82d7c0154e4d46654729c0b3eda40b16402ca89bc2f6917b50c94c74"

def bone_index(data, name):
    return next(b["index"] for b in data["bones"] if b["name"] == name)

def combined_mask(mesh, bones, threshold):
    rows=[]
    for surface in mesh["surfaces"]:
        weight=np.asarray(surface["weight"],dtype=np.float64).reshape(-1,4)
        joint=np.asarray(surface["joint"],dtype=np.int64).reshape(-1,4)
        global_joint=np.asarray(mesh["bones"],dtype=np.int64)[joint]
        rows.extend(((weight*np.isin(global_joint,list(bones))).sum(1)>threshold).tolist())
    return np.asarray(rows,dtype=bool)

def nearest_mm(a,b):
    values=[]
    for x,y in zip(a,b):
        best=float("inf")
        for start in range(0,len(x),128):
            delta=x[start:start+128,None,:]-y[None,:,:]
            best=min(best,float(np.sqrt((delta*delta).sum(2).min())))
        values.append(best*1000.0)
    return np.asarray(values)

def main():
    src,dst=map(Path,sys.argv[sys.argv.index("--")+1:][:2])
    data=json.loads(src.read_text()); assert data["id"]=="741" and data["sha"]==SHA
    ids={b["index"]:i for i,b in enumerate(data["bones"])}
    tf=np.fromfile(src.with_suffix(".f32"),dtype="<f4").reshape(len(data["samples"])*2,len(ids),3,4)
    action=np.asarray([i for i,s in enumerate(data["samples"]) if s[0]=="action_741_signal"],dtype=np.int64)
    assert len(action)==129
    authored=action*2; live=action*2+1
    def origin(rows,name): return tf[rows,ids[bone_index(data,name)],:,3]
    hips=origin(authored,"hips"); chest=origin(authored,"chest")
    shoulder=origin(authored,"upper_arm.L"); hand=origin(authored,"hand.L")
    lateral=np.abs(hand[:,0]-chest[:,0]); above=hand[:,1]-shoulder[:,1]
    active=(lateral>0.35)&(above>-0.05)

    brush_name="White-tipped brush"
    brush,_=worldskin(data["meshes"][brush_name],ids,tf)
    distal_bones={bone_index(data,f"brush_{n:02d}") for n in (4,5,6)}
    distal=combined_mask(data["meshes"][brush_name],distal_bones,0.5); assert distal.sum()>100
    distal_live=brush[live][:,distal]
    tails={}
    clearances={}
    for side in ("Left","Right"):
        name=f"{side} pointed coat tail"; geo,_=worldskin(data["meshes"][name],ids,tf); tails[side]=geo
        values=nearest_mm(distal_live,geo[live])
        clearances[side]={"minimum":float(values.min()),"maximum":float(values.max()),"frames_below_1mm":int((values<1).sum())}

    # Lower fifth of each pointed tail in the first authored action pose.
    tip={}
    for side in ("Left","Right"):
        first=tails[side][authored[0]]; cutoff=np.quantile(first[:,1],0.20)
        mask=first[:,1]<=cutoff; assert mask.sum()>40
        tip[side]=tails[side][live][:,mask]
    gap=nearest_mm(tip["Left"],tip["Right"])
    mantle,_=worldskin(data["meshes"]["Short pilot mantle"],ids,tf)
    mantle_live_delta=np.linalg.norm(mantle[authored]-mantle[live],axis=2).max(1)*1000.0
    result={
      "id":"741","source_sha256":data["sha"],"clip":"action_741_signal","frames":len(action),
      "left_arm_signal":{"maximum_hand_lateral_from_chest_mm":float(lateral.max()*1000),"minimum_hand_above_shoulder_mm":float(above.min()*1000),"frames_in_long_signal_window":int(active.sum())},
      "authored_hips_lateral_excursion_mm":float(np.ptp(hips[:,0])*1000),
      "live_lower_coat_point_separation_mm":{"minimum":float(gap.min()),"maximum":float(gap.max())},
      "live_distal_brush_to_pointed_tail_clearance_mm":clearances,
      "pilot_mantle_live_additive_delta_mm":{"maximum":float(mantle_live_delta.max()),"nonzero_frames":int((mantle_live_delta>.0005).sum())},
      "limits":["Discrete 60 Hz vertex and joint sampling; not continuous collision.","The asset contains no boat or rail mesh, so boat-height contact and deck friction are not measured.","The lower-coat selection is the bottom 20% of each tail in the first authored signal pose."]}
    assert lateral.max()>0.35 and active.sum()>20
    assert np.ptp(hips[:,0])>0.04
    assert gap.min()>10.0
    assert all(v["minimum"]>1.0 and v["frames_below_1mm"]==0 for v in clearances.values())
    assert mantle_live_delta.max()<0.0005
    dst.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))

if __name__=="__main__": main()
