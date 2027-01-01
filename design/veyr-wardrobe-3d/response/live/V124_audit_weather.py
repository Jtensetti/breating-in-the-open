"""Blender BVH audit of exact Godot CPU-skinned V124 paired poses.

Every live-moving named section is tested against every other named section;
moving/moving pairs are de-duplicated. This is a sampled discrete audit, not a
continuous cloth or hardware-render claim.
"""
from pathlib import Path
import collections,itertools,json,sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_hair_stress import worldskin,tree

def main():
    src,dst=map(Path,sys.argv[sys.argv.index("--")+1:]);d=json.loads(src.read_text());samples=d["samples"]
    ids={b["index"]:i for i,b in enumerate(d["bones"])}
    tf=np.fromfile(src.with_suffix(".f32"),dtype="<f4").reshape(len(samples)*2,len(ids),3,4)
    parts=d["parts"];moving=parts[:d["moving_count"]];counts=collections.Counter();flags=collections.Counter()
    for clip,frame,flag,_,_ in samples:
        assert counts[clip]==frame;counts[clip]+=1;flags[flag]+=1
    assert counts=={"action_V124_stroll":129,"idle-loop":145,"run-loop":41,"turn":73,"walk-loop":61,"crossfade":360},counts
    assert set(flags)==({0} if d["scenario"]=="still" else {0,2,6})
    geo={p:worldskin(d["meshes"][p],ids,tf) for p in parts}
    bounds={p:(v.min(1),v.max(1)) for p,(v,_) in geo.items()}
    pairs=list(itertools.combinations(moving,2))+list(itertools.product(moving,parts[len(moving):]))
    records={a+" / "+b:{"authored":0,"candidate":0,"introduced":0,"changed_triangle_pairs":0,"examples":[]} for a,b in pairs}
    movement={}
    for name,(xyz,_) in geo.items():
        delta=np.linalg.norm(xyz[::2]-xyz[1::2],axis=2).max(1)*1000
        if name in moving:
            movement[name]={"peak_mm":float(delta.max()),"over_0_1mm":int((delta>.1).sum()),"over_1mm":int((delta>1).sum()),
                "phase_peak_mm":{str(f):float(delta[np.asarray([row[2]==f for row in samples])].max()) for f in flags}}
        else:assert np.array_equal(xyz[::2],xyz[1::2]),name
    for frame in range(len(samples)):
        trees={}
        for a,b in pairs:
            rec=records[a+" / "+b];results=[]
            for pose in (frame*2,frame*2+1):
                if (bounds[a][1][pose]<bounds[b][0][pose]).any() or (bounds[b][1][pose]<bounds[a][0][pose]).any():results.append(set());continue
                for part in (a,b):
                    if (part,pose) not in trees:trees[part,pose]=tree(geo[part][0][pose],geo[part][1])
                results.append(set(trees[a,pose].overlap(trees[b,pose])))
            authored,candidate=results;new=candidate-authored
            rec["authored"]+=bool(authored);rec["candidate"]+=bool(candidate);rec["introduced"]+=bool(candidate and not authored);rec["changed_triangle_pairs"]+=bool(new)
            if new and len(rec["examples"])<5:rec["examples"].append({"sample":samples[frame][:3],"triangle_pairs":[list(x) for x in sorted(new)[:12]]})
        if frame%100==0:print("Audited",frame,flush=True)
    report={"id":"V124","scenario":d["scenario"],"sha256":d["sha"],"hz":d["hz"],"poses":len(samples),"clip_frames":counts,"flags":flags,
        "backoffs":sum(r[3] for r in samples),"unsafe_base":sum(r[4] for r in samples),"moving_sections":movement,"pairs":records,
        "moving_named_sections":len(moving),"all_named_sections":len(parts),"section_pairs":len(pairs),"pair_pose_count":len(pairs)*len(samples),
        "scope":"Discrete Blender BVH on all moving named sections versus all named sections at each authored/candidate 60 Hz pair."}
    dst.write_text(json.dumps(report,indent=2)+"\n")
    introduced=sum(r["introduced"] for r in records.values());changed=sum(r["changed_triangle_pairs"] for r in records.values())
    print(json.dumps({"scenario":d["scenario"],"poses":len(samples),"pairs":len(pairs),"introduced_pose_pairs":introduced,"changed_triangle_pose_pairs":changed,"backoffs":report["backoffs"],"unsafe_base":report["unsafe_base"],"peak_mm":max(v["peak_mm"] for v in movement.values())},indent=2),flush=True)
    if d["scenario"] not in ("unguarded","overdrive"):
        assert report["unsafe_base"]==0
        assert introduced==0
        if d["scenario"]!="still":assert all(v["over_0_1mm"]>0 for v in movement.values())
    if d["scenario"]=="overdrive":
        assert changed>0,"overdrive control unexpectedly passed"
        raise AssertionError(f"intentional overdrive failed: {changed} changed intersecting triangle-pair poses")
if __name__=="__main__":main()

