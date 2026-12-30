"""Reimport and render the four Knytling actions at frame 32 with review fixtures."""
from pathlib import Path
import math
import sys
import bpy
from mathutils import Matrix, Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from build import setup, render


def fixture(code):
    if code=='212':
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=.016, depth=.66,
                location=(0,-.218,1.101), rotation=(0,math.pi/2,0))
    else:
        lo,hi={
            '222':((-54,18,0),(54,148,102)),
            '232':((-157,-347,454),(157,-149,532)),
            '242':((169,-258,860),(393,-28,974))
        }[code]
        bpy.ops.mesh.primitive_cube_add(size=1,location=(Vector(hi)+Vector(lo))*.0005)
        bpy.context.object.scale=(Vector(hi)-Vector(lo))*.001
    ob=bpy.context.object
    mat=bpy.data.materials.new('Unpainted wood')
    mat.diffuse_color=(.30,.155,.069,1)
    ob.data.materials.append(mat)
    return ob


def tableau():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    for i,(code,degree) in enumerate([('212',-39),('222',113),('232',-49),('242',30)]):
        bpy.ops.import_scene.gltf(filepath=str(ROOT/'rigged'/(code+'.glb')))
        rig,=[o for o in scene.objects if o.type=='ARMATURE']
        for track in rig.animation_data.nla_tracks:track.mute=True
        action,=[a for a in bpy.data.actions if a.name.startswith('action_'+code)]
        rig.animation_data.action=action
        rig.animation_data.action_slot=action.slots[0]
        scene.frame_set(32)
        bpy.context.view_layer.update()
        transform=Matrix.Translation(((i-1.5)*.995,0,0))@Matrix.Rotation(math.radians(degree),4,'Z')
        graph=bpy.context.evaluated_depsgraph_get()
        meshes=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
        snapshots=[(bpy.data.meshes.new_from_object(o.evaluated_get(graph),depsgraph=graph),o.matrix_world.copy()) for o in meshes]
        for o in meshes+[rig]:bpy.data.objects.remove(o,do_unlink=True)
        for data,world in snapshots:
            copy=bpy.data.objects.new('Review',data)
            scene.collection.objects.link(copy)
            copy.matrix_world=transform@world
        obj=fixture(code)
        bpy.context.view_layer.update()
        obj.matrix_world=transform@obj.matrix_world
    setup(1860,624,4.0,.62,.045,16)
    scene.cycles.samples=6
    scene.cycles.max_bounces=2
    render(ROOT/'production/poses/canal-fixtures.png')


if __name__=='__main__':tableau()
