"""813 On the Way to Sledging Hill — individually fitted padded suit, braces, scarf and seat patch."""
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
NEAR=ROOT/'rigged/813.glb';EXPECTED='6b53515525ddc0f723c578d7cb30c4a7bf1da16ea065ad5379700c9bc556a338'
U=1326/894
def p(x,y,z):return Vector((x*U,y*U,z*U))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Cheeks and crown':420,'Gaze and brows':330,'Muzzle and smile':440,'Nose':84,'Knitted scarf':0,'Quilted suit':0,'Rear brace':85,'Seat reinforcement':0,'Sled tail':84,'Toggle placket':38}
FAR={k:0 for k in MID};FAR.update({'Gaze and brows':24,'Nose':18,'Rear brace':8,'Toggle placket':6})
for z in (425,517,602): MID['Wood toggle '+str(z)]=120;FAR['Wood toggle '+str(z)]=0
for side in ('Left','Right'):
 for sec,mid,far in [('boot',150,0),('boot loop',20,8),('brace',90,0),('cuff',40,0),('cup ear',100,0),('elbow gusset',12,0),('knee reinforcement',0,0),('paw',100,0),('scarf end',0,0),('sleeve',160,0),('trousers',150,0)]:
  MID[side+' '+sec]=mid;FAR[side+' '+sec]=far
Y='e7a524';O='bb6d17';B='30446a';R='aa3121';H='53352b'
def loft(f,n,source,rows,k,col):
 f.grid(n,source,[[p(x+w*sin(tau*j/k),y-h*cos(tau*j/k),z)for j in range(k)]for z,w,h,x,y in rows],col,True,True)
def coat(f,d):
 rows=[(324,79,71),(354,124,91),(410,139,112),(449,138,116),(478,131,112),(494,132,110),(513,128,111),(536,141,118),(563,138,118),(606,141,115),(648,151,108),(681,140,96),(703,114,82),(712,76,70)]
 if d==120:rows=[rows[i]for i in (0,2,4,7,10,13)]
 loft(f,'Padded suit','Quilted suit',[(z,w,h,0,0)for z,w,h in rows],16 if d==40 else 6,lambda i,j:rgb(O if d==40 and i in (4,6) else Y))
def scarf(f,d):
 k=12 if d==40 else 6
 for i in (-1,1):
  rows=[(-25,110,110),(-15,129,121),(-2,137,129),(13,134,126),(24,121,114),(28,97,100)]
  if d==120:rows=rows[::3]+[rows[-1]]
  f.grid('Scarf wrap '+str(i),'Knitted scarf',[[p(w*sin(a),-h*cos(a),728+i*19+dz-32*max(0,cos(a))**4+i*12*sin(2*a+.13))for a in [tau*j/k for j in range(k)]]for dz,w,h in rows],lambda i,j:rgb('455f84' if i in (0,3) else B),True,True)
 for s,side in ((1,'Left'),(-1,'Right')):
  rows=[(581,33,134),(590,34,134),(616,34,134),(629,34,134),(658,33,130),(692,31,116),(713,27,106)]
  if d==120:rows=[rows[0],rows[3],rows[-1]]
  k=5 if d==40 else 3
  f.grid(side+' scarf end',side+' scarf end',[[p(s*(74+(692-z)*.18+w*u),-y+9*u,z+5*u)for u in [-1+2*j/(k-1)for j in range(k)]]for z,w,y in rows],lambda i,j:rgb('8a98ab' if i==2 and d==40 else B))
def seat_and_knees(f,d):
 for s,side in ((1,'Left'),(-1,'Right')):
  rows=[(273,128,87),(280,142,90),(315,145,91),(356,138,98),(386,122,111),(408,96,116),(425,59,121),(429,41,120)]
  if d==120:rows=[rows[i]for i in (0,2,4,7)]
  k=7 if d==40 else 3
  f.grid(side+' seat patch','Seat reinforcement',[[p(s*u*w,h+1*min(1,(429-z)/45)+6*sin(pi*u)-18*u**4-20*max(0,(331-z)/58)*(1-u)**6,z-22*(1-u)**2*max(0,(z-395)/34))for u in [j/(k-1)for j in range(k)]]for z,w,h in rows],rgb(H))
  rows=[(197,54),(202,65),(215,76),(243,80),(267,80),(288,77),(299,68),(303,52)]
  if d==120:rows=[rows[i]for i in (0,3,7)]
  f.grid(side+' knee patch',side+' knee reinforcement',[[p(s*(95+w*sin(1.02*u)),-4-86*cos(1.02*u),z+4*u-max(0,z-255)*.08)for u in [-1+2*j/(k-1) for j in range(k)]]for z,w in rows],rgb(H))
def far_shells(f):
 for z,y in ((425,-132),(517,-131),(602,-135)):
  n='Wood toggle '+str(z)
  f.grid(n,n,[[p(x,y+8*cos(tau*j/3),z+.25*x+9*sin(tau*j/3))for j in range(3)]for x in (-30,45)],rgb('99552c'),True,True)

 def L(n,r,k,c):loft(f,n,n,r,k,rgb(c))
 for s,side in ((1,'Left'),(-1,'Right')):
  L(side+' boot',[(0,52,98,s*97,-42),(21,50,97,s*97,-42),(55,48,90,s*97,-37),(80,43,50,s*97,-2),(128,46,53,s*97,1)],5,'33415a')
  L(side+' trousers',[(116,44,49,s*96,-4),(160,69,69,s*96,-4),(247,66,70,s*94,-4),(301,77,79,s*88,0),(418,65,74,s*73,0),(461,60,65,s*64,0)],5,Y)
  L(side+' sleeve',[(424,42,45,s*196,-18),(465,49,52,s*194,-11),(521,59,63,s*184,-3),(599,61,67,s*156,3),(669,51,59,s*126,0),(699,15,23,s*96,0)],5,Y)
  L(side+' paw',[(343,11,12,s*195,-28),(368,30,26,s*196,-22),(412,31,27,s*196,-18),(450,29,25,s*196,-18)],4,'653a25')
  f.grid(side+' cup ear',side+' cup ear',[[p(s*74+w*cos(tau*j/5),y,863+h*sin(tau*j/5))for j in range(5)]for w,h,y in [(10,10,19),(31,28,5),(29,27,-15),(10,9,-8)]],lambda i,j:rgb('422419' if i==2 else '653a25'),True,True)
  ribbon(f,side+' front brace',side+' brace',[p(s*82,-96,475),p(s*91,-91,600),p(s*108,-61,677),p(s*115,0,696),p(s*103,54,676),p(s*50,107,625),p(s*5,115,591)],37*U,rgb(R))
 L('Cheeks and crown',[(660,58,50,0,6),(714,78,73,0,4),(756,104,95,0,2),(809,98,88,0,3),(852,78,72,0,4),(892,11,15,0,3)],6,'653a25')
 f.grid('Muzzle','Muzzle and smile',[[p(w*sin(tau*j/5),y,z+h*cos(tau*j/5))for j in range(5)]for y,w,h,z in [(-60,48,50,782),(-103,42,30,790),(-137,28,19,789),(-148,9,8,792)]],rgb('d5a361'),True,True)
 L('Sled tail',[(428,8,12,0,128),(438,21,24,0,134),(449,26,32,0,128),(461,17,20,0,128),(470,6,6,0,128)],4,'653a25')
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts

 coat(f,d);scarf(f,d);seat_and_knees(f,d)
 if d==120:far_shells(f)
 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep original sections unless a closed shell was reconstructed; omit small decorative fragments only.
    components(o,limit=.008 if d==120 and n!='Gaze and brows' else .002)
    reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'813 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'813.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
