"""Inspect the exported motion of the Dry Nave men."""
from pathlib import Path
import math
import sys
import json
import bpy
from mathutils import Vector as V
SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
import review_export as review
from check_bear_actions import Frame
from build import setup as studio, look, render

review.CLEAR.update({
    '412':[('Right buckle boot','Left buckle boot'),('Carved mask','Tucked cowl'),('Azure sockets','Tucked cowl'),
           ('Mask seat','Tucked cowl'),('Carved mask','crescent hand'),('Carved mask','bare arm'),
           ('Tucked cowl','crescent hand'),('Gusseted thigh pocket','crescent hand'),
           ('Flap and stud','crescent hand'),('Left crescent hand','Right crescent hand'),
           ('Gathered waist and fly','crescent hand'),('front brace','crescent hand'),
           ('open jerkin','crescent hand'),('billowed trouser','crescent hand'),('Y back brace','bare arm')],
    '422':[('Right walking shoe','Left walking shoe'),('Ivory mask','Curled fleece collar'),
           ('Ivory mask','Crossed throat cloth'),('Tactile ridges','Curled fleece collar'),
           ('Violet mask seat','Curled fleece collar'),('Swept brim','Curled fleece collar'),
           ('lined skirt','leg'),('lined skirt','hand'),('lined skirt','walking shoe'),
           ('lined skirt','boot fleece'),('lined skirt','ankle boot'),('scarlet shoots','hand'),
           ('scarlet shoots','leg'),('Rolled brass buckle','hand'),('Five hammered buttons','hand'),
           ('Curled fleece collar','hand'),('Saddle belt','hand'),('Right hand','Left hand')],
    '432':[('Right protective boot','Left protective boot'),('Ivory mask','Rust folded hood'),
           ('Blue pin lights','Rust folded hood'),('Carrying face','gathered breeches'),
           ('Carrying face','crescent hand'),('Rear apron','gathered breeches'),
           ('Rear apron','crescent hand'),('side lacing','crescent hand'),('side lacing','button cuff'),
           ('Knotted sash ends','crescent hand'),('Knotted sash ends','gathered breeches'),
           ('Carrying face','protective boot'),('Carrying face','button cuff'),
           ('Rear apron','protective boot'),('Left side lacing','Right side lacing')],
    '442':[('Right plaited rope sandal','Left plaited rope sandal'),
           ('Oval mask with two tactile crests','Folded ochre cowl'),('Inlaid lenses','Raised ochre hood'),
           ('Left bare arm','Right vine mantle'),('Right vine mantle','crescent hand'),
           ('Left bare arm','Chest knot'),('Chest knot','Violet hip wrap'),('Chest knot','crescent hand'),
           ('Right vine mantle','Violet hip wrap'),('Violet hip wrap','crescent hand'),
           ('Left hip knot and lozenge fringe','crescent hand'),('Left hip knot and lozenge fringe','bare calf'),
           ('split linen trousers','bare calf'),('split linen trousers','plaited rope sandal'),
           ('Left crescent hand','Right crescent hand'),('split linen trousers','crescent hand')]
})

UNIT=1.89/915


def copper(tick):
    depth=-185.7-(1-max(0,min(1,(tick-10)/29)))*98
    return [V((x,y,z))*UNIT for z in (223,499) for y in (depth-1.6,depth) for x in (-145,150)]


def setup(*args):
    studio(2415,539,10.22,1.015,.04,16)
    scene=bpy.context.scene
    scene.cycles.samples=4
    scene.cycles.max_bounces=2

    if CURRENT=='432':
        # The target sheet is a review prop. It moves to the measured
        # hand position and stays separate from the wardrobe export.
        from mathutils import Matrix
        from form import _material
        p=copper(48)
        offset=V((0,4,-8-6*.5))*UNIT
        for i,degrees in ((4,0),(5,90),(6,180)):
            tr=Matrix.Translation(((i-3)*1.46,0,0))@Matrix.Rotation(math.radians(degrees),4,'Z')
            bpy.ops.mesh.primitive_cube_add(size=1,location=tr@(offset+(p[0]+p[-1])/2))
            block=bpy.context.object
            block.rotation_euler.z=math.radians(degrees)
            block.scale=p[-1]-p[0]
            block.data.materials.append(_material('bf703d'))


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
    soles={'412':'buckle boot','422':'walking shoe','432':'protective boot','442':'plaited rope sandal'}
    for name,clip in pose.items():
        action=bpy.data.actions[name]
        rig.animation_data.action=action
        rig.animation_data.action_slot=action.slots[0]
        floors=[]
        for tick in range(clip['last_frame']+1):
            frame=Frame(rig,objects,tick)
            floors.append(min(v.z for side in ('Left','Right') for v in frame.vertices(side+' '+soles[code])))
            if code=='422':
                depth=min(v.z for side in ('Left','Right') for v in frame.vertices(side+' lined skirt'))
                clip['min_skirt_z_m']=min(clip.get('min_skirt_z_m',10.),round(depth,6))
            if not name.startswith('action_'):continue
            def gap(a,b):
                tree=frame.tree(b)
                return min(tree.find_nearest(v)[3] for v in frame.vertices(a))
            hip=frame.bone('hips')
            row=dict(hip_z_m=hip.z)
            if code=='412':
                up=frame.axis('head')
                row.update(mask_pitch_degrees=math.degrees(math.atan2(-up.y,up.z)),
                           hand_y_m=.5*(frame.bone('GripL')+frame.bone('GripR')).y-hip.y,
                           cowl_gap_m=gap('Carved mask','Tucked cowl'),
                           cowl_min_above_waist_m=min(v.z for v in frame.vertices('Tucked cowl'))-frame.bone('spine').z)
            elif code=='422':
                row.update(fleece_gap_m=gap('Ivory mask','Curled fleece collar'),
                           thigh_span_m=frame.bone('shin.L').x-frame.bone('shin.R').x)
                for side in ('Left','Right'):
                    joint='.'+side[0]
                    axis=frame.bone('shin'+joint)-frame.bone('thigh'+joint)
                    mid=frame.bone('thigh'+joint)+axis*.54
                    panel=frame.tree(side+' lined skirt')
                    normal=V((0,axis.z,-axis.y)).normalized()
                    hit=panel.ray_cast(mid,normal,.55)[0]
                    row[side.lower()+'_thigh_hit']=int(hit is not None)
                    row[side.lower()+'_panel_distance_m']=(hit-mid).length if hit is not None else None
            elif code=='432':
                from mathutils.bvhtree import BVHTree
                origin=hip-frame.rig.data.bones['hips'].head_local
                plate=BVHTree.FromPolygons([origin+v for v in copper(tick)],
                         [(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)])
                def gap_to(k):
                    return min(plate.find_nearest(v)[3] for v in frame.vertices(k))
                row.update(left_lace_gap_m=gap_to('Left side lacing'),right_lace_gap_m=gap_to('Right side lacing'),
                           plate_gap_m=gap_to('Carrying face'),sash_gap_m=gap_to('Knotted sash ends'),
                           hand_gap_m=max(gap_to(s+' crescent hand') for s in ('Left','Right')),
                           crossings=sum(len(plate.overlap(frame.tree(n))) for n in
                               ('Carrying face','Knotted sash ends','crescent hand','side lacing')))
            else:
                arm=frame.bone('upper_arm.L')-frame.bone('upper_arm.R')
                hand=frame.bone('GripL')
                row.update(torso_degrees=math.degrees(math.atan2(arm.y,arm.x)),left_hand_z_m=hand.z,
                           left_hand_x_m=hand.x-hip.x, left_reach_m=hip.y-hand.y,
                           right_mantle_offset_m=(hip-mean(frame.vertices('Right vine mantle'))).dot(arm.normalized()),
                           cape_gap_m=gap('Left bare arm','Right vine mantle'))
            series.append(row)
        clip['lowest_sole_m']=[round(fn(floors),5) for fn in (min,max)]
    if code=='422':
        data['seat_frames_with_both_thighs_covered']=[i for i,v in enumerate(series)
                      if i>=58 and v['left_thigh_hit'] and v['right_thigh_hit']]
    if code=='432':
        data['copper_size_m']=[round(v,5) for v in (copper(0)[-1]-copper(0)[0])]
        data['held_hand_max_m']=round(max(r['hand_gap_m'] for r in series[39:]),6)
    if code=='442':
        data['grip_path_m']=[[i,round(v['left_hand_x_m'],5), round(v['left_reach_m'],5),round(v['left_hand_z_m'],5)]
                             for i,v in enumerate(series) if not i%8]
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
        CURRENT=code
        review.inspect(code,'--measure' not in args,action_fraction={'412':.74,'422':.97,'432':.75,'442':.43}[code])
        measure(code)
