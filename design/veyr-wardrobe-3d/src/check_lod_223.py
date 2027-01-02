"""Re-import 223's three skinned cuts; sample button reaches and tail/hem.
Distance sections use merged colour/weight/position subsets. These are selected
pair tests at 30 Hz, not continuous collision, simulation, or whole-body tests.
"""
from pathlib import Path
import math,sys,json,hashlib
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'lod/evidence/223-buttons.json'
PATHS={'10m':ROOT/'rigged/223.glb','40m':ROOT/'lod/40m/223.glb','120m':ROOT/'lod/120m/223.glb'}
CENTRES={'High':Vector((.0381,-.0726,.5478)), 'Low':Vector((-.0486,-.085,.3966))}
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
    selected={k:{} for k in ('tail','tail_distal','socket','coat','shirt','High','Low','Left','Right')}
    for ob in objects:
        ob.data.calc_loop_triangles()
        if tier=='10m':
            n={'Spiral tail':'tail','Tail socket':'socket','Scarlet wrap jacket':'coat','Split linen shirt':'shirt',
               'High brass button':'High','Low brass button':'Low','Left gripping hand':'Left','Right gripping hand':'Right'}.get(ob.name)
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
                side='Left' if p.x>0 else 'Right';d='.L' if p.x>0 else '.R'
                n=None
                tailw=sum(v for k,v in w.items() if k.startswith(('tail','curl','TailGrip')))
                green=q.y>=q.x*.9 and q.x<.6 and q.z<.13
                if tailw>.1 and p.y>.035 and p.z<.33 and green:
                    if q.x>.21 and p.y<.105 and abs(p.x)<.022 and w.get('hips',0)>.05:n='socket'
                    else:n='tail'
                elif w.get('hand'+d,0)>.90 and green and p.z<.398:n=side
                elif .31<p.z<.59 and p.y<-.045 and q.x>.45 and q.y>.18 and q.z<.25 and w.get('spine',0)+w.get('chest',0)>.95:
                    k=min(CENTRES,key=lambda k:(p-CENTRES[k]).length)
                    if (p-CENTRES[k]).length<.023:n=k
                elif p.y>0 and abs(p.x)<.12 and .295<p.z<.47 and w.get('hand'+d,0)<.1:
                    if q.x>.12 and q.y<.16 and q.y<q.x*.4 and q.z<.1:n='coat'
                    elif q.x>.4 and q.y>.18 and q.z>.06 and q.y<q.x*.91:n='shirt'
                if n:
                    selected[n].setdefault(ob,[]).append(tuple(f.vertices))
                    if n=='tail' and p.y>.126:selected['tail_distal'].setdefault(ob,[]).append(tuple(f.vertices))
    counts={k:sum(len(tris) for tris in d.values()) for k,d in selected.items()}
    print('SECTIONS',tier,counts,flush=True)
    assert all(counts.values()),(tier,counts)
    act=bpy.data.actions['action_223_button'];rig.animation_data.action=act;rig.animation_data.action_slot=act.slots[0]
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
        row={'frame':frame}
        for a,b,key in [('High','Left','high_button_grip'),('Low','Right','low_button_grip'),
                        ('tail','shirt','tail_shirt'),('tail','coat','tail_coat'),
                        ('tail_distal','shirt','distal_tail_shirt'),('tail_distal','coat','distal_tail_coat'),
                        ('socket','shirt','socket_shirt')]:
            tree,pts=parts[a];other,_=parts[b]
            row[key]={'nearest_vertex_mm':round(1000*min(other.find_nearest(v)[3] for v in pts),4),
                      'intersecting_triangle_pairs':len(tree.overlap(other))}
        rows.append(row)
    summary={}
    for k in rows[0]:
        if k=='frame':continue
        row=min(rows,key=lambda r:r[k]['nearest_vertex_mm'])
        summary[k]={'minimum_vertex_gap_mm':row[k]['nearest_vertex_mm'],'minimum_frame':row['frame'],
                    'overlap_frames':sum(r[k]['intersecting_triangle_pairs']>0 for r in rows),
                    'max_intersecting_pairs':max(r[k]['intersecting_triangle_pairs'] for r in rows)}
    return {'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'selection':'named close sections' if tier=='10m' else 'consolidated triangle centroid, vertex colour, dominant skin groups; rear-hem and grip subsets',
            'triangles':counts,'samples':len(rows),'summary':summary,'frames':rows}
if __name__=='__main__':
    data={tier:check(tier,path) for tier,path in PATHS.items()}
    OUT.write_text(json.dumps(data,indent=2)+'\n')
    print({k:v['summary'] for k,v in data.items()},flush=True)
