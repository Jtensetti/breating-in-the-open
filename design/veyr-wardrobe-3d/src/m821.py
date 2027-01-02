"""821 · The Well Keeper of Oruun. Bearfolk head and paw stock adapted from V108.
The wider hat uses the two-opening technique from 721. Plate coordinates, Z up.
"""
from form import *

U = 2.028/906
def pt(p):
    return tuple(i*U for i in p)
def ball3(p,r,c,n=14,m=8,rot=None):
    ball(pt(p), pt(r) if isinstance(r,(tuple,list)) else r*U,c,n,m,rot)
def radii(r):
    return [v*U for v in r] if isinstance(r,(tuple,list)) else r*U
def cord(p,r,c,n=6,loop=False):
    tube([pt(v) for v in p],radii(r),c,n,closed=loop)
def sweep(p,r,c,n=6,k=3):
    curve([pt(v) for v in p],radii(r),c,n,steps=k)
def binding(p,x,y,r,c,n=32):
    ring(pt(p),x*U,y*U,r*U,c,n)
def rows3(rows,c,n=24,f=0,amp=0):
    loft([pt(row[:5])+tuple(row[5:]) for row in rows],c,n,folds=f,amp=amp)
def grid(rows,c,closed=True,caps=True,smooth=True):
    verts=[pt(v) for row in rows for v in row]
    n=len(rows[0])
    faces=[]
    cols=[]
    colour=lambda i,j: c(i,j) if callable(c) else c
    for i in range(len(rows)-1):
        for j in range(n if closed else n-1):
            a=i*n+j
            b=i*n+(j+1)%n
            faces.append((a,b,b+n,a+n))
            cols.append(colour(i,j))
    if closed and caps:
        faces.extend([tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))])
        cols.extend((colour(0,0),colour(len(rows)-2,0)))
    mesh(verts,faces,cols,smooth)

def params(rows,z):
    for a,b in zip(rows,rows[1:]):
        if z<=b[0]:
            f=max(0,(z-a[0])/(b[0]-a[0]))
            return [x+(y-x)*f for x,y in zip(a[1:],b[1:])]
    return rows[-1][1:]
def surface(rows,a,z,h=0):
    x,y,c,d=params(rows,z)[:4]
    return (c+(x+h)*sin(a),d-(y+h)*cos(a),z)
def leaf(p,q,w,c,bend=(0,0,0),normal=(0,-1,0),thick=.35):
    p,q=Vector(p),Vector(q)
    v=(q-p).normalized()
    u=v.cross(Vector(normal)).normalized()
    if u.length < .1: u=v.cross(Vector((1,0,0))).normalized()
    d=u.cross(v)
    rows=[]
    for t,b in [(0,.14),(.32,.93),(.58,1),(.85,.51),(1,.028)]:
        x=p.lerp(q,t)+Vector(bend)*sin(t*pi)
        rows.append([x+w*b*(u*sin(a*tau/6)+thick*d*cos(a*tau/6)) for a in range(6)])
    grid(rows,c)
def rosette(p,r,n,col,heart,normal=(0,-1,0)):
    p,ax=Vector(p),Vector(normal).normalized()
    u=ax.cross(Vector((0,0,1))).normalized()
    v=u.cross(ax)
    for i in range(n):
        t=tau*i/n
        e=u*cos(t)+v*sin(t)
        x=p+e*r*(1 if i%2 else .91)
        leaf(p,x,1.96*r/n,col[i%len(col)],ax*r*.12,ax,.42)
    ball3(p+ax*r*.093,.205*r,heart,12,7)
from mathutils import Euler, Matrix
def xyz(p): return Vector(p)*U
def rot(e):
    return e if isinstance(e,Matrix) else Euler(e or (0,0,0)).to_matrix()
def at(p,e,q): return Vector(p)+rot(e)@Vector(q)
def sph(p,r,c,n=14,m=8,e=None):
    if isinstance(e,Matrix): e=e.to_euler()
    ball(xyz(p),tuple(xyz(r)) if hasattr(r,'__len__') else r*U,c,n,m,e)
def pipe(ps,r,c,n=7,k=1,cl=False):
    f=[q*U for q in r] if isinstance(r,list) else r*U
    ps=[xyz(p) for p in ps]
    if k==1: tube(ps,f,c,n,cl)
    else: curve(ps,f,c,n,k,cl)
def circle(p,rx,ry,r,c,e=None,n=24):
    pipe([at(p,e,(rx*cos(a*tau/n),ry*sin(a*tau/n),0)) for a in range(n)],r,c,6,cl=True)
def surround(p,rx,rz,r,c,e=None,n=24):
    circle(p,rx,rz,r,c,rot(e)@rot((pi/2,0,0)),n)
def spow(x,e): return copysign(abs(x)**e,x)
def skin(rows,c,n=28,smooth=True,closed=False):
    vs=[xyz(v) for row in rows for v in row]
    fs=[]; cs=[]
    for j in range(len(rows) if closed else len(rows)-1):
        for i in range(n):
            a=j*n; b=(a+n)%len(vs); u=(i+1)%n
            fs.append((a+i,a+u,b+u,b+i))
            if callable(c): cs.append(c(j,i))
    if not closed:
        fs+=[list(range(n)),list(range(len(vs)-n,len(vs)))]
        if callable(c): cs.extend([c(0,0),c(len(rows)-2,0)])
    mesh(vs,fs,cs if cs else c,smooth)
def shape(rows,c,n=28,exp=1,wr=0,f=6,seed=.4,p=(0,0,0),e=None):
    def point(a,j,row):
        z,w,d,x,y,q=(*row,0,0,0)[:6]
        wv=q or wr
        u=a*f+seed+j*.87
        b=1+wv*(sin(u)+.45*sin(3*a-j*1.14)+.15*sin(2*u))
        return at(p,e,(x+w*spow(sin(a),exp)*b,y-d*spow(cos(a),exp)*b,z+wv*min(w,d)*(sin(3*a+j*1.6)*1.3+sin(2*a-j*.53))))
    skin([[point(i*tau/n,j,row) for i in range(n)] for j,row in enumerate(rows)],c,n)

def build():
    rng=random.Random(821)
    fur,amber,cinnamon,shade,brown='4d2b24','7b422b','b87743','311e1e','3e221e'
    wheat,sand,gold,lip='c68d58','dea967','d9a267','321d19'
    indigo,lapis,blue='273057','384778','516287'
    linen=mat('Unbleached canvas','dfc19e',0,.85)
    facing=mat('Ivory flax','f4dbb8',0,.82)
    gusset=mat('Thin gauze','e8c596',0,.93)
    welt,umber,inside='ad8058','815734','bd9066'
    brass=mat('Well brass','c89655',.62,.36)
    brightbrass=mat('Polished edge','f2c477',.61,.3)
    bronze=mat('Aged brass recess','774427',.62,.49)
    leather=mat('Red boot hide','813c26',0,.48)
    bright=mat('Scuffed toe','9d5130',0,.53)
    black,walnut,straw='2d1c1b','512b1f','be7750'
    cloth='73503c'
    eye=mat('Brown glass','261513',.08,.14)
    claw=mat('Horn','2f201e',.05,.32)
    def lock(p,axis,width,length,c,depth=.68,normal=None):
        d=Vector(axis).normalized()
        u=d.cross(Vector(normal) if normal else Vector((p[0],p[1],0)).normalized()).normalized()
        v=d.cross(u)
        p=Vector(p)
        rows=[]
        for t,k,q in [(0,.25,0),(.28,1,-.28),(.65,.72,-.34),(1,.05,-.86)]:
            a=p+t*length*d+width*q*v
            rows.append([a+width*k*(cos(j*tau/6)*u+sin(j*tau/6)*depth*v) for j in range(6)])
        skin(rows,c,6)

    section('Broad head and brown ruff')
    shape([(707,50,53,0,1),(735,58,56,0,0),(754,63,61,0,0),
           (778,73,71,0,-1),(791,78,78,0,-2),(804,79,79,0,-3),
           (820,72,76,0,-5),(837,67,69,0,-8),(851,60,63,0,-6),
           (864,52,54,0,-2),(875,44,45,0,0),(882,27,29),(886,8,11)],fur,40,wr=.018,f=13)
    for z,rx,ry,count,l in [(753,49,43,20,19),(777,58,56,28,17),(792,70,69,32,23),
                            (809,75,74,32,31),(823,69,73,34,35),(841,62,66,32,28),(853,56,59,28,24)]:
        for i in range(count):
            a=tau*(i+rng.random()*.54)/count+.03*z
            x=rx*sin(a)
            y=-ry*cos(a)-4
            if z>=792 and y<-33 and abs(x)<(31 if z<838 else 35): continue
            c=rng.choice([brown,fur,'5f372c','57312a',amber if z>813 else fur])
            w=rng.uniform(6.11,9.23)
            lock((x,y,z+rng.uniform(-2,3)),(.18*sin(a)+rng.uniform(.02,.23)*copysign(1,x),.22-.19*cos(a),-1),
                 w,l*rng.uniform(.81,1.11),c)
    for i in range(24):
        x=rng.uniform(-25,25)
        y=-74-5*cos(x*.055)
        z=rng.uniform(786,804)
        lock((x,y,z),(x*.018,.14,-1),rng.uniform(4.5,8),rng.uniform(17,29),rng.choice([brown,shade,fur,amber]))
    for side in (-1,1):
        for j in range(21):
            x=side*rng.uniform(18,50)
            y=-83+.54*(abs(x)-19)
            z=808+21*sin(.034*abs(x))+rng.uniform(-13,4)
            lock((x,y,z),(side*.42,.29,-1),4.8,rng.uniform(14,32),
                rng.choice([cinnamon,amber,wheat,'d8a56a']),normal=(side*.43,-.89,0))
    section('Muzzle and nose')
    # Elliptical sections running along the snout, with narrower bridge and jowls.
    def snout(rows,c,n=28):
        skin([[Vector((sin(a*tau/n)*w,y,z-d*cos(a*tau/n))) for a in range(n)] for y,z,w,d in rows],c,n)
    snout([(-50,818,35,31),(-70,820,34,28),(-88,816,31,24),(-107,816,25,19),(-117,814,17,14),(-120,815,7,9)],wheat)
    snout([(-48,831,31,34),(-65,833,25,29),(-87,828,22,22),(-104,826,21,19),(-119,830,21,15),(-126,831,14,9),(-129,832,6,6)],gold)
    for s in (-1,1):
        sph((s*11,-111,815),(14,16,11),sand,18,10,(0,.12*s,0))
        pipe([(0,-126,813),(s*9,-127,809),(s*19,-119,809),(s*26,-108,813),(s*31,-91,818)],[1.6,1.9,1.7,1.4,.4],lip,7,3)
        for k in range(6):
            x=s*(9+k%3*3.1); z=822-4*(k//3)-k%3*.65
            sph((x,-126.5+(k%3)*.65,z),.87,amber,7,4)
        for k in range(12):
            q=rng.uniform(0,1)
            lock((s*(22+q*7),-108+q*28,814+rng.random()*14),(s*.45,.68,-.65),3,13,rng.choice([wheat,gold,'bd8a55']))
    shape([(819,3,4,0,-126),(824,10,7,0,-127),(833,16,10,0,-127),(840,15,9,0,-126),
           (843,11,7,0,-125),(844,6,5,0,-124)],mat('Satin nose','392929',0,.32),22,.86)
    for s in (-1,1):
        sph((s*8,-135,832),(4.5,2.4,5.1),'1a1011',14,8,(.1,s*.57,0))
        pipe([(s*3,-135,842),(s*9,-135,840),(s*14,-132,838)],[.4,1.1,.2],'694c41',6,3)
    pipe([(0,-131,828),(0,-129,820),(0,-126,812)],1.2,lip,6)
    section('Eyes and brows')
    for s in [-1,1]:
        p=(s*26,-70,842); e=(0,0,s*.35)
        def face(x,y,z): return at(p,e,(s*x,y,z))
        sph(face(1,1,-.5),(19,10,15),brown,19,12,e)
        sph(face(.5,-3,1),(12,9.5,9),shade,18,10,e)
        sph(face(0,-6,0),(8.2,7.3,7.9),eye,18,11,e)
        sph(face(-1,-11,0),(6,3.9,6.68),mat('Umber iris','d78a3f',0,.2),15,9,e)
        sph(face(-2,-13,0),(3.8,2.3,4.7),'1c1010',13,9,e)
        sph(face(-3,-15.58,2.5),2.1,'ffeacf',9,6)
        pipe([face(*v) for v in [(-11,-9,-1),(-7,-12,4),(-1,-11,7),(7,-11,5),(12,-9,0),(17,-7,0)]],[.5,1.7,2.4,2.4,1,.2],shade,7,3)
        pipe([face(*v) for v in [(-11,-9,-1),(-5,-11,-5),(2,-11,-6),(8,-10,-4),(12,-8,-1)]],[.4,1.5,2,1.7,.3],cinnamon,7,3)
        pipe([face(*v) for v in [(-14,-4,4),(-8,-5,10),(0,-4,13),(11,-3,10),(21,0,5),(27,6,1)]],[1,4,5,6,4,.2],amber,8,3)
        for j in range(9):
            lock(face(3+j*1.35,-6-j*.2,-10+j*2),(s,.75,-.55),2.5,14,rng.choice([fur,amber,cinnamon]),normal=(s*.45,-1,.1))

        for j in range(4):
            pipe([face(5+j*2,-11+j*.71,5),face(10+j*2,-10,5.4),face(15+j*2,-8,7.3+j*.56)],
                 [1.29,.94,.13],shade,5,2)
            lock(face(-7+j*3,-8,10),(s*.9,.02,.28),2.88,16+j,cinnamon if j%2 else wheat,
                 normal=(s*.24,-1,.1))

    for s in (-1,1):
        section(('Right' if s<0 else 'Left')+' round ear')
        p=(s*60,2,888)
        e=(0,s*.23,s*.46)
        pipe([(s*47,2,844),(s*54,2,861),(s*60,2,880)],[19,16,14],fur,14,2)
        def ear(x,y,z): return at(p,e,(x,y,z))
        sph(p,(19,14,21),fur,18,11,e)
        sph(ear(0,-10,0),(15,6,17),shade,14,9,e)
        sph(ear(0,-15,0),(9,2,12),'7d4934',14,9,e)
        surround(ear(0,-8,0),15,17,3.54,amber,e)
        for j in range(24):
            a=tau*j/24
            lock(ear(14*sin(a),-8,16*cos(a)),rot(e)@Vector((sin(a),.34,cos(a))),3.4,rng.uniform(5,8.5),rng.choice([fur,shade,'5d3523',brown]),normal=(.1,-1,.1))

    section('Breeches and saddle seat')
    seat=[(374,53,57,0,4),(398,90,81,0,3),(441,113,98,0,2),
          (471,117,101,0,1),(494,111,97,0,0),(526,91,79,0,0),(551,84,76,0,0)]
    rows3(seat,cloth,32)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' riding breeches')
        leg=[(166,40,42,87,9),(182,45,46,87,5),(190,47,45,87,3),(199,52,49,85,1),
            (210,53,51,84,-1),(217,49,48,83,-4),(228,52,50,83,-6),
            (241,54,57,80,-8),(254,52,57,77,-10),(270,54,61,72,-12),
            (299,56,68,69,-9),(331,58,73,65,-4),(354,60,76,63,-3),
            (389,64,80,61,0),(413,66,81,60,4),(442,65,84,57,7),
            (469,61,78,55,6),(498,54,74,51,3),(518,42,70,44,2),(529,33,55,40,1)]
        def thigh(a,z,d=0):
            w,h,x,y=params(leg,z)
            k=exp(-((z-223)/32.5)**2)
            r=d+1.53*sin(6*a-.016*z)+k*3.6*sin(.233*z+3*a+s)
            return Vector((s*(x+(w+r)*sin(a)),y-(h+r)*cos(a),z+6.46*k*cos(.13*z+2*a)))
        grid([[thigh(tau*j/34,z) for j in range(34)] for z,*_ in leg],cloth)
        for a in [-1.57,.82,1.51]:
            cord([thigh(a,z,1.06) for z,*_ in leg],1.61,walnut)
        section(side+' red leather boot')
        boot=[(34,29,39,92,3),(52,31,37,92,4),(64,30,34,92,5),
              (72,35,38,92,5),(80,32,33,92,4),(91,34,35,92,4),
              (99,32,33,91,3),(111,37,39,90,4),(136,44,45,89,6),
              (159,48,50,88,7),(176,49,51,88,6),(191,51,52,88,4)]
        def bootpoint(a,z,d=0):
            w,h,x,y=params(boot,z)
            k=exp(-((z-87)/17)**2)
            r=d+k*3.08*sin(.173*z+a*3+s)
            return Vector((s*(x+(w+r)*sin(a)),y-(h+r)*cos(a),z+4.37*k*sin(2*a+.13*z)+z*.041*sin(a)))
        grid([[bootpoint(tau*j/34,z) for j in range(34)] for z,*_ in boot],leather)
        for a in [1.41,pi,-1.47]:
            cord([bootpoint(a,z,1.23) for z,*_ in boot],1.63,walnut)
            cord([bootpoint(a+.06,z,1.53) for z,*_ in boot],.97,straw)
        for z,r,c in [(191,2.7,walnut),(187,1.4,bright),(183,.95,straw)]:
            cord([bootpoint(tau*j/36,z,1.52) for j in range(36)],r,c,5,True)
        for z in [64,78,91]:
            sweep([bootpoint(.36*j,z+2*sin(1.82*j+s*z),1.71) for j in range(-4,5)],
              [.27,1.2,1.9,2.2,2.7,2.4,2.08,1.58,.13],bright)
        def foot(x,y,z):
            return Vector((s*(92+1.41*x-y*.153),y*1.24+.17*x,z*1.21))
        heel=[(0,18,17),(4,19,17),(16,17,16),(22,18,17)]
        grid([[foot(rx*sin(tau*j/22),13-ry*cos(tau*j/22),z) for j in range(22)]
            for z,rx,ry in heel],lambda i,j: black if i==0 else walnut)
        shoe=[(-102,4,0,9),(-99,18,0,17),(-92,25,0,24),(-79,28,0,29),(-59,28,0,34),
              (-41,25,3,41),(-23,22,13,51),(-4,21,17,56),(13,22,17,52),(27,17,17,40),(31,6,17,34)]
        out=[]
        for y,w,z,top in shoe:
            out.append([foot(x*w,y,z+h) for x,h in [(1,3),(.93,0),(-.93,0),(-1,3),(-1,7),(-.96,9),(.96,9),(1,7)]])
        grid(out,lambda i,j: '362019' if j in (0,1,2,3,7) else bright)
        grid([[foot(.97*w*sin(tau*j/20),y,z+6+max(0,top-5-z)*max(0,cos(tau*j/20))**.62)
            if j<6 or j>14 else foot(.95*w*sin(tau*j/20),y,z+5+3*cos(tau*j/20)) for j in range(20)]
            for y,w,z,top in shoe],lambda i,j: bright if i<=3 else leather)
        for s1 in (-1,1):
            cord([foot(w*s1*.99,y,z+7) for y,w,z,t in shoe],1.3,straw,5)
            sweep([foot(s1*x,y,z) for x,y,z in [(20,28,44),(23,9,38),(22,-2,31),(21,-12,21)]],1.7,bright)
        cord([foot(27.5*sin(a),-59-4*cos(a),7+27*max(0,cos(a))**.67)
            for a in [-pi/2+pi*j/16 for j in range(17)]],1.55,walnut)

    section('Short tail')
    tail=[(380,3,5,0,103),(391,11,13,0,111),(404,16,18,0,113),
          (420,16,17,0,104),(434,10,12,0,96),(446,6,6,0,88)]
    rows3(tail,brown,20,7,.056)
    for i in range(18):
        a=tau*i/18
        for z,r in [(431,6),(416,4)]:
            n=Vector((sin(a),-cos(a),0))
            leaf(surface(tail,a,z,-1),surface(tail,a+.11,z-30+3*sin(a*3),1),r,
               rng.choice([fur,amber,brown]),n*4.4,n,.49)
    section('Short front lining')
    under=[(379,84,94,0,-5),(389,91,96,0,-6),(427,102,97,0,-6),
           (472,101,95,0,-7),(509,83,81,0,-8),(537,78,74,0,0)]
    grid([[surface(under,(j/10-1)*1.26,z) for j in range(21)] for z,*_ in under],facing,False)
    for z in [382,390]:
        cord([surface(under,(j/10-1)*1.26,z,1.3) for j in range(21)],1.74,inside)
    section('Fitted curved coat')
    body=[(533,93,80,0,-1),(552,90,78,0,-3),(570,93,82,0,-5),
          (596,98,88,0,-8),(615,106,103,0,-11),(638,110,113,0,-14),
          (662,112,106,0,-13),(681,114,97,0,-9),(700,121,89,0,-5),
          (716,131,82,0,-2),(727,122,76,0,1),(738,96,70,0,3),(749,72,65,0,3)]
    def bod(a,z,d=0):
        p=Vector(surface(body,a,z,d))
        p.y+=exp(-((z-636)/43)**2)*max(0,cos(a))**2*(10*exp(-(p.x/23)**2)-5)
        p.z+=exp(-((z-577)/32)**2)*3.3*sin(6*a+z*.171)
        return p
    grid([[bod(i*tau/56,z) for i in range(56)] for z,*_ in body],linen)
    for a in (-2.47,-.66,.66,2.47,pi):
        def seam(z,h):
            return bod(a+(.48 if a>0 else -.48)*(-1 if abs(a)>2 else 1)*((z-533)/216)**1.85*(a!=pi),z,h)
        cord([seam(z,.74) for z in range(533,748,6)],1.37,welt)
        cord([seam(z,1.68) for z in range(533,748,6)],.83,facing)
    flap=[(530,-.03),(563,-.26),(588,-.37),(615,-.49),(640,-.51),(661,-.45),
          (679,-.29),(696,-.047),(711,.19),(724,.34)]
    def cross(z,x=0,h=0):
        return bod(params(flap,z)[0]+x/101,z,h+2.35)
    grid([[cross(z,x) for x in [-8,-4,0,4,8]] for z in range(533,725,4)],indigo,False)
    for a in (-8,8):
        cord([cross(z,a,.53) for z in range(533,725,4)],1.45,blue)
    section('Turned collar and blue vines')
    for s in (-1,1):
        def collar(a,z,h=0):
            r=76+2.89*cos(z*.14)+h
            return Vector((s*r*sin(a),-1-r*1.092*cos(a),z-7*max(0,cos(a))**3))
        grid([[collar(.43+t*.003+(pi-.43-t*.003)*i/22,727+t)
               for i in range(23)] for t in range(0,46,3)],linen,False)
        for z in (767,772):
            cord([collar(.55+(pi-.55)*i/38,z,1) for i in range(39)],2.14,indigo)
        cord([collar(.43+t*.003,727+t,1.7) for t in range(0,46,3)],3.74,indigo)
        cord([collar(a,743+3*sin(4*a),1.1) for a in [.63+.065*k for k in range(39)]],1.45,indigo)
        for j in range(12):
            a=.68+j*.194
            v=Vector((s*sin(a),-cos(a),0))
            leaf(collar(a,744+3*sin(4*a),1.27),collar(a+.13,758-4*(j%2),1.45),3.49,
                 lapis if j%2 else indigo,v*1.71,v)
            leaf(collar(a,743+3*sin(4*a),1.26),collar(a+.12,737,1.41),2.38,indigo,v*1.62,v)
        for a in [.21,.27]:
            cord([bod((.33+j*.026)*s,717-10*j/20+(a-.21)*83,2) for j in range(21)],1.17,blue)
        for i in range(5):
            a=.47+i*.088
            leaf(bod(s*a,715-2*i,3),bod(s*(a+.06),704-i*2,3.34),2.52,indigo,(s*1,-3,1),(s*.51,-.89,.1))

        # Facing strips bridge the open front of the stand collar to the
        # placket. The narrow wedge of fur stays visible at the throat.
        def turn(t,u):
            top=collar(.43+t*.135,727+t*45,1.58)
            inner=Vector((s*(6+18*t),-92+t*15,717+31*t))
            return top.lerp(inner,u)+Vector((0,-4*sin(pi*u),0))
        grid([[turn(j/6,i/5) for i in range(6)] for j in range(7)],facing,False)
        cord([turn(j/6,1) for j in range(7)],1.97,welt,5)
        sweep([turn(.08,.27),bod(.23*s,718,3),bod(.1*s,717,3),bod(0,716,4)],
              [2.4,3.54,3.72,4.14],indigo)
        for j in range(6):
            a=s*(.39-.035*j)
            x=25-3.74*j
            leaf((s*x,-71,760),(s*(x-3),-89,725+.95*j),5.5,
                 amber if j%2 else brown,(s*4,-5,1),(sin(a),-cos(a),0),.67)

    section('Wide belt and sun buckle')
    def belt(a,z,d=0):
        r=96+.19*(550-z)+d
        return Vector((r*sin(a),-2-(r-5)*cos(a),z-6*cos(a)))
    grid([[belt(tau*j/48,z) for j in range(48)] for z in [537,541,551,561,564]],walnut)
    for z,col,r in [(537,black,1.8),(541,leather,1.3),(560,leather,1.32),(564,black,1.92)]:
        cord([belt(tau*j/48,z,1.18) for j in range(48)],r,col,5,True)
    for a in [-1.46,pi,1.46]:
        grid([[belt(a+(j-2)*.034,z,2.38) for j in range(5)] for z in (534,552,567)],inside,False)
        for k in (-1,1):
            cord([belt(a+.074*k,z,2.39) for z in (534,552,567)],1.74,umber)
    ball3((0,-97,544),(29,8,21),bronze,24,12)
    ball3((0,-102,544),(25,7,18),brass,24,12)
    for r,col,h in [(25,brightbrass,2.1),(20,bronze,1.2)]:
        cord([(r*sin(j*tau/32),-106,544+r*.697*cos(j*tau/32)) for j in range(32)],h,col,5,True)
    for i in range(12):
        t=tau*i/12
        leaf((0,-110,544),(20*sin(t),-108,544+13*cos(t)),3.05,
             brass if i%2 else brightbrass,(0,-2.16,0))
    ball3((0,-113,544),4.63,brightbrass,11,7)
    def clasp(p,n,t):
        p,v=Vector(p),Vector(n).normalized()
        u=v.cross(Vector((0,0,1))).normalized()
        w=u.cross(v)
        def stud(x,z,d=0):return p+u*x+w*(z+x*t)+v*d
        grid([[stud(x,w*cos(j*tau/12),w*sin(j*tau/12)*.71) for j in range(12)]
            for x,w in [(-19,.4),(-17,5),(-12,7.85),(0,8.43),(12,7.85),(17,5),(19,.4)]],bronze)
        cord([stud(16.2*sin(j*tau/22),6*cos(j*tau/22),3.29) for j in range(22)],1.55,brightbrass,5,True)
        for x in (-10,-4,4,10):ball3(stud(x,0,5.24),2.13,brass,7,5)
    section('Four curved brass clasps')
    for z,t in [(573,-.17),(611,-.09),(661,.14),(710,.22)]:
        a=params(flap,z)[0]
        clasp(cross(z,6,5.1),(sin(a),-cos(a),0),t)
    cut=[(164,179,146,0,13),(218,175,144,0,12),(306,167,136,0,10),
         (361,157,129,0,8),(425,151,121,0,5),(471,142,113,0,3),
         (495,129,107,0,0),(528,108,97,0,-1),(548,94,83,0,-2)]
    def panel(a,z,d=0):
        k=max(0,(556-z)/340)
        return Vector(surface(cut,a,z,d+k*(3.92*sin(8*a+.005*z)+2.26*cos(11*a+.02*z))))
    # The front crossing drifts across the belly and opens asymmetrically.
    # The narrower rear vent admits just the small tail below the spine.
    def delta(z):return 18*sin(min(1,max(0,(540-z)/91))*pi/2)-5-8*max(0,(440-z)/217)
    def edge(z,back,s):
        w=params(cut,z)[0]
        if back:
            gap=max(4.29,min(44,.205*(488-z)+9.1*exp(-((z-422)/42)**2)))
        else:
            amount=max(0,445-z)
            gap=max(4.66,amount*(.451 if s<0 else .312))+s*delta(z)
        return asin(min(.91,gap/w))
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' flaring coat skirt')
        def cutpoint(u,v,d=0):
            hem=(191+82*(1-u)**5 if s<0 else 190+13*(1-u)**3)+15*sin(pi*u)+4*sin(4*pi*u)
            z=547-v*(547-hem)
            a=(1-u)*edge(z,False,s)+u*(pi-edge(z,True,s))
            return panel(s*a,z,d)
        grid([[cutpoint(i/27,j/28) for i in range(28)] for j in range(29)],linen,False)
        grid([[cutpoint(i/20,j/22,-4) for i in range(21)] for j in range(23)],inside,False)
        for u in (0,1):
            grid([[cutpoint(u,j/40,d) for d in (-4,0)] for j in range(41)],inside,False)
            cord([cutpoint(u,j/42,.25) for j in range(43)],4.19,indigo)
            cord([cutpoint(abs(u-.012),j/42,.95) for j in range(43)],2.52,lapis)
            cord([cutpoint(abs(u-.025),j/42,1.12) for j in range(43)],1.21,welt)
        cord([cutpoint(i/40,1,.16) for i in range(41)],4.31,indigo)
        cord([cutpoint(i/40,.986,.92) for i in range(41)],2.71,blue)
        for a in (.73,1.34,pi-.62):
            line=[panel(s*a,z,1.26) for z in range(226 if s>0 or a>1 else 264,540,5)
                  if a>edge(z,False,s)]
            cord(line,1.18,welt,5)
        sweep([panel(s*a,z,1.72) for a,z in [(.75,515),(.84,497),(1.06,469),(1.31,443)]],
            [.93,1.85,1.93,.77],welt)
        section(side+' raised cornflowers')
        def sprig(x,z,h=0):
            return panel(s*(pi-edge(z,True,s)-(x+21)/params(cut,z)[0]),z,3.8+h)
        normal=(s*.43,.89,.12)
        sweep([sprig(x,z) for x,z in [(17,212),(33,228),(19,248),(4,269),(2,303),
            (8,347),(-1,384),(6,409),(0,433),(3,458),(1,472)]],
            [1.32,1.68,1.82,1.84,1.76,1.7,1.28,1.46,1.17,.89,.61],indigo,6)
        for x,z,dx,dz in [(16,247,29,25),(5,274,16,58),(8,345,16,27),
                            (0,389,14,30),(4,421,22,12),(3,449,7,20)]:
            p=sprig(x+dx,z+dz,1.37)
            cord([sprig(x+dx,z+dz,-5.7),p],[2.44,2.1],indigo,6)
            cord([sprig(x,z,-5.6),sprig(x,z,0)],[1.16,1.13],lapis,5)
            sweep([sprig(x,z),sprig(x+dx*.75,z+dz*.48),p],[1.68,1.44,.75],lapis)
            r=18.41 if z==274 else (14.2 if z<300 else 10.1)
            rosette(p,r,11 if z<=274 else 7,[lapis,blue,indigo,blue],brass,normal)
        for x,z,dx,dz in [(21,225,-12,-6),(23,223,-4,-12),(22,248,20,6),(9,261,16,22),(2,293,18,14),
             (3,284,10,19),(5,298,-8,19),(7,322,9,16),(7,337,-12,16),(5,363,16,19),
             (3,378,-7,15),(3,394,7,15),(6,406,17,-4),(2,434,15,12),(1,444,-6,9)]:
            leaf(sprig(x,z),sprig(x+dx,z+dz),3.63,indigo,normal,normal)
        for x,z,r in [(36,224,8),(17,236,5.84),(25,364,4.76)]:
            cord([sprig(x+r*sin(t)*((8-t)/8),z+r*cos(t)*((8-t)/8),.9) for t in [j*.4 for j in range(20)]],1.27,lapis,5)
    section('Two skirt clasps')
    for z in (445,493):
        a=delta(z)/params(cut,z)[0]
        clasp(panel(a,z,6.12),(sin(a),-cos(a),0),-.18)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' work sleeve')
        sleeve=[(453,29,31,196,-24),(470,30,31,194,-23),(492,33,34,190,-21),
          (527,38,38,178,-16),(546,43,41,169,-12),(559,41,39,161,-8),
          (574,44,43,157,-3),(589,41,39,154,2),(601,39,39,151,5),
          (618,37,43,147,7),(640,38,46,141,7),(662,40,49,133,4),
          (679,39,51,127,2),(694,35,48,121,1),(710,27,37,116,1),
          (721,16,26,111,1),(726,7,10,106,1)]
        def cloth(a,z,d=0):
            w,h,x,y=params(sleeve,z)
            elbow=exp(-((z-580)/42)**2)
            r=d+1.26*sin(7*a+.013*z)+.61*cos(9*a-.044*z)+elbow*2.41*cos(3*a+.26*z)
            return Vector((s*(x+(w+r)*sin(a)),y-(h+r)*cos(a),z+elbow*6.32*sin(2*a+.13*z+s)))
        heights=[z for z,*_ in sleeve]
        grid([[cloth(j*tau/28,z) for j in range(28)] for z in heights],linen)
        for a in (1.45,-1.47):
            cord([cloth(a,z,.82) for z in heights],1.36,welt)
        for z in [551,579,596]:
            pts=[cloth(t*.26,z+7*sin(2*t*.26+s),2.27) for t in range(-5,6)]
            cord(pts,[.12,.84,1.58,2,2.4,2.34,2.1,1.89,1.61,.87,.16],facing)
        section(side+' pleated ventilation gusset')
        # Both bindings land under the sleeve. The teardrop fans out along
        # the armhole, with actual accordion depth between the two edges.
        opening=[(577,5,127,-24),(582,11,124,-28),(596,17,121,-32),
                 (613,19,119,-38),(633,17,117,-43),(660,11,114,-48),
                 (677,6,111,-50),(690,1.3,109,-50)]
        def fold(u,z,d=0):
            w,x,y=params(opening,z)
            k=sin(pi*(z-577)/113)**.65
            arch=k*(1-u*u)
            return Vector((s*(x+u*w),y+arch*(12+6.6*cos(u*3*pi+.021*z))-d,
                           z+arch*4.77*cos(u*pi)))
        grid([[fold(i/10-1,z) for i in range(21)] for z,*_ in opening],gusset,False)
        for u in (-1,1):
            line=[fold(u,z,1.52) for z,*_ in opening]
            sweep(line,3.72,indigo)
            sweep([fold(u,z,4.52) for z,*_ in opening],1.03,blue)
            grid([[fold(u,z),cloth(-.73 if u<0 else -.34,z,-3)] for z,*_ in opening],inside,False)
        for u in (-.68,0,.68):
            sweep([fold(u,z,1.31) for z,*_ in opening],[.14,.99,1.32,1.84,1.61,1.11,.76,.13],welt)
        # The back gusset is cut to the same pattern and stitched to the
        # underarm. Each hard fixing is set through both sides of the vent.
        def rearpanel(u,z,d=0):
            p=fold(u,z,d)
            p.y=-p.y+11
            return p
        grid([[rearpanel(i/8-1,z) for i in range(17)] for z,*_ in opening],gusset,False)
        for u in (-1,1):
            sweep([rearpanel(u,z,1.3) for z,*_ in opening],3.24,indigo,5,2)
            grid([[rearpanel(u,z),cloth(-2.39 if u<0 else -2.86,z,-3)] for z,*_ in opening],inside,False)
        # A folded lower return joins the front and back inset. The cloth
        # has extra length in the central accordion for a future reach pose.
        grid([[fold(i/8-1,577).lerp(rearpanel(i/8-1,577),j/7)+
               Vector((s*4*sin(pi*j/7),0,-2.36*sin(tau*j/7)))
               for i in range(17)] for j in range(8)],gusset,False)
        section(side+' gusset stud')
        pos=rearpanel(0,581,6)
        ball3(pos,(12.54,5.64,12.54),bronze,11,7)
        ball3(pos+Vector((0,4,0)),(10,4,10),brass,11,7)
        rosette(pos+Vector((0,8,0)),8.34,6,[bronze,walnut],brightbrass,(0,1,0))

        pos=fold(0,581,7)
        ball3(pos,(12.54,5.64,12.54),bronze,14,9)
        ball3(pos+Vector((0,-4,0)),(10,4,10),brass,14,9)
        rosette(pos+Vector((0,-8,0)),8.34,7,[bronze,walnut],brightbrass)
        section(side+' embroidered cuff')
        def cuff(a,z,d=0):
            t=(z-453)/61
            r=34.3+5.8*t+d
            return Vector((s*(197-12*t+r*sin(a)),-24+9*t-r*cos(a),z+8.76*sin(a)-6*cos(a)))
        grid([[cuff(tau*j/34,z) for j in range(34)] for z in (453,463,485,507,514)],facing)
        for z,c,r in [(453,welt,2.5),(458,linen,1.17),(468,indigo,2.68),(512,welt,1.87)]:
            cord([cuff(tau*j/36,z,.92) for j in range(36)],r,c,5,True)
        for j in range(4):
            a=tau*j/4
            sweep([cuff(a+.15*i,477+8*sin(i*.36),1.68) for i in range(11)],1.46,indigo,5,2)
            for i in range(6):
                b=a+.26*i
                v=Vector((s*sin(b),-cos(b),.08))
                leaf(cuff(b,477+8*sin(i*.64),2.1),cuff(b+.21,499+6*(i%2),2.3),3.48,
                    lapis if i%2 else blue,v*1.72,v)
        pos=cuff(1.04,487,4.24)
        ball3(pos,10.87,bronze,14,9)
        ball3(pos+Vector((s*4,-2,0)),8.21,brass,14,9)
        rosette(pos+Vector((s*10,-6,0)),7.6,6,[bronze,walnut],brightbrass,(s*.81,-.55,0))
        section(side+' paw')
        shape([(403,19,17,s*197,-28),(417,28,25,s*198,-30),(433,30,27,s*202,-31),
               (451,24,24,s*200,-31),(465,23,22,s*199,-26)],brown,20,wr=.03)
        for j in range(4):
            x=s*(181+j*12); y=-41-5*sin(j*.95); z=[379,366,372,384][j]
            pts=[(x,-40,423),(x+s*3,y,411),(x+s*2,y+2,z+9),(x-s*2,y+4,z+3)]
            pipe(pts,[10,9,7.5,6.6],fur,9,3)
            pipe([pts[-1],(x-s*6,y+3,z-3),(x-s*14,y+3,z-8)],[5.3,4,.45],claw,8,3)
            for i in range(3):
                lock((x+s*(i-1)*3,-47,428+i*4),(s*.15,-.32,-1),3.4,23,rng.choice([amber,fur,brown]),normal=(0,-1,.1))
        pipe([(s*185,-31,436),(s*177,-45,422),(s*174,-48,411),(s*175,-48,406)],[13,11,8,6],fur,9,3)
        pipe([(s*175,-48,407),(s*174,-48,400),(s*176,-48,395)],[5,4,.4],claw,8,2)
        for j in range(19):
            a=j*tau/19
            lock((s*201+21*sin(a),-30-21*cos(a),455),(.4*sin(a),-.4*cos(a),-1),5.5,rng.uniform(26,38),rng.choice([brown,fur,'825035']),normal=(sin(a),-cos(a),.02))
    # Each half of the crown is an annulus bounded by an ear opening
    # inside and the hat rim or the centre seam outside. No cap seals an ear.
    cane,honey,reed,sun='d9944d','eaae65','bb7331','ffd78a'
    section('Perforated straw crown')
    radius=91
    def crown(u,t,s,d=0):
        dx=cos(t)*23.84
        dy=sin(t)*22.62-1
        a=dx*dx+dy*dy
        b=60*dx
        lim=(-b+sqrt(b*b+a*(radius**2-60**2)))/a
        if dx<0:lim=min(lim,-60/dx)
        k=1+u*(lim-1)
        x=60+k*dx
        y=k*dy
        slope=max(0,1-(x*x+y*y)/(radius*radius))
        z=840+61*slope**.64-.318*y+d
        return Vector((s*x,y+3,z))
    for s in (-1,1):
        grid([[crown(i/15,tau*j/48,s) for j in range(48)] for i in range(16)],
             lambda i,j: [honey,cane,honey,sun,cane][(i+j//8)%5],True,False)
        cord([crown(0,tau*j/48,s) for j in range(48)],1.75,reed,5,True)
        cord([crown(.052,tau*j/48,s,1.1) for j in range(48)],1.07,sun,5,True)
        for i in range(4):
            cord([crown(.1+i*.224,tau*j/48,s,.45) for j in range(48)],.94,cane if i%2 else honey,4,True)
        for j in range(11):
            cord([crown(i/12,tau*j/11+.019*sin(i),s,.79) for i in range(13)],.59,sun,4)
    # Four sweat pads bridge the crown to the skull without crossing the ear sockets.
    for sign in (-1,1):
        for d in (-1,1):
            sweep([(d*12,sign*26,854),(d*12,sign*29,869),(d*12,sign*33,883-9*sign),
                   (d*12,sign*36,893-11*sign)],[9,9,7,5],inside,7)
    section('Wide woven brim')
    # The front sweeps up over the eyes. Crossings and a rolled binding
    # leave a visible rim around the linked rings of cane.
    def brim(t,a,d=0):
        k=91+59*t
        z=840-.318*k*cos(a)-14*t**1.6+17*t**2*max(0,-cos(a))+t*(1.1*cos(7*a)+1.4*cos(4*a))+d
        return Vector((k*sin(a),3+k*cos(a),z))
    grid([[brim(i/12,j*tau/72,.11) for j in range(60)] for i in range(13)],
         lambda i,j:[reed,honey,cane,sun,cane][(i+j%2)%5],True,False)
    for i in range(13):
        t=i/12
        cord([brim(t,tau*j/60,.72*sin(tau*j*15/60+pi*i)) for j in range(60)],
             2.36 if i<12 else 2.45,[cane,honey,sun,cane,reed,honey][i%6],4,True)
    for j in range(34):
        a=tau*j/34
        cord([brim(i/12,a+.003*sin(i),1.42*cos(pi*(i+j))) for i in range(13)],
             .91,sun if j%2 else honey,4)
    cord([brim(1,tau*j/112,.98*cos(j*pi)) for j in range(112)],1.52,cane,4,True)

    section('Indigo hatband with gilt sprigs')
    def sash(a,k,d=0):
        z=843-.318*91*cos(a)+k*23+1.2*sin(a*3+4*k)
        r=92-4.1*k+2.42*sin(k*pi)+d
        return Vector((r*sin(a),3+r*cos(a),z))
    grid([[sash(tau*j/60,i/6) for j in range(60)] for i in range(7)],indigo,True,False)
    for k,c,r in [(.02,lapis,1.75),(.12,brightbrass,.84),(.89,brightbrass,.84),(1,lapis,1.68)]:
        cord([sash(tau*j/60,k,.77) for j in range(60)],r,c,5,True)
    for i in range(10):
        a=tau*i/10
        cord([sash(a+.069*k,.51+.09*sin(.64*k),1.54) for k in range(10)],1.01,brass,4)
        for j in range(5):
            t=a+.12*j
            v=Vector((sin(t),cos(t),.1))
            leaf(sash(t,.5,1.99),sash(t+.109,.78 if j%2 else .21,2.25),2.08,
                 brightbrass,v*1.43,v,.41)
        ball3(sash(a,.51,2),2.74,brightbrass,7,5)
