"""S106 Alarm over Haldren: pale folded flight vanes, red paired hip cases and high cyan beacons."""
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
NEAR=ROOT/'rigged/S106.glb';EXPECTED='01f3c4bad652654507ec13b8903eeb46d5fce18a81f94beb58a5bf30fb00ccb3'
U=1989/892
def p(x,y,t):return Vector((x*U,y*U,t*U))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Bill': 100, 'Brow and gaze': 175, 'Case harness': 140, 'Crown feathers': 190, 'Cyan rescue lights': 116, 'Flared collar': 200, 'Joined chest and wing roots': 470, 'Joined legs and scaled ankles': 445, 'Nape feathers': 118, 'Tail socket': 52, 'Throat and head': 220, 'Webbing': 185, 'Left Braking guards': 125, 'Left coverts': 160, 'Left Cyan rescue lights': 42, 'Left rescue case': 0, 'Left shin shell': 88, 'Left fan 0': 64, 'Left fan 1': 64, 'Left fan 2': 64, 'Left fan 3': 64, 'Left fan 4': 64, 'Left toe_inner': 42, 'Left toe': 42, 'Left toe_outer': 42, 'Left hallux': 42, 'Right Braking guards': 125, 'Right coverts': 160, 'Right Cyan rescue lights': 42, 'Right rescue case': 0, 'Right shin shell': 88, 'Right fan 0': 64, 'Right fan 1': 64, 'Right fan 2': 64, 'Right fan 3': 64, 'Right fan 4': 64, 'Right toe_inner': 42, 'Right toe': 42, 'Right toe_outer': 42, 'Right hallux': 42, 'Tail fan -1': 115, 'Tail fan 0': 115, 'Tail fan 1': 115}
FAR={'Bill': 26, 'Brow and gaze': 24, 'Case harness': 16, 'Crown feathers': 0, 'Cyan rescue lights': 28, 'Flared collar': 26, 'Joined chest and wing roots': 70, 'Joined legs and scaled ankles': 100, 'Nape feathers': 12, 'Tail socket': 12, 'Throat and head': 56, 'Webbing': 30, 'Left Braking guards': 18, 'Left coverts': 0, 'Left Cyan rescue lights': 12, 'Left rescue case': 0, 'Left shin shell': 18, 'Left fan 0': 0, 'Left fan 1': 0, 'Left fan 2': 0, 'Left fan 3': 0, 'Left fan 4': 0, 'Left toe_inner': 10, 'Left toe': 10, 'Left toe_outer': 10, 'Left hallux': 10, 'Right Braking guards': 18, 'Right coverts': 0, 'Right Cyan rescue lights': 12, 'Right rescue case': 0, 'Right shin shell': 18, 'Right fan 0': 0, 'Right fan 1': 0, 'Right fan 2': 0, 'Right fan 3': 0, 'Right fan 4': 0, 'Right toe_inner': 10, 'Right toe': 10, 'Right toe_outer': 10, 'Right hallux': 10, 'Tail fan -1': 0, 'Tail fan 0': 0, 'Tail fan 1': 0}

FAR.update({'Case harness':0,'Webbing':0,'Joined chest and wing roots':54,'Joined legs and scaled ankles':84,'Nape feathers':8,'Brow and gaze':18,'Throat and head':42})
IVORY='f8e6d3';CREAM='fff1d2';DARK='413439';RED='c83027';CARBON='28242c'
def vane(f,n,start,end,width,axis,bend,bands,ts=(0,.48,.8,1),wing=False,s=1):
 a=Vector(start);delta=Vector(end)-a;ac=Vector(axis).normalized();rows=[]
 for t in ts:
  v=a+delta*t+Vector(bend)*sin(pi*t);r=width*(.03+.97*sin(pi*(.085+.915*t))**.61)
  row=[]
  for sign in (-1,1):
   q=v+sign*r*ac
   if wing:q.x+=s*min(24,max(0,(618-q.z)*.23))
   row.append(p(*q))
  rows.append(row)
 f.grid(n,n,rows,lambda i,j:rgb(bands[min(len(bands)-1,int((ts[i]+ts[i+1])*.5*len(bands))) ]))
def shells(f,d):
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' rescue case'
  # The close cases each contain two overlapping rotated ellipsoids and panel lines.
  # One continuous tapered red shell represents the loaded rigid case; black edge
  # and central diagonal dark panel are laid on its own surface.
  k=12 if d==40 else 6
  rings=[(398,5,8),(404,18,24),(429,29,39),(466,36,47),(505,31,37),(525,17,22),(530,4,8)] if d==40 else [(398,8,11),(430,29,39),(478,37,48),(525,17,24),(530,5,9)]
  def q(z,w,h,j):
   a=tau*j/k;return p(s*(100+(z-465)*.16)+w*sin(a),-20-h*cos(a),z)
  rows=[[q(z,w,h,j) for j in range(k)] for z,w,h in rings]
  f.grid(n,n,rows,lambda i,j:rgb(CARBON if i==0 or j==k-1 else RED if j in (0,1,2,3) else '932125'),True,True)
  if d==40:
   # Curved seam and straight cyan latch stripe stay rigid to case bone.
   pts=[p(s*(100+21),-67,484),p(s*(100+23),-70,456),p(s*(100+17),-64,437)]
   ribbon(f,n,n,pts,3*U,rgb('35edff'))
 if d==40:return
 n='Case harness';k=6
 f.grid(n,n,[[p(w*sin(tau*j/k),-h*cos(tau*j/k),z) for j in range(k)] for z,w,h in ((528,77,64),(554,72,60))],rgb(CARBON),True,False)
 from bird_women import jacket,spot
 rows=jacket(0);n='Webbing'
 for s in (-1,1):
  f.grid(n,n,[[p(*spot(rows,s*(.21+.38*t+.23*sin(pi*t)+q*.32),602+t*97,7))for q in (0,1)]for t in (0,.48,1)],rgb(CARBON))
  f.grid(n,n,[[p(*spot(rows,s*(pi-t*.92-q*.2),628+74*t,6))for q in (0,1)]for t in (0,.48,1)],rgb(CARBON))
 # Feather layers follow S106's original root, tip, arch, axis and lateral wing clearance.
 for s,side in ((1,'Left'),(-1,'Right')):
  for i in range(5):
   n=side+' fan '+str(i);a=i/4;x=164+44*a;y=-37+75*a
   for j in range(2):
    vane(f,n,(s*(134+14*a+10*j),y*.55,542-j*12),(s*(x+7*j),y+9*j,342-64*a+12*j+7*sin(13*a)),22,(s*.89,1,0),(s*(13+5*a),1,0),[IVORY,IVORY,DARK],(0,.68,1),True,s)
   vane(f,n,(s*(111+27*a),y*.65,621),(s*(x-3),y,484-46*a),18,(s*.75,1,0),(s*9,0,0),[IVORY,CREAM],(0,.52,1),True,s)
  n=side+' coverts'
  for j,i in ((0,1),(0,4),(1,3),(2,5)):
   a=i/5;x=84+32*a+j*13;y=-23+a*47
   vane(f,n,(s*x,y*.74,690-j*30-7*a),(s*(x+34+13*a),y*1.56,602-j*33-19*a),16,(.7*s,1,0),(s*11,-6,7),[CREAM,IVORY],(0,.55,1),True,s)
 for j in (-1,0,1):
  n='Tail fan '+str(j)
  for i in (0,1,2,3):
   a=j+(i-1.5)*.24
   for layer in ((0,1,2) if i in (0,3) else (0,1)):
    vane(f,n,(a*18,64+4*layer,538),(a*52,139+layer*8,246+44*layer+abs(a)*42),19,(1,0,0),(4*a,21,8),[DARK,DARK] if layer==0 else [IVORY,CREAM],(0,.55,1))
 n='Crown feathers'
 for x in (-11,0,11):
  vane(f,n,(x,-36,832),(2*x,19,880-abs(x)*.5),12,(1,0,0),(0,-15,14),['b4201e','b4201e'],(0,.55,1))
 for s in (-1,1):
  for h in (.06,.37,.70,.97):
   vane(f,n,(s*(3+30*h),-16+20*h,866-31*h),(s*(66*h+8),108+20*sin(h*9),887-115*h+12*sin(h*25)),12,(s*(1-h),-.4*h,h),(s*14,4,32),[IVORY,IVORY,DARK],(0,.64,1))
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
    components(o,limit=.008 if d==120 and n not in ('Brow and gaze','Cyan rescue lights','Webbing') else .002)
    reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o)
    if n.endswith('Cyan rescue lights'):
      # Preserve the guide's cyan identity in the shared one-surface vertex-colour atlas;
      # no separate emissive material draw call is added.
      for c in o.data.color_attributes.get('Color').data:c.color=(*rgb('35edff'),1)
    o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'S106 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'S106.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
