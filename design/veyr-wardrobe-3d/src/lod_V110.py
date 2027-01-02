"""V110 Lift Mechanic. Individually fitted Skeld Watch Knytling distance meshes.
Separate two compressing spring stacks, nine-link spiral tail, red boot toes,
broad green head, two raised goggles and the forward-reaching red tool bag.
"""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector, Matrix
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,normalize,hull
from copy_lod_clips import copy_clips,read,write
from finish_fox import ease,chain
from finish_v110 import U,STROKE,TURNS,WIRE,anchors,spiral
from math import sin,cos,tau,pi,sqrt,exp,copysign
NEAR=ROOT/'rigged/V110.glb';EXPECTED='10dd2c987f918c8d8a709041153a8eea226fc5bc86f2b5efafff8498411cb30b'
MM=1000*U
def p(x,y,z):return Vector((x*MM,y*MM,z*MM))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Belt and keepers':60,'Cross-body webbing':120,'Facial scales and crest':120,'Head and throat':320,'Leather goggle harness':110,'Left forearm and digits':230,'Left shoulder and elbow':185,'Overalls and brass zip':280,'Prehensile tail':0,'Right hand':210,'Rolled sleeve':220,'Shoulder yoke and pockets':130,'Smile and eyes':310,'Storm collar and neckerchief':140,'Twin inspection lenses':210,'Vent':66,'Vermilion tool satchel':190}
FAR={'Belt and keepers':14,'Cross-body webbing':0,'Facial scales and crest':0,'Head and throat':0,'Leather goggle harness':28,'Left forearm and digits':0,'Left shoulder and elbow':0,'Overalls and brass zip':58,'Prehensile tail':0,'Right hand':18,'Rolled sleeve':0,'Shoulder yoke and pockets':0,'Smile and eyes':0,'Storm collar and neckerchief':28,'Twin inspection lenses':0,'Vent':12,'Vermilion tool satchel':0}
for side in ('Left','Right'):
 for sec,mid,far in [('high strap',80,12),('low strap',80,12),('lower stop',44,0),('upper stop',44,0),('piston',0,0),('return spring',0,0),('red toe boot',230,0),('trouser leg',190,44)]:
  MID[side+' '+sec]=mid;FAR[side+' '+sec]=far

def tube(f,n,source,pts,radii,k,cols,weights=None):
 rows=[];prior=None;basis=None
 for i,pt in enumerate(pts):
  t=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
  if prior is None:
   ref=Vector((1,0,0)) if abs(t.x)<.8 else Vector((0,1,0));basis=t.cross(ref).normalized()
  else:basis=prior.rotation_difference(t)@basis
  a=basis;b=t.cross(a).normalized();prior=t
  rows.append([pt+radii[i]*(a*cos(tau*j/k)+b*sin(tau*j/k)) for j in range(k)])
 return f.grid(n,source,rows,cols,True,True,explicit=[w for w in weights for _ in range(k)] if weights else None)

def linkages(f,s,d):
 side,dot=('Left','.L') if s>0 else ('Right','.R')
 a,b=anchors(s);v=b-a;name=side+' return spring'
 steps=25 if d==40 else 20
 ts=[i/steps for i in range(steps+1)]
 centres=[a+v*(.18+.64*t)+Vector((12*cos(tau*TURNS*t),12*sin(tau*TURNS*t),0)) for t in ts]
 if d==40:
  tube(f,name,name,[q*MM for q in centres],[WIRE*MM]*len(centres),4,rgb('e3a949'),[{'shock'+dot:1}]*len(centres))
 else:
  # A continuous radial ribbon remains attached to the same axial shortening bone.
  # Four helix segments per turn keep the inside radius outside the cast piston.
  for axis in (0,):
   rows=[]
   for q,t in zip(centres,ts):
    u=Vector((cos(tau*TURNS*t),sin(tau*TURNS*t),0)) if axis==0 else Vector((0,0,1))
    rows.append([(q-WIRE*u)*MM,(q+WIRE*u)*MM])
   f.grid(name+' web '+str(axis),name,rows,rgb('e3a949'),explicit=[{'shock'+dot:1} for _ in range(2*len(rows))])
 name=side+' piston'
 # At both tiers a four/six-sided axial rod preserves true endpoints; mid also contains guide rails.
 tube(f,name,name,[a*MM,b*MM],[5*MM]*2,6 if d==40 else 4,rgb('463e3b'),[{'shock'+dot:1}]*2)
 if d==40:
  for sign in (-1,1):
   off=Vector((0,sign*18,0))
   tube(f,name+' rail '+str(sign),name,[(a+off+v*.095)*MM,(b+off-v*.095)*MM],[2*MM]*2,4,rgb('c4b39b'),[{'shock'+dot:1}]*2)
 if d==120:
  for name,k,q,sign in [(side+' lower stop','capA',a,1),(side+' upper stop','capB',b,-1)]:
   tube(f,name,name,[q*MM,(q+Vector((0,0,12*sign)))*MM],[21*MM]*2,4,rgb('c4b39b'),[{k+dot:1}]*2)

def tail(f,d):
 route=spiral()
 radii=[25,24,22,19,17]+[16.6*exp(-i*.019) for i in range(88)]
 ids=[0,1,2,3,4,6,9,13,17,21,25,29,33,37,41,46,51,56,61,66,72,78,84,92] if d==40 else [0,2,4,11,19,27,35,44,55,66,78,92]
 knots=[0,2,4,9,16,24,35,48,66,92];links=['tail','curl']+['curl_%02d'%i for i in range(2,9)]
 axes=[];bases=[]
 for i,q in enumerate(route):
  a=(route[min(i+1,len(route)-1)]-route[max(i-1,0)]).normalized();axes.append(a)
  u=a.cross(Vector((1,0,0))).normalized() if i==0 else axes[i-1].rotation_difference(a)@bases[-1]
  bases.append(u)
 n=6 if d==40 else 3
 rows=[];ws=[]
 for i in ids:
  q=route[i];u=bases[i];v=axes[i].cross(u);r=radii[i]
  rows.append([(q+r*(u*cos(tau*j/n)+v*sin(tau*j/n)))*MM for j in range(n)])
  k=next(k for k in range(9) if i<=knots[k+1]);ww=chain(links,k+(i-knots[k])/(knots[k+1]-knots[k])-.38)
  ws.extend([ww]*n)
 f.grid('Prehensile tail','Prehensile tail',rows,lambda i,j:rgb('779851' if j%2==0 else '94ac58'),True,True,explicit=ws)

def boot(f,s):
 name=('Left' if s>0 else 'Right')+' red toe boot'
 # Low-spoke shell, preserving heel/toe length, flat tread and red front reinforcement.
 rows=[(0,72,112,-34),(35,73,116,-34),(85,60,95,-25),(149,55,57,0)]
 n=6
 def pt(z,w,h,y,a):
  x=w*copysign(abs(sin(a))**.62,sin(a));y=y-h*copysign(abs(cos(a))**.62,cos(a))
  r=Matrix.Rotation(s*.123,3,'Z')@Vector((x,y,z))+Vector((s*87,1,0))
  return r*MM
 rr=[[pt(z,w,h,y,tau*j/n) for j in range(n)] for z,w,h,y in rows]
 def dye(i,j):return rgb('30282a' if i==0 else 'ad3726' if i==1 and j in (0,n-1) else '73543a' if i==3 else '413332')
 f.grid(name,name,rr,dye,True,True)

def webbing(f):
 n='Cross-body webbing'
 for part,coords in [('front',[(-92,-156,398),(-51,-127,476),(23,-104,533),(106,-55,612),(115,7,626)]),('back',[(110,23,620),(49,72,577),(-16,108,512),(-111,94,434)])]:
  ribbon(f,n+' '+part,n,[p(*x) for x in coords],8.3*MM,rgb('88664c'))

def head(f):
 n='Head and throat'
 # Continuous six-spoke sculpt through throat, cream chin, full muzzle,
 # cheeks and broad crown. Decimation of separate skull and ring detail
 # previously removed the visible face at this budget.
 rows=[(592,55,49,49),(650,54,87,38),(688,116,149,99),(731,109,124,109),(801,90,84,90),(847,21,18,20)]
 nsp=6
 def pt(z,w,front,back,a):
  u=cos(a);v=sin(a)
  return p(w*v*1.10,-front*u if u>=0 else -back*u,z)
 coords=[[pt(z,w,front,back,tau*j/nsp)for j in range(nsp)]for z,w,front,back in rows]
 def dye(i,j):return rgb('e6c690' if i in (0,1) else 'd7c579' if i==2 and j in (0,nsp-1) else '538661' if j in (2,3) else '779851')
 f.grid(n,n,coords,dye,True,True)
def face(f):
 n='Smile and eyes'
 for s in (-1,1):
  q=Vector((s*63,-92,746));e=Matrix.Rotation(s*.56,3,'Z')
  def t(x,y,z):return (q+e@Vector((s*x,y,z)))*MM
  k=4
  vv=[t(0,1,0)]+[t(27*cos(j*tau/k),-12,25*sin(j*tau/k)) for j in range(k)]
  vv += [t(-4+11*cos(j*tau/k),-25,14*sin(j*tau/k)) for j in range(k)]+[t(-6,-29,0)]
  ff=[(0,1+(j+1)%k,1+j) for j in range(k)]
  ff.extend((1+j,1+(j+1)%k,1+k+(j+1)%k,1+k+j) for j in range(k))
  ff.extend((1+k+j,1+k+(j+1)%k,1+2*k) for j in range(k))
  f.make(n+str(s),n,vv,ff,lambda i:rgb('74984b' if i<k else 'e5a21a' if i<2*k else '4b2a1c'),True)
 f.grid(n+' lip',n,[[p(x,y,z+h) for h in (-1.6,1.6)] for x,y,z in [(-96,-105,707),(-51,-136,701),(0,-152,701),(51,-136,701),(96,-105,707)]],rgb('563221'))
 n='Twin inspection lenses'
 for s in (-1,1):
  r=Matrix.Rotation(s*.60,3,'Z')@Matrix.Rotation(-.83,3,'X')
  q=Vector((s*51,-62,818))
  def t(x,y,z):return(q+r@Vector((x,y,z)))*MM
  k=4
  rr=[[t(w*cos(tau*j/k),y,w*sin(tau*j/k)) for j in range(k)]for y,w in [(4,44),(-27,37)]]
  f.grid(n+str(s),n,rr,rgb('917253'),True,True)
  f.make(n+' lens'+str(s),n,[t(0,-31,0)]+[t(28*cos(tau*j/k),-31,28*sin(tau*j/k)) for j in range(k)],[(0,1+j,1+(j+1)%k) for j in range(k)],rgb('41556a'))
 n='Facial scales and crest'
 for x,y,z,r in [(0,2,849,13),(-38,6,842,11),(38,6,842,11)]:
  f.make(n+str(x),n,[p(x-r,y,z),p(x+r,y,z),p(x,y+r,z),p(x,y,z+r*1.22)],[(0,1,2),(0,3,1),(1,3,2),(2,3,0)],rgb('dbb766'),True)
def far_tailoring(f):
 # The work sleeves are intentionally asymmetric. Curved original rolled
 # cloth sleeve and plated left arm become separate low-spoke fitted volumes.
 n='Rolled sleeve'
 rows=[(409,43,49,-177,-10),(460,45,51,-167,1),(520,47,51,-142,4),(589,38,49,-119,3),(602,25,27,-119,3)]
 f.grid(n,n,[[p(x+w*sin(tau*j/4),y-h*cos(tau*j/4),z)for j in range(4)]for z,w,h,x,y in rows],lambda i,j:rgb('9e8d73' if i==0 else '303950'),True,True)
 n='Left shoulder and elbow'
 # Shoulder cap and upper segmented aluminium enclosure are a joined faceted profile.
 rows=[(448,18,24,162,-3),(480,31,34,160,-3),(544,42,45,136,0),(587,39,42,130,0),(615,16,24,117,0)]
 f.grid(n,n,[[p(x+w*sin(tau*j/4),y-h*cos(tau*j/4),z)for j in range(4)]for z,w,h,x,y in rows],lambda i,j:rgb('928577' if i%2 else 'c4b39b'),True,True)
 n='Left forearm and digits'
 rows=[(285,14,12,181,-45),(337,27,20,184,-32),(383,26,27,184,-33),(430,32,31,170,-9),(470,22,25,160,-3)]
 f.grid(n,n,[[p(x+w*sin(tau*j/4),y-h*cos(tau*j/4),z)for j in range(4)]for z,w,h,x,y in rows],lambda i,j:rgb('c4b39b' if i%2==0 else '928577'),True,True)
 n='Shoulder yoke and pockets'
 # Triangular contrasting back yoke and front cargo pocket flaps, instead
 # of detached low-area stitch fragments. Matches the approved navy coveralls.
 f.make(n+' yoke',n,[p(-93,70,494),p(75,84,494),p(113,44,584),p(12,75,613)],[(0,1,2),(0,2,3)],rgb('9e8d73'))
 for x,y,z in [(-63,-94,523),(111,-70,367),(-107,-77,288)]:
  f.make(n+' patch'+str(x),n,[p(x-24,y,z),p(x+24,y,z),p(x+23,y,z+22),p(x-24,y,z+22)],[(0,1,2,3)],rgb('9e8d73'))
 n='Vermilion tool satchel'
 rows=[(372,48,30,-66,-156),(398,72,48,-61,-157),(476,74,45,-58,-154),(503,63,29,-63,-147)]
 f.grid(n,n,[[p(x+w*xx,y+h*yy,z)for xx,yy in ((-.95,-.85),(.85,-.85),(.85,.85),(-.95,.85))]for z,w,h,x,y in rows],
 lambda i,j:rgb('ad3726' if i<2 else 'd55232'),True,True)
 # Front-facing clasp. Remains on same satchel joint.
 f.make(n+' clasp',n,[p(-72,-201,418),p(-50,-201,418),p(-50,-201,436),p(-72,-201,436)],[(0,1,2,3)],rgb('c38841'))
def rebuild(f,d):
 for s in (-1,1):
  linkages(f,s,d)
  if d==120:boot(f,s)
 tail(f,d)
 if d==120:webbing(f);head(f);face(f);far_tailoring(f)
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
    components(o,limit=.006 if d==40 else .009,largest_only=d==120 and n in ('Leather goggle harness','Belt and keepers','Vent'))
    if d==120 and n=='Right hand':hull(o,rig)
    reduce(o,cap);normalize(o)
    if n.endswith('red toe boot'):
        # Keep the original sole-plane vertices; decimation may remove extrema.
        oldfloor=min((o.matrix_world@v.co).z for v in o.data.vertices)
        if abs(oldfloor)>.0000001:
            inv=o.matrix_world.inverted()
            for v in o.data.vertices:
                p=o.matrix_world@v.co
                p.z-=oldfloor*max(0,1-p.z/.02);v.co=inv@p
    o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 
 for o in parts:
    n=o['source_section'];
    # Retain exact mechanical/organic distinction on the two consolidated surfaces.
    metal=n.endswith((' return spring',' piston',' lower stop',' upper stop')) or n in ('Left shoulder and elbow','Left forearm and digits','Twin inspection lenses')
    o.data.materials.clear();o.data.materials.append(bpy.data.materials['Hardware' if metal else 'Dyed surfaces'])
    for face in o.data.polygons:face.material_index=0
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o)
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'V110 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'V110.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_vertex_color='ACTIVE',export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
