"""Re-import every distance tier and replay the real Ferry Bailiff signal.
Measure the distal tail against the coat and half cape and the forward jaw
against the neck collar. Near section ownership inferred by BVH and tail/hand
weights on merged exports; this is a sampled, not continuous, collision test."""
from pathlib import Path
import math,sys,hashlib,json
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence/241-motion.json'
def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene;s.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(path))
    rig,=[o for o in s.objects if o.type=='ARMATURE']
    parts=[o for o in s.objects if o.type=='MESH' and o.find_armature()==rig]
    for track in rig.animation_data.nla_tracks:track.mute=True
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    bpy.context.view_layer.update()
    return s,rig,parts
def surface(ob):
    return BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],
          [tuple(t.vertices) for t in ob.data.loop_triangles],all_triangles=True)
def source_refs():
    _,_,parts=load(ROOT/'rigged/241.glb')
    return {ob.name:surface(ob) for ob in parts}
def check(path,tier,refs):
    scene,rig,parts=load(path)
    groups={}
    select={'tail':['Curled tail'],'coat':['Left front and back coat panels','Right front and back coat panels'],
      'cape':['Royal half cape'],'collar':['Standing court collar and coat'],
      'head':['Head and throat','Facial scales and crest','Smile and eyes'],'signal':['Left scaled hand']}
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
                if ownership>.25:section='Curled tail'
                # The cape control is unique to the garment, unlike the coat.
                ownership=sum(g.weight for v in vs for g in v.groups if ob.vertex_groups[g.group].name.startswith('cape_'))/3
                if ownership>.25:section='Royal half cape'
                ownership=sum(g.weight for v in vs for g in v.groups if ob.vertex_groups[g.group].name=='head')/3
                if ownership>.70:section='Head and throat'
            if section in names:current[names[section]].append(idx)
    counts={k:sum(len(d[k]) for d in groups.values()) for k in select}
    assert min(counts.values())>0,counts
    # Forward chin samples use bind-pose coordinates and exclude the inserted throat.
    chin={}
    distal={}
    for ob in parts:
        g=groups[ob.name]
        chin[ob.name]=[i for i in {i for t in g['head'] for i in t} if (ob.matrix_world@ob.data.vertices[i].co).y<-.12 and (ob.matrix_world@ob.data.vertices[i].co).z<1.064]
        distal[ob.name]=[t for t in g['tail'] if min((ob.matrix_world@ob.data.vertices[i].co).y for i in t)>.17]
    assert sum(map(len,chin.values())) and sum(map(len,distal.values()))
    result={}
    for action in bpy.data.actions:
        rig.animation_data.action=action;rig.animation_data.action_slot=action.slots[0]
        rows=[]
        for frame in range(round(action.frame_range[1])+1):
            scene.frame_set(frame)
            graph=bpy.context.evaluated_depsgraph_get()
            ps={k:[] for k in select};fs={k:[] for k in select};floor=999
            ps['distal']=[];fs['distal']=[];jaw=[]
            for ob in parts:
                ev=ob.evaluated_get(graph);coords=[ev.matrix_world@v.co for v in ev.data.vertices]
                floor=min(floor,min(v.z for v in coords))
                jaw.extend(coords[i] for i in chin[ob.name])
                for k,ts in list(groups[ob.name].items())+[('distal',distal[ob.name])]:
                    if ts:
                        off=len(ps[k]);ps[k].extend(coords);fs[k].extend(tuple(off+i for i in t) for t in ts)
            verts={k:[ps[k][i] for i in sorted({i for t in fs[k] for i in t})] for k in ps}
            trees={k:BVHTree.FromPolygons(ps[k],fs[k],all_triangles=True) for k in ps}
            top=max(v.z for v in verts['head'])
            row={'frame':frame,'floor_mm':round(1000*floor,5),'signal_over_head_mm':round(1000*(max(v.z for v in verts['signal'])-top),5),
                 'wrist_over_head_mm':round(1000*((rig.matrix_world@rig.pose.bones['hand.L'].head).z-top),5),
                 'jaw_clearance_mm':round(1000*min(trees['collar'].find_nearest(v)[-1] for v in jaw),5)}
            for pair in [('distal','coat'),('distal','cape'),('tail','cape'),('signal','cape')]:
                a,b=pair;key=a+'_'+b
                row[key+'_overlaps']=len(trees[a].overlap(trees[b]))
                row[key+'_gap_mm']=round(1000*min(trees[b].find_nearest(v)[-1] for v in verts[a]),5)
            rows.append(row)
        keys=[k for k in rows[0] if k!='frame']
        result[action.name]={'frames':len(rows),'metrics':{k:[rows[0][k],rows[min(32,len(rows)-1)][k],min(r[k] for r in rows),max(r[k] for r in rows)] for k in keys},
                             'columns':['start','middle','minimum','maximum'],'samples':rows}
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'triangles_by_section':counts,
        'method':'nearest named close section plus exclusive joint ownership; distal tail y>0.17 m in bind pose; forward chin y<-.12 m,z<1.064 m',
        'clips':result}
if __name__=='__main__':
    refs=source_refs()
    result={tier:check(ROOT/p,tier,refs) for tier,p in [('10m','rigged/241.glb'),('40m','lod/40m/241.glb'),('120m','lod/120m/241.glb')]}
    OUT.write_text(json.dumps(result,indent=2)+'\n')
    for tier,value in result.items():
        a=value['clips']['action_241_signal']
        print(tier,value['triangles_by_section'],a['metrics'],flush=True)
        assert a['metrics']['signal_over_head_mm'][1]>40
        assert a['metrics']['jaw_clearance_mm'][2]>0
        assert all(m['metrics'][k][3]==0 for m in value['clips'].values() for k in m['metrics'] if k.endswith('overlaps'))
        assert min(v['metrics']['floor_mm'][2] for v in value['clips'].values())>-.5
