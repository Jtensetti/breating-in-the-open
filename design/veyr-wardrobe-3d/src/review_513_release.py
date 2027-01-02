"""Rendered front-fastener progression on the original release action at 0/8/16/32."""
from pathlib import Path
import math,sys,bpy
from mathutils import Matrix
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from build import setup,render
paths=[ROOT/'rigged/513.glb',ROOT/'lod/40m/513.glb',ROOT/'lod/120m/513.glb']
def review():
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.render.fps=30
    rows=(0,8,16,32)
    for i,path in enumerate(paths):
        before=set(bpy.context.scene.objects);acts=set(bpy.data.actions)
        bpy.ops.import_scene.gltf(filepath=str(path))
        figs=set(bpy.context.scene.objects)-before
        rig,=[o for o in figs if o.type=='ARMATURE']
        objects=[o for o in figs if o.type=='MESH' and o.find_armature()==rig]
        for track in rig.animation_data.nla_tracks:track.mute=True
        a=next(a for a in set(bpy.data.actions)-acts if a.name.startswith('action_513_release'));rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0]
        for j,frame in enumerate(rows):
            bpy.context.scene.frame_set(frame)
            graph=bpy.context.evaluated_depsgraph_get()
            for ob in objects:
                ev=ob.evaluated_get(graph);mesh=bpy.data.meshes.new_from_object(ev,depsgraph=graph)
                copy=bpy.data.objects.new('LOD display',mesh);bpy.context.scene.collection.objects.link(copy)
                copy.matrix_world=Matrix.Translation(((i-1)*1.25,0,(len(rows)-1-j)*1.4))@ev.matrix_world
        for o in figs:bpy.data.objects.remove(o,do_unlink=True)
    setup(1500,2200,5.9,2.7,0,4)
    scene=bpy.context.scene;scene.cycles.max_bounces=2;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=93
    render(ROOT/'lod/evidence/513-release-review.jpg')
if __name__=='__main__':review()
