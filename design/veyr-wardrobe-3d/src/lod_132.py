"""132 · The Malt Carrier — individually fitted, animated 40m and 120m cuts.

Run Blender 5.3.1 with the exact accepted close export. Shared mesh operations
come from lod_112; the pattern cutting, beard, ringlets and sash here are 132.
"""
from pathlib import Path
import math,sys,hashlib
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_112 import components,reduce,proxy,hull,normalize
from copy_lod_clips import copy_clips
NEAR=ROOT/'rigged/132.glb'
EXPECTED='3bc2f1d78932ba3c42475a3cc8d837a7dded6ef52563db294dd74d383312806a'
UNIT=1.921/923
MID={
'Back malt apron':350,'Front malt apron':350,'Barley stitching':320,'Braided beard':240,
'Brewer sash':230,'Brows and mouth':130,'Cheek paint':30,'Cheeks and nose bridge':250,
'Combed hair':130,'Crimson ends':75,'Crown locks':180,'Dark ringlets':480,'Gathered hair':40,
'Joined seat and folded trousers':410,'Linen tails':110,'Moustache and chin':65,'Nape':50,
'Rolled collar':100,'Shoulders and continuous sleeves':575,
}
for side in ('Left','Right'):
 for name,cap in {'hand':120,'long ear':65,'rolled cuff':90,'shoe':110}.items():MID[f'{side} {name}']=cap
FAR={
'Back malt apron':56,'Front malt apron':56,'Barley stitching':20,'Braided beard':68,
'Brewer sash':40,'Cheeks and nose bridge':46,'Combed hair':40,'Crimson ends':16,'Dark ringlets':84,
'Joined seat and folded trousers':88,'Linen tails':42,'Nape':18,'Rolled collar':12,
'Shoulders and continuous sleeves':130,
}
for side in ('Left','Right'):
 for name,cap in {'hand':18,'long ear':12,'rolled cuff':12,'shoe':24}.items():FAR[f'{side} {name}']=cap
def linear(h):
 a=[int(h[i:i+2],16)/255 for i in (0,2,4)]
 return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in a)+(1.,)

def loft(ob,rig,rows,n,colors=None,wave=0,caps=True):
 verts=[(x+rx*math.cos(j*2*math.pi/n)*(1+wave*math.sin(3*j+i)),y+ry*math.sin(j*2*math.pi/n)*(1+wave*math.sin(3*j+i)),z) for i,(z,rx,ry,x,y) in enumerate(rows) for j in range(n)]
 faces=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(rows)-1) for j in range(n)]
 if caps:faces.extend([tuple(reversed(range(n))),tuple((len(rows)-1)*n+j for j in range(n))])
 cols=None if not colors else [linear(colors[(i//n)%len(colors)]) for i in range(len(faces))]
 proxy(ob,rig,verts,faces,cols)

def scalp(ob,rig):
 n=10;verts=[]
 for r in range(2):
  for j in range(n):
   a=j*2*math.pi/n;front=max(0.,-math.sin(a));back=max(0.,math.sin(a))
   if not r:verts.append((.113*math.cos(a),.008+.132*math.sin(a),1.697+.087*front-.032*back))
   else:verts.append((.088*math.cos(a),.01+.099*math.sin(a),1.84+.015*front))
 verts.append((0,.012,1.861))
 faces=[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]
 faces.extend((n+j,n+(j+1)%n,2*n) for j in range(n));faces.append(tuple(reversed(range(n))))
 proxy(ob,rig,verts,faces,[linear('33211f' if i%2 else '4a3229') for i in range(len(faces))])

def aprons(rig,parts,distance):
 import form,m132,finish_willow_men as maker
 form.reset();m132.build();maker.patterns=form._parts.copy();form._parts.clear()
 maker.unit=UNIT;maker.STEEL=form.mat('Brass and steel','d0ad73',.72,.38)
 maker.brewer(*maker.figure(2))
 for name in ('Front malt apron','Back malt apron'):
  ob=next(o for o in parts if o.name==name)
  orig=form._parts[name][0][:319]
  # Retain curved width and both independently-weighted halves of each drape.
  # Paint seven warp stripes directly into the continuous grid rather than
  # letting skinny decorative threads detach from the cloth after decimation.
  cols=list(range(29)) if distance==40 else [0,1.2,5,8,13.4,14.6,20,24,26.8,28]
  rows=[0,2,4,6,8,9,10] if distance==40 else [0,3,7,10]
  verts=[]
  for i in rows:
   for c in cols:
    j=min(27,int(c));f=c-j
    verts.append(tuple(Vector(orig[i*29+j]).lerp(Vector(orig[i*29+j+1]),f)*UNIT))
  n=len(cols);faces=[];colors=[]
  for i in range(len(rows)-1):
   for j in range(n-1):
    faces.append((i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j));colors.append(linear('edb763' if j in ((0,2,3,9,11,16,18,24,25,27) if distance==40 else (0,2,4,6,8)) else 'b55030'))
  proxy(ob,rig,verts,faces,colors)

def cuts(distance):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.context.scene.render.fps=30
 bpy.ops.import_scene.gltf(filepath=str(NEAR))
 scene=bpy.context.scene
 rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for pb in rig.pose.bones:pb.matrix_basis.identity()
 bpy.context.view_layer.update()
 parts=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
 caps=MID if distance==40 else FAR
 aprons(rig,parts,distance)
 bpy.ops.object.select_all(action='DESELECT')
 for ob in list(parts):
  name=ob.name
  if name not in caps:
   parts.remove(ob);bpy.data.objects.remove(ob,do_unlink=True);continue
  if distance==40:
   if not name.endswith('malt apron'):components(ob,limit=.012 if name in ('Barley stitching','Braided beard','Brows and mouth','Cheek paint') else .022)
  else:
   if name.endswith('malt apron'):pass
   elif name=='Combed hair':scalp(ob,rig)
   elif name=='Dark ringlets':
    verts=[];faces=[];colors=[]
    for side in (-1,0,1):
     off=len(verts);rows=[(1.776,.044,.035,side*.053,.114),(1.68,.083,.061,side*.101,.156),(1.52,.078,.056,side*.103,.173),(1.369+.045*abs(side),.016,.016,side*.067,.206)]
     for i,(z,rx,ry,x,y) in enumerate(rows):
      for j in range(4):
       a=math.tau*j/4+(.4 if i%2 else -.15)
       verts.append((x+rx*math.cos(a),y+ry*math.sin(a),z))
     for i in range(3):
      for j in range(4):
       faces.append((off+i*4+j,off+i*4+(j+1)%4,off+(i+1)*4+(j+1)%4,off+(i+1)*4+j));colors.append(linear('51332a' if (j+i)%2 else '2e1d1b'))
     faces.extend([tuple(off+j for j in reversed(range(4))),tuple(off+12+j for j in range(4))]);colors.extend([linear('39251e')]*2)
    proxy(ob,rig,verts,faces,colors)
   elif name=='Braided beard':
    # Broad, short forked chin narrows to a long weighted braid; the jade
    # constriction is a color band on the same closed beard shell.
    loft(ob,rig,[(1.637,.075,.039,0,-.125),(1.588,.067,.042,0,-.157),(1.535,.04,.034,0,-.191),(1.507,.028,.026,0,-.212),(1.483,.014,.015,0,-.221),(1.405,.012,.016,0,-.231),(1.386,.002,.003,0,-.231)],6,['83391a','743116','743116','468367','682312','933619'])
   elif name=='Brewer sash':
    loft(ob,rig,[(1.057,.190,.174,0,0),(1.093,.204,.188,0,0),(1.152,.204,.188,0,0),(1.187,.188,.169,0,0)],8,['7c2631','913035','7c2631'],caps=False)
   elif name.endswith(('hand','shoe')):hull(ob,rig)
   elif name=='Barley stitching':components(ob,limit=.085)
   elif name.endswith('long ear'):components(ob,largest_only=True)
   else:components(ob,limit=.025)
  reduce(ob,caps[name]);normalize(ob);ob.data.validate();ob.data.calc_loop_triangles()
  if distance==120 and name=='Shoulders and continuous sleeves':
   # Repaint the atlas-specific deep linen opening and wine cropped vest
   # on the coarse, continuous torso. Preserve the arm skin/sleeve split
   # rather than letting an averaged decimation colour erase the opening.
   attr=ob.data.color_attributes.get('Color')
   assert attr and attr.domain=='CORNER'
   for f in ob.data.polygons:
    vtx=[ob.data.vertices[i] for i in f.vertices]
    p=sum((v.co for v in vtx),Vector())/len(vtx)/UNIT
    torso=sum(g.weight for v in vtx for g in v.groups if ob.vertex_groups[g.group].name in ('hips','spine','chest'))/len(vtx)
    if torso<.58:continue
    x,y,z=p
    shade='a4562d' if y<-12 and abs(x)<(z-556)*.36 else '7c2631' if (y>0 or abs(x)>34) and z>613 else 'efd4ac'
    for li in f.loop_indices:attr.data[li].color=linear(shade)
  assert len(ob.data.polygons)>0,name
  print('PART',distance,name,len(ob.data.loop_triangles),flush=True)
 count=sum(len(o.data.loop_triangles) for o in parts)
 print('LOD',distance,count,flush=True)
 assert count<=(5000 if distance==40 else 900),count
 for ob in parts:ob.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join()
 mesh=bpy.context.object;mesh.name=f'132 distance {distance}m';assert mesh.find_armature()==rig
 bpy.ops.object.select_all(action='DESELECT')
 for o in [mesh,rig]:o.select_set(True)
 for o in scene.objects:
  if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{distance}m'/'132.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,
 export_yup=True,export_extras=True,export_skins=True,export_animations=True,
 export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
 export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for distance in (40,120):cuts(distance)
