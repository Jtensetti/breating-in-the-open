"""V102 Steam Valve Cleaner: independent named LOD section fitting for working valves,
translucent orange cooling shell, thick exposed-finger gloves, and curling tail."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,normalize,hull
from copy_lod_clips import copy_clips,read,write
from math import sin,cos,tau,pi,sqrt
NEAR=ROOT/'rigged/V102.glb';EXPECTED='ef8fb73ba0c6075db8056b605920bc432f5932e15c7165ffc99c8cf93265db0c'
U=1120/900
def p(x,y,z):return Vector((x*U,y*U,z*U))
def ease(x):
 t=max(0,min(1,x));return t*t*(3-2*t)
def seal(v,d):
 # Apply the approved rig's inward hose refit (finish_knyt_women), then
 # allow a modest extra clearance because low-resolution shell faces are chordal.
 q=v.copy();z=q.z/U
 q.y*=(1-.21*ease((z-173)/41)-.16*ease((z-394)/36))*(.94 if d==40 else .90)
 return q
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Angular binding':135,'Brass riser':100,'Cheek scales':175,'Coat braid':80,'Fixed grille':0,'Flow wheel':0,'Return wheel':0,'Grasping tail':330,'Hip harness':125,'Jacket body':350,'Skull':310,'Smile':115,'Storm collar':125,'Tail scutes':90,'Throat':100,'Vest piping':48,'Wrist gauge':30}
FAR={'Angular binding':0,'Brass riser':18,'Cheek scales':0,'Coat braid':0,'Fixed grille':0,'Flow wheel':0,'Return wheel':0,'Grasping tail':86,'Hip harness':20,'Jacket body':66,'Skull':78,'Smile':8,'Storm collar':18,'Tail scutes':0,'Throat':18,'Vest piping':0,'Wrist gauge':0}
for side in ('Left','Right'):
 for sec,mid,far in [('boot shaft',120,25),('case strap',18,0),('coolant',0,0),('cooling shell',150,56),('eye',215,26),('guard',155,26),('hand',100,18),('leg',100,16),('shoe',115,24),('sleeve',125,28),('thigh case',68,16)]:
  MID[side+' '+sec]=mid;FAR[side+' '+sec]=far
def annulus(f,name,x,y,z,r,d,col):
 k=12 if d==40 else 6
 f.grid(name+' rim',name,[[p(x+r*rr*sin(tau*j/k),y+depth,z+r*rr*cos(tau*j/k)) for j in range(k)]for rr,depth in ([(1,7),(1,0),(.68,-2)] if d==40 else [(1,0),(.62,-1)])],rgb(col),True,False)
 for j in range(5 if d==40 else 3):
  a=tau*j/(5 if d==40 else 3)
  f.make(name+' spoke '+str(j),name,[p(x+2*cos(a),y-1,z-2*sin(a)),p(x-2*cos(a),y-1,z+2*sin(a)),p(x+r*sin(a)-2*cos(a),y-1,z+r*cos(a)+2*sin(a)),p(x+r*sin(a)+2*cos(a),y-1,z+r*cos(a)-2*sin(a))],[(0,1,2,3)],rgb(col))
def rebuild(f,d):
 # The upper and lower controls remain distinct and are separately skinned. Fixed grille never substitutes for the turning wheel.
 for name,x,y,z,r in [('Flow wheel',63,-120,604,20),('Return wheel',46,-111,546,16)]:
  annulus(f,name,x,y,z,r,d,'bb8a35')
 n='Fixed grille';k=10 if d==40 else 6
 f.grid('Fixed dark inlet',n,[[p(-26+rr*32*sin(tau*j/k),yy,630+rr*31*cos(tau*j/k))for j in range(k)]for rr,yy in ((.93,-115),(.48,-124),(.05,-126))],rgb('57483b'),True,True)
 for i in range(-2,3) if d==40 else (-1,1):
  w=20-2*i*i
  f.make('Fixed grille bar',n,[p(-26-w,-128,630+7*i-1.6),p(-26+w,-128,630+7*i-1.6),p(-26+w,-128,630+7*i+1.6),p(-26-w,-128,630+7*i+1.6)],[(0,1,2,3)],rgb('b5a68e'))
 for side,s in [('Left',1),('Right',-1)]:
  n=side+' coolant';x=s*70
  for back in (False,True):
   sign=1 if back else -1
   # Direct sample of v102.legs() source centerline. The reducing section keeps
   # both front and rear runs; far crosses retain visibility without tiny brass ferrules.
   tube=[p(x+s*u,sign*y,z) for u,y,z in [(0,30,187),(3,50,207),(-17,54,248),(-15,53,277),(1,57,311),(13,56,350),(13,58,387),(-7,56,418),(-19,41,446)]]
   if d==40:
    rows=[]
    for i,pt in enumerate(tube):
     t=(tube[min(i+1,8)]-tube[max(0,i-1)]).normalized();a=t.cross(Vector((0,1,0))).normalized();b=t.cross(a).normalized()
     rows.append([seal(pt+8*U*(a*cos(tau*j/6)+b*sin(tau*j/6)),d) for j in range(6)])
    f.grid(n+str(back),n,rows,lambda i,j:rgb('aa8759' if i in (1,3,5,7) else 'e2d5a5'),True,True)
   else:
    # Front and rear coolant retain a broad pale conductive strip under the shell,
    # matching the actual serpentine path and preserving per-joint weights.
    ribbon(f,n+str(back),n,[seal(q,d) for q in tube[0:9:2]],8*U,rgb('e2d5a5'))
def binding(f,jacket):
 # The far shell is chordal, so the trim is projected onto its actual
 # reduced triangles rather than straddling a hollowed surface.
 coords=[jacket.matrix_world@v.co for v in jacket.data.vertices]
 tris=[tuple(q.vertices) for q in jacket.data.loop_triangles]
 tree=BVHTree.FromPolygons(coords,tris,all_triangles=True)
 n='Angular binding'
 path=[(-54,458),(-33,504),(-45,555),(9,596),(71,629)]
 for sign in (-1,1):
  rows=[]
  for i,(x,z) in enumerate(path):
   x0,z0=path[max(i-1,0)];x1,z1=path[min(i+1,4)];v=Vector((-(z1-z0),x1-x0)).normalized()*4.6
   row=[]
   for side in (-1,1):
    xx=x+side*v.x;zz=z+side*v.y
    for up in (0,10,20,30,40):
     hit,_,_,_=tree.ray_cast(p(xx,sign*900,zz+up)/1000,Vector((0,-sign,0)))
     if hit is not None:break
    assert hit is not None,(xx,zz,sign)
    row.append(hit*1000+Vector((0,sign*2.8,0)))
   rows.append(row)
  f.grid('Angled vest binding '+str(sign),n,rows,rgb('926847'),False,False)

def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts

 rebuild(f,d)
 if d==120:f.source('Angular binding')
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep original sections unless a closed shell was reconstructed; omit small decorative fragments only.
    components(o,limit=.0025 if d==40 else .0015)
    if d==120 and n.endswith(' hand'):hull(o,rig)
    reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 if d==120:binding(f,next(o for o in parts if o['source_section']=='Jacket body'))
 for o in parts:
    n=o['source_section'];
    if n in ('Flow wheel','Return wheel'):
        o.data.materials.clear();o.data.materials.append(bpy.data.materials['Hardware'])
        for face in o.data.polygons:face.material_index=0
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o)
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'V102 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'V102.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_vertex_color='ACTIVE',export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
