"""S301 Blue Dyer: asymmetric split red skirt, striped waist wrap, rosette and floral flared bell sleeves."""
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
NEAR=ROOT/'rigged/S301.glb';EXPECTED='501507e3de80976ab08ee93201a878e54b88146ba3ea18c6e3b9c6e80e115838'
U=1803/899
def p(x,y,t):return Vector((x*U,y*U,t*U))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Bodice': 300, 'Braided hair': 190, 'Brows and mouth': 165, 'Cheek paint': 16, 'Cheeks and nose bridge': 285, 'Combed hair': 90, 'Facing': 70, 'Gold braid': 30, 'Hair cushion': 120, 'Nape': 90, 'Necklace': 65, 'Parted waves': 210, 'Plait knot': 48, 'Rosette': 0, 'Sash tails': 0, 'Silk brush': 45, 'Skirt sprigs': 0, 'Slit skirt': 0, 'Striped sash': 0, 'Waist yoke': 100, 'Left bell': 0, 'Left flowers': 0, 'Left hand': 100, 'Left laces': 80, 'Left leg': 220, 'Left long ear': 65, 'Left shoe': 80, 'Left sleeve': 90, 'Right bell': 0, 'Right flowers': 0, 'Right hand': 100, 'Right laces': 80, 'Right leg': 220, 'Right long ear': 65, 'Right shoe': 80, 'Right sleeve': 90}
FAR={'Bodice': 48, 'Braided hair': 0, 'Brows and mouth': 22, 'Cheek paint': 0, 'Cheeks and nose bridge': 44, 'Combed hair': 22, 'Facing': 14, 'Gold braid': 0, 'Hair cushion': 35, 'Nape': 14, 'Necklace': 8, 'Parted waves': 22, 'Plait knot': 12, 'Rosette': 0, 'Sash tails': 0, 'Silk brush': 8, 'Skirt sprigs': 0, 'Slit skirt': 0, 'Striped sash': 0, 'Waist yoke': 16, 'Left bell': 0, 'Left flowers': 0, 'Left hand': 18, 'Left laces': 0, 'Left leg': 45, 'Left long ear': 18, 'Left shoe': 24, 'Left sleeve': 25, 'Right bell': 0, 'Right flowers': 0, 'Right hand': 18, 'Right laces': 0, 'Right leg': 45, 'Right long ear': 18, 'Right shoe': 24, 'Right sleeve': 25}

MID.update({'Bodice':250,'Cheeks and nose bridge':240,'Brows and mouth':145,'Parted waves':165,'Left leg':175,'Right leg':175,'Left laces':55,'Right laces':55})
FAR.update({'Bodice':38,'Combed hair':12,'Parted waves':12,'Left leg':35,'Right leg':35,'Left sleeve':18,'Right sleeve':18,'Waist yoke':12,'Left shoe':18,'Right shoe':18})
CREAM='edd9b7';FLAX='f2cf8a';RED='942e1d';ROSE='bb4932';OCHRE='da8730';GOLD='ddad58';NAVY='242344';RIVER='196767';DARK='241921'
def point(v):return p(*v)
def proj(rows,u,v):
 nr=len(rows);nc=len(rows[0]);i=min(nr-2,max(0,int(v*(nr-1))));j=min(nc-2,max(0,int(u*(nc-1))));a=u*(nc-1)-j;b=v*(nr-1)-i
 q,r,s,t=rows[i][j],rows[i][j+1],rows[i+1][j+1],rows[i+1][j]
 return q+(r-q)*a+(s-r)*b if a>b else q+(s-t)*a+(t-q)*b
def shells(f,d):
 # Exact approved asymmetric slit pattern with finish-elf-summer expansion.
 n='Slit skirt'
 def fall(t,u):
  a=.87+.23*t+(tau+.32-.37*sqrt(t)-.87-.23*t)*u
  q=min(1.,t/.34);r=(2+4*q)*sin(14*a-3*t)+(2+3*t)*cos(9*a+3*t)
  w=87+18*sin(pi*min(t,.5))+r+4*t;h=76+22*sin(min(t,.54)*pi)+r
  z=540-t*(447+6*sin(8*a));q=ease((490-z)/138)
  # The coarser cut's chord approaches the running right thigh: add local ease on the right half.
  extra=.12*ease((490-z)/98)*max(0,-sin(a)) if d==120 else 0
  return p(w*sin(a)*(1+.18*q+extra),(-h*cos(a)+6*t)*(1+.32*q+extra),z)
 k=25 if d==40 else 10
 ts=[0,.12,.25,.38,.50,.63,.733,.80,.85,.89,.93,1] if d==40 else [0,.28,.53,.78,.9,1]
 rows=[[fall(t,j/k) for j in range(k+1)] for t in ts]
 f.grid(n,n,rows,lambda i,j:rgb(FLAX if i in ((8,10) if d==40 else (4,)) or j in (0,k-1) else RED))
 # Surface-fitted gold stem motifs, avoid hanging detached leaves on reshaped hem.
 n='Skirt sprigs'
 for u in (.14,.47,.69,.89) if d==40 else (.14,.69):
  pts=[proj(rows,u+.012*sin(t*9),t) for t in (.63,.69,.75,.81)]
  pts=[q+Vector((q.x,q.y,0)).normalized()*2.2*U for q in pts]
  ribbon(f,n,n,pts,1.3*U,rgb(FLAX))
  for j in (1,2,3) if d==40 else (2,):
   q=pts[j];t=pts[j-1];v=Vector((-q.y,q.x,0)).normalized()*U
   f.make(n,n,[q,q+v*(8 if j%2 else -8)+Vector((0,0,10*U)),t],[(0,1,2)],rgb(GOLD))
 n='Striped sash'
 rings=[(488,107,99),(492,109,101),(502,108,100),(516,103,95),(529,99,87),(540,82,73),(554,71,63),(563,68,61),(578,68,59),(590,67,60),(599,67,61),(608,68,61),(618,69,62),(623,71,62)]
 bands=[RED,RED,CREAM,FLAX,RED,OCHRE,FLAX,RED,GOLD,CREAM,RED,RED,ROSE]
 inds=list(range(14)) if d==40 else [0,3,5,7,9,13]
 k=14 if d==40 else 7
 f.grid(n,n,[[p(w*sin(tau*j/k),-h*cos(tau*j/k),z)for j in range(k)]for i in inds for z,w,h in [rings[i]]],lambda i,j:rgb(bands[inds[i]] if d==40 else [RED,FLAX,RED,GOLD,RED][i]),True,False)
 n='Rosette';k=24 if d==40 else 10
 def pleat(t,a):
  r=6+45*t+4*t*cos(a*9);return p(58+r*sin(a),-108-15*sin(11*a+.5*t)*t-6*sin(pi*t)-(14*t if d==120 else 0),517+r*cos(a)*1.13)
 f.grid(n,n,[[pleat(t,tau*j/k) for j in range(k)]for t in ((0,.45,.75,1) if d==40 else (0,.5,1))],lambda i,j:rgb([RED,ROSE,OCHRE,CREAM,RED][j%5]),True,True)
 n='Sash tails'
 for j,h in enumerate((154,221,262)):
  def strip(t,u):
   z=501-h*t
   return p(54+(u-.5)*(45-j*6)+(8+j*16)*t,-97-13*t-4*sin(5*t+j)-6*cos(9*u)-6*(2-j)-40*ease((492-z)/94),z)
  ts=(0,.2,.4,.6,.8,1) if d==40 else (0,.5,1);k=5 if d==40 else 2
  f.grid(n,n,[[strip(t,u/k)for u in range(k+1)]for t in ts],lambda i,u:rgb([OCHRE,RED,RED,FLAX,CREAM,ROSE][u] if d==40 else [GOLD,RED][u]))
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' bell'
  def fold(t,u):
   a=u*tau;q=max(0,(t-.36)/.64);x=73+28*sin(min(1,t/.21)*pi/2)+37*t+44*q
   r=20+13*sin(min(1,t/.18)*pi/2)+27*q**1.55+5*q*sin(6*a+t*3);z=718-279*t-13*q*q*cos(a*3+1.7);y=-34*t*t
   return p(s*(x+r*sin(a)),y-r*1.15*cos(a),z)
  ts=[0,.14,.21,.26,.31,.36,.48,.60,.72,.84,.9,.95,1] if d==40 else [0,.25,.44,.7,.94,1];k=14 if d==40 else 6
  rows=[[fold(t,j/k)for j in range(k+1)]for t in ts]
  f.grid(n,n,rows,lambda i,j:rgb(FLAX if i in ((3,4,10,11) if d==40 else (1,4)) else NAVY if i<2 else RIVER))
  n=side+' flowers'
  for u in (.06,.26,.50,.75) if d==40 else (.1,.5):
   # Petals lie on actual triangulated bell surface.
   v=.65
   def project(a,t):
    q=proj(rows,a,t);center=fold(t,.0);out=Vector((s*sin(a*tau),-cos(a*tau),0))
    return q+out*2.7*U
   center=project(u,v)
   for j in range(5 if d==40 else 4):
    a=tau*j/(5 if d==40 else 4)
    f.make(n,n,[center,project(u+.05*sin(a+.45),v+.06*cos(a+.45)),project(u+.085*sin(a),v+.10*cos(a)),project(u+.05*sin(a-.45),v+.06*cos(a-.45))],[(0,1,2,3)],rgb(CREAM))
   pts=[project(u-.025,v-.20),project(u-.015,v-.10),center]
   ribbon(f,n,n,pts,1.4*U,rgb(GOLD))
 if d==120:
  n='Braided hair';rows=[]
  for t in (0,.30,.6,.9,1):
   x=0;y=59+29*t+22*ease((820-(827-122*t))/78);z=827-122*t;r=22-13*t
   rows.append([p(x+r*sin(tau*j/5),y+r*.67*cos(tau*j/5),z) for j in range(5)])
  f.grid(n,n,rows,lambda i,j:rgb('442c26' if (i+j)%3==0 else DARK),True,True)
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
    components(o,limit=.008 if d==120 and n not in ('Brows and mouth','Facing','Gold braid') else .002)
    reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o)
    o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'S301 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'S301.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
