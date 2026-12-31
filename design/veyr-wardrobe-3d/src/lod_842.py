"""842 Lyrhaven Lock Keeper — asymmetrical mantle, independently split skirt and gussets."""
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
NEAR=ROOT/'rigged/842.glb';EXPECTED='7d321b7674aa0a6ceddd362211e9c85c58a1a26ba35991c468e35a55ab89ad74'
U=2206/900
def p(x,y,z):return Vector((x*U,y*U,z*U))
def rgb(code):
 return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Belt knot':120,'Eyes and brows':190,'Crossover jacket':270,'Overlap and welt':130,'Pale rear brush':72,'Right shoulder mantle':380,'Mantle toggles':130,'Long sash fall':145,'Muzzle and lips':200,'Nape and cheek ruff':360,'Nose':67,'Seat':68,'Short sash fall':145,'Wound belt':205}
for side in ('Left','Right'):
 for sec,mid in [('jacket skirts',245),('open gusset',150),('boot fastenings',40),('rolled sleeve',180),('forearm',80),('paw',156),('round ear',62),('trousers',122),('welted boot',170)]: MID[side+' '+sec]=mid
FAR={k:0 for k in MID};FAR.update({'Eyes and brows':12,'Nose':12,'Muzzle and lips':32,'Nape and cheek ruff':72,'Pale rear brush':14,'Seat':12,'Belt knot':14,'Mantle toggles':12})
for s in ('Left','Right'):FAR[s+' round ear']=16
NAVY='34394e';DEEP='22293e';BRAID='d9a14f';FUR='f0ddc0';OCHRE='ba7221';IVORY='ffdeb0'
def coat(f):
 n='Crossover jacket';rows=[(493,113,94),(562,111,102),(608,120,110),(664,135,118),(710,140,110),(764,111,88),(779,87,72)]
 f.grid(n,n,[[p(w*sin(j*tau/7),-h*cos(j*tau/7),z) for j in range(7)]for z,w,h in rows],rgb(NAVY),True,False)
 n='Overlap and welt';coords=[(-42,-103,557),(-17,-115,590),(12,-121,628),(46,-109,669),(72,-91,716),(87,-73,746),(81,-43,771)]
 ribbon(f,n,n,[p(*pt)for pt in coords],8*U,rgb(DEEP));ribbon(f,n,n,[p(x-9,y-4,z) for x,y,z in coords],1.2*U,rgb(BRAID))
def skirts(f):
 for s,Side in ((1,'Left'),(-1,'Right')):
  n=Side+' jacket skirts';rows=[]
  for z,w,d,a,b in [(304,178,129,0,.16),(350,166,121,0,.16),(441,141,111,0,.09),(500,115,98,0,.01),(527,110,93,0,.01)]:
   rows.append([p(s*(w+2)*sin(a+(pi-b-a)*t),-(d+3)*cos(a+(pi-b-a)*t),z)for t in (0,.20,.4,.6,.8,1)])
  f.grid(n,n,rows,lambda i,j:rgb(NAVY if i!=0 else '454963'))
  n=Side+' open gusset';rows=[]
  for z,w,d,a in [(304,178,129,.44),(350,166,121,.274),(441,141,111,.108),(475,128,104,.025)]:
   rows.append([p(s*(w+9)*sin(pi/2+a*t),-(d+7)*cos(pi/2+a*t),z-6) for t in (-1,0,1)])
  f.grid(n,n,rows,rgb('d7b78a'))
  for z,w in [(323,172),(362,161)]:
   f.grid(n+' toggle',n,[[p(s*(w+11),y,z+dz) for y in(-19,19)]for dz in(-4,4)],rgb(BRAID))
def belt(f):
 n='Wound belt';rings=[(508,119,111),(529,126,116),(549,126,116),(579,119,112)]
 rows=[[(w*sin(j*tau/8),-d*cos(j*tau/8),z+(-1)**i*5*sin(j*tau/8)) for j in range(8)]for i,(z,w,d)in enumerate(rings)];colors=['a6783c','dcaa61','b77b35','e6bd77']
 f.grid(n,n,[[p(*pt)for pt in row]for row in rows],lambda i,j:rgb(colors[(i+j//2)%4]),True,False,explicit=[{'hips':1}for row in rows for pt in row])
 for i,(n,length,delta) in enumerate((('Short sash fall',118,-24),('Long sash fall',166,23))):
  def pt(u,t):
   x=56+t*delta+u*(11+12*t)
   return x,-112-13-16*sin(t*pi/1.5)-i*6+.51*(x*x/245-9),543-t*length-6*u
  rows=[[pt(u,t)for u in(-1,0,1)]for t in(0,.53,1+58/length)]
  f.grid(n,n,[[p(*pt)for pt in row]for row in rows],lambda i,j:rgb('b6803e' if i==2 else colors[(i+j)%4]),explicit=[chain(['hips','sash','fringe'],(543-pt[2])/90)for row in rows for pt in row])
def mantle(f):
 n='Right shoulder mantle'
 lower=[(-50,-118,609),(-94,-98,614),(-143,-75,617),(-181,-65,606),(-211,-45,591),(-227,-21,582),(-231,14,587),(-214,45,607),(-188,70,615),(-149,84,630),(-109,106,628),(-65,125,636),(-17,128,647),(24,123,660),(59,116,663),(78,98,666)]
 upper=[(-46,-108,756),(-61,-87,770),(-72,-71,772),(-84,-58,781),(-93,-45,788),(-95,-21,790),(-97,10,793),(-88,38,790),(-83,57,788),(-73,69,786),(-65,81,784),(-35,94,784),(-14,98,783),(22,95,783),(51,83,783),(74,62,783)]
 def point(i,t):
  x,y,z=[a*(1-t)+v*t for a,v in zip(lower[i],upper[i])];u=sin(t*pi);q=u*(11+5*sin(2.4*i))
  return p(x-(q+18*u)*max(0,1-abs(i-5)/5)-18*max(0,1-abs(i-5.5)/4)*(1-t**4),y+(q+17*u+7*(1-t))*max(0,1-abs(i-5)/7)*max(-1,min(1,(i-5.5)*.49))+10*ease((i-8)/5)*ease((1-t)/.15),z+u*(8+20*max(0,1-abs(i-5)/5)))
 ids=(0,2,4,6,8,10,12,15)
 f.grid(n,n,[[point(i,t) for i in ids] for t in(0,.035,.13,.55,1)],lambda i,j:rgb(IVORY if i==0 else OCHRE))
 for i in ids[1:-1]:
  v=point(i,.16);a=point(i,.27);b=point(i+1,.25);f.make(n+' leaf',n,[v+Vector((v.x*.025,v.y*.025,0)),a+Vector((a.x*.025,a.y*.025,0)),b+Vector((b.x*.025,b.y*.025,0))],[(0,1,2)],rgb(IVORY))
def appendages(f):
 for s,Side,suf in ((1,'Left','.L'),(-1,'Right','.R')):
  n=Side+' welted boot'
  rings=[(0,45,91,-35),(20,46,92,-35),(58,44,85,-30),(91,41,48,1),(171,50,56,1)]
  pts=[[(s*(96+w*sin(j*tau/5)+17*max(0,cos(j*tau/5))),yc-h*cos(j*tau/5),z)for j in range(5)]for z,w,h,yc in rings]
  def fw(pt):
   x,y,z=pt
   return mix('foot'+suf,'toe'+suf,ease((-y-64)/34))if z<54 else mix('foot'+suf,'shin'+suf,ease((z-54)/49))
  f.grid(n,n,[[p(*pt)for pt in row]for row in pts],lambda i,j:rgb('302726'if i==0 else '564329'if i==1 else '373137'),True,True,explicit=[fw(pt)for row in pts for pt in row])
  n=Side+' trousers'
  rings=[(157,44,46,96,1),(190,66,69,99,-5),(237,70,72,93,-3),(310,74,78,79,-4),(459,64,78,65,1)]
  pts=[]
  for z,w,h,x,y in rings:
   q=ease((z-226)/112)
   pts.append([(s*(x+w*sin(j*tau/5))*(1-.29*q),(y-h*cos(j*tau/5))*(1-.28*q),z)for j in range(5)])
  f.grid(n,n,[[p(*pt)for pt in row]for row in pts],rgb('caa470'),True,False)
  n=Side+' rolled sleeve'
  rings=[(492,44,47,190,-19),(525,45,46,186,-12),(581,49,53,177,0),(674,54,60,145,3),(755,28,30,96,0)]
  pts=[]
  for z,w,h,x,y in rings:
   pts.append([(s*x+w*sin(j*tau/5),y-h*cos(j*tau/5),z+9*s*sin(j*tau/5))for j in range(5)])
  f.grid(n,n,[[p(*pt)for pt in row]for row in pts],lambda i,j:rgb(BRAID if i==0 else NAVY),True,False)
  n=Side+' forearm';rows=[[p(s*(x+w*sin(j*tau/5)),y-h*cos(j*tau/5),z) for j in range(5)]for z,w,h,x,y in [(455,31,34,194,-31),(491,37,36,193,-23)]]
  f.grid(n,n,rows,rgb(FUR),True,False)
  n=Side+' paw'
  rings=[(363,16,19,194,-36),(380,28,30,194,-36),(419,34,32,194,-31),(465,33,32,194,-31)]
  pts=[[(s*(x+w*sin(j*tau/5)),y-h*cos(j*tau/5),z) for j in range(5)]for z,w,h,x,y in rings]
  f.grid(n,n,[[p(*pt)for pt in row]for row in pts],rgb(FUR),True,True,explicit=[mix('forearm'+suf,'hand'+suf,ease((476-pt[2])/31))for row in pts for pt in row])
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts

 if d==120:coat(f);skirts(f);belt(f);appendages(f);mantle(f)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep original sections unless a closed shell was reconstructed; omit small decorative fragments only.
    components(o,largest_only=(d==120 and n in ('Nape and cheek ruff','Muzzle and lips','Nose','Left round ear','Right round ear')),limit=.002)
    reduce(o,cap);normalize(o)
    if d==40 and n.endswith('welted boot'):
     inv=o.matrix_world.inverted()
     for v in o.data.vertices:
      pt=o.matrix_world@v.co;pt.z+=.001047*(1-ease((pt.z-.068)/.138));v.co=inv@pt
    o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'842 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'842.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
