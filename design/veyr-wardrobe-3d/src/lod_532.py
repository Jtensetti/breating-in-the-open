"""532 At the Forge: individually patterned scorch apron, checked sash, plait,
steel hammer and retained independent forearm, hand and hide controls."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector, Matrix
from math import sin,cos,tau,pi
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart
from lod_112 import components,reduce,hull,normalize
from finish_fox import ease
from m532 import U as U0
from copy_lod_clips import copy_clips
NEAR=ROOT/'rigged/532.glb';EXPECTED='07f2856cbdc58a5a738968cbcb08d47f69c9005b6256506fcb8cc80a0726b33a';U=1000*U0

def p(x,y,t):return Vector((x*U,y*U,(927-t)*U))
def world(x,y,z):return Vector((x*U,y*U,z*U))
def rgb(code):
 return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
RUST=rgb('833b29');TAN=rgb('976348');LEATHER=rgb('513628');EDGE=rgb('b77c48');COAL=rgb('393130');COPPER=rgb('aa4b22');ORANGE=rgb('c66930');STEEL=rgb('716861');DARK=rgb('53372b');GOLD=rgb('b88b4e');STRIPES=[RUST,rgb('b77945'),rgb('614641'),rgb('e1a868'),TAN,rgb('92341c'),rgb('d7a260')]
MID={'Bound plait':180,'Checked sash':0,'Crow lines and walnut eyes':100,'Forged hammer':175,'High split collar':145,'Nape curls':235,'Neck and face':300,'Rust jacket':350,'Seat':52,'Set mouth':26,'Soot apron':430,'Split whiskers':255,'Tucked knot and fringe':190}
FAR={'Bound plait':0,'Checked sash':0,'Crow lines and walnut eyes':10,'Forged hammer':0,'High split collar':32,'Nape curls':32,'Neck and face':58,'Rust jacket':64,'Seat':16,'Set mouth':4,'Soot apron':0,'Split whiskers':38,'Tucked knot and fringe':0}
for side in ('Left','Right'):
 for n,m,fa in [('freckled elbow',70,14),('gathered breeches',110,34),('hammer glove',140,24),('hammer sleeve',175,36),('protective boot',195,36),('ridged horn',220,50),('riveted vambrace',180,26)]:
  MID[side+' '+n]=m;FAR[side+' '+n]=fa

def apron(u,v,d=0):
 a=(2*u-1)*1.48;t=390+v*(326+44*cos(a)+6*sin(4*a));r=119+104*v-52*v*v;d+=(4*cos(8*a+.016*t)+1.4*sin(11*a-.018*t)+5*sin(3*a+7*v))*(.36+.7*v)
 return (r+d)*sin(a),-(115+34*v+d)*cos(a),t

def hidefit(x,y,t):
 z=927-t;x*=1+.07*ease((541-z)/188);y-=19*ease((541-z)/188);return p(x,y,t)

def box(f,n,source,center,size,color,rotation=None):
 pts=[Vector((x*size[0]/2,y*size[1]/2,z*size[2]/2)) for x,y,z in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))]
 if rotation:pts=[rotation@q for q in pts]
 return f.make(n,source,[center+q for q in pts],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],color,True)

def tube(f,n,source,pts,radii,col,nside=4):
 rows=[]
 for i,q in enumerate(pts):
  axis=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized();a=axis.cross(Vector((1,0,0))).normalized();b=axis.cross(a);rows.append([q+radii[i]*(a*cos(tau*j/nside)+b*sin(tau*j/nside)) for j in range(nside)])
 return f.grid(n,source,rows,col,True,True)

def far(f):
 n='Soot apron';us=(0,.025,.21,.4,.6,.79,.975,1);vs=(0,.32,.72,.975,1)
 f.grid(n,n,[[hidefit(*apron(u,v,1.8)) for u in us] for v in vs],lambda i,j:EDGE if j in (0,6) or i==3 else LEATHER)
 n='Checked sash'
 # Wide, woven diagonal stripes instead of unreliable hairline check polygons.
 def wrap(a,t,j):
  r=117+2*j+2.5*sin(3*a+j);return p(r*sin(a),-(r+8)*cos(a),t+7*cos(2*a+.57*j))
 rows=[[wrap(tau*i/10,t,j) for i in range(10)] for j,t in enumerate((340,362,384,407))]
 f.grid(n,n,rows,lambda i,j:STRIPES[(j+2*i)%7],True)
 n='Tucked knot and fringe'
 for j in range(2):
  def fall(u,v):
   a=-.42-.26*j*v+.26*(u-.5)+.03*sin(v*4);t=372+(198+31*j)*v;x,y,_=apron(.5+a/2.96,max(0,(t-390)/363),28-7*j+2.6*sin(u*4*pi));return hidefit(x,y,t)
  f.grid(n+str(j),n,[[fall(u,v) for u in (0,1)] for v in (0,.26,.50,.75,.93,1)],lambda i,k:STRIPES[(i*2+j)%7])
 # A low-profile square knot retains the lateral tie rather than fusing both falls into the apron.
 box(f,n+' knot',n,hidefit(-56,-135,377),Vector((40,27,34))*U,TAN,Matrix.Rotation(.20,3,'Y'))
 n='Bound plait';tube(f,n,n,[p(0,-95,161),p(5,-111,194),p(5,-119,208),p(5,-130,246)],[11*U,9*U,9*U,2.4*U],lambda i,j:GOLD if i==1 else COPPER if j%2 else ORANGE,4)
 # Rigidly skinned source hammer: preserve handle bend, head span and tilted striking steel.
 # Fit all vertices from the exact authored rigid hammer rather than with an arbitrary prop.
 n='Forged hammer';tube(f,n+' shaft',n,[world(-188,-6,439),world(-188,-31,413),world(-188,-163,276)],[10*U,9*U,8*U],DARK,5)
 box(f,n+' head',n,world(-188,-155,285),Vector((133,57,54))*U,STEEL,Matrix.Rotation(.8,3,'X'))

def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts
 if d==120:far(f)
 else:
  # Three individually fitted broad textile bands retain their check rhythm.
  n='Checked sash'
  for j in range(3):
   def wrap(a,v):
    t=340+21*j+27*v+8*cos(2*a+.57*j);r=114+2*j+5*sin(pi*v)+2.5*sin(3*a+j)
    return p(r*sin(a),-(r+8)*cos(a),t)
   f.grid(n+str(j),n,[[wrap(tau*i/24,v) for i in range(24)] for v in (0,.5,1)],lambda i,k:STRIPES[int((k+.5)*34/24+(i+.5)*.225)%7],True)
 for o in old:
  n=o.name;cap=(MID if d==40 else FAR)[n]
  if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
  if d==120 and (n in ('Nape curls','Split whiskers') or n.endswith((' protective boot',' hammer glove'))):hull(o,rig)
  elif n in ('Seat','Rust jacket') or n.endswith(('ridged horn','gathered breeches','freckled elbow')) or (d==120 and n.endswith((' hammer sleeve',' riveted vambrace'))):components(o,largest_only=True)
  elif n=='Forged hammer':components(o,limit=.001)
  else:components(o,limit=.008 if d==40 else .018)
  reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
  n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
  if n.endswith('protective boot') and d==40:
   inv=o.matrix_world.inverted();floor=min((o.matrix_world@v.co).z for v in o.data.vertices)
   for v in o.data.vertices:
    q=o.matrix_world@v.co;q.z-=floor*ease((.15-q.z)/.15);v.co=inv@q
  if n.endswith('protective boot') and d==120:
   # Keep a steel toe without extending a nearest metal sample over the full ankle.
   inv=o.matrix_world.inverted();floor=min((o.matrix_world@v.co).z for v in o.data.vertices)
   for v in o.data.vertices:
    q=o.matrix_world@v.co;q.z-=floor;v.co=inv@q
   attr=o.data.color_attributes.get('Color') or next(iter(o.data.color_attributes))
   for face in o.data.polygons:
    q=sum((o.matrix_world@o.data.vertices[v].co for v in face.vertices),Vector())/len(face.vertices)
    color=STEEL if q.y<-.205 and q.z>.018 else DARK if q.z<.025 else LEATHER
    for i in face.loop_indices:attr.data[i].color=(*color,1)
  o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
  for q in o.data.polygons:q.material_index=0
  o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'532 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
  if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'532.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
