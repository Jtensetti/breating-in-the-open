"""Actual re-imported pose/section contact checks for the 513 Snow Clearer.
All sixteen original named clearance pairs plus bilateral head scan, collar elevation and rear cape tip. Not a continuous/live solver."""
from pathlib import Path
import bpy,sys,json,hashlib,math
import numpy as np
from mathutils import Vector
from mathutils.geometry import barycentric_transform
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence/513-motion.json'
PAIRS=[('horn','Folded hood'),('mitten','pocket'),('mitten','split forepart'),
           ('Toggle peg 5','Folded hood'),('Toggle loop 5','Folded hood'),
           ('Left lace boot','Right lace boot'),('horn','Coat back'),
           ('mitten','Saddle webbing'),('pocket','Ribbed undershirt'),
           ('Folded hood','Cheeks and nose bridge'),('horn','sleeve')]+[('mitten','Toggle loop '+str(i)) for i in range(1,6)]
GROUPS=set(sum((list(p) for p in PAIRS),[]))|{'Left split forepart','Right split forepart','Joined seat and gathered legs'}|{f'Toggle {name} {i}' for name in ('peg','loop') for i in range(1,6)}
def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30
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
    mapping={};rest={}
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
                if name==k or name in ('Left '+k,'Right '+k):current.setdefault(k,[]).append(idx)
    compact={}
    rest={k:[] for k in GROUPS};resttris={k:[] for k in GROUPS}
    for ob in parts:
        for k,tri in mapping[ob.name].items():
            ids=sorted({i for t in tri for i in t});remap={i:j for j,i in enumerate(ids)}
            compact[ob.name,k]=(ids,[tuple(remap[i] for i in t) for t in tri])
            off=len(rest[k]);resttris[k].extend(tuple(i+off for i in t) for t in compact[ob.name,k][1]);rest[k].extend(ob.matrix_world@ob.data.vertices[i].co for i in ids)
    counts={k:sum(len(tr) for (o,s),(_,tr) in compact.items() if s==k) for k in GROUPS}
    assert min(counts.values())>0,counts
    result={}
    from mathutils import Matrix
    pivot=Vector((0,0,min(v.z for v in rest['Cheeks and nose bridge'])+.027));T=Matrix.Translation(pivot)
    arc=[];stationary=BVHTree.FromPolygons(rest['Folded hood'],resttris['Folded hood'],all_triangles=True)
    for yaw in range(-60,61,15):
      for pitch in (0,10,20):
        matrix=T@Matrix.Rotation(math.radians(yaw),4,'Z')@Matrix.Rotation(math.radians(pitch),4,'X')@T.inverted()
        horn=[matrix@v for v in rest['horn']];moving=BVHTree.FromPolygons(horn,resttris['horn'],all_triangles=True)
        arc.append({'yaw_deg':yaw,'nod_deg':pitch,'overlaps':len(moving.overlap(stationary)),'horn_hood_gap_mm':1000*min(stationary.find_nearest(p)[-1] for p in horn)})
    for action in bpy.data.actions:
        rig.animation_data.action=action;rig.animation_data.action_slot=action.slots[0]
        record={a+'/'+b:{'overlap_frames':[],'overlap_max_pairs':0} for a,b in PAIRS};rows=[]
        for frame in range(round(action.frame_range[1])+1):
            scene.frame_set(frame)
            graph=bpy.context.evaluated_depsgraph_get();floor=99
            ps={k:[] for k in GROUPS};fs={k:[] for k in GROUPS}
            for ob in parts:
                ev=ob.evaluated_get(graph);coords=[ev.matrix_world@v.co for v in ev.data.vertices]
                floor=min(floor,min(v.z for v in coords))
                for k,tri in mapping[ob.name].items():
                    ids,tr=compact[ob.name,k];off=len(ps[k]);ps[k].extend(coords[i] for i in ids)
                    fs[k].extend(tuple(i+off for i in t) for t in tr)
            trees={k:BVHTree.FromPolygons(ps[k],fs[k],all_triangles=True) for k in GROUPS}
            for a,b in PAIRS:
                n=len(trees[a].overlap(trees[b]));m=record[a+'/'+b]
                if n:m['overlap_frames'].append(frame)
                m['overlap_max_pairs']=max(m['overlap_max_pairs'],n)
            def pos(b):return rig.matrix_world@rig.pose.bones[b].head
            def gap(a,b):
                return 1000*min(min(trees[b].find_nearest(p)[-1] for p in ps[a]),min(trees[a].find_nearest(p)[-1] for p in ps[b]))
            row={'frame':frame,'floor_mm':1000*floor,'horn_hood_gap_mm':gap('horn','Folded hood'),
              'opening_mm':1000*(min(v.x for v in ps['Left split forepart'])-max(v.x for v in ps['Right split forepart'])),
              'webbing_contact':int(bool(trees['Saddle webbing'].overlap(trees['Joined seat and gathered legs'])))}
            for i in range(1,6):
                a=f'Toggle loop {i}';b=f'Toggle peg {i}';row[f'loop{i}_gap_mm']=gap(a,b)
                row[f'loop{i}_angle_deg']=math.degrees(rig.pose.bones[f'loop{i}'].matrix_basis.to_quaternion().angle)
                row[f'loop{i}_engaged']=int(bool(trees[a].overlap(trees[b])))
            rows.append(row)
        keys=[k for k in rows[0] if k!='frame']
        clips={'frames':len(rows),'contact':record,'controls':{k:[round(min(r[k] for r in rows),5),round(max(r[k] for r in rows),5)] for k in keys}}
        if action.name=='action_513_release':clips['frame_samples']=rows
        result[action.name]=clips
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,
       'method':'exact named close sections' if tier=='10m' else 'exported exact _SECTION provenance','clips':result,'rigid_horn_arc':arc,'neck_pivot_z_mm':pivot.z*1000}
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records={}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/513.glb' if tier=='10m' else f'lod/{tier}/513.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items() if v['overlap_max_pairs']} for c,d in records[tier]['clips'].items()},flush=True)
    OUT.write_text(json.dumps(records,indent=2)+'\n')
