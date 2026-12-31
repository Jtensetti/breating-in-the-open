"""The Cable Dancer — separately fitted distance meshes and explicit toe-hook surfaces."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart
from lod_112 import components,reduce,normalize,hull
from copy_lod_clips import copy_clips,read,write
from math import sin,cos,tau,pi,sqrt
NEAR=ROOT/'rigged/V109.glb';EXPECTED='b58114118f0135357f5fda2d690761d3d1f524e5240756b60e5b54e7cc800c54'
U=1840/897
def p(x,y,z):return Vector((x*U,y*U,z*U))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
MID={'Brow cheek and chin':260,'Cargo case':72,'Gather ties':80,'Harness':204,'Jacket body':330,'Lower lip':12,'Nape':50,'Neck band':60,'Necklace':50,'Red crest':250,'Red locks':180,'Reed tattoos':150,'Riser':30,'Shoulder shell':170,'Thigh straps':80,'Trouser yoke':130,'Waistband':60}
FAR={'Brow cheek and chin':40,'Cargo case':12,'Gather ties':12,'Harness':0,'Jacket body':64,'Lower lip':0,'Nape':10,'Neck band':10,'Necklace':0,'Red crest':0,'Red locks':0,'Reed tattoos':16,'Riser':4,'Shoulder shell':24,'Thigh straps':0,'Trouser yoke':16,'Waistband':12}
for side in ('Left','Right'):
 for sec,mid,far in [('ankle bands',40,8),('claws',0,0),('ear rim',18,0),('expression',76,0),('hand',100,16),('leg',310,70),('long ear',100,16),('plug',22,0),('shoe',110,32),('shoe straps',42,0),('sleeve',160,36),('sleeve tattoo',60,0)]:
  MID[side+' '+sec]=mid;FAR[side+' '+sec]=far

def claws(f,s,side,d):
 # Exact source six-ring hook path and toe fitting from Artiste.fit.
 # Select actual ring azimuths, not an outward shell, to preserve cable clearance.
 name=side+' claws'
 for j in ((-2,-1,0,1,2) if d==40 else (-2,0,2)):
  x=67*s+j*10
  raw=[Vector((x,y,z))for y,z in [(-82,22),(-93,25),(-104,24),(-111,20),(-115,13),(-117,4)]]
  axes=[]
  for i,q in enumerate(raw):
   a=raw[max(0,i-1)];b=raw[min(i+1,5)];t=(b-q).normalized()+(q-a).normalized()
   axes.append(t.normalized())
  u=axes[0].cross(Vector((0,0,1))).normalized()
  rings=[]
  for i,q in enumerate(raw):
   if i:u=axes[i-1].rotation_difference(axes[i])@u
   v=axes[i].cross(u);r=(4,4.5,4.3,4,3.5,.9)[i]
   off=Vector((0,-[6,0,1,3,5,6][i],-[5,3,0,0,0,0][i]))
   rings.append([p(*(q+off+r*(u*cos(tau*k/8)+v*sin(tau*k/8))))for k in ((0,2,4,6) if d==40 else (0,3,6))])
  f.grid(name+' hook '+str(j),name,rings,rgb('968982'),True,True,explicit=[{'claw.'+side[0]:1}for _ in range(sum(map(len,rings)))])

def rebuild(f,d):
 for s,side in ((1,'Left'),(-1,'Right')):claws(f,s,side,d)
 if d!=120:return
 # The actual crossed harness disappears into the coarse torso when only
 # decimated. Restore the diagonal strips from the original fitted pattern
 # with a small stand-off, preserving animated harness/waist ownership.
 from elf_men import TORSO
 from finish_fox import ease
 def wd(z):
  for a,b in zip(TORSO,TORSO[1:]):
   if z<=b[0]:break
  k=max(0,min(1,(z-a[0])/(b[0]-a[0])))
  return a[1]*(1-k)+b[1]*k,a[2]*(1-k)+b[2]*k
 for q in (-1,1):
  for j in (0,1):
   rows=[];weights=[]
   for t in (0,.25,.5,.75,1):
    row=[]
    for u in (0,1):
     z=559+153*t+(u-.5)*33 if j==0 else 598-31*t+26*u
     w,h=wd(z);x=max(-.97*w,min(.97*w,-56+120*t))
     y=q*(h*sqrt(max(.02,1-(x/w)**2))+9.3)
     row.append(p(x,y,z));v=ease((z-548)/73)
     weights.append({'waist_leather':1-v,'harness':v})
    rows.append(row)
   f.grid('Diagonal leather '+str(q)+' '+str(j),'Harness',rows,rgb('473031'),explicit=weights)
 # On both sides close the transverse lower pass; the folded widths remain
 # visible from rear and flank. Side-return geometry has the original same bones.
 for s in (-1,1):
  rows=[];weights=[]
  for t in (0,.5,1):
   row=[]
   for z in ((598,624) if s<0 else (567,593)):
    w,h=wd(z);a=.9+t*(pi-1.8)
    row.append(p(s*(w+6)*sin(a),-(h+8)*cos(a),z))
    v=ease((z-548)/73);weights.append({'waist_leather':1-v,'harness':v})
   rows.append(row)
  f.grid('Returned lower leather '+str(s),'Harness',rows,rgb('473031'),explicit=weights)
 # Eight-sided thigh straps from the two actual cinch loops, below the hip
 # articulation. Their contour retains the cut and hue at 120 m.
 for h in (383,427):
  rows=[]
  for z0 in (h,h+16):
   row=[]
   for j in range(8):
    a=tau*j/8;x=-51+62*sin(a);y=-75*cos(a);z=z0+(x+53)*.37
    row.append(p(-55+(x+51)*.93,y*.96,z-44))
   rows.append(row)
  f.grid('Thigh cinch '+str(h),'Thigh straps',rows,rgb('473031'),True,False,explicit=[{'thigh.R':1}for _ in range(16)])
 # Coherent crest and back volume instead of collapsed isolated hair spikes.
 # The three red crest rings track the swept upper contour and the back lock
 # rows preserve the nape clearance and original flexible locks/ends weights.
 f.grid('Swept red crest','Red crest',[[p(w*sin(tau*j/6),y-h*cos(tau*j/6),z)for j in range(6)]for z,w,h,y in [(859,46,51,9),(887,47,63,12),(917,13,30,7)]],lambda i,j:rgb('aa3326' if j%3 else '843123'),True,True)
 f.grid('Cascade of rear red locks','Red locks',[[p(w*sin(tau*j/3),y-h*cos(tau*j/3),z)for j in range(3)]for z,w,h,y in [(864,39,23,48),(806,36,19,65),(748,15,7,74)]],rgb('933923'),True,True)
 for s,side in ((1,'Left'),(-1,'Right')):
  n=side+' expression'
  # Eye location and colour from the close expression's iris region.
  f.make(n+' gaze',n,[p(s*x,y,z)for x,y,z in [(10,-59,833),(20,-61,837),(28,-50,835),(20,-60,830)]],[(0,1,2,3)],rgb('4e2d20'),explicit=[{'head':1}]*4)
  f.make(n+' brow',n,[p(s*x,y,z)for x,y,z in [(9,-59,842),(24,-61,845),(30,-53,842)]],[(0,1,2)],rgb('622d24'),explicit=[{'head':1}]*3)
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
    components(o,limit=.016 if d==120 else .002,largest_only=d==120 and n in ('Jacket body','Brow cheek and chin','Left leg','Right leg','Left sleeve','Right sleeve','Trouser yoke'))
    if d==120 and n.endswith('hand'):hull(o,rig)
    reduce(o,cap);normalize(o)
    if n.endswith(' shoe'):
     # Decimation may move the lowest source sole vertex. Restore the exact
     # original support plane without changing the existing rig or clip.
     z=min((o.matrix_world@v.co).z for v in o.data.vertices);inv=o.matrix_world.inverted()
     for v in o.data.vertices:
      pt=o.matrix_world@v.co
      if pt.z-z<.002:pt.z-=z;v.co=inv@pt
    if n=='Reed tattoos':
     # Preserve the truly rigid upper-chest ink ownership instead of averaging
     # an occasional neighbouring spine vertex during the simplifier collapse.
     for v in o.data.vertices:
      if (o.matrix_world@v.co).z>=624*U/1000:
       for g in list(v.groups):o.vertex_groups[g.group].remove([v.index])
       o.vertex_groups['chest'].add([v.index],1,'REPLACE')
    o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Hardware' if n.endswith('claws') else 'Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);
 print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'V109 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'V109.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
