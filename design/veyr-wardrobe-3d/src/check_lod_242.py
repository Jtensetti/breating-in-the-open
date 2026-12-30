"""Re-import accepted plate 242 and both distance cuts; check the actual
deforming mesh for the original tail, oilskin, hood, rope and limb
contact pairs; measure the beam crouch and reach against the original fixture. Each triangle subset is mapped from its authored component by exact
rest-space triangle centre. This is a sampled bake, not live collision physics.
"""
from pathlib import Path
import bpy,sys,json,hashlib
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_242 import build_parts
OUT=ROOT/'lod/evidence/242-motion.json'

def group(name):
    if name.startswith('Speckled coil'):return 'tail'
    if name.startswith('Linen undershirt'):return 'linen'
    if 'slate wrap' in name:return 'wrap'
    if name.startswith('Double rope belt'):return 'belt'
    if name.startswith('Knotted rope ends'):return 'ends'
    if name.startswith('Folded hood'):return 'hood'
    if name.startswith('Muzzle and throat') or name.startswith('Mottled cheek pebbles') or name.startswith('Granite spots') or name.startswith('Smile and eyes'):return 'head'
    if name.startswith('Cropped oilskin') or name.startswith('Canal vine'):return 'cape'
    for k in ('Left','Right'):
        for p,q in (('full sleeve','sleeve'),('mottled hand','hand'),('dock boot','boot'),('tucked breeches','leg')):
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
    scene,rig,parts=load(ROOT/f'lod/{distance}m/242.glb')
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
    pairs=[('tail','linen'),('tail','wrap'),('tail','belt'),('tail','ends'),('hood','head'),('hood','sleeveL'),('hood','sleeveR'),
           ('sleeveL','cape'),('sleeveR','cape'),('sleeveL','belt'),('sleeveR','belt'),('handL','ends'),('handR','ends'),
           ('handL','belt'),('handR','belt'),('linen','legL'),('linen','legR'),('handL','head'),('handR','head'),
           ('handL','hood'),('handR','hood'),('bootL','bootR'),('tail','hood')]
    groups={k for pair in pairs for k in pair}
    counts={k:sum(len(mp.get(k,[])) for mp in mapping.values()) for k in groups}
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
                for k,tri in mapping[o.name].items():
                    if k not in ps:continue
                    off=len(ps[k]);ps[k].extend(coords);fs[k].extend(tuple(off+i for i in t) for t in tri)
            trees={k:BVHTree.FromPolygons(ps[k],fs[k],all_triangles=True) for k in ps}
            floors.append(round(floor*1000,4))
            hips=rig.pose.bones['hips'];thigh=rig.pose.bones['thigh.L'];shin=rig.pose.bones['shin.L']
            transform.append({'frame':frame,'hip_height_mm':round((rig.matrix_world@hips.head).z*1000,4),
              'knee_flex_deg':round((thigh.tail-thigh.head).angle(shin.tail-shin.head)*180/3.141592653589793,4),
              'hood_height_mm':round(max(ps['hood'][i].z for tri in fs['hood'] for i in tri)*1000,4),
              'head_over_hood_mm':round((max(ps['head'][i].z for tri in fs['head'] for i in tri)-max(ps['hood'][i].z for tri in fs['hood'] for i in tri))*1000,4),
              'reaching_hand_mm':round(max(ps['handL'][i].z for tri in fs['handL'] for i in tri)*1000,4)})
            if action.name=='action_242_beam':
                lo=Vector((.169,-.258,.860));hi=Vector((.393,-.028,.974));centre=(lo+hi)*.5;half=(hi-lo)*.5
                corners=[Vector((x,y,z)) for z in (lo.z,hi.z) for y in (lo.y,hi.y) for x in (lo.x,hi.x)]
                beam=BVHTree.FromPolygons(corners,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)])
                def gap(q):
                    d=[abs(q[k]-centre[k])-half[k] for k in range(3)]
                    return max(d) if max(d)<0 else sum(max(x,0)**2 for x in d)**.5
                transform[-1]['beam_hand_gap_mm']=round(min(gap(ps['handL'][i]) for tri in fs['handL'] for i in tri)*1000,4)
                transform[-1]['beam_crossings']=sum(len(beam.overlap(BVHTree.FromPolygons(coords,tris,all_triangles=True))) for coords,tris in full)
            ix={k:{i for t in fs[k] for i in t} for k in groups}
            for a,b in pairs:
                m=record[a+'/'+b];n=len(trees[a].overlap(trees[b]))
                if n:m['overlap_frames'].append(frame)
                m['overlap_max_pairs']=max(m['overlap_max_pairs'],n)
                gap=min(trees[a].find_nearest(ps[b][i])[-1] for i in ix[b])*1000
                m['min_vertex_clearance_mm']=min(m['min_vertex_clearance_mm'],round(gap,4))
        result[action.name]={'frames':len(floors),'floor_mm':[min(floors),max(floors)],'contact':record,'control_excursion':transform}
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'max_component_mapping_error_mm':err,'triangles_by_group':counts,'clips':result}

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records={}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/242.glb' if tier=='10m' else f'lod/{tier}/242.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items()} for c,d in records[tier]['clips'].items()},flush=True)
    OUT.write_text(json.dumps(records,indent=2)+'\n')
