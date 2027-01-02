"""S102 Charge Master: individually fitted rounded skull/goggles, blown sleeves,
charge pack, pearlescent cuffs, cyan harness and retained rigged tail."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,normalize
from copy_lod_clips import copy_clips,read,write
from math import sin,cos,tau,pi,sqrt
NEAR=ROOT/'rigged/S102.glb';EXPECTED='d86b11dc4990e4da681cda2ce6e880548eac61e2ec146bbfcb693686a87dcb2b'
U=1120/900
def p(x,y,z):return Vector((x*U,y*U,z*U))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Battery':0,'Cheek scales':210,'Goggle frames':0,'Grasping tail':420,'High collar':0,'Jacket body':350,'Left eye':260,'Right eye':260,'Pack charge':65,'Power strip':120,'Seat':85,'Skull':320,'Smile':180,'Tail scutes':90,'Throat':110,'Webbing':200,'Zip':80}
FAR={'Battery':0,'Cheek scales':0,'Goggle frames':0,'Grasping tail':114,'High collar':0,'Jacket body':0,'Left eye':26,'Right eye':26,'Pack charge':10,'Power strip':0,'Seat':22,'Skull':72,'Smile':12,'Tail scutes':0,'Throat':22,'Webbing':0,'Zip':12}
for side in ('Left','Right'):
 for sec,mid,far in [('hand',140,18),('leg',220,0),('shoe',135,24),('shoe clasp',22,0),('sleeve',220,0),('sleeve inset',58,0),('trouser inset',24,0)]:
  MID[side+' '+sec]=mid;FAR[side+' '+sec]=far
def loft(f,n,rows,k,c,ex=1,warp=None):
 def xy(j,r):
  z,w,h,x,y=r;a=tau*j/k;cs=lambda v:math.copysign(abs(v)**ex,v)
  return p(x+w*cs(sin(a)),y-h*cs(cos(a)),z-(warp(a) if warp else 0))
 f.grid(n,n,[[xy(j,r) for j in range(k)]for r in rows],rgb(c) if isinstance(c,str) else c,True,True)
def rect(f,n,src,pts,col):
 f.make(n,src,[p(*v)for v in pts],[(0,1,2,3)],rgb(col))
def goggle(f,d):
 for s in (-1,1):
  k=16 if d==40 else 8
  def pt(a,r,dep):
   x=r*cos(a);y=dep
   return p(s*56*.99+x*cos(s*.56)-y*sin(s*.56),-88+x*sin(s*.56)+y*cos(s*.56),772+r*sin(a))
  # Annular bands are complete closed contour surfaces, not reduced isolated boltheads.
  rows=[[pt(tau*j/k,r,dep) for j in range(k)]for r,dep in ([(43,-17),(47,-23),(40,-31),(31,-34),(29,-26)] if d==40 else [(47,-23),(30,-34)])]
  f.grid('Goggle annulus','Goggle frames',rows,lambda i,j:rgb(['422d30','684734','c68e35','e99124'][i] if d==40 else 'bd7d32'),True,False)
  ribbon(f,'Goggle headband','Goggle frames',[p(s*x,y,z)for x,y,z in [(91,-91,772),(109,-44,790),(102,2,790),(81,68,775),(15,101,759)]],9*U,rgb('3f2a28'))
 ribbon(f,'Goggle bridge','Goggle frames',[p(-27,-134,775),p(0,-144,782),p(27,-134,775)],6*U,rgb('aa7136'))
def rebuild(f,d):
 goggle(f,d)
 rows=[(496,43,32,0,138),(501,59,39,0,138),(519,64,43,0,138),(579,64,43,0,138),(602,55,34,0,138),(606,46,28,0,138)] if d==40 else [(496,51,35,0,138),(519,64,43,0,138),(579,64,43,0,138),(606,46,28,0,138)]
 loft(f,'Battery',rows,8 if d==40 else 4,lambda i,j:rgb('594b44' if i in (0,2) else 'e6ccb1'),.45)
 rect(f,'Battery rear plate','Battery',[(-41,190,512),(41,190,512),(43,190,546),(-43,190,546)],'423638')
 # Preserve the raised collar rim and open frontal notch.
 rows=[(621,68,67,0,0),(643,101,97,0,0),(675,131,115,0,0),(686,128,112,0,0),(677,114,94,0,0),(646,81,73,0,0),(632,63,63,0,0)] if d==40 else [(621,68,67,0,0),(675,131,115,0,0),(682,118,100,0,0),(632,63,63,0,0)]
 loft(f,'High collar',rows,14 if d==40 else 7,lambda i,j:rgb('bc6112' if i>=len(rows)-3 else 'ffbb0a'),1,lambda a:52*max(0,cos(a))**2)
 if d==40:return
 loft(f,'Jacket body',[(412,109,91,0,0),(451,112,96,0,0),(536,115,107,0,0),(579,121,118,0,0),(631,101,93,0,0),(650,70,68,0,0)],6,lambda i,j:rgb('f5a00a' if j==0 else 'ffbb0a'),.93)
 for s,side in ((1,'Left'),(-1,'Right')):
  loft(f,side+' sleeve',[(404,29,34,s*176,-16),(441,49,54,s*165,-12),(463,56,62,s*162,-7),(527,38,43,s*143,0),(575,49,53,s*132,0),(633,38,43,s*96,0),(643,27,34,s*84,0)],5,'ffbb0a')
  # Pearl sleeve panel is a continuous colored facet sewn onto the golden cuff.
  rect(f,side+' pearl upper',''.join([side,' sleeve inset']),[(s*116,-48,602),(s*151,-49,605),(s*151,-55,570),(s*121,-55,572)],'b3d5eb')
  rect(f,side+' pearl lower',side+' sleeve inset',[(s*146,-64,506),(s*181,-65,507),(s*187,-68,470),(s*152,-69,472)],'e1b5b8')
  loft(f,side+' leg',[(45,24,28,s*70,0),(149,23,26,s*70,0),(181,23,28,s*70,0),(198,39,46,s*70,0),(249,55,65,s*70,0),(350,56,66,s*70,0),(448,41,46,s*53,0)],4,lambda i,j:rgb('8f9c45' if i<2 else '344575' if i%2 else '273052'))
  ribbon(f,'Harness shoulder','Webbing',[p(s*x,y,z)for x,y,z in [(19,-113,541),(63,-116,576),(95,-61,651),(96,0,668),(93,66,663),(41,117,612),(0,121,581)]],12*U,rgb('3f2a28'))
  ribbon(f,'Turquoise conductor','Power strip',[p(s*x,y,z)for x,y,z in [(75,-118,599),(98,-52,674),(96,0,683),(93,70,678),(41,134,620),(0,139,583)]],7*U,rgb('6ee7ef'))
 ribbon(f,'Turquoise rear conductor','Power strip',[p(0,139,583),p(0,142,535)],9*U,rgb('6ee7ef'))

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
    components(o,limit=.003 if d==120 else .001)
    reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);
 if d==120 and total>900:
  # Retain exact section provenance; collapse only the smooth reconstructed sleeves and trunk.
  for o in parts:
   if o['source_section'] in ('Jacket body','Left sleeve','Right sleeve','Left leg','Right leg','High collar'):
    reduce(o,max(16,int(len(o.data.loop_triangles)*.72)));normalize(o);bounded_uv(o);o.data.calc_loop_triangles()
  total=sum(len(o.data.loop_triangles) for o in parts)
 print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'S102 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'S102.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
