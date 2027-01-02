"""Re-import close and both Ferry LODs, map authored component triangles exactly, and measure baked contact and ferry crossing. Not a live solver."""
from pathlib import Path
import bpy,sys,json,hashlib
from mathutils import Vector,Quaternion
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_243 import build_parts
OUT=ROOT/'lod/evidence/243-motion.json'

def group(name):
    for p,q in (('Port spiral','tail'),('Ferry bag','bag'),('Satchel strap','strap'),('Three toggles','toggles'),('Ticket pocket','pocket'),('Violet shoulder cape','cape'),('Tunic lining','lining'),('Folded hood','hood'),('Tail socket','socket'),('Round skull','head'),('Pale jaw','head')):
        if name.startswith(p):return q
    for k in ('Left','Right'):
        for p,q in (('cap sleeve','cap'),('under sleeve','sleeve'),('gripping hand','hand'),('ferry boot','boot'),('gathers','leg'),('divided coat','coat')):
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
            info.append((p,group(o.name),points))
    kd=KDTree(len(info))
    for i,(p,g,points) in enumerate(info):kd.insert(p,i)
    kd.balance()
    scene,rig,parts=load(ROOT/f'lod/{distance}m/243.glb')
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
        mapping={o.name:{group(o.name):[tuple(t.vertices) for t in o.data.loop_triangles]} for o in parts}
        err=0;omitted={}
    else:
        scene,rig,parts,mapping,err,omitted=map_parts(int(tier[:-1]))
    pairs=[('tail',p) for p in ('bag','strap','handL','handR','coatL','coatR','legL','legR','lining')]
    pairs += [(h,p) for h in ('handL','handR') for p in ('bag','strap','toggles','pocket')]
    pairs += [('toggles','strap'),('toggles','pocket'),('cape','capR'),('cape','sleeveR'),('cape','coatR'),('cape','coatL'),('bootL','bootR'),('bag','legL'),('bag','legR')]
    # Socket and bag strap are intentionally registered attachments; sleeve–cape
    # and cloth pairs are measured even where the accepted close rig clips.
    pairs += [('tail','socket'),('bag','strap'),('hood','head')]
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
            # Measure positions of actual skin vertices plus approved foot bone
            # transforms. Ferry platform is an implied flat z=0 review plane.
            row={'frame':frame}
            for k,side in (('L','L'),('R','R')):
                pb=rig.pose.bones['foot.'+side]
                world=rig.matrix_world@pb.matrix
                verts=[ps['boot'+k][i] for i in {i for tri in fs['boot'+k] for i in tri}]
                zmin=min(v.z for v in verts)
                sole=[v for v in verts if v.z-zmin<.005]
                row['foot_'+k]={'origin_mm':[round(v*1000,4) for v in world.translation],
                  'quaternion':list(world.to_quaternion()),'sole_min_mm':round(zmin*1000,4),
                  'sole_contact_vertices':len(sole),'sole_spread_mm':round((max(v.z for v in sole)-zmin)*1000,4)}
            bc=sum([ps['bag'][i] for i in {i for tri in fs['bag'] for i in tri}],Vector())/len({i for tri in fs['bag'] for i in tri})
            tc=sum([ps['tail'][i] for i in {i for tri in fs['tail'] for i in tri}],Vector())/len({i for tri in fs['tail'] for i in tri})
            row['bag_centre_mm']=[round(v*1000,4) for v in bc];row['tail_centre_mm']=[round(v*1000,4) for v in tc]
            transform.append(row)
            ix={k:{i for t in fs[k] for i in t} for k in groups}
            for a,b in pairs:
                m=record[a+'/'+b];n=len(trees[a].overlap(trees[b]))
                if n:m['overlap_frames'].append(frame)
                m['overlap_max_pairs']=max(m['overlap_max_pairs'],n)
                gap=min(trees[a].find_nearest(ps[b][i])[-1] for i in ix[b])*1000
                m['min_vertex_clearance_mm']=min(m['min_vertex_clearance_mm'],round(gap,4))
        result[action.name]={'frames':len(floors),'floor_mm':[min(floors),max(floors)],'contact':record,'control_excursion':transform}
        if action.name=='action_243_ferry':
            summary={}
            for side in ('L','R'):
                a=transform[0]['foot_'+side];b=transform[-1]['foot_'+side]
                summary[side]={'forward_travel_mm':round(a['origin_mm'][1]-b['origin_mm'][1],4),
                  'ending_rotation_delta_deg':round(Quaternion(a['quaternion']).rotation_difference(Quaternion(b['quaternion'])).angle*180/3.14159265359,4),
                  'peak_lift_mm':round(max(r['foot_'+side]['origin_mm'][2] for r in transform)-a['origin_mm'][2],4),
                  'landing_sole_min_mm':b['sole_min_mm'],'landing_sole_spread_mm':b['sole_spread_mm'],'landing_sole_contact_vertices':b['sole_contact_vertices']}
            summary['bag_tail_centroid_dist_mm']=[round(v,4) for v in (min((Vector(r['bag_centre_mm'])-Vector(r['tail_centre_mm'])).length for r in transform),max((Vector(r['bag_centre_mm'])-Vector(r['tail_centre_mm'])).length for r in transform))]
            result[action.name]['ferry_crossing']=summary

    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'max_component_mapping_error_mm':err,'source_to_export_triangle_count_difference_by_group':omitted,'triangles_by_group':counts,'clips':result}

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['10m','40m','120m']
    records={}
    for tier in args:
        records[tier]=probe(tier,ROOT/('rigged/243.glb' if tier=='10m' else f'lod/{tier}/243.glb'))
        print('CONTACT',tier,{c:{k:v['overlap_max_pairs'] for k,v in d['contact'].items()} for c,d in records[tier]['clips'].items()},flush=True)
    OUT.write_text(json.dumps(records,indent=2)+'\n')
