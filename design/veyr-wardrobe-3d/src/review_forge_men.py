"""Re-import four Hornfolk patterns, probe selected triangle pairs and render pose sheets."""
from pathlib import Path
import json
import sys
import bpy
from mathutils import Vector as V, Matrix

SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
import review_export as review
from check_bear_actions import Frame
from math import degrees, atan2, radians

review.CLEAR.update({
    '512':[('ridged horn','Upturned collar'),('ridged horn','pointed rain cape'),
           ('ridged horn','shoulder piece'),('ridged horn','rolled sleeve'),
           ('weathered hand','front harness'),('weathered hand','knee patch'),
           ('pointed rain cape','stitched boot'),('pointed rain cape','red breeches'),
           ('pointed rain cape','shag fleece'),('long storm flap','knee patch'),
           ('long storm flap','red breeches'),('weathered hand','long storm flap'),
           ('pointed rain cape','rolled sleeve')],
    '522':[('ram horn','Jacket hem and collar'),('ram horn','sleeve'),('ram horn','vine cuff'),
           ('hand','Leather belt'),('hand','Cropped jacket'),('hand','laced breeches'),
           ('Cropped jacket','Leather belt'),('Jacket hem and collar','Leather belt'),
           ('saddle flower','Leather belt'),('Left hand','Right hand')],
    '532':[('ridged horn','High split collar'),('ridged horn','hammer sleeve'),
           ('ridged horn','riveted vambrace'),('hammer sleeve','riveted vambrace'),
           ('hammer glove','Checked sash'),('riveted vambrace','Tucked knot and fringe'),
           ('Soot apron','protective boot'),('Soot apron','gathered breeches'),
           ('Forged hammer','riveted vambrace'),('Forged hammer','ridged horn'),('Forged hammer','Bound plait'),
           ('Forged hammer','Soot apron'),('Forged hammer','Left hammer glove'),
           ('Forged hammer','gathered breeches'),('Forged hammer','Tucked knot and fringe')],
    '542':[('pale ram horn','Standing split collar'),('pale ram horn','Right half mantle'),
           ('Right half mantle','russet boot'),('Right half mantle','forearm'),
           ('Right half mantle','rolled linen cuff'),('Right half mantle','signing hand'),
           ('signing hand','Split violet court coat'),('signing hand','Left hip knot and woven ends'),
           ('Left signing hand','Right signing hand'),('Left forearm','Right forearm'),
           ('Left signing hand','Right forearm'),('Right signing hand','Left forearm'),
           ('Split violet court coat','gathered cream trousers')]
})

studio=review.setup
SHOES={'512':'stitched boot','522':'welt and heel','532':'protective boot','542':'russet boot'}


def landmarks(code,f):
    """Work distances in metres. The horn angle is a signed bearing in degrees."""
    def center(name):
        pts=f.vertices(name)
        return sum(pts,V())/len(pts)
    def bottom(name):
        return min(p.z for p in f.vertices(name))
    if code=='512':
        axis=center('Left ridged horn')-center('Right ridged horn')
        knee=min(f.bone('shin.R').z,f.bone('shin.L').z)
        collar=max(p.z for p in f.vertices('Upturned collar') if p.y>0)
        return dict(horn_yaw_deg=degrees(atan2(axis.y,axis.x)),rim_height=collar,
                    knee_above_point=knee-max(bottom(side+' pointed rain cape') for side in ('Left','Right')))
    if code=='522':
        left,right=f.bone('GripL'),f.bone('GripR')
        hem=min(bottom('Cropped jacket'),bottom('Jacket hem and collar'))
        belt=max(p.z for p in f.vertices('Leather belt'))
        seat=bottom('Riding breeches seat')-max(f.bone('shin.R').z,f.bone('shin.L').z)
        assert seat>.12, 'Riding seat extended to knee rings'
        return dict(jacket_above_belt=hem-belt,seat_above_knees=seat,both_grips_forward=min(-left.y,-right.y),
                    grip_span=(left-right).length,grip_height=(left.z+right.z)/2,
                    flower_span=(center('Left saddle flower')-center('Right saddle flower')).length)
    if code=='532':
        tool=f.rig.matrix_world@f.rig.pose.bones['hammer'].tail
        elbow=min(f.tree(side+' riveted vambrace').find_nearest(f.bone('forearm.'+side[0]))[3]
                  for side in ('Left','Right'))
        tie=center('Tucked knot and fringe')
        return dict(hammer_height=tool.z,hammer_forward=-tool.y,
                    elbow_to_guard=elbow,knot_center_to_hips=(tie-f.bone('hips')).length)
    elbow=f.bone('forearm.R')
    mantle=min(v.y for v in f.vertices('Right half mantle') if abs(v.z-elbow.z)<.075)
    left,right=f.bone('hand.L'),f.bone('hand.R')
    return dict(crossed_wrist_span=right.x-left.x,wrist_depth=right.y-left.y,
                mantle_behind_elbow=mantle-elbow.y,wrist_distance=(left-right).length)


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
    for name,item in data.items():
        a=bpy.data.actions[name]
        rig.animation_data.action=a
        rig.animation_data.action_slot=a.slots[0]
        work=name.startswith('action_')
        soles=[]
        rear=[]
        rows=[]
        for tick in range(item['last_frame']+1):
            f=Frame(rig,objects,tick)
            soles.append(min(p.z for side in ('Left ','Right ') for p in f.vertices(side+SHOES[code])))
            if work:rows.append(landmarks(code,f))
            if code=='512' and name=='idle-loop':
                rear.append(landmarks(code,f)['knee_above_point'])
        if rear:
            item['knee_above_point_m']=[round(fn(rear),6) for fn in (min,max)]
            assert min(rear)>0, 'Rear cape above a knee at rest'
        item['lowest_sole_m']=[round(fn(soles),5) for fn in (min,max)]
        if work:
            ranges={key:[round(fn(r[key] for r in rows),6) for fn in (min,max)] for key in rows[0]}
            count=len(rows)
            samples={str(i):{k:round(v,5) for k,v in rows[i].items()} for i in range(0,count,8)}
            item['work_check']=dict(work_frame_count=count,ranges=ranges,samples=samples)
            print('MEASURE',code,json.dumps(ranges),flush=True)
    path.write_text(json.dumps(data,indent=2)+'\n')


def inspect(code,sheet=True):
    def setup(width,height,span,z,tilt,samples):
        scene=bpy.context.scene
        cells=7
        if code in ('522','542'):
            # Duplicate the front action panel before moving the original seven.
            objects=list(scene.objects)
            n=len(objects)//7
            assert len(objects)==n*7 and n
            angle=Matrix.Rotation(radians(-38),4,'Z')
            if code=='522':
                angle=Matrix.Rotation(radians(26),4,'X')@Matrix.Rotation(radians(180),4,'Z')
            extra=Matrix.Translation((5.11,0,1.0))@angle@Matrix.Translation((-1.46,0,-1.0))
            for obj in objects[4*n:5*n]:
                copy=obj.copy()
                scene.collection.objects.link(copy)
                copy.matrix_world=extra@obj.matrix_world
            for obj in objects:obj.location.x-=.73
            cells+=1
        if code=='532':
            for obj in scene.objects:obj.location.x+=.060
        top=2.68 if code=='532' else 2.20
        studio(364*cells,round(364*top/1.46),1.46*cells+(.21 if code=='532' else 0),top/2-.022,.045,16)
        scene.cycles.samples=4
        scene.cycles.max_bounces=2
    review.setup=setup
    try:
        fraction={'512':.35,'522':.5,'532':.4,'542':.5}[code]
        review.inspect(code,sheet,action_fraction=fraction)
    finally:
        review.setup=studio
    probe(code)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for code in args:
        if not code.startswith('-'):inspect(code,'--measure' not in args)
