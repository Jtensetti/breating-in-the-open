"""Evaluate the four imported Knytling exports on integer clip frames."""
from pathlib import Path
import math
import sys
import json
import bpy
from mathutils import Vector as V
SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
import review_export as review
from check_knyt_women import TESTS
from check_bear_actions import Frame
from build import setup as studio, look, render
from knyt_women import U

review.CLEAR.update({code:pairs.copy() for code,pairs in TESTS.items()})
review.CLEAR['V102'] += [('Fixed grille','hand'),('Return wheel','hand'),('Fixed grille','guard'),
                         ('Return wheel','guard'),('guard','Jacket body'),('Wrist gauge','Fixed grille'),
                         ('Wrist gauge','Flow wheel'),('Wrist gauge','thigh case')]
review.CLEAR['V202'] += [('pearls','Standing collar'),('pearls','Jacket body')]
review.CLEAR['V302'] += [('Pleated ruff','Smile'),('hand','Notched waist')]
review.CLEAR['V402'] += [('shoe','Overlapping skirts'),('Grasping tail','Tassel setting')]


def setup(code,*args):
    studio(2415,345,10.22,.64,.035,16)
    scene=bpy.context.scene
    scene.cycles.samples=5
    scene.cycles.max_bounces=2


def rest(name):
    obj=bpy.data.objects[name]
    return [obj.matrix_world@v.co for v in obj.data.vertices]


def links(name):
    obj=bpy.data.objects[name]
    points=rest(name)
    return [(i,j,(points[i]-points[j]).length) for i,j in (edge.vertices for edge in obj.data.edges)
            if (points[i]-points[j]).length>1e-5]


def bands():
    obj=bpy.data.objects['Rainbow apron']
    mesh=obj.data
    coords=rest(obj.name)
    layer=mesh.color_attributes[0]
    groups={}
    for i,element in enumerate(layer.data):
        j=mesh.loops[i].vertex_index if layer.domain=='CORNER' else i
        groups.setdefault(tuple(round(c,4) for c in element.color),set()).add(j)
    assert len(groups)==7
    return [min(ids,key=lambda i:abs(coords[i].x)) for ids in groups.values()]


def measure(code):
    # Re-open the binary independently. The common reviewer's boot name
    # filter does not include shoes or platforms. Measure their actual geometry here.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(SRC.parent/'rigged'/(code+'.glb')))
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    objects=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    for track in rig.animation_data.nla_tracks:track.mute=True
    path=SRC.parent/'production'/'poses'/(code+'.json')
    pose=json.loads(path.read_text())
    series=[]
    data={}
    if code=='V302':indices=bands()
    if code=='V402':
        wire=links('Wire funnel')
        steps=[]
        airborne={s:False for s in ('Left','Right')}
    def basis(key):
        b=rig.pose.bones[key]
        return b.matrix@b.bone.matrix_local.inverted()
    def drift(frame,part,joint):
        conversion=basis(joint).inverted()@rig.matrix_world.inverted()
        return max((conversion@v-u).length for u,v in zip(rest(part),frame.vertices(part)))
    for name,clip in pose.items():
        action=bpy.data.actions[name]
        rig.animation_data.action=action
        rig.animation_data.action_slot=action.slots[0]
        floors=[]
        for tick in range(clip['last_frame']+1):
            frame=Frame(rig,objects,tick)
            floor={s:min(v.z for v in frame.vertices(s+(' platform' if code=='V402' else ' shoe')))
                   for s in ('Left','Right')}
            floors.append(min(floor.values()))
            if not name.startswith('action_'):continue
            hips=frame.bone('hips')
            def gap(a,b):
                tree=frame.tree(b)
                return min(tree.find_nearest(v)[3] for v in frame.vertices(a))
            row=dict(hip_height_m=hips.z)
            if code=='V102':
                axis=(basis('chest').inverted()@basis('valve')).to_3x3()@V((1,0,0))
                row.update(valve_turn_deg=math.degrees(math.atan2(axis.z,axis.x)),
                           handwheel_gap_m=gap('Left hand','Flow wheel'),
                           left_gauge_drift_m=drift(frame,'Wrist gauge','forearm.L'),
                           grille_drift_m=drift(frame,'Fixed grille','chest'),
                           return_wheel_drift_m=drift(frame,'Return wheel','chest'))
            if code=='V202':
                axis=(basis('hips').inverted()@basis('tail_0')).to_3x3()@V((1,0,0))
                angle=math.degrees(math.atan2(-axis.z,axis.x))
                if series:
                    while angle<series[-1]['tail_roll_deg']-180:angle+=360
                row.update(tail_roll_deg=angle,arch_gap_m=gap('Grasping tail','Scalloped edge'),
                           spiral_drift_m=max(drift(frame,s+' cap spiral','head') for s in ('Left','Right')),
                           pearl_travel_m=max(drift(frame,s+' pearls','head') for s in ('Left','Right')))
            if code=='V302':
                cloth=frame.vertices('Rainbow apron')
                palms=frame.tree('hand')
                clear=sum(palms.ray_cast(cloth[i],V((0,-1,1)).normalized())[0] is None for i in indices)
                row.update(ruff_gap_m=gap('Pleated ruff','Skull'),
                           hands_forward_m=min(hips.y-frame.bone('Grip'+s).y for s in ('L','R')),
                           apron_bands_clear_of_hands=clear)
            if code=='V402':
                for s in airborne:
                    if floor[s]>.003 and not airborne[s]:steps.append([s,tick])
                    airborne[s]=floor[s]>.003
                pts=frame.vertices('Wire funnel')
                axis=(frame.bone('thigh.L')-frame.bone('thigh.R')).normalized()
                row.update(yaw_deg=math.degrees(math.atan2(axis.y,axis.x)),
                           collar_drift_m=drift(frame,'Wire funnel','chest'),
                           collar_edge_strain=max(abs((pts[i]-pts[j]).length/d-1) for i,j,d in wire),
                           tassel_tail_gap_m=gap('Ivory tassel','Grasping tail'),
                           tassel_travel_m=drift(frame,'Ivory tassel','hips'))
            series.append(row)
        clip['lowest_sole_m']=[round(fn(floors),5) for fn in (min,max)]
    def bounds(rows,key):
        return [round(fn(row[key] for row in rows),6) for fn in (min,max)]
    data['work_frame_count']=len(series)
    data['ranges']={k:bounds(series,k) for k in series[0]}
    if code=='V102':
        data['handwheel_gap_during_turn_m']=bounds(series[21:46],'handwheel_gap_m')
    if code=='V302':
        data['seated_hands_forward_m']=bounds(series[22:47],'hands_forward_m')
    if code=='V402':
        data['platform_lifts']=steps
    print('FIT',code,json.dumps(data),flush=True)
    pose[next(k for k in pose if k.startswith('action_'))]['work_check']=data
    path.write_text(json.dumps(pose,indent=2)+'\n')
    if code in ('V102','V302') and '--measure' not in sys.argv:
        action=bpy.data.actions[next(k for k in pose if k.startswith('action_'))]
        rig.animation_data.action=action
        rig.animation_data.action_slot=action.slots[0]
        scene.frame_set(32)
        height=.76 if code=='V102' else .45
        span=.58 if code=='V102' else .74
        studio(770,615,span,height,.2,16)
        scene.cycles.samples=6
        scene.cycles.max_bounces=2
        camera=scene.camera
        camera.location=(-6,-12,1.9) if code=='V102' else (0,-9,10)
        look(camera,(0,-.13,height))
        render(path.with_name(code+('-wheel.png' if code=='V102' else '-lap.png')))


def inspect(code):
    review.setup=lambda *args: setup(code,*args)
    review.inspect(code,'--measure' not in sys.argv)
    measure(code)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for code in args:
        if not code.startswith('-'):inspect(code)
