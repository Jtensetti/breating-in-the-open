"""Evaluate the four imported Hornfolk exports on integer clip frames."""
from pathlib import Path
import math
import sys
import json
import bpy
from mathutils import Vector as V
SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
import review_export as review
from check_horn_women import TESTS
from check_bear_actions import Frame
from finish_horn_women import CUT,CLOTHS
from build import setup as studio

review.CLEAR.update({code:pairs.copy() for code,pairs in TESTS.items()})
review.CLEAR['V125'] += [('Left spring leaves','Right shoe'),('hand','Left carbon socket'),('Right sleeve','Right racing panel'),('Left sleeve','Left inner arm'),('racing panel','leg')]
review.CLEAR['V225'] += [('horn','mounted scrolls'),('hand','Race belt'),('Blue race plume','sleeve'),('saddle seam','boot buckle')]
review.CLEAR['V325'] += [(CLOTHS[i],CLOTHS[i+1]) for i in range(1,11)]
review.CLEAR['V325'] += [(a,b) for a in CLOTHS[1:] for b in ('leg','hand')]
review.CLEAR['V425'] += [('Winter column','leg'),('Winter column','shoe'),('horn','hand'),('hand','Winter column'),('hand','ermine'),('hand','ermine tips')]


def setup(code,*args):
    studio(2324,493,10.22,1.0,.045,16)
    scene=bpy.context.scene
    scene.cycles.samples=5
    scene.cycles.max_bounces=2


def distance_to_seat(frame,centre):
    # A test footprint 180 by 130 mm, in the horizontal plane of the hips.
    # Work in scaled XY space. A distance of one is the edge of the ellipse.
    def radial(p):
        return V(((p.x-centre.x)/.090,(p.y-centre.y)/.065))
    low=100
    for side in ('Left ','Right '):
        part=side+'saddle seam'
        points=[radial(v) for v in frame.vertices(part)]
        for face in frame.mesh[part].data.loop_triangles:
            a,b,c=(points[i] for i in face.vertices)
            signs=[a.cross(b),b.cross(c),c.cross(a)]
            if min(signs)>0 or max(signs)<0:return 0
            for p,q in ((a,b),(b,c),(c,a)):
                d=q-p
                f=min(1.,max(0.,-p.dot(d)/max(d.length_squared,1e-14)))
                low=min(low,(p+f*d).length)
    return low


def measure(code):
    # Re-open the binary independently. The common reviewer's boot name
    # filter also finds buckles, so use the named shoe soles for floor height.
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
    for name,clip in pose.items():
        action=bpy.data.actions[name]
        rig.animation_data.action=action
        rig.animation_data.action_slot=action.slots[0]
        floors=[]
        for tick in range(clip['last_frame']+1):
            frame=Frame(rig,objects,tick)
            floors.append(min(v.z for side in ('Left ','Right ') for v in frame.vertices(side+'shoe')))
            if not name.startswith('action_'):continue
            hips=frame.bone('hips')
            def gap(a,b):
                tree=frame.tree(b)
                return min(tree.find_nearest(v)[3] for v in frame.vertices(a))
            row=dict(hip_height_m=hips.z)
            if code=='V125':
                knee=frame.bone('shin.L')
                axle=frame.bone('foot.L')
                beam=frame.bone('spring_bow')
                toe=frame.axis('foot.R')
                foot=rig.pose.bones['foot.R']
                forward=(foot.matrix@foot.bone.matrix_local.inverted()).to_quaternion()@V((0,-1,0))
                row.update(socket_axle_m=(axle-knee).length,
                           spring_offset_m=(beam-knee).cross((axle-knee).normalized()).length,
                           foot_pitch_deg=-math.degrees(math.asin(forward.z)),
                           right_ankle_deg=math.degrees((-frame.axis('shin.R')).angle(toe)))
            if code=='V225':
                centre=frame.bone('Seat')
                vertical=V((0,0,1))
                hits=0
                for x,y in [(0,0),(.05,0),(-.05,0),(0,.035),(0,-.035)]:
                    origin=centre+V((x,y,-.4))
                    if any(frame.tree(p).ray_cast(origin,vertical,.55)[0] is not None
                           for p in ('leg','Riding breeches yoke')):hits+=1
                base=frame.bone('plume')
                tip=rig.matrix_world@rig.pose.bones['plume_tip'].tail
                local=(rig.matrix_world@rig.pose.bones['head'].matrix).to_quaternion()
                rear=local@V((0,0,-1))
                row.update(plume_sweep_m=(tip-base).dot(rear),seat_radius_min=distance_to_seat(frame,centre),
                           underside_hits=hits,horn_to_brim_m=gap('Left horn','Tilted race brim'))
            if code=='V325':
                points=[frame.bone(n) for n in CLOTHS]
                ends=[rig.matrix_world@rig.pose.bones[n].tail for n in CLOTHS]
                if tick==0:
                    roots=points
                    old=ends
                    levels=[min(p.z for p in frame.vertices(n)) for n in CLOTHS]
                cloth=frame.tree(CLOTHS[0])
                grip=frame.bone('GripR')
                ray=frame.axis('GripR')
                row.update(first_lift_m=min(v.z for v in frame.vertices(CLOTHS[0]))-levels[0],
                           neighbour_drift_m=max((a-b).length for a,b in zip(old[1:],ends[1:])),
                           min_drop_m=min(a.z-b.z for a,b in zip(roots,points)),
                           max_drop_m=max(a.z-b.z for a,b in zip(roots,points)),
                           left_hand_gap_m=gap('Left hand',CLOTHS[0]))
                row['spoon_tip_gap_m']=cloth.find_nearest(grip+.277*ray)[3]
                if tick==32:
                    location,_,_,distance=cloth.ray_cast(grip,ray,.6)
                    data['spoon_ray_contact_m']=None if location is None else round(distance,6)
                    data['left_hand_gap_at_lift_m']=round(row['left_hand_gap_m'],6)
            if code=='V425':
                glove=frame.bone('GripR')
                tips=frame.vertices('Right ermine tips')
                if tick==24:
                    fixed=glove
                    start=tips
                row.update(glove_height_m=glove.z)
                for side in ('Left ','Right '):
                    row[side.lower().strip()+'_under_horn_m']=min(p.z for p in frame.vertices(side+'horn'))-max(
                        p.z for p in frame.vertices(side+'ermine'))
                if 24<=tick<=47:
                    if tick>24:row['fur_step_m']=max((p-q).length for p,q in zip(previous,tips))
                    row.update(glove_drift_m=(glove-fixed).length,
                               fur_travel_m=max((p-q).length for p,q in zip(start,tips)))
                    previous=tips
            series.append(row)
        clip['lowest_sole_m']=[round(fn(floors),5) for fn in (min,max)]
    def bounds(rows,key):
        return [round(fn(row[key] for row in rows),6) for fn in (min,max)]
    data['work_frame_count']=len(series)
    data['ranges']={k:bounds(series,k) for k in series[0]}
    if code=='V125':
        data['stride_cycles']=[]
        for start,end in ((12,38),(38,64)):
            rows=series[start:end+1]
            data['stride_cycles'].append(dict(frames=[start,end],compression_m=round(
                series[0]['socket_axle_m']-min(r['socket_axle_m'] for r in rows),6),
                bow_m=bounds(rows,'spring_offset_m'),right_ankle_deg=bounds(rows,'right_ankle_deg'),
                foot_pitch_deg=bounds(rows,'foot_pitch_deg')))
    if code=='V225':
        data['seat_probe_size_m']=[.18,.13]
        data['plume_sweep_samples_m']=[[i,round(series[i]['plume_sweep_m'],6)] for i in (0,20,32,50)]
    if code=='V325':
        data['maximum_spoon_tip_gap_held_m']=bounds(series[24:34],'spoon_tip_gap_m')[1]
        data['maximum_other_strip_movement_before_release_m']=bounds(series[:47],'neighbour_drift_m')[1]
        data['minimum_final_drop_m']=round(series[-1]['min_drop_m'],6)
        data['maximum_final_drop_m']=round(series[-1]['max_drop_m'],6)
    if code=='V425':
        data['hold_frames']=[24,47]
        data['grip_drift_m']=bounds(series[24:48],'glove_drift_m')[1]
        data['fur_travel_m']=bounds(series[24:48],'fur_travel_m')[1]
        data['early_fur_step_m']=bounds(series[25:31],'fur_step_m')[1]
        data['late_fur_step_m']=bounds(series[44:48],'fur_step_m')[1]
    print('FIT',code,json.dumps(data),flush=True)
    pose[next(k for k in pose if k.startswith('action_'))]['work_check']=data
    path.write_text(json.dumps(pose,indent=2)+'\n')


def inspect(code):
    review.setup=lambda *args: setup(code,*args)
    review.inspect(code,'--measure' not in sys.argv)
    measure(code)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for code in args:
        if not code.startswith('-'):inspect(code)
