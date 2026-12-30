"""Read the actual baked traveller GLBs back and check the sightlines and stair fixture."""
from math import degrees,radians
from pathlib import Path
import json
import sys
import bpy
import numpy as np
from mathutils import Vector as V, Matrix

SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
from check_bear_actions import Frame
from review_horn_garden import bounds,box
from finish_shadow_lantern import STEP,RISE,FIT
from check_shadow_lantern import TESTS
import review_export as review

review.CLEAR.update(TESTS)


def stairs():
    unit=FIT['V404'][-1]/FIT['V404'][-2]
    return [(-.236,.236,-(112+STEP*i)*unit,-(112+STEP*(i-1))*unit,0,i*RISE*unit) for i in [1,2,3]]


def measure(code,f):
    out={}
    def angle(name):
        return degrees(f.rig.pose.bones[name].matrix_basis.to_quaternion().angle)
    def gap(a,b):
        surface=f.tree(b)
        return min(surface.find_nearest(v)[3] for v in f.vertices(a))
    if code=='V104':
        out['collar_lift_m']=f.rig.pose.bones['collar'].location.length
        # Recover the two local axes from the exported vertices and joint.
        # This keeps the ray definition invariant under glTF axis conversion.
        right=f.vertices('Right lens')
        left=f.vertices('Left lens')
        across=sum(left,V())/len(left)-sum(right,V())/len(right)
        direction=across.cross(f.axis('head')).normalized()
        out['down_deg']=degrees(direction.angle(V((0,0,1))))-90
        targets=['Folding collar','Storm hood','Cross wrap','Head band',
                 'Left translucent shell','Right translucent shell']
        for side in ('Left','Right'):
            lens=side+' lens'
            at=max(f.vertices(lens),key=lambda p:p.dot(direction))
            out[side+'_obstructed']=sum(f.tree(n).ray_cast(at,direction,1)[0] is not None for n in targets)
            out[side+'_collar_gap_m']=gap(lens,'Folding collar')
        out['shell_fold_deg']=angle('edge.L')
        # A geometric overlap estimate. Alpha blending is still renderer dependent.
        rear=[p for p in f.vertices('Cerise skirt') if p.y>f.bone('hips').y]
        shell=f.tree('translucent shell')
        out['rear_cerise_behind_shell']=sum(shell.ray_cast(p,V((0,1,0)),.6)[0] is not None
                                           for p in rear)/len(rear)
    elif code=='V204':
        out['step_span_m']=abs(f.bone('foot.L').y-f.bone('foot.R').y)
        for side in ('Left','Right'):
            out[side+'_buckle_gap_m']=min(gap(side+' buckle',part) for part in ('velvet','border','velvet blooms'))
    else:
        falls=[f.tree('Tier '+str(j)) for j in (1,2,3)]
        gold=f.vertices('Gold waves')
        out['embroidery_clear_of_tiers']=sum(all(t.ray_cast(p,V((0,-1,0)),.65)[0] is None
                                             for t in falls) for p in gold)/len(gold)
        for i in range(3):
            out['layer'+str(i)+'_deg']=angle('layer'+str(i))
            out['tier'+str(i+1)+'_low_m']=min(v.z for v in f.vertices('Tier '+str(i+1)))-f.bone('hips').z
        for side in ('Left','Right'):
            out[side+'_sole_m']=min(v.z for part in (' shoe',' heel') for v in f.vertices(side+part))
            out[side+'_advance_m']=-f.bone('foot.'+side[0]).y
        # Leave a 0.1 mm skin at tread height to distinguish contact from penetration.
        gauges=[bounds((*piece[:5],piece[5]-.0001)) for piece in stairs()]
        for part in ('shoe','heel','leg','Tier 1','Tier 2','Tier 3','Gold waves'):
            out[part+'_stair_hits']=sum(len(f.tree(part).overlap(g)) for g in gauges)
    return out


def probe(code,metric=measure):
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
            if not work:continue
            rows.append(metric(code,f))
        z,part,frame=min(floor)
        item['ground_check']=dict(frames=len(floor),min_mm=round(z*1000,3),part=part,frame=frame)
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
    spacing=1.38 if code=='V404' else 1.16
    def setup(width,height,span,z,tilt,samples):
        scene=bpy.context.scene
        top=2.23 if code=='V404' else 1.96
        if code=='V404':
            objects=sorted(scene.objects,key=lambda o:o.name)
            assert len(objects)%7==0
            j=len(objects)//7
            for obj in objects[5*j:6*j]:obj.location.x-=.33
            for k in (1,2,3):
                turn=Matrix.Rotation(radians((k-1)*90),3,'Z')
                for i,piece in enumerate(stairs()):
                    cube=box(piece,(.18+i*.06,.135+i*.04,.133+i*.03))
                    cube.location=turn@cube.location+V((spacing*k-(.33 if k==2 else 0),0,0))
                    cube.rotation_euler.z=radians((k-1)*90)
        studio(1750,round(1750*top/span),span,top*.49,tilt,16)
        scene.cycles.samples=2
        scene.cycles.max_bounces=2
    review.setup=setup
    try:review.inspect(code,'--measure' not in sys.argv,spacing=spacing)
    finally:review.setup=studio
    probe(code)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for code in args:
        if not code.startswith('-'):inspect(code)
