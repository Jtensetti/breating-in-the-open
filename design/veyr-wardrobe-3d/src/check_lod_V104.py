"""Re-import every Signal in the Fog tier; audit harness and membrane clearances.
Each triangle is assigned by exact source provenance. Separate alpha mesh names
are retained from the close asset. This is exported skeletal mesh sampling, not
live cloth, continuous swept collision, nor a renderer performance measurement.
"""
from pathlib import Path
import bpy,sys,json,hashlib,itertools
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence/V104-motion.json'
COMMON=[('Porcelain','sleeve'),('Porcelain','hand'),('hand','leg'),('Left shoe','Right shoe'),('Left hand','Right hand'),('Left boot','Right boot')]
PAIRS=COMMON+[(p,q) for p in ('translucent shell','seam') for q in ('hand','leg','shoe','boot')]+[('Folding collar','Porcelain'),('Folding collar','lens'),('Storm hood','lens'),('hand','Cerise skirt'),('Left lens','Porcelain'),('Right lens','Porcelain'),('Left translucent shell','Right translucent shell')]
TARGETS=['Folding collar','Storm hood','Cross wrap','Head band','Left translucent shell','Right translucent shell']
GROUPS=set(sum((list(p) for p in PAIRS),[])+TARGETS)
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
                if name==k or name.endswith(k) or (k=='boot' and name.endswith((' greaves',' heel'))) or (k.endswith(' boot') and name.startswith(k.split()[0]+' ') and name.endswith((' greaves',' heel'))):current.setdefault(k,[]).append(idx)
    # Compact per-section indexing avoids duplication and nearest distance to irrelevant vertices.
    compact={}
    for ob in parts:
        for k,tri in mapping[ob.name].items():
            ids=sorted({i for t in tri for i in t});remap={i:j for j,i in enumerate(ids)}
            compact[ob.name,k]=(ids,[tuple(remap[i] for i in t) for t in tri])
            rest[k].extend(ob.matrix_world@ob.data.vertices[i].co for i in ids)
    counts={k:sum(len(tr) for (o,s),(_,tr) in compact.items() if s==k) for k in GROUPS}
    assert min(counts.values())>0,counts
    result={}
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
            def gap(k,pts):return 1000*min(trees[k].find_nearest(p)[-1] for p in pts)
            head=rig.pose.bones['head']
            direction=((rig.matrix_world @ head.matrix @ head.bone.matrix_local.inverted() @ rig.matrix_world.inverted()).to_3x3()@Vector((0,-1,0))).normalized()
            rear=[p for p in ps['Cerise skirt'] if p.y>0]
            rear_visible=sum(trees['translucent shell'].ray_cast(p,Vector((0,1,0)),.6)[0] is not None for p in rear)/len(rear)
            row={'frame':frame,'floor_mm':round(1000*floor,5),'gaze_down_deg':__import__('math').degrees(direction.angle(Vector((0,0,1))))-90,
                 'collar_lift_mm':rig.pose.bones['collar'].location.length*1000,
                 'rear_cerise_behind_shell_fraction':rear_visible,
                 'shell_fold_deg':__import__('math').degrees(rig.pose.bones['edge.L'].matrix_basis.to_quaternion().angle)}
            for side in ('Left','Right'):
                lens=side+' lens';at=max(ps[lens],key=lambda p:p.dot(direction))
                row[side+'_obstructed']=sum(trees[n].ray_cast(at,direction,1)[0]is not None for n in TARGETS)
                row[side+'_collar_gap_mm']=gap('Folding collar',ps[lens])
            rows.append(row)
        keys=tuple(k for k in rows[0] if k!='frame')
        clips={'frames':len(rows),'contact':record,'controls':{k:[round(min(r[k] for r in rows),5),round(max(r[k] for r in rows),5)] for k in keys}}
        if action.name=='action_V104_signal':clips['frame_samples']=rows
        result[action.name]=clips
    assert sum(a['frames'] for a in result.values())==227,tier
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,
       'method':'exact named close sections / separately skinned membranes' if tier=='10m' else 'exported exact _SECTION provenance and separately skinned membranes','clips':result}
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records={}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/V104.glb' if tier=='10m' else f'lod/{tier}/V104.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items() if v['overlap_max_pairs']} for c,d in records[tier]['clips'].items()},flush=True)
    OUT.write_text(json.dumps(records,indent=2)+'\n')
