"""Inspect exported line transfer, bell sleeves and pearl turn."""
from pathlib import Path
import math
import sys
import json
import bpy
from mathutils import Vector as V
SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
import review_export as review
from check_elf_summer import TESTS
from check_bear_actions import Frame
from build import setup as studio, look, render
from elf_summer import FIT

review.CLEAR.update({code:pairs.copy() for code,pairs in TESTS.items()})
review.CLEAR['S101'] += [('Left shoe','Right shoe'),('Left yellow tabs','Hinge'),
                         ('Left gathered cuff','Mechanical root'),('Left gathered cuff','Left sleeve'),
                         ('Right gathered cuff','Right sleeve'),('Left yellow tabs','Upper casing'),
                         ('Left hand','Right hand')]
review.CLEAR['S301'] += [('Sash tails','leg'),('Sash tails','shoe'),('hand','Slit skirt'),
                         ('hand','leg'),('Rosette','leg'),('Rosette','Left sleeve'),
                         ('Silk brush','Bodice')]
review.CLEAR['S401'] += [('String','shoe'),('String','leg'),('String','Slit skirt'),
                         ('Long pearls','laces'),('Long pearls','Right sleeve'),
                         ('Long pearls','Left sleeve'),('Long pearls','Slit piping'),
                         ('Slit skirt','hand'),('Jewel mantle','leg'),('Mantle pearls','leg')]


def setup(*args):
    studio(2415,509,10.22,.993,.04,16)
    scene=bpy.context.scene
    scene.cycles.samples=4
    scene.cycles.max_bounces=2


def mean(pts):
    return sum(pts,V())/len(pts)


def measure(code):
    # Re-open the binary independently so the contact report covers the
    # actual exported skin and the same frame interval used by the renderer.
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
    def rest(name):
        obj=bpy.data.objects[name]
        return [obj.matrix_world@v.co for v in obj.data.vertices]
    if code=='S301':
        centre=mean(rest('Rosette'))
    if code=='S401':
        cloth=rest('Jewel mantle')
        low=min(range(len(cloth)),key=lambda i:cloth[i].z)
        strand=rest('Long pearls')
        tail=[i for i,p in enumerate(strand) if p.z<min(v.z for v in strand)+.021]
    for name,clip in pose.items():
        action=bpy.data.actions[name]
        rig.animation_data.action=action
        rig.animation_data.action_slot=action.slots[0]
        floors=[]
        block_errors=[]
        hems=[]
        for tick in range(clip['last_frame']+1):
            frame=Frame(rig,objects,tick)
            floor=[]
            for side in ('Left','Right'):
                parts=('inner pad','outer pad') if code=='S101' else ('shoe',)
                heights=[min(v.z for v in frame.vertices(side+' '+part)) for part in parts]
                floor.append(min(heights))
                if code=='S101':block_errors.append(abs(heights[0]-heights[1]))
            floors.append(min(floor))
            if code!='S101':hems.append(min(v.z for v in frame.vertices('Slit skirt')))
            if not name.startswith('action_'):continue
            def gap(a,b):
                tree=frame.tree(b)
                return min(tree.find_nearest(v)[3] for v in frame.vertices(a))
            across=(frame.bone('upper_arm.L')-frame.bone('upper_arm.R')).normalized()
            yaw=math.degrees(math.atan2(across.y,across.x))
            row=dict(shoulder_yaw_deg=yaw)
            to_hip=basis('hips').inverted()@rig.matrix_world.inverted()
            if code=='S101':
                row.update(hip_x_m=frame.bone('hips').x,elbow_gap_m=gap('Left gathered cuff','Hinge'),
                           forearm_gap_m=gap('Left gathered cuff','Forearm casing'),
                           upper_arm_gap_m=gap('Left gathered cuff','Upper casing'))
                for i,side in enumerate(('Left','Right')):
                    a,b=[mean(frame.vertices(side+' '+part)) for part in ('inner pad','outer pad')]
                    row[side+'_clearance_m']=floor[i]
                    row[side+'_pad_distance_m']=(a-b).length
                    row[side+'_lane_x_m']=.5*(a.x+b.x) if abs(floor[i])<.00001 else None
            if code=='S301':
                local=to_hip@mean(frame.vertices('Rosette'))
                row.update(rosette_drift_m=(centre-local).length,
                           rosette_hip_x_m=local.x,rosette_gap_m=gap('Left bell','Rosette'),
                           fringe_gap_m=gap('Left bell','Sash tails'))
                for side in ('Left','Right'):
                    p=to_hip@mean(frame.vertices(side+' hand'))
                    row[side+'_swing_y_m']=p.y
                    row[side+'_skirt_gap_m']=gap(side+' bell','Slit skirt')
            if code=='S401':
                pts=frame.vertices('Long pearls')
                tip=mean([pts[i] for i in tail])
                fold=to_hip@frame.vertices('Jewel mantle')[low]
                shoe=frame.vertices('Left shoe')
                row.update(shoe_gap_m=gap('Long pearls','shoe'),
                           pearl_floor_m=min(p.z for p in pts),
                           outside_toe_m=(to_hip@tip).x-max((to_hip@v).x for v in shoe),
                           tip_x_m=tip.x,tip_y_m=tip.y,tip_local_y_m=(to_hip@tip).y,
                           fold_local_y_m=fold.y)
            series.append(row)
        if block_errors:
            clip['pad_height_difference_m']=round(max(block_errors),6)
        if hems:clip['hem_clearance_m']=round(min(hems),6)
        clip['lowest_sole_m']=[round(fn(floors),5) for fn in (min,max)]
    if code=='S101':
        support=[]
        for i,row in enumerate(series):
            feet='+'.join(side for side in ('Right','Left') if row[side+'_lane_x_m'] is not None)
            if not support or support[-1][1]!=feet:support.append([i,feet])
        data['supports_on_change']=support
    if code=='S401':
        # Compare actual landmarks in pelvis space. The end point must stay
        # within a 1 mm band until the clip finishes to count as settled.
        for key in ('fold_local_y_m','tip_local_y_m'):
            data[key+'_settles_frame']=1+max((i for i,row in enumerate(series)
                    if abs(row[key]-series[-1][key])>.001),default=-1)
        data['pearl_path_m']=[[i,round(row['tip_x_m'],5),round(row['tip_y_m'],5)]
                              for i,row in enumerate(series) if not i%4]
    def bounds(rows,key):
        samples=[row[key] for row in rows if row[key]!=None]
        return [round(f(samples),6) for f in (min,max)] if samples else None
    data['work_frame_count']=len(series)
    data['ranges']={k:bounds(series,k) for k in series[0]}
    print('FIT',code,json.dumps(data),flush=True)
    pose[next(k for k in pose if k.startswith('action_'))]['work_check']=data
    path.write_text(json.dumps(pose,indent=2)+'\n')


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    review.setup=setup
    for code in args:
        if code.startswith('-'):continue
        review.inspect(code,'--measure' not in args,action_fraction={'S101':.29,'S301':.24,'S401':.38}[code])
        measure(code)
