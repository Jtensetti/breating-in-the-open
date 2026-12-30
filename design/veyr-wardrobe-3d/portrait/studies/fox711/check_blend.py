import bpy,sys,os
from mathutils import Vector
from pathlib import Path
s=bpy.context.scene
g=[ob for ob in s.objects if ob.type=='CURVES']
assert len(g)==2 and sum(len(ob.data.curves) for ob in g)==454580
assert all(ob.parent_bone=='head' for ob in g)
rig=g[0].parent
assert len(rig.data.bones)==45
assert len(bpy.data.actions)==5
print("Curve groups, bones and actions",len(g),len(rig.data.bones),len(bpy.data.actions))
print("Active view",s.frame_current,s.camera.data.lens,s.camera.location[:])
print("File images",[(im.name, bool(im.packed_file)) for im in bpy.data.images])
assert all(im.packed_file for im in bpy.data.images if im.source=='FILE')
cam=s.camera;cam.data.lens=72
cam.rotation_euler=(Vector((.0101,-.0547,1.5043))-cam.location).to_track_quat('-Z','Y').to_euler()
s.render.resolution_x=s.render.resolution_y=1200
s.cycles.samples=14
s.render.filepath=str(Path(sys.argv[-1]).resolve());bpy.ops.render.render(write_still=True)
