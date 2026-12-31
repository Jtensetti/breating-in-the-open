"""V113 Rail Breaker: fitted curled horns, three beard plaits, diagonal vest stripe bands and separate wrist bearings."""
from pathlib import Path
import sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart
from lod_112 import components,reduce,normalize
from lod_V105 import rgb
from copy_lod_clips import copy_clips,read,write
from math import sin,cos,tau,pi
NEAR=ROOT/'rigged/V113.glb';EXPECTED='321d8bb7c3402d9fe0f375b06df11f49831b3b00e738ca2f1bb189c059314e9d';U=1912/910
def p(x,y,z):return Vector((x*U,y*U,z*U))
MID={'Eyes and bridge':185,'Head':310,'Jaw whiskers':155,'Long central plait':190,'Mouth and whiskers':80,'Nape':90,'Scalp flecks':38,'Striped work vest':460,'Trouser seat':135,'Web belt':65}
FAR={'Eyes and bridge':20,'Head':64,'Jaw whiskers':30,'Long central plait':0,'Mouth and whiskers':10,'Nape':16,'Scalp flecks':0,'Striped work vest':0,'Trouser seat':36,'Web belt':0}
for side in ('Left','Right'):
 for n,mid,far in [('arm',210,44),('arm flecks',22,0),('battery pocket',68,0),('cuff',114,28),('ear',60,10),('gauntlet scales',55,0),('hand',102,0),('horn',180,0),('knee guard',104,0),('leg',245,0),('shoe',80,0),('side plait',120,0),('toe cap',42,0),('vest buttons',20,0),('wrist pivot',90,0)]:MID[side+' '+n]=mid;FAR[side+' '+n]=far

def tube(f,n,pts,radii,k,cols):
 prior=None;basis=None;rows=[]
 for i,pt in enumerate(pts):
  t=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
  if prior is None:basis=t.cross(Vector((1,0,0)) if abs(t.x)<.8 else Vector((0,1,0))).normalized()
  else:basis=prior.rotation_difference(t)@basis
  b=t.cross(basis).normalized();prior=t
  rows.append([pt+radii[i]*(basis*cos(tau*j/k)+b*sin(tau*j/k))for j in range(k)])
 f.grid(n,n,rows,cols,True,True)
def rebuild(f):
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' horn';ts=[0,.14,.28,.42,.56,.7,.84,1]
  def h(t):
   a=-.51+5.1*t;r=54-32*t;x=39+46*(sin(pi*t*.84)+.22*sin(pi*t)**2);return p(s*x,18+r*sin(a)-23*t**3,838+r*cos(a))
  tube(f,n,[h(t)for t in ts],[23*(1-.49*t)*max(.06,min(1,(1-t)*7))*U for t in ts],4,lambda i,j:rgb('74513c' if i%2 else '583620'))
  n=side+' side plait';start=Vector((s*33,-29,815));end=Vector((s*62,-102,691));ts=[0,.42,.50,.65,1]
  tube(f,n,[p(*(start.lerp(end,t)+Vector((0,-7*sin(pi*t),0))))for t in ts],[(17*(1-.45*t)*max(.072,min(1,5*(1-t))))*U for t in ts],3,lambda i,j:rgb('b77c48' if i in (1,3) else 'eee1c6'))
  n=side+' battery pocket';x=s*125
  f.grid(n,n,[[p(x+w*xx,-24+h*yy,z)for xx,yy in ((-1,-1),(1,-1),(1,1),(-1,1))]for z,w,h in ((339,19,28),(433,24,39))],rgb('705236' if s>0 else '30272a'),True,True)
  n=side+' wrist pivot';f.grid(n,n,[[p(s*x,-27+19*sin(tau*j/6),470+19*cos(tau*j/6))for j in range(6)]for x in (216,242)],lambda i,j:rgb('a58d76' if j%2 else '5d5250'),True,True)
  n=side+' hand'
  # The palm is one island in the source and each finger another. A hull
  # of the biggest island alone amputates the fingers, so cover the full
  # curl, from steel wrist to knuckle and the backwards-turning mitt tip.
  def at(u,v,z):
   return p(s*(197+1.28*(.84*u-.54*v)),-27+1.28*(.54*u+.84*v),470+1.28*z)
  rows=[(0,0,4,19,17),(0,0,-38,24,14),(0,8,-83,18,6)]
  f.grid(n,n,[[at(x+a*w,y+b*h,z)for a,b in ((-.85,-.8),(.85,-.8),(.85,.8),(-.85,.8))]for x,y,z,w,h in rows],rgb('514744'),True,True)
  # A separate thumb tip keeps the silhouette readable in the side lift.
  f.make(n+' thumb',n,[at(-9,-7,-13),at(-15,8,-17),at(-28,10,-54),at(-22,-7,-32)],
         [(0,1,2),(0,2,3),(1,3,2),(0,3,1)],rgb('514744'),True)
  n=side+' gauntlet scales'
  f.make(n,n,[at(-14,-18,-9),at(22,-18,-9),at(23,-15,-40),at(-15,-15,-41)],[(0,1,2,3)if s>0 else(3,2,1,0)],rgb('d69b34' if s>0 else 'a58d76'))
  # Retain both baggy trouser contours and compression under the knee straps.
  n=side+' leg'
  rows=[(91,41,46,95,0),(148,84,78,94,-8),(228,54,59,92,-11),(267,58,68,91,-12),(311,80,85,85,-2),(464,61,73,55,0)]
  f.grid(n,n,[[p(s*x+w*sin(tau*j/4),y-h*cos(tau*j/4),z)for j in range(4)]for z,w,h,x,y in rows],rgb('30272a'),True,True)
  n=side+' shoe';rows=[(0,45,88,-26),(30,48,88,-26),(70,42,63,-13),(121,36,37,0)]
  f.grid(n,n,[[p(s*95+w*sin(tau*j/4)+s*14*max(0,cos(tau*j/4))**2,y-h*cos(tau*j/4),z)for j in range(4)]for z,w,h,y in rows],lambda i,j:rgb('211918' if i==0 else '49362e'),True,True)
 n='Web belt'
 f.grid(n,n,[[p(w*sin(tau*j/8),-h*cos(tau*j/8),z)for j in range(8)]for z,w,h in ((454,126,106),(487,130,111))],rgb('4e3627'),True,False)
 n='Long central plait';start=Vector((0,-49,805));end=Vector((0,-135,661));ts=[0,.42,.5,.65,1]
 tube(f,n,[p(*(start.lerp(end,t)+Vector((0,-7*sin(pi*t),0))))for t in ts],[(29*(1-.45*t)*max(.072,min(1,5*(1-t))))*U for t in ts],4,lambda i,j:rgb('b77c48' if i in (1,3) else 'eee1c6'))
 # Angular kneecap shell and the rear strap remain visible.
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' knee guard';rim=[(-57,-71,277),(-36,-85,299),(34,-85,300),(59,-70,274),(47,-79,224),(23,-92,196),(-34,-92,202)]
  # Seven boundary points and a shallow raised front centre; a folded fan face.
  pts=[p(s*(91+x),y-6,z)for x,y,z in rim]+[p(s*91,-111,250)]
  f.make(n,n,pts,[(i,(i+1)%7,7)for i in range(7)],rgb('5d5250'))
  f.grid(n+' strap',n,[[p(s*91+w*sin(tau*j/4),-9-h*cos(tau*j/4),z)for j in range(4)]for z,w,h in ((226,61,73),(248,66,81))],rgb('4e3627'),True,False)

def vest(f,d):
 # Individually authored V113 vest. Keep the two cream band boundaries as geometry rings, matching the biased stripe around the belly/back.
 n='Striped work vest';from horn_men import body
 profile=body(0,[(458,111,85,0,2),(481,124,94,0,-12),(505,126,107,0,-21),(538,130,118,0,-25),(566,128,119,0,-25),(611,119,111,0,-17),(643,111,91,0,-8),(677,116,82,0,-6),(714,124,76,0,0),(739,109,66,0,2),(764,80,54,0,5),(787,38,38,0,8)],emit=False)
 rings=[];N=16 if d==40 else 8;angles=[tau*j/N for j in range(N)]
 for z,bias in ((459,0),(468,0),(481,9),(505,25),(542,52),(570,52),(607,52),(626,51),(652,50),(672,34),(691,18),(702,7)) if d==40 else ((459,0),(505,25),(542,52),(570,52),(607,52),(626,51),(652,50),(702,7)):
  # Tuck the lower front edge behind the belt.
  rings.append([p(*profile(a,max(459,z+bias*sin(a)-16*max(0,cos(a))**4),6+2*sin(z*.23)))for a in angles])
 # Compact upper neck region preserves skin and sleeveless edge.
 rings.extend([[p(*profile(a,774-62*max(0,cos(a))**4-32*min(0,cos(a))**4,7))for a in angles],[p(*profile(a,787,1))for a in angles]])
 f.grid(n,n,rings,lambda i,j:rgb('f9dfb1' if i in ((4,7) if d==40 else (2,5)) else '93553c' if i==(12 if d==40 else 8) else 'c8581c'),True,True)
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts
 if d==120:rebuild(f)
 vest(f,d)
 for o in old:
  n=o.name;cap=(MID if d==40 else FAR)[n]
  if not cap or n=='Striped work vest':bpy.data.objects.remove(o,do_unlink=True);continue
  components(o,limit=.005 if d==40 else .009)
  reduce(o,cap);normalize(o)
  if n.endswith(' shoe'):
   for v in o.data.vertices:
    if v.co.z<0:v.co.z=0
  o.data.update();o['source_section']=n;parts.append(o)
 for o in parts:
  n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update();o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Hardware' if n.endswith('wrist pivot') else 'Dyed surfaces'])
  for q in o.data.polygons:q.material_index=0
  o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles)for o in parts);print('LOD',d,total,flush=True)
 if total>(5000 if d==40 else 900):
  for o in parts:
   if o['source_section'].endswith('arm') or (d==40 and o['source_section'].endswith('leg')) or o['source_section'] in ('Head','Nape','Trouser seat'):
    reduce(o,max(12,int(len(o.data.loop_triangles)*(.78 if d==40 else .55))));normalize(o);bounded_uv(o);o.data.calc_loop_triangles()
  total=sum(len(o.data.loop_triangles)for o in parts);print('OPT',d,total,flush=True)
 assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'V113 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()});del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
  if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'V113.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_vertex_color='ACTIVE',export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n['name']:n for n in ng['nodes']}
 for b in lg['nodes']:
  a=nr.get(b['name'],{});q=b.get('rotation');r=a.get('rotation')
  if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b['rotation']=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
