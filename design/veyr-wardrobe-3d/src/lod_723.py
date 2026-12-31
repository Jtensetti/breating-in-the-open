"""723 On the Way to the Paddock — moving boot turnups, olive coat/hat and red ribbon."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,normalize
from copy_lod_clips import copy_clips,read,write
from finish_fox import ease,chain,mix
from finish_cubs import DOWN
from m723 import surface,params
from math import sin,cos,tau,pi,sqrt
NEAR=ROOT/'rigged/723.glb';EXPECTED='40fbdefb5f348b00333304b789cf80fc7d9fedfcb3efe59400547e42bd256b5f'
U=1190/913
def p(x,y,z):return Vector((x*U,y*U,z*U))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Gathered blue trousers':310,'Left tucked trouser':310,'Cream shirt':155,'Olive shawl collar':240,'Wooden buttons':110,'Clover and daisy embroidery':230,'Fox cub and cheek ruffs':470,'Chestnut eyes':270,'Tufted ears':270,'Overlapping wool coat':0,'White-tipped brush':0,'Soft olive hat':0,'Red hat band and knot':0}
FAR={'Gathered blue trousers':0,'Left tucked trouser':0,'Cream shirt':12,'Olive shawl collar':24,'Wooden buttons':16,'Clover and daisy embroidery':32,'Fox cub and cheek ruffs':0,'Chestnut eyes':24,'Tufted ears':0,'Overlapping wool coat':0,'White-tipped brush':0,'Soft olive hat':0,'Red hat band and knot':0}
for side in ('Left','Right'):
 for sec,mid,far in [('paddock boot',220,0),('boot turnup',0,0),('sleeve',240,0),('paw',120,0)]:
  MID[side+' '+sec]=mid;FAR[side+' '+sec]=far
class SnowFit(Fit):
 def make(self,name,source,coords,faces,col,closed=False,explicit=None):
    if source=='White-tipped brush':
     explicit=[chain(['brush_%02d'%i for i in range(7)],(479-v.z/U)*7/(479-132)) for v in coords]
    return super().make(name,source,coords,faces,col,closed,explicit)
def cuffs(f,d):
 n=10 if d==40 else 4
 for s,side in ((1,'Left'),(-1,'Right')):
  part=side+' boot turnup';rows=[[p(s*56+w*sin(tau*j/n),2-h*cos(tau*j/n),z) for j in range(n)] for z,w,h in DOWN]
  weights=[{'fold%d'%i+('.L' if s>0 else '.R'):1} for i in range(len(rows)) for j in range(n)]
  f.grid(part,part,rows,lambda i,j:rgb('ae7040' if i in (1,2,3,4,5,6) else '945934'),True,False,True,weights)
def coat(f,d):
 rows=[(349,120,105,0,7),(376,117,102,0,7),(412,108,97,0,7),(455,97,87,0,6),(494,87,80,0,5),(526,79,71,0,4),(550,78,70,0,4),(582,80,73,0,3),(614,87,71,0,1),(642,95,64,0,2),(660,85,56,0,4),(675,60,47,0,5),(687,48,42,0,4)]
 cuts=[(349,-.01,.50,.39),(376,-.14,.42,.32),(412,-.32,.27,.23),(455,-.50,.19,.12),(494,-.57,-.19,.03),(526,-.53,-.18,.0),(550,-.46,-.18,.0),(582,-.39,-.18,.0),(614,-.30,-.14,.0),(642,-.03,.02,.0),(660,.28,.34,.0),(675,.61,.64,.0),(687,.92,.89,.0)]
 def point(s,u,z):
  a,b,v=params(cuts,z);a=a if s>0 else b;a=a+(pi-v-a)*u
  if z<376:
   h=363+12*cos(a)-10*cos(2*a)+3.6*sin(a*5);z=h+(376-h)*(z-349)/27
  x,y,z=surface(rows,s*a,z,1.4*sin(9*a+.019*z)+.7*cos(16*a-.025*z)+(.5 if s>0 else -2.6))
  return p(x,y,z)
 for side in (-1,1):
  zs=[v[0] for v in rows] if d==40 else [349,412,494,582,642,687]
  n=13 if d==40 else 6
  f.grid('Coat '+str(side),'Overlapping wool coat',[[point(side,j/(n-1),z) for j in range(n)]for z in zs],rgb('655e32'))
def brush(f,d):
 rows=[(132,1,1,3,111),(171,29,28,3,135),(226,48,48,2,146),(286,50,47,1,141),(323,43,40,0,131),(392,32,30,0,111),(449,20,20,0,103),(479,10,14,0,89)]
 if d==120:rows=[rows[i] for i in (0,1,2,4,5,7)]
 n=12 if d==40 else 5
 f.grid('Brush','White-tipped brush',[[p(x+w*sin(tau*j/n),y+26*ease((479-32-z)/153)-h*cos(tau*j/n),z)for j in range(n)]for z,w,h,x,y in rows],lambda i,j:rgb('f5d9b1' if i<2 else 'c75824'),True,True)
def hat(f,d):
 n=16 if d==40 else 8
 def brim(a,t,h):return p(134*sin(a)*t,-127*cos(a)*t+8,819-45*t*t+66*t*cos(a)+9*t*t*sin(4*a+.56)+6*t**3*cos(7*a+.18)+h)
 f.grid('Brim','Soft olive hat',[[brim(tau*j/n,t,h)for j in range(n)]for t,h in ([(.41,-3),(.72,-3),(1,-3),(1,3),(.72,3),(.41,3)] if d==40 else [(.41,0),(1,0)])],rgb('92804d'),True,False,d==40)
 def crown(a,z,x,y,cy,fold,tilt):
  k=1+fold*(sin(4*a+.031*z)+.61*sin(6*a-.016*z))
  return p(x*sin(a)*k,cy-y*cos(a)*k,z+tilt*cos(a)+5*sin(3*a+.052*z))
 rows=[(796,82,73,11,.018,32),(814,85,79,10,.036,34),(836,78,87,19,.082,28),(870,62,65,21,.064,13),(887,3,4,16,.028,.1)]
 if d==120:rows=[rows[0],rows[2],rows[-1]]
 f.grid('Crown','Soft olive hat',[[crown(tau*j/n,*r)for j in range(n)]for r in rows],rgb('655e32'),True,True)
 f.grid('Red band','Red hat band and knot',[[crown(tau*j/n,802+t*24,89,87,11,.018,35)for j in range(n)]for t in (0,1)],rgb('a63d28'),True)
 for i in (0,1):
  f.grid('Ribbon '+str(i),'Red hat band and knot',[[p(-36-28*t+i*35*t+u*(11+7*sin(pi*t))+.9*sin(u*6),96+45*sin(1.86*t)+6*sin(t*8+u*3)+8*i,773-(111+29*i)*t+(u*12+sin(7*u)*2.1)*t**5)for u in (-1,1)]for t in (0,.5,1)],rgb('c65b34'))
def far_shells(f):
 n='Wooden buttons'
 for a,z,x,y in [(-.30,605,-26,-68),(-.40,558,-33,-68),(-.45,506,-40,-75),(-.354,457,-36,-82)]:
  f.make(n+str(z),n,[p(x+10*cos(tau*j/5),y-6,z+10*sin(tau*j/5))for j in range(5)],[(0,1,2,3,4)],rgb('b07a4d'))

 def loft(name,source,rows,n,col):
  f.grid(name,source,[[p(x+w*sin(tau*j/n),y-h*cos(tau*j/n),z)for j in range(n)]for z,w,h,x,y in rows],col,True,True)
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' paddock boot'
  loft(n,n,[(0,31,72,s*56,-35),(20,34,73,s*56,-36),(55,29,40,s*56,-5),(159,35,38,s*56,2)],5,lambda i,j:rgb('30201e' if i==0 else '70412d'))
  n='Left tucked trouser' if s>0 else 'Gathered blue trousers'
  loft(n,n,[(117,25,29,s*55,1),(181,29,31,s*55,2),(239,56,52,s*60,-6),(324,54,63,s*53,2),(406,35,43,s*43,5)],5,rgb('495678'))
  n=side+' sleeve';loft(n,n,[(430,22,23,s*139,-24),(467,38,38,s*132,-16),(542,30,32,s*114,1),(650,16,19,s*83,4)],4,lambda i,j:rgb('f5d9b1' if i==0 else '655e32'))
  n=side+' paw';loft(n,n,[(343,8,7,s*138,-32),(375,18,19,s*144,-32),(438,15,16,s*139,-24)],4,rgb('5a2c20'))
  n='Tufted ears';loft(n+str(s),n,[(812,19,15,s*52,1),(852,30,17,s*57,1),(888,18,12,s*66,4),(913,1,1,s*76,6)],4,lambda i,j:rgb('a95b42' if j==0 else 'c75824' if i==0 else '42211c'))
 n='Fox cub and cheek ruffs';loft(n,n,[(675,29,29,0,0),(724,39,40,0,0),(749,78,79,0,2),(805,69,72,0,2),(854,12,15,0,5)],5,lambda i,j:rgb('f5d9b1' if i<2 else 'c75824'))
 f.grid('Muzzle',n,[[p(x*sin(tau*j/5),y,z+h*cos(tau*j/5))for j in range(5)]for y,x,h,z in [(-42,45,33,753),(-85,30,21,750),(-120,8,7.5,756)]],rgb('fff2dc'),True,True)
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=SnowFit(rig,old);parts=f.parts

 cuffs(f,d);coat(f,d);brush(f,d);hat(f,d)
 if d==120:far_shells(f)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if n in ('Overlapping wool coat','White-tipped brush','Soft olive hat','Red hat band and knot') or n.endswith('boot turnup'):cap=0
    if d==120 and (n in ('Gathered blue trousers','Left tucked trouser','Fox cub and cheek ruffs','Tufted ears','Wooden buttons') or n.endswith(('paddock boot',' sleeve',' paw'))):cap=0
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep original sections unless a closed shell was reconstructed; omit small decorative fragments only.
    components(o,limit=.008 if d==120 and n!='Chestnut eyes' else .002)
    reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'723 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'723.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
