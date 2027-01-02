"""Exact reimported 332 motion, independent membrane clearances, and original press-pedal control. Sampled triangle evidence, not live collision physics."""
from pathlib import Path
import bpy,sys,json,hashlib,os
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_332 import build_parts
OUT=Path(os.environ.get('MOTION_OUT',str(ROOT/'lod/evidence/332-motion.json')))

def group(name):
    for side in ('Left','Right'):
        for label in ('long','lesser'):
            if name.startswith(side+' '+label+' wing'):return side+' '+label+' wing'
        for text,kind in [('orchard shoe','shoe'),('gathered breeches','legs'),('wing roots','hinges'),('orchard embroidery','embroidery'),('turned cuff','cuff'),('leather side toggles','toggle')]:
            if name.startswith(side+' '+text):return kind+side[0]
        if name.startswith(side+' forearm'):return 'arms'
        if name.startswith(side+' hand'):return 'hands'
        if name.startswith(side+' loose sleeve'):return 'sleeve'
    for text,kind in [('Forest waistcoat','vest'),('Pointed hide apron','apron'),('Red waist wrap','waist'),('Left hip knot','knot'),('Press cloth ties','ties'),('Open linen shirt','shirt'),('Seat','seat'),('Orchard worker torso','torso')]:
        if name.startswith(text):return kind
    return 'other'

def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(path))
    scene=bpy.context.scene
    rig,=[o for o in scene.objects if o.type=='ARMATURE']
    parts=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for pb in rig.pose.bones:pb.matrix_basis.identity()
    bpy.context.view_layer.update()
    return scene,rig,parts

def map_parts(distance):
    rig,parts,wings=build_parts(distance)
    info=[]
    for o in parts:
        for t in o.data.loop_triangles:
            points=[o.matrix_world@o.data.vertices[i].co for i in t.vertices]
            p=sum(points,Vector())/3
            info.append((p,group(o.name)))
    kd=KDTree(len(info))
    for i,(p,g) in enumerate(info):kd.insert(p,i)
    kd.balance()
    scene,rig,parts=load(ROOT/f'lod/{distance}m/332.glb')
    mapping={};err=0.
    for o in parts:
        a=[o.matrix_world@v.co for v in o.data.vertices]
        mp={}
        for t in o.data.loop_triangles:
            p=sum((a[i] for i in t.vertices),Vector())/3
            _,idx,dd=kd.find(p)
            err=max(err,dd)
            assert dd<.00002,(distance,dd,t.index)
            mp.setdefault(info[idx][1],[]).append(tuple(t.vertices))
        mapping[o.name]=mp
    actual={g:sum(len(mp.get(g,[])) for mp in mapping.values()) for _,g in info}
    authored={g:sum(g==i[1] for i in info) for g in actual}
    assert authored==actual,(authored,actual)
    return scene,rig,parts,mapping,round(err*1000,7)

def probe(tier,path):
    if tier=='10m':
        scene,rig,parts=load(path)
        mapping={o.name:{group(o.name):[tuple(t.vertices) for t in o.data.loop_triangles]} for o in parts}
        err=0
    else:
        scene,rig,parts,mapping,err=map_parts(int(tier[:-1]))
    from itertools import combinations,product
    names=[s+' '+n+' wing' for s in ('Left','Right') for n in ('long','lesser')]
    pairs=list(combinations(names,2))+list(product(names,['arms','hands','vest','apron','waist','knot','sleeve','embroidery','cuff','shirt']))+[
        ('shoeL','shoeR'),('legsL','legsR'),('apron','legs'),('apron','arms'),('apron','hands'),('knot','hands'),('cuff','vest')]
    if tier=='10m' or tier=='40m':pairs.append(('apron','seat'))
    merge={'legs':('legsL','legsR'),'embroidery':('embroideryL','embroideryR'),'cuff':('cuffL','cuffR')}
    groups={k for pair in pairs for k in pair}|{'hingesL','hingesR','waist','knot','ties','legsR'}
    def expanded(g):return [g]+[a for a,items in merge.items() if g in items]
    counts={k:sum(len(tri) for mp in mapping.values() for g,tri in mp.items() if k in expanded(g)) for k in groups}
    assert min(counts.values())>0,counts
    result={}
    for action in bpy.data.actions:
        rig.animation_data.action=action;rig.animation_data.action_slot=action.slots[0]
        floors=[];transform=[];record={a+'/'+b:{'overlap_frames':[],'overlap_max_pairs':0,'min_vertex_clearance_mm':99999.} for a,b in pairs}
        for frame in range(round(action.frame_range[1])+1):
            scene.frame_set(frame)
            graph=bpy.context.evaluated_depsgraph_get()
            ps={k:[] for k in groups};fs={k:[] for k in groups};floor=999;full=[]
            for o in parts:
                ev=o.evaluated_get(graph);coords=[ev.matrix_world@v.co for v in ev.data.vertices]
                floor=min(floor,min(v.z for v in coords))
                full.append((coords,[tuple(t.vertices) for t in ev.data.loop_triangles]))
                for g,tri in mapping[o.name].items():
                    for k in expanded(g):
                        if k not in ps:continue
                        off=len(ps[k]);ps[k].extend(coords);fs[k].extend(tuple(off+i for i in t) for t in tri)
            trees={k:BVHTree.FromPolygons(ps[k],fs[k],all_triangles=True) for k in ps}
            floors.append(round(floor*1000,4))
            ix={k:{i for t in fs[k] for i in t} for k in groups}
            wing_points=[ps[n][i] for n in names for i in ix[n]]
            def gap(a,b):
                return min(trees[b].find_nearest(ps[a][i])[-1] for i in ix[a])*1000
            def height(k,max_or_min):return max_or_min(ps[k][i].z for i in ix[k])
            def pos(key):return rig.matrix_world@rig.pose.bones[key].head
            transform.append({'frame':frame,'pedal_knee_mm':round(1000*pos('shin.R').z,4),
               'pedal_foot_mm':round(1000*pos('foot.R').z,4),
               'apron_tip_mm':round(height('apron',min)*1000,4),
               'apron_breeches_gap_mm':round(gap('apron','legs'),4),
               'knot_waist_gap_mm':round(gap('knot','waist'),4),
               'wingspan_mm':round((max(p.x for p in wing_points)-min(p.x for p in wing_points))*1000,4),
               'socket_gap_mm':round(1000*max(trees['hinges'+s].find_nearest(pos(root+'.'+s))[-1] for s in ('L','R') for root in ('fore_root','hind_root')),4)})
            for a,b in pairs:
                m=record[a+'/'+b];n=len(trees[a].overlap(trees[b]))
                if n:m['overlap_frames'].append(frame)
                m['overlap_max_pairs']=max(m['overlap_max_pairs'],n)
                clearance=min(gap(a,b),gap(b,a))
                m['min_vertex_clearance_mm']=min(m['min_vertex_clearance_mm'],round(clearance,4))
        result[action.name]={'frames':len(floors),'floor_mm':[min(floors),max(floors)],'contact':record,'control_excursion':transform}
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'max_component_mapping_error_mm':err,'triangles_by_group':counts,'clips':result}

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records=json.loads(OUT.read_text()) if OUT.is_file() else {}
    assert all(v.get('sha256') for v in records.values())
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/332.glb' if tier=='10m' else f'lod/{tier}/332.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items()} for c,d in records[tier]['clips'].items()},flush=True)
    for tier in records:
        path=ROOT/('rigged/332.glb' if tier=='10m' else f'lod/{tier}/332.glb')
        assert records[tier]['sha256']==hashlib.sha256(path.read_bytes()).hexdigest(),tier
    OUT.write_text(json.dumps(records,indent=2)+'\n')
