"""Measure the actual task-specific travel in each exported action, in millimetres."""
from pathlib import Path
import math
import sys
import json
import bpy
from mathutils import Vector as V
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from check_bear_actions import Frame


def distance(frame,a,b):
    surface=frame.tree(b)
    return 1000*min(surface.find_nearest(v)[3] for v in frame.vertices(a))


def check(code):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(ROOT/'rigged'/(code+'.glb')))
    rig,=[o for o in scene.objects if o.type=='ARMATURE']
    objects=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    for track in rig.animation_data.nla_tracks:track.mute=True
    action,=[a for a in bpy.data.actions if a.name.startswith('action_')]
    rig.animation_data.action=action
    rig.animation_data.action_slot=action.slots[0]
    rows=[]
    for i in range(65):
        f=Frame(rig,objects,i)
        def pivot(name):
            pose=rig.pose.bones[name]
            return pose.matrix@pose.bone.matrix_local.inverted()
        def local(name):
            return math.degrees(rig.pose.bones[name].rotation_quaternion.angle)
        def centre(name):
            pts=f.vertices(name)
            return sum(pts,V())/len(pts)
        def bearing():
            forward=pivot('head').to_3x3()@V((0,-1,0))
            return math.degrees(math.atan2(forward.x,-forward.y))
        def top(name):
            return 1000*max(v.z for v in f.vertices(name))
        def bottom(name):
            return 1000*min(v.z for v in f.vertices(name))
        if code=='911':
            entry={'pack_to_branch':min(distance(f,side+' living antler','Canvas pack') for side in ['Left','Right']),
                   'berries_to_leaf':min(distance(f,side+' autumn foliage','Berry stems') for side in ['Left','Right']),
                   'stalk_flex_deg':local('berries'),
                   'look_up_deg':math.degrees(math.asin((pivot('head').to_3x3()@V((0,-1,0))).z)),
                   'vertical_margin':min(bottom(side+' living antler') for side in ['Left','Right'])-top('Canvas pack')}
        elif code=='921':
            entry={'gaze_deg':bearing(),'low_knot':bottom('Gathered side knot and tails'),
                   'hair_jacket_gap':min(distance(f,'Rear plait and woven tendril',side+' split jacket') for side in ['Left','Right']),
                   'clear_of_pommel':bottom('Gathered side knot and tails')-1010,
                   'plait_branch_gap':min(distance(f,side+' shoulder plait',side+' living antler') for side in ['Left','Right'])}
        elif code=='931':
            entry={'bend_deg':local('spine')+local('chest')}
            if i==0:initial={}
            for j,name in enumerate(('Pale','Dark','Amber')):
                key='seed'+str(j)
                pt=pivot(key).inverted()@centre(name+' seeds')
                if i==0:initial[j]=pt
                entry[key+'_offset']=1000*(pt-initial[j]).length
                entry[key+'_tip_deg']=local(key)
            entry['seed_gap']=min(distance(f,a+' seeds',b+' seeds') for a,b in
                                  [('Pale','Dark'),('Dark','Amber'),('Pale','Amber')])
        else:
            hair=pivot('chest').inverted()@centre('Rope fall')
            if i==0:reference=hair
            entry={'knee_height':1000*f.bone('shin.L').z,'sandal_height':bottom('Left sandal'),
                   'shoulder_hair_gap':distance(f,'Rope fall','Navy mantle'),
                   'hair_relative_travel':1000*(hair-reference).length,'spray_deg':local('spray.L'),
                   'plait_deg':local('locks')+local('ends')}
        rows.append(entry)
    result={key:[round(q,4) for q in (rows[0][key],rows[32][key],min(r[key] for r in rows),max(r[key] for r in rows))]
            for key in rows[0]}
    print('MOTION',code,result,flush=True)
    if code=='911':
        assert result['look_up_deg'][3]>30 and result['vertical_margin'][2]>250
        assert result['stalk_flex_deg'][3]>15 and result['berries_to_leaf'][2]>50
    if code=='921':
        assert result['gaze_deg'][3]>110 and result['clear_of_pommel'][2]>50
        assert result['plait_branch_gap'][2]>20 and result['hair_jacket_gap'][2]>10
    if code=='931':
        assert result['bend_deg'][3]>40 and result['seed_gap'][2]>20
        peaks=[result['seed'+str(j)+'_tip_deg'][3] for j in range(3)]
        assert peaks[0]>25 and min(b-a for a,b in zip(peaks,peaks[1:]))>4
        assert all(result['seed'+str(j)+'_offset'][3]<.01 for j in range(3))
    if code=='941':
        assert result['sandal_height'][3]>175 and result['shoulder_hair_gap'][2]>5
        assert result['hair_relative_travel'][3]>80 and result['spray_deg'][3]<3
    return dict(action=action.name,frames=len(rows),columns=['start','middle','minimum','maximum'],mm_except_deg=result)


if __name__=='__main__':
    data={code:check(code) for code in ('911','921','931','941')}
    (ROOT/'production/poses/forest-actions.json').write_text(json.dumps(data,indent=2)+'\n')
