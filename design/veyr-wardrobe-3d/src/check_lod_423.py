"""Re-import riding outfit and independently skinned hood. Test selected contacts and the plate-specific gloved button approach."""
from pathlib import Path
import bpy,sys,json,hashlib,itertools,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence/423-motion.json'
# Original contact list for 423 from production/poses/423.json. All named
# groups tested on all three tiers except the separate far cuff-braid relief,
# which is omitted while the base dyed sleeve remains.
PAIRS=[('Right riding boot','Left riding boot'),('Shell mask','Riding cowl'),
       ('Shell mask','First horn button'),('Shell mask','Folding hood'),('Shell mask','fingers'),
       ('Left fingers','First horn button'),('Left fingers','Second horn button'),('Left fingers','Folding hood'),
       ('Left fingers','Riding cowl'),('Left fingers','Swept placket'),('Left fingers','Right fingers'),
       ('riding skirt','fingers'),('riding skirt','riding boot'),('riding skirt','breeches'),
       ('galloping foal','fingers'),('cuff braid','First horn button')]
GROUPS=set(sum((list(p) for p in PAIRS),[]))
def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(path))
    rig,=[o for o in scene.objects if o.type=='ARMATURE']
    parts=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    bpy.context.view_layer.update()
    return scene,rig,parts
def probe(tier,path):
    scene,rig,parts=load(path)
    mapping={};rest={k:[] for k in GROUPS}
    for ob in parts:
        current={};mapping[ob.name]=current
        tag=ob.data.attributes.get('_SECTION')
        labels=json.loads(ob['source_sections']) if tag else {}
        for face in ob.data.loop_triangles:
            idx=tuple(face.vertices)
            if tag:
                values={round(tag.data[i].value) for i in idx}
                assert len(values)==1,(tier,ob.name,idx,values)
                name=labels[str(values.pop())]
            else:name=ob.name.split('.')[0]
            for k in GROUPS:
                if name==k or (name.endswith(k)):current.setdefault(k,[]).append(idx)
    # Compact per-section indexing avoids duplication and nearest distance to irrelevant vertices.
    compact={}
    for ob in parts:
        for k,tri in mapping[ob.name].items():
            ids=sorted({i for t in tri for i in t});remap={i:j for j,i in enumerate(ids)}
            compact[ob.name,k]=(ids,[tuple(remap[i] for i in t) for t in tri])
            rest[k].extend(ob.matrix_world@ob.data.vertices[i].co for i in ids)
    counts={k:sum(len(tr) for (o,s),(_,tr) in compact.items() if s==k) for k in GROUPS}
    if tier=="120m" and counts["cuff braid"]==0:active=[p for p in PAIRS if "cuff braid" not in p];groups=GROUPS-{"cuff braid"}
    else:active=PAIRS;groups=GROUPS
    assert all(counts[k]>0 for k in groups),counts
    result={}
    for action in bpy.data.actions:
        rig.animation_data.action=action;rig.animation_data.action_slot=action.slots[0]
        record={a+'/'+b:{'overlap_frames':[],'overlap_max_pairs':0} for a,b in active};rows=[]
        for frame in range(round(action.frame_range[1])+1):
            scene.frame_set(frame)
            graph=bpy.context.evaluated_depsgraph_get();floor=99
            ps={k:[] for k in groups};fs={k:[] for k in groups}
            for ob in parts:
                ev=ob.evaluated_get(graph);coords=[ev.matrix_world@v.co for v in ev.data.vertices]
                floor=min(floor,min(v.z for v in coords))
                for k,tri in mapping[ob.name].items():
                    ids,tr=compact[ob.name,k];off=len(ps[k]);ps[k].extend(coords[i] for i in ids)
                    fs[k].extend(tuple(i+off for i in t) for t in tr)
            trees={k:BVHTree.FromPolygons(ps[k],fs[k],all_triangles=True) for k in groups}
            for a,b in active:
                n=len(trees[a].overlap(trees[b]));m=record[a+'/'+b]
                if n:m['overlap_frames'].append(frame)
                m['overlap_max_pairs']=max(m['overlap_max_pairs'],n)
            def pos(b):return rig.matrix_world@rig.pose.bones[b].head
            def gap(k,pts):return 1000*min(trees[k].find_nearest(p)[-1] for p in pts)
            chest=rig.pose.bones['chest']
            m=rig.matrix_world@chest.matrix@chest.bone.matrix_local.inverted()@rig.matrix_world.inverted()
            up=m.to_3x3()@Vector((0,0,1))
            row={'frame':frame,'floor_mm':round(1000*floor,5),'hip_z_mm':1000*pos('hips').z,
                 'hood_mask_gap_mm':gap('Folding hood',ps['Shell mask']),
                 'left_sole_mm':1000*min(p.z for p in ps['Left riding boot']),
                 'right_sole_mm':1000*min(p.z for p in ps['Right riding boot'])}
            if action.name=='action_423_button':
                row.update(min_pinch_gap_mm=gap('First horn button',ps['Left fingers']))
            rows.append(row)
        keys=[k for k in rows[0] if k!='frame']
        clips={'frames':len(rows),'contact':record,'controls':{k:[round(min(r[k] for r in rows),5),round(max(r[k] for r in rows),5)] for k in keys}}
        if action.name=='action_423_button':clips['frame_samples']=rows
        result[action.name]=clips
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,
       'method':'exact named close sections / separately skinned hood' if tier=='10m' else 'exported exact _SECTION provenance and separately skinned hood','clips':result}
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records={}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/423.glb' if tier=='10m' else f'lod/{tier}/423.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items() if v['overlap_max_pairs']} for c,d in records[tier]['clips'].items()},flush=True)
    OUT.write_text(json.dumps(records,indent=2)+'\n')
