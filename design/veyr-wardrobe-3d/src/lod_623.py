"""623 First Riding Lesson — source fitted youth vest, three pommel closures, barred wing and tail."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart
from lod_112 import components,reduce,normalize
from copy_lod_clips import copy_clips,read,write
NEAR=ROOT/'rigged/623.glb';EXPECTED='15b40360d5661aec7d61271850ac3db93792ac3fd3cd366bb8f3c240b229985e'
MID={'Bound collar':90,'Cheeks':230,'Dorsal seam':30,'Feather socket':60,'Gathered riding breeches':330,'Linen undershirt':110,'Lower bill':90,'Lower linen knot':110,'Middle linen knot':110,'Upper linen knot':110,'Upper bill':100,'Swept crest':175,'Tail fan -1':100,'Tail fan 0':80,'Tail fan 1':100}
FAR={'Bound collar':16,'Cheeks':45,'Dorsal seam':0,'Feather socket':24,'Gathered riding breeches':80,'Linen undershirt':0,'Lower bill':16,'Lower linen knot':18,'Middle linen knot':44,'Upper linen knot':18,'Upper bill':20,'Swept crest':24,'Tail fan -1':12,'Tail fan 0':12,'Tail fan 1':12}
MID['Throat']=50;FAR['Throat']=12
for side in ('Left','Right'):
 for n,m,fa in [('armhole piping',64,0),('eye',85,12),('golden sprig',80,8),('linen fall',120,18),('notched vest',210,54),('scaled foot',300,64),('trouser stitches',20,0),('wing',225,44),('wrapped shin',130,0)]:
  MID[side+' '+n]=m;FAR[side+' '+n]=fa
 for i in range(5):MID[side+' flight '+str(i)]=65;FAR[side+' flight '+str(i)]=10

def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts

 if d==120:
  from math import tau,sin,cos
  U=1.17/910*1000
  for s,side in ((1,'Left'),(-1,'Right')):
   n=side+' wrapped shin'
   rows=[(69,19,20,65,6),(108,20,22,64,7),(158,28,30,64,4),(195,33,34,64,0)]
   f.grid(n,n,[[Vector(((s*x+w*sin(j*tau/5))*U,(y-dep*cos(j*tau/5))*U,z*U)) for j in range(5)] for z,w,dep,x,y in rows],lambda i,j:(.21,.13,.057) if (i+j)%3 else (.30,.22,.11),True,True)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep every closure, feather, talon and tail source group. Small decorative fragments only.
    components(o,limit=.001 if ('knot' in n or 'foot' in n or 'sprig' in n or 'fan' in n) else .005)
    reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    if n.endswith('scaled foot'):
      inv=o.matrix_world.inverted()
      floor=min((o.matrix_world@v.co).z for v in o.data.vertices)
      for v in o.data.vertices:
       q=o.matrix_world@v.co;q.z-=floor*max(0,1-q.z/.04);v.co=inv@q
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'623 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'623.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
