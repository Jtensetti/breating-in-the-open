"""Re-import and review the animated Foxfolk wardrobe GLBs.

    blender -t 2 -b --factory-startup --disable-autoexec --python-exit-code 1 \
        -P src/review_fox_womenswear.py -- --every-frame --fast S107 V107 V307 V407
"""
from pathlib import Path
import sys
import json
import bpy
from math import radians, pi, cos
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
import review_export as review
from check_fox_womenswear import CASES, TAIL, LOWER, PAW
from finish_fox_womenswear import bank, deploy, rot, ease

HEAD='Guard hair and throat'
BOOT='heeled boot'
FOOT='bare treadle paw'
EXTRA={
    'S107':[(TAIL,BOOT),('rear case',LOWER),('side case',LOWER),('front case',LOWER)],
    'V107':[(TAIL,BOOT),('Orange hinge plates',PAW)],
    'V307':[('Memory apron','indigo riding skirt'),(TAIL,FOOT),('Memory apron',FOOT),('linen underdress',FOOT),('indigo riding skirt',FOOT)],
    'V407':[(TAIL,BOOT),('Winter fan',HEAD),('Fur lined diagonal',LOWER),('fur border',LOWER),
            ('Fur lined diagonal','royal skirt'),('Fur lined diagonal',PAW),
            ('royal skirt',LOWER),('royal skirt',BOOT),('pale underskirt',BOOT),('fur border',BOOT)]
}


def motion_probe(code):
    """Report support contacts in the frame local to each task, independent of the sheet."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(review.ROOT/'rigged'/(code+'.glb')))
    rig,=[o for o in scene.objects if o.type=='ARMATURE']
    parts=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    for track in rig.animation_data.nla_tracks:track.mute=True
    action,=[a for a in bpy.data.actions if a.name.startswith('action_')]
    rig.animation_data.action=action
    rig.animation_data.action_slot=action.slots[0]
    last=round(action.frame_range[1])
    supports={}
    gaps={}
    contact={}
    if code=='V307':
        bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-.045,.403))
        seat=bpy.context.object
        seat.dimensions=(.30,.16,.046)
        bpy.context.view_layer.update()
        seat_tree=BVHTree.FromPolygons([seat.matrix_world@v.co for v in seat.data.vertices],
                        [t.vertices[:] for t in seat.data.loop_triangles],all_triangles=True)
    for frame in range(last+1):
        scene.frame_set(frame)
        t=frame/last
        graph=bpy.context.evaluated_depsgraph_get()
        meshes={o.name:o.evaluated_get(graph) for o in parts}
        def pts(name):
            o=meshes[name]
            return [o.matrix_world@v.co for v in o.data.vertices]
        def record(key,value):
            gaps.setdefault(key,[]).append(value*1000)
        if code=='S107':
            local=(rig.matrix_world@rig.pose.bones['hips'].matrix).inverted()
            # Hips has a nearly vertical local Y axis. Local X is lateral.
            record('brush lateral', (local@min(pts(TAIL),key=lambda p:p.z)).x)
            for k in ('Left rear case','Right rear case'):
                p=local@pts(k)[0]
                record(k+' drift',(p-supports.setdefault(k,p)).length)
        if code=='V107':
            unit=1.81/910
            yaw=rot(z=85*ease((t-.18)/.57))
            n=yaw@rot(0,bank(t))@V((0,0,1))
            origin=(rig.matrix_world@rig.pose.bones['hips'].matrix).translation
            origin.z=0
            # IK compensates for the lateral hip bob in the support frame.
            origin+=yaw@V((-origin.x,-2*unit,0))
            for s,k in ((1,'Left'),(-1,'Right')):
                boots=min((v-origin).dot(n) for v in pts(k+' heeled boot'))
                studs=min((v-origin).dot(n) for v in pts(k+' retracting studs'))
                record('bank: shoe',boots)
                record('bank: studs',studs)
                if deploy(t,s) in (0,1):
                    prefix='extended ' if deploy(t,s)==1 else 'stored '
                    record(prefix+'stud relative to boot',studs-boots)
                    if abs(min(boots,studs))<.0005:
                        contact[prefix+k]=contact.get(prefix+k,0)+1
        if code=='V307':
            for k,obj in meshes.items():
                points=pts(k)
                tree=BVHTree.FromPolygons(points,[tri.vertices[:] for tri in obj.data.loop_triangles],all_triangles=True)
                if tree.overlap(seat_tree):contact[k]=contact.get(k,0)+1
                if k==LOWER:
                    underside=[v.z-.426 for v in points if abs(v.x)<.15 and -.125<v.y<.035]
                    if underside:record('seat to trousers',min(underside))
            unit=1.759/910
            for s,k in ((1,'Left'),(-1,'Right')):
                top=(14+33*(.5+.5*s*cos(4*pi*t)))*unit
                paw=pts(k+' bare treadle paw')
                record(k+' treadle gap',min(v.z for v in paw)-top)
                record(k+' treadle edge',min(min(.085-abs(v.x-s*72*unit),.134-abs(v.y+.36)) for v in paw))
        if code=='V407':
            sole=pts('Left heeled boot')
            heel=(rig.matrix_world@rig.pose.bones['foot.L'].matrix).translation
            record('left boot',min(v.z for v in sole))
            record('left ankle',heel.z)
            record('right boot',min(v.z for v in pts('Right heeled boot')))
    measures={k:[round(min(v),4),round(max(v),4)] for k,v in gaps.items()}
    if code=='V107':
        for part in ('bank: shoe','bank: studs'):
            if measures[part][0]<-.05:
                raise ValueError(f'{part} crossed the tilted plane by more than 0.05 mm')
        if len(contact)!=4 or not all(contact.values()):
            raise ValueError('Missing support at stud deployment')
    if code=='V307' and contact:
        raise ValueError(f'Seat intersections {contact}')
    print('FIT',code,measures,contact,flush=True)
    return dict(id=code,frames=last+1,range_mm=measures,contacts=contact)


def inspect(code,sheet=True):
    probe=motion_probe(code)
    (review.ROOT/'production'/'poses'/(code+'-support.json')).write_text(json.dumps(probe,indent=2)+'\n')
    if "--probe" in sys.argv:return True
    review.CLEAR[code]=CASES[code]+EXTRA[code]
    setup=review.setup
    def studio(width,height,span,z,tilt,samples):
        scene=bpy.context.scene
        # Rotate the three special-action views into hip space for the banked turns.
        if code in ('S107','V107'):
            yaw=(135 if code=='S107' else 85)*ease((.5-.18)/.57)
            for o in scene.objects:
                i=round(o.matrix_world.translation.x/1.46)
                if i<1:continue
                origin=Matrix.Translation((i*1.46,0,0))
                o.matrix_world=origin@Matrix.Rotation(radians(-yaw),4,'Z')@origin.inverted()@o.matrix_world
        lights=setup(width,height,span,z,tilt,samples)
        if code=='V307':
            from form import _material
            wood=_material('845c41')
            def block(pos,size):
                bpy.ops.mesh.primitive_cube_add(size=1)
                o=bpy.context.object
                o.matrix_world=offset@Matrix.Translation(pos)@Matrix.Diagonal((*size,1.))
                o.data.materials.append(wood)
            for i in range(3):
                offset=Matrix.Translation(((i+1)*1.46,0,0))@Matrix.Rotation(radians(i*90),4,'Z')
                block((0,-.045,.403),(.30,.16,.046))
                block((0,-.045,.19),(.072,.072,.38))
                block((0,-.045,.017),(.24,.21,.034))
                for s in (-1,1):
                    h=(47 if s==1 else 14)*1.759/910
                    block((s*72*1.759/910,-.36,h-.009),(.17,.268,.018))
        if code=='S107':
            for light in bpy.data.lights:
                light.energy*=.12
                light.color=(.57,.72,1.)
            scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.04
        return lights
    review.setup=studio
    try:
        review.inspect(code,sheet)
    finally:
        review.setup=setup
    result=json.loads((review.ROOT/'production'/'poses'/(code+'.json')).read_text())
    return all(not any(clip['crossings'].values()) for clip in result.values())


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    if not all([inspect(code,'--measure' not in args) for code in args if not code.startswith('-')]):
        raise RuntimeError('Garment contact detected on exported clips')
