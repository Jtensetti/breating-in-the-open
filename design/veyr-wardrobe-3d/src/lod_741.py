"""741 Pilot of the Narrows: fitted asymmetric right mantle, open V coat tails, red sash and articulated brush."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart
from lod_112 import components,reduce,normalize
from copy_lod_clips import copy_clips,read,write
from finish_fox import chain,ease,mix
from v207 import surface
from math import sin,cos,tau,pi
NEAR=ROOT/'rigged/741.glb';EXPECTED='a713f11f82d7c0154e4d46654729c0b3eda40b16402ca89bc2f6917b50c94c74'
U=1750/906
def p(x,y,z):return Vector((x*U,y*U,z*U))
def rgb(code):
 return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Bottle green coat':300,'Brick red hip wrap':240,'Crossover fly':180,'Four knotted frogs':140,'Gaze':00,'High split collar':125,'Mask and ruff':400,'Paired sailor leaves':115,'Pale cheek tufts and throat':90,'Seat':20,'Short pilot mantle':220,'Star compass':65,'Tufted ears':144,'White-tipped brush':350,'Woven sash ends':270}
FAR={'Bottle green coat':65,'Brick red hip wrap':0,'Crossover fly':0,'Four knotted frogs':0,'Gaze':0,'High split collar':18,'Mask and ruff':0,'Paired sailor leaves':0,'Pale cheek tufts and throat':0,'Seat':8,'Short pilot mantle':0,'Star compass':0,'Tufted ears':0,'White-tipped brush':0,'Woven sash ends':0}
for side in ('Left','Right'):
 for n,m,fa in [('bunched sleeve',155,36),('dark forearm and paw',155,32),('deck boot',150,0),('pointed coat tail',250,0),('salt-stained trousers',90,40),('stacked heel and welt and sole',74,0)]:
  MID[side+' '+n]=m;FAR[side+' '+n]=fa
def brush(f):
 n='White-tipped brush'
 rows=[(129,2,2,1,132),(156,16,19,1,138),(196,31,34,2,146),(237,42,45,2,148),(290,48,50,1,145),(344,45,48,0,137),(384,39,42,0,123),(429,29,30,0,108),(469,20,20,0,84),(497,11,14,0,40)]
 levels=[497,473,437,384,341,272,199]
 def weight(z):
  k=next((k for k in range(6) if z>=levels[k+1]),5)
  return chain(['brush_%02d'%i for i in range(7)],k+(levels[k]-z)/(levels[k]-levels[k+1]))
 f.grid(n,n,[[p(x+w*sin(j*tau/5),y-d*cos(j*tau/5)+33*ease((468-z)/165),z) for j in range(5)] for z,w,d,x,y in rows],lambda i,j:rgb('f6dfbd' if i<4 else 'ae461c' if j%2 else 'b75d29'),True,True,explicit=[weight(z) for z,*_ in rows for _ in range(5)])
def boots(f):
 for sign,side,suffix in ((1,'Left','.L'),(-1,'Right','.R')):
  n=side+' deck boot'
  # Two fitted lofts follow the sculpt's short ankle shaft and forward welt.
  rows=[(0,29,57,61,-23),(20,31,62,61,-23),(55,23,30,58,1),(102,27,30,56,4),(164,31,37,56,5)]
  f.grid(n,n,[[p(sign*(x+w*sin(tau*j/5)),y-h*cos(tau*j/5),z) for j in range(5)] for z,w,h,x,y in rows],lambda i,j:rgb('251f21' if i==0 else '573b30' if i!=3 else '694a38'),True,True,explicit=[mix('foot'+suffix,'shin'+suffix,ease((z-50)/55)) for z,*_ in rows for _ in range(5)])
  # Independent heel and welt retained as an explicit closed shallow block.
  n=side+' stacked heel and welt and sole';rows=[(0,23,24,58,15),(15,24,25,58,15)]
  f.grid(n,n,[[p(sign*(x+w*sin(tau*j/4)),y-h*cos(tau*j/4),z) for j in range(4)] for z,w,h,x,y in rows],rgb('312424'),True,True,explicit=[{'foot'+suffix:1} for _ in range(8)])
def lower(s,a,z,h=0):
 skirt=[(252,115,91,0,2),(320,112,88,0,3),(391,104,80,0,4),(438,92,76,0,6),(487,82,71,0,4),(536,69,54,0,2)]
 x,y,z=surface(skirt,s*a,z,h+.007*(531-z)*sin(11*s*a))
 drop=ease((522-z)/138)
 return x*(1+.12*drop),y*(1+(.21 if y<0 else .025)*drop),z
def panels(f):
 for s,Side,suf in ((1,'Left','.L'),(-1,'Right','.R')):
  n=Side+' pointed coat tail'
  def pt(t,v,h=0):
   if t<.69:a=-.05+t*3.48;z=331-58*t/.69+6*cos(pi*t/.69)
   else:q=(t-.69)/.31;a=-.05+.69*3.48;a+=q*(pi-a);z=267+254*(1-max(0.,1-q)**2.1)
   return lower(s,a,z+(528-z)*v,2*s+h)
  # Rear V is explicitly sampled, not collapsed to a single chord.
  f.grid(n,n,[[p(*pt(t,v)) for t in (0,.16,.34,.52,.69,.83,1)] for v in (0,.45,1)],rgb('29443f'))
  f.grid(n+' pale bound edge',n,[[p(*pt(t,v,1.5)) for t in (0,.16,.34,.52,.69,.83,1)] for v in (0,.045)],rgb('ca965c'))
 n='Crossover fly'
 def pt(t,u): 
  a=-1.52+2.18*t;z=309+200*t**1.25
  return lower(1,a,z+(531-z)*u,7)
 f.grid(n,n,[[p(*pt(t,u)) for t in (0,.25,.5,.75,1)] for u in (0,.06,1)],lambda i,j:rgb('ca965c' if i==0 else '243938'))
def mantle(f):
 n='Short pilot mantle'
 up=[(-34,-56,696),(-48,-46,717),(-63,-32,730),(-67,0,734),(-64,34,731),(-45,42,716),(-33,39,710)]
 low=[(-35,-58,695),(-82,-56,638),(-125,-42,615),(-141,0,610),(-121,47,622),(-76,53,637),(-9,59,663)]
 def q(i,v,h=0):
  t=i/6;nrm=Vector((-sin(t*pi),-cos(t*pi),0));x,y,z=Vector(up[i]).lerp(Vector(low[i]),v)+nrm*(h+sin(v*pi)*(20*sin(pi*t)**.55+max(0,t-.65)*16))+Vector((0,0,3*sin(t*pi*10)*v))
  follow=ease((-x-35)/51)
  return p(x-16*follow,y*(1+.23*follow),z+8*follow)
 f.grid(n,n,[[q(i,v) for i in range(7)] for v in (0,.52,.91,1)],lambda i,j:rgb('f6d5aa' if i==2 else '292338'))
 n='Paired sailor leaves'
 # A broad zig-zag pale edge preserves navigation cue at far scale.
 f.grid(n,n,[[q(i,v,2.4) for i in range(7)] for v in (.73,.84)],lambda i,j:rgb('d8bc91' if j%2 else 'e5a667'))
def sash(f):
 n='Woven sash ends'
 for k in range(2):
  def pt(v,u):
   a=.68-.307*k+.16*u+.17*v;z=524-u*(225-52*k)+v*(8-17*k)
   return p(*lower(1,a,z,11+8*k+3*cos(v*5)+3*sin(u*6)))
  f.grid(n+str(k),n,[[pt(v,u) for v in (-1,0,1)] for u in (0,.47,.86,1)],lambda i,j:rgb('ca965c' if i==2 else 'b0442f' if k else '793127'))
def trim(f):
 n='Brick red hip wrap';rows=[(514,81,69,2),(535,76,62,2),(557,72,61,1),(575,66,57,1)]
 f.grid(n,n,[[p(w*sin(tau*j/6),y-d*cos(tau*j/6),z+5*sin(j*tau/6+i)) for j in range(6)] for i,(z,w,d,y) in enumerate(rows)],lambda i,j:rgb(['793127','b0442f','ac4a2d'][i]),True)
 n='Four knotted frogs'
 for z,w,d,y in ((587,58,50,0),(615,65,58,-6),(643,70,65,-10),(671,68,59,-5)):
  f.grid(n+str(z),n,[[p(x,y-d+3*(x/18)**2-7,z+t) for x in (-19,19)] for t in (-2.5,2.5)],rgb('b89058'))
 n='Star compass';pts=[p(-37+13*cos(tau*j/6),-65,696+13*sin(tau*j/6)) for j in range(6)]
 f.make(n,n,pts,[(0,1,2,3,4,5)],rgb('d49c49'))
def face(f):
 # The far decimated head separated little ear islands. Reconstruct connected,
 # capped skull, throat and muzzle, with stable pastel countershading and
 # distinct ears fitted to the original independent tip bones.
 n='Mask and ruff'
 rows=[(755,23,26,0,-6),(779,40,44,0,-2),(806,48,51,0,1),(835,42,45,0,3),(852,6,9,0,2)]
 f.grid(n+' skull',n,[[p(x+w*sin(j*tau/6),y-d*cos(j*tau/6),z) for j in range(6)] for z,w,d,x,y in rows],lambda i,j:rgb('f6d5aa' if i==0 and j in (0,5) else 'c85b29' if j in (0,5) else 'ac4a2d'),True,True,explicit=[chain(['chest','neck','head'],(z-711)/35) for z,*_ in rows for _ in range(6)])
 rows=[(690,32,29,0,-6),(742,29,28,0,0),(786,39,41,0,2)]
 f.grid(n+' throat',n,[[p(x+w*sin(j*tau/5),y-d*cos(j*tau/5),z) for j in range(5)] for z,w,d,x,y in rows],rgb('ead1af'),True,True,explicit=[chain(['chest','neck','head'],(z-711)/35) for z,*_ in rows for _ in range(5)])
 snout=[(-24,29,25,787),(-59,20,16,781),(-85,8,7,779),(-91,4,4,779)]
 f.grid(n+' muzzle',n,[[p(x*sin(j*tau/5),y,z+h*cos(j*tau/5)) for j in range(5)]for y,x,h,z in snout],lambda i,j:rgb('23151b' if i>=2 else 'b65325' if j in (0,4) else 'fff2e1'),True,True,explicit=[{'head':1} for _ in range(20)])
 for side,suf in ((1,'.L'),(-1,'.R')):
  n='Tufted ears';rows=[(821,18,12,35,2),(856,21,11,37,2),(889,11,6,48,5),(906,1,1,56,5)]
  f.grid(n+suf,n,[[p(side*(x+w*sin(j*tau/4)),y-d*cos(j*tau/4)+6*sin(j*tau/4),z)for j in range(4)]for z,w,d,x,y in rows],lambda i,j:rgb('a95541' if j in (0,3) and i==1 else '76392b' if i==2 else 'ac4a2d'),True,True,explicit=[mix('ear'+suf,'ear_tip'+suf,ease((z-864)/26)) for z,*_ in rows for _ in range(4)])
  n='Gaze';pts=[p(side*x,y,z) for x,y,z in [(12,-48,802),(27,-45,800),(36,-39,810),(19,-47,814)]]
  f.make(n+suf,n,pts,[(0,1,2,3)],rgb('b6813c'),explicit=[{'head':1} for _ in range(4)])
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts

 if d==120:brush(f);boots(f);panels(f);mantle(f);sash(f);trim(f);face(f)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep distinct closure, embroidery, coat and brush groups. Remove small decorative fragments only.
    components(o,largest_only=True) if d==120 and n in ('Bottle green coat','Left salt-stained trousers','Right salt-stained trousers','Left bunched sleeve','Right bunched sleeve','Left dark forearm and paw','Right dark forearm and paw','Gaze','Pale cheek tufts and throat') else components(o,limit=.0001 if any(x in n for x in ('Gaze','brush','ear','knotted frogs','mantle','leaves','Mask and ruff','forearm','welt','hip wrap','sash ends')) else .002)
    reduce(o,cap);normalize(o)
    if n=='Short pilot mantle' or n=='Paired sailor leaves':
     # Preserve clearance of independent right-shoulder cloth after polygon collapse.
     inv=o.matrix_world.inverted()
     for v in o.data.vertices:
      pt=o.matrix_world@v.co;v0=ease((-pt.x-.08)/.12);pt.x-=.004*v0;pt.y*=1+.04*v0;pt.z+=.003*v0;v.co=inv@pt
    if d==40 and ('deck boot' in n or 'welt and sole' in n):
     # Mid decimation removed original planted sole extrema; restore measured
     # 13.714 mm ground height without shifting the upper boot or ankle.
     inv=o.matrix_world.inverted()
     for v in o.data.vertices:
      pt=o.matrix_world@v.co;pt.z-=.013714*(1-ease((pt.z-.039)/.091));v.co=inv@pt
    o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'741 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'741.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
