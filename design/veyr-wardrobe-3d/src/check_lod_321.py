"""Actual reimported 321 clearance, independent membranes and saddle takeoff first stroke. Sampled triangle evidence only."""
from pathlib import Path
import bpy,sys,json,hashlib
from mathutils import Vector,Quaternion
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_321 import build_parts
OUT=ROOT/'lod/evidence/321-motion.json'

def group(name):
    for side in ('Left','Right'):
        for label in ('long','lesser'):
            if name.startswith(side+' '+label+' wing'):return side+' '+label+' wing'
        if name.startswith(side+' riding boot'):return side+' boot'
        if name.startswith(side+' sleeve'):return 'sleeve'
        if name.startswith(side+' plait'):return 'plait'
    for label,q in [('Split scout coat','coat'),('Poppy embroidery','poppy'),('Riding breeches','legs'),('Gold wing apertures','socket')]:
        if name.startswith(label):return q
    return 'other'

def socket_centres(rig):
    return {f'{side} {label} wing':rig.matrix_world@rig.pose.bones[('fore' if label=='long' else 'hind')+'_root.'+side[0]].head for side in ('Left','Right') for label in ('long','lesser')}
def actual_group(name,q,centres):
    g=group(name)
    if g=='socket':return 'socket '+min(centres,key=lambda k:(q-centres[k]).length_squared)
    return g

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
    info=[];centres=socket_centres(rig)
    for o in parts:
        for t in o.data.loop_triangles:
            points=[o.matrix_world@o.data.vertices[i].co for i in t.vertices]
            p=sum(points,Vector())/3
            info.append((p,actual_group(o.name,p,centres),points))
    kd=KDTree(len(info))
    for i,(p,g,points) in enumerate(info):kd.insert(p,i)
    kd.balance()
    scene,rig,parts=load(ROOT/f'lod/{distance}m/321.glb')
    mapping={};err=0.;used=set()
    for o in parts:
        a=[o.matrix_world@v.co for v in o.data.vertices]
        mp={}
        for t in o.data.loop_triangles:
            p=sum((a[i] for i in t.vertices),Vector())/3
            points=[a[i] for i in t.vertices]
            candidates=[(sum(min((q-x).length_squared for x in info[j][2]) for q in points),j,dist) for _,j,dist in kd.find_range(p,.00002) if j not in used]
            assert candidates,(distance,t.index,p)
            metric,idx,dd=min(candidates)
            assert metric<3*(.00002)**2,(distance,t.index,metric)
            used.add(idx);err=max(err,dd)
            mp.setdefault(info[idx][1],[]).append(tuple(t.vertices))
        mapping[o.name]=mp
    actual={g:sum(len(mp.get(g,[])) for mp in mapping.values()) for _,g,_ in info}
    authored={g:sum(g==i[1] for i in info) for g in actual}
    assert len(used)==len(info)
    assert authored==actual,(authored,actual)
    audit={}
    return scene,rig,parts,mapping,round(err*1000,7),audit

def probe(tier,path):
    if tier=='10m':
        scene,rig,parts=load(path)
        centres=socket_centres(rig);mapping={}
        for o in parts:
            mp={}
            for t in o.data.loop_triangles:
                q=sum((o.matrix_world@o.data.vertices[i].co for i in t.vertices),Vector())/3
                mp.setdefault(actual_group(o.name,q,centres),[]).append(tuple(t.vertices))
            mapping[o.name]=mp
        err=0;omitted={}
    else:
        scene,rig,parts,mapping,err,omitted=map_parts(int(tier[:-1]))
    from itertools import combinations,product
    names=[side+' '+label+' wing' for side in ('Left','Right') for label in ('long','lesser')]
    pairs=[('legs','coat'),('coat','Left boot'),('coat','Right boot'),('Left boot','Right boot')]+list(combinations(names,2))+list(product(names,['coat','poppy','plait','sleeve']))
    pairs += [(n,'socket '+q) for n in names for q in names]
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
            # Measure deployed span, lower rear skirt edge lift, foot datum
            # and each root pivot excursion in world space.
            ix={k:{i for t in fs[k] for i in t} for k in groups}
            wing=[ps[k][i] for k in names for i in ix[k]]
            record_row={'frame':frame,'wingspan_mm':round((max(p.x for p in wing)-min(p.x for p in wing))*1000,4)}
            rear=[ps['coat'][i] for i in ix['coat'] if ps['coat'][i].y>(rig.matrix_world@rig.pose.bones['hips'].head).y]
            record_row['rear_hem_min_mm']=round(min(p.z for p in rear)*1000,4) if rear else None
            record_row['feet_min_mm']=round(min(ps[k][i].z for k in ('Left boot','Right boot') for i in ix[k])*1000,4)
            roots={}
            for k in ('fore_root.L','fore_root.R','hind_root.L','hind_root.R'):
                pb=rig.pose.bones[k];q=rig.matrix_world@pb.matrix;roots[k]={'origin_mm':[round(v*1000,4) for v in q.translation],'quaternion':list(q.to_quaternion())}
            record_row['roots']=roots;transform.append(record_row)
            ix={k:{i for t in fs[k] for i in t} for k in groups}
            for a,b in pairs:
                m=record[a+'/'+b];n=len(trees[a].overlap(trees[b]))
                if n:m['overlap_frames'].append(frame)
                m['overlap_max_pairs']=max(m['overlap_max_pairs'],n)
                gap=min(trees[a].find_nearest(ps[b][i])[-1] for i in ix[b])*1000
                m['min_vertex_clearance_mm']=min(m['min_vertex_clearance_mm'],round(gap,4))
        result[action.name]={'frames':len(floors),'floor_mm':[min(floors),max(floors)],'contact':record,'control_excursion':transform}
        if action.name=='action_321_first_stroke':
            summary={'wing_span_mm':[min(r['wingspan_mm'] for r in transform),max(r['wingspan_mm'] for r in transform)],'rear_hem_min_mm':[min(r['rear_hem_min_mm'] for r in transform if r['rear_hem_min_mm'] is not None),max(r['rear_hem_min_mm'] for r in transform if r['rear_hem_min_mm'] is not None)],'foot_lift_peak_mm':max(r['feet_min_mm'] for r in transform)}
            for k in transform[0]['roots']:
                q=Quaternion(transform[0]['roots'][k]['quaternion']);summary[k+'_swing_deg']=round(max(q.rotation_difference(Quaternion(r['roots'][k]['quaternion'])).angle for r in transform)*180/3.14159265359,4)
            result[action.name]['takeoff']=summary

    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'max_component_mapping_error_mm':err,'source_to_export_triangle_count_difference_by_group':omitted,'triangles_by_group':counts,'clips':result}

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records=json.loads(OUT.read_text()) if OUT.is_file() else {}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/321.glb' if tier=='10m' else f'lod/{tier}/321.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items()} for c,d in records[tier]['clips'].items()},flush=True)
    for tier in records:
        assert records[tier]['sha256']==hashlib.sha256((ROOT/('rigged/321.glb' if tier=='10m' else f'lod/{tier}/321.glb')).read_bytes()).hexdigest()
    OUT.write_text(json.dumps(records,indent=2)+'\n')
