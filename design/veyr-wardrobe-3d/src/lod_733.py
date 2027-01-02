"""733 The Harvest Dance — short vertically striped apron, red cutaway jacket, red shoes."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,normalize
from copy_lod_clips import copy_clips,read,write
from finish_fox import ease,chain,mix
from m733 import profile
from math import sin,cos,tau,pi,sqrt
NEAR=ROOT/'rigged/733.glb';EXPECTED='acb7990ad0bc26ba183364f9f7ead65d2b17312161174170a37ab9acbf8f7134'
U=1.326
def p(x,y,z):return Vector((x*U,y*U,(923-z)*U))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Seat and waistband':150,'Ruffled linen shirt':160,'Indigo sash':200,'Blue striped apron':0,'Split back and cream binding':0,'White-tipped brush':0,'Neck and cheek ruff':200,'Fox cub':360,'Amber eyes':270,'Crown and nape':240}
FAR={k:0 for k in MID};FAR['Amber eyes']=24
for side in ('Left','Right'):
 for sec,mid,far in [('shoe',180,0),('wool sock',100,0),('breeches',200,0),('jacket facing and skirt',0,0),('shirt sleeve',150,0),('bell sleeve',160,0),('paw',100,0),('tufted ear',110,0)]:
  MID[side+' '+sec]=mid;FAR[side+' '+sec]=far
class SnowFit(Fit):
 def make(self,name,source,coords,faces,col,closed=False,explicit=None):
    if source=='White-tipped brush':
     explicit=[chain(['brush_%02d'%i for i in range(7)],(529-v.z/U)*7/(529-108)) for v in coords]
    if source=='Blue striped apron':explicit=[chain(['hips','apron','pleats'],(536-v.z/U)/144+.72) for v in coords]
    return super().make(name,source,coords,faces,col,closed,explicit)
def apron(f,d):
 def point(u,v):
  a=2*u-1;z=388+v*(271-24*a*a)+2*cos(3*a+5*v)+1.4*sin(14*a-3*v);x=(69+68*v+6*sin(v*pi))*a
  y=-72-38*sin(.86*pi*v)+(.27+.14*v)*a*a*94+3*sin(7*pi*u+.3*sin(v*4.3))+1.8*cos(17*pi*u+v*1.2)
  y-=13*ease((533-(923-z))/55)
  return p(x,y,z)
 n=32 if d==40 else 16
 f.grid('Striped apron','Blue striped apron',[[point(j/n,v)for j in range(n+1)]for v in ((0,.17,.34,.51,.68,.85,.96,1) if d==40 else (0,.5,1))],lambda i,j:rgb('626878' if (j%4==1 if d==40 else j%3==1) else 'f3d9b2'))
def coat(f,d):
 pr=profile([(205,40,39),(219,65,55),(232,84,63),(253,89,65),(281,88,69),(317,87,68),(340,83,67),(355,82,69),(379,86,74),(411,94,82),(452,105,87),(510,115,91)])
 def point(s,u,v,k=0):
  z=(210+17*(1-u)**7)*(1-v)+v*(351+17*sin(pi*u)+141*u**3);w,h,*_=pr(z);a=(.181+.21*v*v)*(1-u)+(pi-max(0,(z-370)*.00345))*u
  return p(s*(w+k)*sin(a),-(h+k)*cos(a)-3*cos(a),z)
 for s,side in ((1,'Left'),(-1,'Right')):
  part=side+' jacket facing and skirt';n=10 if d==40 else 4
  widths=[0,.022]+[j/n for j in range(1,n+1)]
  f.grid(part,part,[[point(s,u,v)for u in widths]for v in ((0,.14,.29,.43,.57,.71,.86,1) if d==40 else (0,.45,1))],lambda i,j:rgb('e1a237' if j==0 else '902632'))
  n='Split back and cream binding';ribbon(f,n+side,n,[point(s,1,v,2)for v in (.54,.7,.85,1)],5.4*U,rgb('f3d9b2'))
  # Four fruit discs remain broad individual gold motifs on the chest.
  for z,x,w in [(305,50,15),(256,43,11)]:
   r,h,*_=pr(z);a=math.asin(x/r);y=-(h+7)*cos(a)
   f.make('Fruit '+side+str(z),part,[p(s*(x+w*cos(j*tau/6)),y,z+w*sin(j*tau/6))for j in range(6)],[(0,1,2,3,4,5)],rgb('e8a63e'))
def brush(f,d):
 rows=[(394,8,11,0,63),(453,25,28,0,89),(503,45,41,0,118),(547,53,48,0,135),(604,57,53,0,144),(655,60,53,0,147),(695,57,48,0,146),(730,47,42,0,138),(772,29,27,0,120),(815,2,3,0,89)]
 if d==120:rows=[rows[i]for i in (0,2,4,6,8,9)]
 n=12 if d==40 else 5
 f.grid('Brush','White-tipped brush',[[p(x+w*sin(tau*j/n),y+26*ease((529-32-(923-z))/153)-h*cos(tau*j/n),z)for j in range(n)]for z,w,h,x,y in rows],lambda i,j:rgb('ffe9c9' if i>=(5 if d==40 else 3) else 'ac5020'),True,True)
def far_shells(f):
 def loft(name,source,rows,n,col):
  f.grid(name,source,[[p(x+w*sin(tau*j/n),y-h*cos(tau*j/n),z)for j in range(n)]for z,w,h,x,y in rows],col,True,True)
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' shoe'
  f.grid(n,n,[[p(s*(57+x-.151*y),.94*y+.151*x,z)for x,z in [(0,top),(.79*w,top+.46*(bot-top)),(w,bot-2),(0,bot),(-w,bot-2),(-.79*w,top+.46*(bot-top))]]for y,w,top,bot in [(-119,3,888,897),(-85,41,870,915),(-23,35,876,904),(37,33,864,904),(54,3,871,888)]],lambda i,j:rgb('573221' if j in (2,3) else 'b33429'),True,True)
  n=side+' wool sock';loft(n,n,[(769,23,24,s*54,0),(835,25,26,s*54,2),(893,27,38,s*57,-15)],4,rgb('f3d9b2'))
  n=side+' breeches';loft(n,n,[(411,51,60,s*41,3),(506,66,79,s*47,5),(627,58,66,s*54,4),(707,58,66,s*57,3),(786,26,27,s*54,0)],5,rgb('66422b'))
  n=side+' shirt sleeve';loft(n,n,[(365,33,36,s*121,3),(433,35,39,s*132,-2),(486,19,22,s*143,-13)],4,rgb('f3d9b2'))
  n=side+' bell sleeve';loft(n,n,[(230,8,17,s*72,2),(315,34,39,s*103,4),(401,41,43,s*123,2)],5,rgb('902632'))
  n=side+' paw';loft(n,n,[(478,13,13,s*144,-13),(518,18,14,s*145,-15),(563,7,9,s*145,-15)],4,rgb('442b21'))
  n=side+' tufted ear';loft(n,n,[(9,1,1,s*68,6),(48,24,13,s*56,2),(87,26,17,s*49,2),(102,15,11,s*48,1)],4,lambda i,j:rgb('eeb276' if j==0 else '45271e'))
 loft('Nape','Crown and nape',[(63,25,29,0,9),(101,65,56,0,15),(148,68,56,0,15),(174,42,37,0,14)],6,rgb('ac5020'))
 loft('Neck','Neck and cheek ruff',[(161,38,37,0,4),(219,33,34,0,0)],5,rgb('ffe9c9'))
 n='Fox cub';loft(n,n,[(59,7,9,0,4),(101,65,62,0,4),(148,72,61,0,5),(189,14,20,0,-9)],6,lambda i,j:rgb('ffe9c9' if i==2 and j in (0,5) else 'ac5020'))
 f.grid('Muzzle',n,[[p(x*sin(tau*j/5),y,z-h*cos(tau*j/5))for j in range(5)]for y,x,h,z in [(-113,4,5,157),(-82,24,17,154),(-38,42,26,138)]],rgb('ffe9c9'),True,True)
 loft('Shirt','Ruffled linen shirt',[(189,33,35,0,0),(251,78,61,0,-3),(391,67,61,0,0)],5,rgb('f3d9b2'))
 loft('Sash','Indigo sash',[(337,69,62,0,-1),(398,72,66,0,-1)],6,rgb('314766'))
 ribbon(f,'Sash end','Indigo sash',[p(55,-56,393),p(68,-103,488),p(77,-100,575)],11*U,rgb('314766'))
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=SnowFit(rig,old);parts=f.parts

 apron(f,d);coat(f,d);brush(f,d)
 if d==120:far_shells(f)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if n in ('Blue striped apron','White-tipped brush','Left jacket facing and skirt','Right jacket facing and skirt','Split back and cream binding'):cap=0
    if d==120 and (n in ('Neck and cheek ruff','Fox cub','Crown and nape','Seat and waistband','Ruffled linen shirt','Indigo sash') or n.endswith(('shoe','wool sock','breeches','shirt sleeve','bell sleeve','paw','tufted ear'))):cap=0
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep original sections unless a closed shell was reconstructed; omit small decorative fragments only.
    components(o,limit=.008 if d==120 and n!='Amber eyes' else .002)
    reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'733 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'733.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
