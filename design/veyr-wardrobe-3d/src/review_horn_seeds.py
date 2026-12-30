"""Read the four guardian GLBs back into Blender. Measure the actual baked motion."""
from math import degrees
from pathlib import Path
import json
import sys
import bpy
import numpy as np
from mathutils import Vector as V

SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
from check_bear_actions import Frame
from check_horn_seeds import TESTS
from review_horn_snow import pieces_after_weld
import review_export as review

review.CLEAR.update(TESTS)


def measure(code,f):
    def angle(name):
        return degrees(f.rig.pose.bones[name].matrix_basis.to_quaternion().angle)
    out={}
    if code=='V122':
        out['left_sole_m']=min(v.z for v in f.vertices('Left shoe'))
        out['left_knee_m']=f.bone('shin.L').z
        for side in ('Left','Right'):
            vial=f.vertices(side+' amber vial')
            out[side+'_vial_angle_deg']=angle('vial.'+side[0])
            out[side+'_vial_y_m']=sum(v.y for v in vial)/len(vial)
            out[side+'_coat_gap_m']=min(f.tree(part).find_nearest(p)[3] for p in vial
                                          for part in ('Front tails','rear tail'))
    if code=='V222':
        out['hip_m']=f.bone('hips').z
        out['head_deg']=angle('head')+angle('neck')
        for side,s in (('Left',1),('Right',-1)):
            d='.'+side[0]
            panel=side+' knee panel'
            out[side+'_knee_deg']=degrees(f.axis('thigh'+d).angle(f.axis('shin'+d)))
            out[side+'_root_contacts']=len(f.tree(side+' fur seal').overlap(f.tree(side+' antler')))
            centre=f.bone('shin'+d)
            probe=V((s*.19,-1,.1)).normalized()
            near=f.tree(panel).ray_cast(centre,probe,.36)
            out[side+'_front_of_knee_m']=near[3]
            above_hem=[s*p.x for p in f.vertices(panel)
                        if p.y>f.bone('hips').y+.08 and p.z<f.bone('hips').z-.06]
            out[side+'_rear_half_gap_m']=min(above_hem) if above_hem else None
    if code=='V322':
        rim=f.vertices('Woven rim')
        centre=f.bone('hips')
        out['hip_m']=centre.z
        out['rim_width_m']=max(v.x for v in rim)-min(v.x for v in rim)
        out['rim_depth_m']=max(v.y for v in rim)-min(v.y for v in rim)
        out['rim_components']=pieces_after_weld(f.mesh['Woven rim'].data)
        out['left_knee_deg']=degrees(f.axis('thigh.L').angle(f.axis('shin.L')))
        out['front_rib_deg']=angle('rib00')
    if code=='V422':
        out['turn_deg']=angle('hips')
        out['curl_to_crown_m']=min(f.tree(which).find_nearest(p)[3]
                                     for p in f.vertices('Copper curls')
                                     for which in ('antler','forks','inner leaves','outer leaves'))
        out['dew_pieces']=pieces_after_weld(f.mesh['Dew on raised edges'].data)
        out['dew_to_scallops_m']=max(f.tree('Cream scallops').find_nearest(p)[3]
                                       for p in f.vertices('Dew on raised edges'))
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
            item['work_check']=stats
            print('MEASURE',code,ranges,flush=True)
            print('TEST',code,{k:len(v) for k,v in item['crossings'].items() if v},flush=True)
    path.write_text(json.dumps(data,indent=2)+'\n')


def inspect(code):
    studio=review.setup
    def setup(width,height,span,z,tilt,samples):
        scene=bpy.context.scene
        stage=studio(2240,464,span,.96,tilt,16)
        scene.cycles.samples=3
        scene.cycles.max_bounces=2
        if code=='V422':
            # Reduce ambient and soft lights while keeping a narrow cool edge.
            scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.073
            for obj in stage.objects:
                if obj.type!='LIGHT':continue
                obj.data.energy*=.36 if obj.name=='Edge' else .23
                if obj.name=='Edge':
                    obj.data.size=.52
                    obj.data.color=(.72,.87,1)
    review.setup=setup
    try:review.inspect(code,'--measure' not in sys.argv)
    finally:review.setup=studio
    probe(code)


def panel_test(code):
    # Compare triangles within the continuous cloth. Rejoin coincident edges
    # at UV seams in the rest coordinates only when deciding adjacency.
    part={'V322':'Woven rim','V422':'Garden train'}[code]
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
