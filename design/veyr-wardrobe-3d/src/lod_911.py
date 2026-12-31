"""911 Northern Fire Lookout: branch-crowned forest guardian, pointed russet weather cloak and berry pack."""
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
NEAR=ROOT/'rigged/911.glb';EXPECTED='e535b38eea05e588363b1550aed72967aa68a1854b129414cadcef0161571f42'
U=1860/913
def p(x,y,t):return Vector((x*U,y*U,(926-t)*U))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
RED='a44225';HEM='86331e';GOLD='e1ad60';CREAM='f3cf9d';HAIR='d5bda2';SKIN='945332';WOOD='583722';PANTS='473936';LEATHER='493329'
MID={'Amber eyes and painted cheek branches':160,'Berry stems':160,'Canvas pack':0,'Centre parted hair':310,'Cinched belt and gold ties':145,'Folded front opening hood':185,'Gold rescue harness':185,'Mouth':55,'Neck and face':320,'Pack flap with tree':0,'Pale ash tree on centre back':0,'Quilted undercoat':140,'Silver front plaits':240,'Silver nape plait':125,'Split russet cloak with side points':0,'Work trousers and fly':105}
FAR={k:0 for k in MID};FAR.update({'Amber eyes and painted cheek branches':0,'Mouth':12})
for side in ('Left','Right'):
 for sec,mid,far in [('autumn foliage',96,0),('cross stitched kneepad',60,0),('crossed puttees',0,0),('embroidered shoulder cape',0,0),('laced boot',0,0),('living antler',175,0),('long tabard',108,0),('lower mantle',0,0),('sleeve and glove',185,0),('voluminous trouser leg',160,0)]:
  MID[side+' '+sec]=mid;FAR[side+' '+sec]=far
def interp(rows,t):
 for a,b in zip(rows,rows[1:]):
  if t<=b[0]:
   q=max(0,min(1,(t-a[0])/(b[0]-a[0])));return [i+(j-i)*q for i,j in zip(a[1:],b[1:])]
 return rows[-1][1:]
def loft(f,n,rows,k,c):
 f.grid(n,n,[[p(x+w*sin(tau*j/k),y-h*cos(tau*j/k),t)for j in range(k)]for t,w,h,x,y in rows],rgb(c),True,True)
def proj(rows,u,v):
 nr=len(rows);nc=len(rows[0]);i=min(nr-2,max(0,int(v*(nr-1))));j=min(nc-2,max(0,int(u*(nc-1))));a=u*(nc-1)-j;b=v*(nr-1)-i
 q,r,s,t=rows[i][j],rows[i][j+1],rows[i+1][j+1],rows[i+1][j]
 return q+(r-q)*a+(s-r)*b if a>b else q+(s-t)*a+(t-q)*b
def tree(f,name,section,fn,w,d):
 # Surface projected pale branching embroidery follows actual tier triangles.
 def line(points,width):
  ribbon(f,name,section,[fn(*q)for q in points],width*U,rgb(CREAM))
 line([(0,1),(0,.55),(0,.03)],w)
 for s in (-1,1):
  for h,spread in [(.85,.7),(.6,.9),(.35,.55)] if d==40 else [(.78,.8),(.42,.7)] if section=='Pale ash tree on centre back' else [(.66,.8)]:
   line([(0,h),(.45*spread*s,h-.09),(s*spread,h-.22)],w*.76)
   if d==40:line([(.45*spread*s,h-.09),(.60*spread*s,h-.26)],w*.55)
SEAMS=[[(16,-72,365),(42,-113,440),(83,-105,563),(117,-81,657),(143,-26,693)],[(46,-55,364),(87,-81,452),(123,-53,556),(143,-32,678),(141,11,746)],[(69,-31,363),(119,-21,446),(139,10,528),(153,29,598),(162,47,640)],[(77,2,364),(126,18,430),(149,32,517),(174,42,567),(145,68,617)],[(71,30,364),(105,76,425),(134,78,496),(130,69,564),(115,77,590)],[(50,54,364),(86,97,419),(116,95,478),(108,94,510),(107,95,502)],[(29,68,364),(49,105,436),(67,106,492),(60,110,547),(50,119,585)],[(0,75,364),(0,106,417),(0,118,490),(0,123,562),(0,122,652)]]
def cape(f,d):
 for s,side in ((1,'Left'),(-1,'Right')):
  def lower(u,v):
   a=[interp([(i/4,*q)for i,q in enumerate(row)],v)for row in SEAMS]
   x,y,t=interp([(j/7,*q)for j,q in enumerate(a)],u);fit=ease((t-347)/98)
   return p(s*x*(1+.20*fit),y*(1+.21*fit),t)
  n=12 if d==40 else 7;levels=5 if d==40 else 2
  rows=[[lower(j/n,i/levels)for j in range(n+1)]for i in range(levels+1)]
  f.grid('Split russet cloak '+side,'Split russet cloak with side points',rows,lambda i,j:rgb(RED if i<levels-1 else HEM))
  if s==1:
   # Cross-seam back motif, projected onto both halves independently.
   def ash(x,z):
    a=proj(rows,1-.115*abs(x),.31+.64*z-.06*abs(x));a.x*=1 if x>=0 else -1;a.y+=3.8*U;return a
   tree(f,'Pale ash','Pale ash tree on centre back',ash,2.4,d)
  n=10 if d==40 else 5
  def mantle(u,v):
   a=.424+2.35*u;w=77+96*v**.73+8*sin(v*pi)+8*math.exp(-((v-.855)/.17)**2)
   t=186+v*(169+125*max(0,sin(a-.21))**8+49*max(0,-cos(a))**4);h=67+50*v**.76
   return p(s*w*sin(a)**.74,-h*math.copysign(abs(cos(a))**.61,cos(a))-max(0,-cos(a))**3*37*v,t)
  f.grid(side+' lower mantle',side+' lower mantle',[[mantle(j/n,i/(3 if d==40 else 2))for j in range(n+1)]for i in range(4 if d==40 else 3)],lambda i,j:rgb('913922' if i!=2 else HEM))
  def yoke(u,v):
   a=.607+v*.025+(pi-.607-.025*v)*u;w=88+76*v**.64;h=75+39*v
   return p(s*w*sin(a),-h*cos(a)+29*min(0,cos(a))**3,180+v*(74+81*sin(a)**6+18*max(0,-cos(a))**4))
  k=10 if d==40 else 6;l=4 if d==40 else 2
  rows=[[yoke(j/k,i/l)for j in range(k+1)]for i in range(l+1)]
  f.grid(side+' embroidered shoulder cape',side+' embroidered shoulder cape',rows,lambda i,j:rgb('ae4826' if i!=l-1 else 'a44225'))
  def paint(u,v):
   a=proj(rows,u,v);theta=.607+2.5*u;return a+Vector((s*sin(theta),-cos(theta),0))*U*3
  for a,w in ((.153,.125),(.49,.117)) if d==40 else ((.33,.23),):
   tree(f,side+' shoulder twig',side+' embroidered shoulder cape',lambda x,z:paint(a+w*x,.21+.736*z),1.8,d)
def pack(f,d):
 rows=[(241,54,21,0,121),(251,69,32,0,131),(277,70,37,0,134),(314,72,37,0,134),(353,76,38,0,134),(382,78,40,0,135),(399,73,34,0,135),(412,24,15,0,123)] if d==40 else [(241,54,21,0,121),(277,70,37,0,134),(382,78,40,0,135),(412,24,15,0,123)]
 loft(f,'Canvas pack',rows,8 if d==40 else 5,'d5ae80')
 n=8 if d==40 else 4;m=5 if d==40 else 2
 grid=[[p(u*(54+4*v),145+40*min(1,v*3)**.5-12*u*u,239+v*(79-12*abs(u)))for u in [-1+2*j/n for j in range(n+1)]]for v in [i/m for i in range(m+1)]]
 f.grid('Pack flap with tree','Pack flap with tree',grid,rgb('f3cf9d'))
 tree(f,'Pack tree','Pack flap with tree',lambda x,z:proj(grid,.5+.30*x,.26+.68*z)+Vector((0,3*U,0)),2.0,d)
 for s in (-1,1):
  ribbon(f,'Pack straps','Canvas pack',[p(s*43,176,t)for t in (316,350,399,445)],5*U,rgb(LEATHER))
def twig(f,n,pts,r,col):
 # Crossed narrow ribbons keep branches readable from front and profile.
 ps=[p(*q) for q in pts];r=[v*U for v in r]
 ribbon(f,n,n,ps,r,rgb(col))
 rows=[[v+Vector((-w,0,0)),v+Vector((w,0,0))]for v,w in zip(ps,r)]
 if len(ps)>1:f.grid(n+' cross',n,rows,rgb(col))
def boots(f,d):
 for si,side in ((1,'Left'),(-1,'Right')):
  n=side+' laced boot'
  rs=[(817,27,29,si*60,1),(852,25,28,si*60,0),(875,26,32,si*60,-4),(890,29,62,si*66,-35),(907,31,66,si*67,-36),(926,31,66,si*67,-36)] if d==40 else [(817,27,29,si*60,1),(875,25,30,si*60,-4),(890,29,63,si*66,-35),(926,31,66,si*67,-36)]
  k=10 if d==40 else 4
  f.grid(n,n,[[p(x+w*sin(tau*j/k),y-h*cos(tau*j/k),t)for j in range(k)]for t,w,h,x,y in rs],lambda i,j:rgb('33251e' if i==len(rs)-2 else LEATHER),True,True)
def mid_shells(f):
 boots(f,40)
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' crossed puttees'
  f.grid(n,n,[[p(s*60+(w+1)*sin(tau*j/9),1-(h+1)*cos(tau*j/9),t+4*sin(tau*j/9+i*.6))for j in range(9)]for i,(t,w,h) in enumerate([(714,28,30),(738,27,30),(775,24,26),(807,26,28),(830,27,29)])],lambda i,j:rgb('514033' if (i+j)%3 else '674733'),True,True)
def far_shells(f):
 boots(f,120)
 for si in (-1,1):
  f.make('Amber gaze','Amber eyes and painted cheek branches',[p(si*9,-47,84),p(si*28,-46,82),p(si*25,-48,91),p(si*10,-49,92)],[(0,1,2,3)],rgb('b48236'))
  f.make('Cheek branch','Amber eyes and painted cheek branches',[p(si*15,-47,102),p(si*30,-44,98),p(si*29,-44,103),p(si*17,-47,104)],[(0,1,2,3)],rgb(CREAM))
 loft(f,'Neck and face',[(36,22,28,0,2),(58,38,44,0,1),(89,39,48,0,-1),(119,32,41,0,-8),(140,15,22,0,-22),(179,30,30,0,0)],5,SKIN)
 # Swept cap is recessed at the front to leave eyes and face.
 loft(f,'Centre parted hair',[(45,9,13,0,1),(58,38,40,0,15),(124,44,31,0,34),(164,61,40,0,35),(186,65,41,0,33)],5,HAIR)
 loft(f,'Quilted undercoat',[(188,68,48,0,0),(244,75,71,0,-8),(318,67,57,0,-3),(383,86,67,0,0)],4,LEATHER)
 loft(f,'Work trousers and fly',[(337,77,62,0,2),(508,67,61,0,7)],4,PANTS)
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' living antler'
  for pts,r in [([(23,-35,72),(44,-29,51),(58,13,35),(81,67,32)],[5.9,4.8,3.1,.6]), ([(33,-40,64),(48,-47,42),(49,-38,26)],[4.5,2.8,.4]), ([(46,-29,51),(69,-8,47),(77,5,44)],[3.3,1.8,.6]), ([(54,5,38),(40,22,25)],[2.7,.5]), ([(66,33,31),(66,47,18)],[2.3,.5])]:
   twig(f,n,[(s*x,y,t)for x,y,t in pts],r,WOOD)
  n=side+' autumn foliage'
  for (x,y,t),(a,b,c) in [((79,63,32),(89,86,20)),((74,56,31),(79,73,50)),((67,-10,46),(83,-12,37)),((47,-42,33),(52,-48,14)),((48,-40,32),(37,-45,10)),((66,44,20),(76,55,11))]:
   q=p(s*x,y,t);z=p(s*a,b,c);md=(q+z)*.5;wd=Vector((s*4,2,0))*U
   f.make(n,n,[q,md+wd,z,md-wd],[(0,1,2,3)],rgb('e2721c'))
  n='Silver front plaits'
  # Flat broad, shaded plait ribbons with shifted left/right tassels.
  pts=[p(s*40,-10,111),p(s*46,-63,170),p(s*48,-106,238),p(s*51,-97,301-s*7),p(s*55,-95,374-s*7)]
  ribbon(f,n,n,pts,[8*U,9*U,10*U,9*U,5*U],rgb(HAIR))
  n=side+' long tabard';rows=[[p(s*(6+10*v+(36+22*v)*u),-62-23*sin(v*pi*.66)+26*u*u,353+(128+(55 if s==1 else 0)-17*u*s)*v)for u in (0,1)]for v in (0,.5,1)]
  f.grid(n,n,rows,rgb('d5ae80'))
  n=side+' sleeve and glove'
  loft(f,n,[(203,16,19,s*63,1),(302,27,34,s*100,-7),(393,29,28,s*130,-51),(482,18,18,s*136,-64),(536,10,10,s*135,-72)],4,'865c3a')
  n=side+' voluminous trouser leg'
  loft(f,n,[(393,35,49,s*45,3),(488,45,57,s*59,6),(657,54,55,s*63,-3),(732,26,30,s*65,1)],4,PANTS)
  loft(f,side+' crossed puttees',[(714,28,30,s*60,1),(774,24,26,s*60,1),(830,27,29,s*60,1)],4,'674733')
  ribbon(f,'Harness shoulder','Gold rescue harness',[p(s*x,y,t)for x,y,t in [(4,-92,256),(37,-87,215),(66,-59,187),(74,-5,174),(67,49,188),(57,119,266)]],8*U,rgb('d99330'))
 loft(f,'Cinched belt and gold ties',[(344,76,69,0,0),(371,81,72,0,0)],5,'674733')
 ribbon(f,'Harness central','Gold rescue harness',[p(0,-93,249),p(0,-94,272),p(0,-82,303),p(0,-75,337)],10*U,rgb('d99330'))
 ribbon(f,'Gold waist tie','Cinched belt and gold ties',[p(-2,-78,363),p(-2,-94,380),p(1,-106,564)],6*U,rgb('d99330'))
 loft(f,'Folded front opening hood',[(167,76,75,0,8),(196,94,98,0,8),(218,77,76,0,8)],6,HEM)
 ribbon(f,'Silver nape plait','Silver nape plait',[p(0,69,100),p(0,76,133),p(1,93,160),p(1,112,195),p(0,97,234)],9*U,rgb(HAIR))
 n='Berry stems'
 for pts,r in [([(-48,126,287),(-68,142,201),(-90,161,134)],[5,4,.9]),([(-65,139,213),(-97,178,160),(-112,186,147)],[3.6,1.9,.6]),([(-66,139,204),(-64,138,152)],[2.7,.8])]:
  twig(f,n,pts,r,WOOD)
 for x,y,t in [(-93,174,166),(-103,181,155),(-61,137,171),(-83,163,148)]:
  f.make('Berry globes',n,[p(x-4,y,t),p(x,y,t-4),p(x+4,y,t),p(x,y,t+4)],[(0,1,2,3)],rgb('b94221'))
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts

 cape(f,d);pack(f,d)
 if d==120:far_shells(f)
 else:mid_shells(f)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep original sections unless a closed shell was reconstructed; omit small decorative fragments only.
    components(o,limit=.008 if d==120 and n!='Amber eyes and painted cheek branches' else .002)
    reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'911 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'911.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
