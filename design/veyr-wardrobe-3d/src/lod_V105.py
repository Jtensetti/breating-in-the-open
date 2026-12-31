"""V105 On the Last Shift. Hornfolk worker, independently skinned abbreviated
steel springs and curled horns. Preserve the asymmetric mechanical left arm,
rigid outer cases and balloon-trouser squat silhouette."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,normalize,hull
from copy_lod_clips import copy_clips,read,write
from math import sin,cos,tau,pi,sqrt
NEAR=ROOT/'rigged/V105.glb';EXPECTED='1aaa5232d473d72b401a83e8f4638d4516290b43849761acd280ffb0b2c4e83a'
U=1775/900
def p(x,y,z):return Vector((x*U,y*U,z*U))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Broad belt':114,'Brows and mouth':184,'Cheeks and nose bridge':308,'Combed hair':146,'Fitted jacket':460,'Left elbow cap':80,'Nape':90,'Orange vest':160,'Short crest':200,'Work collar':90}
FAR={'Broad belt':20,'Brows and mouth':20,'Cheeks and nose bridge':60,'Combed hair':0,'Fitted jacket':0,'Left elbow cap':0,'Nape':12,'Orange vest':0,'Short crest':0,'Work collar':14}
for side in ('Left','Right'):
 for sec,mid,far in [('hand',120,16),('heel coil',0,0),('horn',180,0),('leg',245,54),('shoe',80,16),('shoe laces',26,0),('sleeve',190,35),('tapered ear',65,14),('temple wave',90,0),('tool case',134,0),('trouser darts',52,0),('upper',135,24),('webbing',70,0)]:
  MID[side+' '+sec]=mid;FAR[side+' '+sec]=far
def tube(f,n,pts,radii,k,cols,d):
 rows=[];prior=None;basis=None
 for i,pt in enumerate(pts):
  t=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
  if prior is None:
   ref=Vector((1,0,0)) if abs(t.x)<.8 else Vector((0,1,0));basis=t.cross(ref).normalized()
  else:basis=prior.rotation_difference(t)@basis
  a=basis;b=t.cross(a).normalized();prior=t
  rows.append([pt+radii[i]*(a*cos(tau*j/k)+b*sin(tau*j/k)) for j in range(k)])
 f.grid(n,n,rows,cols,True,True)
def horns(f,s):
 # Actual horn_snow portrait curve adjusted by horn_shift.portrait:
 # broad temple, 5.34-radian rear curl with 1.03 x scale, +6 y and -5 z.
 n=('Left' if s>0 else 'Right')+' horn'
 def center(t):
  a=5.34*t-.71;r=49-28*t
  return p(s*1.03*(34+57*sin(pi*.85*t)),10+r*sin(a),817+r*cos(a))
 steps=(0,.12,.25,.375,.5,.625,.75,.875,1)
 pts=[center(t) for t in steps]
 radii=[(23-17*t)*(1.04 if i%2 else 1)*U if i<8 else .75*U for i,t in enumerate(steps)]
 tube(f,n,pts,radii,4,lambda i,j:rgb('77513b' if i%2==0 else '573826'),120)
def springs(f,s,d):
 n=('Left' if s>0 else 'Right')+' heel coil'
 steps=25 if d==40 else 15
 ts=[i/(steps-1) for i in range(steps)]
 pts=[p(s*84+12*sin(7*pi*t),29+11*cos(7*pi*t),15+34*t) for t in ts]
 # 40m retains four faces around each turn, far three; all turns remain
 # distinct and use the exact approved near-export weights.
 if d==40:
  tube(f,n,pts,[2.65*U]*steps,4,rgb('bdbdb7'),d)
 else:
  # Two orthogonal continuous strips around the helical centerline produce
  # thickness from every view and preserve the spring's real compression.
  for axis in (0,1):
   rows=[]
   for i,(pt,t) in enumerate(zip(pts,ts)):
    a=Vector((sin(7*pi*t),cos(7*pi*t),0)) if axis==0 else Vector((0,0,1))
    rows.append([pt-2.65*U*a,pt+2.65*U*a])
   f.grid(n+' strip '+str(axis),n,rows,rgb('bdbdb7'),False,False)
def cases(f,s):
 n=('Left' if s>0 else 'Right')+' tool case';x=s*151
 # Direct superellipse profile of the rigid tan/coal cases at the outer thigh.
 # Closed gussets leave the lid top at its authored height for the reaching hand.
 rows=[]
 for z,w,h in ((286,14,32),(300,18,43),(415,18,39)):
  rows.append([p(x+w*.87*a,-7+h*.87*b,z)for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))])
 f.grid(n,n,rows,lambda i,j:rgb('d2a369' if s>0 else '52362b'),True,True)
def vest_seams(f):
 n='Orange vest'
 # Simplified zip and distinctive angular rear panel seam. Fitted jacket is kept.
 for s in (-1,1):
  ribbon(f,n+' zip'+str(s),n,[p(s*x,y,z) for x,y,z in [(29,-47,580),(29,-59,650),(29,-42,726)]],2.7*U,rgb('524037'))
  ribbon(f,n+' back'+str(s),n,[p(s*x,y,z) for x,y,z in [(0,44,721),(17,61,682),(36,60,664),(78,45,634)]],3.7*U,rgb('c5a380'))
def webbing(f,s):
 n=('Left' if s>0 else 'Right')+' webbing'
 for side,coords,w in (('front',[(64,-44,545),(77,-58,500),(97,-59,454),(119,-28,418),(151,-27,401)],8),('back',[(46,64,537),(72,62,491),(107,51,441),(151,24,395)],8)):
  pts=[p(s*x,y,z) for x,y,z in coords]
  ribbon(f,n+' '+side,n,pts,w*U,rgb('986433'))
def jacket(f):
 # The far decimated color islands obscured the orange vest opening.
 # Draft the real six-ring torso with explicit center-front skin wedge and
 # charcoal lower region. Angular cuts follow the source sections.
 n='Fitted jacket'
 angles=[-22.5,22.5,65,112.5,157.5,202.5,247.5,295]
 rows=[]
 for i,(z,w,h,y) in enumerate([(442,68,54,3),(514,79,59,0),(578,55,44,0),(650,71,68,-9),(702,86,49,0),(725,32,32,0)]):
  rows.append([p(1.25*w*sin(math.radians(a))*1.065,y-1.10*h*cos(math.radians(a))*1.065,z+(22*abs(cos(math.radians(a)))**4 if i==0 else 0)) for a in angles])
 f.grid(n,n,rows,lambda i,j:rgb('302420' if i==0 else 'a6603c' if i==1 or j==0 else '52362b' if i==2 and j in (2,6) else 'c64b13'),True,True)
def hair(f):
 n='Short crest';N=6
 rows=[]
 for i,t in enumerate((.05,.60,1.0)):
  row=[]
  for j in range(N):
   a=tau*j/N;phi=t*(1.68-.71*cos(a))
   # The near pattern's 0.97 and 1.17 head-width transformations are baked.
   # Enlarge only the crown cap slightly to keep the pale hair over the skull.
   row.append(p(1.1349*52*sin(phi)*sin(a),6-60*sin(phi)*cos(a),823+72*cos(phi)+(7 if i==0 else 0)))
  rows.append(row)
 f.grid(n,n,rows,lambda i,j:rgb('e1c49b' if j%2 else 'fff0ca'),True,False)
 f.make(n+' top',n,rows[0],[(0,1,2),(0,2,3),(0,3,4),(0,4,5)],rgb('fff0ca'))
 # Forward pale crest follows the nine source locks, condensed into a
 # coherent pointed strip rather than leaving the forehead visually bald.
 f.make(n+' forward tuft',n,[p(-22,-47,856),p(22,-47,856),p(20,-42,880),p(0,-29,900),p(-18,-42,881),p(0,-53,877)],[(0,1,5),(1,2,5),(2,3,5),(3,4,5),(4,0,5)],rgb('fff0ca'))
def rebuild(f,d):
 for s in (-1,1):
  springs(f,s,d)
  if d==120:
   horns(f,s);cases(f,s);webbing(f,s)
 if d==120:vest_seams(f);jacket(f);hair(f)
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
    components(o,limit=.004 if d==40 else .003,largest_only=d==120 and (n=='Broad belt' or n.endswith((' tool case',' temple wave',' shoe laces',' elbow cap'))))
    if d==120 and n.endswith(' hand'):hull(o,rig)
    reduce(o,cap);normalize(o);
    if d==120 and n.endswith(' shoe'):
        # Correct the measured 1.078 mm far sole collapse, preserving actual heel contact.
        offset=o.matrix_world.inverted().to_3x3()@Vector((0,0,.001079))
        for v in o.data.vertices:v.co+=offset
    o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 
 for o in parts:
    n=o['source_section'];
    if n.endswith(' heel coil'):
        o.data.materials.clear();o.data.materials.append(bpy.data.materials['Hardware'])
        for face in o.data.polygons:face.material_index=0
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o)
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'V105 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'V105.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_vertex_color='ACTIVE',export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
