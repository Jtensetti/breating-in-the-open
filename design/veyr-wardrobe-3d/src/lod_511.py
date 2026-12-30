"""511 Anchor Workshop. Individual garment cuts retain the ram horns, tapered
arms, high knot, rear harness ring, staggered moving cases and articulated boots.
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
from m511 import profile,U
NEAR=ROOT/'rigged/511.glb';EXPECTED='4c1817d8aa0545bb19e08f2f955c14b61fcf4b5df9bb734e395e88a9a0acc89c'
U*=1000
def p(x,y,z):return Vector((x*U,y*U,(926-z)*U))
SKIN=(.45,.14,.065);HORN=(.13,.061,.035);RING=(.235,.129,.072);OCHRE=(.61,.19,.021)
LEATHER=(.08,.04,.025);STRAP=(.14,.073,.035);GOLD=(.67,.31,.06);BOOT=(.07,.04,.026);HAIR=(.035,.018,.014)
MID={'Brass ring harness':245,'Broad torso':248,'Broad utility belt':180,'Coal black curls':284,'Dark amber eyes and freckles':116,
     'Mouth':34,'Neck and face':302,'Ochre work blouse':490,'Pin punch and two driver handles':90,'Tied blouse ends':92,'Work trousers and fly':180}
FAR={'Brass ring harness':0,'Broad torso':52,'Broad utility belt':34,'Coal black curls':0,'Dark amber eyes and freckles':12,
     'Mouth':4,'Neck and face':58,'Ochre work blouse':0,'Pin punch and two driver handles':12,'Tied blouse ends':12,'Work trousers and fly':40}
for s in ('Left','Right'):
 for n,m,fa in [('arm',215,38),('belt cases',80,12),('crossed puttees',85,12),('hanger strap',20,8),('knee shell',112,14),
 ('laced boot',215,0),('rear kit',72,12),('rolled horn',168,0),('side kit',114,12),
 ('thigh bellows pocket',138,24),('voluminous trouser leg',205,42),('workshop hand',99,0)]:
  MID[s+' '+n]=m;FAR[s+' '+n]=fa
for n in MID:MID[n]=max(12,round(MID[n]*.90))
def horn(f,s):
 n=('Left' if s>0 else 'Right')+' rolled horn'
 guide=profile([(0,28,-19,43),(.12,47,-15,35),(.25,65,-3,40),(.41,78,15,54),
                (.55,80,27,71),(.68,75,27,87),(.8,64,16,97),(.92,54,1,93),(1,51,-8,81)])
 def center(t):
  x,y,z,*_=guide(t);return Vector((s*x,y,z))
 rr=[]
 for t in (0,.16,.34,.52,.70,.86,1):
  c=center(t);axis=(center(min(1,t+.015))-center(max(0,t-.015))).normalized()
  yy=axis.cross(Vector((.38*s,-1,.09))).normalized();zz=axis.cross(yy)
  w=(20.5*(1-t**1.49)**.78+.36)*.99
  rr.append([p(*(c+w*(yy*sin(j*tau/4)+zz*cos(j*tau/4)))) for j in range(4)])
 f.grid(n,n,rr,lambda i,j:HORN if i%2 else RING,True,True)
def boot(f,s):
 n=('Left' if s>0 else 'Right')+' laced boot'
 # Measurements of the actual near-export sole, toe box, vamp and wrapped ankle.
 # Preserve toe breadth and the clear articulated ankle instead of an arbitrary cube.
 rows=[(0,-201,57,45,43),(30,-205,59,59,46),(90,-181,55,47,45),(132,-77,48,44,43),(195,-59,56,48,47)]
 f.grid(n,n,[[(s*(150+a*w),y,z) for a,y,w in ((-1,front,wf),(1,front,wf),(1,back,wb),(-1,back,wb))] for z,front,back,wf,wb in rows],
        lambda i,j:BOOT if i else LEATHER,True,True)
def hand(f,s):
 n=('Left' if s>0 else 'Right')+' workshop hand'
 # Explicit full curled palm, knuckle and fingertip envelope derived from source landmarks.
 rings=[(948,350,-42,18,22),(866,343,-55,31,24),(827,342,-58,30,22),(772,336,-62,21,13)]
 rows=[]
 for z,x,y,w,h in rings:rows.append([(s*(x+w*sin(j*tau/4)),y+h*cos(j*tau/4),z) for j in range(4)])
 f.grid(n,n,rows,SKIN,True,True)
def hair(f):
 n='Coal black curls';N=6
 rows=[]
 for t,w,h,y,tilt in [(8,19,21,10,0),(44,48,50,12,12),(83,43,41,20,32)]:
  rows.append([p(w*sin(j*tau/N),y-h*cos(j*tau/N),t-tilt*cos(j*tau/N)) for j in range(N)])
 f.grid(n,n,rows,lambda i,j:HAIR if j%2 else (.055,.026,.018),True,False)
 f.make(n+' crown',n,rows[0],[(0,1,2),(0,2,3),(0,3,4),(0,4,5)],HAIR)
def blouse(f):
 n='Ochre work blouse'
 body=profile([(147,34,32,0,1),(164,69,42,0,1),(174,90,52,0,0),(190,92,55,0,0),(208,87,59,0,-1),
 (224,85,62,0,-2),(240,82,65,0,-1),(255,80,63,0,-1),(269,76,58,0,-2),(279,76,56,0,-1),
 (296,73,53,0,0),(318,67,51,0,0)])
 line=profile([(147,.98,1.54),(162,.86,1.35),(178,.58,.95),(202,.43,.98),(226,.32,1.15),(250,.16,1.59),(266,.005,1.73),(281,-.02,1.64),(304,.23,1.55)])
 def pt(s,t,a,u,rear):
  w,h,x,y,*_=body(t);xx=(w+12)*sin(a);yy=y-(h+12)*cos(a)
  relief=(31*math.exp(-((abs(xx)-37)/32)**2-((t-232)/33)**2)+8*math.exp(-((abs(xx)-36)/23)**2-((t-240)/23)**2))*max(0,cos(a))**.35
  yy-=relief
  if rear:t-=14*((t-147)/153)**5*(1-u)
  else:t-=25*max(0,((t-147)/157-.83)/.17)**2*(1-u)
  return p(s*xx,yy,t)
 for s in (-1,1):
  rr=[]
  for t in (147,202,250,304):
   lo,hi,*_=line(t);rr.append([pt(s,t,lo+u*(hi-lo),u,False) for u in (0,.5,1)])
  f.grid(n+' front'+str(s),n,rr,OCHRE)
  rr=[]
  for t in (147,180,224,268,300):
   rr.append([pt(s,t,pi-u*(1.55-.61*math.exp(-((t-179)/43)**2)+(169-t)*.033 if t<169 else 1.55-.61*math.exp(-((t-179)/43)**2)),u,True) for u in (0,1)])
  # The rear strip has only two points per row; shift its center outward to prevent the shallow chord disappearing into the torso.
  f.grid(n+' back'+str(s),n,rr,OCHRE)
def harness(f):
 n='Brass ring harness'
 for s in (-1,1):
  coords=[(15,-85,226),(42,-69,197),(64,-43,171),(65,-2,162),(47,67,184),(12,85,222)]
  ribbon(f,n+' main'+str(s),n,[p(s*x,y,t) for x,y,t in coords],3.7*U,LEATHER)
 for y,z in ((-90,231),(86,229)):
  f.grid(n+' ring'+str(y),n,[[p(r*sin(j*tau/6),y,z+r*cos(j*tau/6)) for j in range(6)] for r in (10,15)],GOLD,True)
 for y,z,q in ((-90,243,-1),(86,241,1)):
  ribbon(f,n+' return'+str(y),n,[p(0,y,z),p(0,q*(81 if q>0 else 67),288),p(0,q*63,340)],6*U,LEATHER)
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
  harness(f);hair(f);blouse(f)
  for s in (-1,1):horn(f,s);boot(f,s);hand(f,s)
 for o in old:
  n=o.name;cap=(MID if d==40 else FAR)[n]
  if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
  if d==120 and n.endswith(('belt cases','thigh bellows pocket','rear kit','side kit')):
   remove_small(o,.05,True)
  elif n in ('Coal black curls','Neck and face','Ochre work blouse','Broad utility belt','Brass ring harness') or n.endswith(('workshop hand','laced boot','knee shell','crossed puttees')):
   remove_small(o,.035 if d==120 else .014)
  else:components(o,limit=.03 if d==120 else .008)
  reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
  n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
  if n.endswith('laced boot'):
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
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'511 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
  if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'511.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
