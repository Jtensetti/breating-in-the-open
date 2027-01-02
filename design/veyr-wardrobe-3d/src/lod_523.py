"""523 Paddock: separately weighted felt buttons, curved horns and embroidered split vent."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
from math import sin,cos,tau,pi,sqrt
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,hull,normalize
from finish_fox import ease,mix
from copy_lod_clips import copy_clips,read,write
NEAR=ROOT/'rigged/523.glb';EXPECTED='76e4ad2b7e387f8fe199801a8798be709e38919f4ce3468121045752aa9eecf2'
U=1230/910
def p(x,y,z):return Vector((x*U,y*U,z*U))
WOAD=(.037,.069,.19);INK=(.012,.025,.076);DENIM=(.071,.11,.25);GOLD=(.739,.335,.054);HONEY=(.531,.173,.018);STRAW=(1,.61,.191);HAIR=(.032,.012,.006);GLINT=(.12,.04,.008);LEATHER=(.145,.052,.025);SOLE=(.046,.019,.012);FELT=(.545,.047,.024);MADDER=(.215,.024,.009)
DISCS=('First','Second','Third','Fourth');LOCS=[(-20,-65,668),(-18,-71,604),(-18,-72,538),(-18,-88,472)]
MID={'Centre back seam':24,'Cheeks and nose bridge':400,'Cross placket':100,'Curled crown':510,'Joined seat and gathered legs':380,'Joined shoulders sleeves wrists and palms':620,'Neck':50,'Smile and eyes':210,'Standing cross collar':175}
FAR={'Centre back seam':0,'Cheeks and nose bridge':42,'Cross placket':0,'Curled crown':0,'Joined seat and gathered legs':85,'Joined shoulders sleeves wrists and palms':92,'Neck':8,'Smile and eyes':18,'Standing cross collar':0}
for side in ('Left','Right'):
 for n,m,fa in [('ear',30,6),('horn',180,55),('boot and bindings',125,35),('crossed laces',42,0),('embroidered pony',100,0),('fingers',80,14),('flared sleeve',125,0),('vent panel',0,0)]:MID[side+' '+n]=m;FAR[side+' '+n]=fa
for n in DISCS:MID[n+' felt disc']=115;FAR[n+' felt disc']=0
class PaddockFit(Fit):
 def make(self,name,source,coords,faces,col,closed=False,explicit=None):
    if source.endswith(('vent panel','embroidered pony')):
      side='.L' if source.startswith('Left') else '.R'
      explicit=[]
      for v in coords:
       x,y,z=Vector(v)/U;l=ease((555-z)/75);r=ease((y+43)/94)
       explicit.append({'hips':1-l,'front':l*(1-r),'vent'+side:l*r})
    elif source.endswith('felt disc'):
      name0=source.split()[0];loc=LOCS[DISCS.index(name0)]
      parent='chest' if name0=='First' else 'spine' if name0=='Second' else 'hips'
      explicit=[mix(parent,name0,max(0,min(1,(loc[1]+11-Vector(v).y/U)/30))) for v in coords]
    return super().make(name,source,coords,faces,col,closed,explicit)
def skirt(f,d):
 for s,side in ((1,'Left'),(-1,'Right')):
    n=side+' vent panel'
    def on(a,t,out=0):
      # Original side vent curve: positive edge allowance to maintain
      # facing fabric, while keeping front and rear seam separation.
      w=81+56*t+3*sin(pi*t)+out+1.6*t*sin(9*a)
      h=68+43*t+6*sin(pi*t)+out+1.6*t*sin(9*a)
      return p(s*w*sin(a),-h*cos(a),554-237*t+6*t*cos(a)+2*t*sin(6*a))
    def panel(u,t,out=0):
      front=-s*(.426-.157*t)+.039+.093*t**3
      rear=pi-.044-.14*t**1.9
      return on(front+u*(rear-front),t,out)
    N=12 if d==40 else 6
    ts=(0,.13,.29,.45,.60,.78,.96,1) if d==40 else (0,.30,.71,1)
    us=tuple(j/N for j in range(N+1)) if d==40 else (0,.18,.38,.59,.79,.94,1)
    f.grid(n,n,[[panel(u,t) for u in us]for t in ts],lambda i,j:INK if i==len(ts)-2 else WOAD)
    for k in (0,1):
      f.grid(n+' stitched side'+str(k),n,[[panel(k+v*(1 if k==0 else -1),t,2)for v in (.01,.035)]for t in ts],GOLD)
    if d==40:
      f.grid(n+' stitched hem',n,[[panel(j/N,t,2)for j in range(N+1)] for t in (.957,.978)],GOLD)
    if d==120:
      n=side+' embroidered pony'
      def motif(points,width,col):
        pts=[on(pi-.549-.010*x,.665-z/206,3.8)for x,z in points]
        ribbon(f,n+str(len(f.parts)),n,pts,width*U,col)
      motif([(-26,23),(-18,29),(-13,24),(-9,9),(-6,4),(2,1),(14,-3),(19,-5)],3.8,GOLD)
      motif([(-10,6),(-20,11),(-26,5),(-25,0)],2.3,HONEY)
      motif([(15,-3),(16,-14),(12,-20),(19,-32)],2.1,STRAW)
      motif([(16,2),(27,1),(31,-9),(36,-19)],2.1,GOLD)
      motif([(-18,30),(-17,37)],1.9,STRAW)
def far(f):
 for sign,side in ((1,'Left'),(-1,'Right')):
    n=side+' flared sleeve'
    def at(a,z,x,w,h,tilt):
        fold=1+.034*sin(6*a+.02*z)
        return p(sign*(x+6+.96*w*fold*sin(a)),-max(0,565-z)*.13-h*fold*cos(a),z+tilt*sin(a))
    rows=((553,141,29,30,6),(505,151,43,45,11),(470,158,52,54,15),(465,158,48,50,15))
    f.grid(n,n,[[at(j*tau/4,*row)for j in range(4)]for row in rows],lambda i,j:INK if i==2 else WOAD,True,False)
 n='Curled crown';N=8
 def cap(a,b):
    rr=8+2*sin(5*a+4*b)
    return p((60+rr)*sin(a)*sin(b),5-(69+rr)*cos(a)*sin(b),819+(76+rr)*cos(b)+12*ease((b-1.6)/.7)*max(0,-cos(a)))
 def edge(a):return 1.81-.85*cos(a)+.11*sin(5*a)
 f.grid(n,n,[[cap(j*tau/N,.06+edge(j*tau/N)*t)for j in range(N)]for t in (0,.45,1)],lambda i,j:GLINT if (i+j)%5==0 else HAIR,True,False)
 n='Standing cross collar'
 def edge(a,t,h=0):
    w=52-5*t+h
    return p(w*sin(a),-(w+1)*cos(a),704+48*t-14*max(0,cos(a))**4-15*t*max(0,-cos(a))**2)
 f.grid(n,n,[[edge(j*tau/8,t)for j in range(8)]for t in (0,.88,1)],lambda i,j:WOAD if i==0 else GOLD,True,False)
 n='Cross placket'
 path=[(45,-25,740),(28,-48,728),(2,-53,712),(-19,-56,696),(-36,-61,683),(-34,-63,657),(-34,-68,606),(-34,-66,556),(-36,-75,520)]
 ribbon(f,n,n,[p(x,y-3,z)for x,y,z in path],3.2*U,GOLD)
 for k,(x,y,z) in zip(DISCS,LOCS):
    n=k+' felt disc'
    # Low, rounded ring avoids a convex fit making a hard rail collision.
    # Exact original depth is reconstructed with near-front 0.6 pattern-unit inset.
    rings=((0,10,5),(0,1,16),(0,-10,14.6),(0,-16,9.0))
    N=5
    f.grid(n,n,[[p(x+r*sin(j*tau/N),y+depth,z+r*cos(j*tau/N))for j in range(N)]for _,depth,r in rings],lambda i,j:MADDER if i<2 else FELT,True,True)
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=PaddockFit(rig,old);parts=f.parts
 skirt(f,d)
 if d==120:far(f)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    if n.startswith('Joined') or n in ('Cheeks and nose bridge','Neck') or n.endswith((' horn',' ear')):components(o,largest_only=True)
    elif d==120 and n.endswith(('fingers','boot and bindings')):hull(o,rig)
    else:components(o,limit=.003 if 'felt disc' in n else .008)
    reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    if d==120 and n.endswith('boot and bindings'):
      inv=o.matrix_world.inverted();floor=min((o.matrix_world@v.co).z for v in o.data.vertices)
      for v in o.data.vertices:
        q=o.matrix_world@v.co;q.z-=floor;v.co=inv@q
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'523 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'523.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
