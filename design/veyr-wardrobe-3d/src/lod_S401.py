"""S401 Pearl Merchant — continuous pearl-edged silk shoulder mantle,
slit gown and separately weighted seven-link pearl strand."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,normalize
from copy_lod_clips import copy_clips,read,write
from finish_fox import ease,chain,mix
from math import sin,cos,tau,pi,sqrt,hypot
NEAR=ROOT/'rigged/S401.glb';EXPECTED='e8caafdcd2c58caa686c06cfaa01f6bf20a7a31ae7f1aa4d3bdf49b93a2d8efb'
U=1818/899
def p(x,y,z):return Vector((x*U,y*U,z*U))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Bodice':270,'Brows and mouth':125,'Bun pins':22,'Cheek paint':36,'Cheeks and nose bridge':250,'Combed hair':180,'Facing':85,'Gathered belt':110,'Gold chain':80,'Hair cushion':120,'Jewel mantle':0,'Long pearls':0,'Mantle pearls':0,'Mantle vines':44,'Moon clasp':120,'Nape':75,'Nape knot':145,'Necklace':90,'Parted waves':150,'Shoulder fall':0,'Skirt sprigs':0,'Slit piping':0,'Slit skirt':0,'String':0,'Waist yoke':100}
FAR={'Bodice':86,'Brows and mouth':12,'Bun pins':0,'Cheek paint':0,'Cheeks and nose bridge':48,'Combed hair':25,'Facing':8,'Gathered belt':24,'Gold chain':8,'Hair cushion':0,'Jewel mantle':0,'Long pearls':0,'Mantle pearls':0,'Mantle vines':0,'Moon clasp':14,'Nape':18,'Nape knot':25,'Necklace':12,'Parted waves':25,'Shoulder fall':0,'Skirt sprigs':0,'Slit piping':0,'Slit skirt':0,'String':0,'Waist yoke':18}
for side in ('Left','Right'):
 for sec,mid,far in [('hand',100,16),('laces',35,0),('leg',145,36),('long ear',88,18),('shoe',0,0),('sleeve',135,34)]:
  MID[side+' '+sec]=mid;FAR[side+' '+sec]=far
def loom(f,n,rows,k,c,fn):
 f.grid(n,n,[[fn(*r,tau*j/k)for j in range(k)]for r in rows],rgb(c) if isinstance(c,str) else c,True,True)
def rect(f,n,src,pts,col):
 f.make(n,src,[p(*v)for v in pts],[(0,1,2,3)],rgb(col))
def pearl(f,n,src,pos,r):
 # Explicit octahedron for each bead; 35 distinct pearls in the mid strand.
 pts=[pos+Vector(q)*r*U for q in [(1,0,0),(0,1,0),(-1,0,0),(0,-1,0),(0,0,1),(0,0,-1)]]
 faces=[(i,(i+1)%4,4)for i in range(4)]+[((i+1)%4,i,5)for i in range(4)]
 f.make(n,src,pts,faces,rgb('fff0d6'),True)
def fold(t,u):
 a=(u-.5)*pi;z=721-26*t-(185+247*t)*cos(a)**1.17;x=72-(158+32*t)*cos(a)**1.77+48*t*sin(a)**6
 d=53+56*(cos(a)**.74)+17*t;y=d*sin(a)+7*sin(23*t+u*5)*sin(a)
 q=max(0,min(1,(627-z)/104));w=106+19*max(0,min(1,(534-z)/131));h=105+31*max(0,min(1,(534-z)/112))
 r=hypot(x/w,y/h);scale=1+q*max(0,1/r-1)
 x*=scale*(1+.22*ease((541-z)/117));y*=scale*(1+.61*ease((532-z)/127))
 return p(x,y,z)
def fall(t,u):
 near=.87+.23*t;far=.32-.37*sqrt(t);a=near+(tau+far-near)*u
 q=min(1.,t/.34);r=(2+4*q)*sin(14*a-3*t)+(2+3*t)*cos(9*a+3*t)
 w=87+18*sin(pi*min(t,.5))+r+32*t**3;d=76+22*sin(min(t,.54)*pi)+r+33*t**2
 z=540-t*(492+6*sin(8*a));q=ease((490-z)/138)
 return p(w*sin(a)*(1+.18*q),(-d*cos(a)+6*t)*(1+.32*q),z+18*ease((151-z)/94))
def strand(t):
 x=84+42*t+13*sin(3*t);y=-95-24*sin(pi*t)+8*t;z=529-464*t
 return p(x+41*ease((530-z)/138),y-94*ease((521-z)/156),z)
def rebuild(f,d):
 n=22 if d==40 else 10;ts=[0,.17,.34,.5,.67,.84,1] if d==40 else [0,.34,.67,1]
 f.grid('Continuous pearl mantle','Jewel mantle',[[fold(t,j/n)for j in range(n+1)]for t in ts],lambda i,j:rgb('b8b7a5' if j%4==0 else '94a5a0'))
 # Preserve the jewelled silhouette: discrete rim pearls at 40 m, thin beaded
 # ribbon panels at 120 m where the pearls project below one pixel.
 for t in (0,1):
  if d==40:
   count=34 if t else 20
   for i in range(count+1):
    a=fold(t,i/count)+Vector((0,0,(-2 if t else 2)*U))
    pearl(f,'Mantle pearl','Mantle pearls',a,6.1 if t else 5.2)
  else:
   rs=[[fold(t,i/14)+Vector((0,0,r*U))for r in (-5.8,5.8)]for i in range(15)]
   f.grid('Pearl mantle rim','Mantle pearls',rs,lambda i,j:rgb('fff0d6' if i%2 else 'dec7ac'))
 def cover(t,u):
  a=(u-.5)*pi;return p(76+27*t+(39+15*t)*cos(a),(52+8*t)*sin(a),716+11*cos(a)-t*(14+133*cos(a)**.8))
 n=12 if d==40 else 4
 f.grid('Shoulder fall','Shoulder fall',[[cover(t,j/n)for j in range(n+1)]for t in ([0,.33,.67,1] if d==40 else [0,.5,1])],rgb('94a5a0'))
 if d==40:
  for i in range(13):pearl(f,'Shoulder rim pearl','Shoulder fall',cover(1,i/12),5.7)
 else:ribbon(f,'Shoulder pearl rim','Shoulder fall',[cover(1,i/4)for i in range(5)],5.7*U,rgb('fff0d6'))
 # Skirt slit rails are kept as deliberate open edge; near original drape uses
 # fitted widening and raised hem from the finishing script, not a joined cone.
 n=24 if d==40 else 12;ts=[0,.13,.25,.38,.5,.63,.75,.88,1] if d==40 else [0,.25,.5,.75,1]
 f.grid('Slit skirt','Slit skirt',[[fall(t,j/n)for j in range(n+1)]for t in ts],lambda i,j:rgb('285259' if j%4==0 else '123c40'))
 for u in (0,1):ribbon(f,'Gold slit piping','Slit piping',[fall(t,u)for t in ts],2.2*U,rgb('ddad58'))
 # Scattered gold leaf motifs on the fitted silk surface, kept broad at distance.
 for u in (.14,.47,.69,.89) if d==40 else (.14,.69):
  vv=(.8,.67,.54) if d==40 else (.82,.61)
  ribbon(f,'Skirt vine','Skirt sprigs',[fall(t,u)+Vector((0,-3*U if u<.25 else 3*U,0))for t in vv],1.7*U,rgb('ddad58'))
  if d==40:
   for t in (.81,.73,.65,.57):
    for k in (-1,1):
     ribbon(f,'Skirt gilt leaf','Skirt sprigs',[fall(t,u)+Vector((0,-4*U if u<.25 else 4*U,0)),fall(t-.05,u+.025*k)+Vector((0,-4*U if u<.25 else 4*U,0))],2.8*U,rgb('ddad58'))
 # Long seven-link necklace retains independent animated settlement.
 count=34 if d==40 else 16
 for j in range(count+1):
  pearl(f,'Loose strand pearl','Long pearls',strand(j/count),5.9 if j%5 else 7.1)
 ribbon(f,'Continuous pearl cord','String',[strand(j/(22 if d==40 else 12))for j in range(23 if d==40 else 13)],1.8*U,rgb('ddad58'))
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' shoe';x=s*43
  rs=[(0,29,64,x,-26),(5,30,67,x,-27),(9,30,67,x,-27),(12,30,66,x,-27),(23,29,62,x,-27),(35,25,42,x,-12),(46,18,31,x,-2),(54,17,23,x,0)] if d==40 else [(0,29,64,x,-26),(12,30,66,x,-27),(35,25,42,x,-12),(54,17,23,x,0)]
  def foot(z,w,h,x,y,a):
   cs=lambda u:math.copysign(abs(u)**.62,u)
   xx=x+w*cs(sin(a));yy=y-h*cs(cos(a))
   if yy<-65:xx=x+(xx-x)*(1-.66*min(1,-(yy+65)/43))
   return p(xx,yy,z)
  loom(f,n,rs,8 if d==40 else 4,lambda i,j:rgb('a57745' if i<=1 else 'edd9b7'),foot)

def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts

 rebuild(f,d)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep original sections unless a closed shell was reconstructed; omit small decorative fragments only.
    components(o,limit=.003 if d==120 else .001)
    reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);
 if d==120 and total>900:
  # Retain exact section provenance; collapse only the smooth reconstructed sleeves and trunk.
  for o in parts:
   if o['source_section'] in ('Bodice','Left sleeve','Right sleeve','Left leg','Right leg','Cheeks and nose bridge','Parted waves'):
    reduce(o,max(16,int(len(o.data.loop_triangles)*.72)));normalize(o);bounded_uv(o);o.data.calc_loop_triangles()
  total=sum(len(o.data.loop_triangles) for o in parts)
 print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'S401 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'S401.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
