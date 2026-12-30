"""Actual exported button hold and manual hood shapes, matched pose close review."""
from pathlib import Path
import math,sys,bpy
from mathutils import Matrix
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from build import setup,render
paths=[ROOT/'rigged/423.glb',ROOT/'lod/40m/423.glb',ROOT/'lod/120m/423.glb']
def review():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    rows=[(0,0,0),(0,0,90),(1,0,0),(1,0,90),(1,0,180),(0,1,90)]
    for i,path in enumerate(paths):
        before=set(bpy.context.scene.objects);acts=set(bpy.data.actions)
        bpy.ops.import_scene.gltf(filepath=str(path))
        figs=set(bpy.context.scene.objects)-before
        rig,=[o for o in figs if o.type=='ARMATURE']
        objects=[o for o in figs if o.type=='MESH' and o.find_armature()==rig]
        hood=next(o for o in objects if o.data.shape_keys)
        keys=hood.data.shape_keys.key_blocks
        for track in rig.animation_data.nla_tracks:track.mute=True
        a=next(a for a in set(bpy.data.actions)-acts if a.name.startswith('action_423_button'));rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0]
        bpy.context.scene.frame_set(38)
        for j,(low,clear,angle) in enumerate(rows):
            keys['Lowered'].value=low;keys['Clearance'].value=clear
            bpy.context.view_layer.update()
            graph=bpy.context.evaluated_depsgraph_get();rot=Matrix.Rotation(math.radians(angle),4,'Z')
            for ob in objects:
                ev=ob.evaluated_get(graph);mesh=bpy.data.meshes.new_from_object(ev,depsgraph=graph)
                copy=bpy.data.objects.new('LOD display',mesh);bpy.context.scene.collection.objects.link(copy)
                copy.matrix_world=Matrix.Translation(((i-1)*1.62,0,(len(rows)-1-j)*1.58))@rot@ev.matrix_world
        for o in figs:bpy.data.objects.remove(o,do_unlink=True)
    setup(1500,2200,9.7,4.7,0,4)
    scene=bpy.context.scene;scene.cycles.max_bounces=2;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=93
    render(ROOT/'lod/evidence/423-hood-review.jpg')
if __name__=='__main__':review()
