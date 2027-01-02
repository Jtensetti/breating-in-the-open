"""Measure S102's high pack and authored full tail coil at discrete 60 Hz."""
from pathlib import Path
import json,sys
import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin

SHA="d86b11dc4990e4da681cda2ce6e880548eac61e2ec146bbfcb693686a87dcb2b"

def nearest(a,b):
    return np.asarray([cKDTree(y).query(x,k=1)[0].min()*1000 for x,y in zip(a,b)])
def framed(values,samples,action,fn,unit="mm"):
    i=int(fn(values));return {"value_"+unit:float(values[i]),"frame":int(samples[action[i]][1])}

def main():
    src,dst=map(Path,sys.argv[sys.argv.index("--")+1:][:2])
    d=json.loads(src.read_text());assert d["id"]=="S102" and d["sha"]==SHA
    ids={b["index"]:i for i,b in enumerate(d["bones"])}
    by_name={b["name"]:i for i,b in enumerate(d["bones"])}
    tf=np.fromfile(src.with_suffix(".f32"),dtype="<f4").reshape(len(d["samples"])*2,len(ids),3,4)
    action=np.asarray([i for i,row in enumerate(d["samples"]) if row[0]=="action_S102_charge_coil"])
    assert len(action)==129
    authored,live=action*2,action*2+1
    names=("Battery","Pack charge","Grasping tail","Tail scutes","Webbing","Jacket body")
    mesh={n:worldskin(d["meshes"][n],ids,tf)[0] for n in names}
    battery_a,battery_l=mesh["Battery"][authored],mesh["Battery"][live]
    charge_a,charge_l=mesh["Pack charge"][authored],mesh["Pack charge"][live]
    tail_a,tail_l=mesh["Grasping tail"][authored],mesh["Grasping tail"][live]
    scutes_a,scutes_l=mesh["Tail scutes"][authored],mesh["Tail scutes"][live]
    # Bone origins are enough to expose the authored chain shape without
    # assigning any secondary-motion ownership to the tail bones.
    bone_pos=np.stack([tf[authored,by_name[f"tail_{i}"],:,3] for i in range(10)],axis=1)
    segments=np.linalg.norm(np.diff(bone_pos,axis=1),axis=2).sum(1)*1000
    end_to_end=np.linalg.norm(bone_pos[:,-1]-bone_pos[:,0],axis=1)*1000
    coil_ratio=end_to_end/segments
    pack_tail=nearest(battery_l,tail_l)
    charge_tail=nearest(charge_l,tail_l)
    vertical=(battery_l[:,:,1].min(1)-tail_l[:,:,1].max(1))*1000
    pack_delta=np.linalg.norm(battery_l-battery_a,axis=2).max(1)*1000
    rigid_relation=np.linalg.norm((charge_l.mean(1)-battery_l.mean(1))-(charge_a.mean(1)-battery_a.mean(1)),axis=1)*1000
    result={
      "id":"S102","source_sha256":d["sha"],"source_blender_action":"action_S102_charge_coil_Knytling","godot_clip":"action_S102_charge_coil","frames":len(action),"sample_rate_hz":60,
      "authored_tail_ownership":{
        "tail_bones":[f"tail_{i}" for i in range(10)],
        "grasping_tail_authored_live_exact_match":bool(np.array_equal(tail_a,tail_l)),
        "tail_scutes_authored_live_exact_match":bool(np.array_equal(scutes_a,scutes_l)),
        "maximum_authored_to_live_tail_vertex_displacement_mm":float(np.linalg.norm(tail_l-tail_a,axis=2).max()*1000),
      },
      "full_coil":{
        "minimum_tail_0_to_tail_9_distance":framed(end_to_end,d["samples"],action,np.argmin),
        "maximum_tail_0_to_tail_9_distance":framed(end_to_end,d["samples"],action,np.argmax),
        "minimum_end_to_end_over_chain_length_ratio":framed(coil_ratio,d["samples"],action,np.argmin,"ratio"),
        "chain_polyline_length_range_mm":[float(segments.min()),float(segments.max())],
      },
      "pack_above_coil":{
        "minimum_battery_to_grasping_tail_vertex_gap":framed(pack_tail,d["samples"],action,np.argmin),
        "minimum_pack_charge_to_grasping_tail_vertex_gap":framed(charge_tail,d["samples"],action,np.argmin),
        "minimum_vertical_battery_bottom_above_tail_top":framed(vertical,d["samples"],action,np.argmin),
        "maximum_vertical_battery_bottom_above_tail_top":framed(vertical,d["samples"],action,np.argmax),
      },
      "live_pack_response":{
        "maximum_battery_vertex_displacement":framed(pack_delta,d["samples"],action,np.argmax),
        "maximum_battery_to_charge_centroid_vector_change_mm":float(rigid_relation.max()),
      },
    }
    assert result["authored_tail_ownership"]["grasping_tail_authored_live_exact_match"]
    assert result["authored_tail_ownership"]["tail_scutes_authored_live_exact_match"]
    assert result["pack_above_coil"]["minimum_battery_to_grasping_tail_vertex_gap"]["value_mm"]>0
    assert result["pack_above_coil"]["minimum_pack_charge_to_grasping_tail_vertex_gap"]["value_mm"]>0
    assert result["full_coil"]["minimum_end_to_end_over_chain_length_ratio"]["value_ratio"]<0.7
    result["limits"]=[
      "Tail coil is measured from the ten exported tail bone origins; it is not a semantic grasp-strength measure.",
      "Nearest-vertex and vertical AABB gaps are discrete 60 Hz geometric proxies, not continuous collision proof.",
      "The tail remains entirely animator-owned; only the battery attachment receives bounded additive response.",
      "Pack charge is rigidly weighted to the battery bone; no electrical or battery simulation is claimed.",
    ]
    dst.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))
if __name__=="__main__":main()
