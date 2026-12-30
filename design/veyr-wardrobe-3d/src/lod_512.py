"""512 Snow Clearer: separately weighted distance fits from the verified rig.
Fitted polygon priorities preserve broad horns, collar sweep, rain cape's low
rear point, slate knee patches and red harness. Far strips have tailored geometry.
"""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
from math import sin,cos,tau,pi,exp
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,hull,normalize
from finish_fox import ease
from m512 import profile,U as U0
from copy_lod_clips import copy_clips
NEAR=ROOT/'rigged/512.glb';EXPECTED='85dfdab9218c89a549436f06aae34238b73df364a1eb29e16ed1e50c5cc0f9a9'
U=U0*1000
def p(x,y,z):return Vector((x*U,y*U,(694-z)*U))
BROWN=(.174,.060,.019);EDGE=(.268,.115,.039);RED=(.361,.06,.027);GOLD=(.52,.244,.065);SKIN=(.52,.18,.072)
MID={'Belt and square brass buckle':105,'Broad chest':60,'Crow lines and walnut eyes':110,'Forks of grey beard':250,'Neck and face':315,'Red gathered seat':85,'Rough swept hair':260,'Set mouth':26,'Split linen shirt':185,'Upturned collar':218,'Yoke and back ring':175}
FAR={'Belt and square brass buckle':18,'Broad chest':8,'Crow lines and walnut eyes':8,'Forks of grey beard':34,'Neck and face':70,'Red gathered seat':20,'Rough swept hair':34,'Set mouth':0,'Split linen shirt':24,'Upturned collar':48,'Yoke and back ring':0}
for s in ('Left','Right'):
 for n,m,fa in [('boot ties',25,0),('forearm',70,16),('front harness',95,0),('knee patch',38,10),('long storm flap',160,0),('pointed rain cape',205,0),('red breeches',170,38),('ridged horn',230,68),('rolled sleeve',145,28),('shag fleece',115,24),('shoulder piece',40,6),('stitched boot',135,34),('weathered hand',110,16)]:
  MID[s+' '+n]=m;FAR[s+' '+n]=fa
# Preserve the original point and flare equations, including verified rain-fit
# corrections from finish_forge_men.py rather than reverting to the statics.
def cape_pt(s,u,v,d=0):
 pattern=profile([(0,62,-78,219),(.14,105,-71,237),(.29,159,-46,271),(.40,170,-10,300),(.48,150,22,388),(.60,133,77,414),(.77,81,98,444),(.94,14,118,520),(1,.01,123,550)])
 upper=profile([(0,49,-54,124),(.17,74,-42,118),(.4,87,-5,123),(.6,77,39,119),(.77,57,55,115),(1,0,57,110)])
 x,y,z,*_=upper(u);a,b,t,*_=pattern(u);w=sin(pi*v);r=3.7*sin(u*31-v*2.7)+2.4*sin(u*15+v*1.1);q=.66*v+.34*sin(v*pi/2)
 cx=s*(x+(a-x)*q+(16+r)*sin(pi*u)*w+d*sin(pi*u));cy=y+(b-y)*q-cos(pi*u)*w*(31+r)-d*cos(pi*u);tz=z+(t-z)*v+2.7*w*sin(8*u);zz=694-tz
 cy+=31*ease((514-zz)/193)*ease((cy-1)/54);cy-=21*ease((535-zz)/84)*ease((abs(cx)-57)/37)*ease((-cy+9)/53);cx*=1+.09*ease((abs(cx)-95)/45)
 return p(cx,cy,tz)
def flap_pt(s,u,v,d=0):
 cut=profile([(117,62,54),(139,95,67),(184,93,76),(227,89,82),(283,91,84),(316,110,87),(342,121,96),(388,131,105),(416,132,107),(462,136,104),(528,132,102)])
 a=.21+.23*v**2;a=a+u*(pi-a);t=126+v*(286+105*sin(a)**8+8*sin(9*a));x,y,*_=cut(t)
 x-=13*exp(-((a-1.10)/.51)**2)*exp(-((t-360)/66)**2);d+=sin(7*a+.021*t)*2.1+cos(13*a+.006*t)*2.17
 xx=s*(x+d)*sin(a);yy=-(y+d)*cos(a)+max(0,(t-282)*.026);z=694-t
 xx*=1+.06*ease((448-z)/124);yy*=1+.13*ease((448-z)/124)
 return p(xx,yy,t)
def far(f):
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' pointed rain cape';us=(0,.26,.4,.6,.77,.94,1)
  f.grid(n,n,[[cape_pt(s,u,v,3) for u in us] for v in (0,.52,.9,1)],lambda i,j:EDGE if i==2 or j==0 else BROWN)
  n=side+' long storm flap';us=(0,.18,.41,.62,.83,1)
  f.grid(n,n,[[flap_pt(s,u,v,4) for u in us] for v in (0,.45,1)],lambda i,j:EDGE if j==0 else BROWN)
  n=side+' front harness'
  route=profile([(110,62,-47),(124,64,-53),(142,63,-85),(169,62,-100),(186,61,-99),(210,60,-91),(231,60,-81),(256,62,-74),(285,67,-70),(303,70,-66)])
  f.grid(n,n,[[p(s*(route(t)[0]+w),route(t)[1]-4,t) for w in (-9.5,9.5)] for t in (110,142,169,210,256,303)],RED)
  x,y,*_=route(176)
  f.make(n+' brass buckle',n,[p(s*(x+w),y-6,t) for t,w in ((169,-11),(169,11),(184,11),(184,-11))],[(0,1,2,3)],GOLD)
  n='Yoke and back ring'
  f.grid(n+side,n,[[cape_pt(s,.73+.27*v+.026*(u-.5),.016+.162*v+.054*(u-.5),8) for u in (0,1)] for v in (0,.5,1)],RED)
 n='Yoke and back ring'
 f.grid(n+' stem',n,[[Vector((x,*cape_pt(1,1,.17+.267*v,8)[1:])) for x in (-8*U,8*U)] for v in (0,.5,1)],RED)
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts
 if d==120:far(f)
 for o in old:
  n=o.name;cap=(MID if d==40 else FAR)[n]
  if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
  if d==120 and (n.endswith(('weathered hand','shag fleece','stitched boot'))):hull(o,rig)
  elif n in ('Broad chest','Red gathered seat') or n.endswith(('ridged horn','red breeches','forearm','knee patch')):components(o,largest_only=True)
  elif d==120 and n in ('Rough swept hair','Forks of grey beard'):hull(o,rig)
  else:components(o,limit=.008 if d==40 else .018)
  reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
  n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
  # Pull the lowest fork tips toward the chin, gently narrow outer locks.
  # The close collar action already intersects the shoulder piece.
  if n=='Forks of grey beard':
   inv=o.matrix_world.inverted()
   for v in o.data.vertices:
    q=o.matrix_world@v.co;strength=ease((1.699-q.z)/.145)
    q.z+=.044*strength;q.x*=1-.14*strength;v.co=inv@q
  if d==120 and n.endswith('stitched boot'):
   inv=o.matrix_world.inverted();floor=min((o.matrix_world@v.co).z for v in o.data.vertices)
   for v in o.data.vertices:
    q=o.matrix_world@v.co;q.z-=floor;v.co=inv@q
  o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
  for q in o.data.polygons:q.material_index=0
  o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'512 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
  if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'512.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
