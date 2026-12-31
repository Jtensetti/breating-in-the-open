"""721 Courier, fitted perforated straw crown, open ear channels, skirt and brush; original animation retained."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart
from lod_112 import components,reduce,normalize
from copy_lod_clips import copy_clips,read,write
from finish_fox import ease,chain,mix
from m721 import surface,params
from math import sin,cos,tau,pi,exp,sqrt,asin
U=1793/906
NEAR=ROOT/'rigged/721.glb';EXPECTED='321f5f2580a76fa0cdde08dbfd102f8a4f42ac447650b508b9f612ca89283544'
def p(v):return Vector(v)*U
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Buckle and leather belt':120,'Copper mask and whisker pads':460,'Cream throat and V ruff':100,'Fitted linen torso':280,'Knotted scarf and silk ends':160,'Perforated straw crown':0,'Red brush with ivory tip':0,'Riding breeches':330,'Rolled storm collar':140,'Sea blue twisted hatband':90,'Six sea glass fastenings':100,'Slanted gold eyes':120,'Wide woven brim':0}
FAR={'Buckle and leather belt':0,'Copper mask and whisker pads':72,'Cream throat and V ruff':14,'Fitted linen torso':70,'Knotted scarf and silk ends':0,'Perforated straw crown':0,'Red brush with ivory tip':0,'Riding breeches':90,'Rolled storm collar':24,'Sea blue twisted hatband':0,'Six sea glass fastenings':0,'Slanted gold eyes':0,'Wide woven brim':0}
for side in ('Left','Right'):
 for n,m,fa in [('blue flax spray',58,0),('cupped fox ear',80,22),('dark paws',100,24),('folded linen cuff',64,0),('four buckle gaiter',125,0),('long gathered sleeve',190,0),('riding boot',160,0),('split coat skirt',360,0)]:
  MID[side+' '+n]=m;FAR[side+' '+n]=fa
CUT=[(235,116,100,0,3),(295,112,97,0,4),(351,107,93,0,5),(403,101,90,0,6),(456,95,88,0,6),(487,89,82,0,5),(511,82,76,0,4),(535,73,67,0,2),(555,61,57,0,1),(579,51,47,0,1)]
TAIL=[(113,1,1,-2,119),(143,15,17,0,124),(174,30,31,2,125),(201,38,38,3,124),(228,42,45,3,122),(247,45,48,3,119),(276,45,47,3,118),(311,43,45,2,116),(352,38,40,1,113),(392,31,34,0,104),(425,24,29,0,98),(458,17,23,0,88),(485,11,17,0,74),(504,7,11,0,54)]
TRACK=[(54,504),(84,465),(98,425),(108,373),(117,311),(122,248),(125,174),(119,113)]
class CourierFit(Fit):
 def make(self,name,source,coords,faces,col,closed=False,explicit=None):
  if source.startswith(('Perforated','Wide woven','Sea blue','Red brush','Knotted scarf')) or 'split coat skirt' in source or 'flax spray' in source:
   explicit=[]
   for v in coords:
    x,y,z=Vector(v)/U;d='.L' if (source.startswith('Left') or not source.startswith('Right') and x>=0) else '.R'
    if source.startswith(('Perforated','Wide woven','Sea blue')):w={'head':1}
    elif source=='Red brush with ivory tip':
     i=next((i for i in range(6) if z>=TRACK[i+1][1]),5)
     w=chain(['brush_%02d'%j for j in range(7)],i+(TRACK[i][1]-z)/(TRACK[i][1]-TRACK[i+1][1]))
    elif source.startswith('Knotted'):w=mix('head','silk',ease((810-z)/65))
    elif z<548:
     follow=ease((526-z)/112);rear=ease((y+32)/90);hem=ease((401-z)/112)
     w={k:v for k,v in (('hips',1-follow),('vent'+d,follow*rear),('panel'+d,follow*(1-rear)*(1-hem)),('hem'+d,follow*(1-rear)*hem)) if v>0}
    else:w=chain(['hips','spine','chest'],(z-548)/69)
    explicit.append(w)
  return super().make(name,source,coords,faces,col,closed,explicit)
def hat(f,d):
 n='Perforated straw crown';nr=32 if d==40 else 12
 def crown(u,t,s):
  dx=cos(t)*(26.21 if d==40 else 34.0);dy=sin(t)*(26.21 if d==40 else 34.0)-1;a=dx*dx+dy*dy;b=39*dx
  lim=(-b+sqrt(b*b+a*(68**2-39**2)))/a
  if dx<0:lim=min(lim,-39/dx)
  k=1+u*(lim-1);x=39+k*dx;y=k*dy
  slope=max(0,1-(x*x+y*y)/68**2)
  return p((s*x,y+3,828+51*slope**.61-.33*y))
 for s in (-1,1):f.grid(n+str(s),n,[[crown(u,tau*j/nr,s) for j in range(nr)] for u in ((0,.45,1) if d==40 else (0,1))],lambda i,j:rgb('d9944d' if j%2 else 'eaae65'),True,False)
 n='Wide woven brim';nr=40 if d==40 else 16
 def brim(t,a):
  k=68+55*t;z=828-.33*k*cos(a)-15*t**1.6+10*t*t*max(0,-cos(a))+t*(1.1*cos(7*a)+1.4*cos(4*a))
  return p((k*sin(a),3+k*cos(a),z))
 f.grid(n,n,[[brim(t,tau*j/nr) for j in range(nr)] for t in ((0,.35,.70,1) if d==40 else (0,1))],lambda i,j:rgb('d9944d' if (i+j)%3 else 'eaae65'),True,False)
 if d==120:
  n='Sea blue twisted hatband';f.grid(n,n,[[p(((69-4.1*k)*sin(a),3+(69-4.1*k)*cos(a),830-.33*68*cos(a)+k*18)) for a in [tau*j/12 for j in range(12)]] for k in (0,1)],rgb('346469'),True,False)
def tail(f,d):
 n='Red brush with ivory tip';rr=TAIL if d==40 else [TAIL[i] for i in (0,2,4,6,8,10,13)];sides=12 if d==40 else 6
 f.grid(n,n,[[p((x+w*sin(a),y-h*cos(a)+33*ease((468-z)/165),z)) for a in [tau*j/sides for j in range(sides)]] for z,w,h,x,y in rr],lambda i,j:rgb('f4cea8' if rr[i][0]<228 else 'c76531' if j%2 else 'b95122'),True,True)
def scarf(f):
 n='Knotted scarf and silk ends'
 for s in (-1,1):
  def ribbon(x,t):
   w=6+8*sin(t*pi)+4*t;x0=s*(3+11*t+sin(t*pi*1.52)*5.32);y=76+59*sin(min(t,.68)*pi/1.36)+10*t
   z=813-(86 if s>0 else 116)*t+4*sin(2*t*pi)+x*7*t**3+11*sin(pi*t)
   return p((x0+x*w,y+sin(2*pi*x+3*t)*2.1+4*x*t,z))
  f.grid(n+str(s),n,[[ribbon(x,t) for x in (-1,1)] for t in (0,.28,.62,1)],rgb('346469'))
def cutpoint(s,u,v,d=0):
 z=576-v*(232+85*u)
 for _ in range(5):
  w=params(CUT,z)[0];g1=max(2.42,.36*(539-z));g2=max(2.42,min(66,.259*(555-z)))
  a=(1-u)*asin(min(.91,g1/w))+u*(pi-asin(min(.91,g2/w)))
  z=576-v*(576-(296+66*cos(a)+6*sin(3*a)))
 q=Vector(surface(CUT,s*a,z,d));dr=ease((522-z)/138);q.x*=1+.12*dr;q.y*=1+(.21 if q.y<0 else .025)*dr
 return p(q)
def skirt(f):
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' split coat skirt';f.grid(n,n,[[cutpoint(s,u,v) for u in (0,.17,.48,.77,1)] for v in (0,.38,.72,1)],lambda i,j:rgb('bf945e' if j in (0,3) else 'e8c99a'))
def flora(f):
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' blue flax spray'
  for u,v in ((.8,.33),(.86,.43),(.72,.5)):
   f.grid(n+str(v),n,[[cutpoint(s,u+x*.023,v+t*.05,3.8) for x in (-1,1)]for t in (0,1)],rgb('426d78'))
def belt(f):
 n='Buckle and leather belt';f.grid(n,n,[[p(((49+.285*(594-z))*sin(a),1-(47+.285*(594-z))*cos(a),z-3*cos(a))) for a in [j*tau/8 for j in range(8)]] for z in (572,590)],rgb('67483a'),True)
def gaiters(f):
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' four buckle gaiter';f.grid(n,n,[[p((s*x+w*sin(j*tau/6),y-h*cos(j*tau/6),z)) for j in range(6)]for z,x,y,w,h in ((90,59,4,21,22),(155,55,2,26,27),(229,52,1,32,32))],lambda i,j:rgb('aa8459' if j%2 else '97724e'),True,False)
def sleeves(f):
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' long gathered sleeve';f.grid(n,n,[[p((s*x+w*sin(j*tau/5),y-d*cos(j*tau/5),z)) for j in range(5)]for z,x,y,w,d in ((479,118,-19,16,15),(550,100,-3,20,20),(608,90,8,19,23),(680,79,2,23,26),(721,74,1,9,10))],rgb('e8c99a'),True,False)
  n=side+' folded linen cuff';f.grid(n,n,[[p((s*(118-11*t+20*sin(j*tau/6)),-20+12*t-20*cos(j*tau/6),479+51*t+4.86*sin(j*tau/6)-3*cos(j*tau/6))) for j in range(6)]for t in (0,1)],rgb('dcb67d'),True,False)
def boots(f):
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' riding boot'
  def q(x,y,z):return p((s*(60+x-y*.108),y+.108*x,z))
  f.grid(n,n,[[q(w,y,z),q(-w,y,z),q(-w,y,top),q(w,y,top)] for y,w,z,top in [(-99,18,0,17),(-79,28,0,29),(-41,25,3,41),(-4,21,0,56),(27,17,0,40)]],rgb('574133'),True,True)
  f.grid(n+' shaft',n,[[p((s*60+17*sin(j*tau/6),4-20*cos(j*tau/6),z)) for j in range(6)]for z in (43,118)],rgb('574133'),True,False)
def markings(f):
 n='Slanted gold eyes'
 for s in (-1,1):
  f.grid(n+str(s),n,[[p((s*x,y,z)) for x,y,z in [(12,-45,811),(28,-40,816)]], [p((s*x,y,z)) for x,y,z in [(15,-46,806),(27,-41,812)]]],rgb('e9aa4c'))
 n='Six sea glass fastenings'
 for x,y,z in [(22,-45,600),(24,-53,625),(28,-61,650),(31,-62,672),(38,-54,690),(41,-44,708)]:
  f.grid(n+str(z),n,[[p((x-3,y,z-3)),p((x+3,y,z-3))],[p((x-3,y,z+3)),p((x+3,y,z+3))]],rgb('416a76'))
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=CourierFit(rig,old);parts=f.parts

 hat(f,d);tail(f,d)
 if d==120:skirt(f);belt(f);gaiters(f);boots(f);sleeves(f);flora(f);scarf(f);markings(f)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep every closure, feather, talon and tail source group. Small decorative fragments only.
    components(o,largest_only=True) if d==120 and n in ('Copper mask and whisker pads','Cream throat and V ruff','Rolled storm collar','Fitted linen torso') else components(o,limit=.0001 if 'ear' in n or 'Slanted gold eyes'==n else (.001 if d==40 else .009))
    reduce(o,cap);normalize(o)
    if d==120 and 'cupped fox ear' in n:
      tr=o.matrix_world;inv=tr.inverted();pivot=Vector(((39 if n.startswith('Left') else -39)*U/1000,2*U/1000,0))
      for v in o.data.vertices:
       q=tr@v.co;q.x=pivot.x+.90*(q.x-pivot.x);q.y=pivot.y+.90*(q.y-pivot.y);v.co=inv@q
    o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'721 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'721.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
