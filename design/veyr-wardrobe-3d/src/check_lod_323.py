"""Re-import every young Cloud Orchard rider tier; audit the plate's wing and pouch action.
Each triangle is assigned by exact source provenance. Separate alpha mesh names
are retained from the close asset. This is exported skeletal mesh sampling, not
live cloth, continuous swept collision, nor a renderer performance measurement.
"""
from pathlib import Path
import bpy,sys,json,hashlib,itertools
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence/323-motion.json'
WINGS=[s+' '+k+' wing' for s in ('Left','Right') for k in ('long','lesser')]
UPPER='Joined shoulders sleeves wrists and palms';LOWER='Joined seat and gathered legs'
CLOTH=[UPPER,LOWER,'saddle skirt','meadow embroidery','waist straps','fingers','Hat band and trailing ribbons']
PAIRS=list(itertools.combinations(WINGS,2))+list(itertools.product(WINGS,CLOTH))+[
 ('Left boot and bindings','Right boot and bindings'),(LOWER,'saddle skirt'),(LOWER,'meadow embroidery'),
 ('fingers','saddle skirt'),('saddle skirt','boot and bindings'),
 ('feelers','Felt hat'),('feelers','Hat band and trailing ribbons'),('feelers','chin tie')]
GROUPS=set(sum((list(p) for p in PAIRS),[]))|{'Left bound slot','Right bound slot','Left meadow embroidery','Right meadow embroidery'}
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
            def movement(name):
                p=rig.pose.bones[name]
                return rig.matrix_world@p.matrix@p.bone.matrix_local.inverted()@rig.matrix_world.inverted()
            chest=movement('chest');hip=movement('hips').inverted()
            def drift(k):return 1000*max((chest@a-b).length for a,b in zip(rest[k],ps[k]))
            def pos(b):return rig.matrix_world@rig.pose.bones[b].head
            def gap(k,pts):return 1000*min(trees[k].find_nearest(p)[-1] for p in pts)
            row={'frame':frame,'floor_mm':round(1000*floor,5),'slot_drift_mm':max(drift(k) for k in ('Left bound slot','Right bound slot')),
                'fore_span_mm':1000*(pos('fore_tip.L')-pos('fore_tip.R')).length,
                'hind_span_mm':1000*(pos('hind_tip.L')-pos('hind_tip.R')).length,
                'seat_drop_mm':1000*(452*1.26/910-pos('hips').z),
                'embroidery_reach_mm':1000*max(abs((hip@p).x) for k in ('Left meadow embroidery','Right meadow embroidery') for p in ps[k]),
                'skirt_trouser_vertex_gap_mm':gap(LOWER,ps['saddle skirt']),
                'fore_socket_gap_mm':max(gap('Left bound slot',[pos('fore_root.L')]),gap('Right bound slot',[pos('fore_root.R')])),
                'hind_socket_gap_mm':max(gap('Left bound slot',[pos('hind_root.L')]),gap('Right bound slot',[pos('hind_root.R')]))}
            rows.append(row)
        keys=('floor_mm','slot_drift_mm','fore_span_mm','hind_span_mm','seat_drop_mm','embroidery_reach_mm','skirt_trouser_vertex_gap_mm','fore_socket_gap_mm','hind_socket_gap_mm')
        clips={'frames':len(rows),'contact':record,'controls':{k:[round(min(r[k] for r in rows),5),round(max(r[k] for r in rows),5)] for k in keys}}
        if action.name=='action_323_saddle_fold':clips['frame_samples']=rows
        result[action.name]=clips
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,
       'method':'exact named close sections / separately skinned membranes' if tier=='10m' else 'exported exact _SECTION provenance and separately skinned membranes','clips':result}
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records={}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/323.glb' if tier=='10m' else f'lod/{tier}/323.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items() if v['overlap_max_pairs']} for c,d in records[tier]['clips'].items()},flush=True)
    OUT.write_text(json.dumps(records,indent=2)+'\n')
