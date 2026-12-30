"""342 Lyrhaven Courier — individually fitted navy coat, leaf cape, striped
trousers and green dock wraps with amber transparent wings. Immutable close."""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
from math import sin,cos,tau,pi,exp,copysign
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon,membrane
from lod_112 import components,reduce,hull,normalize
from finish_fox import ease,chain,mix
from copy_lod_clips import copy_clips
from m342 import profile,U as U0
NEAR=ROOT/'rigged/342.glb';EXPECTED='1748811010770e82f3ba8294c37b90424ca6d0f4f3ed595b5cc34a92fb85a5ac'
U=U0*1000
def p(x,y,z):return Vector((x*U,y*U,(926-z)*U))
NAVY=(.021,.020,.051); INDIGO=(.044,.037,.098); SHADOW=(.011,.010,.030); OYSTER=(.880,.687,.423); BONE=(.847,.687,.468)
GOLD=(.503,.246,.072); TRIM=(.283,.175,.127); GREEN=(.089,.107,.061); MOSS=(.184,.188,.087); SOLE=(.067,.034,.019)
OCHRE=(.366,.105,.011); HEMP=(.745,.371,.095); SAND=(.597,.231,.037); BARK=(.147,.041,.012)
SKIN=(.509,.202,.095); WHITE=(.863,.738,.546); GREY=(.319,.235,.191); SILVER=(.546,.456,.356); COFFEE=(.08,.054,.048)
PLUM=(.091,.053,.068); MAUVE=(.171,.098,.102); SOOT=(.034,.022,.036); ASH=(.07,.041,.058)
MID={'Amber feelers':115,'Crossed ochre sash':270,'Eyes and pollen dots':170,'Five carved bars':115,
 'Forked beard and moustache':165,'Gathered trouser seat':80,'Neck and face':280,'Right bound shoulder':72,
 'Silver hair and topknot':420,'Smile':54,'Split high collar':140,'Vented midnight coat':385}
FAR={'Neck and face':40,'Forked beard and moustache':20,'Eyes and pollen dots':12,'Smile':8,'Gathered trouser seat':20,'Right bound shoulder':0}
for side in ('Left','Right'):
 for n,m,fa in [('brocade sleeve',180,38),('hand',105,16),('peaked cuff',92,0),('reinforced wing apertures',75,0),('side cinches',70,0),('wrapped dock shoe',175,0)]:
    MID[side+' '+n]=m;FAR[side+' '+n]=fa
class CourierFit(Fit):
    def make(self,name,source,coords,faces,col,closed=False,explicit=None):
        if source=='Left leaf cape':explicit=[mix('chest','cape',ease((abs(Vector(v).x/U)-52)/46)) for v in coords]
        if source=='Right sash knot and fringed ends':explicit=[chain(['hips','sash','fringe'],(534-Vector(v).z/U)/109) for v in coords]
        if source.endswith('apertures'):explicit=[{'chest':1.} for v in coords]
        return super().make(name,source,coords,faces,col,closed,explicit)

def trousers(f,s,d):
    side='Left' if s>0 else 'Right';n=side+' striped voluminous trousers'
    rows=[(368,21,32,32,4,1),(396,32,43,38,4,1.8),(447,43,56,43,3,2.8),(522,49,61,49,3,4.6),
          (580,50,62,51,3,5.6),(626,51,66,54,4,5.7),(676,47,66,52,4,5.1),(717,50,69,51,4,5.2),
          (745,47,62,50,4,5.7),(775,41,52,48,5,5.6),(790,34,39,45,5,4),(810,20,26,45,5,2),(816,17,20,45,5,1.7)]
    sample=profile(rows)
    def pos(a,t):
        w,h,x,y,e=sample(t);q=exp(-((t-709)/87)**2)
        skew=.15*sin(t*.027+sin(a))+.15*q*cos(t*.06+a)
        r=e*(.84*sin(a*10)+.47*sin(a*6+t*.026)+.22*cos(a*14+.013*t))+q*4*cos(a*3+t*.059)
        x=s*(x+(w+r)*(1.08 if d==120 else 1)*sin(a+skew));y=y-(h+r)*(1.06 if d==120 else 1)*cos(a+skew);z=t+q*7*sin(2*a+.053*t)
        h=(926-z)
        a1=ease((545-h)/76)*ease((h-175)/89)
        x+=(s*50-x)*.26*a1;x=s*max(4,s*x);y*=1-.09*a1
        return p(x,y,z)
    ts=(368,447,522,626,717,775,816) if d==40 else (368,455,630,755,816)
    N=12 if d==40 else 6
    f.grid(n,n,[[pos(j*tau/N,t) for j in range(N)] for t in ts],lambda i,j:MAUVE if j%3==1 else PLUM if j%3==0 else ASH,True,True)
def cape(f,d):
    name='Left leaf cape'
    def at(a,v,d=0):
        c=cos(a);j=sin(a)
        x=36+54*j+(1+45*j)*sin(pi*.5*v)**.71
        y=-(36+30*v+9*sin(pi*v)+d)*c+v*5*sin(a*4)
        x+=v*4.11*sin(a*7)+d*j
        z=151+14*j+v*(48+39*j)+3*v*sin(a*7)
        if c<0:x+=10*c*c;y-=10*c*c*v**1.5
        return p(x,y,z)
    N=20 if d==40 else 5
    ts=(0,.2,.4,.7,.95,1) if d==40 else (0,.95,1)
    f.grid(name,name,[[at(pi*j/N,v) for j in range(N+1)] for v in ts],
        lambda i,j:INDIGO if i!=len(ts)-2 else OYSTER)
    # Sew ivory leaves onto the same bias-cut surface, sharing the cape joint.
    for i in range(12 if d==40 else 3):
        a=(i+.5)*pi/(12 if d==40 else 3)
        v=.87;sign=1 if a<pi/2 else -1
        pts=[at(a,v,2.2),at(a-.06,v-.10,2.2),at(a+.07*sign,v-.24,2.2),at(a+.06,v-.10,2.2)]
        f.make(name+' leaf'+str(i),name,pts,[(0,1,2,3)],OYSTER)
    if d==40:f.grid(name+' embroidered runner',name,[[at(pi*j/N,v,1.6) for j in range(N+1)] for v in (.87,.89)],OYSTER)
def sash(f,d):
    name='Right sash knot and fringed ends'
    for i in (0,1):
        def at(u,v):
            w=11+(20 if i else 24)*sin(2.36*v)
            x=-41-12*v+w*u-4*sin(7*v)-6*i
            y=-81-2*sin(pi*v)-max(0,34*v-21)-16*i-5*u+(3+6*v)*sin(8*u-1.6*v)+4*cos(4*u+2*v)+(7+6*i)*exp(-(v/.17)**2)
            z=376+v*(285-130*i)+v*v*(-35*u+22*sin(4*u+.58*i))
            return p(x,y,z)
        us=(-1,-.5,0,.5,1) if d==40 else (-1,0,1)
        ts=(0,.16,.34,.53,.73,.92,1) if d==40 else (0,.44,1)
        f.grid(name+str(i),name,[[at(u,v) for u in us] for v in ts],
               lambda j,k:HEMP if d==40 and j==len(ts)-2 else SAND if i else OCHRE)
        for k in range(7 if d==40 else 1):
            u=-.9+1.8*k/(6 if d==40 else 1);q=at(u,1)
            f.make(name+' fringe'+str(i)+str(k),name,[q+Vector((-3,0,0)),q+Vector((3,0,0)),q+Vector((3,0,-12)),q+Vector((-3,0,-12))],[(0,1,2,3)],HEMP)
    # The knot's upper surface follows hip and sash weighting.
    f.grid(name+' knot',name,[[p(-43+18*sin(a),-72-19*cos(a),z) for a in [tau*j/(8 if d==40 else 4) for j in range(8 if d==40 else 4)]] for z in (366,389)],SAND,True,True)

GUIDE=profile([(149,31,34,0,3),(158,56,44,0,1),(176,95,52),(189,101,56),(207,92,59),(237,85,62,0,-3),
    (264,77,59,0,-2),(293,70,53),(317,64,49),(342,61,48),(380,68,55,0,2),(405,79,66,0,3),(436,89,72,0,4),(470,98,78,0,4)])
def coatpos(a,t,d=0):
    w,h,x,y,_=GUIDE(t);f=max(0,(t-380)/90)
    r=d+1.22*sin(8*a+.052*t)+f*(3.48*cos(12*a)+2.1*sin(6*a-.051*t))
    return p(x+(w+r)*sin(a),y-(h+r)*cos(a),t-f*(19*sin(a)**2+11*max(0,-cos(a))**2.5))
def middle_wrap(f):
    n='Crossed ochre sash';N=16
    f.grid(n,n,[[coatpos(j*tau/N,t+6*cos(j*tau/N+1.45),10.0+2.6*sin(i*pi/2)) for j in range(N)] for i,t in enumerate((335,348,359,372,384,397))],
           lambda i,j:SAND if i%2 else HEMP,True,False)
    f.grid(n+' crossed tie',n,[[coatpos(-.69+2.01*u,382-47*u+h,17) for h in (-10,10)] for u in (0,.17,.34,.5,.67,.84,1)],HEMP)
    n='Five carved bars'
    for i in range(5):
        t=189+32.5*i;w=GUIDE(t)[0]
        pts=[coatpos(math.asin(x/w),t+h,8) for x,h in [(-24,-2),(24,-2),(24,2),(-24,2)]]
        f.make(n+str(i),n,pts,[(0,1,2,3)],BONE)
        a=coatpos(0,t,11)
        f.make(n+' knot'+str(i),n,[a+Vector((-6,0,0)),a+Vector((0,-2,-5)),a+Vector((6,0,0)),a+Vector((0,-2,5))],[(0,1,2,3)],GOLD)

def far_coat(f):
    n='Vented midnight coat';N=6
    f.grid(n,n,[[coatpos(j*tau/N,t,1.7) for j in range(N)] for t in (149,189,292,380)],NAVY,True,False)
    for j in range(N):
        a=j*tau/N;b=(j+1)*tau/N
        f.grid(n+' vent'+str(j),n,[[coatpos(k,t,2.8) for k in (a+.04,b-.04)] for t in (378,470)],INDIGO if j%2 else NAVY)
    n='Crossed ochre sash'
    f.grid(n,n,[[coatpos(j*tau/8,t+6*cos(j*tau/8+1.45),9.2) for j in range(8)] for t in (337,367,398)],lambda i,j:OCHRE if i%2 else SAND,True,False)
    f.grid(n+' crossing',n,[[coatpos(-.69+2.01*u,382-47*u+h,16) for h in (-10,10)] for u in (0,.5,1)],HEMP)
    n='Split high collar'
    f.grid(n,n,[[p(w*sin(a),-h*cos(a),z+max(0,cos(a))*14) for a in [tau*j/6 for j in range(6)]] for w,h,z in ((34,38,134),(36,52,156))],NAVY,True,False)
    n='Right bound shoulder'
    ribbon(f,n,n,[p(-84,-44,171),p(-97,0,155),p(-83,42,171)],4.5,BONE)
    n='Five carved bars'
    for i in range(5):
        t=189+32.5*i;w=GUIDE(t)[0]
        pts=[coatpos(math.asin(x/w),t+h,8) for x,h in [(-24,-2),(24,-2),(24,2),(-24,2)]]
        f.make(n+str(i),n,pts,[(0,1,2,3)],BONE)
    for s,side in ((1,'Left'),(-1,'Right')):
        n=side+' peaked cuff'
        f.grid(n,n,[[p(s*(139+22*sin(a)),-26-25*cos(a),z+13*sin(a)) for a in [tau*j/4 for j in range(4)]] for z in (430,440)],BONE,True,False)
        n=side+' side cinches'
        for t in (257,311):
            f.make(n+str(t),n,[coatpos(s*a,t+h,5) for a,h in ((.75,-3),(1.3,-3),(1.3,3),(.75,3))],[(0,1,2,3)],GOLD)
        n=side+' reinforced wing apertures'
        # Original named roots are independently chest-fixed; narrow ring and links.
        c=p(s*26,61,200)
        for k in ('fore','hind'):
            root=f.rig.matrix_world@f.rig.data.bones[k+'_root.'+side[0]].head_local*1000
            f.make(n+k,n,[c+Vector((-5,0,-5)),c+Vector((5,0,-5)),root+Vector((5,0,0)),root+Vector((-5,0,0))],[(0,1,2,3)],GOLD)
        f.grid(n+' ring',n,[[c+Vector((r*15*sin(j*tau/4),0,r*23*cos(j*tau/4))) for j in range(4)] for r in (.64,1)],GOLD,True,False)

def shoes(f,s,d):
    n=('Left' if s>0 else 'Right')+' wrapped dock shoe';N=8 if d==40 else 4
    rows=[(802,21,25,4),(816,22,25,4),(849,22,26,3),(876,22,27,2),(900,23,29,-1)]
    if d==120:rows=[rows[j] for j in (0,2,4)]
    f.grid(n+' shaft',n,[[p(s*(44+w*sin(a)),y-h*cos(a),t+3*sin(2*a)) for a in [tau*j/N for j in range(N)]] for t,w,h,y in rows],
           lambda i,j:MOSS if i%2==0 else GREEN,True,True)
    N=6 if d==40 else 4
    rows=[(-105,4,903,925),(-72,27,891,925),(-32,22,873,925),(17,22,886,925),(30,5,899,925)]
    if d==120:rows=[rows[j] for j in (0,1,2,4)]
    def at(y,w,t,b,j):
        a=tau*j/N+pi/4
        x=w*sin(a);z=t+(b-t)*(1-cos(a))/2 if d==40 else (b if j in (1,2) else t)
        return p(s*(44+x-.136*y),y+.136*x,z)
    f.grid(n+' foot',n,[[at(*row,j) for j in range(N)] for row in rows],lambda i,j:SOLE if j in (1,2) else GREEN,True,True)
def far_hair(f,d):
    n='Silver hair and topknot';N=5 if d==120 else 10
    f.grid(n+' scalp',n,[[p(w*sin(a),y-h*cos(a),t+6*sin(3*a)) for a in [tau*j/N for j in range(N)]]
      for t,w,h,y in [(27,8,17,9),(40,42,60,8),(74,44,50,19),(105,30,36,32)]],
      lambda i,j:SILVER if j%2 else GREY,True,True)
    f.grid(n+' knot',n,[[p(w*sin(a),y-h*cos(a),t) for a in [tau*j/4 for j in range(4)]] for t,w,h,y in [(5,10,12,64),(28,21,23,64),(47,11,12,65)]],SILVER,True,True)
    n='Amber feelers'
    for s in (-1,1):
        for x,y,z in [(75,69,26),(91,84,54)]:
            ribbon(f,n+str(s)+str(x),n,[p(s*25,-36,43),p(s*52,11,25+.25*(z-26)),p(s*x,y,z+1.7*s)],2.8,GOLD)

def cut(d):
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    bpy.context.view_layer.update()
    old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    fit=CourierFit(rig,old);cape(fit,d);sash(fit,d)
    skip={'Left leaf cape','Right sash knot and fringed ends'}
    if d==40:middle_wrap(fit);skip|={'Crossed ochre sash','Five carved bars'}
    for s,side in ((1,'Left'),(-1,'Right')):
        trousers(fit,s,d);skip.add(side+' striped voluminous trousers')
        shoes(fit,s,d);skip.add(side+' wrapped dock shoe')
    if d==120:
        far_coat(fit);far_hair(fit,d);skip|={'Vented midnight coat','Crossed ochre sash','Split high collar','Five carved bars','Silver hair and topknot','Amber feelers'}
        for side in ('Left','Right'):skip|={side+' reinforced wing apertures',side+' side cinches'}
    parts=fit.parts;wings=[];caps=MID if d==40 else FAR
    for side in ('Left','Right'):
        group=[o for o in parts if o['source_section']==side+' wrapped dock shoe']
        floor=min((o.matrix_world@v.co).z for o in group for v in o.data.vertices)
        for o in group:
            inv=o.matrix_world.inverted()
            for v in o.data.vertices:
                q=o.matrix_world@v.co;q.z-=floor;v.co=inv@q
            o.data.update()
    for o in old:
        name=o.name
        if name.endswith('wing'):
            membrane(o,d);wings.append(o);continue
        if name in skip or not caps.get(name):
            bpy.data.objects.remove(o,do_unlink=True);continue
        if d==40:components(o,limit=.008 if name in ('Eyes and pollen dots','Five carved bars','Forked beard and moustache','Silver hair and topknot') or name.endswith('apertures') else .022)
        else:
            if name.endswith('hand'):hull(o,rig)
            elif name in ('Eyes and pollen dots','Forked beard and moustache','Smile','Neck and face'):components(o,limit=.015)
            else:components(o,largest_only=True)
        reduce(o,caps[name]);normalize(o);o.data.validate();o.data.calc_loop_triangles()
        o['source_section']=name
        print('PART',d,name,len(o.data.loop_triangles),flush=True);parts.append(o)
    labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))}
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:
        name=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free();o.data.update()
        bounded_uv(o)
        o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
        for b in o.data.polygons:b.material_index=0
        o.data.calc_loop_triangles();assert len(o.data.loop_triangles)>0,name
        tagpart(o,labels,name);o.select_set(True)
    total=sum(len(o.data.loop_triangles) for o in parts+wings);print('LOD',d,total,flush=True)
    assert total<=(5000 if d==40 else 900),total
    bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join()
    mesh=bpy.context.object;mesh.name=f'342 distance {d}m opaque'
    mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
    if 'source_section' in mesh:del mesh['source_section']
    bpy.ops.object.select_all(action='DESELECT')
    for o in [rig,mesh,*wings]:o.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    out=ROOT/'lod'/f'{d}m'/'342.glb';out.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,
     export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,
     export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,
     export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    copy_clips(NEAR,out)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']
    for d in map(int,args):cut(d)
