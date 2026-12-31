"""S304 Night Watch: pointed red cap, porcelain mask, round pendant and pinstriped floral bell skirt."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,normalize
from copy_lod_clips import copy_clips,read,write
from finish_fox import ease,chain,mix

from math import sin,cos,tau,pi,sqrt
NEAR=ROOT/'rigged/S304.glb';EXPECTED='5e06b2121c26f47518008c26deeb71e2555cc7bd49fadbcfac439b1593624ed5'
U=1732/916
def p(x,y,t):return Vector((x*U,y*U,t*U))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Bell pendant': 95, 'Bell skirt': 0, 'Body piping': 55, 'Brow ridges': 120, 'Cape flowers': 0, 'Chains': 150, 'Dress body': 260, 'Face lining': 110, 'Freckles': 40, 'Hem flowers': 0, 'Nape': 70, 'Night crown': 100, 'Porcelain': 200, 'Rosette': 0, 'Sash tails': 0, 'Shoulder cape': 0, 'Skirt piping': 0, 'Standing cowl': 100, 'Striped sash': 0, 'Tilted cap': 0, 'Waist yoke': 115, 'Left chevrons': 55, 'Left crescent': 25, 'Left hand': 100, 'Left leg': 100, 'Left lens': 65, 'Left shoe': 85, 'Left shoe leaves': 30, 'Left sleeve': 125, 'Left small ear': 60, 'Right chevrons': 55, 'Right crescent': 25, 'Right hand': 100, 'Right leg': 100, 'Right lens': 65, 'Right shoe': 85, 'Right shoe leaves': 30, 'Right sleeve': 125, 'Right small ear': 60}
FAR={'Bell pendant': 30, 'Bell skirt': 0, 'Body piping': 0, 'Brow ridges': 16, 'Cape flowers': 0, 'Chains': 0, 'Dress body': 48, 'Face lining': 22, 'Freckles': 0, 'Hem flowers': 0, 'Nape': 12, 'Night crown': 30, 'Porcelain': 42, 'Rosette': 0, 'Sash tails': 0, 'Shoulder cape': 0, 'Skirt piping': 0, 'Standing cowl': 24, 'Striped sash': 0, 'Tilted cap': 0, 'Waist yoke': 14, 'Left chevrons': 8, 'Left crescent': 5, 'Left hand': 18, 'Left leg': 22, 'Left lens': 24, 'Left shoe': 24, 'Left shoe leaves': 0, 'Left sleeve': 35, 'Left small ear': 16, 'Right chevrons': 8, 'Right crescent': 5, 'Right hand': 18, 'Right leg': 22, 'Right lens': 24, 'Right shoe': 24, 'Right shoe leaves': 0, 'Right sleeve': 35, 'Right small ear': 16}

FAR.update({'Dress body':34,'Face lining':16,'Left lens':14,'Right lens':14,'Night crown':22,'Left sleeve':25,'Right sleeve':25,'Left shoe':16,'Right shoe':16,'Left leg':18,'Right leg':18,'Left small ear':10,'Right small ear':10,'Waist yoke':10,'Brow ridges':10,'Left crescent':0,'Right crescent':0,'Left chevrons':9,'Right chevrons':9})
BONE='efcca3';EMBER='e27d33';COPPER='b55022';OCHRE='da8730';GOLD='ddad58';BARK='2a201e';PIN='765337';RED='892719';DARK='191624'
def proj(rows,u,v):
 nr=len(rows);nc=len(rows[0]);i=min(nr-2,max(0,int(v*(nr-1))));j=min(nc-2,max(0,int(u*(nc-1))));a=u*(nc-1)-j;b=v*(nr-1)-i
 q,r,s,t=rows[i][j],rows[i][j+1],rows[i+1][j+1],rows[i+1][j]
 return q+(r-q)*a+(s-r)*b if a>b else q+(s-t)*a+(t-q)*b
def stem(f,n,rows,u,v,side,mid):
 # Embroidery follows the reduced actual shell and its triangular surface.
 def q(a,t):
  a=max(0,min(1,a));t=max(0,min(1,t));x=proj(rows,a,t);return x+Vector((x.x,x.y,0)).normalized()*2.8*U
 pts=[q(u,v),q(u,v+side*.08),q(u,v+side*.14)]
 ribbon(f,n,n,pts,1.3*U,rgb(GOLD))
 for j in (0,1) if mid else (1,):
  u0=u;v0=v+side*(.04+j*.055)
  for s in (-1,1):
   f.make(n,n,[q(u0,v0),q(u0+s*.018,v0+side*.04),q(u0+s*.009,v0+side*.015)],[(0,1,2)],rgb(EMBER))
def shells(f,d):
 n='Tilted cap';cap=[(844,45,51,-1,5),(854,47,55,0,5),(864,48,54,1,6),(877,46,53,4,10),(889,40,44,10,16),(896,31,33,18,26),(903,23,25,27,36),(908,18,18,34,41),(914,12,10,42,49),(924,2,2,54,60)]
 idx=list(range(10)) if d==40 else [0,2,4,7,9];k=12 if d==40 else 6
 def cp(i,j):
  z,w,h,x,y=cap[i];a=tau*j/k;return p(x+w*sin(a)+2*cos(a*7+i),y-h*cos(a),z+(-14*sin(a)+12*cos(a)-4+4*cos(2*a+.94*i))*max(0,1-i/9))
 f.grid(n,n,[[cp(i,j) for j in range(k)]for i in idx],lambda i,j:rgb(RED if i%2 else '661e19'),True,True)
 n='Bell skirt';zs=[57,62,78,87,100,146,209,279,366,423,468,523] if d==40 else [57,87,146,279,423,523]
 k=24 if d==40 else 12
 def skirt(z,a):
  t=(z-57)/502;w=119-28*t+6*sin(t*pi)+3*cos(a*14);h=111-36*t+7*sin(t*pi)+3*cos(a*14)
  q=ease((495-z)/144);zz=z+14*ease((151-z)/94)
  extra=.12*ease((z-345)/160)+.045 if d==120 else 0
  return p(w*sin(a)*(1+.19*q+extra),-h*cos(a)*(1+.36*q+extra),zz)
 rows=[[skirt(z,tau*j/k) for j in range(k+1)]for z in zs]
 f.grid(n,n,rows,lambda i,j:rgb(EMBER if i in ((0,3) if d==40 else (0,)) else BARK))
 n='Skirt piping'
 for j in range(k):
  if d==120 and j%2 or d==40 and j%3==2:continue
  u=j/k;pts=[proj(rows,u,i/(len(zs)-1)) for i in range(len(zs))]
  pts=[v+Vector((v.x,v.y,0)).normalized()*2.2*U for v in pts]
  ribbon(f,n,n,pts,1.0*U if d==40 else 2.3*U,rgb(PIN))
 n='Hem flowers'
 for u in (.08,.16,.25,.34,.42,.56,.64,.75,.84,.92) if d==40 else (.17,.42,.67,.92):
  stem(f,n,rows,u,.04,1,d==40)
 n='Shoulder cape'
 k=20 if d==40 else 10;ts=[0,.10,.24,.38,.55,.72,.86,.92,1] if d==40 else [0,.16,.4,.78,1]
 def cape(t,u):
  a=.49+u*(tau-.98);f0=1-(1-t)**6;w=47+89*f0+13*t;h=43+19*f0+15*t;z=747-108*t+6*cos(9*a)*t
  return p(w*sin(a)*(1+.14*ease((726-z)/74)),-h*cos(a)*(1+.35*ease((724-z)/83)),z)
 rows=[[cape(t,j/k)for j in range(k+1)]for t in ts]
 f.grid(n,n,rows,lambda i,j:rgb(EMBER if i==len(ts)-2 or j in (0,k-1) else BARK))
 n='Cape flowers'
 for u in (.08,.21,.38,.5,.62,.79,.92) if d==40 else (.21,.5,.79):
  stem(f,n,rows,u,.84,-1,d==40)
 n='Striped sash'
 rs=[(506,107,94),(518,107,94),(528,104,91),(541,96,87),(553,81,73),(567,76,67),(578,71,64),(592,71,64),(601,71,65),(611,74,65)]
 tags=[RED,RED,GOLD,BONE,RED,OCHRE,GOLD,BONE,RED];inds=list(range(10)) if d==40 else [0,2,4,6,9];k=14 if d==40 else 6
 f.grid(n,n,[[p(w*sin(tau*j/k),-h*cos(tau*j/k),z)for j in range(k)]for i in inds for z,w,h in [rs[i]]],lambda i,j:rgb(tags[inds[i]] if d==40 else [RED,GOLD,RED,BONE][i]),True,False)
 n='Rosette';k=20 if d==40 else 10
 def rosette(t,a):
  r=4+46*t;return p(58+r*sin(a),-109-11*t*sin(9*a+2*t)-12*sin(pi*t),503+r*1.12*cos(a))
 f.grid(n,n,[[rosette(t,tau*j/k) for j in range(k)]for t in ((0,.45,.75,1) if d==40 else (0,.5,1))],lambda i,j:rgb([RED,RED,GOLD,BONE,OCHRE][j%5]),True,True)
 n='Sash tails'
 for j,h in enumerate((198,256,274)):
  def strip(t,u):
   z=483-h*t
   return p(54+(j-1)*21*t+(u-.5)*24,-97-27*t-4*sin(8*t+j)-6*cos(7*u)-6*j-69*ease((496-z)/154),z)
  ts=(0,.2,.4,.6,.8,1) if d==40 else (0,.5,1);k=4 if d==40 else 1
  f.grid(n,n,[[strip(t,u/k)for u in range(k+1)]for t in ts],lambda i,u:rgb(OCHRE if u in (0,3) else BONE if i%3 else RED))
 if d==120:
  n='Chains'
  for s in (-1,1):
   for j in (0,2):
    pts=[p(s*46,-56,733),p(s*(35+6*j),-69,710),p(s*(22+5*j),-83,688-5*j),p(0,-85,675-6*j)]
    ribbon(f,n,n,pts,1.8*U,rgb(GOLD))
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts

 shells(f,d)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep original sections unless a closed shell was reconstructed; omit small decorative fragments only.
    components(o,limit=.008 if d==120 and n not in ('Left lens','Right lens','Chains') else .002)
    reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o)
    o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'S304 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'S304.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
