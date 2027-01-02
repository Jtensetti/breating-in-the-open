"""613 On the Way Up the Stairs — individual wing vanes, patched knee controls, talons and tailored quilt."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
from math import sin,cos,tau,pi,sqrt,exp
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,hull,normalize
from finish_fox import ease,mix,chain
from copy_lod_clips import copy_clips,read,write
NEAR=ROOT/'rigged/613.glb';EXPECTED='79ab3ac2058cc31f051f405385da4542d2ea802bca38a969cb15d55d8ddceab3'
U=1120/910
def p(x,y,z):return Vector((x*U,y*U,z*U-.68))
def rgb(code):
 return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
OXIDE,WINE,CORD,BLUE,PIPING,TAN,HIDE,SCALE,LIGHT,MIDFEATHER,DOWN,BILL,LIGHTFEATHER=map(rgb,['aa3621','701d19','e59e61','405479','26314d','c99b65','54352a','885437','ac7045','897671','cbbdb1','493636','fff1d2'])
MID={'Blue braces':210,'Cheeks':225,'Lined torso':65,'Lower bill':90,'Quilted mantle':0,'Seat and gathered legs':370,'Stand collar':110,'Swept crest':160,'Tail fan -1':74,'Tail fan 0':60,'Tail fan 1':74,'Throat':55,'Upper bill':100,'Waist binding':90}
FAR={'Blue braces':0,'Cheeks':55,'Lined torso':25,'Lower bill':18,'Quilted mantle':0,'Seat and gathered legs':68,'Stand collar':18,'Swept crest':30,'Tail fan -1':18,'Tail fan 0':12,'Tail fan 1':18,'Throat':12,'Upper bill':24,'Waist binding':18}
for side in ('Left','Right'):
 for n,m,fa in [('eye',80,14),('wing',175,50),('shank',90,16),('ribbed cuff',80,12),('knee patch',148,32),('inner toe',62,12),('middle toe',216,16),('outer toe',62,12),('hallux',62,12)]:
  MID[side+' '+n]=m;FAR[side+' '+n]=fa
 for i in range(5):MID[side+' flight '+str(i)]=100;FAR[side+' flight '+str(i)]=12
COAT=[(352,134,108),(410,125,94),(444,116,88),(488,97,77),(503,97,76),(547,98,78),(608,101,80),(655,107,79),(680,110,72),(694,102,62),(708,68,52),(715,50,45)]
def interp(z):
 for (a,w,h),(b,W,H) in zip(COAT,COAT[1:]):
  if z<=b:
   t=max(0,min(1,(z-a)/(b-a)));return w+t*(W-w),h+t*(H-h)
 return COAT[-1][1:]
def plate(u,v,rear,offset=0):
 z=352+363*v
 gap=.59*max(0,(459-z)/107);arm=.63*max(0,min(1,(z-508)/65,(705-z)/43))**.48
 a=u*(pi/2-arm);a-=gap*.20*(1 if u>0 else -1)*max(0,(abs(u)-.56)/.44)
 if rear:a=pi-a;z+=116*max(0,1-v*2.25)*exp(-13*u**6)
 puff=5*abs(sin(pi*(4*u+7*v))*sin(pi*(4*u-7*v)))+offset
 w,h=interp(z)
 return p((w+puff)*sin(a),-(h+puff)*cos(a),z)
class StairFit(Fit):
 def make(self,name,source,coords,faces,col,closed=False,explicit=None):
    if source=='Quilted mantle':
     explicit=[]
     for v in coords:
      x,y,z=Vector(v)/U;z+=.68/U
      d='.L' if x>=0 else '.R'
      if z<492:
       rr=ease((492-z)/49);a=ease((abs(y)-2)/30);explicit.append({'hips':1-rr,'side0'+d:rr*(1-a),('lap' if y<0 else 'back')+'0':rr*a})
      else:explicit.append(chain(['hips','spine','chest'],(z-492+18)/77))
    return super().make(name,source,coords,faces,col,closed,explicit)
def mantle(f,d):
 n='Quilted mantle';N=12 if d==40 else 6
 vs=(0,.06,.22,.33,.41,.5,.61,.73,.84,.93,1) if d==40 else (0,.29,.45,.61,.85,1)
 for b in (False,True):
  f.grid(n+str(b),n,[[plate(j/N*2-1,v,b,1.3)for j in range(N+1)]for v in vs],lambda i,j:WINE if i==0 else OXIDE)
  if d==40:
   for s in (-1,1):
    for k in (0,2,4):
     uv=[(j/18*2-1,(j/18*2-1)*s*.36+k*.23)for j in range(19)]
     pts=[plate(u,v,b,3.0)for u,v in uv if .06<v<.98]
     if len(pts)>1:ribbon(f,n+str(s)+str(k)+str(b),n,pts,1.4*U,WINE)
def far(f):
 n='Blue braces'
 for s in (-1,1):
  coords=[(s*x,y,z)for x,y,z in [(40,-83,491),(44,-84,582),(49,-84,650),(67,-39,706),(69,9,710),(61,56,699),(30,83,651),(0,89,610)]]
  ribbon(f,n+str(s),n,[p(*q)for q in coords],8*U,BLUE)
  x=s*44;f.grid(n+' buckle'+str(s),n,[[p(x+w,-90,z)for w in (-10,10)]for z in (575,585)],CORD)
 ribbon(f,n+' back',n,[p(0,89,610),p(0,89,489)],10*U,BLUE)
CONTACTS={'Left knee patch': {'original_vertex': 27, 'rest': [0.08615440875291824, -0.10193048417568207, 0.26252222061157227], 'weights': {'edge.L': 0.6703640818595886, 'shin.L': 0.20987379550933838, 'pad.L': 0.09120743721723557, 'thigh.L': 0.028554711490869522}, 'pose': [0.0861547440290451, -0.25428324937820435, 0.20713923871517181], 'depth_mm': -0.11675062179566931, 'frame': 19}, 'Left middle toe': {'original_vertex': 272, 'rest': [0.0904005691409111, -0.12877126038074493, -1.965779006241064e-08], 'weights': {'toe.L': 1.0}, 'pose': [0.09040254354476929, -0.49974751472473145, 0.2301795929670334], 'depth_mm': -0.02574681318723293, 'frame': 38}, 'Right middle toe': {'original_vertex': 272, 'rest': [-0.09089256823062897, -0.12875409424304962, -2.033972634762904e-08], 'weights': {'toe.R': 1.0}, 'pose': [-0.09089262038469315, -0.5558310747146606, 0.2301541268825531], 'depth_mm': -0.00028072870694728635, 'frame': 64}}

def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=StairFit(rig,old);parts=f.parts
 mantle(f,d)
 if d==120:far(f)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    if d==120 and (n in ('Cheeks','Seat and gathered legs','Upper bill','Lower bill','Throat','Lined torso','Stand collar','Waist binding') or n.endswith(('shank','ribbed cuff'))):components(o,largest_only=True)
    elif d==120 and 'flight' in n:pass
    elif d==120 and n.startswith('Tail fan'):pass
    else:components(o,limit=.001 if n.endswith(('toe','hallux','knee patch')) else .009)
    reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    if n.endswith(('toe','hallux')) and not n.endswith('middle toe'):
      inv=o.matrix_world.inverted()
      # Preserve the exact source's low talon profile in source coordinates.
      floor=min((o.matrix_world@v.co).z for v in o.data.vertices)
      for v in o.data.vertices:
        q=o.matrix_world@v.co;q.z-=floor*ease((.04-q.z)/.04);v.co=inv@q
    if d==120 and n.endswith(('toe','hallux')):
      inv=o.matrix_world.inverted()
      for v in o.data.vertices:
       q=o.matrix_world@v.co;q.z=max(0,q.z);v.co=inv@q
    if d==120 and n in CONTACTS:
      C=CONTACTS[n];q=Vector(C['rest']);used={j for f in o.data.polygons for j in f.vertices};v=min((o.data.vertices[j] for j in used),key=lambda v:(o.matrix_world@v.co-q).length_squared)
      v.co=o.matrix_world.inverted()@q
      for g in o.vertex_groups:g.remove([v.index])
      for k,w in C['weights'].items():
       g=o.vertex_groups.get(k) or o.vertex_groups.new(name=k);g.add([v.index],w,'REPLACE')
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'613 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'613.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
