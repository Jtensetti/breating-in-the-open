"""541: independently fitted Hornfolk pilot LODs, on immutable close skeleton and clip channels."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
from math import sin,cos,tau,pi,exp
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart
class Metres(Fit):
 def make(self,name,source,coords,*args,**kwargs):return super().make(name,source,[Vector(p)*1000 for p in coords],*args,**kwargs)
from lod_112 import components,reduce,normalize
from copy_lod_clips import copy_clips
NEAR=ROOT/'rigged/541.glb';EXPECTED='0a3d01bc2742491a6154bcc72721215d0b7bcbe56caafd8fd3699e357dffe2c8'
MID={'Crossover bodice':370,'Double shoulder mantle':500,'Fringed sash ends':170,'Hair':255,'Ivory sash':165,'Nape and loose hair':100,'Overlapping hip pleats':150,'Pilot clasp':85,'Portrait':310,'Stepped skirt':500,'Torso and clavicles':190}
FAR={'Crossover bodice':0,'Double shoulder mantle':0,'Fringed sash ends':0,'Hair':40,'Ivory sash':0,'Nape and loose hair':14,'Overlapping hip pleats':0,'Pilot clasp':0,'Portrait':50,'Stepped skirt':0,'Torso and clavicles':54}
for side in ('Left','Right'):
 for sec,k,l in [('ridged horn',225,0),('arm',155,38),('hand',90,20),('leg',150,43),('sandal',210,30)]:
  MID[side+' '+sec]=k;FAR[side+' '+sec]=l
def ease(t):
 t=min(1,max(0,t));return t*t*(3-2*t)
def dims(z,rows):
 for a,b in zip(rows,rows[1:]):
  if z<=b[0]:
   v=max(0,(z-a[0])/(b[0]-a[0]));return [p+(q-p)*v for p,q in zip(a[1:],b[1:])]
 return rows[-1][1:]
GREEN=(.022,.105,.083); TEAL=(.041,.140,.127); GOLD=(.69,.42,.13); IVORY=(.84,.66,.42); BLUE=(.026,.041,.086); RIM=(.071,.098,.16)
def horn(f,s):
 n=('Left' if s>0 else 'Right')+' ridged horn'
 def axis(t):
  a=2.19-4.92*t
  return Vector((s*(.113+.038*cos(a)-.018*sin(t*3.1)),.012+.068*cos(a)-.016*(1-t),1.726+.077*sin(a)+.002*t))
 rr=[]
 for t in (0,.16,.34,.52,.70,.86,1):
  p=axis(t);v=(axis(t+.002)-axis(t-.002)).normalized();n1=v.cross(Vector((1,0,0))).normalized();w=n1.cross(v);r=.035*(1-t**1.73)**.82+.0015
  rr.append([p+(n1*cos(a)+w*sin(a))*r for a in (0,tau/4,tau/2,tau*3/4)])
 f.grid(n,n,rr,lambda i,j:(.59,.34,.14) if i%2 else (.77,.54,.30),True,True)
def clothes(f):
 upper=[(1.09,.164,.142),(1.17,.145,.131),(1.224,.149,.136),(1.28,.157,.164),(1.328,.167,.177),(1.37,.174,.179),(1.405,.177,.165),(1.446,.177,.138),(1.485,.17,.107),(1.514,.124,.088),(1.546,.115,.079)]
 for s in (-1,1):
  rr=[]
  for v in (0,.20,.43,.70,1):
   z=1.531-.415*v;w,r=dims(z,upper);a0=1.028*(1-v**1.23*1.65)-.019;a1=2.16+1.005*min(1,v*3.65)
   row=[]
   for u in (0,.25,.5,.75,1):
    a=a0+(a1-a0)*u;x=w*sin(a);q=.009 if s<0 else .002
    relief=exp(-((z-1.355)/.074)**2)*(.026*exp(-((abs(x)-.098)/.057)**2)-.024*exp(-(x/.04)**2));y=-(r+q+relief*max(0,cos(a)))*cos(a)
    if cos(a)>0:y-=.016*exp(-((z-1.355)/.08)**2)*exp(-((abs(x)-.11)/.064)**2)
    row.append(Vector((s*(w+q)*sin(a),y,z)))
   rr.append(row)
  f.grid('Crossover bodice'+str(s),'Crossover bodice',rr,GREEN if s>0 else TEAL)
 sk=[(.108,.233,.197),(.196,.23,.197),(.396,.22,.187),(.504,.217,.181),(.617,.217,.18),(.772,.226,.183),(.853,.221,.177),(.953,.203,.165),(1.037,.185,.155),(1.105,.171,.143),(1.17,.154,.139)]
 rr=[]
 for v in (0,.21,.4,.65,1):
  row=[]
  for j in range(12):
   u=j/11;p=min(1,max(0,(v-.21)/.79));a=-.576+.96*p**.82+(tau-.576-.74*p**.79-(-.576+.96*p**.82))*u
   h=.122+.054*max(0,cos(a))+.024*sin(a*3+1.6)+.011*sin(9*a);z=1.17-(1.17-h)*v;w,r=dims(z,sk);q=(.003+.009*v)*sin(15*a-2.04*v)+.004*cos(9*a+3*v)
   x=(w+q)*sin(a);y=.011-(r+q)*cos(a);e=ease((v-.071)/.155);x+=e*((.068-.055*ease((v-.30)/.4))*ease((.23-u)/.225)-.044*ease((u-.76)/.225));y-=.026*e*ease((-y-.075)/.062)
   widen=ease((1.065-z)/.177);x*=1+.23*widen;y*=1+.26*widen
   row.append(Vector((x,y,z)))
  rr.append(row)
 f.grid('Stepped skirt','Stepped skirt',rr,lambda i,j: GREEN if j%2 else TEAL)
 # True open overlapping curved hip drape; preserve diagonal fold.
 rr=[]
 for v in (0,.55,1):
  row=[]
  for u in (0,.25,.50,.75,1):
   a=.72-2.56*u;z=1.158-v*(.03+.266*u**1.31);w,r=dims(z,sk);q=.017
   row.append(Vector(((w+q)*sin(a),1.12*(.011-(r+q)*cos(a)),z)))
  rr.append(row)
 f.grid('Overlapping hip pleats','Overlapping hip pleats',rr,TEAL)
 rr=[]
 for z in (1.095,1.14,1.19):
  w=.194-.014*(z-1.10)/.087;rr.append([Vector((w*sin(a),-(w-.017)*cos(a),z+.012*sin(a+.45))) for a in (tau*j/10 for j in range(10))])
 f.grid('Ivory sash','Ivory sash',rr,IVORY,True)
 for k,length in enumerate((.67,.532)):
  rr=[]
  for v in (0,.46,.88,1):
   rr.append([Vector((.1+.042*v-.026*k*v+(.048+.035*v)*(u-.5)+.007*sin(6*v),-.167-.043*sin(pi*v*.77)-.013*k-.052*ease((1.07-(1.098-v*length))/.25),1.098-v*length+.059*(u-.5)*v*(-1)**k)) for u in (0,1)])
  f.grid('Fringed sash ends'+str(k),'Fringed sash ends',rr,IVORY)
 f.make('Sash knot','Fringed sash ends',[Vector((x,-.185,z)) for x,z in ((.075,1.14),(.136,1.14),(.14,1.08),(.075,1.08))],[(0,1,2,3)],IVORY)
 guides=[(0,-.11,-.107,1.462),(.13,-.17,-.152,1.345),(.22,-.244,-.103,1.315),(.35,-.32,-.062,1.229),(.46,-.339,.029,1.175),(.55,-.303,.117,1.132),(.7,-.231,.172,1.064),(.84,-.093,.213,1.014),(1,.117,.205,1.022)]
 starts=[(0,-.11,-.11,1.472),(.16,-.116,-.098,1.509),(.39,-.126,-.035,1.554),(.5,-.127,.038,1.55),(.65,-.102,.117,1.498),(.79,-.024,.159,1.413),(1,.134,.161,1.263)]
 def mantle(u,v,k=0):
  p=Vector(dims(u,guides));a=-.04+pi*1.102*u;n=Vector((-sin(a),-cos(a),0));start=Vector(dims(u,starts));v=v*(.765 if k else 1);puff=.065*sin(pi*v)+k*.014+.052*exp(-((u-.39)/.27)**2)*exp(-((v-.20)/.16)**2)*sin(min(1,v/.08)*pi/2)+.050*exp(-((u-.437)/.161)**2-((v-.236)/.21)**2)-.055*exp(-(u/.104)**2)*sin(pi*v);q=start.lerp(p,v)+n*puff+Vector((0,0,.018*sin(u*15)*v));q.x-=.028*ease((1.49-q.z)/.15)+.025*ease((1.47-q.z)/.24)*sin(pi*u)**2;return q
 for k in (0,1):
  f.grid('Double shoulder mantle'+str(k),'Double shoulder mantle',[[mantle(j/6,v,k) for j in range(7)] for v in (0,.18,.42,.93,1)],lambda i,j:GOLD if i==3 else (BLUE if k==0 else RIM))
 n='Pilot clasp';c=Vector((-.112,-.145,1.482));rim=[c+Vector((.037*cos(a),0,.031*sin(a))) for a in (tau*j/6 for j in range(6))]
 f.make(n,n,[c]+rim,[(0,j+1,(j+1)%6+1) for j in range(6)],GOLD)
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30
 bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Metres(rig,old);parts=f.parts
 if d==120:
  clothes(f)
  for s in (-1,1):horn(f,s)
 for o in old:
  n=o.name;cap=(MID if d==40 else FAR)[n]
  if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
  components(o,limit=.008 if d==40 else .018)
  reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
  n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
  if n.endswith('sandal') and d==120:
   floor=min((o.matrix_world@v.co).z for v in o.data.vertices);inv=o.matrix_world.inverted()
   for v in o.data.vertices:
    q=o.matrix_world@v.co;q.z-=min(0,floor);v.co=inv@q
  o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
  for q in o.data.polygons:q.material_index=0
  o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'541 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
  if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'541.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
