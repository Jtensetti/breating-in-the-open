"""521 Night Camp. Individual cuts retain broad curled horns, three silver plaits,
layered sheepskin overlap, gold clasp groups, embroidered sunset and riding boots.
Use the approved imported source, not a generic Hornfolk skin."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
from math import sin,cos,tau,pi
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,normalize
from copy_lod_clips import copy_clips
from m521 import profile,U
NEAR=ROOT/'rigged/521.glb';EXPECTED='ace0bd784891b3dd9fc19b9640a28bfb0279a6d08dc2514d7bb770082ec67305'
U*=1000
def p(x,y,z):return Vector((x*U,y*U,(919-z)*U))
MID={'Brown belt and mountain buckle':190,'Centre part and swept hair':260,'Eyes and cheek markings':105,
'Fleece collar':168,'Gold sunset and embroidered peaks':350,'Golden swing clasps':100,'Jaw and neck':300,
'Lips and expression lines':32,'Rear plait and silver clasp':240,'Silver drop earrings':42,'Standing undercollar':95,'Wine coat':230,'Woven petticoat':210}
FAR={'Brown belt and mountain buckle':0,'Centre part and swept hair':0,'Eyes and cheek markings':10,
'Fleece collar':0,'Gold sunset and embroidered peaks':0,'Golden swing clasps':0,'Jaw and neck':50,
'Lips and expression lines':4,'Rear plait and silver clasp':0,'Silver drop earrings':0,'Standing undercollar':10,'Wine coat':36,'Woven petticoat':22}
for side in ('Left','Right'):
 for sec,k,l in [('broad sleeve',220,36),('hand',100,20),('long coat panel',435,68),('ochre facing and fleece',260,0),
 ('ridged horn',200,0),('riding boot',205,0),('temple plait',200,0)]:
  MID[side+' '+sec]=k;FAR[side+' '+sec]=l
for n in MID:MID[n]=max(12,round(MID[n]*.89))
GOLD=(.72,.35,.045);SILVER=(.65,.58,.47);CREAM=(.83,.62,.40);BONE=(.63,.40,.22);HORN=(.39,.21,.10)
HAIR=(.45,.38,.31);HAIR_L=(.70,.62,.51);WINE=(.14,.022,.035);BERRY=(.31,.044,.035)
def horn(f,s):
 n=('Left' if s>0 else 'Right')+' ridged horn'
 guide=profile([(0,38,-8,38,19),(.17,58,8,31,20),(.32,72,37,35,18),
 (.48,76,62,57,15.5),(.63,74,60,82,12.5),(.76,68,42,94,10),(.87,61,24,90,7.5),(1,58,18,70,1.01)])
 def center(t):x,y,z,*_=guide(t);return Vector((s*x,y,z))
 rr=[]
 for t in (0,.23,.49,.76,1):
  c=center(t);axis=(center(min(1,t+.015))-center(max(0,t-.015))).normalized()
  yy=axis.cross(Vector((.38*s,-1,.09))).normalized();zz=axis.cross(yy)
  w=guide(t)[3]
  rr.append([p(*(c+w*(yy*sin(j*tau/4)+zz*cos(j*tau/4)))) for j in range(4)])
 f.grid(n,n,rr,lambda i,j:BONE if i%2 else HORN,True,True)
def braid(f,s):
 n=('Left' if s>0 else 'Right')+' temple plait' if s else 'Rear plait and silver clasp'
 # Plait profiles from the plate, including the accepted fitted offsets.
 guide=profile([(0,41*s,7,90,10),(.22,s*48,-32,122,16),(.5,64*s,-74,166,15),(.8,74*s,-92,207,14),(1,78*s,-97,236,10)]) if s else profile([(0,0,57,38,18),(.19,0,71,90,37),(.34,0,96,142,36),(.58,0,110,210,29),(.76,0,111,276,19),(.9,0,105,318,15),(1,0,105,349,12)])
 from finish_forge_women import ease
 def point(t):
  x,y,z,r,*_=guide(t)
  if s:y-=10*ease((789-(919-z))/91);x*=1+.04*ease((789-(919-z))/91)
  else:y+=13*ease((836-(919-z))/100);z-=12*ease((778-(919-z))/248)
  return Vector((x,y,z)),r
 rr=[]
 for i,t in enumerate((0,.33,.68,1,1.14) if s else (0,.22,.52,.78,1,1.15)):
  c,r=point(min(1,t));axis=(point(min(1,t+.02))[0]-point(max(0,min(.98,t-.02)))[0]).normalized()
  if t>1:c.z+=(36 if s else 56);r*=.17
  yy=axis.cross(Vector((0,1,0))).normalized();zz=axis.cross(yy)
  # Four-sided structural plait envelopes, alternating lighter segments, clasp before tail.
  rr.append([p(*(c+r*.76*(yy*sin(j*tau/4+i*.52)+zz*cos(j*tau/4+i*.52)))) for j in range(4)])
 f.grid(n,n,rr,lambda i,j:SILVER if i==len(rr)-2 else (HAIR_L if (i+j)%3 else HAIR),True,True)
def clasps(f):
 n='Golden swing clasps'
 # Gold oblique groups and the distinctive three clasp count; keep endpoints within approved centroid ranges.
 for i,(x,y,z) in enumerate([(0,-108,256),(0,-110,300),(-1,-93,344)]):
  f.make(n+str(i),n,[p(x-42,y,z+13),p(x+40,y+2,z-13),p(x+45,y+1,z-8),p(x-42,y,z+19)],[(0,1,2,3)],GOLD)
  for s in (-1,1):
   q=Vector((x+s*42,y-1,z-s*13));f.make(n+str(i)+str(s),n,[p(*(q+Vector((7*sin(j*tau/4),0,7*cos(j*tau/4))))) for j in range(4)],[(0,1,2,3)],GOLD)
def emblem(f):
 n='Gold sunset and embroidered peaks'
 # Exact near hem pattern coords and fitted rear-panel offset. Retain gold sun/rays and mountain ridge, not individual thread.
 from finish_forge_women import ease
 hip=profile([(354,82,69,0),(380,94,78,1),(417,121,109,3),(473,141,127,7),(557,162,134,9),(642,181,141,12),(746,197,158,15),(849,208,171,17),(897,212,176,17)])
 def q(x,t,depth=0):
  w,h,y,*_=hip(t);a=pi-math.asin(x/w);v=(t-354)/543;d=3+depth+v*(3.25*sin(12*a+t*.013)+2.5*sin(7*a+.021*t))
  y+=-(h+d)*cos(a)+5;xx=(w+d)*sin(a);z=919-t;z+=14*ease((256-z)/158)
  return p(xx,y,919-z)
 # half-disk 8 points and seven distinct long tapered sunbeams
 disk=[q(48*cos(j*pi/8),708-48*sin(j*pi/8),4) for j in range(9)]
 f.make(n+' disk',n,disk,[tuple(range(9))],GOLD)
 for k in range(7):
  a=(k-3)*.43;r=(144,190,228,263,228,190,144)[k]
  f.make(n+' ray'+str(k),n,[q(56*sin(a-.09),708-56*cos(a-.09),5),q(r*sin(a),708-r*cos(a),5),q(56*sin(a+.09),708-56*cos(a+.09),5)],[(0,1,2)],GOLD)
 def ridge(x):return 689+min(abs(x)*.89,20+.81*abs(abs(x)-85),31+.78*abs(abs(x)-119))
 xs=(-155,-85,0,85,155)
 f.grid(n+' peaks',n,[[q(x,ridge(x)+z,7) for x in xs] for z in (0,75)],BERRY)
 f.grid(n+' crest',n,[[q(x,ridge(x)+z,8) for x in xs] for z in (-2,2)],GOLD)
def belt(f):
 n='Brown belt and mountain buckle';LEATHER=(.08,.035,.02)
 f.grid(n,n,[[p(w*sin(j*tau/8),-1-h*cos(j*tau/8),t) for j in range(8)] for t,w,h in ((349,94,83),(380,98,86))],LEATHER,True)
 f.make(n+' buckle',n,[p(33*sin(j*tau/8),-96,365+24*cos(j*tau/8)) for j in range(8)],[(0,1,2,3,4,5,6,7)],SILVER)
 # central mountain mark
 f.make(n+' peak',n,[p(-23,-97,370),p(0,-98,351),p(23,-97,370),p(0,-98,364)],[(0,1,3),(1,2,3)],(.20,.17,.13))
def boot(f,s):
 n=('Left' if s>0 else 'Right')+' riding boot';BOOT=(.065,.033,.020)
 rows=[(0,-212,62,47,38),(33,-215,65,57,44),(87,-181,62,49,45),(153,-58,54,45,43),(318,-53,51,43,41),(556,-60,57,51,49)]
 f.grid(n,n,[[(s*((160 if z<=153 else (145 if z==318 else 114))+a*w),y,z) for a,y,w in ((-1,front,wf),(1,front,wf),(1,back,wb),(-1,back,wb))] for z,front,back,wf,wb in rows],
        lambda i,j:BOOT if i!=0 else (.11,.056,.031),True,True)
def hair(f):
 n='Centre part and swept hair';N=6
 rows=[]
 from finish_forge_women import ease
 for t,w,h,y,tilt in [(9,20,24,7,0),(41,47,50,12,11),(82,48,42,21,30)]:
  rows.append([p(w*sin(j*tau/N),y-h*cos(j*tau/N),t-tilt*cos(j*tau/N)-8*ease((919-t-847)/33)) for j in range(N)])
 f.grid(n,n,rows,lambda i,j:HAIR if j%2 else HAIR_L,True,False)
 f.make(n+' crown',n,rows[0],[(0,1,2),(0,2,3),(0,3,4),(0,4,5)],HAIR_L)
def collar(f):
 n='Fleece collar';rr=[]
 for v in (.23,1.0):
  row=[]
  for j in range(9):
   a=.72+(tau-1.44)*j/8;k=cos(a);r=44+89*v-46*v*k*k+3*sin(3*a)*v**2+6
   row.append(p(r*sin(a),-(r*.76+28*v*k*k+8)*k,130+12*k+v*(31+46*k*k)+6*sin(a*4)*v))
  rr.append(row)
 f.grid(n,n,rr,CREAM)
def facing(f,s):
 from finish_forge_women import ease
 n=('Left' if s>0 else 'Right')+' ochre facing and fleece'
 hip=profile([(354,82,69,0),(380,94,78,1),(417,121,109,3),(473,141,127,7),(557,162,134,9),(642,181,141,12),(746,197,158,15),(849,208,171,17),(897,212,176,17)])
 def start(t):return .5+.105*max(0,(t-500)/340)+.061*sin((t-347)/86)
 def point(a,t,d):
  w,h,y,*_=hip(t);v=(t-354)/543;q=d+v*(3.25*sin(12*a+t*.013)+2.5*sin(7*a+.021*t))
  x=(w+q)*sin(a);y=y-(h+q)*cos(a);z=919-t
  if z<551:y*=1+.17*ease((551-z)/119)*ease(-y/105)
  z+=14*ease((256-z)/158)
  return p(x,y,919-z)
 # The cream overlap is the inboard strip and the ochre facing runs immediately outside it.
 rr=[]
 for t in (379,440,523,605,685,753,805):
  w=hip(t)[0];rr.append([point(s*(start(t)+k/w),t,d) for k,d in ((-16,5),(0,12),(13,5),(32,5))])
 
 # Retain right edge displacement relative to the opposite fleece panel.
 for row in rr:
  for v in row:v.y+=s*6
 f.grid(n,n,rr,lambda i,j:CREAM if j<2 else GOLD)
 # The upper lapels continue the cream shoulder field down to buckle.
 rr=[]
 for t,x,y in [(167,68,-53),(228,77,-66),(296,68,-59),(372,65,-60)]:
  rr.append([p(s*(x+k),y+d,t) for k,d in ((-7,-3),(5,-1),(15,3))])
 f.grid(n+' lapel',n,rr,lambda i,j:CREAM if j==0 else GOLD)
 # Broad boot-height cream trim on the sweeping hem.
 n=('Left' if s>0 else 'Right')+' long coat panel'
 rr=[]
 for z in (-3,12):
  row=[]
  for j in range(7):
   a=s*(pi*j/6+(1-j/6)*start(824));t=835-37*cos(a)+6*sin(8*a)+3*cos(5*a)+z
   row.append(point(a,t,5))
  rr.append(row)
 f.grid(n+' hem',n,rr,CREAM)
def cuff(f,s):
 n=('Left' if s>0 else 'Right')+' broad sleeve'
 f.grid(n+' cuff',n,[[p(s*(174+45*sin(j*tau/4)), -23-49*cos(j*tau/4),t) for j in range(4)] for t in (427,446)],CREAM,True)
def tabard(f):
 n='Woven petticoat'
 # Broad central maroon rectangle in the open coat; exact fitted inner profile.
 rr=[]
 for t,w,h,y in [(380,78,72,0),(510,119,108,6),(610,128,118,8),(713,131,119,9)]:
  rr.append([p(x*.84,(y-h*math.sqrt(1-(x/w)**2)-5)*.84,t) for x in (-32,0,32)])
 f.grid(n+' tabard',n,rr,lambda i,j:BERRY if j%2 else (.25,.032,.025))
def remove_small(ob,keep_diag,boxes=False):
 # Preserve the authored structural cases, particularly their thick cuboid gussets;
 # remove narrow decorative pins and stitches. A 12-triangle gusset is identifiable
 # by its closed corner graph and large spatial extent.
 bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000015)
 unseen=set(bm.verts);groups=[]
 while unseen:
  q=[unseen.pop()]
  for v in q:
   for e in v.link_edges:
    u=e.other_vert(v)
    if u in unseen:unseen.remove(u);q.append(u)
  dx=Vector(tuple(max(v.co[k] for v in q)-min(v.co[k] for v in q) for k in range(3)))
  groups.append((q,dx.length))
 if boxes:
  valid=[g for g in groups if len(g[0])==8 and g[1]>.10]
  if not valid:valid=[max(groups,key=lambda g:g[1])]
 else:valid=[g for g in groups if g[1]>=keep_diag] or [max(groups,key=lambda g:g[1])]
 retain={v for g,d in valid for v in g}
 bmesh.ops.delete(bm,geom=[v for v in bm.verts if v not in retain],context='VERTS')
 bm.to_mesh(ob.data);bm.free();ob.data.update();ob.data.calc_loop_triangles()
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30
 bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts
 if d==120:
  clasps(f);emblem(f);braid(f,0);belt(f);hair(f);collar(f);tabard(f)
  for s in (-1,1):horn(f,s);braid(f,s);boot(f,s);facing(f,s);cuff(f,s)
 for o in old:
  n=o.name;cap=(MID if d==40 else FAR)[n]
  if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
  # Preserve broad fleece edges, separate skirt returns and ornaments over tiny detached stitches.
  if n.endswith(('long coat panel','ochre facing and fleece')) or n in ('Fleece collar','Gold sunset and embroidered peaks'):
   remove_small(o,.035 if d==120 else .008)
  elif n in ('Centre part and swept hair','Jaw and neck','Brown belt and mountain buckle') or n.endswith(('hand','riding boot','broad sleeve')):
   remove_small(o,.025 if d==120 else .009)
  else:components(o,limit=.014 if d==120 else .004)
  reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
  n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
  if n.endswith('riding boot'):
   inv=o.matrix_world.inverted()
   bottom=min((o.matrix_world@v.co).z for v in o.data.vertices)
   for v in o.data.vertices:
    q=o.matrix_world@v.co;q.z-=bottom;v.co=inv@q
  o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
  for q in o.data.polygons:q.material_index=0
  o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'521 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
  if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'521.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
