"""Measure re-imported plate actions, with no simulation state from the generator."""
import sys,json,hashlib
from pathlib import Path
from math import degrees,asin
import bpy
from mathutils import Vector as V
ROOT=Path(__file__).resolve().parents[1]

def check(code):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    file=ROOT/'rigged'/(code+'.glb');bpy.ops.import_scene.gltf(filepath=str(file))
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    for track in rig.animation_data.nla_tracks:track.mute=True
    action=next(a for a in bpy.data.actions if a.name.startswith('action_'))
    rig.animation_data.action=action;rig.animation_data.action_slot=action.slots[0]
    end=round(action.frame_range[1]);out=[]
    def p(name):return rig.matrix_world@rig.pose.bones[name].head
    def q(name):return rig.pose.bones[name].rotation_quaternion.copy()
    def m(name):return rig.matrix_world@rig.pose.bones[name].matrix
    scene.frame_set(0)
    start={name:q(name) for name in ('head','fore_root.L','fore_root.R','hind_root.L','hind_root.R')}
    for f in range(end+1):
        scene.frame_set(f);graph=bpy.context.evaluated_depsgraph_get()
        report={name:degrees(start[name].rotation_difference(q(name)).angle) for name in start}
        if code=='V103':
            head=rig.pose.bones['head'];rest=rig.data.bones['head'];orient=m('head').to_quaternion()@rest.matrix_local.to_quaternion().inverted()
            report['gaze_elevation_deg']=degrees(asin(max(-1,min(1,(orient@V((0,-1,0))).z))))
        if code=='V203':
            cap=[]
            for side in ('Left','Right'):
                ob=bpy.data.objects[side+' cap streamer'].evaluated_get(graph);cap.extend((ob.matrix_world@v.co).z for v in ob.data.vertices)
            report['streamer_root_vertical_gap_m']=min(cap)-max(p(n).z for n in ('fore_root.L','fore_root.R','hind_root.L','hind_root.R'))
            report['streamer_deflection_deg']=degrees(q('streamer.L').angle)
        if code=='V403':
            report['opposite_hand_to_pouring_elbow_m']=(p('hand.R')-p('forearm.L')).length
            report['lace_tip_lower_than_anchor_m']=min(p('lace'+d).z-p('lace_tip'+d).z for d in ('.L','.R'))
            report['pouring_hand_deg']=degrees(q('hand.L').angle)
        out.append(report)
    bounds={k:[round(min(v[k] for v in out),4),round(max(v[k] for v in out),4)] for k in out[0]}
    mid=out[end//2];report={'id':code,'asset_sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'action':action.name,'sampled_frames':end+1,'ranges':bounds,'midframe':{k:round(v,4) for k,v in mid.items()}}
    print('ACTION',json.dumps(report),flush=True)
    return report

if __name__=='__main__':
    for code in sys.argv[sys.argv.index('--')+1:]:
        b=check(code);(ROOT/'production'/'poses'/(code+'-action.json')).write_text(json.dumps(b,indent=2)+'\n')
