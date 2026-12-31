"""811 Ice Rescuer of Hullfast: fitted red coat, ochre gores, harness and rigid rescue ring."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart
from lod_112 import components,reduce,normalize
from copy_lod_clips import copy_clips,read,write
from math import sin,cos,tau,pi
from finish_fox import chain,ease,mix
NEAR=ROOT/'rigged/811.glb';EXPECTED='10f5ee00ae434cb87489f765bcfb732fef71ddfbbb45779d70614076b93b45ba'
U=2160/905
def p(x,y,z):return Vector((x*U,y*U,z*U))
def rgb(code):
 return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Back load tab':40,'Bear head and ruff':440,'Brass rescue ring':0,'Broad padded shoulders and body':350,'Chest ruff':90,'Eyes and brows':190,'Front apron':260,'Front buckle and breast tab':65,'Healed brow cut':32,'Integral fur lined hood':330,'Laced bib and drawcords':120,'Large front patch pocket':160,'Load belt and returns':170,'Muzzle and nose':220,'Padded seat':35,'Pale tail':90,'Rounded ears':150,'Short back skirt':220,'Shoulder webbing':170,'Side panels':240}
FAR={'Back load tab':12,'Bear head and ruff':0,'Brass rescue ring':0,'Broad padded shoulders and body':68,'Chest ruff':0,'Eyes and brows':0,'Front apron':42,'Front buckle and breast tab':0,'Healed brow cut':0,'Integral fur lined hood':0,'Laced bib and drawcords':0,'Large front patch pocket':18,'Load belt and returns':0,'Muzzle and nose':0,'Padded seat':12,'Pale tail':24,'Rounded ears':0,'Short back skirt':42,'Shoulder webbing':0,'Side panels':42}
for side in ('Left','Right'):
 for n,m,fa in [('ochre gores',123,20),('paw and claws',150,32),('snow trousers',210,48),('storm sleeve',165,40),('strapped cuff',66,0),('studded ice boot',0,0)]:
  MID[side+' '+n]=m;FAR[side+' '+n]=fa

def ring(f,d):
 n='Brass rescue ring';segments=20 if d==40 else 10; r=6.55
 f.grid(n,n,[[p((33+r*cos(k*tau/4))*sin(j*tau/segments),129+r*sin(k*tau/4),652+(33+r*cos(k*tau/4))*cos(j*tau/segments)) for k in range(4)]for j in range(segments+1)],rgb('b6873e'),True,False,explicit=[{'chest':1} for _ in range((segments+1)*4)])

def face(f):
 n='Bear head and ruff';rows=[(728,65,68,3),(773,71,74,0),(821,65,75,-4),(860,58,60,-5),(891,32,34,0),(898,10,12,0)]
 f.grid(n,n,[[p(w*sin(j*tau/6),y-d*cos(j*tau/6),z)for j in range(6)]for z,w,d,y in rows],lambda i,j:rgb('d4ae83' if i==0 else 'f4debd'),True,True,explicit=[chain(['chest','neck','head'],(z-702)/36) for z,*_ in rows for _ in range(6)])
 n='Muzzle and nose';rows=[(-50,829,35,34),(-90,823,30,26),(-120,826,16,15),(-134,832,9,7)]
 f.grid(n,n,[[p(w*sin(j*tau/5),y,z+h*cos(j*tau/5)) for j in range(5)]for y,z,w,h in rows],lambda i,j:rgb('392929' if i==2 else 'e3c392'),True,True,explicit=[{'head':1} for _ in range(20)])
 for s,suf in ((1,'.L'),(-1,'.R')):
  n='Rounded ears';rows=[(853,10,9,51,-14),(879,20,15,51,-14),(901,6,6,55,-14)]
  f.grid(n+suf,n,[[p(s*(x+w*sin(j*tau/4)),y-d*cos(j*tau/4),z) for j in range(4)]for z,w,d,x,y in rows],lambda i,j:rgb('a28769' if i==1 and j in (0,3) else 'f4debd'),True,True,explicit=[{'ear'+suf:1} for _ in range(12)])
  n='Eyes and brows';f.make(n+suf,n,[p(s*x,y,z) for x,y,z in [(17,-74,855),(33,-71,861),(33,-74,848)]],[(0,1,2)],rgb('382725'),explicit=[{'head':1}]*3)

def boots(f,d):
 for s,Side,suf in ((1,'Left','.L'),(-1,'Right','.R')):
  n=Side+' studded ice boot';rows=[(0,51,89,-29),(26,54,91,-29),(72,45,54,-1),(145,48,51,0)]
  segments=12 if d==40 else 5
  if d==40:rows=[(0,51,89,-29),(13,55,92,-29),(26,54,91,-29),(49,49,82,-22),(72,45,54,-1),(99,49,51,0),(119,50,53,0),(145,48,51,0)]
  pts=[[(s*(97+w*sin(j*tau/segments)),y-h*cos(j*tau/segments),z) for j in range(segments)]for z,w,h,y in rows]
  def w(pt):
   x,y,z=pt
   return mix('foot'+suf,'toe'+suf,ease((-y-52)/30)) if z<39 else mix('foot'+suf,'shin'+suf,ease((z-44)/50))
  f.grid(n,n,[[p(*pt) for pt in row]for row in pts],lambda i,j:rgb('302c30' if i==0 else '554539'),True,True,explicit=[w(pt) for row in pts for pt in row])
def details(f):
 n='Integral fur lined hood';pts=[]
 for t in (0,.5,1):
  row=[]
  for j in range(8):
   a=j*tau/8;nn=(1-cos(a))/2;w=81+22*sin(t*pi)+21*t;r=w-26*abs(sin(a))**1.5-6*math.exp(-((math.acos(cos(a))-1.94)/.44)**2)
   row.append(p(.94*r*sin(a),-r*cos(a)+17*nn+13*nn*sin(pi*t),734+41*t+nn*(53*t-15)+12*sin(a)**2-32*nn**6*(1-t)-16*max(0,cos(a))**9))
  pts.append(row)
 f.grid(n,n,pts,lambda i,j:rgb('863022' if i==0 else 'be5942'),True,False,explicit=[{'chest':1}]*24)
 n='Shoulder webbing';samples=[(16,-136,637,.12,-1,0),(56,-115,686,.4,-1,.3),(95,-81,731,.54,-.74,.61),(114,-23,760,.26,-.21,.93),(111,28,761,.28,.29,.88),(85,86,722,.5,.85,.39),(45,118,683,.29,1,.12),(22,129,674,.18,1,0)]
 for sign in (-1,1):
  center=[Vector((sign*x,y,z)) for x,y,z,*_ in samples];normals=[Vector((sign*a,b,c)).normalized() for x,y,z,a,b,c in samples];rows=[];weights=[]
  for i,c in enumerate(center):
   t=(center[min(i+1,7)]-center[max(i-1,0)]).normalized();normal=normals[i];u=t.cross(normal).normalized();v=u.cross(t).normalized();
   for width in (-16,16):
    pt=c+u*width+v*(10+5*ease((c.z-700)/60));x,y,z=pt
    if z<621:w=mix('spine','chest',ease((z-562)/59))
    else:
     crown=ease((z-704)/47)*ease((abs(x)-54)/39);strap=ease((5-y)/75)*ease((z-621)/37)*ease((748-z)/47);w={'chest':(1-crown)*(1-strap),'quilt':crown,'web':strap*(1-crown)}
    weights.append(w)
    if width==-16:row=[]
    row.append(p(*pt))
   rows.append(row)
  f.grid(n+str(sign),n,rows,rgb('383234'),explicit=weights)
 n='Load belt and returns';f.grid(n,n,[[p(109*sin(j*tau/8),-101*cos(j*tau/8),z)for j in range(8)]for z in (557,593)],rgb('383234'),True,False,explicit=[{'hips':1}]*16)
 n='Front buckle and breast tab';f.grid(n,n,[[p(x,y,z)for x in (-19,19)]for y,z in ((-112,552),(-132,625),(-137,642))],rgb('453b37'))
 f.grid(n+' brass',n,[[p(x,-144,z)for x in (-25,25)]for z in (614,629)],rgb('c28535'))
 for side,Side,suffix in ((1,'Left','.L'),(-1,'Right','.R')):
  n=Side+' strapped cuff';f.grid(n,n,[[p(side*(201+41*sin(j*tau/5)),-25-46*cos(j*tau/5),z)for j in range(5)]for z in (472,508)],rgb('642522'),True,False,explicit=[{'forearm'+suffix:1}]*10)

def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts

 ring(f,d);boots(f,d)
 if d==120:face(f);details(f)
 for o in old:
    n=o.name;cap=(int(MID[n]*.84) if n!='Waxed cape and rain points' else MID[n]) if d==40 else int(FAR[n]*.89)
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep distinct closure, embroidery, coat and brush groups. Remove small decorative fragments only.
    if False:pass
    else:
     components(o,largest_only=True) if (d==40 and n=='Bear head and ruff') or d==120 and n in ('Left snow trousers','Right snow trousers','Left storm sleeve','Right storm sleeve','Left paw and claws','Right paw and claws','Broad padded shoulders and body') else components(o,limit=.0001 if any(x in n for x in ('ear','Eye','tail','nose','Muzzle')) else .005)
     reduce(o,cap);normalize(o)
    if d==120 and n=='Shoulder webbing':
     inv=o.matrix_world.inverted()
     for v in o.data.vertices:
      pt=o.matrix_world@v.co;uv=Vector((pt.x,pt.y,max(0,pt.z-1.6)*2));uv.normalize();pt+=uv*.052*ease((pt.z-1.48)/.12);v.co=inv@pt
    o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'811 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'811.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
