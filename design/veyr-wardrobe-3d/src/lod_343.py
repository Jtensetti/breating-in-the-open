"""343 First Spring Rain — individually fitted oiled rainwear for a young Wingfolk.
Age-appropriate gathered sleeves, rolled denim, hood, four wing openings and
transparent independently skinned membranes; immutable accepted close asset.
"""
from pathlib import Path
import math,sys,hashlib,json
import bpy,bmesh
from mathutils import Vector
from math import sin,cos,tau,pi,sqrt,copysign
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lod_312 import Fit,bounded_uv,tagpart,ribbon,membrane
from lod_112 import components,reduce,hull,normalize
from finish_fox import ease,chain,mix
from copy_lod_clips import copy_clips
NEAR=ROOT/'rigged/343.glb';EXPECTED='ad48c62ff250c5a76f033ffa8815ed816db7d6d117cd2ee321b9036bcdd21ca4'
U=1210/910
def p(x,y,z):return Vector((x*U,y*U,z*U))
OCHRE=(.604,.216,.020); BRIGHT=(.863,.440,.068); SHADE=(.301,.082,.019)
DENIM=(.080,.093,.144); ROLL=(.184,.191,.246); SOCK=(.413,.238,.133)
LEATHER=(.122,.051,.027); CORD=(.708,.413,.141); SOLE=(.034,.024,.021); GOLD=(.509,.220,.070); FOAM=(.847,.624,.250)
BLUE=(.056,.095,.184); LIGHTBLUE=(.074,.12,.215); SEA=(.037,.168,.178); SEA2=(.084,.242,.25); SEADARK=(.041,.122,.125)
SKIN=(.485,.136,.047); HAIR=(.047,.012,.008); GLINT=(.141,.030,.012); BOW=(.019,.168,.168)
MID={'Cheeks and nose bridge':235,'Joined shoulders sleeves wrists and palms':550,'Neck':28,'Smile and eyes':210,'Seat':56,'Tide brooch':82}
FAR={'Cheeks and nose bridge':48,'Neck':6,'Smile and eyes':20,'Seat':10}
for side in ('Left','Right'):
    MID.update({side+' bound slot':88,side+' ear':36,side+' feelers':68,side+' fingers':70,side+' ribbed sock':55,side+' storm cuff':135})
    FAR.update({side+' ear':4,side+' fingers':12})
COAT='Split rain skirt';UPPER='Joined shoulders sleeves wrists and palms'
class RainFit(Fit):
    def make(self,name,source,coords,faces,col,closed=False,explicit=None):
        if source in (COAT,'Side closures'):
            explicit=[]
            for v in coords:
                x,y,z=Vector(v)/U
                if z>=517:
                    explicit.append(chain(['hips','spine','chest'],(z-507)/91));continue
                t=math.atan2(x,-y)*8/tau%8;j=math.floor(t);q=t-j
                low=ease((356-z)/97);reach=ease((517-z)/69)
                weights={'hips':1-reach}
                for h,w in ((j%8,1-q),((j+1)%8,q)):
                    weights['hem_'+str(h)]=reach*w*(1-low);weights['edge_hem_'+str(h)]=reach*w*low
                explicit.append({k:v for k,v in weights.items() if v>0})
        elif source=='Dropped hood' or source.endswith('bound slot'):explicit=[{'chest':1.} for v in coords]
        elif source=='Storm flap':explicit=[mix('chest','cape',ease((abs(Vector(v).x/U)-41)/82)) for v in coords]
        elif source=='Sash knot and tails':explicit=[mix('hips','sash',ease((526-Vector(v).z/U)/70)) for v in coords]
        return super().make(name,source,coords,faces,col,closed,explicit)

def skirt_pt(a,t,h=0):
    f=t*4*sin(11*a+t*3)+h
    x=(84+47*t+f)*sin(a);y=-(74+25*t+f)*cos(a);z=566-t*(241+10*cos(6*a)+10*cos(a))
    ex=ease((519-z)/143)
    return p(x*(1+.08*ex),y*(1+.22*ex),z)
def skirts(f,d):
    N=14 if d==40 else 5
    ts=(0,.20,.43,.70,.9,.956,.985,1) if d==40 else (0,.46,.96,1)
    for s in (-1,1):
        def pt(u,t,h=0):return skirt_pt(s*(u*pi+.01*t*(1-u)),t,h)
        f.grid(COAT+str(s),COAT,[[pt(j/N,t) for j in range(N+1)] for t in ts],
            lambda i,j:BRIGHT if i==len(ts)-2 or d==40 and i==len(ts)-4 else OCHRE)
        if d==40:ribbon(f,COAT+' centre binding'+str(s),COAT,[pt(0,t,1.3) for t in ts],1.7*U,SHADE)

def sash(f,d):
    n='Twisted sash';N=16 if d==40 else 6
    ts=(0,.25,.5,.75,1) if d==40 else (0,.5,1)
    f.grid(n,n,[[p((98+3*sin(a*5)+6*sin(pi*t))*1.081*sin(a),-(84+4*cos(3*a)+6*sin(pi*t))*1.11*cos(a),
       499+54*t+6*sin(3*a+.7*4*t)) for a in [tau*j/N for j in range(N)]] for t in ts],lambda i,j:SEA2 if i%2 else SEA,True,False)
    n='Sash knot and tails'
    for k in (0,1):
        def tie(u,t,offset=0):
            x=61+t*(24 if k else -8)+u*16;y=-88-25*t+6*k+3*sin(6*u+t*4);z=515-(218-38*k)*t+u*5
            return p(x,y-6*ease((z-427)/74)-offset,z)
        us=(-1,-.5,0,.5,1) if d==40 else (-1,0,1)
        ts=(0,.14,.33,.57,.79,.87,.91,.95,.98,1) if d==40 else (0,.5,.95,1)
        f.grid(n+' end '+str(k),n,[[tie(u,t) for u in us] for t in ts],lambda i,j:FOAM if i==len(ts)-2 or d==40 and i==len(ts)-4 else SEA if k else SEADARK)
        for j in range(7 if d==40 else 2):
            u=-.87+1.74*j/(6 if d==40 else 1);q=tie(u,1)
            f.make(n+' fringe '+str(k)+str(j),n,[q+Vector((-2,0,0)),q+Vector((2,0,0)),q+Vector((2,1,-17)),q+Vector((-2,1,-17))],[(0,1,2,3)],FOAM)
    N=10 if d==40 else 4
    f.grid(n+' knot',n,[[p(64+w*sin(a),-88-h*cos(a),z) for a in [tau*j/N for j in range(N)]] for z,w,h in ((495,14,13),(520,26,21),(541,17,14))],SEA2,True,True)
    if d==40:
        for s in (-1,1):ribbon(f,n+str(s),n,[p(63,-99,518),p(64+s*21,-110,534),p(67+s*24,-112,520),p(64,-104,515)],4*U,SEA2)

def hood(f,d):
    n='Dropped hood';N=12 if d==40 else 6
    rows=[(678,16,13,95),(695,58,27,86),(720,85,41,72),(746,88,39,68),(762,75,31,65)]
    if d==120:rows=[rows[j] for j in (0,2,4)]
    f.grid(n+' rear',n,[[p(w*sin(a),y-h*cos(a),z) for a in [tau*j/N for j in range(N)]] for z,w,h,y in rows],OCHRE,True,True)
    # Folded front opening remains raised but leaves the face unobstructed.
    N=14 if d==40 else 6
    def opening(a,k):
        z=727+9*k-24*cos(a)+6*sin(3*a);w=81+5*k;h=75+4*k
        return p((w+10)*sin(a),-(h+8)*cos(a),z)
    rows=[(.0),(.5),(1.2),(2.0)] if d==40 else (0,2)
    f.grid(n+' collar',n,[[opening(a,k) for a in [tau*j/N for j in range(N)]] for k in rows],lambda i,j:BRIGHT if i==len(rows)-2 else OCHRE,True,False)

def flap(f,d):
    n='Storm flap'
    def pt(u,t,h=0):
        a=.15-u*3.06;k=sin(u*pi)
        return p((74+106*t**.57+h)*sin(a),-(78+34*t+h)*cos(a),718-25*cos(a)+18*k-t*(31+71*k+19*cos(a))+h*.2)
    N=16 if d==40 else 5
    ts=(0,.24,.53,.82,.95,1) if d==40 else (0,.94,1)
    f.grid(n,n,[[pt(j/N,t,1 if d==40 else 3.8) for j in range(N+1)] for t in ts],lambda i,j:FOAM if i==len(ts)-2 else BLUE if j%3 else LIGHTBLUE)
    if d==40:
        ribbon(f,n+' embroidered stem',n,[pt(j/20,.82+.038*sin(.42*j*4.5),2.1) for j in range(21)],1.8*U,FOAM)
        for j in range(16):
            u=(j+.4)/16;v=.81+.038*sin(.42*u*90)
            f.make(n+' leaflet '+str(j),n,[pt(u,v,3),pt(u+.01,.73,3),pt(u+.033,.63,3),pt(u+.034,.76,3)],[(0,1,2,3)],FOAM)
    else:
        for j in range(4):
            u=(j+.4)/4
            f.make(n+' leaf '+str(j),n,[pt(u,.86,6.8),pt(u+.03,.73,6.8),pt(u+.08,.62,6.8),pt(u+.07,.77,6.8)],[(0,1,2,3)],FOAM)

def trousers(f,s,d):
    side='Left' if s>0 else 'Right';n=side+' rolled trouser';N=10 if d==40 else 4
    rows=[(155,35,36,0),(179,36,37,1),(190,43,43,0),(211,53,49,0),(230,49,47,0),(251,45,46,0),(307,51,53,-7),(380,49,51,0),(420,41,46,0)]
    if d==120:rows=[rows[j] for j in (0,3,6,8)]
    else:rows=[rows[j] for j in (0,2,3,5,6,7,8)]
    def pos(a,z,w,h,y,extra=0):
        w+=extra;h+=extra
        x=s*(56+w*sin(a));y=y-h*cos(a);inset=ease((z-238)/76)
        if z>389:x*=1-.12*inset
        else:x+=(s*52-x)*.22*inset
        y*=1-.22*inset
        return p(x,y,z)
    f.grid(n,n,[[pos(a,z,w,h,y) for a in [tau*j/N for j in range(N)]] for z,w,h,y in rows],DENIM,True,False)
    rows=[(158,38,38,0),(164,43,43,0),(187,45,46,0),(192,42,45,0)] if d==40 else [(158,40,40,0),(192,44,45,0)]
    f.grid(n+' roll',n,[[pos(a,z,w,h,y,1.) for a in [tau*j/N for j in range(N)]] for z,w,h,y in rows],ROLL,True,False)

def shoes(f,s,d):
    side='Left' if s>0 else 'Right';n=side+' deck boot';N=8 if d==40 else 4
    rows=[(0,33,71,s*63,-35),(7,38,75,s*63,-35),(15,38,75,s*63,-35),(30,36,69,s*62,-33),(46,31,53,s*60,-21),(62,29,37,s*56,-6),(78,29,33,s*56,-2),(105,32,36,s*56,0),(125,38,40,s*56,0),(134,37,39,s*56,0)]
    if d==120:rows=[rows[j] for j in (0,2,4,9)]
    else:rows=[rows[j] for j in (0,2,3,4,5,7,8,9)]
    def pos(a,z,w,h,x,y):return p(x+w*sin(a),y-h*cos(a),z)
    f.grid(n,n,[[pos(a,*row) for a in [tau*j/N for j in range(N)]] for row in rows],lambda i,j:SOLE if i==0 else LEATHER,True,True)
    for z in ((119,132) if d==40 else (130,)):
        f.grid(n+' upper binding'+str(z),n,[[p(s*56+39*sin(a),-42*cos(a),z+h) for a in [tau*j/N for j in range(N)]] for h in (-2.5,2.5)],CORD,True,False)
    if d==40:
        for k in (-1,1):
            pts=[p(s*56+34*sin(a),-37*cos(a),76+k*17*cos(a)) for a in [i*tau/10 for i in range(11)]]
            ribbon(f,n+' tie '+str(k),n,pts,3*U,CORD)
        for j in (-1,1):ribbon(f,n+' bow'+str(j),n,[p(s*56,-41,76),p(s*56+j*23,-44,85),p(s*56+j*17,-49,71),p(s*56,-42,76),p(s*56+j*13,-56,52)],2.3*U,FOAM)
    else:
        for k in (-1,1):ribbon(f,n+' crossed cord'+str(k),n,[p(s*56-29,-31,76+k*20),p(s*56,-55,76),p(s*56+29,-31,76-k*20)],3*U,CORD)

def hair(f,d):
    n='Curled crown';N=14 if d==40 else 6
    def cap(a,t):
        edge=1.94-.97*cos(a)+.11*sin(5*a);b=.04+(edge-.04)*t
        r=1.15+.047*cos(7*a)*sin(pi*t/2)
        return p(r*63*sin(a)*sin(b),5-r*69*cos(a)*sin(b),819+1.14*76*cos(b)+4*sin(5*a)*sin(pi*t))
    ts=(.03,.18,.37,.57,.77,.94,1) if d==40 else (.05,.38,.72,1)
    f.grid(n,n,[[cap(j*tau/N,t) for j in range(N)] for t in ts],lambda i,j:GLINT if (i+j)%5==0 else HAIR,True,False)
    if d==40:
        for j in range(22):
            a=j*2.4;b=.23+.66*sqrt((j+.5)/22);v=cap(a,b);normal=Vector((sin(a),-cos(a),.3)).normalized();u=normal.cross(Vector((0,0,1))).normalized();w=normal.cross(u).normalized()
            r=(10.5+2*sin(2.8*j))*U;ring=[v+r*(u*cos(k*tau/6)+w*sin(k*tau/6)) for k in range(6)]
            f.make(n+' curl'+str(j),n,[v+normal*r*.75,*ring],[(0,1+k,1+(k+1)%6) for k in range(6)],GLINT if j%3==0 else HAIR)
    n='Wrapped knot';N=10 if d==40 else 5
    rows=[(840,12,17,80),(852,34,32,76),(882,49,40,80),(902,32,32,82),(930,12,14,79)] if d==40 else [(842,17,20,78),(882,49,40,80),(926,16,18,79)]
    f.grid(n+' bun',n,[[p(24+w*sin(a),y+h*cos(a),z) for a in [tau*j/N for j in range(N)]] for z,w,h,y in rows],lambda i,j:GLINT if j%4==0 else HAIR,True,True)
    for s in (-1,1):
        pts=[p(24,102,867),p(24+s*28,111,871),p(24+s*22,112,853),p(24,104,867),p(24+s*10,100,832),p(24+s*18,107,801)]
        if d==120:pts=[pts[j] for j in (0,1,3,5)]
        ribbon(f,n+' bow'+str(s),n,pts,3.8*U,BOW)

def far_face(f):
    n='Cheeks and nose bridge';N=6
    rows=[(758,12,22,-24),(774,39,47,-12),(796,56,59,-4),(819,56,59,-3),(850,55,59,0),(881,26,30,3)]
    def point(a,z,w,h,y):return p(w*sin(a),y-h*cos(a)-(8 if z in (796,819) and abs(a)<.001 else 0),z)
    ob=f.grid(n,n,[[point(a,z,w,h,y) for a in [tau*j/N for j in range(N)]] for z,w,h,y in rows],SKIN,True,False)
    from mathutils.bvhtree import BVHTree
    ob.data.calc_loop_triangles();tree=BVHTree.FromPolygons([ob.matrix_world@v.co*1000 for v in ob.data.vertices],[tuple(t.vertices) for t in ob.data.loop_triangles],all_triangles=True)
    def project(x,z,h):
        q=p(x,-100,z);q.y=-400;hit=tree.ray_cast(q,Vector((0,1,0)))[0]
        if hit is None:raise ValueError(('eye outside cheek',x,z))
        hit.y-=h
        return hit
    n='Smile and eyes'
    for side in (-1,1):
        f.make(n+' sclera'+str(side),n,[project(side*x,z,1.3) for x,z in [(10,819),(21,825),(33,820),(21,814)]],[(0,1,2,3)],(.847,.644,.407))
        f.make(n+' iris'+str(side),n,[project(side*x,z,3.8) for x,z in [(15,819),(21,824),(27,819),(21,815)]],[(0,1,2,3)],(.017,.007,.007))
        f.make(n+' brow'+str(side),n,[project(side*x,z,2.4) for x,z in [(10,830),(20,835),(34,831),(20,832)]],[(0,1,2,3)],HAIR)
    ribbon(f,n+' smile',n,[project(-17,786,2.2),project(0,783,2.3),project(17,786,2.2)],1.5*U,(.2,.03,.02))

def feelers(f,s):
    n=('Left' if s>0 else 'Right')+' feelers'
    for j in range(2):
        pts=[(35,-32,864),(53,-41,896-12*j),(104+14*j,-30,919-38*j),(119+16*j,-13,903-38*j)]
        ribbon(f,n+str(j),n,[p(s*x,y,z) for x,y,z in pts],[2.5*U,2*U,1.7*U,1.8*U],(.332,.089,.018))

def slot(f,s):
    side='Left' if s>0 else 'Right';n=side+' bound slot';N=4
    f.grid(n,n,[[p(s*(47+r*14*sin(j*tau/N)),91,642+r*25*cos(j*tau/N)) for j in range(N)] for r in (.64,1)],GOLD,True,False)
    for j in (0,1):
        root=f.rig.matrix_world@f.rig.data.bones[('fore_root' if j==0 else 'hind_root')+('.L' if s>0 else '.R')].head_local*1000
        start=p(s*(47-4*j),86,651-17*j)
        f.make(n+' hinge'+str(j),n,[start+Vector((-4,0,-4)),start+Vector((4,0,-4)),root+Vector((4,0,0)),root+Vector((-4,0,0))],[(0,1,2,3)],GOLD)

def hardware(f,d):
    n='Side closures';ob=f.byname[n];coords=[ob.matrix_world@v.co*1000/U for v in ob.data.vertices]
    for s in (-1,1):
        for z in (402,466,578,628):
            # Actual source hardware lies on the asymmetric side panel; fit a
            # broad carved toggle and a cream keeper against its center cloud.
            q=[v for v in coords if s*v.x>0 and abs(v.z-z)<18]
            c=sum(q,Vector())/len(q);x,y,z=c
            y=min(v.y for v in q)-.5
            f.make(n+' toggle '+str(s)+str(z),n,[p(x-9,y,z-4),p(x+9,y,z-4),p(x+9,y,z+4),p(x-9,y,z+4)],[(0,1,2,3)],GOLD)
            if d==40:
                for k in (-1,1):
                    f.make(n+' keeper '+str(s)+str(z)+str(k),n,[p(x+k*10-4,y-1.6,z-5),p(x+k*10+4,y-1.6,z-5),p(x+k*10+4,y-1.6,z+5),p(x+k*10-4,y-1.6,z+5)],[(0,1,2,3)],LEATHER)
                f.make(n+' bar '+str(s)+str(z),n,[p(x-8,y-2.8,z-2),p(x-8,y-2.8,z+2),p(x+8,y-2.8,z+2),p(x+8,y-2.8,z-2)],[(0,1,2,3)],FOAM)
    if d==120:
        n='Tide brooch';f.make(n,n,[p(4,-105,693+12),p(4+12,-105,693),p(4,-105,693-12),p(4-12,-105,693),p(4,-108,693)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],GOLD)

def far_upper(f):
    n=UPPER;N=6
    rows=[(520,94,76),(575,82,69),(686,93,60),(724,35,34)]
    f.grid(n+' torso',n,[[p(w*sin(a),-h*cos(a),z) for a in [tau*j/N for j in range(N)]] for z,w,h in rows],OCHRE,True,False)
    for s,side in ((1,'Left'),(-1,'Right')):
        n=UPPER;N=4
        rows=[(420,153,15,19,-18),(476,142,36,39,-12),(560,129,31,36,-4),(690,78,43,38,0)]
        f.grid(side+' sleeve',n,[[p(s*(x+w*sin(a)),y-h*cos(a),z) for a in [tau*j/N for j in range(N)]] for z,x,w,h,y in rows],lambda i,j:SKIN if i==0 and False else OCHRE,True,False)
        f.grid(side+' palm',n,[[p(s*(x+w*sin(a)),y-h*cos(a),z) for a in [tau*j/4 for j in range(4)]] for z,x,w,h,y in ((384,156,14,19,-25),(419,153,13,14,-19))],SKIN,True,True)
        n=side+' storm cuff';N=5
        f.grid(n,n,[[p(s*(x+w*sin(a)),y-h*cos(a),z) for a in [tau*j/N for j in range(N)]] for z,x,w,h,y in ((425,152,21,23,-18),(443,150,26,26,-16),(476,141,42,43,-10))],lambda i,j:BRIGHT if i==0 else OCHRE,True,False)
        n=side+' ribbed sock';N=4
        f.grid(n,n,[[p(s*56+w*sin(a),-h*cos(a),z) for a in [tau*j/N for j in range(N)]] for z,w,h in ((132,27,28),(166,30,29))],SOCK,True,False)

def cut(d):
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(NEAR));rig,=[o for o in scene.objects if o.type=='ARMATURE']
    for tr in rig.animation_data.nla_tracks:tr.mute=True
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis.identity()
    bpy.context.view_layer.update();old=[o for o in scene.objects if o.type=='MESH' and o.find_armature()==rig]
    f=RainFit(rig,old);skirts(f,d);sash(f,d);hood(f,d);flap(f,d);hair(f,d);hardware(f,d)
    for s,side in ((1,'Left'),(-1,'Right')):
        trousers(f,s,d);shoes(f,s,d)
        if d==120:slot(f,s);feelers(f,s)
    if d==120:far_upper(f);far_face(f)
    parts=f.parts;wings=[];caps=MID if d==40 else FAR
    for side in ('Left','Right'):
        obs=[o for o in parts if o['source_section']==side+' deck boot'];floor=min((o.matrix_world@v.co).z for o in obs for v in o.data.vertices)
        for o in obs:
            inv=o.matrix_world.inverted()
            for v in o.data.vertices:
                q=o.matrix_world@v.co;q.z-=floor;v.co=inv@q
            o.data.update()
    for ob in old:
        n=ob.name
        if n.endswith(' wing'):
            membrane(ob,d);wings.append(ob);continue
        if not caps.get(n) or (d==120 and n in ('Smile and eyes','Cheeks and nose bridge')):
            bpy.data.objects.remove(ob,do_unlink=True);continue
        # Connected joined bodice must never be split, while individual eye and
        # skin details receive component-sensitive reduction.
        if n!=UPPER:components(ob,limit=.008 if n in ('Eyes and pollen dots','Smile and eyes') or n.endswith(('bound slot','feelers','fingers')) else .018)
        reduce(ob,caps[n]);normalize(ob);ob.data.validate();ob.data.calc_loop_triangles()
        ob['source_section']=n;parts.append(ob)
    labels={n:i+1 for i,n in enumerate(sorted(set(o['source_section'] for o in parts)))}
    bpy.ops.object.select_all(action='DESELECT')
    stats={}
    for o in parts:
        n=o['source_section'];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free();o.data.update()
        bounded_uv(o);o.data.materials.clear();o.data.materials.append(bpy.data.materials['Dyed surfaces'])
        for b in o.data.polygons:b.material_index=0
        o.data.calc_loop_triangles();assert len(o.data.loop_triangles)>0,n
        tagpart(o,labels,n);o.select_set(True);stats[n]=stats.get(n,0)+len(o.data.loop_triangles)
    total=sum(len(o.data.loop_triangles) for o in parts+wings);print('LOD',d,total,stats,flush=True)
    assert total<=(5000 if d==40 else 900),total
    bpy.context.view_layer.objects.active=parts[0];bpy.ops.object.join();mesh=bpy.context.object;mesh.name=f'343 distance {d}m opaque';mesh['source_sections']=json.dumps({v:k for k,v in labels.items()})
    if 'source_section' in mesh:del mesh['source_section']
    bpy.ops.object.select_all(action='DESELECT')
    for o in [rig,mesh,*wings]:o.select_set(True)
    for o in scene.objects:
        if o.type=='EMPTY':o.select_set(True)
    bpy.context.view_layer.objects.active=rig
    out=ROOT/'lod'/f'{d}m'/'343.glb';out.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_yup=True,export_extras=True,export_attributes=True,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_frame_range=False,export_optimize_animation_size=True,export_reset_pose_bones=True,export_cameras=False,export_lights=False)
    copy_clips(NEAR,out)
if __name__=='__main__':
    assert hashlib.sha256(NEAR.read_bytes()).hexdigest()==EXPECTED
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['40','120']
    for d in map(int,args):cut(d)
