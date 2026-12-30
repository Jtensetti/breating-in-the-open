"""Actual re-imported pose/section contact checks for the 523 Snow Clearer.
All sixteen original named clearance pairs plus bilateral head scan, collar elevation and rear cape tip. Not a continuous/live solver."""
from pathlib import Path
import bpy,sys,json,hashlib,math
import numpy as np
from mathutils import Vector
from mathutils.geometry import barycentric_transform
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence/523-motion.json'
DISCS=('First','Second','Third','Fourth')
PAIRS=[('Left vent panel','Right vent panel'),('flared sleeve','fingers'),
           ('flared sleeve','vent panel'),('vent panel','fingers'),
           ('Standing cross collar','Curled crown'),('Standing cross collar','First felt disc'),
           ('horn','Standing cross collar'),('Left boot and bindings','Right boot and bindings'),
           ('fingers','embroidered pony'),('fingers','Joined seat and gathered legs')]+[( 'flared sleeve',key+' felt disc') for key in DISCS]
GROUPS=set(sum((list(p) for p in PAIRS),[]))|{'Left fingers','Right fingers','Cheeks and nose bridge'}
RAIL=(-.24,.24,-.168,-.1414,.778,.801)
def box_tree(bounds):
    a,b,c,d,e,f=bounds
    points=[(x,y,z) for z in (e,f) for x,y in ((a,c),(b,c),(b,d),(a,d))]
    faces=[(0,1,2,3),(4,5,6,7)]+[(j,(j+1)%4,(j+1)%4+4,j+4) for j in range(4)]
    return BVHTree.FromPolygons(points,faces)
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
    arc=[];stationary=BVHTree.FromPolygons(rest['Standing cross collar'],resttris['Standing cross collar'],all_triangles=True)
    for yaw in range(-60,61,15):
      for pitch in (0,10,20):
        matrix=T@Matrix.Rotation(math.radians(yaw),4,'Z')@Matrix.Rotation(math.radians(pitch),4,'X')@T.inverted()
        horn=[matrix@v for v in rest['horn']];moving=BVHTree.FromPolygons(horn,resttris['horn'],all_triangles=True)
        arc.append({'yaw_deg':yaw,'nod_deg':pitch,'overlaps':len(moving.overlap(stationary)),'horn_collar_gap_mm':1000*min(stationary.find_nearest(p)[-1] for p in horn)})
    rail=box_tree(RAIL)
    for action in bpy.data.actions:
        rig.animation_data.action=action;rig.animation_data.action_slot=action.slots[0]
        record={a+'/'+b:{'overlap_frames':[],'overlap_max_pairs':0} for a,b in PAIRS};rows=[]
        for frame in range(round(action.frame_range[1])+1):
            scene.frame_set(frame)
            graph=bpy.context.evaluated_depsgraph_get();floor=99
            ps={k:[] for k in GROUPS};fs={k:[] for k in GROUPS};hits=0
            for ob in parts:
                ev=ob.evaluated_get(graph);coords=[ev.matrix_world@v.co for v in ev.data.vertices]
                floor=min(floor,min(v.z for v in coords))
                if action.name=='action_523_paddock':hits+=len(BVHTree.FromPolygons(coords,[tuple(f.vertices)for f in ob.data.loop_triangles],all_triangles=True).overlap(rail))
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
            row={'frame':frame,'floor_mm':1000*floor,'horn_collar_gap_mm':gap('horn','Standing cross collar'),
              'finger_sleeve_gap_mm':min(gap(n+' fingers','flared sleeve')for n in ('Left','Right'))}
            for key in DISCS:
                bone=rig.pose.bones[key];axis=(rig.matrix_world@bone.tail-rig.matrix_world@bone.head).normalized()
                pts=ps[key+' felt disc'];dp=[v.dot(axis) for v in pts];row[key+'_depth_mm']=1000*(max(dp)-min(dp))
            if action.name=='action_523_paddock':
                tip=min(ps['Second felt disc'],key=lambda x:x.y)
                row.update(rail_gap_mm=1000*(tip.y-RAIL[3]),rail_tip_height_mm=1000*tip.z,rail_hits=hits)
            rows.append(row)
        keys=[k for k in rows[0] if k!='frame']
        clips={'frames':len(rows),'contact':record,'controls':{k:[round(min(r[k] for r in rows),5),round(max(r[k] for r in rows),5)] for k in keys}}
        if action.name=='action_523_paddock':clips['frame_samples']=rows
        result[action.name]=clips
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,
       'method':'exact named close sections' if tier=='10m' else 'exported exact _SECTION provenance','clips':result,'rigid_horn_arc':arc,'neck_pivot_z_mm':pivot.z*1000}
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records={}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/523.glb' if tier=='10m' else f'lod/{tier}/523.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items() if v['overlap_max_pairs']} for c,d in records[tier]['clips'].items()},flush=True)
    OUT.write_text(json.dumps(records,indent=2)+'\n')
