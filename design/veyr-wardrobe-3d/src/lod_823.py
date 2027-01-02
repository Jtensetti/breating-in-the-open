"""823 The First Riding Lesson — fitted riding skirt vents, embroidered red horses, side sash and cloth cap."""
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
NEAR=ROOT/'rigged/823.glb';EXPECTED='ff093b3dcc52419c61073211da898122944eca615c1c19e0a4d49a19983ae8be'
U=1308/917
def p(x,y,z):return Vector((x*U,y*U,z*U))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Cheeks and crown':420,'Gaze and brows':275,'Muzzle and smile':360,'Nose':84,'Cloth girdle':0,'Cloth riding cap':0,'Short peak':0,'Coat body':276,'Dark coat underlap':48,'Folded lapels':120,'Linen collar':90,'Short tawny tail':80,'Riding pocket':130,'Long tie':0,'Short tie':0,'Side knot':90}
FAR={k:0 for k in MID};FAR.update({'Gaze and brows':24,'Nose':16,'Linen collar':8})
for z in (495,563,635): MID['Oak toggle '+str(z)]=110;FAR['Oak toggle '+str(z)]=0
for side in ('Left','Right'):
 for sec,mid,far in [('boot',180,0),('cuff strap',36,0),('cup ear',100,0),('paw',100,0),('red horse',0,0),('riding skirt',0,0),('sleeve',182,0),('trousers',150,0)]:
  MID[side+' '+sec]=mid;FAR[side+' '+sec]=far
G='273820';T='3c4d2a';RED='8e3322';RUST='622416';FUR='8c5024';BROWN='774329';FLAX='d0a151'
def loft(f,n,source,rows,k,col):
 f.grid(n,source,[[p(x+w*sin(tau*j/k),y-h*cos(tau*j/k),z)for j in range(k)]for z,w,h,x,y in rows],col,True,True)
def hat(f,d):
 sections=[(835,68,79,6),(842,72,81,7),(850,74,85,10),(866,73,82,11),(884,65,68,16),(899,49,51,19),(908,31,34,21),(913,12,16,21)]
 if d==120:sections=[sections[i]for i in (0,2,4,7)]
 n=16 if d==40 else 7
 def crown(z,w,h,y,a):
  yy=y-h*cos(a);xx=w*sin(a)
  # Recess the sidewall around each independently animated cup ear, leaving
  # the front/back cloth crown and cap visor profile unaffected.
  inset=36*ease((62-abs(yy))/31)*ease((902-z)/31)
  xx=math.copysign(max(0,abs(xx)-inset*abs(sin(a))**2),xx)
  return p(xx,yy,z-.19*yy)
 f.grid('Cloth riding cap','Cloth riding cap',[[crown(z,w,h,y,a)for a in [tau*j/n for j in range(n)]]for z,w,h,y in sections],lambda i,j:rgb(RUST if i==0 else RED),True,True)
 k=12 if d==40 else 6
 js=[0,.25,.5,.75,1] if d==40 else [0,1]
 f.grid('Short visor','Short peak',[[p((80+15*t)*sin(a),-(80+36*t)*cos(a),864+7*cos(a)-16*t-22*sin(a)**2)for a in [-1.09+2.18*j/k for j in range(k+1)]]for t in js],rgb(RED))
def skirt(f,d):
 levels=[(232,188,153,.10,.28),(239,187,152,.09,.27),(270,180,146,.06,.24),(335,164,136,.025,.205),(397,149,123,.01,.185),(456,132,111,.01,.03),(493,118,101,.01,.01)]
 # The tail exits the existing back slit; increase cut at the middle without losing hem flare.
 if d==120:levels=[levels[i]for i in (0,2,3,4,6)]
 angles=[0,.025,.11,.25,.4,.55,.70,.85,.975,1] if d==40 else [0,.23,.5,.75,.9,1]
 surface={}
 for s,side in ((1,'Left'),(-1,'Right')):
  part=side+' riding skirt'
  def point(t,r):
   z,w,h,a,b=r;b+=.145*ease((416-z)/65)*ease((z-259)/60)
   q=a+(pi-b-a)*t;x=s*w*sin(q)*(1+.105*ease((470-z)/117))
   return p(x,-h*cos(q),z+18*abs(sin(q)))
  rows=[[point(t,r)for t in angles]for r in levels];surface[s]=rows
  # Hem and opening piping is integrated, preserving the separated front and rear skirts.
  f.grid(part,part,rows,lambda i,j:rgb(T if (d==40 and (i==0 or j in (0,len(angles)-2))) else G))
  def embroidery(x,z):
   # Interpolate the actual reduced skirt triangle at its rear XY contour,
   # rather than letting an analytic oval disappear into the planar LOD.
   qx,qz=s*x*U,z*U
   for i in range(len(rows)-1):
    for j in range((len(angles)-1)//2,len(angles)-1):
     for a,b,c in [(rows[i][j],rows[i][j+1],rows[i+1][j+1]),(rows[i][j],rows[i+1][j+1],rows[i+1][j])]:
      den=(b.z-c.z)*(a.x-c.x)+(c.x-b.x)*(a.z-c.z)
      if abs(den)<1e-10:continue
      u=((b.z-c.z)*(qx-c.x)+(c.x-b.x)*(qz-c.z))/den
      v=((c.z-a.z)*(qx-c.x)+(a.x-c.x)*(qz-c.z))/den
      if min(u,v,1-u-v)>-.0001:
       y=u*a.y+v*b.y+(1-u-v)*c.y
       return Vector((qx,y+3.0*U,qz))
   # Motif stays inside visible skirt edge.
   opts=[v for row in rows for v in row if v.y>0]
   nearest=min(opts,key=lambda v:(v.x-qx)**2+(v.z-qz)**2)
   return Vector((nearest.x,nearest.y+3*U,nearest.z))
  n=side+' red horse'
  def poly(label,xy,col):
   pts=[embroidery(x,z)for x,z in xy]
   f.make(label,n,pts,[tuple(range(len(pts)))],rgb(col))
  # Draw two facing miniature horses, in the individual reference's running pose.
  poly('Horse body '+side,[(67,331),(78,329),(97,330),(108,325),(101,313),(76,313),(65,319)],'b73e24')
  poly('Horse neck '+side,[(76,324),(63,320),(55,327),(51,339),(42,339),(44,347),(55,353),(65,350),(65,339)],'b73e24')
  for j,xy in enumerate([[(95,318),(106,304),(101,294),(96,296),(99,304),(90,315)],[(89,316),(94,306),(84,298),(79,299),(87,307),(84,316)],[(66,318),(55,306),(58,298),(53,298),(49,306),(60,320)],[(68,319),(55,323),(44,313),(40,315),(52,327),(62,329)],[(105,324),(113,321),(123,311),(119,309),(111,314),(102,318)]]):
   poly('Horse accent '+side+str(j),xy,'ad3620')
  if d==40:
   poly('Horse ear '+side,[(53,347),(53,360),(61,350)],RED)
   for j,(x,z) in enumerate([(48,261),(68,269),(90,270),(112,280)]):
    poly('Sprig leaf '+side+str(j),[(x-5,z-5),(x+1,z+9),(x+7,z+5),(x+5,z-6)],FLAX)
   ribbon(f,'Sprig stem '+side,n,[embroidery(x,z)for x,z in [(38,251),(60,267),(92,268),(117,279),(127,296)]],2*U,rgb(FLAX))
def girdle(f,d):
 n='Cloth girdle';k=16 if d==40 else 8
 rows=[(-27,0),(-24,4),(-16,7),(-8,3),(-4,5),(5,7),(9,4),(17,7),(23,5),(26,1)]
 if d==120:rows=[rows[i]for i in (0,2,6,9)]
 pts=[[p((120+q)*sin(a),-(110+q)*cos(a),503+dz+cos(a+1.2)*4+sin(2*a+.51*i)*6)for a in [tau*j/k for j in range(k)]]for i,(dz,q) in enumerate(rows)]
 explicit=[mix('hips','WaistFold',ease((-v.y/U-36)/65)*ease((119-abs(v.x/U))/85)) for row in pts for v in row]
 f.grid(n,n,pts,lambda i,j:rgb('502b1e' if i in (0,len(rows)-2) else BROWN),True,False,explicit=explicit)
 for j in (0,1):
  n=('Long' if j else 'Short')+' tie';l=156*(1 if j else .68)
  ts=(0,.21,.53,.78,.86,.92,1) if d==40 else (0,.5,1)
  rows=[[p(87+t*(31 if j else -28)+u*(12+11*t),-132-17*sin(pi*t*.6)-7*j+5*u*u,503-l*t+u*5)for u in (-1,0,1)]for t in ts]
  f.grid(n,n,rows,lambda i,k:rgb('502b1e' if i==4 else BROWN))
def far_shells(f):
 def L(n,r,k,c):loft(f,n,n,r,k,rgb(c))
 for z,y in ((495,-125),(563,-132),(635,-132)):
  n='Oak toggle '+str(z)
  f.grid(n,n,[[p(x,y+9*cos(tau*j/3),z+.31*x+10*sin(tau*j/3))for j in range(3)]for x in (-44,35)],rgb('b06d2d'),True,True)
  # Coarse bridge for the closure's actual fastening cord, behind the toggle.
  # At distance it reads as the mounting connection rather than a floating pin.
  body_y={495:-111,563:-99,635:-101}[z]
  f.make('Toggle cord '+str(z),n,[p(-8,y+5,z+3),p(1,y+5,z-5),p(2,body_y,z-5),p(-12,body_y,z+3)],[(0,1,2,3)],rgb('805026'))
 for s,side in ((1,'Left'),(-1,'Right')):
  L(side+' boot',[(0,49,98,s*89,-42),(55,45,90,s*89,-37),(80,40,50,s*89,-2),(175,43,53,s*89,1)],5,'793d25')
  L(side+' trousers',[(163,41,46,s*88,-4),(192,66,69,s*88,-4),(251,57,51,s*79,-3),(461,41,45,s*43,0)],5,'d3ac75')
  L(side+' sleeve',[(415,44,47,s*208,-17),(548,51,61,s*181,-1),(640,54,60,s*145,2),(685,29,44,s*108,0)],5,G)
  L(side+' paw',[(347,11,12,s*208,-30),(371,30,26,s*208,-22),(410,31,27,s*208,-17),(448,29,25,s*208,-17)],4,FUR)
  f.grid(side+' cup ear',side+' cup ear',[[p(s*80+w*cos(tau*j/5),y,850+h*sin(tau*j/5))for j in range(5)]for w,h,y in [(10,10,19),(31,28,-5),(10,9,-8)]],lambda i,j:rgb('6f381b' if i==2 else FUR),True,True)
  f.make(side+' underarm gusset',side+' sleeve',[p(s*130,-48,655),p(s*164,-50,600),p(s*176,-50,555),p(s*124,-73,592)],[(0,1,2,3)],rgb('98753d'))
 L('Coat body',[(451,106,94,0,0),(534,114,105,0,0),(689,141,94,0,0),(718,83,81,0,0)],6,G)
 L('Cheeks and crown',[(647,58,50,0,6),(701,75,73,0,4),(743,96,95,0,2),(796,90,88,0,3),(839,72,72,0,4),(879,11,15,0,3)],6,FUR)
 f.grid('Muzzle','Muzzle and smile',[[p(w*sin(tau*j/5),y,z+h*cos(tau*j/5))for j in range(5)]for y,w,h,z in [(-60,48,50,769),(-103,42,30,777),(-137,28,19,776),(-148,9,8,779)]],rgb('dfac72'),True,True)
 L('Short tawny tail',[(327,6,10,0,134),(344,21,26,0,134),(355,22,32,0,134),(383,4,6,0,134)],4,'af6b38')
 L('Side knot',[(480,13,9,87,-128),(503,24,17,87,-128),(527,12,9,87,-128)],5,BROWN)
 f.grid('Pocket','Riding pocket',[[p(-91+w*u,y+7*abs(u),z)for u in (-1,0,1)]for z,w,y in [(315,32,-145),(380,39,-150),(422,38,-127)]],lambda i,j:rgb(T if i==1 else G))
 f.grid('Collar','Folded lapels',[[p(w*sin(tau*j/6),-h*cos(tau*j/6),z-27*max(0,cos(tau*j/6))**4)for j in range(6)]for z,w,h in [(691,115,109),(727,97,96),(740,89,85)]],rgb(T),True)
 for s,side in ((1,'Left'),(-1,'Right')):
  # Underlap keeps the divided skirt opaque and the child fully covered.
  f.grid(side+' underlap','Dark coat underlap',[[p(x,y*s,z)for x in (-44,0,44)]for y,z in [(123,237),(116,325),(87,485)]],rgb('142817'))
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts

 hat(f,d);skirt(f,d);girdle(f,d)
 if d==120:far_shells(f)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep original sections unless a closed shell was reconstructed; omit small decorative fragments only.
    components(o,limit=.008 if d==120 and n!='Gaze and brows' else .002)
    reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'823 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'823.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
