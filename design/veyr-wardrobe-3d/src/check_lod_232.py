"""Measure actual re-imported crate carry contact; preserve the plate-specific stationary crate gauge."""
from pathlib import Path
import math,json,hashlib,sys
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from check_canal_actions import solid
OUT=ROOT/'lod/evidence/232-motion.json'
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
    _,_,parts=load(ROOT/'rigged/232.glb')
    return {o.name:surface(o) for o in parts}
def probe(path,refs,tier):
    scene,rig,parts=load(path)
    groups={};source_sections={}
    select={'tail':['Quay spiral'],'knot':['Right hip knot'],'front':['Front diagonal apron'],
            'rear':['Rear diagonal apron'],'sash':['Wound apple sash'],'left_grip':['Left grip'],'right_grip':['Right grip'],
            'knees':['Left gathered trouser leg','Right gathered trouser leg']}
    crate=solid((-157,-347,454),(157,-149,532))
    lo=Vector((-157,-347,454));hi=Vector((157,-149,532));centre=(lo+hi)/2;half=hi-centre
    def box_gap(points):
        ds=[tuple(abs(v[i]*1000-centre[i])-half[i] for i in range(3)) for v in points]
        return min(max(d) if max(d)<0 else sum(max(x,0)**2 for x in d)**.5 for d in ds)
    names={n:k for k,ns in select.items() for n in ns}
    for ob in parts:
        current={k:[] for k in select};groups[ob.name]=current;sections=[];source_sections[ob.name]=sections
        for tri in ob.data.loop_triangles:
            idx=tuple(tri.vertices);vs=[ob.data.vertices[i] for i in idx]
            p=sum((ob.matrix_world@v.co for v in vs),Vector())/3
            if tier=='10m':section=ob.name
            else:
                tags=ob.data.attributes['_SECTION'].data
                vals={round(tags[i].value) for i in idx}
                assert len(vals)==1,(tier,idx,vals)
                section=json.loads(ob['source_sections'])[str(vals.pop())]
            sections.append(section)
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
            ps={k:[] for k in select};fs={k:[] for k in select};floor=999;full_cross=0;cross_sections={}
            for ob in parts:
                ev=ob.evaluated_get(graph);coords=[ev.matrix_world@v.co for v in ev.data.vertices]
                floor=min(floor,min(v.z for v in coords))
                if action.name=="action_232_carry":
                    fulltree=BVHTree.FromPolygons(coords,[tuple(t.vertices) for t in ev.data.loop_triangles],all_triangles=True)
                    pairs=crate.overlap(fulltree);full_cross+=len(pairs)
                    for i,j in pairs:
                        section=source_sections[ob.name][j];cross_sections[section]=cross_sections.get(section,0)+1
                for k,ts in groups[ob.name].items():
                    if ts:
                        off=len(ps[k]);ps[k].extend(coords);fs[k].extend(tuple(off+i for i in t) for t in ts)
            verts={k:[ps[k][i] for i in sorted({i for t in fs[k] for i in t})] for k in ps}
            trees={k:BVHTree.FromPolygons(ps[k],fs[k],all_triangles=True) for k in ps}
            row={'frame':frame,'floor_mm':round(1000*floor,5)}
            row['knot_knee_gap_mm']=round(1000*min(trees['knees'].find_nearest(p)[-1] for p in verts['knot']),5)
            row['knot_knee_crossings']=len(trees['knot'].overlap(trees['knees']))
            row['tail_rear_apron_crossings']=len(trees['tail'].overlap(trees['rear']))
            if action.name=='action_232_carry':
                for k in ('left_grip','right_grip','front','sash','knot'):
                    row[k+'_crate_gap_mm']=round(box_gap(verts[k]),5)
                row['crate_crossings']=full_cross
                row['crate_crossing_sections']=cross_sections
            rows.append(row)
        result[action.name]={'frames':len(rows),'min_floor_mm':min(r['floor_mm'] for r in rows),
            'knot_knee_gap_mm':min(r['knot_knee_gap_mm'] for r in rows),
            'knot_knee_crossing_frames':[r['frame'] for r in rows if r['knot_knee_crossings']],
            'tail_rear_apron_crossing_frames':[r['frame'] for r in rows if r['tail_rear_apron_crossings']]}
        if action.name=='action_232_carry':
            for key in ('left_grip_crate_gap_mm','right_grip_crate_gap_mm','front_crate_gap_mm','sash_crate_gap_mm','knot_crate_gap_mm','crate_crossings'):
                result[action.name][key]=[rows[0][key],rows[32][key],min(r[key] for r in rows),max(r[key] for r in rows)]
            result[action.name]['crate_columns']=['start','middle','minimum','maximum']
            result[action.name]['frame_samples']=rows
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,
            'method':'exact named close sections' if tier=='10m' else 'exported per-vertex source-section provenance (_SECTION); all three vertices must match',
            'clips':result}
if __name__=='__main__':
    refs=source_refs()
    result={tier:probe(ROOT/p,refs,tier) for tier,p in [('10m','rigged/232.glb'),('40m','lod/40m/232.glb'),('120m','lod/120m/232.glb')]}
    OUT.write_text(json.dumps(result,indent=2)+'\n')
    for tier,value in result.items():
        a=value['clips']['action_232_carry']
        print(tier,value['triangles_by_section'],{k:v for k,v in a.items() if k!='frame_samples'},flush=True)
        assert 0<a['left_grip_crate_gap_mm'][1]<4 and 0<a['right_grip_crate_gap_mm'][1]<4
        assert 0<a['front_crate_gap_mm'][1]<3 and a['knot_crate_gap_mm'][2]>5
        assert a['knot_knee_gap_mm']>10 and a['crate_crossings'][3]==0
        assert not a['knot_knee_crossing_frames'] and not a['tail_rear_apron_crossing_frames']
        assert min(v['min_floor_mm'] for v in value['clips'].values())>-.01
