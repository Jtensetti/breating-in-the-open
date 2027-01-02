"""Measure S304's left rosette and damped bell-pendant stop.

All values are discrete 60 Hz CPU-skinned geometry/bone diagnostics from the
exact Godot capture. They are not continuous collision, force, or GPU proof.
"""
from pathlib import Path
import json,sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin,tree

MOVING=["Bell pendant","Chains"]
ANCHOR=["Rosette","Striped sash"]

def local_positions(tf,names,parent,child):
    p=tf[:,names[parent]]; c=tf[:,names[child]]
    return np.einsum("nij,nj->ni",p[:,:,:3].transpose(0,2,1),c[:,:,3]-p[:,:,3])

def extrema(x,start):
    result=[]
    for i in range(start+1,len(x)-1):
        if (x[i]>=x[i-1] and x[i]>=x[i+1]) or (x[i]<=x[i-1] and x[i]<=x[i+1]):
            result.append({"frame":i,"offset_mm":float(x[i]*1000.0),"amplitude_mm":float(abs(x[i])*1000.0)})
    return result

def main():
    src,dst=map(Path,sys.argv[sys.argv.index("--")+1:])
    data=json.loads(src.read_text()); samples=data["samples"]
    ids={b["index"]:i for i,b in enumerate(data["bones"])}
    names={b["name"]:i for i,b in enumerate(data["bones"])}
    transforms=np.fromfile(src.with_suffix(".f32"),dtype="<f4").reshape(len(samples)*2,len(ids),3,4)
    frames=[i for i,row in enumerate(samples) if row[0]=="action_S304_listen"]
    paired=np.ravel([[i*2,i*2+1] for i in frames])
    action_tf=transforms[paired]
    coin=local_positions(action_tf,names,"chest","coin")
    authored_x=coin[::2,0]; live_x=coin[1::2,0]
    stop_frame=46
    authored_peaks=extrema(authored_x,stop_frame)
    live_peaks=extrema(live_x,stop_frame)

    geometry={n:worldskin(data["meshes"][n],ids,action_tf) for n in MOVING+ANCHOR}
    hip=action_tf[:,names["hips"]]
    rosette=geometry["Rosette"][0]
    rc=rosette.mean(1)
    rosette_local=np.einsum("nij,nj->ni",hip[:,:,:3].transpose(0,2,1),rc-hip[:,:,3])
    rosette_delta=np.linalg.norm(rosette[::2]-rosette[1::2],axis=2).max()*1000.0
    intersections={}
    for moving in MOVING:
        xyz,faces=geometry[moving]
        for static in ["Striped sash","Rosette"]:
            sxyz,sfaces=geometry[static]
            hits=[]
            for i in range(len(frames)):
                authored=bool(tree(xyz[i*2],faces).overlap(tree(sxyz[i*2],sfaces)))
                candidate=bool(tree(xyz[i*2+1],faces).overlap(tree(sxyz[i*2+1],sfaces)))
                if candidate and not authored:hits.append(i)
            intersections[moving+" / "+static]=hits
    authored_amp=[p["amplitude_mm"] for p in authored_peaks]
    live_amp=[p["amplitude_mm"] for p in live_peaks]
    report={
      "id":"S304","source_sha256":data["sha"],"clip":"action_S304_listen",
      "frames":len(frames),"sample_rate_hz":60,"stop_frame":stop_frame,
      "ownership":{
        "live_owned_bones":["chain","coin"],
        "animator_owned_rosette_bone":"hips",
        "animator_owned_garment_bones":["panel.L","hem.L","panel.R","hem.R","rear","train","tails","fringe","cap.L","cap.R"],
        "maximum_authored_to_live_rosette_vertex_displacement_mm":float(rosette_delta)
      },
      "left_rosette":{
        "hip_local_x_mm":{"minimum":float(rosette_local[::2,0].min()*1000.0),"maximum":float(rosette_local[::2,0].max()*1000.0),"axis_range":float(np.ptp(rosette_local[::2,0])*1000.0)},
        "side_interpretation":"positive local X is the wearer's left in the source-facing rig"
      },
      "pendant_stop":{
        "authored_extrema":authored_peaks,"live_extrema":live_peaks,
        "authored_amplitude_ratios":[authored_amp[i+1]/authored_amp[i] for i in range(len(authored_amp)-1)],
        "live_amplitude_ratios":[live_amp[i+1]/live_amp[i] for i in range(len(live_amp)-1)],
        "maximum_authored_to_live_coin_origin_delta_mm":float(np.linalg.norm(coin[::2]-coin[1::2],axis=1).max()*1000.0),
        "authored_final_offset_mm":float(authored_x[-1]*1000.0),
        "live_final_offset_mm":float(live_x[-1]*1000.0)
      },
      "introduced_action_intersection_frames":intersections,
      "accepted":bool(rosette_local[::2,0].min()>0.05 and rosette_delta<.001 and len(authored_peaks)>=5 and all(b<a for a,b in zip(authored_amp,authored_amp[1:])) and not any(intersections.values())),
      "limits":[
        "Rosette side is measured in the rig's pelvis frame; it is a geometric proxy, not an image classifier.",
        "The action's pendant damping is authored. The bounded live chain layer preserves it while allowing small environmental displacement.",
        "BVH intersections are discrete 60 Hz CPU-skinned triangle tests, not continuous collision.",
        "The chain assembly uses shared flexible-suspension coefficients; this does not change the mesh's metal material binding.",
        "No Godot GPU image, hardware-performance, crowd, global-system, or game-client claim is made."
      ]
    }
    if not report["accepted"]:raise AssertionError(report)
    dst.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({"left_rosette":report["left_rosette"],"pendant_stop":report["pendant_stop"]},indent=2))

if __name__=="__main__":main()
