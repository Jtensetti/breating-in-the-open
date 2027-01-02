"""S101 Current Runner: fitted iridescent gathered cuffs, split toe soles, silver arm and illuminated Y harness."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,normalize
from copy_lod_clips import copy_clips,read,write
from finish_fox import ease,chain,mix

from math import sin,cos,tau,pi,sqrt
NEAR=ROOT/'rigged/S101.glb';EXPECTED='388d715b3caff02b6b0efc22b5c8eaf0664496865ddaa542090c6a4320388dec'
U=1880/898
def p(x,y,t):return Vector((x*U,y*U,t*U))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Bodice': 330, 'Brows and mouth': 220, 'Cheek paint': 16, 'Cheeks and nose bridge': 340, 'Combed hair': 90, 'Ear drops': 28, 'Facing': 70, 'Forearm casing': 110, 'Guide light': 105, 'Hair cushion': 120, 'Hinge': 105, 'Left hand': 110, 'Left hand trim': 45, 'Mechanical root': 50, 'Nape': 90, 'Nape drop': 54, 'Pocket straps': 18, 'Shoulder cup': 104, 'Upper casing': 90, 'Waist yoke': 120, 'White curls': 0, 'Y harness': 220, 'Left ankle strap': 35, 'Left gathered cuff': 0, 'Left hip return': 20, 'Left inner pad': 0, 'Left leg': 255, 'Left leg zip': 45, 'Left long ear': 65, 'Left outer pad': 0, 'Left runner patch': 90, 'Left shoe': 0, 'Left sleeve': 125, 'Left yellow tabs': 44, 'Right ankle strap': 35, 'Right gathered cuff': 0, 'Right hip return': 20, 'Right inner pad': 0, 'Right leg': 255, 'Right leg zip': 45, 'Right long ear': 65, 'Right outer pad': 0, 'Right runner patch': 90, 'Right shoe': 0, 'Right sleeve': 125, 'Right yellow tabs': 44, 'Right hand': 110}
FAR={'Bodice': 64, 'Brows and mouth': 24, 'Cheek paint': 0, 'Cheeks and nose bridge': 60, 'Combed hair': 0, 'Ear drops': 0, 'Facing': 20, 'Forearm casing': 24, 'Guide light': 34, 'Hair cushion': 0, 'Hinge': 18, 'Left hand': 18, 'Left hand trim': 0, 'Mechanical root': 12, 'Nape': 24, 'Nape drop': 8, 'Pocket straps': 0, 'Shoulder cup': 20, 'Upper casing': 18, 'Waist yoke': 32, 'White curls': 0, 'Y harness': 34, 'Left ankle strap': 0, 'Left gathered cuff': 0, 'Left hip return': 8, 'Left inner pad': 0, 'Left leg': 60, 'Left leg zip': 8, 'Left long ear': 20, 'Left outer pad': 0, 'Left runner patch': 15, 'Left shoe': 0, 'Left sleeve': 36, 'Left yellow tabs': 8, 'Right ankle strap': 0, 'Right gathered cuff': 0, 'Right hip return': 8, 'Right inner pad': 0, 'Right leg': 60, 'Right leg zip': 8, 'Right long ear': 20, 'Right outer pad': 0, 'Right runner patch': 15, 'Right shoe': 0, 'Right sleeve': 36, 'Right yellow tabs': 8, 'Right hand': 18}

MID.update({'Cheeks and nose bridge':300,'Bodice':290,'Hair cushion':85})
FAR.update({'Bodice':50,'Cheeks and nose bridge':38,'Left leg':45,'Right leg':45,'Left runner patch':12,'Right runner patch':12,'Left sleeve':28,'Right sleeve':28,'Facing':12,'Waist yoke':25,'Nape':16})
CREAM='edd9b7';MILK='fff0d6';BLACK='24212a'
def ring(f,n,rows,k,col,cap=True):
 f.grid(n,n,[[p(x+w*sin(tau*j/k),y-h*cos(tau*j/k),z)for j in range(k)]for z,w,h,x,y in rows],col,True,cap)
def shells(f,d):
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' gathered cuff'
  rings=[(526,35,37,145,-14),(535,37,40,143,-11),(546,34,37,140,-9),(557,46,48,140,-9),(567,42,42,138,-8),(577,38,38,137,-6),(588,51,48,135,-6),(604,45,43,130,-5),(611,39,39,127,-2),(620,46,47,125,-1),(633,44,45,116,-1),(649,41,43,107,-1)]
  ind=[0,2,3,5,6,8,9,11] if d==40 else [0,3,6,11]
  k=12 if d==40 else 7
  def pt(i,j):
   z,w,h,x,y=rings[i];a=tau*j/k
   if d==120 and i<6:w+=6;h+=6
   bump=4*sin(5*a+.6*i) if d==40 else 2*sin(3*a+.6*i)
   zu=z+4*sin(4*a+.34*i)+6*sin(a)*s
   ease_x=17*max(0,min(1,(zu-591)/45))*max(0,min(1,(717-zu)/44))
   return p(s*x+w*sin(a)+bump*sin(a)+s*ease_x,y-h*cos(a)-bump*cos(a),zu)
  f.grid(n,n,[[pt(i,j) for j in range(k)] for i in ind],lambda i,j:rgb(['b49e81',CREAM,'a28ca1','8da59c',MILK][(j+2*i)%5] if i>0 else CREAM),True,False)
  x=s*86;n=side+' shoe'
  rs=[(3,24,44,x,-12),(9,27,45,x,-12),(17,28,47,x,-12),(36,27,46,x,-11),(53,24,32,x,-4),(68,22,25,x,0)]
  ring(f,n,rs if d==40 else [rs[0],rs[3],rs[-1]],10 if d==40 else 4,lambda i,j:rgb(BLACK if i==0 and d==40 else CREAM))
  for q,pad in ((-1,'inner pad'),(1,'outer pad')):
   w=12 if q<0 else 17;xx=x+s*q*(w+2);n=side+' '+pad
   rs=[(0,w-2,34,xx,-66),(6,w,36,xx,-66),(11,w,35,xx,-66),(25,w-1,33,xx,-65),(32,w-3,26,xx,-57),(36,w-6,16,xx,-49)]
   ring(f,n,rs if d==40 else [rs[0],rs[3],rs[-1]],8 if d==40 else 4,lambda i,j:rgb(BLACK if i==0 and d==40 else MILK))
 # Layered cap replaces many isolated curl spheres while preserving scalp, temple line and back fullness.
 n='White curls';k=16 if d==40 else 7
 rows=[]
 for t in ([0,.19,.39,.59,.78,.96,1.14,1.31] if d==40 else [0,.45,.90,1.31]):
  row=[]
  for j in range(k):
   a=tau*j/k;c=t*(1.04 if cos(a)>.39 else 1.24);r=1.0+.035*sin(5*a+3*t)
   row.append(p(51*sin(a)*sin(c)*r,7-61*cos(a)*sin(c)*r,845+58*cos(c)))
  rows.append(row)
 # top ring has tiny angular offsets rather than duplicate vertices.
 for j in range(k):rows[0][j].x+=.8*U*sin(tau*j/k);rows[0][j].y+=.8*U*cos(tau*j/k)
 f.grid(n,n,rows,lambda i,j:rgb(MILK if (i+j)%3 else CREAM),True,True)
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts

 shells(f,d)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep original sections unless a closed shell was reconstructed; omit small decorative fragments only.
    components(o,limit=.008 if d==120 and n not in ('Brows and mouth','Guide light','Y harness') else .002)
    reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o)
    if n=='Guide light':
      # Preserve the guide's cyan identity in the shared one-surface vertex-colour atlas;
      # no separate emissive material draw call is added.
      for c in o.data.color_attributes.get('Color').data:c.color=(*rgb('13fafa'),1)
    o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'S101 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'S101.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
