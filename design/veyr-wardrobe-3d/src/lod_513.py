"""513 Uphill: source-fitted open duffel coat, articulated five toggles and curly child head."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
from math import sin,cos,tau,pi,sqrt
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,hull,normalize
from finish_fox import ease,mix
from fox_men import profile as sample_profile
def profile(rows):return lambda z:sample_profile(rows,z)
from copy_lod_clips import copy_clips,read,write
NEAR=ROOT/'rigged/513.glb';EXPECTED='bf6781ea407a2d2dbfc4ffffe8b580ca1e7ee9b5a5f330cedccbf5af817764ec'
U=1230/910
def p(x,y,z):return Vector((x*U,y*U,z*U))
RED=(.408,.041,.018);WINE=(.217,.017,.007);CORD=(.627,.292,.082);FUR=(.93,.698,.37);WOOL=(.219,.12,.064);OAK=(.124,.049,.026);SOLE=(.042,.022,.015);HAIR=(.088,.022,.008);GLINT=(.196,.054,.014);BONE=(.97,.732,.364);HONEY=(.655,.296,.038);SLATE=(.03,.033,.066)
MID={'Cheeks and nose bridge':460,'Coat back':245,'Curled crown':420,'Folded hood':450,'Joined seat and gathered legs':490,'Neck':50,'Ribbed undershirt':110,'Saddle webbing':155,'Smile and eyes':210}
FAR={'Cheeks and nose bridge':48,'Coat back':0,'Curled crown':0,'Folded hood':0,'Joined seat and gathered legs':94,'Neck':8,'Ribbed undershirt':20,'Saddle webbing':16,'Smile and eyes':18}
for side in ('Left','Right'):
 for n,m,fa in [('ear',35,6),('horn',110,16),('knee patch',0,0),('lace boot',0,0),('mitten',88,16),('pocket',60,8),('sleeve',0,0),('split forepart',0,0)]:MID[side+' '+n]=m;FAR[side+' '+n]=fa
for i in range(1,6):
 MID['Toggle loop '+str(i)]=58;MID['Toggle peg '+str(i)]=70
 FAR['Toggle loop '+str(i)]=0;FAR['Toggle peg '+str(i)]=0
class DuffelFit(Fit):
 def make(self,name,source,coords,faces,col,closed=False,explicit=None):
    if source.startswith('Toggle loop'):explicit=[{'loop'+source[-1]:1.}]*len(coords)
    elif source.startswith('Toggle peg'):explicit=[{'flap.L':1.}]*len(coords)
    elif source.endswith('split forepart'):
      side='.L' if source.startswith('Left') else '.R'
      explicit=[mix('chest','flap'+side,ease((-Vector(v).y/U)/55)) for v in coords]
    elif source=='Coat back':explicit=[{'chest':1.}]*len(coords)
    elif source=='Folded hood':explicit=[mix('chest','hood',ease((709-Vector(v).z/U)/70)) for v in coords]
    return super().make(name,source,coords,faces,col,closed,explicit)
coat=profile([(368,129,104,0,0),(415,123,100,0,0),(461,115,91,0,0),(522,98,83,0,0),(571,95,80,0,0),(634,99,77,0,0),(674,105,73,0,0),(699,89,61,0,0),(719,48,48,0,0)])
def garment(f,d):
 for s,side in ((1,'Left'),(-1,'Right')):
    ns=[side+' split forepart']+(['Coat back'] if d==120 else [])
    for name in ns:
      front=name!='Coat back'
      def at(z,u,r=0):
        w,h,*_=coat(z);gap=max(0,(440-z)/72)
        a0=.012+.18*gap if front else pi
        a1=pi/2+(-1 if front else 1)*.28*gap
        a=a0+(a1-a0)*u;dr=r+1.4*sin(8*a+.03*z)*max(0,(522-z)/154)
        return p(s*(w+dr)*sin(a),-(h+dr)*cos(a),z)
      N=10 if d==40 else 4
      zs=(368,380,415,461,522,571,634,674,699,719) if d==40 else (368,415,522,674,719)
      f.grid(name+side,name,[[at(z,j/N) for j in range(N+1)] for z in zs],lambda i,j:WINE if i==0 else RED)
      if d==40 and front:
        f.grid(name+' bound opening',name,[[at(z,u,2) for u in (0,.025)] for z in zs],WINE)
        f.grid(name+' stitched edge',name,[[at(z,u,2.5) for u in (.038,.05)] for z in zs],CORD)
 for s,side in ((1,'Left'),(-1,'Right')):
    n=side+' sleeve';rows=[(430,162,28,30),(443,160,40,44),(453,159,43,44),(475,157,36,39),(501,153,43,46),(524,147,38,42),(541,145,38,44),(562,140,43,45),(596,127,41,44),(643,108,39,45),(663,99,36,42),(686,83,29,30),(699,72,17,19)]
    if d==120:rows=[rows[j]for j in (0,1,4,7,10,12)]
    N=6 if d==40 else 6
    def pt(z,x,w,h,a):
       q=1+.044*cos(6*a+.075*z);r=8*ease((460-z)/18)
       return p(s*(x+(w*q+r)*sin(a)),-max(0,565-z)*.12-(h*q+r)*cos(a),z+sin(a)*7)
    f.grid(n,n,[[pt(*row,j*tau/N)for j in range(N)]for row in rows],lambda i,j:FUR if i==0 else RED,True,False)
    n=side+' lace boot'
    rows=[(0,30,69,-38),(6,35,73,-38),(13,36,74,-38),(19,36,74,-38),(31,36,70,-35),(39,33,59,-25),(49,30,45,-14),(58,27,34,-5),(69,26,30,-2),(74,27,30,-1),(85,31,33,-1),(96,30,34,0),(113,32,34,0),(118,34,36,0)]
    N=6 if d==40 else 4
    if d==120:rows=[rows[j]for j in (0,2,5,8,13)]
    else:rows=[rows[j]for j in (0,2,4,6,8,10,12,13)]
    def at(a,z,w,h,y):
       x=w*sin(a);y-=h*cos(a);return p(s*(65+x-.105*y),y+.105*x,z)
    f.grid(n,n,[[at(j*tau/N,*row) for j in range(N)] for row in rows],lambda i,j:SOLE if i==0 else CORD if i==1 or i==len(rows)-2 else OAK,True,True)
def patches(f,d):
 for sign,side in ((1,'Left'),(-1,'Right')):
    n=side+' knee patch'
    rows=((299,59,52,59),(284,59,50,57),(245,62,54,58),(207,64,55,61))
    def pt(z,x,w,h,a):
        q=1+.052*cos(a*7-z*.034+sign)+.044*sin(4*a+z*.06)
        return p(sign*max(2,x+w*q*sin(a)),-h*q*cos(a)-6,z+sin(3*a+z*.035)*4)
    angles=(-pi/4,-pi/8,0,pi/8,pi/4) if d==40 else (-pi/4,0,pi/4)
    f.grid(n,n,[[pt(*row,a)for a in angles]for row in rows],SLATE)
    if d==40:
       for j,a in enumerate((angles[0],angles[-1])):
          f.grid(n+' stitched edge'+str(j),n,[[pt(*row,a+da)+p(0,-1.8,0) for da in (-.025,.025)]for row in rows],CORD)
def far(f):
 n='Curled crown';N=10
 def cap(a,b):
    w=62;rr=8+4*sin(5*a+4*b)
    return p((w+rr)*sin(a)*sin(b),5-(69+rr)*cos(a)*sin(b),819+(76+rr)*cos(b))
 def edge(a):return 1.81-.85*cos(a)+.11*sin(5*a)
 f.grid(n,n,[[cap(j*tau/N,.06+edge(j*tau/N)*t)for j in range(N)]for t in (0,.32,.67,1)],lambda i,j:GLINT if (i+j)%5==0 else HAIR,True,False)
 n='Folded hood'
 rows=[(597,6,6,78),(608,26,10,82),(648,71,26,78),(689,89,43,65),(714,93,47,47),(731,84,38,44)]
 f.grid(n,n,[[p(w*sin(j*tau/6),y-h*cos(j*tau/6),z)for j in range(6)]for z,w,h,y in (rows[0],rows[2],rows[4],rows[5])],RED,True,True)
 f.grid(n+' fleece',n,[[p(84*sin(j*tau/10),7-78*cos(j*tau/10)-2,722-17*cos(j*tau/10)+z)for j in range(10)]for z in (-12,12)],FUR,True,False)
 for i,z in enumerate((422,479,537,593,648),1):
    y=-coat(z)[1];n='Toggle loop '+str(i)
    pts=[(-35,y+4,z+7),(-18,y-6,z+5),(1,y-14,z+5),(6,y-19,z),(1,y-16,z-5),(-18,y-6,z-6),(-35,y+4,z-6)]
    f.grid(n,n,[[p(x,y-1,z+dz)for dz in (-3.7,3.7)]for x,y,z in pts],CORD)
    n='Toggle peg '+str(i)
    pts=[(35,y+4,z+5),(16,y-7,z+5),(0,y-12,z),(16,y-7,z-5),(35,y+4,z-5)]
    f.grid(n,n,[[p(x,y-1,z+dz)for dz in (-3.4,3.4)]for x,y,z in pts],CORD)
    f.make(n+' peg',n,[p(x,y-19,z+dz)for x,dz in ((-10,-18),(0,-18),(10,18),(0,18))],[(0,1,2,3)],BONE)
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=DuffelFit(rig,old);parts=f.parts
 garment(f,d);patches(f,d)
 if d==120:far(f)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    if n in ('Cheeks and nose bridge','Joined seat and gathered legs','Neck') or n.endswith((' horn',' ear')):components(o,largest_only=True)
    elif d==120 and n.endswith('mitten'):hull(o,rig)
    else:components(o,limit=.003 if 'Toggle' in n else .008)
    reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'513 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'513.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out)
 nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb)
 copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
