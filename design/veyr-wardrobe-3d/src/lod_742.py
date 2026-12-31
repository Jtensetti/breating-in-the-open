"""742 Cutting Reeds at the Waterline — pale wrap, independent shingle and indigo sash."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart
from lod_112 import components,reduce,normalize
from copy_lod_clips import copy_clips,read,write
NEAR=ROOT/'rigged/742.glb';EXPECTED='f5656cb0c5c6761512480d295970846313869748e66e5746319448947fad1c3c'
from math import sin,cos,tau,pi
from finish_fox import chain
U=1843/910
def p(x,y,z):return Vector((x*U,y*U,z*U))
def rgb(code):
 return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Bias wrapped sash':145,'Cross wrap':110,'Guard hair and throat':340,'Indigo waist wrap':90,'Joined seat and folded trousers':280,'Knotted silk ends':180,'Mantle clasp':72,'Right shoulder mantle':360,'Shoulders and continuous sleeves':640,'White jaw and tapered muzzle':330,'White tipped brush':330}
FAR={'Bias wrapped sash':0,'Cross wrap':22,'Guard hair and throat':52,'Indigo waist wrap':0,'Joined seat and folded trousers':64,'Knotted silk ends':0,'Mantle clasp':10,'Right shoulder mantle':74,'Shoulders and continuous sleeves':100,'White jaw and tapered muzzle':42,'White tipped brush':0}
for side in ('Left','Right'):
 for n,m,fa in [('amber gaze',54,6),('cupped ear',72,14),('heeled boot',165,0),('lower tunic',260,0),('rain shingle',240,0),('working paw',106,0)]:
  MID[side+' '+n]=m;FAR[side+' '+n]=fa
def brush(f):
 n='White tipped brush'
 rows=[(101,2,2,2,168),(124,16,14,2,177),(162,34,33,2,186),(205,47,45,1.8,193),(260,51,48,1.4,192),(321,50,50,.8,184),(390,44,43,.4,167),(456,31,32,0,127),(491,21,24,0,90),(508,13,16,0,48)]
 # Exact source ring order and tapered rear silhouette; use the approved brush chain weights.
 levels=[505,475,429,378,314,238,156]
 def weight(z):
  k=next((k for k in range(6) if z>=levels[k+1]),5)
  return chain(['brush_%02d'%i for i in range(7)],k+(levels[k]-z)/(levels[k]-levels[k+1]))
 f.grid(n,n,[[p(x+w*sin(j*tau/5),y-d*cos(j*tau/5),z) for j in range(5)] for z,w,d,x,y in rows],lambda i,j:rgb('f3d9b2' if i<3 else 'bb642b' if j%2 else 'b65325'),True,True,explicit=[weight(z) for z,*_ in rows for _ in range(5)])
def boot_paws(f):
 from finish_fox import mix,ease
 for sign,side,suffix in ((1,'Left','.L'),(-1,'Right','.R')):
  n=side+' heeled boot'
  rows=[(0,27,66,-39),(13,31,68,-39),(33,29,55,-27),(56,24,30,-5),(145,27,29,0),(285,33,35,0)]
  def foot(x,y,z):return p(sign*(55+x-y*.16),y+x*.16,z)
  f.grid(n,n,[[foot(rx*sin(tau*j/5),yc-ry*cos(tau*j/5),z) for j in range(5)] for z,rx,ry,yc in rows],lambda i,j:rgb('211b18' if i==0 else '40312b' if i!=3 else '504137'),True,True,explicit=[mix('foot'+suffix,'shin'+suffix,ease((z-48)/53)) for z,*_ in rows for _ in range(5)])
  # Retain closed hand and combined finger tips at actual silhouette bounds.
  n=side+' working paw'
  rows=[(367,5,9,160,-25),(395,10,16,168,-25),(431,16,21,169,-23),(468,12,14,167,-18)]
  f.grid(n,n,[[p(sign*(x+w*sin(tau*j/5)),y-h*cos(tau*j/5),z) for j in range(5)] for z,w,h,x,y in rows],rgb('563326'),True,True,explicit=[{'hand'+suffix:1} for _ in range(20)])


def tunics(f):
 from finish_fox import mix,ease
 from fox_men import skirt
 for s,Side,suf in ((1,'Left','.L'),(-1,'Right','.R')):
  for outer in (False,True):
   n=Side+(' rain shingle' if outer else ' lower tunic')
   lower=skirt(s,551,232,115,98,.5,.18,-11,1)
   def sample(u,t):
    if not outer:return lower(u,t)
    a=.21-.35*s+.77*t+u*(pi-.21+.35*s-.77*t-.69*t**.57)
    radius=79+44*t**.58+2*cos(18*u)
    x,y,z=s*radius*sin(a),-(68+53*t**.59+3*s)*cos(a),576-t*(173-45*cos(2*pi*u))
    m=1+.035*ease((572-z)/92)+.045*ease((570-z)/85)
    return x*m,y*m,z
   def weight(pt):
    x,y,z=pt
    if y>35:return mix('hips','vent'+suf,ease((535-z)/103))
    if z>423:return mix('hips','panel'+suf,ease((534-z)/93))
    return mix('panel'+suf,'hem'+suf,ease((423-z)/78))
   pts=[[sample(j/6,t) for j in range(7)] for t in (0,.33,.67,1)]
   f.grid(n,n,[[p(*pt) for pt in row] for row in pts],lambda i,j:rgb(('e8c99e' if outer else 'ebd2b2') if j not in (0,5) else 'fff0cd'),explicit=[weight(pt) for row in pts for pt in row])
def sash(f):
 from finish_fox import mix,ease
 # Decimated wrap strips left visible triangular openings. Fit one closed
 # indigo wrap shell over the waist, retaining diagonal layering via the
 # staggered rows and dye, without crossing the hanging end or vent controls.
 n='Bias wrapped sash'
 rings=[(552,84,74),(574,88,77),(594,85,74),(614,83,70)]
 nspokes=10
 f.grid(n,n,[[p(w*sin(tau*j/nspokes)*1.045,-d*cos(tau*j/nspokes)*1.045,z+4*sin(tau*j/nspokes)) for j in range(nspokes)] for z,w,d in rings],lambda i,j:rgb('334868' if i%2==0 else '293650'),True,False,explicit=[{'hips':1} for _ in range(len(rings)*nspokes)])

 n='Knotted silk ends'
 for k,reach in enumerate((245,151.9)):
  def pt(u,t):
   return ((44+u*19+(-16+24*k)*t+7*sin(6*t)),-74-47*t**.62-9*k-5*cos(6*u+t*4),568-reach*t+8*u)
  rows=[[pt(u,t) for u in (-1,0,1)] for t in (0,.33,.67,1)]
  f.grid(n,n,[[p(*x) for x in row] for row in rows],lambda i,j:rgb('334868' if j==0 else 'cb9652'),explicit=[mix('hips','sash',ease((538-x[2])/60)) for row in rows for x in row])
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts

 if d==120:brush(f);boot_paws(f);tunics(f);sash(f)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep distinct closure, embroidery, coat and brush groups. Remove small decorative fragments only.
    components(o,largest_only=True) if d==120 and n in ('Joined seat and folded trousers','Shoulders and continuous sleeves') else components(o,limit=.0001 if any(x in n for x in ('gaze','brush','ear','feather grass','silk ends')) else .002)
    reduce(o,cap);normalize(o)
    if d==120 and n=='Right shoulder mantle':
     # Reserve radial ease above the animated shoulder sleeve after consolidation.
     inv=o.matrix_world.inverted()
     for v in o.data.vertices:
      pt=o.matrix_world@v.co;pt.x*=1.11;pt.y*=1.13;pt.z+=.012;v.co=inv@pt
    if d==40 and n.endswith('heeled boot'):
     # Correct planted sole against the measured original floor; taper to zero
     # at the ankle so the gaiter overlap remains as authored.
     delta=.001084
     from finish_fox import ease
     inv=o.matrix_world.inverted()
     for v in o.data.vertices:
      pt=o.matrix_world@v.co;pt.z+=delta*(1-ease((pt.z-.068)/.138));v.co=inv@pt
    o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'742 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'742.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
