"""843 At the Water’s Edge — fitted right leaf mantle, crossover jacket and divided rear tail notch."""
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
NEAR=ROOT/'rigged/843.glb';EXPECTED='04471867216d20547b91bd53f4d455bd90f209495b63fe2173f3d4aff48ba91d'
U=1307/894
def p(x,y,z):return Vector((x*U,y*U,z*U))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
G='326e72';POOL='548786';GOLD='c58424';FUR='88502d';CREAM='fdd592'
MID={'Cheeks and crown':420,'Cloth girdle':0,'Cross fold':125,'Crossover jacket':0,'Gaze and brows':255,'Long tie':76,'Mantle clasp':55,'Muzzle and smile':330,'Nose':84,'Rear opening':70,'Right leaf mantle':0,'Short tie':60,'Side knot':80,'Standing collar':90,'Three wooden toggles':265,'Water tail':80}
FAR={k:0 for k in MID};FAR.update({'Gaze and brows':24,'Nose':16,'Mantle clasp':8,'Side knot':16,'Long tie':8,'Short tie':8})
for side in ('Left','Right'):
 for sec,mid,far in [('boot',150,0),('cup ear',90,0),('jacket skirts',0,0),('paw',100,0),('rolled trouser cuff',60,0),('short forearm',60,0),('side insert',0,0),('sleeve',160,0),('trousers',150,0)]:
  MID[side+' '+sec]=mid;FAR[side+' '+sec]=far
def loft(f,n,source,rows,k,col):
 f.grid(n,source,[[p(x+w*sin(tau*j/k),y-h*cos(tau*j/k),z)for j in range(k)]for z,w,h,x,y in rows],col,True,True)
def jacket(f,d):
 rows=[(452,108,97),(488,110,101),(529,116,106),(560,122,109),(609,136,117),(652,139,112),(682,134,103),(706,113,91),(730,89,77)]
 if d==120:rows=[rows[i]for i in (0,2,6,8)]
 k=12 if d==40 else 6
 loft(f,'Crossover jacket','Crossover jacket',[(z,w,h,0,0)for z,w,h in rows],k,rgb(G))
 if d==120:
  fold=[(494,-76),(542,-45),(584,-17),(623,11),(662,42),(695,70),(718,84)]
  f.grid('Diagonal folded front','Cross fold',[[p(x+u*18,-113+abs(x)*.21-7,z)for u in (-1,1)]for z,x in fold],rgb(POOL))
  f.grid('Standing collar','Standing collar',[[p(w*sin(tau*j/6),-h*cos(tau*j/6),z-55*max(0,cos(tau*j/6))**4)for j in range(6)]for z,w,h in [(682,109,117),(728,103,112),(741,97,102)]],rgb(POOL),True)
  for x,z,y in [(3,534,-123),(23,583,-129),(40,639,-127)]:
   f.grid('Wooden toggle '+str(z),'Three wooden toggles',[[p(x+dx,y+9*cos(tau*j/3),z-.13*dx+8*sin(tau*j/3))for j in range(3)]for dx in (-27,33)],rgb('b97b40'),True,True)
def skirt(f,d):
 levels=[(284,167,133,.002,.274),(293,166,132,.002,.267),(335,153,124,.002,.225),(384,138,116,.002,.18),(445,120,107,.002,.035),(478,113,99,.002,.025)]
 if d==120:levels=[levels[i]for i in (0,2,3,5)]
 angles=[0,.025,.12,.25,.4,.55,.72,.87,.975,1] if d==40 else [0,.25,.5,.75,1]
 for sign,side in ((1,'Left'),(-1,'Right')):
  part=side+' jacket skirts'
  def point(t,r):
   z,w,h,a,b=r;b+=.105*ease((410-z)/62)*ease((z-263)/47)
   q=a+(pi-b-a)*t;x=sign*w*sin(q)*(1+.105*ease((470-z)/117))
   return p(x,-h*cos(q),z+18*abs(sin(q)))
  rows=[[point(t,r)for t in angles]for r in levels]
  f.grid(part,part,rows,lambda i,j:rgb(POOL if i==0 and d==40 else G))
  insert=[]
  ir=[0,1,2,3,4] if d==40 else [0,2,4]
  orig=[(284,167,133),(293,166,132),(335,153,124),(384,138,116),(445,120,107)]
  for i in ir:
   z,w,h=orig[i];insert.append([p(sign*(w+6)*sin(pi*.5+(.31-.068*i)*j)*(1+.105*ease((470-z)/117)),-(h+6)*cos(pi*.5+(.31-.068*i)*j),z+8)for j in (-1,0,1)])
  f.grid(side+' inset ochre gore',side+' side insert',insert,rgb('ae9251'))
  if d==40:
   ribbon(f,part+' hem',part,rows[0],1.9*U,rgb('bfad72'))
 if d==120:
  f.grid('Rear opening','Rear opening',[[p(x,y,z)for x in (-65,0,65)]for y,z in [(76,300),(99,417),(92,479)]],rgb('393647'))
def mantle(f,d):
 n='Right leaf mantle'
 top=[(-48,-98,694),(-64,-84,700),(-79,-68,708),(-91,-50,717),(-97,-26,722),(-102,0,726),(-98,28,724),(-91,58,720),(-77,76,718),(-57,89,711),(-33,97,707),(-11,98,705),(15,96,704),(43,91,702),(75,79,699)]
 lower=[(-85,-117,580),(-114,-104,569),(-155,-86,561),(-197,-71,551),(-227,-48,535),(-239,-8,530),(-228,40,532),(-207,67,537),(-175,84,539),(-149,96,537),(-121,111,532),(-93,123,527),(-61,131,525),(-31,131,527),(-3,127,533)]
 def at(i,t):
  x,y,z=[q+(r-q)*t for q,r in zip(lower[i],top[i])]
  w=sin(pi*t);m=max(0,1-abs(i-5)/4)
  x-=w*(12+28*m);y+=w*max(-1,min(1,(i-5)/1.8))*(13+10*m);z+=w*(14+23*m)
  flare=ease((705-z)/113)*ease((-x-81)/54)
  return p(x-10*flare,y*(1+.15*flare),z)
 ids=list(range(15)) if d==40 else [0,2,4,5,7,9,12,14]
 ts=(0,.05,.17,.37,.59,.82,.95,1) if d==40 else (0,.5,1)
 rows=[[at(i,t)for i in ids]for t in ts]
 f.grid(n,n,rows,rgb(GOLD))
 if d==40:
  ribbon(f,'Mantle cream outer border',n,rows[0],2.7*U,rgb(CREAM))
  for j in range(14):
   a=at(j,.05);b=at(j,.14);c=at(j+1,.24);pts=[v+Vector((-.9*U,0,0))for v in (a,b,c)]
   ribbon(f,'Mantle leaf '+str(j),n,pts,[1.3*U,5.5*U,.45*U],rgb(CREAM))
 else:
  # Narrow ivory woven binding on the actual reduced lower edge.
  f.grid('Mantle binding',n,[rows[0],[a.lerp(b,.1) for a,b in zip(rows[0],rows[1])]],rgb(CREAM))
def girdle(f,d):
 n='Cloth girdle';k=12 if d==40 else 8
 rows=[(-27,0),(-24,4),(-16,7),(-8,3),(-4,5),(5,7),(9,4),(17,7),(23,5),(26,1)]
 if d==120:rows=[rows[i]for i in (0,5,9)]
 f.grid(n,n,[[p((121+q+(4 if d==120 else 0))*sin(a),-(112+q+(4 if d==120 else 0))*cos(a),487+dz+cos(a+1.2)*4+sin(2*a+.51*i)*6) for a in [tau*j/k for j in range(k)]]for i,(dz,q)in enumerate(rows)],lambda i,j:rgb('9f5d17' if i%3==0 else GOLD),True,False)
def far_shells(f):
 def L(n,r,k,c):loft(f,n,n,r,k,rgb(c))
 for s,side in ((1,'Left'),(-1,'Right')):
  L(side+' boot',[(0,51,98,s*87,-42),(21,50,98,s*87,-42),(80,43,56,s*87,-6),(166,43,54,s*87,0)],5,'744325')
  L(side+' trousers',[(169,48,53,s*86,0),(210,69,67,s*86,-4),(296,68,61,s*70,0),(461,41,46,s*43,0)],5,'41425c')
  L(side+' rolled trouser cuff',[(150,47,51,s*86,0),(185,55,60,s*86,0),(198,53,56,s*86,0)],5,'737078')
  L(side+' sleeve',[(446,54,60,s*203,-18),(468,53,56,s*197,-9),(553,48,53,s*172,0),(648,56,60,s*143,0),(699,17,28,s*102,0)],5,G)
  L(side+' short forearm',[(390,31,34,s*211,-21),(439,36,38,s*202,-18),(482,34,36,s*194,-8)],5,FUR)
  L(side+' paw',[(347,11,12,s*211,-30),(377,32,28,s*211,-22),(420,33,27,s*208,-19)],5,FUR)
  f.grid(side+' cup ear',side+' cup ear',[[p(s*69+w*cos(tau*j/5),y,863+h*sin(tau*j/5))for j in range(5)]for w,h,y in [(10,10,19),(31,28,0),(10,9,-8)]],lambda i,j:rgb('644025' if i==1 else FUR),True,True)
 L('Cheeks and crown',[(660,58,50,0,6),(714,78*.94,73,0,4),(756,100*.94,95,0,2),(809,94*.94,88,0,3),(852,75*.94,72,0,4),(892,11,15,0,3)],6,FUR)
 f.grid('Muzzle','Muzzle and smile',[[p(w*sin(tau*j/5),y,z+h*cos(tau*j/5))for j in range(5)]for y,w,h,z in [(-60,48,50,782),(-103,42,30,790),(-137,28,19,789),(-148,9,8,792)]],rgb('dcaa72'),True,True)
 L('Water tail',[(308,5,5,0,120),(325,19,32,0,120),(337,20,39,0,120),(360,5,5,0,120)],5,FUR)
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts

 jacket(f,d);skirt(f,d);mantle(f,d);girdle(f,d)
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
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'843 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'843.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
