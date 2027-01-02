"""941 Guardian at the Water’s Edge — fitted split reed skirt, saffron lining, rope hair and mycelium mantle."""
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
NEAR=ROOT/'rigged/941.glb';EXPECTED='5e6cdb5823fae9cb5c62a8cb1640a6fa01cbfe9eac1c870cb777fb47443904d5'
U=1000
def p(x,y,z):return Vector((x*U,y*U,z*U))
def rgb(code):return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in [int(code[i:i+2],16)/255 for i in (0,2,4)])
from math import exp
G='17423f';SEA='20504c';BLUE='242139';GOLD='dfa84c';FLAX='e3b574';SKIN='8f4931';DARK='392e28'
MID={'Cheek and temple filaments':70,'Cross grain overskirt':0,'Crossover bodice':360,'Hair':310,'Mycelium and fruiting bodies':0,'Nape ropes':125,'Navy mantle':0,'Portrait':420,'Pressed maple wreath':95,'Reed skirt':0,'Root embroidery':0,'Rope fall':0,'Saffron lining':0,'Shoulder ropes':110,'Sun pin':75,'Torso and clavicles':160,'Waist knot':80,'Wound girdle':0}
FAR={k:0 for k in MID};FAR.update({'Cheek and temple filaments':14,'Sun pin':10,'Waist knot':18,'Pressed maple wreath':12})
for side in ('Left','Right'):
 for sec,mid,far in [('alder antler',150,0),('arm',110,0),('autumn shoots',18,12),('hand',100,0),('leg',150,0),('pendant',21,4),('sandal',180,0)]:
  MID[side+' '+sec]=mid;FAR[side+' '+sec]=far
def interp(z,rows):
 for a,b in zip(rows,rows[1:]):
  if z<=b[0]:
   v=max(0,(z-a[0])/(b[0]-a[0]))
   return [p+(q-p)*v for p,q in zip(a[1:],b[1:])]
 return rows[-1][1:]
SKIRT=[(.072,.299,.207),(.188,.278,.199),(.38,.244,.191),(.511,.224,.186),(.615,.221,.191),(.783,.231,.187),(.854,.225,.178),(.95,.205,.168),(1.04,.185,.151),(1.105,.171,.143),(1.18,.158,.146)]
def fit(x,y,z,section):
 u=.0021;X=x/u;Y=y/u;Z=z/u
 if section in ('Cross grain overskirt','Saffron lining','Reed skirt','Root embroidery'):
  flare=ease((190-Z)/140);X*=1+.12*flare;Y*=1+.15*flare;Z+=44*ease((180-Z)/129)
  f=ease((548-Z)/151);X*=1+.24*f;Y*=1+.29*f
  if section=='Cross grain overskirt':
   X*=1+.09*ease((565-Z)/65)+.19*ease((321-Z)/110)+.39*ease((Y-39)/42)*ease((350-Z)/142)
   Y*=1+.10*ease((565-Z)/65)
  if section=='Saffron lining':Y-=29*ease((552-Z)/47)
 elif section in ('Navy mantle','Mycelium and fruiting bodies'):
  Y+=max(-1,min(1,Y/45))*23*ease((705-Z)/96);X-=24*ease((680-Z)/89)
 elif section in ('Rope fall','Nape ropes','Shoulder ropes'):Y+=(33 if section=='Rope fall' else 16)*ease((814-Z)/66)
 return p(X*u,Y*u,Z*u)
def skirts(f,d):
 n='Reed skirt';N=18 if d==40 else 8
 def cut(u,v,h=0):
  q=max(0,(v-.21)/.79)**.69;a=.655+.541*q+u*(tau-1.104*q)
  z=1.179-v*(1.076+.018*sin(a*4+.93)+.022*cos(a*2.7)+.008*sin(12*a));w,r=interp(z,SKIRT)
  off=(.0044*sin(8*a+v*5)+(.002+.009*v)*sin(20*a-v*2.2)+.003*cos(33*a+5*v) if d==40 else .004*sin(7*a))+h
  return fit((w+off)*sin(a),-(r+off)*cos(a),z,n)
 vs=(0,.13,.31,.52,.73,.92,.99,1) if d==40 else (0,.26,.56,1)
 rows=[[cut(i/N,v)for i in range(N+1)]for v in vs]
 f.grid(n,n,rows,lambda i,j:rgb(GOLD if d==40 and i==len(vs)-2 else G))
 if d==40:
  for edge in ([r[0]for r in rows],[r[-1]for r in rows]):
   ribbon(f,n+' split edging',n,edge,2.4,rgb(GOLD))
 for j in range(13 if d==40 else 4):
  u=(j+.5)/(13 if d==40 else 4)
  for sign in (-1,1):
   if d==120 and sign==1:continue
   f.grid('Root hem '+str(j)+str(sign),'Root embroidery',[[cut(u+sign*.045*v+g,.98-(.30 if j in (0,12) else .16)*v,.004)for g in (-.003,.003)]for v in ((0,.45,1) if d==40 else (0,1))],rgb(FLAX))
 n='Cross grain overskirt';N=13 if d==40 else 5
 def fold(u,v,h=0):
  a=.66-3.007*u;z=1.156-v*(.085+.789*sin(u*2.019)**1.11);w,r=interp(z,SKIRT)
  q=.03+(.008*sin(9*a+12*v)+.0041*cos(19*a+16*v) if d==40 else .005*sin(4*a))+h
  return fit((w+q)*sin(a),-(r+q)*cos(a),z,n)
 vs=(0,.28,.61,.94,1) if d==40 else (0,.56,1)
 f.grid(n,n,[[fold(i/N,v)for i in range(N+1)]for v in vs],lambda i,j:rgb(GOLD if d==40 and i==len(vs)-2 else SEA))
 n='Saffron lining'
 for k,length in enumerate((.922,.784,.57,.396)):
  if d==120 and k in (1,3):continue
  def scarf(u,v,h=0):
   return fit(.094-.11*v+.004*k*v+(.044+.070*v)*(u-.5)+.013*sin(9*v+k),-.187-.060*(1-exp(-8*v))-.009*k+.013*v+.009*sin(9*u+3*v)-h,1.122-v*length+.114*(u-.5)*v*(-1)**k,n)
  vs=(0,.23,.46,.74,.96,1) if d==40 else (0,.5,1)
  us=(0,.25,.5,.75,1) if d==40 else (0,.5,1)
  f.grid(n+str(k),n,[[scarf(u,v)for u in us]for v in vs],lambda i,j:rgb('b38054' if k%2==0 else FLAX))
  if d==40 and k:
   for j in range(3):
    f.grid('Lining flower '+str(k)+str(j),n,[[scarf(.48+v*.19+g,.35+j*.21+v*.1,.004)for g in (-.035,.035)]for v in (0,.6,1)],rgb('b44722'))
def mantle(f,d):
 n='Navy mantle'
 starts=[(0,-.116,-.127,1.459),(.11,-.134,-.109,1.501),(.255,-.137,-.046,1.546),(.36,-.141,.019,1.545),(.47,-.137,.083,1.516),(.64,-.109,.117,1.472),(.83,-.045,.153,1.416),(1,.013,.169,1.354)]
 edges=[(0,-.164,-.198,1.223),(.105,-.206,-.146,1.167),(.21,-.292,-.122,1.085),(.31,-.362,-.061,1.017),(.391,-.373,.014,.962),(.465,-.336,.103,.888),(.54,-.368,.161,.824),(.63,-.318,.186,.765),(.71,-.322,.222,.653),(.777,-.255,.196,.575),(.85,-.233,.255,.492),(.921,-.147,.207,.599),(1,-.044,.224,.936)]
 def pt(u,v,h=0):
  a=u*pi*1.243;start=Vector(interp(u,starts));end=Vector(interp(u,edges));q=start.lerp(end,v)
  puff=.007+.065*sin(v*pi)**.77+(.005+.017*v)*sin(u*43-2.8*v)+h
  puff+=.047*exp(-((u-.34)/.17)**2-((v-.26)/.188)**2)-.035*exp(-((u-.87)/.22)**2)*sin(v*pi)
  q+=Vector((-sin(a),-cos(a),0))*puff
  q.z+=.048*exp(-((u-.388)/.131)**2-((v-.14)/.114)**2)
  q.y+=.043*exp(-((u-.89)/.18)**2-((v-.07)/.16)**2)
  return fit(*q,n)
 us=tuple(i/20 for i in range(21)) if d==40 else (0,.15,.31,.47,.63,.77,.85,1)
 vs=(0,.11,.29,.51,.73,.95,1) if d==40 else (0,.45,1)
 rows=[[pt(u,v)for u in us]for v in vs]
 f.grid(n,n,rows,lambda i,j:rgb(GOLD if i==len(vs)-2 and d==40 else BLUE))
 if d==40:
  for edge in ([r[0]for r in rows],[r[-1]for r in rows]):ribbon(f,n+' edge',n,edge,2.1,rgb(GOLD))
 for j in range(4 if d==40 else 2):
  u=.145+j*(.213 if d==40 else .42);nt='Mycelium and fruiting bodies'
  for sign in (-1,1):
   f.grid('Mantle branch '+str(j)+str(sign),nt,[[pt(u+sign*v*.08+g,.89-v*.67,.004)for g in (-.004,.004)]for v in ((0,.3,.6,1) if d==40 else (0,.44,1))],rgb(FLAX))
def ropes(f,d):
 n='Rope fall'
 for j in range(9 if d==40 else 5):
  f0=j/(8 if d==40 else 4)*2-1;L=.61-.198*f0*f0+.055*sin(18*f0)
  rr=(0,.17,.35,.55,.72,.86,1) if d==40 else (0,.36,.72,1);N=6 if d==40 else 3
  rows=[]
  for t in rr:
   x=f0*(.103+.06*sin(pi*t*.83))+.012*sin(13*t+18*f0)+.008*sin(t*25+j*.85)
   y=.093+.178*(1-exp(-t*3.85))+.032*t-.042*f0*f0+.008*sin(14*t+11*f0)
   z=1.817-L*t;r=(.0183+.006*(1-t))*(1-.89*t**8)*(1.13 if d==120 else 1)
   rows.append([fit(x+r*sin(tau*i/N),y+r*cos(tau*i/N),z,n)for i in range(N)])
  f.grid(n+str(j),n,rows,lambda i,k:rgb('54463d' if k%3==0 else DARK),True,True)
def mid_girdle(f):
 f.grid('Wound girdle','Wound girdle',[[p(w*sin(tau*j/10),-(w-.012)*cos(tau*j/10),z+.012*sin(tau*j/10+i))for j in range(10)]for i,(z,w) in enumerate([(1.103,.197),(1.132,.192),(1.164,.183),(1.192,.174),(1.21,.171)])],lambda i,j:rgb(FLAX if i%2 else 'b38054'),True)
def far_shells(f):
 def L(n,r,k,c):f.grid(n,n,[[p(x+w*sin(tau*j/k),y-h*cos(tau*j/k),z)for j in range(k)]for z,w,h,x,y in r],rgb(c),True,True)
 L('Portrait',[(1.488,.05,.06,0,0),(1.60,.07,.07,0,0),(1.70,.107,.116,0,-.01),(1.78,.10,.10,0,0),(1.848,.04,.05,0,.03)],5,SKIN)
 L('Hair',[(1.63,.085,.065,0,.06),(1.74,.117,.102,0,.06),(1.83,.08,.08,0,.045),(1.86,.02,.025,0,.025)],5,DARK)
 L('Torso and clavicles',[(1.13,.132,.11,0,0),(1.36,.171,.128,0,-.013),(1.48,.19,.102,0,0),(1.60,.062,.069,0,0)],6,SKIN)
 upper=[(1.09,.164,.142),(1.17,.145,.131),(1.224,.149,.136),(1.28,.157,.164),(1.328,.167,.174),(1.37,.174,.175),(1.405,.177,.165),(1.446,.177,.138),(1.485,.17,.107),(1.514,.124,.088),(1.546,.115,.079)]
 for sign,side in ((1,'Left'),(-1,'Right')):
  n='Crossover bodice'
  def wrap(u,v):
   z=1.531-.415*v;w,r=interp(z,upper);a0=1.022*(1-v**1.28*1.79)-.019;a1=2.16+1.005*min(1,v*3.65);a=a0+(a1-a0)*u
   return p(sign*(w+.006)*sin(a),-(r+.006)*cos(a),z)
  f.grid(n+side,n,[[wrap(u,v)for u in (0,.25,.55,1)]for v in (0,.29,.66,1)],rgb(G if sign<0 else SEA))
  L(side+' arm',[(.928,.028,.034,sign*.285,-.065),(1.09,.046,.054,sign*.263,-.027),(1.274,.053,.063,sign*.232,.002),(1.48,.058,.066,sign*.18,0)],5,SKIN)
  L(side+' hand',[(.79,.019,.016,sign*.287,-.061),(.88,.033,.019,sign*.287,-.066),(.94,.028,.025,sign*.285,-.065)],4,SKIN)
  L(side+' leg',[(.055,.036,.045,sign*.13,-.02),(.305,.059,.071,sign*.11,-.02),(.528,.061,.071,sign*.10,-.01),(.734,.089,.111,sign*.10,.002),(1.017,.06,.073,sign*.073,.006)],5,SKIN)
  L(side+' sandal',[(0,.054,.126,sign*.13,-.105),(.023,.055,.126,sign*.13,-.105),(.055,.042,.08,sign*.13,-.054)],5,'804329')
  n=side+' alder antler'
  for i,path in enumerate([[(.052,-.066,1.773,.019),(.107,-.064,1.825,.013),(.129,.008,1.883,.009),(.146,.047,1.958,.001)],[(.107,-.064,1.825,.012),(.159,-.075,1.861,.006),(.201,-.067,1.871,.001)],[(.129,.008,1.883,.008),(.155,.04,1.928,.001)]]):
   f.grid(n+str(i),n,[[p(sign*(x+r*cos(tau*j/3)),y+r*sin(tau*j/3),z)for j in range(3)]for x,y,z,r in path],rgb('633a21'),True,True)
 f.grid('Wound girdle','Wound girdle',[[p(w*sin(tau*j/6),-(w-.012)*cos(tau*j/6),z)for j in range(6)]for z,w in [(1.103,.197),(1.164,.183),(1.21,.171)]],lambda i,j:rgb(FLAX if i else 'b38054'),True)
def cut(d):
 bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
 for tr in rig.animation_data.nla_tracks:tr.mute=True
 rig.animation_data.action=None
 for b in rig.pose.bones:b.matrix_basis.identity()
 bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=Fit(rig,old);parts=f.parts

 skirts(f,d);mantle(f,d);ropes(f,d)
 if d==120:far_shells(f)
 else:mid_girdle(f)

 for o in old:
    n=o.name;cap=(MID if d==40 else FAR)[n]
    if not cap:bpy.data.objects.remove(o,do_unlink=True);continue
    # Keep original sections unless a closed shell was reconstructed; omit small decorative fragments only.
    components(o,limit=.0001 if any(x in n for x in ('eyes','antler','autumn','curls','marks','roots','hair','seed','Smile')) else .002)
    reduce(o,cap);normalize(o);o.data.update();o.data.calc_loop_triangles();o['source_section']=n;parts.append(o)
 for o in parts:
    n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-12],context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    o.data.validate();bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
    for q in o.data.polygons:q.material_index=0
    o.data.calc_loop_triangles();print('PART',d,n,len(o.data.loop_triangles),flush=True)
 total=sum(len(o.data.loop_triangles) for o in parts);print('LOD',d,total,flush=True);assert total<=(5000 if d==40 else 900),total
 labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT')
 for o in parts:tagpart(o,labels,o['source_section']);o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'941 distance {d}m';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
 if 'source_section' in mesh:del mesh['source_section']
 bpy.ops.object.select_all(action='DESELECT')
 for o in (rig,mesh):o.select_set(True)
 for o in scene.objects:
    if o.type=='EMPTY':o.select_set(True)
 bpy.context.view_layer.objects.active=rig
 out=ROOT/'lod'/f'{d}m'/'941.glb';out.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
 ng,_=read(NEAR);lg,lb=read(out);nr={n["name"]:n for n in ng["nodes"]}
 for b in lg["nodes"]:
    a=nr.get(b["name"],{});q=b.get("rotation");r=a.get("rotation")
    if q and r and sum(x*y for x,y in zip(q,r))<-.99999:b["rotation"]=[-x for x in q]
 write(out,lg,lb);copy_clips(NEAR,out)
if __name__=='__main__':
 assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
 for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
