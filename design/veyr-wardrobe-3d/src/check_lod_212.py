"""Re-import 212's three skinned cuts and sample the ladder reach.

At distance, the two material primitives combine sections into one mesh.
The named close groups are reconstructed as colour/weight/position subsets;
selected clearance tests are not whole-mesh or continuous collision tests.
"""
from pathlib import Path
import math,sys,json,hashlib
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence/212-ladder.json'
PATHS={'10m':ROOT/'rigged/212.glb','40m':ROOT/'lod/40m/212.glb','120m':ROOT/'lod/120m/212.glb'}

def check(tier,path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(path))
    rig,=[o for o in scene.objects if o.type=='ARMATURE']
    objects=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    for track in rig.animation_data.nla_tracks:track.mute=True
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    bpy.context.view_layer.update()
    selected={k:{} for k in ['belt','tail','tail_distal','seat']+[s+' '+k for s in ('Left','Right') for k in ('vest','brace','grip','arm')]}
    for ob in objects:
        ob.data.calc_loop_triangles()
        if tier=='10m':
            n={'Hardware belt':'belt','Spiral tail':'tail','Canvas seat':'seat'}.get(ob.name)
            for s in ('Left','Right'):
                n={s+' open vest':s+' vest',s+' front brace':s+' brace',s+' grip':s+' grip',
                   s+' pebbled arm':s+' arm'}.get(ob.name,n)
            if n:
                selected[n][ob]=[tuple(f.vertices) for f in ob.data.loop_triangles]
                if n=='tail':
                    selected['tail_distal'][ob]=[tuple(f.vertices) for f in ob.data.loop_triangles if sum((ob.matrix_world@ob.data.vertices[j].co).y for j in f.vertices)/3>.180]
        else:
            attr=ob.data.color_attributes.get('Color')
            if attr is None:continue
            groups={g.index:g.name for g in ob.vertex_groups}
            for f in ob.data.loop_triangles:
                p=sum((ob.matrix_world@ob.data.vertices[j].co for j in f.vertices),Vector())/3
                if attr.domain=='CORNER':q=sum((Vector(attr.data[l].color[:3]) for l in f.loops),Vector())/3
                else:q=sum((Vector(attr.data[l].color[:3]) for l in f.vertices),Vector())/3
                w={}
                for j in f.vertices:
                    for g in ob.data.vertices[j].groups:w[groups[g.group]]=w.get(groups[g.group],0)+g.weight/3
                side='Left' if p.x>0 else 'Right';d='.L' if p.x>0 else '.R'
                n=None
                if sum(v for k,v in w.items() if k.startswith('tail_'))>.8:n='tail'
                elif w.get('hand'+d,0)+w.get('Grip'+('L' if p.x>0 else 'R'),0)>.65:n=side+' grip'
                elif sum(v for k,v in w.items() if k.endswith(d) and any(t in k for t in ('shoulder','arm')))> .68 and q.y>q.x*.9:n=side+' arm'
                elif q.x>.20 and q.y<.34*q.x and q.z<.08 and .46<p.z<.85 and w.get('vest'+d,0)+w.get('chest',0)>.75:n=side+' vest'
                elif q.x>.34 and .28<q.y/q.x<.88 and .045<q.z<.32 and .47<p.z<.86 and -.21<p.y<.105 and .03<abs(p.x)<.15 and w.get('hips',0)+w.get('chest',0)>.9:n=side+' brace'
                elif w.get('hips',0)>.95 and .486<p.z<.531 and q.x<.22 and q.y<.15:n='belt'
                elif w.get('hips',0)>.95 and .31<p.z<.489 and q.x<.22 and q.y<.15:n='seat'
                if n:
                    selected[n].setdefault(ob,[]).append(tuple(f.vertices))
                    if n=='tail' and p.y>.180:selected['tail_distal'].setdefault(ob,[]).append(tuple(f.vertices))
    counts={k:sum(len(tris) for tris in d.values()) for k,d in selected.items()}
    assert all(counts.values()),(tier,counts)
    act=bpy.data.actions['action_212_ladder'];rig.animation_data.action=act;rig.animation_data.action_slot=act.slots[0]
    rows=[]
    for frame in range(65):
        scene.frame_set(frame)
        graph=bpy.context.evaluated_depsgraph_get();cache={}
        for ob in objects:
            ev=ob.evaluated_get(graph);cache[ob]=[ev.matrix_world@v.co for v in ev.data.vertices]
        def chunk(name):
            p=[];f=[]
            for ob,tris in selected[name].items():
                n=len(p);p+=cache[ob];f += [tuple(n+i for i in t) for t in tris]
            uniq=sorted({j for tri in f for j in tri})
            return BVHTree.FromPolygons(p,f,all_triangles=True),[p[j] for j in uniq]
        belt,beltpts=chunk('belt');tail,tailpts=chunk('tail');seat,seatpts=chunk('seat')
        distal,_=chunk('tail_distal')
        row={'frame':frame,'tail_seat_pairs':len(tail.overlap(seat)),
             'tail_distal_seat_pairs':len(distal.overlap(seat))}
        for side in ('Left','Right'):
            arm,armpts=chunk(side+' arm');vest,vestpts=chunk(side+' vest');brace,bracepts=chunk(side+' brace');hand,handpts=chunk(side+' grip')
            row[side]={
                'brace_span_mm':round(1000*(max(v.z for v in bracepts)-min(v.z for v in bracepts)),4),
                'brace_belt_nearest_vertex_mm':round(1000*min(belt.find_nearest(v)[3] for v in bracepts),4),
                'brace_belt_pairs':len(brace.overlap(belt)),
                'vest_hem_above_belt_mm':round(1000*(min(v.z for v in vestpts)-max(v.z for v in beltpts)),4),
                'arm_vest_overlap_pairs':len(arm.overlap(vest)),
                'hand_height_mm':round(1000*max(v.z for v in handpts),4),
                'rung_radial_nearest_vertex_mm':round(min(math.hypot(v.y*1000+218,v.z*1000-1101)-16 for v in handpts),4)}
        rows.append(row)
    summary={}
    for side in ('Left','Right'):
        summary[side]={k:[r[side][k] for r in (rows[0],rows[32])]+[min(r[side][k] for r in rows),max(r[side][k] for r in rows)] for k in rows[0][side]}
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'selection':'named close sections' if tier=='10m' else 'consolidated triangle centroid, vertex colour and dominant skin groups; approximate selected surface subsets',
            'triangles':counts,'samples':len(rows),'summary_columns':['start','middle','minimum','maximum'],'summary':summary,
            'tail_seat_overlap_frames':sum(r['tail_seat_pairs']>0 for r in rows),
            'tail_distal_seat_overlap_frames':sum(r['tail_distal_seat_pairs']>0 for r in rows),'frames':rows}
if __name__=='__main__':
    data={tier:check(tier,path) for tier,path in PATHS.items()}
    OUT.write_text(json.dumps(data,indent=2)+'\n')
    print({k:v['summary'] for k,v in data.items()},flush=True)
