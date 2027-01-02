"""Exact-topology 60 Hz stair-action audit for V112.
This is a discrete CPU-skinned audit, not continuous collision detection.
"""
from pathlib import Path
import hashlib,json,sys
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin,tree

def nearest_mm(a,b):
    return float(cKDTree(b).query(a)[0].min()*1000.0)

def main():
    capture,pose_source,output=map(Path,sys.argv[sys.argv.index("--")+1:])
    d=json.loads(capture.read_text()); source=json.loads(pose_source.read_text())
    samples=d["samples"]; action=[i for i,r in enumerate(samples) if r[0]=="action_V112_stairs"]
    assert len(action)==129 and [samples[i][1] for i in action]==list(range(129))
    ids={b["index"]:i for i,b in enumerate(d["bones"])}
    tf=np.fromfile(capture.with_suffix(".f32"),dtype="<f4").reshape(len(samples)*2,len(ids),3,4)
    poses=np.ravel([[i*2,i*2+1] for i in action])
    moving=["Left back zip","Left front zip","Left side gusset"]
    boots=["Left wash boot","Right wash boot"]; trousers=["Left trouser","Right trouser"]
    protected=["Right back zip","Right front zip","Right side gusset","Right wash boot","Left wash boot",
      "Left turquoise waistcoat","Right turquoise waistcoat","Left turquoise pockets","Right turquoise pockets",
      "Carved mask","Rolled hood","Hood point"]
    names=moving+boots+trousers+protected
    geo={n:worldskin(d["meshes"][n],ids,tf[poses]) for n in names}
    proximity={}
    intersections={}
    for m in moving:
      for target in boots+trousers:
        key=m+" / "+target; rows=[]; hits=[]
        av,af=geo[m]; bv,bf=geo[target]
        for c,label in enumerate(("authored","live")):
          dist=np.asarray([nearest_mm(av[2*f+c],bv[2*f+c]) for f in range(129)])
          rows.append({"phase":label,"minimum_mm":float(dist.min()),"minimum_frame_60hz":int(dist.argmin()),"maximum_mm":float(dist.max())})
          hits.append(sum(bool(tree(av[2*f+c],af).overlap(tree(bv[2*f+c],bf))) for f in range(129)))
        proximity[key]={"authored":rows[0],"live":rows[1]}
        intersections[key]={"authored_frames":hits[0],"live_frames":hits[1]}
    protected_delta={}
    for n in protected:
      v=geo[n][0]; protected_delta[n]=float(np.linalg.norm(v[::2]-v[1::2],axis=2).max()*1000.0)
    vest_alpha={}
    for n in ("Left turquoise waistcoat","Right turquoise waistcoat","Left turquoise pockets","Right turquoise pockets"):
      alpha=[]
      for s in d["meshes"][n]["surfaces"]:
        alpha.append(float(s["material"].get("albedo",[0,0,0,1])[3]))
      vest_alpha[n]=alpha
    src=source["action_V112_stairs"]; measures=src["measurements"]
    openings={}
    for key in ("Left front_opening_mm","Left back_opening_mm","Right front_opening_mm","Right back_opening_mm"):
      x=np.asarray([r[key] for r in measures],float)
      openings[key]={"minimum_mm":float(x.min()),"maximum_mm":float(x.max()),"maximum_frame_30hz":int(x.argmax())}
    report={"id":"V112","title":"The Shaft Doctor","sha256":d["sha"],"clip":"action_V112_stairs",
      "capture_frames_60hz":129,"source_pose_report_sha256":hashlib.sha256(pose_source.read_bytes()).hexdigest(),
      "authored_zip_openings_30hz":openings,
      "panel_to_boot_and_trouser_surface_distance":proximity,
      "panel_contact_bvh_frames":intersections,
      "translucent_vest_source_material_alpha":vest_alpha,
      "ownership":{"live":["sidehem.L"],"animator":["both boots","both trousers","right wrap panels","both waistcoat halves and pockets","mask","hood","authored zip opening"],
        "protected_max_vertex_delta_mm":max(protected_delta.values()),"protected_per_section_max_delta_mm":protected_delta},
      "source_crossings":src["crossings"],
      "scope":"Exact imported topology at 60 Hz for authored/live action pairs. Distances are sampled surface distances; BVH is discrete, not continuous collision detection."}
    assert max(protected_delta.values())<0.0001
    assert all(v["live_frames"]==v["authored_frames"] for v in intersections.values())
    output.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({"frames":129,"opening_ranges_mm":{k:[v["minimum_mm"],v["maximum_mm"]] for k,v in openings.items()},
      "protected_max_delta_mm":max(protected_delta.values()),"panel_contact_frames":intersections},indent=2))
if __name__=="__main__":main()

