"""Review the exported Hornfolk snow and evening outfits against temporary scenery."""
from math import degrees
from pathlib import Path
import json
import sys
import bpy
import numpy as np
from mathutils import Vector as V

SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
from check_bear_actions import Frame
from check_horn_snow import TESTS
from review_horn_garden import bounds,box
import review_export as review

for code,pairs in TESTS.items():
    review.CLEAR[code]=pairs.copy()
review.CLEAR['V120']+=[('point 1','shoe'),('point 2','shoe')]
review.CLEAR['V220']+=[('hand','boot thistle'),('Rolled fleece','sleeve')]
review.CLEAR['V320']+=[('Ivory apron','shoe'),('Right apron wing','leg'),
                       ('Buttonhole stitch','heel'),('Left split skirt','heel')]
review.CLEAR['V420']+=[('copper tiers','heel'),('copper flounces','heel'),
                       ('Left copper flounces','Right copper flounces')]

# All test fixtures use metres. Each seat has a slab, a back and two end supports.
BENCH=(.215,.682,-.412,-.347,.154,.197)
SEAT=.455
CENTRES=(-.757,0,.757)


def scenery(code):
    if code=='V320':
        return [BENCH]+[(x-.025,x+.025,BENCH[2],BENCH[3],0,BENCH[4]) for x in (.268,.63)]
    if code=='V420':
        pieces=[]
        for x in CENTRES:
            pieces.extend([(x-.318,x+.318,.323,.812,SEAT-.042,SEAT),
                           (x-.318,x+.318,.792,.827,SEAT,.943)])
            for s in (-1,1):
                pieces.append((x+s*.272-.023,x+s*.272+.023,.364,.629,0,SEAT-.042))
        return pieces
    return []


def pieces_after_weld(mesh):
    # glTF may split a cord at UV islands. Join coincident vertices for the
    # connectivity test without changing the imported geometry.
    key=[tuple(round(v,6) for v in point.co) for point in mesh.vertices]
    edges={p:[] for p in key}
    for edge in mesh.edges:
        i,j=edge.vertices
        edges[key[i]].append(key[j])
        edges[key[j]].append(key[i])
    groups=0
    while edges:
        groups+=1
        stack=[next(iter(edges))]
        while stack:
            stack.extend(edges.pop(stack.pop(),()))
    return groups


def measure(code,f):
    def angle(name):
        return degrees(f.rig.pose.bones[name].matrix_basis.to_quaternion().angle)
    if code=='V120':
        values={}
        cape=f.tree('Closed cape')
        for side,s in (('Right',-1),('Left',1)):
            for j in range(3):
                key='point'+str(j)+'.'+side[0]
                values[key+'_angle_deg']=angle(key)
                values[key+'_lowest_m']=min(v.z for v in f.vertices(side+' point '+str(j)))
            values[side+'_coverage']=sum(
                cape.ray_cast(V((0,0,z)),V((s,0,0)),.54)[0] is not None
                for z in (.77,.86,.95,1.04,1.13,1.22))
        return values
    if code=='V220':
        values={}
        for side in ('Left','Right'):
            d='.'+side[0]
            cord=side+' racing cord'
            foot=side+' shoe'
            if side=='Right':
                # The dark boot mesh section also contains the opposite back vine.
                # Verify that this embroidery remains on the jacket in the stride.
                vine=[p for p in f.vertices('Right boot thistle') if p.z>.74]
                values['back_vine_vertices']=len(vine)
                values['back_vine_gap_m']=max((f.tree('Fitted jacket').find_nearest(p)[3] for p in vine),default=None)
            values[side+'_knee_deg']=degrees(f.axis('thigh'+d).angle(f.axis('shin'+d)))
            values[side+'_boot_contacts']=len(f.tree(cord).overlap(f.tree(foot)))
            values[side+'_cord_pieces']=pieces_after_weld(f.mesh[cord].data)
            points=f.vertices(cord)
            leg=f.tree(side+' leg')
            values[side+'_cord_max_distance_m']=max(leg.find_nearest(p)[3] for p in points)
            values[side+'_cord_to_binding_m']=min(f.tree(foot).find_nearest(p)[3] for p in points)
        return values
    if code=='V320':
        toe=f.vertices('Left shoe')
        return dict(knee_height_m=f.bone('shin.L').z,sole_height_m=min(v.z for v in toe),
                    sole_above_bench_m=min(v.z for v in toe)-BENCH[5],
                    toe_past_far_edge_m=BENCH[2]-min(p.y for p in toe),
                    ankle_past_far_edge_m=BENCH[2]-f.bone('foot.L').y,
                    ankle_inside_bench_m=f.bone('foot.L').x-BENCH[0])
    out={}
    for side,s in (('Right',-1),('Left',1)):
        train=f.vertices(side+' copper tiers')+f.vertices(side+' copper flounces')
        boot=f.vertices(side+' shoe')
        low=[s*p.x for p in train if p.z<.48]
        out[side+'_span_m']=max(s*p.x for p in train)
        heights=[p.z-SEAT for p in train if .439<s*p.x<1.075 and .323<p.y<.812]
        out[side+'_seat_coverage']=sum(z>=0 for z in heights)
        out[side+'_over_seat_m']=min(heights) if heights else None
        out[side+'_boot_opening_m']=min(low)-max(s*p.x for p in boot) if low else None
    out['hip_height_m']=f.bone('hips').z
    pouch=f.vertices('Fitted jacket')+f.vertices('Left leg')+f.vertices('Right leg')
    under=[p.z-SEAT for p in pouch if abs(p.x)<.318 and .323<=p.y<=.812]
    # Include triangle edges crossing the front of the centre cushion.
    # Their intersection with the leading edge falls below the vertices.
    if under:
        for name in ('Left leg','Right leg','Fitted jacket'):
            verts=f.vertices(name)
            for ed in f.mesh[name].data.edges:
                a,b=(verts[i] for i in ed.vertices)
                if (a.y-.323)*(b.y-.323)<0:
                    at=a.lerp(b,(.323-a.y)/(b.y-a.y))
                    if abs(at.x)<.318:under.append(at.z-SEAT)
    out['seat_gap_m']=min(under) if under else None
    return out


def probe(code):
    path=SRC.parent/'production'/'poses'/(code+'.json')
    data=json.loads(path.read_text())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(SRC.parent/'rigged'/(code+'.glb')))
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    objects=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    for track in rig.animation_data.nla_tracks:track.mute=True
    buffers={o.name:np.empty(len(o.data.vertices)*3,np.float32) for o in objects}
    fixtures=[bounds(spec) for spec in scenery(code)]
    for name,item in data.items():
        a=bpy.data.actions[name]
        rig.animation_data.action=a
        rig.animation_data.action_slot=a.slots[0]
        work=name.startswith('action_')
        if work and fixtures:
            if code=='V320':
                label=' / Bench'
                targets=('Left split skirt','Buttonhole stitch','shoe','heel','leg','Ivory apron')
            else:
                label=' / Seats'
                targets=('leg','Fitted jacket','heel','shoe','hand','copper tiers','copper flounces','silk loop')
            for target in targets:item['crossings'][target+label]=[]
        floor=[]
        soles=[]
        rows=[]
        for tick in range(item['last_frame']+1):
            f=Frame(rig,objects,tick)
            lows={}
            for part,o in f.mesh.items():
                flat=buffers[part]
                o.data.vertices.foreach_get('co',flat)
                m=o.matrix_world[2]
                z=flat[0::3]*m[0]+flat[1::3]*m[1]+flat[2::3]*m[2]+m[3]
                assert np.isfinite(z).all()
                lows[part]=float(z.min())
            floor.append(min((z,part,tick) for part,z in lows.items()))
            soles.append(min(lows[side+' shoe'] for side in ('Left','Right')))
            if not work:continue
            if fixtures:
                for target in targets:
                    hits=sum(len(fix.overlap(f.tree(target))) for fix in fixtures)
                    if hits:item['crossings'][target+label].append([tick,hits])
            rows.append(measure(code,f))
        z,part,frame=min(floor)
        item['ground_check']=dict(frames=len(floor),min_mm=round(z*1000,3),part=part,frame=frame)
        item['lowest_sole_m']=[round(fn(soles),5) for fn in (min,max)]
        if z<-.00001:print('GROUND',code,name,item['ground_check'],flush=True)
        if work:
            ranges={}
            for key in rows[0]:
                real=[r[key] for r in rows if r[key] is not None]
                ranges[key]=[round(fn(real),6) for fn in (min,max)] if real else None
            samples={str(i):{k:round(v,5) if v is not None else None for k,v in rows[i].items()}
                     for i in range(0,len(rows),8)}
            stats=dict(work_frame_count=len(rows),ranges=ranges,samples=samples)
            if code=='V120':
                stats['peak_frames']={key:min(range(len(rows)),key=lambda i:-rows[i][key])
                                      for key in rows[0] if key.endswith('_angle_deg')}
            item['work_check']=stats
            print('MEASURE',code,ranges,flush=True)
            print('TEST',code,{k:len(v) for k,v in item['crossings'].items() if v},flush=True)
    path.write_text(json.dumps(data,indent=2)+'\n')


def decorate(code,scene,studio):
    original=list(scene.objects)
    size=len(original)//7
    assert len(original)==7*size
    if code=='V420':
        # The train at full span is much wider than the seven-view studio.
        widths=[1.32]*4+[2.78,1.51,2.78,2.78]
    else:
        widths=[1.46]*(7 if code=='V120' else 8)
    width=sum(widths)
    centres=[sum(widths[:i])+.5*w-width/2 for i,w in enumerate(widths)]
    if len(widths)>7:
        original_cell=5 if code=='V220' else 4
        # The last view duplicates the action with the temporary fixture in place.
        for obj in original[original_cell*size:(original_cell+1)*size]:
            other=obj.copy()
            scene.collection.objects.link(other)
            other.location.x+=centres[-1]-(original_cell-3)*1.46
        if code=='V220':
            box((-.701,.701,.51,.55,0,2.02),(.88,.96,1),centres[-1])
            box((-.701,.701,-.51,.51,-.005,0),(.88,.96,1),centres[-1])
        else:
            for j,part in enumerate(scenery(code)):
                tone=(.285,.117,.059) if code=='V320' else (
                    (.22,.04,.031) if j%4<2 else (.105,.055,.028))
                box(part,tone,centres[-1])
    for i,obj in enumerate(original):
        obj.location.x+=centres[i//size]-(i//size-3)*1.46
    top=2.06 if code=='V220' else 1.99
    studio(round(212*width),round(212*top),width,top*.5-.025,.052,16)


def inspect(code):
    studio=review.setup
    def setup(width,height,span,z,tilt,samples):
        scene=bpy.context.scene
        decorate(code,scene,studio)
        scene.cycles.samples=4 if code=='V120' else 3
        scene.cycles.max_bounces=2
    review.setup=setup
    try:review.inspect(code,'--measure' not in sys.argv)
    finally:review.setup=studio
    probe(code)


def panel_test(code):
    # Compare triangles within the continuous cloth. Rejoin coincident edges
    # at UV seams in the rest coordinates only when deciding adjacency.
    part={'V120':'Closed cape','V320':'Left split skirt'}[code]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(SRC.parent/'rigged'/(code+'.glb')))
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    obj=bpy.data.objects[part]
    for track in rig.animation_data.nla_tracks:track.mute=True
    key=[tuple(round(v,6) for v in point.co) for point in obj.data.vertices]
    faces=[set(key[i] for i in tri.vertices) for tri in obj.data.loop_triangles]
    count=0
    for a in bpy.data.actions:
        rig.animation_data.action=a
        rig.animation_data.action_slot=a.slots[0]
        for tick in range(round(a.frame_range[1])+1):
            f=Frame(rig,[obj],tick)
            tree=f.tree(part)
            hits=sum(1 for i,j in tree.overlap(tree) if j>i and faces[i].isdisjoint(faces[j]))
            if hits:
                raise ValueError(f'{code} {part}, {a.name}, frame {tick}: {hits} crossings')
            count+=1
    print('PANEL',code,part,count,'frames',flush=True)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for code in args:
        if code.startswith('-'):continue
        if '--panels' in args:panel_test(code)
        else:inspect(code)
