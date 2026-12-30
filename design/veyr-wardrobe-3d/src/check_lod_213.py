"""Re-import the actual First Snow GLBs and map surface triangles to authoring
parts by exact rest-space centroid. Measure sampled contact and the atlas sled
crouch on all five clips, including knee-pad centre and rear hem excursion.
"""
from pathlib import Path
import bpy,sys,json,hashlib
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_213 import build_parts
OUT=ROOT/'lod/evidence/213-motion.json'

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
    for name,o in parts.items():
        for t in o.data.loop_triangles:
            p=sum((o.matrix_world@o.data.vertices[i].co for i in t.vertices),Vector())/3
            info.append((p,name))
    kd=KDTree(len(info))
    for i,(p,g) in enumerate(info):kd.insert(p,i)
    kd.balance()
    scene,rig,parts=load(ROOT/f'lod/{distance}m/213.glb')
    mapping={};err=0.
    for o in parts:
        a=[o.matrix_world@v.co for v in o.data.vertices];mp={}
        for t in o.data.loop_triangles:
            p=sum((a[i] for i in t.vertices),Vector())/3
            _,idx,dd=kd.find(p);err=max(err,dd)
            assert dd<.00002,(distance,dd,t.index)
            mp.setdefault(info[idx][1],[]).append(tuple(t.vertices))
        mapping[o.name]=mp
    actual={g:sum(len(mp.get(g,[])) for mp in mapping.values()) for _,g in info}
    authored={g:sum(g==i[1] for i in info) for g in actual}
    # glTF discards triangles at coincident vertices; record any such delta.
    assert sum(actual.values())<=sum(authored.values())
    assert sum(authored.values())-sum(actual.values())<=16,(authored,actual)
    return scene,rig,parts,mapping,round(err*1000,7),authored,actual

def probe(tier,path):
    if tier=='10m':
        scene,rig,parts=load(path)
        mapping={o.name:{o.name:[tuple(t.vertices) for t in o.data.loop_triangles]} for o in parts}
        authored=actual={o.name:len(o.data.loop_triangles) for o in parts};err=0.
    else:scene,rig,parts,mapping,err,authored,actual=map_parts(int(tier[:-1]))
    pairs=[('Spiral tail','Mustard snow cape'),('Spiral tail','Olive smock'),
           ('Spiral tail','Left snow breeches'),('Spiral tail','Right snow breeches'),
           ('Spiral tail','Left round knee guard'),('Spiral tail','Right round knee guard'),
           ('Spiral tail','Left gripping hand'),('Spiral tail','Right gripping hand')]
    groups={k for pair in pairs for k in pair}
    counts={k:sum(len(mp.get(k,[])) for mp in mapping.values()) for k in groups}
    assert min(counts.values())>0,counts
    result={}
    for action in bpy.data.actions:
        rig.animation_data.action=None
        for pb in rig.pose.bones:pb.matrix_basis.identity()
        rig.animation_data.action=action;rig.animation_data.action_slot=action.slots[0]
        floors=[];rows=[];record={a+'/'+b:{'overlap_frames':[],'overlap_max_pairs':0,'min_vertex_clearance_mm':99999.} for a,b in pairs}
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
                gap=min(trees[b].find_nearest(ps[a][i])[-1] for i in ix[a])*1000
                m['min_vertex_clearance_mm']=min(m['min_vertex_clearance_mm'],round(gap,4))
            hip=(rig.matrix_world@rig.pose.bones['hips'].head).z
            cape=ps['Mustard snow cape']
            point=min(cape[i].z for i in ix['Mustard snow cape'] if cape[i].y>.065)-hip
            row={'hip_mm':hip*1000,'rear_point_relative_hip_mm':point*1000}
            for side in ('Left','Right'):
                k=side+' round knee guard';xs=[ps[k][i].x for i in ix[k]]
                shin=(rig.matrix_world@rig.pose.bones['shin.'+side[0]].head).x
                row[side+' lateral_offset_mm']=abs((min(xs)+max(xs))/2-shin)*1000
            rows.append(row)
        result[action.name]={'frames':len(floors),'floor_mm':[min(floors),max(floors)],'contact':record,
            'pose_ranges_mm':{k:[round(min(r[k] for r in rows),4),round(max(r[k] for r in rows),4)] for k in rows[0]}}
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'max_component_mapping_error_mm':err,
        'authored_triangles_by_part':authored,'imported_triangles_by_part':actual,'clips':result}

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records={}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/213.glb' if tier=='10m' else f'lod/{tier}/213.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items()} for c,d in records[tier]['clips'].items()},flush=True)
    OUT.write_text(json.dumps(records,indent=2)+'\n')
