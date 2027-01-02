"""Re-import accepted plate 143 and both distance cuts; check the actual
deforming mesh for ear-to-hood, cape-to-boot, cape-to-body and plait-to-toggle
contacts. Each triangle subset is mapped from its authored component by exact
rest-space triangle centre. This is a sampled bake, not live collision physics.
"""
from pathlib import Path
import bpy,sys,json,hashlib
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_143 import build_parts
OUT=ROOT/'lod/evidence/143-motion.json'

def group(name):
    if name.startswith('Diagonal rain cape'):return 'cape'
    if name.startswith('Hood with two open side gussets'):return 'hood'
    if name.startswith('Joined shoulders'):return 'body'
    if name.startswith('Joined seat'):return 'legs'
    if name.startswith('Loop fastenings') or name.startswith('Toggle'):return 'fastening'
    for k in ('Left','Right'):
        for p,q in (('tapered ear','ear'),('boot and bindings','boot'),('plait and tie','plait'),('split coat hem','hem')):
            if name.startswith(k+' '+p):return q+k[0]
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
    rig,parts=build_parts(distance)
    info=[]
    for o in parts:
        for t in o.data.loop_triangles:
            points=[o.matrix_world@o.data.vertices[i].co for i in t.vertices]
            p=sum(points,Vector())/3
            info.append((p,group(o.name)))
    kd=KDTree(len(info))
    for i,(p,g) in enumerate(info):kd.insert(p,i)
    kd.balance()
    scene,rig,parts=load(ROOT/f'lod/{distance}m/143.glb')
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
    pairs=[('hood','earL'),('hood','earR'),('cape','bootL'),('cape','bootR'),
           ('fastening','plaitL'),('fastening','plaitR'),('cape','body'),('cape','legs'),
           ('cape','hemL'),('cape','hemR'),('cape','plaitL'),('cape','plaitR')]
    groups={k for pair in pairs for k in pair}
    counts={k:sum(len(mp.get(k,[])) for mp in mapping.values()) for k in groups}
    assert min(counts.values())>0,counts
    result={}
    for action in bpy.data.actions:
        rig.animation_data.action=action;rig.animation_data.action_slot=action.slots[0]
        floors=[];record={a+'/'+b:{'overlap_frames':[],'overlap_max_pairs':0,'min_vertex_clearance_mm':99999.} for a,b in pairs}
        for frame in range(round(action.frame_range[1])+1):
            scene.frame_set(frame)
            graph=bpy.context.evaluated_depsgraph_get()
            ps={k:[] for k in groups};fs={k:[] for k in groups};floor=999
            for o in parts:
                ev=o.evaluated_get(graph);coords=[ev.matrix_world@v.co for v in ev.data.vertices]
                floor=min(floor,min(v.z for v in coords))
                for k,tri in mapping[o.name].items():
                    if k not in ps:continue
                    off=len(ps[k]);ps[k].extend(coords);fs[k].extend(tuple(off+i for i in t) for t in tri)
            trees={k:BVHTree.FromPolygons(ps[k],fs[k],all_triangles=True) for k in ps}
            floors.append(round(floor*1000,4))
            ix={k:{i for t in fs[k] for i in t} for k in groups}
            for a,b in pairs:
                m=record[a+'/'+b];n=len(trees[a].overlap(trees[b]))
                if n:m['overlap_frames'].append(frame)
                m['overlap_max_pairs']=max(m['overlap_max_pairs'],n)
                gap=min(trees[a].find_nearest(ps[b][i])[-1] for i in ix[b])*1000
                m['min_vertex_clearance_mm']=min(m['min_vertex_clearance_mm'],round(gap,4))
        result[action.name]={'frames':len(floors),'floor_mm':[min(floors),max(floors)],'contact':record}
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'max_component_mapping_error_mm':err,'triangles_by_group':counts,'clips':result}

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records={}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/143.glb' if tier=='10m' else f'lod/{tier}/143.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items()} for c,d in records[tier]['clips'].items()},flush=True)
    OUT.write_text(json.dumps(records,indent=2)+'\n')
