"""Re-import four guardians. Check work clearances, feature motion and the entire floor."""
from math import atan2,degrees
from pathlib import Path
import json
import sys
import bpy
import numpy as np
from mathutils import Vector as V,Matrix
from mathutils.bvhtree import BVHTree

SRC=Path(__file__).resolve().parent
sys.path.insert(0,str(SRC))
from check_bear_actions import Frame
from check_horn_garden import TESTS
import review_export as review

for code,pairs in TESTS.items():
    review.CLEAR[code]=pairs+[('Left shoe','Right shoe'),('hand','antler')]

review.CLEAR['V117']+=[('Right silver bracer','antler'),('Right silver bracer','forks'),
                       ('Right silver bracer','Cheeks and nose bridge'),('hand','High collar')]
review.CLEAR['V317']+=[('turned fold','Bodice'),('Rust placket','leg')]
review.CLEAR['V417']+=[('hand','Spine tree'),('ear plait','Fluted skirt')]

# All test fixtures are in metres, absent from the source and exported characters.
BARK=-.81
SENSOR=.137
BED=(.468,.87,-.264,.264,0,.285)


def bounds(box):
    a,b,c,d,e,f=box
    points=[(x,y,z) for z in (e,f) for x,y in ((a,c),(b,c),(b,d),(a,d))]
    faces=[(0,1,2,3),(4,5,6,7)]+[(j,(j+1)%4,(j+1)%4+4,j+4) for j in range(4)]
    return BVHTree.FromPolygons(points,faces)


def tree_box():
    return (-.622,.154,BARK-.23,BARK,0,2.38)


def box(box,paint,xoff=0):
    a,b,c,d,e,f=box
    bpy.ops.mesh.primitive_cube_add(size=1,location=(.5*(a+b)+xoff,.5*(c+d),.5*(e+f)))
    cube=bpy.context.object
    cube.dimensions=(b-a,d-c,f-e)
    mat=bpy.data.materials.new('Fitting colour')
    mat.use_nodes=True
    mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=paint+(1,)
    cube.data.materials.append(mat)
    return cube


def measure(code,f):
    def centre(name):
        verts=f.vertices(name)
        return sum(verts,V())/len(verts)
    def angle(name):
        b=f.rig.pose.bones[name]
        return degrees(b.matrix_basis.to_quaternion().angle)
    if code=='V117':
        grip=f.bone('GripR')
        def nearest(*parts):
            return min(v.y-BARK for name in parts for v in f.vertices(name))
        return dict(grip_height=grip.z,grip_above_head=grip.z-f.bone('head').z,
                    sensor_gap=grip.y-SENSOR-BARK,bracer_gap=nearest('Right silver bracer'),
                    antler_gap=nearest(*[side+' '+part for side in ('Left','Right')
                         for part in ('antler','forks','inner leaves','outer leaves')]))
    if code=='V217':
        axis=centre('Left antler')-centre('Right antler')
        def fit(side):
            return len(f.tree(side+' antler').overlap(f.tree('Cheeks and nose bridge')))
        return dict(head_bearing_deg=degrees(atan2(axis.y,axis.x)),left_root_contacts=fit('Left'),
                    right_root_contacts=fit('Right'),long_ribbon_height=min(p.z for p in f.vertices('Left ribbon')),
                    opening_above_brow=max(v.z for v in f.vertices('Open green crown'))-f.bone('head').z)
    if code=='V317':
        points=f.vertices('Left turned fold')
        anchor=f.bone('hips')
        fixed=f.vertices('Right turned fold')
        high=centre('Front buckles')
        center=centre('Rust placket')
        reach=max(points,key=lambda p:p.x)
        return dict(fold_tilt_deg=angle('fold.L'),lip_tilt_deg=angle('fold_tip.L'),
                    fold_over_bed=reach.x-BED[0],
                    height_over_bed=reach.z-BED[5],held_fold_width=max(p.x for p in fixed)-min(p.x for p in fixed),
                    held_fold_to_hips=(centre('Right turned fold')-anchor).length,
                    buckle_offset=abs(high.x-anchor.x),placket_offset=abs(center.x-anchor.x))
    angles=[angle(n.name) for n in f.rig.pose.bones if n.name.startswith('leaf_')]
    weights=[angle('hem%02d'%j) for j in range(11)]
    return dict(largest_leaf_angle_deg=max(angles),smallest_leaf_angle_deg=min(angles),
                largest_hem_angle_deg=max(weights),tree_lateral_offset=abs(centre('Spine tree').x-f.bone('spine').x),
                lowest_enamel=min(p.z for j in range(11) for p in f.vertices('Enamel %02d'%j)))


def extra_panel(code,scene):
    # Duplicate the reach in profile or the seed pour from the front with a temporary
    # contact fixture. The seven original views retain their uncluttered framing.
    objects=list(scene.objects)
    n=len(objects)//7
    assert n*7==len(objects)
    index=5 if code=='V117' else 4
    offset=4.875
    for obj in objects[index*n:(index+1)*n]:
        other=obj.copy()
        scene.collection.objects.link(other)
        other.location.x+=offset-(index-3)*1.46
    for obj in objects:obj.location.x-=.73
    if code=='V117':
        x,y,z=review_grip
        box((offset-BARK,offset-BARK+.112,-.5,.1,0,2.38),(.23,.095,.044))
        box((offset-y,offset-y+SENSOR,x-.021,x+.021,z-.019,z+.019),(.082,.20,.195))
        box((offset-y+SENSOR-.019,offset-y+SENSOR,x-.029,x+.029,z-.037,z+.037),(.18,.62,.51))
    else:
        a,b,c,d,e,h=BED
        box((offset+a,offset+b,c,d,e,h),(.20,.091,.042))
        box((offset+a,offset+b,c,d,h-.022,h),(.30,.14,.08))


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
    fixture=None
    for name,item in data.items():
        a=bpy.data.actions[name]
        rig.animation_data.action=a
        rig.animation_data.action_slot=a.slots[0]
        work=name.startswith('action_')
        if work and code in ('V117','V317'):
            if code=='V117':
                fixture=bounds(tree_box())
                label=' / Bark'
                targets=('Right silver bracer','antler','forks','outer leaves','inner leaves','hand')
            else:
                fixture=bounds(BED)
                label=' / Seedbed'
                targets=('Left turned fold','Left hand','Fluted skirt','Left shoe')
            for target in targets:item['crossings'][target+label]=[]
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
            if fixture:
                for target in targets:
                    hits=fixture.overlap(f.tree(target))
                    if hits:item['crossings'][target+label].append([tick,len(hits)])
            rows.append(measure(code,f))
        z,part,frame=min(floor)
        item['ground_check']=dict(frames=len(floor),min_mm=round(z*1000,3),part=part,frame=frame)
        item['lowest_sole_m']=[round(fn(soles),5) for fn in (min,max)]
        if z<-.00001:print('GROUND',code,name,item['ground_check'],flush=True)
        if work:
            ranges={key:[round(fn(r[key] for r in rows),6) for fn in (min,max)] for key in rows[0]}
            samples={str(i):{k:round(v,5) for k,v in rows[i].items()} for i in range(0,len(rows),8)}
            item['work_check']=dict(work_frame_count=len(rows),ranges=ranges,samples=samples)
            print('MEASURE',code,ranges,flush=True)
    path.write_text(json.dumps(data,indent=2)+'\n')


def inspect(code):
    global review_grip
    if code=='V117':
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene=bpy.context.scene
        scene.render.fps=30
        bpy.ops.import_scene.gltf(filepath=str(SRC.parent/'rigged'/(code+'.glb')))
        rig=next(o for o in scene.objects if o.type=='ARMATURE')
        for tr in rig.animation_data.nla_tracks:tr.mute=True
        a=bpy.data.actions['action_V117_scan']
        rig.animation_data.action=a
        rig.animation_data.action_slot=a.slots[0]
        scene.frame_set(32)
        review_grip=rig.matrix_world@rig.pose.bones['GripR'].head
    studio=review.setup
    def setup(width,height,span,z,tilt,samples):
        scene=bpy.context.scene
        extra=code in ('V117','V317')
        if extra:extra_panel(code,scene)
        cells=8 if extra else 7
        top=2.21 if code=='V117' else 2.06
        studio(336*cells,round(336*top/1.46),1.46*cells,top/2-.022,.033,16)
        scene.cycles.samples=4
        scene.cycles.max_bounces=2
    review.setup=setup
    try:review.inspect(code,'--measure' not in sys.argv)
    finally:review.setup=studio
    probe(code)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for code in args:
        if not code.startswith('-'):inspect(code)
