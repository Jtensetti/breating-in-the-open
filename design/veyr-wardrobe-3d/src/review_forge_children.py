"""Reopen the four child exports, measure named contacts and stage the paddock rail."""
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
from finish_forge_children import DISCS
import review_export as review

BODY='Joined shoulders sleeves wrists and palms'
LEGS='Joined seat and gathered legs'
RAIL=(-.24,.24,-.168,-.1414,.778,.801)
TESTS={
    '513':[('horn','Folded hood'),('mitten','pocket'),('mitten','split forepart'),
           ('Toggle peg 5','Folded hood'),('Toggle loop 5','Folded hood'),
           ('Left lace boot','Right lace boot'),('horn','Coat back'),
           ('mitten','Saddle webbing'),('pocket','Ribbed undershirt'),
           ('Folded hood','Cheeks and nose bridge'),('horn','sleeve')]+
          [('mitten','Toggle loop '+str(i)) for i in range(1,6)],
    '523':[('Left vent panel','Right vent panel'),('flared sleeve','fingers'),
           ('flared sleeve','vent panel'),('vent panel','fingers'),
           ('Standing cross collar','Curled crown'),('Standing cross collar','First felt disc'),
           ('horn','Standing cross collar'),('Left boot and bindings','Right boot and bindings'),
           ('fingers','embroidered pony'),('fingers',LEGS)]+
          [('flared sleeve',key+' felt disc') for key in DISCS],
    '533':[('Copper ticking','short bell sleeve'),('Copper ticking',LEGS),('Open bread pouch','fingers'),
           ('Open bread pouch','First winter return'),('plait','Cropped fir jacket'),('plait','ear'),
           ('plait','Gold grain on fir'),('First winter return',LEGS),('horn','Cropped fir jacket'),
           ('Left wooden clog and stocking','Right wooden clog and stocking')]+
          [('Round loaf',part) for part in ('Open bread pouch','Copper ticking','Waist binding',
                                            'Cropped fir jacket','fingers','First winter return',BODY)],
    '543':[('Lift cape',p) for p in (BODY,'fingers','Curled crown','Fringed tails','horn',LEGS)]+
          [('Fringed tails','fingers'),('horn','Standing collar'),('horn','Low shell clasp'),
           ('Low shell clasp','Cheeks and nose bridge'),('Left boot and bindings','Right boot and bindings'),
           ('Leaf binding','fingers'),('Leaf binding',BODY),('Leaf binding','Fringed tails'),
           ('Fringed tails',LEGS),('Lift cape','boot welt')]
}
review.CLEAR.update(TESTS)


def measure(code,f):
    out={}
    def angle(name):
        return degrees(f.rig.pose.bones[name].matrix_basis.to_quaternion().angle)
    def gap(a,b):
        surface=f.tree(b)
        return min(surface.find_nearest(v)[3] for v in f.vertices(a))
    if code=='513':
        for i in range(1,6):
            key=str(i)
            out['loop'+key+'_angle']=angle('loop'+key)
            out['loop'+key+'_peg_m']=gap('Toggle loop '+key,'Toggle peg '+key)
            out['loop'+key+'_engaged']=int(bool(f.tree('Toggle loop '+key).overlap(f.tree('Toggle peg '+key))))
        out['horn_hood_m']=gap('Folded hood','horn')
        out['opening_m']=min(v.x for v in f.vertices('Left split forepart'))-max(v.x for v in f.vertices('Right split forepart'))
        out['webbing_contact']=int(bool(f.tree('Saddle webbing').overlap(f.tree(LEGS))))
    elif code=='523':
        for key in DISCS:
            points=f.vertices(key+' felt disc')
            axis=f.axis(key)
            depths=[p.dot(axis) for p in points]
            out[key+'_depth_m']=max(depths)-min(depths)
            if key=='Second':
                tip=min(points,key=lambda p:p.y)
                out['front_m']=tip.y
                out['rail_height_m']=tip.z
                out['rail_gap_m']=tip.y-RAIL[3]
        out['finger_sleeve_m']=min(gap(s+' fingers','flared sleeve') for s in ('Left','Right'))
        out['rail_hits']=sum(len(f.tree(n).overlap(bounds(RAIL))) for n in f.mesh)
    elif code=='533':
        edge=f.vertices('First winter return')
        hem=[min(v.z for v in edge if (v.x-f.bone('hips').x)*s>.165) for s in (-1,1)]
        out['hem_height_m']=sum(hem)/2-f.bone('hips').z
        out['edge_difference_m']=abs(hem[0]-hem[1])
        out['loaf_fingers_m']=gap('Round loaf','fingers')
        out['loaf_pouch_gap_m']=gap('Round loaf','Open bread pouch')
        out['loaf_back_gap_m']=gap('Round loaf','Copper ticking')
        out['above_opening_m']=min(v.z for v in f.vertices('Round loaf'))-max(v.z for v in f.vertices('Open bread pouch'))
    else:
        out['cape_tip_m']=min(v.z for v in f.vertices('Lift cape'))-f.bone('hips').z
        out['head_deg']=degrees(f.axis('head').angle(V((0,0,1))))
        out['clasp_face_m']=gap('Cheeks and nose bridge','Low shell clasp')
        out['clasp_horn_m']=gap('Low shell clasp','horn')
        out['cape_to_fingers_m']=min(gap(side+' fingers','Lift cape') for side in ('Left','Right'))
        out['clasp_attached']=int(bool(f.tree('Low shell clasp').overlap(f.tree('Lift cape'))))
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
            rows.append(measure(code,f))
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
    def setup(width,height,span,z,tilt,samples):
        scene=bpy.context.scene
        studio(2112,round(2112*1.347/span),span,.654,tilt,16)
        scene.cycles.samples=2
        scene.cycles.max_bounces=2
        if code=='523':
            for j in (1,2,3):
                cube=box(RAIL,(.19,.084,.043))
                cube.location=Matrix.Rotation(radians((j-1)*90),3,'Z')@cube.location+V((j,0,0))
                cube.rotation_euler.z=radians((j-1)*90)
    review.setup=setup
    try:review.inspect(code,'--measure' not in sys.argv,spacing=1.25 if code=='543' else 1.0)
    finally:review.setup=studio
    probe(code)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for code in args:
        if not code.startswith('-'):inspect(code)
