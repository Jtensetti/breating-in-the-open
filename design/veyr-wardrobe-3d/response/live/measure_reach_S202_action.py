"""Measure S202's authored backward tail reach below the red ribbons and the
six independently responding blue fan drops. Discrete 60 Hz CPU-skin evidence;
not continuous collision, cloth, load, or GPU evidence."""
from pathlib import Path
import json,sys,itertools
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin,tree

TAIL="Grasping tail"
DROPS=[f"{side} drop {i}" for side in ("Left","Right") for i in range(3)]
RIBBONS=["Left ribbon","Right ribbon"]
FAN="Saddler fan"

def majority(mesh,names,bone):
    out=[];offset=0
    for surface in mesh["surfaces"]:
        count=len(surface["vertices"])//3
        joints=np.asarray(surface["joint"]).reshape(count,-1)
        weights=np.asarray(surface["weight"]).reshape(count,-1)
        for i in range(count):
            if sum(float(w) for j,w in zip(joints[i],weights[i]) if w>0 and names[mesh["bones"][int(j)]]==bone)>.5: out.append(offset+i)
        offset+=count
    if not out: raise RuntimeError(f"no {bone}-majority vertices")
    return np.asarray(out,dtype=int)

def main():
    src,dst=map(Path,sys.argv[sys.argv.index("--")+1:])
    d=json.loads(src.read_text()); samples=d["samples"]
    ids={b["index"]:i for i,b in enumerate(d["bones"])}
    names={b["index"]:b["name"] for b in d["bones"]}
    tf=np.fromfile(src.with_suffix(".f32"),dtype="<f4").reshape(len(samples)*2,len(ids),3,4)
    sample_idx=[i for i,r in enumerate(samples) if r[0]=="action_S202_reach_below_ribbons"]
    paired=np.ravel([[i*2,i*2+1] for i in sample_idx])
    parts=[TAIL,*DROPS,*RIBBONS,FAN,"Seat"]
    geo={n:worldskin(d["meshes"][n],ids,tf[paired]) for n in parts}
    tip_idx=majority(d["meshes"][TAIL],names,"tail_9")
    tail=geo[TAIL][0]; authored_tail=tail[::2]; live_tail=tail[1::2]
    tip=authored_tail[:,tip_idx].mean(1); live_tip=live_tail[:,tip_idx].mean(1)
    ribbons=np.concatenate([geo[n][0][::2] for n in RIBBONS],axis=1)
    ribbon_low=ribbons[:,:,2].min(1)
    seat=geo["Seat"][0][::2].mean(1)
    backward=(tip[:,1]-seat[:,1])*1000
    below=(ribbon_low-tip[:,2])*1000
    drop_metrics={}; trajectories=[]
    for n in DROPS:
        xyz=geo[n][0]
        a=xyz[::2].mean(1); l=xyz[1::2].mean(1)
        trajectories.append(l-a)
        delta=np.linalg.norm(xyz[::2]-xyz[1::2],axis=2)*1000
        drop_metrics[n]={"peak_live_vertex_mm":float(delta.max()),"mean_live_vertex_mm":float(delta.mean()),"centroid_path_mm":float(np.linalg.norm(np.diff(l,axis=0),axis=1).sum()*1000)}
    independent={}
    for i,j in itertools.combinations(range(len(DROPS)),2):
        diff=np.linalg.norm(trajectories[i]-trajectories[j],axis=1)*1000
        independent[f"{DROPS[i]} / {DROPS[j]}"]={"maximum_response_difference_mm":float(diff.max())}
    contacts={}
    for a,b in [(TAIL,RIBBONS[0]),(TAIL,RIBBONS[1])]+[(n,FAN) for n in DROPS]:
        ax,af=geo[a]; bx,bf=geo[b]; introduced=[]; authored=[]
        for frame in range(len(sample_idx)):
            ah=tree(ax[frame*2],af).overlap(tree(bx[frame*2],bf))
            lh=tree(ax[frame*2+1],af).overlap(tree(bx[frame*2+1],bf))
            if ah: authored.append(frame)
            if lh and not ah: introduced.append(frame)
        contacts[f"{a} / {b}"]={"authored_frames":authored,"introduced_live_frames":introduced}
    report={"id":"S202","source_sha256":d["sha"],"clip":"action_S202_reach_below_ribbons","frames":len(sample_idx),"sample_rate_hz":60,
      "ownership":{"live_owned_bones":[f"tail_{i}" for i in range(10)]+[f"drop{i}.{side}" for side in ("L","R") for i in range(3)],"animator_owned_bones":["ribbon.L","ribbon_tip.L","ribbon.R","ribbon_tip.R"],"maximum_tail_live_vertex_mm":float(np.linalg.norm(authored_tail-live_tail,axis=2).max()*1000)},
      "reach":{"tail_9_majority_vertices":int(len(tip_idx)),"backward_relative_to_seat_mm":{"minimum":float(backward.min()),"maximum":float(backward.max()),"excursion":float(np.ptp(backward))},"tip_below_lowest_ribbon_mm":{"minimum":float(below.min()),"maximum":float(below.max()),"frames_below":int((below>0).sum())},"live_tip_excursion_mm":float(np.linalg.norm(live_tip-tip,axis=1).max()*1000)},
      "drop_response":drop_metrics,"drop_pair_independence":independent,"sampled_contacts":contacts,
      "accepted":not any(v["introduced_live_frames"] for v in contacts.values()),
      "limits":["The tail-tip proxy uses vertices with over 50% tail_9 weight.","The fan drops are driven as cord-suspended pendants; this does not assert jewel deformation.","BVH overlap is sampled at 60 Hz and is not continuous collision.","No GPU, rendered hardware performance, global roster, or material-registry claim is made."]}
    assert report["accepted"]
    assert all(v["peak_live_vertex_mm"]>0.01 for v in drop_metrics.values())
    assert report["reach"]["tip_below_lowest_ribbon_mm"]["frames_below"]>0
    dst.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({"reach":report["reach"],"drops":drop_metrics},indent=2))
if __name__=="__main__": main()
