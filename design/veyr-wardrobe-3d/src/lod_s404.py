"""S404 Customs Court Judge: split black coat, raised fluted mask frame, pearl-edged iris sash and silver boughs."""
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
NEAR=ROOT/'rigged/S404.glb';EXPECTED='90acda37e6acf44a127ea431a54d36bfaa311e75c6c99dbb3dbe5fa772ec5418'
U=1755/912
def p(x,y,t):return Vector((x*U,y*U,t*U))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Brow ridges': 120, 'Coat waist': 130, 'Dress body': 240, 'Face lining': 100, 'Fastenings': 150, 'Fluted frame': 0, 'Freckles': 40, 'Inner pearls': 0, 'Iris sash': 0, 'Nape': 80, 'Night crown': 100, 'Outside pearls': 0, 'Overlapping front': 130, 'Porcelain': 200, 'Sash bridge': 150, 'Satin lapel': 115, 'Silk weave': 32, 'Stand': 120, 'Throat star': 24, 'Violet clasp': 145, 'Waist yoke': 110, 'Left boughs': 0, 'Left crescent': 20, 'Left hand': 100, 'Left heel': 26, 'Left leg': 150, 'Left lens': 65, 'Left shoe': 80, 'Left sleeve': 125, 'Left small ear': 60, 'Left square tail': 0, 'Right boughs': 0, 'Right crescent': 20, 'Right hand': 100, 'Right heel': 26, 'Right leg': 150, 'Right lens': 65, 'Right shoe': 80, 'Right sleeve': 125, 'Right small ear': 60, 'Right square tail': 0}
FAR={'Brow ridges': 12, 'Coat waist': 20, 'Dress body': 40, 'Face lining': 20, 'Fastenings': 16, 'Fluted frame': 0, 'Freckles': 0, 'Inner pearls': 0, 'Iris sash': 0, 'Nape': 14, 'Night crown': 20, 'Outside pearls': 0, 'Overlapping front': 16, 'Porcelain': 48, 'Sash bridge': 30, 'Satin lapel': 14, 'Silk weave': 0, 'Stand': 24, 'Throat star': 8, 'Violet clasp': 24, 'Waist yoke': 12, 'Left boughs': 0, 'Left crescent': 0, 'Left hand': 16, 'Left heel': 8, 'Left leg': 36, 'Left lens': 18, 'Left shoe': 22, 'Left sleeve': 28, 'Left small ear': 10, 'Left square tail': 0, 'Right boughs': 0, 'Right crescent': 0, 'Right hand': 16, 'Right heel': 8, 'Right leg': 36, 'Right lens': 18, 'Right shoe': 22, 'Right sleeve': 28, 'Right small ear': 10, 'Right square tail': 0}

FAR.update({'Fastenings':0,'Sash bridge':20,'Left lens':14,'Right lens':14,'Left leg':26,'Right leg':26,'Coat waist':14,'Left sleeve':22,'Right sleeve':22})
PEARL='fff0de';SILVER='dfd2c2';LILAC='9e8d92';BLACK='241f2b';INK='16121f'
def proj(rows,u,v):
 nr=len(rows);nc=len(rows[0]);i=min(nr-2,max(0,int(v*(nr-1))));j=min(nc-2,max(0,int(u*(nc-1))));a=u*(nc-1)-j;b=v*(nr-1)-i
 q,r,s,t=rows[i][j],rows[i][j+1],rows[i+1][j+1],rows[i+1][j]
 return q+(r-q)*a+(s-r)*b if a>b else q+(s-t)*a+(t-q)*b
def shells(f,d):
 n='Fluted frame'
 k=22 if d==40 else 10;ts=[0,.18,.38,.58,.78,1] if d==40 else [0,.5,1]
 def frame(t,u):
  a=.79+u*(tau-1.58);h=120*abs(sin(a))**1.42+48;r=42+12*t+24*sin(pi*t)-10*t**4;b=(3+3*t)*sin(26*pi*u)
  return p((r+b)*sin(a),-(r+3+b)*cos(a)+13,727+t*h)
 f.grid(n,n,[[frame(t,j/k)for j in range(k+1)]for t in ts],lambda i,j:rgb(LILAC if j%4==0 else PEARL if j%4==1 else SILVER))
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' square tail'
  def hang(t,u):
   a=.21+.08*t+u*(pi-.29-.12*t);q=3*sin(a*8+t);x=96+25*t+q;y=80+34*t+q;z=511-385*t;f0=ease((495-z)/144)
   extra=.03 if d==120 else 0
   return p(s*x*sin(a)*(1+.19*f0+extra),-y*cos(a)*(1+.36*f0+extra),z)
  ts=(0,.13,.26,.4,.55,.7,.85,1) if d==40 else (0,.26,.55,.78,1);k=16 if d==40 else 7
  rows=[[hang(t,j/k)for j in range(k+1)]for t in ts];f.grid(n,n,rows,lambda i,j:rgb(INK if j in (0,k-1) else BLACK))
  n=side+' boughs'
  for u in (.19,.81):
   def q(a,t):
    v=proj(rows,a,t);return v+Vector((v.x,v.y,0)).normalized()*3.2*U
   ts=(.92,.8,.68,.56,.45) if d==40 else (.92,.72,.48)
   pts=[q(u+.025*sin(i*1.1),t)for i,t in enumerate(ts)]
   ribbon(f,n,n,pts,1.8*U if d==40 else 2.4*U,rgb(SILVER))
   for j in range(len(ts)-1):
    for sign in (-1,1):
     v=ts[j];x=u+.025*sin(j*1.1)
     f.make(n,n,[q(x,v),q(x+sign*.057,v-.09),q(x+sign*.028,v-.027)],[(0,1,2)],rgb(PEARL))
 n='Iris sash'
 def fold(t,u):
  a=(u-.5)*pi;z=721-17*t-(128+335*t)*cos(a)**1.24
  x=79-(160+53*t)*cos(a)**1.83+29*t*sin(a)**6
  y=(61+57*cos(a)**.75+11*t)*sin(a)+6*sin(28*t+3*u)*sin(a)
  h=max(0,min(1,(704-z)/103));w=99+43*max(0,min(1,(598-z)/197));hh=102+48*max(0,min(1,(566-z)/154));r=sqrt((x/w)**2+(y/hh)**2)
  scale=1+h*max(0,1/r-1)
  return p(x*scale*(1+.17*ease((549-z)/141)),y*scale*(1+.63*ease((581-z)/181)),z)
 ts=[0,.15,.3,.45,.6,.75,.9,1] if d==40 else [0,.33,.66,.9,1];k=26 if d==40 else 12
 rows=[[fold(t,j/k)for j in range(k+1)]for t in ts]
 f.grid(n,n,rows,lambda i,j:rgb(LILAC if i%3==2 else SILVER))
 # The two draped border rows lie directly on the same reduced cloth, sharing exact source weights.
 for n,t in [('Outside pearls',1),('Inner pearls',.9)]:
  pts=[fold(t,j/k)for j in range(k+1)]
  pts=[v+Vector((v.x,v.y,0)).normalized()*(4 if d==40 else 13)*U for v in pts]
  if d==40:
   for j,v in enumerate(pts):
    vv=Vector((v.x,v.y,0)).normalized();a=(pts[min(k,j+1)]-pts[max(0,j-1)]).normalized();b=a.cross(vv).normalized();r=6.4*U
    f.make(n,n,[v+a*r,v+b*r,v-a*r,v-b*r,v+vv*r,v-vv*r],[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(1,0,5),(2,1,5),(3,2,5),(0,3,5)],rgb(PEARL),True)
  else:ribbon(f,n,n,pts,5.5*U,rgb(PEARL))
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
    components(o,limit=.008 if d==120 and n not in ('Left lens','Right lens','Chains') else .002)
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
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'S404 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'S404.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
