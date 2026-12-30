"""Re-import operator motion, measure task geometry and inspect actual clip frames."""
from pathlib import Path
import math,sys,json
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import review_export as review
from check_bear_actions import Frame
from check_ground import measure
P='V121'
review.CLEAR[P]=[
('Cowl','Sight strip'),('Cowl','lens'),('Cowl','Ivory shell'),
('Lead coil','Elbow pivot'),('Lead coil','forearm'),
('Lead coil','digits'),('Lead coil','palm'),('Lead coil','Left pocket lid'),
('Lead coil','Left open upper pocket'),
('Left digits','Left open upper pocket'),('Left palm','Left open upper pocket'),
('Left digits','Left pocket lid'),('Left palm','Left pocket lid'),
('Left forearm','Left pocket lid'),('Left digits','Left culotte'),
('Left palm','Left culotte'),('Left forearm','Rib knit'),
('Left digits','Left lower pocket'),('Left palm','Left lower pocket'),
('Left forearm','Right forearm'),('Left culotte','Right culotte'),
('Left boot','Right boot'),('Right digits','Right upper pocket'),
('Right palm','Right upper pocket'),('Pocket lid stud','Left digits')]
def task():
    g=measure(P)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(ROOT/'rigged'/f'{P}.glb'))
    rig,=[o for o in s.objects if o.type=='ARMATURE']
    objects=[o for o in s.objects if o.type=='MESH' and o.find_armature()==rig]
    for track in rig.animation_data.nla_tracks:track.mute=True
    action,=[a for a in bpy.data.actions if a.name.startswith('action_')]
    rig.animation_data.action=action
    rig.animation_data.action_slot=action.slots[0]
    rows=[]
    for i in range(65):
        f=Frame(rig,objects,i)
        axis=f.axis('Gaze')
        # Transform mouth and digits into moving aperture coordinate frame.
        mouth=f.bone('PocketMouth'); down=f.axis('PocketMouth')
        ref=rig.matrix_world @ rig.pose.bones['thigh.L'].matrix
        rest=rig.data.bones['thigh.L'].matrix_local.inverted()
        basis=(ref@rest).to_3x3()
        lateral=(basis@Vector((math.cos(.24),math.sin(.24),0))).normalized()
        depth=down.cross(lateral).normalized()
        pts=[v-mouth for v in f.vertices('Left digits')]
        inside=[v for v in pts if 0<v.dot(down)<80*.0020821285 and abs(v.dot(lateral))<40*.0020821285 and abs(v.dot(depth))<28*.0020821285]
        row={'gaze_azimuth_deg':math.degrees(math.atan2(axis.x,-axis.y)), 'gaze_elevation_deg':math.degrees(math.asin(axis.z)),
             'pocket_tip_depth_mm':1000*max(v.dot(down) for v in pts),'pocket_contained_vertices':len(inside),
             'hand_mouth_distance_mm':(f.bone('GripL')-mouth).length*1000,
             'elbow_cable_nearest_surface_mm':1000*min(f.tree('Lead coil').find_nearest(v)[3] for v in f.vertices('Elbow pivot'))}
        rows.append(row)
    result={k:[round(fn(r[k] for r in rows),3) for fn in (min,max)] for k in rows[0]}
    print('OPERATOR',result,flush=True)
    report=ROOT/'production/poses'/f'{P}.json'
    data=json.loads(report.read_text())
    data[action.name]['work_check']={'frames':65,'ranges':result,'peak_frame':rows[32]}
    for k,value in g.items():data[k]['ground']=value
    report.write_text(json.dumps(data,indent=2)+'\n')
    print('GROUND',g,flush=True)
if __name__=='__main__':
    review.inspect(P,'--measure' not in sys.argv,action_fraction=.5,spacing=2.15)
    task()
