"""841 Merefolk envoy — fitted plum coat, floral shoulder mantle, offset brocade falls and a hollow bell."""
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
NEAR=ROOT/'rigged/841.glb';EXPECTED='3c80e6b50bc51c212b37ce9b1d9ba9ef615ddf02f6f27c127daf58995681fb2f'
U=2120/906
def p(x,y,z):return Vector((x*U,y*U,z*U))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
WINE='632438';PLUM='58273d';VIOLET='33273f';GOLD='e4c28a';FUR='967868';CREAM='ffe6ba';DARK='301f20'
MID={'Asymmetric aubergine mantle':0,'Bear head and ruff':490,'Cast shoulder pin':100,'Cream magnolias in relief':0,'Eyes and brows':245,'Five paw-wide clasps':190,'Full length pleated coat':0,'Grey crown':110,'Hanging clapper':40,'Hollow presentation bell':0,'Interlaced hem':0,'Muzzle and nose':250,'Offset front and chest':310,'Rounded ears':170,'Sash knot':70,'Short tail':100,'Suspension ring':65,'Turned brocade waist wrap':0,'Woven sash falls':0}
FAR={k:0 for k in MID};FAR.update({'Eyes and brows':24,'Short tail':0,'Grey crown':0})
for side in ('Left','Right'):
 for sec,mid,far in [('cuff embroidery',100,0),('flared sleeve',190,0),('inset collar',140,0),('paw',180,0),('stacked heel',0,0),('underarm silk',38,0),('wrinkled dress boot',0,0)]:
  MID[side+' '+sec]=mid;FAR[side+' '+sec]=far
def profile(rows,z):
 for a,b in zip(rows,rows[1:]):
  if z<=b[0]:
   v=(z-a[0])/(b[0]-a[0]);return [x+(y-x)*v for x,y in zip(a[1:],b[1:])]
 return rows[-1][1:]
SKIRT=[(113,190,144,0,1),(129,191,143,0,1),(183,183,141,0,3),(285,163,131,0,5),(370,146,118,0,6),(428,134,109,0,6),(480,121,96,0,7),(522,102,84,0,8),(565,99,79,0,5)]
def coat_point(a,z,r=0):
 w,h,x,y=profile(SKIRT,z)
 f=ease((537-z)/193);fold=max(0,(560-z)/442)*(3*cos(6*a)+2*sin(4*a))
 return p((w+r+fold)*sin(a)*(1+.17*f),(y-(h+r+fold)*cos(a))*(1+.18*f),z)
def coat(f,d):
 n=18 if d==40 else 10
 levels=(114,126,164,285,370,480,565) if d==40 else (114,160,370,565)
 f.grid('Full length pleated coat','Full length pleated coat',[[coat_point(tau*j/n,z)for j in range(n)]for z in levels],lambda i,j:rgb('70334b' if j%3 else WINE),True)
 ns=n if d==40 else 8
 f.grid('Interlaced hem','Interlaced hem',[[coat_point(tau*j/ns,z,3)for j in range(ns)]for z in (125,144,162)],lambda i,j:rgb(GOLD if (i+j)%3==0 else 'a16b4b'),True)
def loft(f,n,rows,k,col):
 f.grid(n,n,[[p(x+w*sin(tau*j/k),y-h*cos(tau*j/k),z)for j in range(k)]for z,w,h,x,y in rows],rgb(col),True,True)
def bell(f,d):
 n=12 if d==40 else 6
 rows=[(704,.8),(704,7),(700,11),(694,13),(678,15),(672,18),(669,21),(666,21),(665,18),(669,16),(677,12),(695,10),(700,5),(700,.8)] if d==40 else [(704,6),(695,12),(677,15),(669,21),(666,21),(665,17),(678,11),(700,5)]
 f.grid('Hollow presentation bell','Hollow presentation bell',[[p(-55+r*sin(tau*j/n),-141-r*cos(tau*j/n),z) for j in range(n)]for z,r in rows],lambda i,j:rgb('f5cb70' if (d==40 and i in (5,6,7)) or (d==120 and i in (2,3,4)) else 'd09746' if i<len(rows)//2 else '714322'),True,False,True)
 if d==120:
  loft(f,'Hanging clapper',[(661,5,5,-55,-141),(668,3,3,-55,-141),(701,2,2,-55,-141)],4,'a77742')
  f.grid('Cast shoulder pin','Cast shoulder pin',[[p(-55+15*sin(tau*j/6),y,739+15*cos(tau*j/6))for j in range(6)]for y in (-83,-120)],rgb('ce9355'),True,True)
  f.grid('Suspension ring','Suspension ring',[[p(x,-125-12*t,739-27*t)for x in (-58,-52)]for t in (0,1)],rgb(GOLD))
def mantle(f,d):
 top=[(-55,-106,739),(-78,-83,767),(-100,-48,779),(-103,0,788),(-85,67,783),(-51,96,775),(-5,106,766)]
 hem=[(-57,-112,728),(-122,-103,630),(-207,-82,577),(-239,0,565),(-209,77,601),(-118,102,631),(-33,117,662)]
 def rail(r,t):
  i=min(5,max(0,int(t*6)));q=t*6-i
  a,b,c,z=[Vector(r[max(0,min(i+j,6))]) for j in [-1,0,1,2]]
  return .5*(2*b+(-a+c)*q+(2*a-5*b+4*c-z)*q*q+(-a+3*b-3*c+z)*q*q*q)
 def norm(t):return Vector((-sin(t*pi),-cos(t*pi),.25)).normalized()
 def raw(t,v):
  a=rail(top,t).lerp(rail(hem,t),v)+norm(t)*(sin(v*pi)*sin(t*pi)**.56*43)+Vector((0,0,(sin(5*pi*t)+.34*sin(9*pi*t))*6*v))
  x,y,z=a;fit=ease((-x-54)/83)
  return p(x-16*fit-6*sin(pi*t)*v,y*(1+.14*fit),z+5*fit)
 k=16 if d==40 else 8
 vs=(0,.25,.5,.75,.93,1) if d==40 else (0,.5,.9,1)
 rows=[[raw(j/k,v)for j in range(k+1)]for v in vs]
 f.grid('Asymmetric aubergine mantle','Asymmetric aubergine mantle',rows,lambda i,j:rgb(GOLD if i==len(vs)-2 else VIOLET))
 def project(t,v):
  # Interpolate exact tessellated cape triangles, offset the flower along its local normal.
  t=max(0,min(1,t));v=max(0,min(1,v));j=min(k-1,int(t*k));u=t*k-j
  i=min(len(vs)-2,next((i for i in range(len(vs)-1)if v<=vs[i+1]),len(vs)-2));q=(v-vs[i])/(vs[i+1]-vs[i])
  a,b,c,e=rows[i][j],rows[i][j+1],rows[i+1][j+1],rows[i+1][j]
  vtx=a+(b-a)*u+(c-b)*q if q<u else a+(c-e)*u+(e-a)*q
  return vtx+norm(t)*U*4
 for s in (-1,1):
  flowers=[(.5+.13*s,.62,.053,.16),(.5+.28*s,.399,.052,.17),(.5+.346*s,.72,.035,.095)]
  for t,v,w,h in flowers:
   for j in range(6 if d==40 else 4):
    a=tau*j/(6 if d==40 else 4)
    poly=[project(t,v),project(t+w*cos(a-.35),v+h*sin(a-.35)),project(t+w*1.16*cos(a),v+h*1.16*sin(a)),project(t+w*cos(a+.35),v+h*sin(a+.35))]
    f.make('Magnolia petal','Cream magnolias in relief',poly,[(0,1,2,3)],rgb(CREAM if j%2 else GOLD))
   f.make('Magnolia centre','Cream magnolias in relief',[project(t-.008,v),project(t,v-.028),project(t+.008,v),project(t,v+.028)],[(0,1,2,3)],rgb('ce9355'))
  if d==40:
   pts=[project(.5+s*(.035+.395*i/6),.91-.58*i/6) for i in range(7)]
   ribbon(f,'Magnolia branch','Cream magnolias in relief',pts,2.1*U,rgb(GOLD))
def sash(f,d):
 n=14 if d==40 else 6
 rows=[(508,112,92,6),(523,110,92,5),(541,100,86,3),(557,99,86,2),(573,100,86,1)] if d==40 else [(508,112,92,6),(541,100,86,3),(573,100,86,1)]
 f.grid('Turned brocade waist wrap','Turned brocade waist wrap',[[p((w+9)*sin(tau*j/n),y-(h+10)*cos(tau*j/n),z+7*cos(tau*j/n+.7*i))for j in range(n)]for i,(z,w,h,y) in enumerate(rows)],lambda i,j:rgb(['904054','54475c','80374b','742b42'][i]),True)
 for q in range(3):
  ts=(0,.25,.5,.74,.87,1) if d==40 else (0,.6,1)
  rr=[(261,169,137,0,4),(375,146,118,0,6),(496,127,104,0,5),(543,108,93,0,4)]
  rows=[]
  for t in ts:
   row=[]
   for u in (-1,0,1) if d==40 else (-1,1):
    a=-.42+(.023+u*.032)*sin(pi*t*1.25)+(.099+.086*t)*u+(q-1)*(.083+.121*t)
    z=541-(264-q*33)*t+u*(13 if q%2 else -17)*t;w,h,x,y=profile(rr,z);fit=ease((537-z)/193)
    r=12+q*7
    row.append(p((w+r)*sin(a)*(1+.17*fit),(y-(h+r)*cos(a))*(1+.18*fit),z))
   rows.append(row)
  f.grid('Woven sash falls','Woven sash falls',rows,lambda i,j:rgb(GOLD if i==len(ts)-2 else ['873d52','54475c','9f5364'][q]))
def mid_shells(f):
 # Inset anatomical core fills gaps in the reduced sculpted individual ruff.
 loft(f,'Bear head and ruff',[(701,54,60,0,3),(735,75,71,0,0),(774,77,71,0,-1),(804,74,75,0,-2),(839,62,65,0,-7),(856,56,58,0,-5),(878,43,44,0,0),(889,8,11,0,0)],8,FUR)
 for s,side in ((1,'Left'),(-1,'Right')):
  def boot(z,w,d,x,y):
   fit=ease((z-91)/69);return (z,w,d*(1-.21*fit),(s*x+(s*89-s*x)*.14*fit),y*(1-.21*fit))
  rows=[boot(z,w,d,x,y)for z,w,d,x,y in [(0,42,81,104,-30),(16,44,83,104,-30),(30,43,81,104,-30),(45,39,68,103,-18),(65,34,48,100,-6),(98,37,43,99,3),(152,39,45,97,4),(191,42,48,96,7),(320,47,52,87,9)]]
  f.grid(side+' wrinkled dress boot',side+' wrinkled dress boot',[[p(x+w*sin(tau*j/10),y-d*cos(tau*j/10),z)for j in range(10)]for z,w,d,x,y in rows],lambda i,j:rgb(DARK if i==0 else '623829' if i%2 else '754934'),True,True)
def far_shells(f):
 loft(f,'Bear head and ruff',[(701,56,63,0,3),(765,82,80,0,-1),(810,79,81,0,-4),(850,65,66,0,-5),(886,29,30,0,0),(889,8,11,0,0)],5,FUR)
 f.grid('Muzzle and nose','Muzzle and nose',[[p(w*sin(tau*j/5),y,z+h*cos(tau*j/5))for j in range(5)]for y,w,h,z in [(-55,35,37,818),(-100,30,27,823),(-130,15,12,831)]],lambda i,j:rgb('ccb299' if i==0 else '765a4d'),True,True)
 for s in (-1,1):
  f.grid('Rounded ears','Rounded ears',[[p(s*49+w*cos(tau*j/5),y,877+h*sin(tau*j/5))for j in range(5)]for w,h,y in [(8,8,0),(22,24,-13),(10,12,-24)]],lambda i,j:rgb('5e4639' if i==1 else FUR),True,True)
  side='Left' if s>0 else 'Right'
  loft(f,side+' flared sleeve',[(466,47,48,s*187,-22),(540,41,44,s*176,-16),(644,48,53,s*150,-1),(727,37,45,s*118,-1),(745,12,19,s*99,-2)],4,WINE)
  loft(f,side+' paw',[(366,10,12,s*181,-35),(399,25,29,s*189,-34),(433,30,27,s*191,-31),(465,23,22,s*188,-26)],4,FUR)
  loft(f,side+' wrinkled dress boot',[(0,43,81,s*104,-30),(48,38,65,s*103,-18),(98,37,43,s*98,3),(191,42,38,s*95,6),(320,47,41,s*87,8)],4,'623829')
  loft(f,side+' inset collar',[(681,64,100,0,-4),(733,84,83,0,0),(763,58,60,0,2)],4,'f5dec0') if s==1 else None
  f.grid(side+' cuff embroidery',side+' cuff embroidery',[[p(s*187+49*sin(tau*j/5),-22-50*cos(tau*j/5),z)for j in range(5)]for z in (477,500)],rgb('ce9355'),True)
 loft(f,'Offset front and chest',[(508,112,92,0,5),(577,100,86,0,1),(666,121,104,0,-12),(725,122,89,0,-1),(768,61,57,0,2)],6,WINE)
 loft(f,'Short tail',[(390,5,6,0,140),(418,22,25,0,139),(451,18,18,0,133),(459,4,4,0,127)],4,FUR)
 for z,y in ((657,-121),(621,-111),(588,-96),(519,-112),(473,-117)):
  f.make('Paw-wide clasp','Five paw-wide clasps',[p(3,y,z-4),p(58,y,z-4),p(58,y,z+4),p(3,y,z+4)],[(0,1,2,3)],rgb('efd294'))
 loft(f,'Sash knot',[(532,8,8,-45,-106),(547,21,17,-45,-110),(562,9,7,-47,-102)],4,'873d52')
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts

 coat(f,d);bell(f,d);mantle(f,d);sash(f,d)
 if d==120:far_shells(f)
 else:mid_shells(f)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep original sections unless a closed shell was reconstructed; omit small decorative fragments only.
    components(o,limit=.008 if d==120 and n!='Eyes and brows' else .002)
    reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'841 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'841.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
