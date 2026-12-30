"""Re-import 211 distance rigs; test the actual sampled tail sweep against the
elevated satchel and the plate's existing review-only longitudinal rail gauge.

Selection after material consolidation uses nearest reviewed source section,
cross-checked with named tail-bone influences. No new rail physics is claimed.
"""
from pathlib import Path
import math,json,hashlib
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence/211-motion.json'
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
    _,_,parts=load(ROOT/'rigged/211.glb')
    return {o.name:surface(o) for o in parts}
def probe(path,refs,tier):
    scene,rig,parts=load(path)
    groups={}
    select={
      'tail':['Tail socket and upward coil'],'satchel':['Canvas line satchel'],
      'hands':['Left climbing hand','Right climbing hand'],
      'puttees':['Left puttees','Right puttees'],
      'shoes':['Left open shoe','Right open shoe']}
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
                if ownership>.20:section='Tail socket and upward coil'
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
            root=(rig.matrix_world@rig.pose.bones['tail_0'].matrix).translation
            grip=(rig.matrix_world@rig.pose.bones['TailGrip'].matrix).translation
            row={'frame':frame,'floor_mm':round(1000*floor,5),'tail_reach_mm':round(1000*(grip-root).length,4)}
            for k in ('satchel','hands','puttees','shoes'):
                row[k+'_overlap_triangle_pairs']=len(trees['tail'].overlap(trees[k]))
                row[k+'_nearest_tail_mm']=round(1000*min(trees[k].find_nearest(p)[-1] for p in verts['tail']),4)
            if action.name=='action_211_reach_rail':
                row['rail_vertex_clearance_mm']=round(min(math.hypot(p.x*1000+225,p.z*1000-410)-15 for p in verts['tail'] if p.y>.09),4)
            rows.append(row)
        result[action.name]={'frames':len(rows),'min_floor_mm':min(r['floor_mm'] for r in rows),
           'tail_reach_mm':[min(r['tail_reach_mm'] for r in rows),max(r['tail_reach_mm'] for r in rows)]}
        for k in ('satchel','hands','puttees','shoes'):
            result[action.name][k]={'overlap_frames':[i for i,r in enumerate(rows) if r[k+'_overlap_triangle_pairs']],
            'minimum_tail_vertex_gap_mm':min(r[k+'_nearest_tail_mm'] for r in rows)}
        if action.name=='action_211_reach_rail':
            result[action.name]['rail_vertex_clearance_mm']=[rows[0]['rail_vertex_clearance_mm'],rows[32]['rail_vertex_clearance_mm'],min(r['rail_vertex_clearance_mm'] for r in rows),max(r['rail_vertex_clearance_mm'] for r in rows)]
            result[action.name]['rail_gauge_columns']=['start','middle','minimum','maximum']
        if action.name=='action_211_reach_rail':result[action.name]['frame_samples']=rows
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,
            'method':'exact named close sections' if tier=='10m' else 'nearest reviewed section at triangle centroid, plus any >20% tail joint influence',
            'clips':result}
if __name__=='__main__':
    refs=source_refs()
    result={tier:probe(ROOT/p,refs,tier) for tier,p in [('10m','rigged/211.glb'),('40m','lod/40m/211.glb'),('120m','lod/120m/211.glb')]}
    OUT.write_text(json.dumps(result,indent=2)+'\n')
    for tier,value in result.items():
        a=value['clips']['action_211_reach_rail']
        print(tier,value['triangles_by_section'],{k:v for k,v in a.items() if k!='frame_samples'},flush=True)
