"""921 The Guardian at the Spring — branching crown, side knot and pointed embroidered jacket."""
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
NEAR=ROOT/'rigged/921.glb';EXPECTED='f7e6b6f192c9fa55211feeefa6a4af2e0973f4136c0f381e70e363d1fdda0a9e'
U=1876/911
def p(x,y,z):return Vector((x*U,y*U,(919-z)*U))
def rgb(code):
 return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
from m921 import profile
MID={'Centre back facing':30,'Clavicles and abdomen':170,'Eyes and cheek markings':125,'Gathered side knot and tails':160,'Green shoots and buds':90,'Jaw and neck':280,'Lips and expression lines':48,'Overlapping rust wrap':275,'Rear plait and woven tendril':160,'Round flower buckle':70,'Saddle breeches':88,'Swept dreadlocks':240,'Tooled leather belt':120}
for side in ('Left','Right'):
 for n,cap in [('back embroidery',90),('climbing sleeve embroidery',100),('flared three quarter sleeve',180),('front embroidery',90),('hand and forearm',120),('living antler',150),('seasonal leaves',65),('shoulder plait',135),('split jacket',245),('suede thigh and saddle patch',190),('tall riding boot',260)]:MID[side+' '+n]=cap
for n in MID:MID[n]=max(12,round(MID[n]*.91))
FAR={k:0 for k in MID};FAR.update({'Eyes and cheek markings':0,'Gathered side knot and tails':22,'Green shoots and buds':12,'Jaw and neck':85,'Lips and expression lines':6,'Round flower buckle':0,'Saddle breeches':18,'Tooled leather belt':0,'Centre back facing':8})
for s in ('Left','Right'):FAR[s+' living antler']=62;FAR[s+' seasonal leaves']=14
SKIN='8f4e36';HAIR='201613';RED='b14c29';REED='424328';GILT='e8c591';IVORY='ffe0ab';LEATHER='826040';BOOT='543026';SHADOW='262821'
body=profile([(154,21,24,0,1),(172,59,39,0,1),(190,82,46,0,0),(223,72,56,0,-4),(253,66,64,0,-8),(278,56,47,0,-4),(314,51,43,0,-2),(351,63,52,0,-1),(378,64,51,0,0)])
jacket=profile([(145,36,33,0,1),(163,37,35,0,1),(181,85,51,0,1),(190,93,57,0,1),(225,83,68,0,-4),(254,78,78,0,-8),(281,69,59,0,-3),(313,62,54,0,-1),(345,76,73,0,0),(376,89,80,0,2),(386,88,84,0,3)])
def coat(f):
 def opening(z):return .685+.125*math.exp(-((z-298)/61)**2)-.168*math.exp(-((z-198)/42)**2)
 def vent(z):return max(.058+.033*math.exp(-((z-153)/25)**2),.052+(z-319)*.00184)
 for s,Side in ((1,'Left'),(-1,'Right')):
  n=Side+' split jacket'
  def pt(u,t,d=0):
   top=149+5*cos(pi*u);hem=326+55*(u**1.58)+5*sin(u*pi*1.6);z=top+t*(hem-top);a=opening(z)*(1-u)+u*(pi-vent(z));w,h,x,y,_=jacket(z)
   return p(s*(w+d+11)*sin(a),y-(h+d+9)*cos(a),z)
  us=(0,.26,.56,1);ts=(0,.36,.78,1)
  f.grid(n,n,[[pt(u,t)for u in us]for t in ts],lambda i,j:rgb(REED))
  for u in (0,1):ribbon(f,n+' piping',n,[pt(u,t,3)for t in ts],1.7*U,rgb(GILT))
  for v,sub in ((False,'front embroidery'),(True,'back embroidery')):
   name=Side+' '+sub;u=.76 if v else .21
   col='d53a23'if (s>0 or not v) else IVORY
   ribbon(f,name,name,[pt(u+.035*sin(11*t),t,5)for t in(.27,.49,.69,.89)],2.3*U,rgb(col))
   for t in(.42,.66,.82):
    f.make(name+' leaf',name,[pt(u,t,6),pt(u+.08,t-.08,6),pt(u+.03,t-.12,6)],[(0,1,2)],rgb(col))
def wrap(f):
 n='Clavicles and abdomen';rows=[]
 for z in(154,224,278,351):
  w,h,x,y,_=body(z);rows.append([p(w*.87*sin(j*tau/6),y-h*.87*cos(j*tau/6),z)for j in range(6)])
 f.grid(n,n,rows,rgb(SKIN),True,False)
 n='Tooled leather belt';f.grid(n,n,[[p(w*sin(j*tau/6),-h*cos(j*tau/6),z)for j in range(6)]for z,w,h in [(344,65,57),(367,72,61)]],rgb('543026'),True,False)
 n='Round flower buckle';c=p(0,-71,357);v=[c]+[p(21*sin(j*tau/6),-69,357+16*cos(j*tau/6)) for j in range(6)];f.make(n,n,v,[(0,j+1,(j+1)%6+1)for j in range(6)],rgb('ce9141'))
 n='Eyes and cheek markings'
 for q in(-1,1):f.make(n,n,[p(q*9,-45,83),p(q*25,-39,82),p(q*24,-40,87),p(q*11,-46,87)],[(0,1,2,3)],rgb('341b13'))
 n='Overlapping rust wrap'
 for s in(-1,1):
  def pt(u,t):
   z=195+t*84;start=.48-.93*t;a=s*(start+u*(1.015-start));w,h,x,y,_=body(z);return p((w-5)*sin(a),y-(h-2)*cos(a),z)
  f.grid(n,n,[[pt(u,t)for u in(0,.5,1)]for t in(0,.48,1)],lambda i,j:rgb('782916' if j==0 else RED))
 f.grid(n+' belt',n,[[p((body(z)[0]-6)*sin(j*tau/7),body(z)[3]-(body(z)[1]-3)*cos(j*tau/7),z)for j in range(7)]for z in(268,291)],rgb(RED),True,False)
def limbs(f):
 for s,Side in ((1,'Left'),(-1,'Right')):
  n=Side+' flared three quarter sleeve';rows=[(182,6,10,82,2),(221,22,29,86,1),(306,22,25,103,5),(389,26,27,117,-12),(398,26,27,117,-13)]
  rr=[[p(s*x+(w*1.12)*sin(j*tau/5),y-(h*1.12)*cos(j*tau/5),z)for j in range(5)]for z,w,h,x,y in rows]
  f.grid(n,n,rr,lambda i,j:rgb(GILT if i==3 else REED),True,False)
  name=Side+' climbing sleeve embroidery';ribbon(f,name,name,[p(s*x,-h+y-2,z)for z,w,h,x,y in rows[1:]],3.5*U,rgb('ca3a23'))
  n=Side+' hand and forearm';rows=[(361,18,17,115,-7),(421,14,15,122,-19),(477,14,12,130,-27),(536,7,9,131,-31)]
  f.grid(n,n,[[p(s*x+(w*1.12)*sin(j*tau/5),y-(h*1.12)*cos(j*tau/5),z)for j in range(5)]for z,w,h,x,y in rows],rgb(SKIN),True,False)
  n=Side+' suede thigh and saddle patch';rows=[(359,19,39,35,2),(449,47,64,46,4),(588,28,37,54,-10),(684,23,24,63,5)]
  f.grid(n,n,[[p(s*x+(w*1.15)*sin(j*tau/6),y-(h*1.06)*cos(j*tau/6),z)for j in range(6)]for z,w,h,x,y in rows],lambda i,j:rgb('67432f' if j==4 else LEATHER),True,False)
  n=Side+' tall riding boot';rows=[(664,29,30,64,6),(716,32,36,66,7),(804,20,22,69,2),(895,20,24,72,-3)]
  f.grid(n,n,[[p(s*x+(w*1.12)*sin(j*tau/5),y-(h*1.12)*cos(j*tau/5),z)for j in range(5)]for z,w,h,x,y in rows],rgb(BOOT),True,False)
  # Separate broad articulated foot fitted to the actual sole and toe.
  rows=[(-123,4,901,919),(-82,34,879,919),(-23,27,848,902),(29,17,874,898)]
  def foot(x,y,z):return p(s*(72+.789*x-y*.105),y*.912+x*.103,z)
  f.grid(n+' foot',n,[[foot(w*sin(j*tau/4),y,z+(high-z)*max(0,cos(j*tau/4)))for j in range(4)]for y,w,high,z in rows],rgb(BOOT),True,True)
def hair(f):
 n='Swept dreadlocks';rows=[(36,21,32,1),(69,53,48,11),(115,40,36,23)]
 f.grid(n,n,[[p(w*sin(j*tau/6),y-h*cos(j*tau/6),z-9*cos(j*tau/6))for j in range(6)]for z,w,h,y in rows],rgb(HAIR),True,True)
 for s,n in ((0,'Rear plait and woven tendril'),(1,'Left shoulder plait'),(-1,'Right shoulder plait')):
  rows=[(0,44,73,11),(0,72,138,20),(0,89,189,18),(0,83,352,1)] if s==0 else [(32*s,28,81,8),(43*s,43,116,11),(48*s,55,152,11),(39*s,71,291,1)]
  rr=[]
  for x,y,z,r in rows:
   y+=(26 if not s else 13)*ease((824-(919-z))/87)
   rr.append([p(x+r*1.16*sin(j*tau/4),y+r*1.07*cos(j*tau/4),z)for j in range(4)])
  f.grid(n,n,rr,lambda i,j:rgb('71492e'if (i+j)%3==0 else HAIR),True,True)
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts

 if d==120:coat(f);wrap(f);limbs(f);hair(f)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep original sections unless a closed shell was reconstructed; omit small decorative fragments only.
    components(o,largest_only=(d==120 and n in ('Swept dreadlocks',)),limit=.002)
    reduce(o,cap);normalize(o)
    if d==40 and n in ('Overlapping rust wrap','Left split jacket','Right split jacket','Clavicles and abdomen'):
     inv=o.matrix_world.inverted()
     for v in o.data.vertices:
      pt=o.matrix_world@v.co;z=919-pt.z/U*1000
      if n=='Overlapping rust wrap':pt.x*=.90;pt.y*=.90
      elif n=='Clavicles and abdomen':
       q=ease((z-177)/24)*ease((302-z)/24);pt.x*=1-.10*q;pt.y*=1-.10*q
      else:
       q=ease((z-174)/18)*ease((320-z)/25)*ease(-pt.y/.055);pt.x*=1+.09*q;pt.y*=1+.09*q
      v.co=inv@pt
    if d==40 and n.endswith('tall riding boot'):
     inv=o.matrix_world.inverted()
     for v in o.data.vertices:
      pt=o.matrix_world@v.co;pt.z+=.0002*(1-ease((pt.z-.068)/.138));v.co=inv@pt
    o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'921 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'921.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
