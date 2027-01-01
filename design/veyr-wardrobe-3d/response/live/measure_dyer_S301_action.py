"""Measure S301's authored bell-sleeve action and the anchored left rosette.

All values are discrete 60 Hz CPU-skinned geometry diagnostics from the exact
Godot capture. They are not continuous collision, fabric force or GPU evidence.
"""
from pathlib import Path
import json,sys
import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin,tree

MOVING=["Left bell","Left flowers","Right bell","Right flowers"]
ANCHOR=["Rosette","Striped sash","Slit skirt"]

def main():
    src,dst=map(Path,sys.argv[sys.argv.index("--")+1:])
    data=json.loads(src.read_text()); samples=data["samples"]
    ids={b["index"]:i for i,b in enumerate(data["bones"])}
    transforms=np.fromfile(src.with_suffix(".f32"),dtype="<f4").reshape(len(samples)*2,len(ids),3,4)
    frames=[i for i,row in enumerate(samples) if row[0]=="action_S301_bell_swing"]
    paired=np.ravel([[i*2,i*2+1] for i in frames])
    names=MOVING+ANCHOR
    geometry={n:worldskin(data["meshes"][n],ids,transforms[paired]) for n in names}
    authored={n:geometry[n][0][::2] for n in names}
    live={n:geometry[n][0][1::2] for n in names}
    rosette=authored["Rosette"]
    sash=authored["Striped sash"]
    skirt=authored["Slit skirt"]
    rc=rosette.mean(1); sc=sash.mean(1); kc=skirt.mean(1)
    rel_sash=(rc-sc)*1000.0
    rel_skirt=(rc-kc)*1000.0
    # Source faces -Y. A negative margin places the rosette visibly in front
    # of the waist envelope in either X-profile camera.
    front_margin=(rosette[:,:,1].min(1)-sash[:,:,1].min(1))*1000.0
    sleeve={}
    for n in MOVING:
        xyz=authored[n]
        center=xyz.mean(1)
        live_delta=np.linalg.norm(xyz-live[n],axis=2).max(1)*1000.0
        sleeve[n]={
          "centroid_travel_mm":float(np.linalg.norm(center-center[0],axis=1).max()*1000.0),
          "live_peak_mm":float(live_delta.max()),
          "live_peak_frame":int(live_delta.argmax()),
          "sampled_rosette_nearest_vertex_mm":float(min(cKDTree(rosette[i]).query(xyz[i])[0].min() for i in range(len(frames))))
        }
    intersections={}
    for n in MOVING:
        hits=[]
        xyz,faces=geometry[n][0],geometry[n][1]
        rxyz,rfaces=geometry["Rosette"][0],geometry["Rosette"][1]
        for i in range(len(frames)):
            if tree(xyz[i*2+1],faces).overlap(tree(rxyz[i*2+1],rfaces)):hits.append(i)
        intersections[n]=hits
    report={
      "id":"S301","source_sha256":data["sha"],"clip":"action_S301_bell_swing",
      "frames":len(frames),"sample_rate_hz":60,
      "ownership":{
        "live_owned_bones":["bell.L","bell.R"],
        "animator_owned_rosette_bone":"hips",
        "animator_owned_skirt_bones":["panel.L","hem.L","panel.R","hem.R","rear","train"],
        "maximum_authored_to_live_rosette_vertex_displacement_mm":float(np.linalg.norm(rosette-live["Rosette"],axis=2).max()*1000.0),
        "maximum_authored_to_live_sash_vertex_displacement_mm":float(np.linalg.norm(sash-live["Striped sash"],axis=2).max()*1000.0),
      },
      "rosette_anchor":{
        "centroid_relative_to_sash_mm":{"minimum":rel_sash.min(0).tolist(),"maximum":rel_sash.max(0).tolist(),"axis_range":np.ptp(rel_sash,axis=0).tolist()},
        "centroid_relative_to_skirt_mm":{"minimum":rel_skirt.min(0).tolist(),"maximum":rel_skirt.max(0).tolist(),"axis_range":np.ptp(rel_skirt,axis=0).tolist()},
        "front_of_sash_profile_margin_mm":{"minimum":float(front_margin.min()),"maximum":float(front_margin.max())},
      },
      "bell_sleeves":sleeve,
      "sampled_live_sleeve_rosette_triangle_intersection_frames":intersections,
      "accepted":not any(intersections.values()) and float(front_margin.max())<0.0,
      "limits":[
        "Profile readability is represented by the rosette's -Y front margin against the striped sash; it is a geometric proxy, not an image classifier.",
        "Centroid offsets and nearest-vertex gaps are discrete 60 Hz geometry diagnostics, not fastener or cloth-tension measurements.",
        "BVH intersections are sampled CPU-skinned triangle tests, not continuous collision.",
        "The rosette, sash and skirt remain animator-owned; only the two bell joints receive bounded additive response.",
        "No Godot GPU image, hardware-performance, crowd, global-system or game-client claim is made."
      ]
    }
    if not report["accepted"]:raise AssertionError(report)
    assert report["ownership"]["maximum_authored_to_live_rosette_vertex_displacement_mm"]<.001
    assert report["ownership"]["maximum_authored_to_live_sash_vertex_displacement_mm"]<.001
    dst.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({"rosette_anchor":report["rosette_anchor"],"bell_sleeves":sleeve},indent=2))

if __name__=="__main__":main()
