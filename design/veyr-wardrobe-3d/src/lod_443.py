"""443 On the Canal Bridge: lapped hem, high leaf cape and golden hood folds.
Individually refitted distance clothes preserve the original child rig and climb.
"""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
from math import sin,cos,tau,pi,sqrt
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon
from lod_112 import components,reduce,normalize
from finish_fox import ease,chain,mix
from copy_lod_clips import copy_clips
from fox_men import profile as sample_profile
def profile(rows):return lambda z:sample_profile(rows,z)
NEAR=ROOT/'rigged/443.glb';EXPECTED='bed14ef0c12dc600e2434a7ce835b9fe2d7809cc16225a3684d326d78d36b411'
U=1295/910
def p(x,y,z):return Vector((x*U,y*U,z*U))
SKIN=(.021,.014,.045);INK=(.003,.002,.01);GLOW=(.191,.831,1.);MOON=(1.,.79,.36)
BONE=(.922,.716,.44);RIDGE=(1.,.871,.584);CREAM=(.863,.699,.482);LINEN=(.726,.515,.30);PLUM=(.119,.018,.05);EDGE=(.062,.012,.035);EMBER=(.318,.086,.055)
BLUE=(.044,.072,.135);WHEAT=(.839,.551,.235);WOOD=(.407,.147,.037);BRAN=(.171,.071,.032);SASH=(.32,.19,.16)
STRIPES=[(.28,.225,.21),(.30,.26,.23),(.58,.42,.26),(.73,.55,.31),(.89,.71,.45),(.74,.58,.36),(.64,.48,.31),(.45,.32,.23)]
MID={'Shell mask':680,'Mask lining':66,'Night crown':105,'Throat':36,'Seat':64,
'Joined shoulders sleeves wrists and palms':620,'Left obsidian eye':90,'Right obsidian eye':90,
'Canal collar':230,'Cross wound sash':210,'Horn toggles':200,'Offset facing':42,'Pier knot':140,'River pin':40}
FAR={'Mask lining':12,'Night crown':24,'Throat':6,'Seat':16,
'Joined shoulders sleeves wrists and palms':100,'Canal collar':0,'Cross wound sash':0,'Horn toggles':0,'Offset facing':6,'Pier knot':24,'River pin':6}
for side in ('Left','Right'):
 for n,m,fa in [('tucked breeches',150,48),('fingers',90,16),('open sleeve',150,0),('crescent',20,4)]:
    MID[side+' '+n]=m;FAR[side+' '+n]=fa
HOOD='Folding hood'
COAT=(.091,.139,.063);SHADOW=(.036,.061,.033);TRIM=(.558,.384,.126)
TIDE=(.017,.109,.100);GOLD=(.831,.439,.021);RUSSET=(.333,.144,.069)
LEATHER=(.049,.060,.051);SOLE=(.028,.018,.018);BRASS=(.445,.244,.070)
class CanalFit(Fit):
 def make(self,name,source,coords,faces,col,closed=False,explicit=None):
    if source.endswith('lapped panel'):
        explicit=[]
        for v in coords:
            x,y,z=Vector(v)/U
            drop=ease((525-z)/66);d='.L' if x>=0 else '.R';front=1. if y<0 else 0.
            explicit.append({k:v for k,v in {'hips':1-drop,'lap'+d:front*drop,'vent'+d:(1-front)*drop}.items() if v>0})
    elif source in ('Pale branch','Oiled half cape'):
        explicit=[mix('chest','cape',ease((-Vector(v).x/U-62)/51)*ease((695-Vector(v).z/U)/45)) for v in coords]
    elif source in ('Shell mask','Mask lining','Night crown') or source.endswith('obsidian eye'):explicit=[{'head':1.} for v in coords]
    elif source==HOOD:explicit=[chain(['chest','neck','head'],(Vector(v).z/U-704)/24)for v in coords]
    return super().make(name,source,coords,faces,col,closed,explicit)
def panels(f,d):
    for s,side in ((1,'Left'),(-1,'Right')):
      n=side+' lapped panel'
      def point(u,t,e=0):
        a=.21+s*u*(pi+.04);r=e+t*3.1*sin(10*a+2*t)+(2.6 if s==-1 else 0)
        z=541-237*t+5*t*cos(7*a)+t*(5*s+9*(1-cos(u*pi)))
        w=ease((516-z)/98);settle=ease((z-489)/41)
        return p((92+38*t+r)*sin(a)*(1+.11*w-.04*settle),-(81+23*t+r)*cos(a)*(1+.28*w-.03*settle),z)
      N=14 if d==40 else 6
      ts=(0,.12,.3,.48,.66,.82,.96,1) if d==40 else (0,.4,.82,1)
      f.grid(n,n,[[point(i/N,t) for i in range(N+1)] for t in ts],lambda i,j:TRIM if i==len(ts)-2 else COAT)
      if d==40:f.grid(n+' seam',n,[[point(u,t,1.3) for u in (0,.025)] for t in ts],SHADOW)
def cape(f,d):
    n='Oiled half cape'
    def at(u,t,e=0):
        a=-.13-u*3.03;k=sin(u*pi)
        x=(84+94*t**.56+e)*sin(a);y=-(85+33*t+e)*cos(a)
        return p(x,y+10*ease((y-15)/65),704+24*k-14*cos(a)-t*(69+51*k+11*cos(a)))
    N=20 if d==40 else 8
    ts=(0,.25,.5,.75,.93,1)if d==40 else(0,.5,.92,1)
    f.grid(n,n,[[at(i/N,t)for i in range(N+1)]for t in ts],lambda i,j:CREAM if i==len(ts)-2 else TIDE)
    n='Pale branch'
    N=16 if d==40 else 6
    f.grid(n,n,[[at(i/N,.86+.044*sin(i/N*96*.36)+z,2.4)for z in (-.016,.016)]for i in range(N+1)],CREAM)
    for i in range(1,N):
        a=i/N;b=(i-1)/N;f.make(n+str(i),n,[at(b,.86,2.5),at(a,.75,2.5),at(a,.62,2.5)],[(0,1,2)],CREAM)
def boots(f,s,d):
    side='Left' if s>0 else 'Right';n=side+' tall boot'
    rows=[(0,34,72,-37),(8,37,75,-37),(13,38,75,-37),(18,37,74,-37),(29,36,71,-34),(40,34,66,-31),(49,30,55,-23),(63,29,39,-7),(74,28,34,-1),(84,32,36,-2),(97,29,33,1),(138,33,36,1),(171,38,41,0),(182,41,43,0)]
    N=10 if d==40 else 4
    if d==120:rows=[rows[j]for j in (0,2,5,8,11,13)]
    def at(a,z,w,h,y):
        x=w*sin(a);y=y-h*cos(a)
        return p(s*(53+x-y*.13),y+.13*x,z)
    f.grid(n,n,[[at(j*tau/N,*row)for j in range(N)]for row in rows],lambda i,j:SOLE if i==0 else TRIM if i in (1,len(rows)-2)else LEATHER,True,True)
def far_accessories(f):
    n='Canal collar';N=6
    def collar(a,z,w,h):
       x=w*sin(a);y=-h*cos(a)
       y-=19*ease((y-28)/49)*ease((-x+22)/40)
       x*=1-.235*ease((-x+21)/52)
       y*=1-.18*ease((-x+35)/42)*ease((-y+35)/52)
       return p(x,y,z-14*cos(a))
    f.grid(n,n,[[collar(j*tau/N,z,w,h)for j in range(N)]for z,w,h in ((680,76,71),(699,94,86),(723,75,68))],GOLD,True,False)
    n='Cross wound sash';N=10
    f.grid(n,n,[[p((107+2*sin(3*a))*sin(a),-(100+2*cos(3*a))*cos(a),z+3*sin(a+.3)) for a in [j*tau/N for j in range(N)]]for z in (505,529,552)],lambda i,j:CREAM if i else LINEN,True,False)
    n='Horn toggles'
    for z in (391,438,485,558,590,622,650):
        t=max(0,(541-z)/237);x=(92+38*t)*sin(.21);y=-(81+23*t)*cos(.21)-14
        if z>=535:y=-68 if z<625 else -59
        f.make(n+str(z),n,[p(x+dx,y,z+dz)for dx,dz in ((-15,-4),(15,-4),(15,4),(-15,4))],[(0,1,2,3)],TRIM)
    for s,side in ((1,'Left'),(-1,'Right')):
       n=side+' open sleeve'
       rows=[(448,40,42,147,-15),(493,39,42,139,-11),(565,32,36,127,-2),(610,31,34,115,0)]
       f.grid(n,n,[[p(s*x+w*sin(j*tau/4),y-h*cos(j*tau/4),z)for j in range(4)]for z,w,h,x,y in rows],COAT,True,False)
def hood(f,d):
    n=HOOD;N=20 if d==40 else 8
    path=profile([(0,-62,68,700,721,68),(.18,-70,108*.84,705,793,80),(.36,-74,108,708,865,85),(.56,-77,108*.74,710,906,86),(.76,-80,21,713,922,82),(1,-73,-46,718,910,71)])
    ts=(0,.15,.30,.48,.65,.82,.94,1) if d==40 else (0,.30,.56,.82,.96,1)
    def point(a,t,down=False):
        ca,sa=cos(a),sin(a);wave=3*sin(7*a+6*t)+2*sin(12*a-7*t);b=(1-ca)*.5
        if down:
            r=68+20*sin(pi*t)+wave;return p(sa*r,-ca*r+34*b*t,708+14*t+b*(39*t-12)+5*sin(t*pi*5+a*2))
        fr,back,lo,hi,r=path(t);return p(sa*(r+13*sa**2*max(0,-ca+.45)*t+wave),fr*(1-b)+back*b+wave*b,lo*(1-b)+hi*b+wave*b)
    angles=[tau*j/N for j in range(N)];ob=f.grid(n,n,[[point(a,t) for a in angles] for t in ts],lambda i,j:EMBER if i==len(ts)-2 else GOLD,True,False)
    # The low-poly hood samples the same source pattern at the same parameters.
    # Retain two manual states and exact names, not an automatic rebake.
    ob.shape_key_add(name='Basis');low=ob.shape_key_add(name='Lowered');clear=ob.shape_key_add(name='Clearance')
    for v,(t,a) in enumerate((t,a) for t in ts for a in angles):
        x=point(a,t)/U;y=point(a,t,True)/U
        low.data[v].co=y*U/1000;w=max(0,min(1,(x.z-716)/172))
        r=Vector(((x.x+y.x)*.5*(1+.37*sin(w*pi)),(x.y+y.y)*.5+w*(100-.42*x.y),.53*x.z+.47*y.z+80*w*w))
        clear.data[v].co=r*U/1000
    low.value=0.0;clear.value=0.0
    return ob

def mask(f,d):
    n='Shell mask';w=54
    rows=[(738,2,3,0,-61),(746,15,12,0,-57),(775,w*.66,28,0,-53),(803,w*.92,38,0,-51),(830,w,40,0,-48),(849,w*.97,39,0,-45),(871,w*.74,29,0,-44),(888,w*.38,15,0,-41),(893,2,3,0,-38)]
    guide=profile(rows)
    def face(x,z,d=0):
        width,h,_,y=guide(z);return p(x*width,y-h*sqrt(max(0,1-x*x))-d,z)
    for s,side in ((1,'Left'),(-1,'Right')):
        def eye(t,k,d=0):return face(s*(.19+.595*t),801+11*t+(k-.5)*19*sin(pi*t)**.62,d)
        for k in (0,1):
            def point(u,v):
                t=max(0,min(1,(u-.19)/.595));z=801+11*t+(k-.5)*19*sin(pi*t)**.62;return face(s*u,z+((891 if k else 740)-z)*v)
            us=(0,.19,.49,.785,1.);vs=(0,.53,1.)
            f.grid(n+str(s)+str(k),n,[[point(u,v) for u in us] for v in vs],BONE)
        for j in range(3):
            pts=[face(s*t*.92,826+12*j+8*(1-t*t)-8*cos(6*t),1.6) for t in (0,.5,1)]
            ribbon(f,n+' ridge'+str(s)+str(j),n,pts,2.1*U,RIDGE)
        n1=side+' obsidian eye'
        f.make(n1,n1,[eye(t,k,-2.5) for t,k in ((0,0),(.5,0),(1,0),(.5,1))],[(0,1,2,3)],INK)
        q=eye(.45,.5,-1.2);f.make(n1+' glow',n1,[q+Vector((0,-1,4)),q+Vector((4,-1,0)),q+Vector((0,-1,-4)),q+Vector((-4,-1,0))],[(0,1,2,3)],GLOW)

def cut(d):
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=CanalFit(rig,old)
    panels(f,d);cape(f,d);h=hood(f,d)
    for s in (-1,1):boots(f,s,d)
    if d==120:mask(f,d);far_accessories(f)
    parts=f.parts;caps=MID if d==40 else FAR
    for ob in old:
        n=ob.name
        if not caps.get(n):bpy.data.objects.remove(ob,do_unlink=True);continue
        components(ob,limit=.01);reduce(ob,caps[n]);normalize(ob);ob.data.validate();ob.data.calc_loop_triangles();ob['source_section']=n;parts.append(ob)
    labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))};bpy.ops.object.select_all(action='DESELECT');stats={}
    for o in parts:
        n=o['source_section']
        if o!=h:
            bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free();o.data.update()
        bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
        for b in o.data.polygons:b.material_index=0
        o.data.calc_loop_triangles();stats[n]=stats.get(n,0)+len(o.data.loop_triangles)
        if o!=h:tagpart(o,labels,n);o.select_set(True)
    total=sum(stats.values());print('LOD',d,total,stats,flush=True);assert total<=(5000 if d==40 else 900),total
    main=next(o for o in parts if o!=h);bpy.context.view_layer.objects.active=main;bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'443 distance {d}m opaque';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
    if 'source_section' in mesh:del mesh['source_section']
    bpy.ops.object.select_all(action='DESELECT')
    for o in [rig,mesh,h]:o.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    out=ROOT/'lod'/f'{d}m'/'443.glb';out.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    copy_clips(NEAR,out)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
