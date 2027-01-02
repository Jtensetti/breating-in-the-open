"""Crane Runway Inspector: open collar and pointed coat-tail distance shells."""
from pathlib import Path
import sys,math,json,hashlib,bmesh,bpy
from mathutils import Vector
from math import sin,cos,pi,tau
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,tagpart,bounded_uv,membrane,ribbon
from lod_112 import components,reduce,hull,normalize
from copy_lod_clips import copy_clips
from lod_211 import color
NEAR=ROOT/'rigged/V103.glb';EXPECTED='c42ef678bf8945ee9477df6daefd12bd4381d641927e46a3124307420ee69ec0'
from finish_fox import ease
U=1755/900
P=lambda xyz:Vector(xyz)*U
C=lambda h:color(h)[:3]
ORANGE=C('e4651e');RUSSET=C('9e351d');OCHRE=C('ffab4a');HIDE=C('432f29');CLOTH=C('78675e');GRAPHITE=C('302832');LOCK=C('7a2c1c');EMBER=C('bd4b2b');METAL=C('716966');TAN=C('ddbda0')
MID={'Brows and mouth':140,'Cheeks and nose bridge':260,'Collar stand':100,'Combed hair':50,'Joined seat and folded trousers':500,'Nape':50,'Smoke glasses':180,'Swept locks':100,'Rope bun':210,'Runway tail':270,'Right patch pocket':100,'Chart pouch':140,'Slider':24,'Shoulders and continuous sleeves':590}
FAR={'Brows and mouth':0,'Cheeks and nose bridge':48,'Collar stand':16,'Combed hair':0,'Joined seat and folded trousers':124,'Nape':16,'Smoke glasses':0,'Swept locks':0,'Rope bun':0,'Runway tail':0,'Right patch pocket':0,'Chart pouch':0,'Slider':0,'Shoulders and continuous sleeves':150}
for n in ('Lower','Middle','Upper'):
 MID[n+' storm collar']=140;FAR[n+' storm collar']=0
for side in ('Left','Right'):
 for n,m,f in [('belt catches',40,0),('ear',25,0),('hand',100,24),('knee cap',40,0),('lapel',190,30),('runway boot',180,0),('sleeve keepers',60,0),('wing socket',65,0),('feelers',0,0)]:
  MID[side+' '+n]=m;FAR[side+' '+n]=f

def line(f,n,src,rows,w,col):
 return ribbon(f,n,src,[P(q)for q in rows],w*U,col)

def details(f,d):
 for s,side in ((1,'Left'),(-1,'Right')):
  for j in (range(3) if d==40 else (0,2)):
   n=side+' feelers'
   pts=[(s*28,-11,860),(s*48,-23,877-j*7),(s*(76+j*5),-44,881-j*15),(s*(98+j*7),-61,862-j*16),(s*(102+j*6),-71,841-j*16)]
   if d==120:pts=[pts[i]for i in (0,2,4)]
   line(f,n+str(j),n,pts,1.3,EMBER)
 # The two observed wing root centres per side sit at z=1.317/1.277m.
 # Form actual bridging bosses from the rear jacket to both pivots, rather than
 # trusting decimation of the tiny rings to maintain the attachment surfaces.
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' wing socket'
  for j,(x,z,y,y0) in enumerate(((47.47,675.49,72.20,44),(36.59,654.73,103.85,50))):
   vs=[P((s*x,y+10,z)),P((s*(x-9),y-3,z)),P((s*x,y-3,z+12)),P((s*(x+9),y-3,z)),P((s*x,y-3,z-12)),P((s*x,y0,z))]
   f.make(n+' mounting boss'+str(j),n,vs,[(0,1,2),(0,2,3),(0,3,4),(0,4,1),(5,2,1),(5,3,2),(5,4,3),(5,1,4)],RUSSET,True)
 if d!=120:return
 n='Rope bun'
 f.grid(n,n,[[P((w*sin(tau*j/6),40-h*cos(tau*j/6),z))for j in range(6)]for z,w,h in [(842,14,15),(864,43,38),(890,48,42),(926,13,16)]],lambda i,j:EMBER if (j+i)%3==0 else LOCK,True,True)
 n='Combed hair'
 f.grid(n,n,[[P((w*sin(a),y-h*cos(a),z))for a in [.70,1.3,1.9,2.52,pi,3.8,4.4,5.0,5.58]]for z,w,h,y in [(811,39,36,4),(850,42,38,7)]],LOCK)
 # Secure the cream chart pouch with the distinctive contrasting strap and lid.
 n='Chart pouch'
 f.make(n,n,[P((67+x,y,396+z))for x,y,z in [(-31,-83,-45),(31,-83,-45),(31,-83,45),(-31,-83,45),(-26,-52,-42),(26,-52,-42),(26,-52,42),(-26,-52,42)]],[(0,1,2,3),(1,5,6,2),(5,4,7,6),(4,0,3,7),(4,5,1,0),(3,2,6,7)],TAN,True)
 f.make(n+' lid',n,[P(q)for q in [(35,-85,413),(99,-85,413),(99,-89,442),(35,-89,442)]],[(0,1,2,3)],C('efca9e'))
 f.make(n+' strap',n,[P(q)for q in [(68,-88,353),(78,-88,353),(78,-89,438),(68,-89,438)]],[(0,1,2,3)],HIDE)
 # The three independently stepped open shells follow the fitted V103 collar equation,
 # including the close rig's flare and lowered high edges.
 for k,n in enumerate(('Lower storm collar','Middle storm collar','Upper storm collar')):
  def col(t,u):
   a=.71+(tau-1.42)*u
   w=48+(86-16*k)*t;h=43+(50-7*k)*t
   z=727+14*k+(k*31-42)*t-19*cos(a)+8*max(0,-cos(a))
   q=ease((z-734)/60)
   return (w*sin(a)*(1+.18*q),-h*cos(a)*(1+.23*q),z-13*q)
  f.grid(n,n,[[P(col(t,u))for u in (0,.125,.25,.375,.5,.625,.75,.875,1)]for t in (0,1)],lambda i,j:ORANGE)
 # Recreate the coat-tail pointed hem with its fitted clearance from the legs.
 def edge(a,t):
  u=(a-.16)/4.3;drop=98+262*max(0,1-abs(u-.36)*3.05)+26*sin(u*pi)
  z=540-t*drop;w=71+min((540-z)*.49,40)+29*t;x,y=-w*sin(a),-.81*w*cos(a)+6*t
  q=ease((533-z)/200);return x*(1.24+.32*q),y*(1.34+.42*q),z
 n='Runway tail'
 us=(0,.13,.26,.36,.48,.60,.78,1)
 f.grid(n,n,[[P(edge(.16+4.3*u,t))for u in us]for t in (0,.38,.72,1)],lambda i,j:RUSSET if i==2 and j in (0,1,2) else ORANGE)
 n='Right patch pocket'
 for k in (0,.56):
  f.grid(n+str(k),n,[[P(Vector(edge(a,t))*Vector((1.011,1.011,1)))for a in (.39,.93,1.455)]for t in (.22+k,.382+k)],GRAPHITE)
 # The four-spoke boot follows the actual runway sole and ankle rings, with its toe forward.
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' runway boot'
  f.grid(n,n,[[P((s*(67+x-y*.17),y,z))for x,y in [(-w,c-h),(w,c-h),(w,c+h),(-w,c+h)]]for z,w,h,c in [(0,27,64,-32),(25,30,62,-29),(52,24,36,-8),(132,30,31,0)]],lambda i,j:HIDE if i else C('795235'),True,True)
  n=side+' knee cap'
  f.make(n,n,[P((s*(67+x),y,z))for x,y,z in [(0,-45,302),(21,-42,283),(22,-44,250),(0,-45,230),(-22,-44,250),(-21,-42,283),(0,-47,266)]],[(i,(i+1)%6,6)for i in range(6)],GRAPHITE)
 n='Smoke glasses'
 for s in (-1,1):
  rim=[(s*x,-59+.009*x*x,816+z+.11*x)for x,z in [(4,0),(10,8),(22,10),(39,0),(31,-8),(17,-9)]]
  f.make(n+str(s),n,[P(q)for q in rim],[(0,1,2,3,4,5)],GRAPHITE)
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30
 bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for t in rig.animation_data.nla_tracks:t.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);details(f,d);parts=f.parts;wings=[];caps=MID if d==40 else FAR
 skip={'Left feelers','Right feelers'}

 for o in old:
  name=o.name
  if name.endswith(' wing'):membrane(o,d);wings.append(o);continue
  if name in skip or not caps.get(name):bpy.data.objects.remove(o,do_unlink=True);continue
  if d==120 and name.endswith('hand'):hull(o,rig)
  else:components(o,limit=.006 if d==40 else .009,largest_only=d==120 and name not in ('Rope bun','Smoke glasses','Chart pouch','Joined seat and folded trousers','Shoulders and continuous sleeves','Left runway boot','Right runway boot','Left lapel','Right lapel'))
  reduce(o,caps[name]);normalize(o);o['source_section']=name;parts.append(o)
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))}
 bpy.ops.object.select_all(action='DESELECT')
 for o in parts:
  n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free();o.data.update();bounded_uv(o)
  o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
  for p in o.data.polygons:p.material_index=0
  o.data.calc_loop_triangles();tagpart(o,labels,n);o.select_set(True);print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts+wings);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'V103 distance {d}m opaque';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()});del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in [rig,mesh,*wings]:o.select_set(True)
 for o in scene.objects:
  if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'V103.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
