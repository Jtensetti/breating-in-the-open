"""Measure the actual task-specific travel in each exported action, in millimetres."""
from pathlib import Path
import math
import sys
import json
import bpy
from mathutils import Vector as V
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from finish_harbour import TAIL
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
        tail=TAIL[int(code[1])-1]
        grip=f.bone('TailGrip')
        v=grip-f.bone('tail_0')
        entry={'tip_x':1000*v.x,'tip_y':1000*v.y,'tail_reach':1000*v.length}
        if code=='211':
            entry['satchel_vertex_gap']=distance(f,tail,'Canvas line satchel')
            # Review-only fence rail parallel to Y, radius 15 mm. Only the tail is tested.
            entry['rail_gap']=min(math.hypot(p.x*1000+225,p.z*1000-410)-15
                                  for p in f.vertices(tail) if p.y>.09)
        elif code=='221':
            for suffix in ('.L','.R'):
                entry['point_height'+suffix]=(rig.matrix_world@rig.pose.bones['point'+suffix].tail).z*1000
            entry['coil_chord']=(grip-f.bone('tail_6')).length*1000
            entry['point_height_difference']=abs(entry['point_height.L']-entry['point_height.R'])
            # Test a stationary rounded saddle button by the distal curl.
            knob=V((.115,.392,.414))
            entry['button_gap']=1000*f.tree(tail).find_nearest(knob)[3]-8
            points=[f.bone('tail_'+str(j)) for j in range(6,10)]+[grip]
            axis=(points[2]-points[0]).normalized()
            normal=axis.cross(points[3]-points[0]).normalized()
            side=normal.cross(axis)
            angles=[math.atan2((p-knob).dot(side),(p-knob).dot(axis)) for p in points]
            entry['projected_wrap_deg']=abs(math.degrees(sum(math.remainder(b-a,math.tau)
                                                           for a,b in zip(angles,angles[1:]))))
        elif code=='231':
            entry['hip_height']=1000*f.bone('hips').z
            entry['skirt_floor']=min(v.z for v in f.vertices('Olive skirt'))*1000
            entry['root_horizontal_offset']=1000*(f.bone('tail_0')-f.bone('hips')).x
            entry['knee_flex_deg']=math.degrees(f.axis('thigh.L').angle(f.axis('shin.L')))
        else:
            top=max(p.z for p in f.vertices('Head and throat')+f.vertices('Facial scales and crest'))
            entry['signal_over_head']=1000*(max(v.z for v in f.vertices('Left scaled hand'))-top)
            entry['wrist_over_head']=1000*(f.bone('hand.L').z-top)
            entry['collar_to_smile']=distance(f,'Smile and eyes','Standing court collar and coat')
            # Exclude the continuous throat inserted in the collar. Sample the forward jaw.
            collar=f.tree('Standing court collar and coat')
            if i==0:
                chin=[j for j,v in enumerate(f.vertices('Head and throat')) if v.y<-.120 and v.z<1.064]
                assert chin
            jaw=f.vertices('Head and throat')
            entry['jaw_clearance']=min(collar.find_nearest(jaw[j])[3] for j in chin)*1000
        rows.append(entry)
    result={key:[round(q,3) for q in (rows[0][key],rows[32][key],min(r[key] for r in rows),max(r[key] for r in rows))]
            for key in rows[0]}
    if code=='211':
        assert result['rail_gap'][2]>0 and result['rail_gap'][1]<10
        assert result['satchel_vertex_gap'][2]>20
    if code=='221':
        assert result['button_gap'][2]>0 and result['button_gap'][1]<2
        assert result['projected_wrap_deg'][1]>180 and result['point_height_difference'][3]>10
    if code=='231':
        assert result['knee_flex_deg'][3]>90 and result['skirt_floor'][2]>0
    if code=='241':
        assert result['signal_over_head'][1]>40 and result['jaw_clearance'][2]>0
    print('MOTION',code,result,flush=True)
    return dict(action=action.name,frames=len(rows),columns=['start','middle','minimum','maximum'],mm_except_deg=result)


if __name__=='__main__':
    data={code:check(code) for code in ('211','221','231','241')}
    (ROOT/'production/poses/harbour-actions.json').write_text(json.dumps(data,indent=2)+'\n')
