"""Read the three worker GLBs back into Blender. Measure the actual baked motion."""
from math import degrees,atan2
from pathlib import Path
import json
import sys
import bpy
import numpy as np
from mathutils import Vector as V

SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
from check_bear_actions import Frame
from check_horn_shift import TESTS,FOLDS
import review_export as review

review.CLEAR.update(TESTS)


def measure(code,f):
    out={}
    if code=='V105':
        for side in ('Left','Right'):
            d='.'+side[0]
            out[side+'_knee_deg']=degrees(f.axis('thigh'+d).angle(f.axis('shin'+d)))
            pts=f.vertices(side+' heel coil')
            out[side+'_coil_height_m']=max(p.z for p in pts)-min(p.z for p in pts)
            out[side+'_heel_m']=min(p.z for p in f.vertices(side+' shoe') if p.y>0)
        case=f.tree('Left tool case')
        out['metal_hand_to_case_m']=min(case.find_nearest(p)[3] for p in f.vertices('Left hand'))
        out['hip_m']=f.bone('hips').z
    elif code=='V205':
        rope=f.vertices('Lariat')
        out['rope_low_m']=min(v.z for v in rope)
        out['helmet_top_m']=max(v.z for side in ('Left','Right') for v in f.vertices(side+' horn'))
        out['rope_horn_gap_m']=min(f.tree('horn').find_nearest(p)[3] for p in rope)
        out['rope_feather_gap_m']=min(f.tree('Left feather fan').find_nearest(p)[3] for p in rope)
        out['grip_m']=min(f.tree('Right hand').find_nearest(p)[3] for p in rope)
        v=f.axis('loop')
        out['loop_azimuth_deg']=degrees(atan2(v.x,-v.y))
    else:
        for i,part in enumerate(['Thick offcut','Strip 1','Strip 2','Strip 3']):
            key='offcut' if i==0 else 'scrap'+str(i-1)
            out[key+'_travel_m']=f.rig.pose.bones[key].location.length
            target='Right scrap pocket' if i==0 else FOLDS[i-1]
            hand='Right hand' if i==0 else 'Left hand'
            out[key+'_to_hand_m']=min(f.tree(hand).find_nearest(p)[3] for p in f.vertices(part))
            out[key+'_above_mouth_m']=min(p.z for p in f.vertices(part))-max(p.z for p in f.vertices(target))
        out['apron_deg']=degrees(f.rig.pose.bones['apron'].matrix_basis.to_quaternion().angle)
        out['coat_deg']=degrees(f.rig.pose.bones['outer.R'].matrix_basis.to_quaternion().angle)
    return out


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
    buffers={o.name:np.empty(len(o.data.vertices)*3,np.float32) for o in objects}
    for name,item in data.items():
        a=bpy.data.actions[name]
        rig.animation_data.action=a
        rig.animation_data.action_slot=a.slots[0]
        work=name.startswith('action_')
        floor=[]
        soles=[]
        rows=[]
        for tick in range(item['last_frame']+1):
            f=Frame(rig,objects,tick)
            lows={}
            for part,o in f.mesh.items():
                flat=buffers[part]
                o.data.vertices.foreach_get('co',flat)
                m=o.matrix_world[2]
                z=flat[0::3]*m[0]+flat[1::3]*m[1]+flat[2::3]*m[2]+m[3]
                assert np.isfinite(z).all()
                lows[part]=float(z.min())
            floor.append(min((z,part,tick) for part,z in lows.items()))
            soles.append(min(lows[side+' shoe'] for side in ('Left','Right')))
            if not work:continue
            rows.append(measure(code,f))
        z,part,frame=min(floor)
        item['ground_check']=dict(frames=len(floor),min_mm=round(z*1000,3),part=part,frame=frame)
        item['lowest_sole_m']=[round(fn(soles),5) for fn in (min,max)]
        if z<-.00001:print('GROUND',code,name,item['ground_check'],flush=True)
        if work:
            ranges={}
            for key in rows[0]:
                real=[r[key] for r in rows if r[key] is not None]
                ranges[key]=[round(fn(real),6) for fn in (min,max)] if real else None
            samples={str(i):{k:round(v,5) if v is not None else None for k,v in rows[i].items()}
                     for i in range(0,len(rows),8)}
            stats=dict(work_frame_count=len(rows),ranges=ranges,samples=samples)
            if code=='V205':
                theta=[r['loop_azimuth_deg'] for r in rows[16:49]]
                stats['spin_deg']=round(sum((b-a+180)%360-180 for a,b in zip(theta,theta[1:])),4)
                stats['overhead_clearance_m']=round(min(r['rope_low_m']-r['helmet_top_m']
                                                         for r in rows[16:49]),5)
            item['work_check']=stats
            print('MEASURE',code,ranges,flush=True)
            print('TEST',code,{k:len(v) for k,v in item['crossings'].items() if v},flush=True)
    path.write_text(json.dumps(data,indent=2)+'\n')


def inspect(code):
    studio=review.setup
    def setup(width,height,span,z,tilt,samples):
        scene=bpy.context.scene
        top=2.28 if code=='V205' else 1.94
        studio(2112,round(2112*top/span),span,top*.49,tilt,16)
        scene.cycles.samples=2
        scene.cycles.max_bounces=2
    review.setup=setup
    try:review.inspect(code,'--measure' not in sys.argv)
    finally:review.setup=studio
    probe(code)


def panel_test(code):
    # Compare triangles within the continuous cloth. Rejoin coincident edges
    # at UV seams in the rest coordinates only when deciding adjacency.
    part={'V105':'Left heel coil','V305':'Middle checked fold'}[code]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(SRC.parent/'rigged'/(code+'.glb')))
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    obj=bpy.data.objects[part]
    for track in rig.animation_data.nla_tracks:track.mute=True
    key=[tuple(round(v,6) for v in point.co) for point in obj.data.vertices]
    faces=[set(key[i] for i in tri.vertices) for tri in obj.data.loop_triangles]
    count=0
    for a in bpy.data.actions:
        rig.animation_data.action=a
        rig.animation_data.action_slot=a.slots[0]
        for tick in range(round(a.frame_range[1])+1):
            f=Frame(rig,[obj],tick)
            tree=f.tree(part)
            hits=sum(1 for i,j in tree.overlap(tree) if j>i and faces[i].isdisjoint(faces[j]))
            if hits:
                raise ValueError(f'{code} {part}, {a.name}, frame {tick}: {hits} crossings')
            count+=1
    print('PANEL',code,part,count,'frames',flush=True)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for code in args:
        if code.startswith('-'):continue
        if '--panels' in args:panel_test(code)
        else:inspect(code)
