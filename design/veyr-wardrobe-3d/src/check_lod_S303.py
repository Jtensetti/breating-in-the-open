"""Re-import every Pear Grafter tier; audit raised sleeve and membrane clearance.
Each triangle is assigned by exact source provenance. Separate alpha mesh names
are retained from the close asset. This is exported skeletal mesh sampling, not
live cloth, continuous swept collision, nor a renderer performance measurement.
"""
from pathlib import Path
import bpy,sys,json,hashlib,itertools
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence/S303-motion.json'
WINGS=[s+' '+k for s in ('Left','Right') for k in ('long wing','lesser wing')]
sys.path.insert(0,str(ROOT/'src'))
from check_wing_interim import TESTS,UPPER,LOWER
PAIRS=TESTS['S303']+[(n,'Wing sockets') for n in WINGS]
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
            def reach(side):return max(abs(q.x)*1000 for k in WINGS if k.startswith(side) for q in ps[k])
            def wing_gap(k):return min(gap(n,ps[k]) for n in WINGS)
            def distance(v):return 1000*__import__('math').hypot(v.x,v.y+.405)-176
            row={'frame':frame,'floor_mm':round(1000*floor,5),'left_reach_mm':reach('Left'),'right_reach_mm':reach('Right'),
                 'wing_mutual_gap_mm':min(gap(n,ps[m]) for n,m in itertools.permutations(WINGS,2)),
                 'sleeve_wing_gap_mm':min(min(gap(n,ps[UPPER]),gap(UPPER,ps[n])) for n in WINGS),
                 'rosette_hand_gap_mm':gap('Rosette',ps['hand']),
                 'ribbon_hand_gap_mm':gap('Ribbon falls',ps['hand']),
                 'socket_gap_mm':min(min(gap(n,ps['Wing sockets']),gap('Wing sockets',ps[n])) for n in WINGS),
                 'bark_gap_mm':min(distance(v)for v in ps[UPPER]),'hand_gap_mm':min(distance(v)for v in ps['hand']),
                 'palm_depth_mm':-1000*min(v.y for v in ps['hand']),
                 'rung_height_mm':max(1000*min(v.z for v in ps[side+' shoe']) for side in ('Left','Right')),
                 'span_mm':1000*(max(v.x for n in WINGS for v in ps[n])-min(v.x for n in WINGS for v in ps[n]))}
            rows.append(row)
        keys=tuple(k for k in rows[0] if k!='frame')
        clips={'frames':len(rows),'contact':record,'controls':{k:[round(min(r[k] for r in rows),5),round(max(r[k] for r in rows),5)] for k in keys}}
        if action.name=='action_S303_reach_trunk':clips['frame_samples']=rows
        result[action.name]=clips
    assert sum(a['frames'] for a in result.values())==227,tier
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,
       'method':'exact named close sections / separately skinned membranes' if tier=='10m' else 'exported exact _SECTION provenance and separately skinned membranes','clips':result}
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records={}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/S303.glb' if tier=='10m' else f'lod/{tier}/S303.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items() if v['overlap_max_pairs']} for c,d in records[tier]['clips'].items()},flush=True)
    OUT.write_text(json.dumps(records,indent=2)+'\n')
