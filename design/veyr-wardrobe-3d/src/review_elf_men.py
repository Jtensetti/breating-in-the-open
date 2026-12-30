"""Inspect exported Elf performers, actual toe hooks and review wire."""
from pathlib import Path
import math
import sys
import json
import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
import review_export as review
from check_elf_men import TESTS
from check_bear_actions import Frame
from build import setup as studio, look, render
from elf_men import FIT

review.CLEAR.update({code:pairs.copy() for code,pairs in TESTS.items()})
review.CLEAR['V109'] += [('Shoulder shell','Red locks'),('Shoulder shell','Neck band'),('Harness','hand')]
review.CLEAR['V209'] += [('coins','Watching eyes'),('Hat','ear rim'),('Curls','sleeve')]
review.CLEAR['V309'] += [('Head tails','Blue jacket'),('leg','hand'),('Apron bouquet','hand'),
                         ('Hip fringe','Left shoe'),('Blue jacket','hand')]
review.CLEAR['V409'] += [('Mantle braid','sleeve'),('Mantle braid','hand'),
                         ('Mantle braid','leg'),('Mantle lining','sleeve')]


def setup(code,*args):
    studio(2415,509,10.22,.993,.04,16)
    scene=bpy.context.scene
    scene.cycles.samples=4
    scene.cycles.max_bounces=2
    if code in ('V109','V309'):bpy.data.objects['Seamless stone'].hide_render=True


def rest(name):
    obj=bpy.data.objects[name]
    return [obj.matrix_world@v.co for v in obj.data.vertices]


def measure(code):
    # Re-open the binary independently. The common reviewer's boot name
    # filter does not include the performer's footwear.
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
    def basis(key):
        b=rig.pose.bones[key]
        return b.matrix@b.bone.matrix_local.inverted()
    U=FIT[int(code[1])-1][-1]/FIT[int(code[1])-1][-2]
    def drift(frame,part,joint,lo,hi):
        conversion=basis(joint).inverted()@rig.matrix_world.inverted()
        return max((conversion@v-u).length for u,v in zip(rest(part),frame.vertices(part)) if lo*U<u.z<hi*U)
    if code=='V109':
        y,z,r=[v*U for v in (-84.25,-8,8)]
        # Keep the outer boundary of the analytic cable inside the proxy.
        outer=r/math.cos(math.pi/96)
        tube=BVHTree.FromPolygons(
            [V((x,y+outer*math.cos(j*math.tau/96),z+outer*math.sin(j*math.tau/96)))
             for x in (-.6,.6) for j in range(96)],
            [(i,(i+1)%96,96+(i+1)%96,96+i) for i in range(96)])
    for name,clip in pose.items():
        action=bpy.data.actions[name]
        rig.animation_data.action=action
        rig.animation_data.action_slot=action.slots[0]
        floors=[]
        for tick in range(clip['last_frame']+1):
            frame=Frame(rig,objects,tick)
            floor={s:min(v.z for v in frame.vertices(s+' shoe')) for s in ('Left','Right')}
            floors.append(min(floor.values()))
            if not name.startswith('action_'):continue
            def gap(a,b):
                tree=frame.tree(b)
                return min(tree.find_nearest(v)[3] for v in frame.vertices(a))
            across=(frame.bone('upper_arm.L')-frame.bone('upper_arm.R')).normalized()
            yaw=math.degrees(math.atan2(across.y,across.x))
            row=dict(hip_height_m=frame.bone('hips').z)
            if code=='V109':
                tips=frame.vertices('Left claws')+frame.vertices('Right claws')
                row.update(upper_ink_drift_m=drift(frame,'Reed tattoos','chest',624,722),
                           strap_travel_m=drift(frame,'Harness','chest',624,722),
                           wire_crossings=len(tube.overlap(frame.tree('claws'))),
                           hook_gap_m=min(math.hypot(v.y-y,v.z-z)-r for v in tips),
                           under_wire_axis_m=z-min(v.z for v in tips),
                           upper_foot_m=max(floor.values()),
                           planted_foot_m=min(floor.values()),
                           root_x_m=frame.bone('hips').x)
            if code=='V209':
                coins=basis('head').inverted()@basis('coin_4.L')
                row.update(chest_turn_deg=yaw,
                           coin_deflection_deg=math.degrees(coins.to_quaternion().angle),
                           coin_clearance_m=min(gap(s+' coins','long ear') for s in ('Left','Right')),
                           curl_height_margin_m=min(p.z for p in frame.vertices('Curls'))
                                                 -max(p.z for p in frame.vertices('Watching eyes')))
            if code=='V309':
                n=basis('foot.L').to_3x3()@V((0,0,1))
                offset=V((0,0,-7*U))
                row.update(shin_drift_m=max(drift(frame,s+' leg','shin'+d,95,230)
                                             for s,d in [('Left','.L'),('Right','.R')]),
                           roll_deg=math.degrees(math.atan2(n.x,n.z)),
                           support_plane_gap_m=min((v-offset).dot(n) for v in frame.vertices('Left shoe'))-7*U,
                           travel_plane_gap_m=min((v-offset).dot(n) for v in frame.vertices('Right shoe'))-7*U,
                           trailing_foot_y_m=frame.bone('foot.R').y,
                           trailing_foot_height_m=floor['Right'])
            if code=='V409':
                relative=basis('thigh.R').inverted()@basis('hem')
                row.update(upper_fold_drift_m=drift(frame,'Left leg','thigh.L',311,385),
                           heel_lift_m=floor['Left'],
                           outer_hem_angle_deg=math.degrees(relative.to_quaternion().angle),
                           mantle_gap_m=gap('Mantle','leg'))
            series.append(row)
        clip['lowest_sole_m']=[round(fn(floors),5) for fn in (min,max)]
    def bounds(rows,key):
        return [round(fn(row[key] for row in rows),6) for fn in (min,max)]
    data['work_frame_count']=len(series)
    data['ranges']={k:bounds(series,k) for k in series[0]}
    print('FIT',code,json.dumps(data),flush=True)
    pose[next(k for k in pose if k.startswith('action_'))]['work_check']=data
    path.write_text(json.dumps(pose,indent=2)+'\n')
    if '--measure' not in sys.argv and code in ('V109','V309'):
        action=bpy.data.actions[next(k for k in pose if k.startswith('action_'))]
        rig.animation_data.action=action
        rig.animation_data.action_slot=action.slots[0]
        if code=='V109':
            scene.frame_set(20)
            bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=r,depth=1.6,
                        location=(0,y,z),rotation=(0,math.pi*.5,0))
            wire=bpy.context.object
            studio(868,528,.65,.089,.04,16)
            scene.camera.location=(6,-7,-1.7)
            look(scene.camera,(.1,-.114,.088))
            dest=path.with_name(code+'-cable.png')
        else:
            scene.frame_set(26)
            bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=7*U,depth=2.3,
                        location=(0,0,-7*U),rotation=(math.pi*.5,0,0))
            wire=bpy.context.object
            studio(868,710,1.52,.38,.04,16)
            scene.camera.location=(4,-8,-4)
            look(scene.camera,(-.08,-.199,.44))
            dest=path.with_name(code+'-rope.png')
        bpy.data.objects['Seamless stone'].hide_render=True
        surface=bpy.data.materials.new('Rig test fixture')
        surface.diffuse_color=(.17,.23,.27,1) if code=='V109' else (.52,.28,.09,1)
        wire.data.materials.append(surface)
        scene.cycles.samples=4
        scene.cycles.max_bounces=2
        render(dest)


def inspect(code):
    review.setup=lambda *args: setup(code,*args)
    review.inspect(code,'--measure' not in sys.argv,action_fraction={'V109':.31,'V409':.77}.get(code,.5))
    measure(code)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for code in args:
        if not code.startswith('-'):inspect(code)
