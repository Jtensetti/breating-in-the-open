"""433 Baking Day in Old Kettle: separate striped apron panels and child hood folds.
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
NEAR=ROOT/'rigged/433.glb';EXPECTED='ff607f1e78b19eb812247ccda41b4fbd41a52dabd018ed27b6303a0ea430ad95'
U=1235/910
def p(x,y,z):return Vector((x*U,y*U,z*U))
SKIN=(.021,.014,.045);INK=(.003,.002,.01);GLOW=(.191,.831,1.);MOON=(1.,.79,.36)
BONE=(.922,.716,.44);RIDGE=(1.,.871,.584);CREAM=(.863,.699,.482);LINEN=(.726,.515,.30);PLUM=(.119,.018,.05);EDGE=(.062,.012,.035);EMBER=(.318,.086,.055)
BLUE=(.044,.072,.135);WHEAT=(.839,.551,.235);WOOD=(.407,.147,.037);BRAN=(.171,.071,.032);SASH=(.32,.19,.16)
STRIPES=[(.28,.225,.21),(.30,.26,.23),(.58,.42,.26),(.73,.55,.31),(.89,.71,.45),(.74,.58,.36),(.64,.48,.31),(.45,.32,.23)]
MID={'Shell mask':680,'Mask lining':66,'Night crown':105,'Throat':36,'Trouser seat':64,'Ivory shirt':100,
'Left obsidian eye':90,'Right obsidian eye':90,'Flour scatter':95,'Apron knot':120}
FAR={'Mask lining':14,'Night crown':28,'Throat':6,'Trouser seat':24,'Ivory shirt':20,'Apron knot':24}
for side in ('Left','Right'):
 for n,m,fa in [('baker breeches',175,58),('open hand',110,0),('stocking',32,12),('moon inlay',28,0),('wheat spray',48,0)]:
    MID[side+' '+n]=m;FAR[side+' '+n]=fa
HOOD='Folding hood'
class SchoolFit(Fit):
 def make(self,name,source,coords,faces,col,closed=False,explicit=None):
    if source in ('Front apron','Rear apron','Flour scatter'):
        explicit=[]
        for v in coords:
            x,y,z=Vector(v)/U
            if z<524:
                front=1. if y<0 else 0.;drop=ease((525-z)/66);d='.L' if x>=0 else '.R'
                explicit.append({k:v for k,v in {'hips':1-drop,'lap'+d:front*drop,'vent'+d:(1-front)*drop}.items() if v>0})
            else:explicit.append(chain(['hips','spine','chest'],(z-526)/50))
    elif source in ('Shell mask','Mask lining','Night crown') or source.endswith('obsidian eye'):explicit=[{'head':1.} for v in coords]
    elif source in ('Folded kerchief','Laurel selvage'):explicit=[{'chest':1.} for v in coords]
    elif source=='Folded sash':explicit=[{'hips':1.} for v in coords]
    elif source==HOOD:explicit=[chain(['chest','neck','head'],(Vector(v).z/U-704)/24)for v in coords]
    elif source.endswith(('open hand','moon inlay')):explicit=[{'hand.'+source[0]:1.} for v in coords]
    return super().make(name,source,coords,faces,col,closed,explicit)
def aprons(f,d):
    for back in (False,True):
        n='Rear apron' if back else 'Front apron'
        def pt(a,t,h=0):
            q=3*sin(a*22+.4*t)+2*cos(a*13+t)+h
            z=535-t*((208 if back else 236)-16*a*a)+t*3*sin(6*a)
            w=ease((516-z)/98)
            return p((89+32*t+12*sin(pi*t)+q)*sin(a)*(1+.11*w)*(1+.14*w),(1 if back else -1)*(78+14*t+q)*cos(a)*(1+.28*w)*(1+.19*w),z)
        N=16 if d==40 else 8;ts=(0,.10,.26,.42,.58,.74,.88,.95,1) if d==40 else (0,.33,.67,1)
        aa=[-1.232+2.464*j/N for j in range(N+1)]
        def cloth(i,j):return STRIPES[j%8] if d==40 else STRIPES[(j%4)*2+1]
        f.grid(n,n,[[pt(a,t)for a in aa]for t in ts],cloth)
        if d==40:
            f.grid(n+' woven hem',n,[[pt(a,t,1.2)for a in aa]for t in (.958,1)],CREAM)
            for a in aa[1:-1]:
                f.grid(n+' cross stitch'+str(a),n,[[pt(a+u,t,2.1)for u in (-.014,.014)]for t in (.965,.995)],EMBER)
        elif not back:
            for a,t in ((-.45,.65),(-.58,.74),(.46,.79),(-.31,.53)):
                f.make('Flour scatter '+str(a),'Flour scatter',[pt(a-.065,t-.03,2),pt(a+.055,t-.02,2),pt(a+.045,t+.03,2),pt(a-.042,t+.052,2)],[(0,1,2,3)],CREAM)
    n='Folded sash';N=12 if d==40 else 10
    rows=(513,521,529,537,545,553,562)if d==40 else(513,534,562)
    for i,t in enumerate(rows):pass
    def at(a,z):
        w=ease((565-z)/31);r=94-(z-513)*.14;h=83-(z-513)*.18
        return p(r*sin(a)*(1+.128*w)*(1 if d==40 else 1.075),-h*cos(a)*(1+.16*w)*(1 if d==40 else 1.075),z+3*sin(2*a+.13*z))
    f.grid(n,n,[[at(j*tau/N,z)for j in range(N)]for z in rows],lambda i,j:SASH if i%2 else (.42,.27,.20),True,False)
def shawl(f,d):
    n='Folded kerchief'
    def at(a,t,d=0):
        v=max(0,-cos(a));r=5*sin(13*t+4*a)*t+d
        return p((43+64*t+r)*sin(a),-(45+29*t+r+v**3*(8+10*t))*cos(a),737-t*(26+13*sin(a)**2+104*v**3)+9*sin(a*4)*t)
    N=20 if d==40 else 8;tt=(0,.15,.3,.46,.61,.8,.96,1)if d==40 else(0,.35,.72,1)
    f.grid(n,n,[[at(j*tau/N,t)for j in range(N)]for t in tt],lambda i,j:LINEN if i in (1,len(tt)-2)else CREAM,True,False)
    n='Laurel selvage'
    for s in (-1,1):
        for j in range(7 if d==40 else 2):
            a=pi+s*(.13+j*(.15 if d==40 else .45))
            f.make(n+str(s)+str(j),n,[at(a,.86,2),at(a+s*.11,.96,2),at(a+s*.14,.83,2)],[(0,1,2)],EMBER)
def vest(f,d):
    rows=[(556,87,75,0,0),(578,82,69,0,0),(621,83,64,0,0),(675,87,59,0,0),(696,91,54,0,0),(707,78,51,0,0),(719,40,44,0,0)]
    P=profile(rows)
    def at(s,u,z,offset=0):
        w,h,x,y=P(z);a=.104+max(0,(z-647)/73)*.86;a=s*(a+(pi-a)*u)
        return p((w+offset)*sin(a),-(h+offset)*cos(a),z)
    N=12 if d==40 else 4
    ts=(556,578,621,647,675,696,707,719)if d==40 else(556,621,675,719)
    for s,side in ((1,'Left'),(-1,'Right')):
        n=side+' plum vest'
        f.grid(n,n,[[at(s,u/N,z)for u in range(N+1)]for z in ts],PLUM)
        if d==40:
            f.grid(n+' front seam',n,[[at(s,u,z,1.5)for u in (0,.024)]for z in ts],EDGE)
        elif d==120:
            n=side+' wheat spray'
            for i,z in enumerate((586,625,668)):
                a=.14+.015*i
                f.make(n+str(i),n,[at(s,a,z,2),at(s,a+.08,z+18,2),at(s,a+.018,z+8,2)],[(0,1,2)],WHEAT)
    n='Waistcoat lacing'
    for j in range(3):
        z=571+25*j
        for s in (-1,1):
            # Thin closure ribbons are continuous across the front gap.
            f.grid(n+str(j)+str(s),n,[[p(x+q,-79+4*i,z+dz)for q in (-1.9,1.9)]for i,(x,dz)in enumerate(((s*18,0),(-s*18,25)))],WHEAT)
def sleeves(f,s,d):
    side='Left' if s>0 else 'Right';n=side+' flour sleeve'
    rows=[(469,29,30,139,-20),(474,28,30,139,-20),(486,20,20,139,-19),(492,21,23,139,-18),(504,34,37,144,-17),(521,38,44,145,-15),(538,38,43,142,-13),(559,31,37,138,-11),(589,30,33,122,-7),(626,28,30,103,-2),(660,27,30,94,0),(684,24,29,82,0),(700,16,19,73,0)]
    N=12 if d==40 else 4
    if d==120:rows=[rows[j]for j in (0,2,5,8,11,12)]
    f.grid(n,n,[[p(s*x+w*sin(j*tau/N),y-h*cos(j*tau/N),z)for j in range(N)]for z,w,h,x,y in rows],lambda i,j:LINEN if i==1 else CREAM,True,False)
def clog(f,s,d):
    side='Left' if s>0 else 'Right';n=side+' ash clog'
    rows=[(0,32,69,-32),(5,36,73,-32),(15,39,76,-32),(32,39,75,-32),(43,35,66,-28),(49,32,46,-12),(56,30,34,-3),(58,29,32,-3)]
    N=10 if d==40 else 4
    if d==120:rows=[rows[j]for j in (0,2,3,7)]
    def at(a,z,w,h,y):
        x=w*sin(a);y=y-h*cos(a)
        return p(s*(58+x-.15*y),y+.15*x,z+max(0,cos(a))**4*max(0,1-abs(z-27)/24)*16)
    f.grid(n,n,[[at(j*tau/N,*row)for j in range(N)]for row in rows],lambda i,j:WOOD if i else BRAN,True,True)
def far_hand(f):
    for s,side in ((1,'Left'),(-1,'Right')):
        n=side+' open hand';N=4
        def hand(x,y,z):return p(s*(147+.88*x+.47*y-.065*(z-410)),-28-.47*x+.88*y,z)
        f.grid(n,n,[[hand(w*sin(j*tau/N),-d*cos(j*tau/N),z)for j in range(N)]for z,w,d in ((365,11,5),(414,21,14),(481,15,14))],SKIN,True,True)
        n=side+' moon inlay'
        f.make(n,n,[hand(1+10*cos(a),-14,424+10*sin(a))for a in (-1.9,0,1.9)]+[hand(8,-14,424)],[(0,1,3),(1,2,3)],MOON)
def hood(f,d):
    n=HOOD;N=20 if d==40 else 8
    path=profile([(0,-62,68,700,721,68),(.18,-70,120*.84,705,793,80),(.36,-74,120,708,865,85),(.56,-77,120*.74,710,906,86),(.76,-80,21,713,922,82),(1,-73,-46,718,910,71)])
    ts=(0,.15,.30,.48,.65,.82,.94,1) if d==40 else (0,.30,.56,.82,.96,1)
    def point(a,t,down=False):
        ca,sa=cos(a),sin(a);wave=3*sin(7*a+6*t)+2*sin(12*a-7*t);b=(1-ca)*.5
        if down:
            r=68+20*sin(pi*t)+wave;return p(sa*r,-ca*r+34*b*t,708+14*t+b*(39*t-12)+5*sin(t*pi*5+a*2))
        fr,back,lo,hi,r=path(t);return p(sa*(r-3+wave),fr*(1-b)+back*b+wave*b,lo*(1-b)+hi*b+wave*b)
    angles=[tau*j/N for j in range(N)];ob=f.grid(n,n,[[point(a,t) for a in angles] for t in ts],lambda i,j:EMBER if i==len(ts)-2 else CREAM,True,False)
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
    n='Shell mask';w=49
    rows=[(738,2,3,0,-61),(746,15,12,0,-57),(775,w*.66,28,0,-53),(803,w*.92,38,0,-51),(830,w,40,0,-48),(849,w*.97,39,0,-45),(871,w*.74,29,0,-44),(888,w*.38,15,0,-41),(893,2,3,0,-38)]
    guide=profile(rows)
    def face(x,z,d=0):
        width,h,_,y=guide(z);return p(x*width,y-h*sqrt(max(0,1-x*x))-d,z)
    for s,side in ((1,'Left'),(-1,'Right')):
        def eye(t,k,d=0):return face(s*(.19+.595*t),801+3*t+(k-.5)*24*sin(pi*t)**.62,d)
        for k in (0,1):
            def point(u,v):
                t=max(0,min(1,(u-.19)/.595));z=801+3*t+(k-.5)*24*sin(pi*t)**.62;return face(s*u,z+((891 if k else 740)-z)*v)
            us=(0,.19,.49,.785,1.);vs=(0,.53,1.)
            f.grid(n+str(s)+str(k),n,[[point(u,v) for u in us] for v in vs],BONE)
        for j in range(4):
            pts=[face(s*t*.92,826+12*j+13*(1-t*t),1.6) for t in (0,.5,1)]
            ribbon(f,n+' ridge'+str(s)+str(j),n,pts,2.1*U,RIDGE)
        n1=side+' obsidian eye'
        f.make(n1,n1,[eye(t,k,-2.5) for t,k in ((0,0),(.5,0),(1,0),(.5,1))],[(0,1,2,3)],INK)
        q=eye(.45,.5,-1.2);f.make(n1+' glow',n1,[q+Vector((0,-1,4)),q+Vector((4,-1,0)),q+Vector((0,-1,-4)),q+Vector((-4,-1,0))],[(0,1,2,3)],GLOW)

def cut(d):
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig];f=SchoolFit(rig,old)
    aprons(f,d);shawl(f,d);vest(f,d);h=hood(f,d)
    for s in (-1,1):sleeves(f,s,d);clog(f,s,d)
    if d==120:mask(f,d);far_hand(f)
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
    main=next(o for o in parts if o!=h);bpy.context.view_layer.objects.active=main;bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'433 distance {d}m opaque';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
    if 'source_section' in mesh:del mesh['source_section']
    bpy.ops.object.select_all(action='DESELECT')
    for o in [rig,mesh,h]:o.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    out=ROOT/'lod'/f'{d}m'/'433.glb';out.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    copy_clips(NEAR,out)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    for d in map(int,sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']):cut(d)
