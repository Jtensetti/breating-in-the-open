"""313 On Frosty Ground: a child-specific skinned distance cut.
Preserve separate translucent UV-mapped wings, the open mitten cuffs and the
whole fitted action. Rebuild the curly hooded winter outfit from plate patterns.
The close source and its animations remain immutable.
"""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector,Matrix
from math import sin,cos,pi,tau,sqrt
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_211 import Fitted,color,uv_project
from lod_112 import components,reduce,proxy,normalize
from copy_lod_clips import copy_clips,read,write
NEAR=ROOT/'rigged/313.glb'
EXPECTED='7ce3ea54f88374daca2db885bcb42f372dd0f9c7761a13548334f5d6c4a1349b'
U=1.23/910
RUST='a34227';HEM='742d1d';SNOW='ffe4b9';THREAD='d39762';CORD='f0bb78';HIDE='6b3b27';GOLD='bc8041';SKIN='de9366';HAIR='662b19'
MID={'Cheeks and nose bridge':235,'Coat placket and knots':80,'Curled crown':335,'Dropped hood':140,'Hood braid':130,
'Joined seat and gathered legs':370,'Joined shoulders sleeves wrists and palms':530,'Neck':28,'Rib knit collar':70,'Smile and eyes':140,'Split under hem':175}
FAR={'Cheeks and nose bridge':64,'Coat placket and knots':8,'Curled crown':60,'Dropped hood':40,'Hood braid':18,
'Joined seat and gathered legs':60,'Joined shoulders sleeves wrists and palms':104,'Neck':0,'Rib knit collar':16,'Smile and eyes':30,'Split under hem':36}
for side in ('Left','Right'):
 for part,mid,far in [('boot and bindings',125,44),('bound slot',38,8),('breech seam',0,0),('cuff piping',22,0),('ear',26,0),
                      ('feelers',56,20),('fingers',48,10),('flaring coat panel',240,40),('fleece and lacing',110,8),
                      ('keeper cord',42,6),('lesser wing',144,24),('long wing',144,24),('quilted knee',66,10),
                      ('ribbed gaiter',46,0),('shearling brace',64,10),('side fasteners',65,6),('snowflake mitten',150,34),('winter star',24,6)]:
  MID[side+' '+part]=mid;FAR[side+' '+part]=far
class Draft(Fitted):
 def add(self,verts,faces,col):super().add([Vector(p)*U/(1.12/900) for p in verts],faces,col)
def ease(t):t=max(0,min(1,t));return t*t*(3-2*t)
def patch(b,rows,col,closed=True):
 n=len(rows[0]);f=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(rows)-1) for j in range(n if closed else n-1)]
 b.add([p for r in rows for p in r],f,col)
def strip(b,pts,width,col):
 # A two-sided ribbon follows the front or side surface; each strip retains a physical width.
 b.add([Vector(p)+Vector((x,0,0)) for p in pts for x in (-width/2,width/2)],[(i*2,i*2+1,(i+1)*2+1,(i+1)*2) for i in range(len(pts)-1)],col)
def tube(b,pts,rs,n,col,closed=False):
 pts=[Vector(p) for p in pts]
 rows=[]
 for i,p in enumerate(pts):
  t=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
  ref=Vector((0,1,0)) if abs(t.y)<.85 else Vector((1,0,0))
  u=t.cross(ref).normalized();v=t.cross(u).normalized()
  r=rs[i] if isinstance(rs,(list,tuple)) else rs
  rows.append([p+r*(u*cos(j*tau/n)+v*sin(j*tau/n)) for j in range(n)])
 if closed:b.rings(rows,n,col)
 else:patch(b,rows,col)
def crown(ob,rig,mid):
 b=Draft();n=24 if mid else 12;nr=9 if mid else 4
 # Scalloped mass with row-dependent curl direction; the broad forehead remains open.
 def cp(a,t):
  edge=1.94-.97*cos(a)+.11*sin(5*a)
  q=.045+(edge-.045)*t; r=1+(0.075 if mid else .038)*sin(11*a+q*7)*sin(q*14)+.042*sin(5*a-q*10)
  return ((62*r+8)*sin(a)*sin(q),5-(69*r+8)*cos(a)*sin(q),819+(76*r+9)*cos(q))
 rows=[[cp(j*tau/n,i/nr) for j in range(n)] for i in range(nr+1)]
 # Close the top, then leave the forehead/ear edge open against the actual head.
 faces=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(nr) for j in range(n)]
 faces.append(tuple(reversed(range(n))))
 b.add([p for row in rows for p in row],faces,lambda i: ['78341d','914324','72301b','a44b25'][(i//n+i)%4] if mid else ['78341d','914324','72301b'][(i//n+i)%3])
 b.apply(ob,rig)
def face(ob,rig):
 b=Draft();n=8
 rows=[(758,12,22,-24),(774,39,47,-12),(796,55,59,-4),(811,55,58,-4),(842,55,61,-1),(871,42,45,3),(885,9,10,2)]
 verts=[]
 for z,w,d,y in rows:
  for j in range(n):
   a=tau*j/n;nose=10 if z==811 and j==0 else 0
   verts.append((w*sin(a),y-d*cos(a)-nose,z))
 fs=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(rows)-1) for j in range(n)]
 fs.extend([tuple(reversed(range(n))),tuple((len(rows)-1)*n+j for j in range(n))])
 b.add(verts,fs,SKIN);b.apply(ob,rig)
def eyes(ob,rig):
 b=Draft()
 for s in (-1,1):
  def eye(x,d,z):return (s*(21+.9*x+.43*d),-56.5+.43*x-.9*d,819+z)
  v=[eye(0,6,0)]+[eye(12*cos(j*tau/6),3,6*sin(j*tau/6)) for j in range(6)]
  b.add(v,[(0,j+1,(j+1)%6+1) for j in range(6)],lambda i:'322018' if i in (0,1,3,4) else 'e9c6a5')
  b.add([eye(-11,3,12),eye(0,5,16),eye(11,2,12),eye(0,5,13)],[(0,1,2,3)],HAIR)
 strip(b,[(-17,-62,786),(0,-66,783),(17,-62,786)],2.3,'7c3123')
 b.apply(ob,rig)
def braid(ob,rig,mid):
 b=Draft();p=[(0,60+76*sin(j*.126)-16*ease((747-(815-j*10))/60),815-j*10) for j in (range(0,13) if mid else (0,3,6,9,12))]
 if mid:
  for s in (-1,1):
   tube(b,[Vector(v)+Vector((s*9*sin(j*1.52),s*4*cos(j*1.52),0)) for j,v in enumerate(p)], [11-j*.48 for j in range(len(p))],4,HAIR if s==1 else 'a04d29')
 else:tube(b,p,[17,16,14,12,8],3,'7d3b20')
 b.apply(ob,rig)
def antenna(ob,rig,s,mid):
 b=Draft()
 for j in range(2):
  ps=[(35,-32,864),(53,-41,896-12*j),(80,-39,919-31*j),(104+14*j,-30,919-38*j),(119+16*j,-13,903-38*j)]
  if mid:tube(b,[(s*x,y,z) for x,y,z in ps],[2.5,2.1,1.8,1.6,2.4],4,'b46831')
  else:
   # Three-point visible copper ribbon, not two missing curved wires.
   vv=[Vector((s*x,y,z)) for x,y,z in [ps[0],ps[1],ps[3],ps[4]]]
   strip(b,vv,3.8,'b46831')
   b.add([p+Vector((0,d,0)) for p in vv for d in (-1.6,1.6)],[(i*2,i*2+1,(i+1)*2+1,(i+1)*2) for i in range(len(vv)-1)],'b46831')
 b.apply(ob,rig)
def boot(ob,rig,s,mid=False):
 b=Draft();x=s*55
 # Fitted toe box with real heel and shaft rather than a decimated sole sliver.
 n=7 if mid else 5
 b.loft([(0,33,65,x,-31),(12,36,68,x,-33),(36,34,63,x,-30),(59,31,43,x,-11),(96,31,36,x,0),(139,37,42,x,0)] if mid else [(0.04,31,63,x,-31),(37,34,63,x,-30),(62,31,35,x,-5),(139,37,42,x,0)],n,lambda i:'492820' if i<n else '87543a',.72)
 b.apply(ob,rig)
def knee(ob,rig,s):
 b=Draft();n=8
 v=[(s*57,-58.5,249)]+[(s*57+32*sin(j*tau/n),-58+.013*(32*sin(j*tau/n))**2+.007*(34*cos(j*tau/n))**2,249+34*cos(j*tau/n)) for j in range(n)]
 b.add(v,[(0,j+1,(j+1)%n+1) for j in range(n)],'bb772f');b.apply(ob,rig)
def fleece(ob,rig,s):
 b=Draft();n=5
 patch(b,[[(s*55+w*sin(j*tau/n),-d*cos(j*tau/n),z) for j in range(n)] for z,w,d in ((130,39,44),(151,40,44))],SNOW)
 b.apply(ob,rig)
def hood(ob,rig,mid):
 b=Draft();n=18 if mid else 10
 vals=[(698,86,88),(711,95,96),(727,93,97)] if mid else [(698,86,88),(725,93,97)]
 # Lowered hood's broad sloped front edge turns into a raised back bowl.
 rows=[]
 for z,w,d in vals:
  rows.append([(w*sin(j*tau/n),9-d*cos(j*tau/n),z+42*sin(j*pi/n)**2+15*sin(j*tau/n)**2) for j in range(n)])
 patch(b,rows,lambda i:HEM if i<n else RUST)
 # Wide continuous folded rear hood sack above wing pivots.
 n2=12 if mid else 6
 b.loft([(675,12,10,0,81),(698,76,51,0,70),(735,89,47,0,54)],n2,RUST)
 b.apply(ob,rig)
def rib(ob,rig):
 b=Draft();n=6
 patch(b,[[(w*sin(j*tau/n),-d*cos(j*tau/n),z) for j in range(n)] for z,w,d in ((709,49,44),(752,38,37))],'d1a878')
 b.apply(ob,rig)
def panel_point(s,a,z,h=0,under=False):
 rr=[(323,121,94),(343,122,95),(371,120,94),(412,114,90),(471,112,86),(495,106,82),(518,89,74),(530,83,70)]
 for u,v in zip(rr,rr[1:]):
  if z<=v[0]:break
 t=max(0,min(1,(z-u[0])/(v[0]-u[0])));w,d=[p+(q-p)*t for p,q in zip(u[1:],v[1:])]
 if not under:
  w+=5+2*cos(8*a)+h;d+=5+2*cos(8*a)+h;z+=4*cos(2*a)
 else:w+=h;d+=h
 extra=ease((460-z)/113);margin=-.047*ease((z-372)/45) if under else .081*ease((484-z)/54)
 return (s*w*sin(a)*(1+.17*extra+margin),-d*cos(a)*(1+.30*extra+margin),z+9*ease((374-z)/47))
def panels(ob,rig,s,mid):
 b=Draft();n=20 if mid else 9
 angles=[.032+(pi-.032)*j/(n-1) for j in range(n)]
 rows=[367,377,387,421,475,509,530] if mid else [367,379,446,530]
 patch(b,[[panel_point(s,a,z) for a in angles] for z in rows],lambda i:THREAD if i<n-1 else RUST,False)
 b.apply(ob,rig)
def hem(ob,rig,mid):
 b=Draft();n=18 if mid else 10
 angles=[.16+(pi-.16)*j/(n-1) for j in range(n)]
 for s in (-1,1):
  rows=[323,328,335,348,352,370] if mid else [323,339,366]
  patch(b,[[panel_point(s,a,z,under=True) for a in angles] for z in rows],lambda i:CORD if i<n-1 else HEM,False)
 b.apply(ob,rig)
def mitt(ob,rig,s,mid):
 b=Draft();n=12 if mid else 6
 z=513-13*s
 # Preserve the open cuff geometry after the close-source clearance fitting.
 def ring(h,w,d):
  return [(s*35+1.47*w*sin(j*tau/n),-143-1.91*d*cos(j*tau/n),z+35+1.44*(h-35)) for j in range(n)]
 rows=[(-38,6,6),(-32,16,13),(-21,20,16),(1,19,17),(14,16,14),(25,18,16),(35,18,16)] if mid else [(-38,6,6),(-22,19,16),(8,19,17),(35,18,16)]
 patch(b,[ring(h,w,d) for h,w,d in rows],lambda i:THREAD if i>=(len(rows)-2)*n else SNOW)
 # Bottom cap only, never close the cuff into a plug.
 b.add(ring(*rows[0]),[tuple(reversed(range(n)))],SNOW)
 # Distinct side thumb, widened exactly as in the fitted close.
 tcen=s*(35+1.47*17+7)
 if mid:b.loft([(z-20,8,11,tcen,-139),(z+3,12,17,tcen,-139),(z+18,5,8,tcen,-139)],6,SNOW)
 else:b.add([(tcen-s*10,-160,z-15),(tcen+s*12,-150,z+12),(tcen-s*10,-116,z+8)],[(0,1,2)],SNOW)
 b.apply(ob,rig)
def cord(ob,rig,s,mid):
 b=Draft();z=513-13*s
 ps=[(s*(24-11)*t,-87-26*t-42*ease(t),615+(z+35-615)*t) for t in (0,.25,.5,.75,1)]
 if mid:tube(b,ps,4.0,4,SNOW)
 else:strip(b,ps[::2],6,SNOW)
 b.apply(ob,rig)
def star(ob,rig,s,mid):
 b=Draft();z=513-13*s
 # The broad mitten snowflake is flattened ornament, no detached stitch clumps.
 for j in range(6):
  a=j*tau/6
  x=s*35;zz=z-20
  ps=[(x,-181,zz),(x+18*sin(a),-177,zz+18*cos(a))]
  v=Vector(ps[1])-Vector(ps[0]);w=Vector((v.z,0,-v.x)).normalized()*2
  b.add([Vector(ps[0]),Vector(ps[1])+w,Vector(ps[1])-w],[(0,1,2)],'a12e21')
 b.apply(ob,rig)
def brace(ob,rig,s):
 b=Draft()
 for p in [[(s*57,-64,670),(s*77,-54,645),(s*91,-40,615),(s*100,-34,565)],[(0,77,568),(s*35,72,584),(s*74,49,606),(s*90,14,646)]]:
  strip(b,p,14,GOLD)
 b.apply(ob,rig)
def upper(ob,rig):
 b=Draft()
 b.loft([(469,106,82,0,0),(540,82,70,0,0),(642,93,66,0,-1),(686,93,60,0,0),(724,35,34,0,0)],6,RUST)
 for s in (-1,1):
  b.loft([(429,15,20,s*152,-19),(477,33,38,s*143,-10),(560,34,34,s*124,-4),(659,33,39,s*101,15),(688,23,27,s*90,3)],5,lambda i:SNOW if i<5 else RUST)
 b.apply(ob,rig)
def legs(ob,rig):
 b=Draft()
 for s in (-1,1):
  b.loft([(138,35,39,s*55,0),(194,44,43,s*55,0),(250,54,49,s*57,-7),(336,42,28,s*49,0),(425,39,24,s*39,0)],5,'615349',.84)
 b.apply(ob,rig)
def hand(ob,rig,s):
 b=Draft();x=s*153
 b.loft([(354,14,14,x,-23),(392,21,18,x,-23),(424,16,17,x,-21)],3,SKIN)
 b.apply(ob,rig)
def fasteners(ob,rig,s):
 b=Draft()
 for z in (432,478,526):
  p=Vector(panel_point(s,.71,z,8))
  b.add([p+Vector((x,-4,z)) for x,z in ((-9,-3),(9,-3),(9,3),(-9,3))],[(0,1,2,3)],GOLD)
 b.apply(ob,rig)
def membrane(ob,d):
    old=ob.data;uv=old.uv_layers.active;lookup={}
    for l in old.loops:
        u,v=uv.data[l.index].uv
        lookup[(round(u*4),round(v*18))]=(l.vertex_index,(u,v))
    assert len(lookup)==95,(ob.name,len(lookup))
    rows=[0,2,5,8,11,14,16,18]
    cols=[0,2,4]
    remap=[lookup[c,r] for r in rows for c in cols];n=len(cols);faces=[]
    for j in range(len(rows)-1):
        for i in range(n-1):
            a=j*n+i; faces.extend([(a,a+1,a+n+1),(a,a+n+1,a+n)])
    gn=[g.name for g in ob.vertex_groups]
    weights=[[(g.group,g.weight) for g in old.vertices[k].groups] for k,uv in remap]
    mesh=bpy.data.meshes.new(ob.name+' sampled membrane');mesh.from_pydata([old.vertices[k].co+Vector((0,.012*min(1,r/3) if d==120 and 'lesser' in ob.name else 0,0)) for (k,_),r in zip(remap,[r for r in rows for c in cols])],[],faces);mesh.update()
    mesh.materials.append(old.materials[0]);uv=mesh.uv_layers.new(name='UVMap')
    for f in mesh.polygons:
        f.use_smooth=True
        for i in f.loop_indices:uv.data[i].uv=remap[mesh.loops[i].vertex_index][1]
    ob.data=mesh
    for name in gn:ob.vertex_groups.new(name=name)
    for i,groups in enumerate(weights):
        for g,w in groups:
            if w>0:ob.vertex_groups[g].add([i],w,'REPLACE')
    normalize(ob);mesh.calc_loop_triangles()
    ob['source_sections']=json.dumps({1:ob.name})
    # original material is double-sided alpha BLEND; keep the packed image.
    print('MEMBRANE',ob.name,d,len(mesh.loop_triangles),flush=True)

def cut(distance):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.render.fps=30
 bpy.ops.import_scene.gltf(filepath=str(NEAR))
 scene=bpy.context.scene;rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for pb in rig.pose.bones:pb.matrix_basis.identity()
 bpy.context.view_layer.update()
 parts=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
 caps=MID if distance==40 else FAR;mid=distance==40
 bpy.ops.object.select_all(action='DESELECT')
 for ob in list(parts):
  name=ob.name;s=1 if name.startswith('Left') else -1
  if not caps.get(name):
   parts.remove(ob);bpy.data.objects.remove(ob,do_unlink=True);continue
  if name.endswith(' wing'):
   # Preserve original texture mapping and material. Middle uses exact sheets;
   # far samples the original grid with exact source texture coordinates.
   if not mid:membrane(ob,distance)
   normalize(ob);ob.data.update();ob.data.calc_loop_triangles();continue
  if name=='Curled crown':crown(ob,rig,mid)
  elif name=='Hood braid':braid(ob,rig,mid)
  elif name.endswith('feelers'):antenna(ob,rig,s,mid)
  elif name.endswith('flaring coat panel'):panels(ob,rig,s,mid)
  elif name=='Split under hem':hem(ob,rig,mid)
  elif name.endswith('keeper cord'):cord(ob,rig,s,mid)
  elif name.endswith('winter star'):star(ob,rig,s,mid)
  elif name.endswith('snowflake mitten'):mitt(ob,rig,s,mid)
  elif not mid and name=='Coat placket and knots':
   b=Draft();strip(b,[(0,-87,515),(0,-78,614),(0,-71,684),(0,-62,699)],5,HEM)
   b.add([(-10,-90,613),(10,-90,613),(10,-90,623),(-10,-90,623)],[(0,1,2,3)],SNOW)
   b.apply(ob,rig)
  elif not mid and name.endswith('bound slot'):
   b=Draft();p=[(s*45,46,675),(s*58,61,660),(s*63,89,637),(s*38,116,623),(s*30,87,642)]
   b.add(p,[(0,1,2,3,4)],GOLD);b.apply(ob,rig)
  elif not mid and name=='Cheeks and nose bridge':face(ob,rig)
  elif not mid and name=='Smile and eyes':eyes(ob,rig)
  elif not mid and name=='Dropped hood':hood(ob,rig,mid)
  elif not mid and name=='Rib knit collar':rib(ob,rig)
  elif not mid and name=='Joined shoulders sleeves wrists and palms':upper(ob,rig)
  elif not mid and name=='Joined seat and gathered legs':legs(ob,rig)
  elif not mid and name.endswith('boot and bindings'):boot(ob,rig,s)
  elif not mid and name.endswith('fleece and lacing'):fleece(ob,rig,s)
  elif not mid and name.endswith('quilted knee'):knee(ob,rig,s)
  elif not mid and name.endswith('shearling brace'):brace(ob,rig,s)
  elif not mid and name.endswith('fingers'):hand(ob,rig,s)
  elif not mid and name.endswith('side fasteners'):fasteners(ob,rig,s)
  else:components(ob,limit=.008 if name in ('Smile and eyes','Coat placket and knots') else .015 if mid else .024)
  reduce(ob,caps[name]);normalize(ob);ob.data.validate()
  if 'boot and bindings' in name:
   zmin=min(v.co.z for v in ob.data.vertices)
   for v in ob.data.vertices:
    if v.co.z<zmin+.007:v.co.z=max(.00005,v.co.z-zmin+.00005)
  ob.data.calc_loop_triangles();uv_project(ob)
  assert len(ob.data.polygons)>0,name
  if not mid:
   ob.data.materials.clear();ob.data.materials.append(bpy.data.materials['Dyed surfaces'])
   for f in ob.data.polygons:f.material_index=0
  print('PART',distance,name,len(ob.data.loop_triangles),flush=True)
 count=sum(len(o.data.loop_triangles) for o in parts)
 print('LOD',distance,count,flush=True)
 assert count<=(5000 if mid else 900),count
 labels={i+1:n for i,n in enumerate(sorted(o.name for o in parts))}
 opaque=[o for o in parts if not o.name.endswith(' wing')]
 wings=[o for o in parts if o.name.endswith(' wing')]
 assert len(wings)==4
 for ob in opaque:
  tag=ob.data.attributes.new('_SECTION','FLOAT','POINT')
  tag.data.foreach_set('value',[float(next(k for k,n in labels.items() if n==ob.name))]*len(tag.data))
  ob.select_set(True)
 bpy.context.view_layer.objects.active=opaque[0];bpy.ops.object.join()
 mesh=bpy.context.object;mesh.name=f'313 distance {distance}m';mesh['source_sections']=json.dumps(labels)
 bpy.ops.object.select_all(action='DESELECT')
 for o in [mesh,rig]+wings:o.select_set(True)
 for o in scene.objects:
  if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{distance}m'/'313.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,
 export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,
 export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
 export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 # A 180-degree glove-bone quaternion can change sign on Blender round-trip;
 # q and -q denote exactly the same rest transform. Canonicalize only that
 # mathematical equivalence before the shared exact animation copier.
 ng,_=read(NEAR);lg,lb=read(out)
 refs={ng['nodes'][i]['name']:ng['nodes'][i] for i in ng['skins'][0]['joints']}
 for i in lg['skins'][0]['joints']:
  dst=lg['nodes'][i];a=refs[dst['name']].get('rotation',[0,0,0,1]);b=dst.get('rotation',[0,0,0,1])
  if max(abs(x+y) for x,y in zip(a,b))<.0002:dst['rotation']=[-v for v in b]
 write(out,lg,lb)
 copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for distance in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(distance)
