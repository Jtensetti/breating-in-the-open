"""Re-import 222 distance cuts and test the original sitting action against the same box gauge and fitted tail port. All integer frame samples are retained for the plate action."""
from pathlib import Path
import math,json,hashlib,sys
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from check_canal_actions import solid
OUT=ROOT/'lod/evidence/222-motion.json'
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
def surface(ob):
    return BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],
        [tuple(t.vertices) for t in ob.data.loop_triangles],all_triangles=True)
def source_refs():
    _,_,parts=load(ROOT/'rigged/222.glb')
    return {o.name:surface(o) for o in parts}
def probe(path,refs,tier):
    scene,rig,parts=load(path)
    groups={}
    select={'tail':['Curl'],'seat':['Seat and tail root'],'piping':['Rear piping'],
      'skirts':['Left skirt','Right skirt'],'hem':['Bound hem'],'legs':['Left leg','Right leg'],
      'boots':['Left ankle boot','Right ankle boot']}
    stool=solid((-54,18,0),(54,148,102))
    lo=Vector((-54,18,0));hi=Vector((54,148,102));centre=(lo+hi)/2;half=hi-centre
    def box_gap(points):
        ds=[tuple(abs(v[i]*1000-centre[i])-half[i] for i in range(3)) for v in points]
        return min(max(d) if max(d)<0 else sum(max(x,0)**2 for x in d)**.5 for d in ds)
    names={n:k for k,ns in select.items() for n in ns}
    for ob in parts:
        current={k:[] for k in select};groups[ob.name]=current
        for tri in ob.data.loop_triangles:
            idx=tuple(tri.vertices);vs=[ob.data.vertices[i] for i in idx]
            p=sum((ob.matrix_world@v.co for v in vs),Vector())/3
            if tier=='10m':section=ob.name
            else:
                section=min(refs,key=lambda k:refs[k].find_nearest(p)[-1])
                ownership=sum(g.weight for v in vs for g in v.groups if ob.vertex_groups[g.group].name.startswith('tail_'))/3
                if ownership>.20:section='Curl'
            if section in names:current[names[section]].append(idx)
    counts={k:sum(len(d[k]) for d in groups.values()) for k in select}
    assert min(counts.values())>0,counts
    result={}
    for action in bpy.data.actions:
        rig.animation_data.action=action;rig.animation_data.action_slot=action.slots[0]
        rows=[]
        for frame in range(round(action.frame_range[1])+1):
            scene.frame_set(frame)
            graph=bpy.context.evaluated_depsgraph_get()
            ps={k:[] for k in select};fs={k:[] for k in select};floor=999
            for ob in parts:
                ev=ob.evaluated_get(graph);coords=[ev.matrix_world@v.co for v in ev.data.vertices]
                floor=min(floor,min(v.z for v in coords))
                for k,ts in groups[ob.name].items():
                    if ts:
                        off=len(ps[k]);ps[k].extend(coords);fs[k].extend(tuple(off+i for i in t) for t in ts)
            verts={k:[ps[k][i] for i in sorted({i for t in fs[k] for i in t})] for k in ps}
            trees={k:BVHTree.FromPolygons(ps[k],fs[k],all_triangles=True) for k in ps}
            def bone(name):return rig.matrix_world@rig.pose.bones[name].head
            def axis(name):return (rig.matrix_world@rig.pose.bones[name].tail-bone(name)).normalized()
            row={'frame':frame,'floor_mm':round(1000*floor,5),'hip_mm':round(1000*bone('hips').z,4),
                 'knee_flex_deg':round(math.degrees(axis('thigh.L').angle(axis('shin.L'))),5)}
            for k in ('piping','seat','skirts','hem'):
                row[k+'_overlap_triangle_pairs']=len(trees['tail'].overlap(trees[k]))
                row[k+'_nearest_tail_mm']=round(1000*min(trees[k].find_nearest(p)[-1] for p in verts['tail']),4)
            if action.name=='action_222_sit':
                row['tail_stool_gap_mm']=round(box_gap(verts['tail']),4)
                row['seat_gap_mm']=round(box_gap(verts['seat']),4)
                row['stool_crossings_by_section']={k:len(stool.overlap(trees[k])) for k in ('seat','legs','boots','tail','skirts','hem')}
                row['stool_crossings']=sum(row['stool_crossings_by_section'].values())
            rows.append(row)
        result[action.name]={'frames':len(rows),'min_floor_mm':min(r['floor_mm'] for r in rows),
           'hip_mm':[rows[0]['hip_mm'],min(r['hip_mm'] for r in rows),max(r['hip_mm'] for r in rows)],
           'knee_flex_deg':[rows[0]['knee_flex_deg'],max(r['knee_flex_deg'] for r in rows)]}
        for k in ('piping','seat','skirts','hem'):
            result[action.name][k]={'overlap_frames':[i for i,r in enumerate(rows) if r[k+'_overlap_triangle_pairs']],
            'min_overlap_triangle_pairs':min(r[k+'_overlap_triangle_pairs'] for r in rows),
            'minimum_tail_vertex_gap_mm':min(r[k+'_nearest_tail_mm'] for r in rows)}
        if action.name=='action_222_sit':
            for key in ('tail_stool_gap_mm','seat_gap_mm','stool_crossings'):
                result[action.name][key]=[rows[0][key],rows[32][key],min(r[key] for r in rows),max(r[key] for r in rows)]
            result[action.name]['stool_columns']=['start','middle','minimum','maximum']
            result[action.name]['frame_samples']=rows
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,
            'method':'exact named close sections' if tier=='10m' else 'nearest reviewed section at triangle centroid, plus any >20% tail joint influence',
            'clips':result}
if __name__=='__main__':
    refs=source_refs()
    result={tier:probe(ROOT/p,refs,tier) for tier,p in [('10m','rigged/222.glb'),('40m','lod/40m/222.glb'),('120m','lod/120m/222.glb')]}
    OUT.write_text(json.dumps(result,indent=2)+'\n')
    for tier,value in result.items():
        a=value['clips']['action_222_sit']
        print(tier,value['triangles_by_section'],{k:v for k,v in a.items() if k!='frame_samples'},flush=True)
        assert a['piping']['minimum_tail_vertex_gap_mm']>10
        assert a['seat']['min_overlap_triangle_pairs']>0
        assert a['stool_crossings'][3]==0 and a['tail_stool_gap_mm'][2]>40
        assert a['knee_flex_deg'][1]>100
        assert not a['skirts']['overlap_frames'] and not a['hem']['overlap_frames']
        assert min(v['min_floor_mm'] for v in value['clips'].values())>-.01
