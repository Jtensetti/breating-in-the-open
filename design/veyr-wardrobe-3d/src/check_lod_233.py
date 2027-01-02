"""Re-import 233 and measure the threaded wooden toggle and independent bow ties.
Merged distance subsets are classified by rest position, colour and weights.
These tests do not establish continuous, physical fastening or whole-body clearance.
"""
from pathlib import Path
import math,sys,json,hashlib
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence/233-thread.json'
PATHS={'10m':ROOT/'rigged/233.glb','40m':ROOT/'lod/40m/233.glb','120m':ROOT/'lod/120m/233.glb'}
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
    selected={k:{} for k in ('tail','tail_distal','bow','apron','toggle','loop','grip')}
    for ob in objects:
        ob.data.calc_loop_triangles()
        if tier=='10m':
            n={'Curl':'tail','Cream apron bow':'bow','Left divided apron':'apron','Right divided apron':'apron',
               'Middle toggle':'toggle','Middle loop':'loop','Right gripping hand':'grip'}.get(ob.name)
            if n:
                selected[n][ob]=[tuple(f.vertices) for f in ob.data.loop_triangles]
                if n=='tail':
                    selected['tail_distal'][ob]=[tuple(f.vertices) for f in ob.data.loop_triangles if sum((ob.matrix_world@ob.data.vertices[j].co).y for j in f.vertices)/3>.126]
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
                n=None
                tailw=sum(v for k,v in w.items() if k.startswith(('tail','curl','TailGrip')))
                green=q.y>=q.x*.9 and q.x<.6 and q.z<.15
                if w.get('shuttle',0)>.95:n='toggle'
                elif .475<p.z<.510 and p.y<-.062 and abs(p.x)<.036 and .20<q.x<.36 and q.y<.14 and q.z<.08 and w.get('chest',0)>.9:n='loop'
                elif tailw>.50 and p.y>.077 and p.z<.365 and green:n='tail'
                elif w.get('hand.R',0)>.90 and green and p.z<.410:n='grip'
                elif p.y>.077 and abs(p.x)<.072 and .30<p.z<.44 and q.x>.45 and q.y>.34 and q.z>.14:n='bow'
                elif .19<p.z<.420 and (abs(p.x)>.065 or p.y<-.055) and (q.x>.4 and q.y>.18 or q.x>.25 and q.y<.15) and sum(v for k,v in w.items() if k.startswith(('skirt','vent','hips')))> .5:n='apron'
                if n:
                    selected[n].setdefault(ob,[]).append(tuple(f.vertices))
                    if n=='tail' and p.y>.126:selected['tail_distal'].setdefault(ob,[]).append(tuple(f.vertices))
    counts={k:sum(len(tris) for tris in d.values()) for k,d in selected.items()}
    print('SECTIONS',tier,counts,flush=True)
    assert all(counts.values()),(tier,counts)
    act=bpy.data.actions['action_233_thread'];rig.animation_data.action=act;rig.animation_data.action_slot=act.slots[0]
    rows=[]
    for frame in range(round(act.frame_range[1])+1):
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
        parts={n:chunk(n) for n in selected}
        def centre(name):
            pts=parts[name][1];return Vector([(min(v[k] for v in pts)+max(v[k] for v in pts))/2 for k in range(3)])
        hip=(rig.matrix_world@rig.pose.bones['hips'].head).z
        ends=[v.x for v in parts['bow'][1] if v.z<hip-.031]
        row={'frame':frame,'toggle_relative_eye_x_mm':round(1000*(centre('toggle').x-centre('loop').x),4),
             'left_tie_end_x_mm':round(max(ends)*1000,4) if ends else None,
             'right_tie_end_x_mm':round(min(ends)*1000,4) if ends else None}
        for a,b,key in [('toggle','loop','toggle_eye'),('toggle','grip','toggle_grip'),
                        ('tail','bow','tail_bow'),('tail','apron','tail_apron'),
                        ('tail_distal','bow','distal_tail_bow'),('tail_distal','apron','distal_tail_apron')]:
            tree,pts=parts[a];other,_=parts[b]
            row[key]={'nearest_vertex_mm':round(1000*min(other.find_nearest(v)[3] for v in pts),4),
                      'intersecting_triangle_pairs':len(tree.overlap(other))}
        rows.append(row)
    summary={}
    for k in ('toggle_eye','toggle_grip','tail_bow','tail_apron','distal_tail_bow','distal_tail_apron'):
        row=min(rows,key=lambda r:r[k]['nearest_vertex_mm'])
        summary[k]={'minimum_vertex_gap_mm':row[k]['nearest_vertex_mm'],'minimum_frame':row['frame'],
                    'overlap_frames':sum(r[k]['intersecting_triangle_pairs']>0 for r in rows),
                    'max_intersecting_pairs':max(r[k]['intersecting_triangle_pairs'] for r in rows)}
    for k in ('toggle_relative_eye_x_mm','left_tie_end_x_mm','right_tie_end_x_mm'):
        values=[r[k] for r in rows if r[k] is not None]
        summary[k]={'minimum':min(values),'maximum':max(values),'samples':len(values)}
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'selection':'named close sections' if tier=='10m' else 'consolidated triangle centroid, vertex colour, dominant skin groups; approximate selected surface subsets',
            'triangles':counts,'samples':len(rows),'summary':summary,'frames':rows}
if __name__=='__main__':
    data={tier:check(tier,path) for tier,path in PATHS.items()}
    OUT.write_text(json.dumps(data,indent=2)+'\n')
    print({k:v['summary'] for k,v in data.items()},flush=True)
