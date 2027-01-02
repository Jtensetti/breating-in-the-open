"""Reimport and compare the actual deformed mesh at every authored integer frame;
targeted plate-relevant contact pairs remain measurable without claiming zero clipping."""
from pathlib import Path
import sys,json,hashlib
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from check_lod_421 import load
from audit_material_V406 import canonical
from refine_mixed_tailoring import SPECS,OUT
NEIGHBORS={
'V109':('Gather ties','Left ankle bands','Right ankle bands','Left shoe straps','Right shoe straps','Thigh straps','Trouser yoke','Waistband'),
'V302':('Seat','Left shoe','Right shoe','Rainbow apron','Scallops','Grasping tail'),
'V125':('Raised collar','Storm flap','Left racing panel','Right racing panel','Left sleeve','Right sleeve','Left inner arm'),
'V225':('Short jacket','Race belt','Riding breeches yoke','Left sleeve','Right sleeve','Left hip tab','Right hip tab'),
'V325':('Left sleeve','Right sleeve','Nape','Brass hooks','Spoon cloth 01','Spoon cloth 07','Wash tie'),
'V111':('Cheeks and nose bridge','Brows and mouth','Side locks','Altimeter','Vented stock'),
'V211':('Cheeks and nose bridge','Brows and mouth','Side locks','Race curls','Crown'),
'V311':('Cheeks and nose bridge','Brows and mouth','Side locks','Harvest knot','Nape clasp'),
'V110':('Head and throat','Facial scales and crest','Leather goggle harness','Smile and eyes'),
'V116':('Eyes and brows','Nape and cheek ruff','Quilted throat guard','Left full sleeve','Right full sleeve','Left guarded gauntlet','Right guarded gauntlet','Left trousers','Right trousers','Left belt pouch','Right belt pouch','Studded waist belt','Arming doublet'),
'321':('Left plait','Right plait','Swept dark hair','Tilted felt hat','High neck and riding bodice','Paired antennae'),
'541':('Hair','Left ridged horn','Right ridged horn','Nape and loose hair','Torso and clavicles','Double shoulder mantle'),
'941':('Hair','Nape ropes','Cheek and temple filaments','Left alder antler','Right alder antler','Navy mantle','Torso and clavicles'),
'V303':('Honey curls','Floral headband','Nape','Collar','Left inner antenna','Right inner antenna')
}
def pairs(id):
    targets=list(SPECS[id])
    if id=='V116':
        result=[('Amber visor',n) for n in NEIGHBORS[id][:3]]
        for s in ('Left','Right'):
            result.extend((s+' vambrace',s+' '+x) for x in ('full sleeve','guarded gauntlet'))
            for j in range(1,4):
                result.extend((s+' lamellar row '+str(j),x) for x in (s+' trousers',s+' belt pouch','Studded waist belt','Arming doublet'))
            result.extend((s+' lamellar row '+str(j),s+' lamellar row '+str(j+1)) for j in (1,2))
        return result
    return [(t,n) for t in targets for n in NEIGHBORS[id]]
def snapshot(id,path):
    scene,rig,parts=load(path);lookup={o.name:o for o in parts};checks=pairs(id);targets=list(SPECS[id]);names=set(targets)|set(n for p in checks for n in p);assert names<=lookup.keys()
    topology={}
    for n in names:
        lookup[n].data.calc_loop_triangles()
        topology[n]=np.array([tuple(t.vertices) for t in lookup[n].data.loop_triangles])
    poses={};contacts={}
    for a in bpy.data.actions:
        rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0];poses[a.name]=[];contacts[a.name]=[]
        for f in range(round(a.frame_range[1])+1):
            scene.frame_set(f);graph=bpy.context.evaluated_depsgraph_get();P={}
            for n in sorted(names):
                ev=lookup[n].evaluated_get(graph);P[n]=np.array([list(ev.matrix_world@v.co) for v in ev.data.vertices])
            poses[a.name].append([hashlib.sha256(canonical(P[n],topology[n]).tobytes()).hexdigest() for n in targets])
            trees={};bounds={n:(v.min(0),v.max(0)) for n,v in P.items()};row=[]
            for n,m in checks:
                hit=0;lo,hi=bounds[n];lo2,hi2=bounds[m]
                if ((lo<=hi2)&(lo2<=hi)).all():
                    for k in (n,m):
                        if k not in trees:trees[k]=BVHTree.FromPolygons(P[k].tolist(),topology[k],all_triangles=True)
                    hit=len(trees[n].overlap(trees[m]))
                row.append(hit)
            contacts[a.name].append(row)
        print(id,path.parent.name,a.name,len(poses[a.name]),flush=True)
    return poses,contacts
def main():
    id=sys.argv[sys.argv.index('--')+1];source=ROOT/f'rigged/{id}.glb';cand=OUT/f'candidates/{id}.glb'
    a,x=snapshot(id,source);b,y=snapshot(id,cand);assert a.keys()==b.keys()
    same=sum(i==j for k in a for p,q in zip(a[k],b[k]) for i,j in zip(p,q));total=sum(map(len,a.values()))
    equal=sum(i==j for k in x for p,q in zip(x[k],y[k]) for i,j in zip(p,q));wanted=total*len(pairs(id));contacts={}
    for k in x:
        contacts[k]={}
        for j,(n,m) in enumerate(pairs(id)):
            p=np.array(x[k])[:,j];q=np.array(y[k])[:,j]
            contacts[k][n+' / '+m]={'source_contact_frames':np.flatnonzero(p).tolist(),'candidate_contact_frames':np.flatnonzero(q).tolist(),'source_peak_pairs':int(p.max()),'candidate_peak_pairs':int(q.max()),'new_contact_frames':np.flatnonzero((p==0)&(q>0)).tolist()}
    result={'id':id,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'candidate_sha256':hashlib.sha256(cand.read_bytes()).hexdigest(),'poses':{k:len(v) for k,v in a.items()},'matching_world_triangle_multisets':same,'total_section_poses':total*len(SPECS[id]),'poses_per_rig':total,'quantization_m':1e-6,'equal_contact_pair_pose_counts':equal,'total_contact_pair_pose_counts':wanted,'existing_contacts':contacts,'scope':'Blender actual imported authored clips; source contacts may represent intentional seams or clipping. Not continuous contact, weather or final player approval.'}
    (OUT/f'evidence/{id}-motion.json').write_text(json.dumps(result,indent=2)+'\n');print(id,same,total*len(SPECS[id]),equal,wanted,flush=True)
    assert same==total*len(SPECS[id]) and equal==wanted
if __name__=='__main__':main()
