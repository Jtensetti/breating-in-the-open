"""Re-import exported Bearfolk children, review equipment pairs and work actions."""
from pathlib import Path
import math
import sys
import json
import bpy
from mathutils import Vector
SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
import review_export as review
from check_bear_cubs import TESTS,UNIT
from check_bear_actions import Frame
from build import setup as studio

review.CLEAR.update({code:pairs.copy() for code,pairs in TESTS.items()})
review.CLEAR['813'] += [('Left paw','Wood toggle 517')]
review.CLEAR['823'] += [('trousers','riding skirt'),('riding skirt','boot')]
review.CLEAR['833'] += [('trousers','Market apron'),('paw','Short tie'),('paw','Long tie'),('paw','Side knot'),('linen cuff','coin pocket')]
review.CLEAR['843'] += [('trousers','jacket skirts')]


def setup(*args):
    studio(2320,399,10.22,.669,.045,16)
    scene=bpy.context.scene
    scene.cycles.samples=6
    scene.cycles.max_bounces=2


review.setup=setup


def measure(code):
    # Re-open the actual binary, independent of the scene used to render the sheet.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(SRC.parent/'rigged'/(code+'.glb')))
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    objects=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    for track in rig.animation_data.nla_tracks: track.mute=True
    action=next(a for a in bpy.data.actions if a.name.startswith('action_'))
    rig.animation_data.action=action
    rig.animation_data.action_slot=action.slots[0]
    unit=UNIT[code]
    def vertices(name):
        obj=bpy.data.objects[name]
        return [obj.matrix_world@v.co for v in obj.data.vertices]
    def average(seq):
        return sum(seq,Vector((0,0,0)))/len(seq)
    stats=[]
    attempts=[]
    for tick in range(round(action.frame_range[1])+1):
        frame=Frame(rig,objects,tick)
        hips=frame.bone('hips')
        def gap(a,b):
            tree=frame.tree(b)
            return min(tree.find_nearest(v)[3] for v in frame.vertices(a))
        row={'hip_height_m':hips.z}
        if code=='813':
            pad=frame.vertices('Seat reinforcement')
            row.update(pad_scale=rig.pose.bones['SeatPadding'].scale.y,
                       pad_bottom_m=min(p.z for p in pad),
                       tail_to_seat_m=gap('Sled tail','Seat reinforcement'),
                       toggle_gap_m=gap('Left paw','Wood toggle 517'))
        if code=='823':
            band=frame.vertices('Cloth girdle')
            centre=[v.z for v in band if abs(v.x)<.01 and v.y<0]
            row.update(front_band_height_m=max(centre)-min(centre),
                       knot_offset_m=min(abs(v.x) for v in frame.vertices('Side knot')),
                       knot_to_toggle_m=gap('Side knot','Oak toggle 495'))
        if code=='833':
            if tick in (30,52):
                hand,opening=('Left paw','Right coin pocket') if tick==30 else ('Right paw','Left coin pocket')
                paw=frame.vertices(hand)
                knuckles=[paw[i] for i,v in enumerate(vertices(hand)) if 394<v.z/unit<399]
                pouch=frame.vertices(opening)
                rim=[pouch[i] for i,v in enumerate(vertices(opening)) if abs(v.z/unit-407)<.02]
                centre=average(knuckles)
                def bounds(points,i):return min(v[i] for v in points),max(v[i] for v in points)
                axes=[]
                for axis in (0,1):
                    a,b=bounds(rim,axis)
                    h,k=bounds(knuckles,axis)
                    axes.append(round(min(h-a,b-k),5))
                attempts.append(dict(frame=tick,hand=hand,pocket=opening,
                    knuckle_centre_below_rim_m=round(average(rim).z-centre.z,5),
                    horizontal_bounds_margin_m=axes,
                    paw_rim_crossings=len(frame.tree(hand).overlap(frame.tree(opening)))))
        if code=='843':
            grip=frame.bone('GripL')
            row.update(grip_forward_m=hips.y-grip.y,
                       tail_to_skirt_m=gap('Water tail','jacket skirts'),
                       left_cuff_to_paw_m=gap('Left paw','Left sleeve'),
                       right_cuff_to_paw_m=gap('Right paw','Right sleeve'))
        stats.append(row)
    result={'work_frame_count':len(stats),'ranges':{k:[round(fn(row[k] for row in stats),5)
                         for fn in (min,max)] for k in stats[0]}}
    if attempts:result['opposite_reaches']=attempts
    if code=='813':
        result['toggle_gap_at_frame_32_m']=round(stats[32]['toggle_gap_m'],5)
        # A seven millimetre offset models mitten loft on the illustrated bare paw.
        result['mitten_allowance_m']=.007
        result['mitten_contact_frames']=[i for i,row in enumerate(stats) if row['toggle_gap_m']<=.007]
        result['minimum_gap_frame']=min(range(len(stats)),key=lambda i:stats[i]['toggle_gap_m'])
    print('FIT',code,json.dumps(result),flush=True)
    path=SRC.parent/'production'/'poses'/(code+'.json')
    data=json.loads(path.read_text())
    data[action.name]['work_check']=result
    path.write_text(json.dumps(data,indent=2)+'\n')


def inspect(code):
    review.inspect(code,'--measure' not in sys.argv)
    measure(code)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for code in args:
        if not code.startswith('-'):inspect(code)
