"""342 · The Lyrhaven Courier. A high-collared dock coat with an offset cape."""
from form import *

U = 1.80/913
def xyz(p):
    return (p[0]*U,p[1]*U,(926-p[2])*U)
def b(p,r,c,n=12,m=7,rot=None):
    if isinstance(r,(int,float)): r=(r,)*3
    ball(xyz(p),tuple(U*t for t in r),c,n,m,rot)
def l(pts,r,c,n=6,cl=False,k=1):
    rr=r*U if isinstance(r,(int,float)) else [t*U for t in r]
    if k==1: tube([xyz(p) for p in pts], rr, c, n, closed=cl)
    else: curve([xyz(p) for p in pts], rr, c, n, steps=k, closed=cl)
def skinmesh(pts,faces,c):
    mesh([xyz(p) for p in pts],faces,c)

def grid(f,N,M,c,loop=False,seal=False):
    """Sample a sewn cloth panel, or its entire circumference."""
    w=N if loop else N+1
    pts=[f(i/N,j/M) for j in range(M+1) for i in range(w)]
    faces=[]
    colours=[]
    for j in range(M):
        for i in range(N):
            a=j*w+i
            h=j*w+(i+1)%w
            faces.append((a,h,h+w,a+w))
            if callable(c): colours.append(c((i+.5)/N,(j+.5)/M))
    if seal:
        faces.extend([tuple(range(w-1,-1,-1)), tuple(range(w*M,w*M+w))])
        if callable(c): colours.extend([c(0,0),c(0,1)])
    skinmesh(pts,faces,colours or c)
def profile(rows):
    a=[tuple(r)+(0,)*(6-len(r)) for r in rows]
    def get(t):
        if t<=a[0][0]: return a[0][1:]
        if t>=a[-1][0]: return a[-1][1:]
        i=1
        while t>a[i][0]: i+=1
        p,q,r,s=a[max(0,i-2)],a[i-1],a[i],a[min(len(a)-1,i+1)]
        h=r[0]-q[0]
        u=(t-q[0])/h
        w=u*u*(3-2*u)
        j=h*u*(1-u)**2/(r[0]-p[0])
        k=h*u*u*(1-u)/(s[0]-q[0])
        return tuple(q[z]*(1-w)+r[z]*w+(r[z]-p[z])*j-(s[z]-q[z])*k for z in range(1,6))
    return get
def shape(rows,col,n=32,sub=2,folds=0,mod=None):
    sample=profile(rows)
    def point(a,t,d=0):
        rx,ry,x,y,m=sample(t)
        if folds:
            d+=m*(cos(a*folds+.006*t)+.43*sin(a*(folds-2)-.009*t)+.23*sin(a*2*folds-.02*t))
        p=(x+(rx+d)*sin(a),y-(ry+d)*cos(a),t)
        return mod(*p,a,d) if mod else p
    def at(u,v):
        j=min(len(rows)-2,int(v*(len(rows)-1)))
        t=rows[j][0]+(rows[j+1][0]-rows[j][0])*(v*(len(rows)-1)-j)
        return point(tau*u,t)
    grid(at,n,(len(rows)-1)*sub,col,True,True)
    return point
def loop(f,t,r,c,d=0,n=40):
    l([f(tau*i/n,t,d) for i in range(n)],r,c,6,True)
def hands(sign,x,y,t,skin,moon=None):
    """The back of the hand faces diagonally out, with a relaxed thumb."""
    s=sign
    def hand(u,v,w=0):
        return (s*(x+.72*u-.69*w+3*sin(v*.05)),y+.69*u+.72*w-.11*v,t+v)
    b(hand(0,22), (17,10.5,26),skin,14,9,(-.08,0,s*.77))
    l([hand(0,-12),hand(0,1),hand(0,16),hand(0,26)],[13,13.7,14,13],skin,12)
    for i,dl in enumerate((41,47,44,36)):
        u=-12+i*8.15
        h=34+i*.6
        w=(4.8,4.7,4.4,4.0)[i]
        p=[hand(u*.9,h-7),hand(u,h+5),hand(u*1.1,h+dl*.5,1.2),hand(u*1.13-1.6,h+dl*.81,5),hand(u*1.12-2,h+dl,10.5)]
        l(p,[w*1.12,w,w*.94,w*.87,.75*w],skin,8,False,2)
        b(p[-1],w*.75,skin,8,5)
    p=[hand(-8,9,1),hand(-16,21,3),hand(-21,32,8),hand(-22,45,11)]
    l(p,[8.3,7,5.5,4.55],skin,9,False,3)
    b(p[-1],4.5,skin,8,6)
    if moon:
        l([hand(10*sin(i*.27),18+9*cos(i*.27),-11.45+2*abs(sin(i*.27))) for i in range(-7,8)],
          [3.05*cos(i*pi/15) for i in range(-7,8)],moon,7)
        b(hand(0,13,-11.2),1.65,moon,8,5)


def build():
    rng=random.Random(342)
    skin=mat('Weathered sienna','bd7c57',0,.52)
    coffee,mushroom,pewter,silver,snow='50423e','725d52','998579','c3b4a1','efdfc3'
    gold=mat('Antique gold','bc884c',.48,.37)
    ivory=mat('Bone clasps','edd8b6',.18,.37)
    thread=mat('Oyster thread','f1d8ae',.09,.46)
    navy=mat('Midnight brocade','282740',0,.74)
    satin=mat('Indigo silk','3b3658',0,.51)
    shadow,blue,trim='1b1a30','4b4561','917464'
    flax,hemp,sand,ochre,bark='f4c572','e0a457','cb8436','a35b1b','6b391c'
    copper='cd7645'
    def stitch(ps,c,r=.78,step=9):
        for a,bp in zip(ps,ps[1:]):
            a,bp=Vector(a),Vector(bp)
            n=max(1,round((bp-a).length/step))
            for i in range(n):
                link(xyz(a.lerp(bp,(i+.16)/n)),xyz(a.lerp(bp,(i+.69)/n)),r*U,r*U,c,4)
    def portrait():
        def off(p): return (p[0]*.885,p[1]*.99,p[2]*.936-5)
        def b0(p,r,*args): b(off(p),r,*args)
        def l0(ps,r,*args): l([off(q) for q in ps],r,*args)
        def grid0(fn,*args): grid(lambda u,v:off(fn(u,v)),*args)
        # Keep the sculpting coordinates local to the related Wingfolk facial study.
        section('Neck and face')
        shape([(98,27,25,0,4),(125,25,26,0,2),(138,24,24,0,1),(154,25,23,0,0),(176,30,31,0,0),(187,39,33,0,0)],skin,26,mod=lambda x,y,z,a,d:off((x,y,z)))
        face_rows=[(30,15,28,0,2),(39,29,41,0,2),(52,38,47,0,1),(67,42,49,0,0),
             (78,42,50,0,-1),(86,41.5,50,0,-1),(94,41,50,0,-1),
             (101,40.5,49,0,-2),(108,39,48,0,-3),(115,36.5,47,0,-4),
             (122,33.5,43,0,-7),(130,33,38,0,-12),(136,25.5,31,0,-18),
             (140,19,23,0,-23),(142,5,9,0,-29),(142.7,1,3,0,-28)]
        def sculpture(x,y,z,a,d):
            X=abs(x)
            def hill(u,v,w,h):
                return exp(-((X-u)/w)**2-((z-v)/h)**2)
            relief=(6.6*hill(19,80,14,5)-3.4*hill(17,89,10,6)+
                    7.4*hill(24,100,11,8)-3.1*hill(19,108,9,7)+
                    7*hill(0,95,5.9,14)+11.8*hill(0,103,7.1,6.4)+
                    8.1*hill(7,104,4.4,3.4)+1.45*hill(0,106,2,4)+
                    2*hill(6,114,10,4)+2.36*hill(0,120,14,5)+
                    3.4*hill(0,133,12,6)+.45*hill(1.7,111,1.5,4)-
                    1.14*hill(14,115,3.2,3.1))
            return x,y-relief*max(0,cos(a))**.35,z
        head=shape(face_rows,skin,68,2,mod=lambda *args:off(sculpture(*args)))
        spec=profile(face_rows)
        def face(x,z,d=0):
            w,h,_,y,_=spec(z)
            X,Y,Z=sculpture(x,y-h*sqrt(max(0,1-(x/w)**2)),z,asin(max(-1,min(1,x/w))),d)
            return X,Y-d,Z
        ear=mat('Warm blush','83412c')
        lid=mat('Rose shadow','883d28')
        lip=mat('Vermilion','713428',0,.47)
        lower=mat('Soft coral','b6664e',0,.43)
        cocoa=mat('Coffee','4c231b',0,.53)
        iris=mat('Hazel','775439',0,.42)
        pupil=mat('Darkest brown','1e1212',0,.47)
        white=mat('Pearl','f4dfc4',0,.28)
        pollen=mat('Rust pollen','a34b29',.09,.45)
        for s in (-1,1):
            b0((41*s,-1,97),(9.5,7.8,14),skin,13,9,(.14,0,.4*s))
            b0((44*s,-6,97),(5,3.5,9),ear,10,6,(.09,0,.43*s))
            l0([(s*(41+6*sin(i*.3)),-9,97+9*cos(i*.3)) for i in range(14)],1.8,skin,6)
            b0((42*s,-7,109),2.65,skin,9,6)
            l0([face(x*s,z,d) for x,z,d in [(3.2,106.2,1),(5,105.5,1.65),(7,105.5,1.23),(8.15,106.5,.51)]],
              [.24,.76,.81,.21],cocoa,6,False,2)
        section('Eyes and pollen dots')
        for s in (-1,1):
            def brow(x,z,d): return face(x*s,z,d)
            l0([brow(x,z,1.05) for x,z in [(6.5,81.6),(10,79.7),(16,76.8),(21.5,76.4),(26.5,78.5),(30,81)]],
              [1.74,2.8,3.54,2.96,2.03,.14],coffee,8,False,3)
            def lens(u,v,d=0):
                w=sin(u*pi)**.77
                x=7+20*u
                z=91.6-1.6*u+(v-.57)*5.65*w
                return brow(x,z,.85+(1.42+1.24*sin(pi*v))*w+d)
            grid0(lens,16,6,white)
            def disc(t,r,d):
                # The iris follows the curvature of the sculpted eye.
                u=.47+r*sin(t)*.198
                v=.485+r*cos(t)*.488
                return lens(u,v,d)
            grid0(lambda u,v:disc(u*tau,.01+v,.2),17,3,iris,True)
            l0([disc(i*tau/20,.98,.3) for i in range(20)],.44,cocoa,5,True)
            grid0(lambda u,v:disc(u*tau,.01+v*.63,.49),15,3,pupil,True)
            b0(lens(.47-.078*s,.28,.8),.97,white,8,5)
            b0(lens(.47+.09*s,.65,.7),.46,white,6,4)
            l0([lens(i/14,0,.45) for i in range(15)]+[brow(29.5,86.6,.68),brow(31,84.6,.41)],
                [.28+1.15*sin(i*pi/18) for i in range(15)]+[.83,.08],pupil,7)
            l0([lens(i/14,1,.28) for i in range(15)], [.25+.65*sin(i*pi/15) for i in range(15)],lid,6)
            l0([brow(x,z,.45) for x,z in ((9,85.8),(15,83),(20,82.5),(25,83.5),(29,85))],
               [.09,.77,.71,.55,.09],ear,6,False,3)
            for j in range(3):
                l0([lens(.75+.08*j,0,.7),brow(25.5+2.35*j,82.9+j*.56,.74)],[.94,.04],pupil,6)
            for i in range(38):
                x=rng.uniform(8,36)
                z=rng.uniform(94,103)-.023*(x-24)**2
                if i>=27:x,z=rng.uniform(21,35),rng.uniform(56,79)
                if i>=35:x,z=rng.uniform(10,30),rng.uniform(89,96)
                b0(brow(x,z,.71),rng.uniform(.53,1.7),pollen if i%5 else copper,5,3)
            for path in [[(11,83),(16,81),(24,82)],[(20,96),(26,96),(32,95)],[(6,75),(12,74),(21,73)],[(7,66),(16,65),(23,67)],[(6,71),(15,70),(21,71)],[(10,107),(17,111),(21,120)],[(9,108),(16,113),(18,120)],[(25,91),(31,87),(36,85)],[(25,92),(31,93),(36,92)]]:
                l0([brow(x,z,.61) for x,z in path],[.19,.47,.12],ear,5,False,2)
        section('Smile')
        def lips(u,v,top):
            x=(u-.5)*34
            n=abs(x/17)
            z=118-.77*n**2
            w=(sin(pi*u))**.76
            dz=-(2.3+1.06*exp(-((n-.30)/.17)**2)) if top else 3.78
            return face(x,z+dz*v*w,.61+w*(1.55*sin(v*pi)+1.98*(1-v)))
        for top in (True,False): grid0(lambda u,v:lips(u,v,top),24,5,lip if top else lower)
        l0([lips(i/22,0,True) for i in range(23)],[.21+.53*sin(pi*i/22) for i in range(23)],cocoa,6)
        for s in (-1,1):
            l0([face(x*s,z,.6) for x,z in [(12.5,117),(15.75,114.3),(17.36,114.64)]],[.22,.75,.19],lid,6,False,3)
        section('Forked beard and moustache')
        for s in (-1,1):
            for i in range(7):
                path=[face(s*x,z,1.3+i*.31) for x,z in [(1+i*.7,109),(9,109+i*.8),(17,111+i*.74),(20,118+i*.55),(20-i*.53,123+i*.41)]]
                l0(path,[1.5,2.1,1.8,1.35,.1],(coffee,mushroom,pewter)[i%3],6,False,3)
            for i in range(15):
                q=i/14
                x=.6+15*q
                path=[face(s*x,125-3*q,1),face(s*x,131-3*q,2),face(s*x,136-2*q,2),
                      (s*x*.83,-55+q*7,142-5*q),(s*x*.72+sin(i),-51+q*8,150-11*q+rng.uniform(-2,2))]
                l0(path,[1.2,2.6,3.8,3,.14],rng.choice([pewter,coffee,mushroom,silver,silver]),6,False,2)
            for i in range(13):
                x=17+i*1.28
                l0([face(x*s,129-i*.95,.84),face(x*s,132-i*.88,1.11),face((x-2)*s,137-i*.73,1.33)],[1.33,1.55,.14],rng.choice([coffee,mushroom,pewter]),5)
    portrait()
    section('Silver hair and topknot')
    b((0,21,52),(37,41,38),mushroom,23,14)
    b((0,32,73),(34,35,38),coffee,19,12)
    b((0,2,41),(35,46,22),pewter,20,11)
    def lock(p,r,c):
        l(p,r,c,6,k=2)
        q=[Vector(v)+(Vector(v)-Vector((0,14,71))).normalized()*d*.87 for v,d in zip(p,r)]
        l(q,[max(.09,d*.17) for d in r],silver if c!=silver else snow,4,k=1)
    for s in (-1,1):
        for i in range(11):
            a=i/10
            lock([(s*17*a,-40+a*6,42+a*12),(s*(7+24*a),-43+a*9,34+a*18),
                  (s*(15+24*a),-33+a*6,26+37*a),(s*(18+22*a),-12,22+47*a),
                  (s*(17+22*a),11,21+46*a),(s*(10+20*a),32,26+31*a),
                  (s*(6+10*a),47,33+10*a),(s*4,56,33)],
                 [2.4,4.6,5.4,5.5,5.4,5,4,.34],rng.choice([mushroom,pewter,pewter,silver]))
        for i in range(7):
            a=i/6
            lock([(s*33*a,20+6*a,104-35*a),(s*32*a,42,103-37*a),
                  (s*32*a,63-16*a,90-34*a),(s*23*a,70-7*a,68-29*a),(s*14*a,61,44-9*a),(s*8*a,58,33)],
                 [3,6,6,5.4,4,.23],rng.choice([mushroom,coffee,pewter]))
        for i in range(4):
            q=i*3
            p=[(s*32,7+q,58+q),(s*(40+q),-9+q,67+q),(s*(41+q),-14+3*q,83+q),(s*(39+q),-11+3*q,103+q),(s*(44+q),-19+5*q,117+2*q),(s*(43+q),-14+5*q,128+1.5*q)]
            l(p,[2.12,1.44,.88,.69,.52,.11],mushroom if i%2 else silver,5,k=3)
    b((0,64,33),(21,20,22),coffee,18,11)
    for j in range(18):
        a=tau*j/18
        p=[(21*sin(a+.58)*sin(pi*t),42+45*t,38-11*t+22*cos(a+1.4*t)*sin(pi*t)) for t in (0,.18,.35,.55,.72,.92,1)]
        lock(p,[3,5,6,6,6,4,.26],rng.choice([pewter,mushroom,silver]))
    for y in (41,46):
        l([(19*sin(a*.25),y,39+16*cos(a*.25)) for a in range(25)],2.3,gold,7,True)
    for i in range(-9,10):
        q=i/9
        lock([(31*q,39-9*q*q,101-7*q*q),(33*q,55-11*q*q,95-7*q*q),
              (30*q+4,65-17*q*q,83-5*q*q),(20*q+6,68-7*q*q,67-3*q*q),
              (16*q,60,54),(13*q,54,32)],[2.5,4,4.6,4.8,4,.34],
             rng.choice([coffee,mushroom,pewter]))
    section('Amber feelers')
    for s in (-1,1):
        for x,y,z in [(75,69,26),(91,84,54),(74,90,81)]:
            p=[(s*25,-36,43),(s*37,-22,35),(s*52,11,25+.25*(z-26)),(s*(x-10),y-23,19+.7*(z-26)),(s*x,y,z+1.7*s)]
            l(p,[1.22,1.01,.78,.62,.56],ochre,6,k=4)
            b(p[-1],(1.63,1.57,2.35),gold,9,6)
    section('Gathered trouser seat')
    soot,plum,mauve,ash='342935','4b3944','55414a','73585a'
    shape([(357,60,45),(403,73,56,0,4),(454,80,62,0,3),(503,74,58,0,4),(532,42,40),(544,8,11)],soot,28,2)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' striped voluminous trousers')
        rows=[(368,21,32,32,4,1),(396,32,43,38,4,1.8),(447,43,56,43,3,2.8),
              (522,49,61,49,3,4.6),(580,50,62,51,3,5.6),(626,51,66,54,4,5.7),
              (676,47,66,52,4,5.1),(717,50,69,51,4,5.2),(745,47,62,50,4,5.7),
              (775,41,52,48,5,5.6),(790,34,39,45,5,4),(810,20,26,45,5,2),(816,17,20,45,5,1.7)]
        sample=profile(rows)
        def leg(a,t,d=0):
            w,h,x,y,e=sample(t)
            q=exp(-((t-709)/87)**2)
            skew=.15*sin(t*.027+sin(a))+.15*q*cos(t*.06+a)
            r=d+e*(.84*sin(a*10)+.47*sin(a*6+t*.026)+.22*cos(a*14+.013*t))+q*4*cos(a*3+t*.059)
            return Vector((s*(x+(w+r)*sin(a+skew)),y-(h+r)*cos(a+skew),t+q*7*sin(2*a+.053*t)))
        def dye(u,v):
            i=int(u*60)
            return (plum,mauve,mauve,plum,soot,plum)[i%6]
        grid(lambda u,v:leg(u*tau,368+448*v),60,32,dye,True,True)
        for i in range(10):
            l([leg((i+.33)*tau/10,t,.7) for t in range(383,815,13)],.81,ash,4)
        section(side+' wrapped dock shoe')
        green,moss,sea,leather,sole='545c46','777853','414737','795337','493425'
        wrap=shape([(800,21,24,44,4,1.4),(806,23,28,44,5,1.1),(813,20,23,44,4,.4),
                    (832,22,25,44,5,1.2),(844,19,23,44,5,1.5),(853,22,25,44,3,1.6),
                    (865,19,22,44,2,1.6),(875,22,26,44,2,1.1),(892,23,29,44,1,.65),
                    (909,22,29,44,-2,.61)],green,26,2,7,lambda x,y,t,a,d:(s*x,y,t+5*sin(2*a+.13*t)*exp(-((t-850)/34)**2)))
        for t in (804,811,866):
            loop(wrap,t,1.88,moss,1.6,26)
        for j in range(4):
            def turn(u,v):
                a=tau*u
                return wrap(a,812+13*j+17*v+9*cos(a+j*1.71),1.3+2.7*sin(pi*v))
            grid(turn,28,4,green,True)
            l([turn(i/28,.84) for i in range(28)],1.27,moss,5,True)
        def foot(x,y,z):
            return (s*(44+x-.136*y),y+.136*x,z)
        rows=[(-105,3,903,912,919),(-101,14,899,914,921),(-92,23,895,917,923),
              (-71,26,892,918,924),(-52,25,883,915,921),(-34,22,873,909,915),
              (-17,20,867,908,914),(-4,22,870,909,915),(17,22,886,910,916),(27,14,893,911,917),(30,4,899,911,917)]
        def upper(u,v):
            i=min(int(v*10),9)
            y,w,t,m,h=[a+(bp-a)*(v*10-i) for a,bp in zip(rows[i],rows[i+1])]
            a=tau*u
            return foot(w*sin(a),y,m-(m-t)*max(0,cos(a))**.81+min(0,cos(a))*2)
        grid(upper,26,20,green,True,True)
        def tread(u,v):
            i=min(int(v*10),9)
            y,w,t,m,h=[a+(bp-a)*(v*10-i) for a,bp in zip(rows[i],rows[i+1])]
            return foot((w+1)*copysign(abs(sin(tau*u))**.39,sin(tau*u)),y,(m+h)/2-(h-m)*.55*copysign(abs(cos(tau*u))**.4,cos(tau*u)))
        grid(tread,16,20,sole,True,True)
        for i in (-1,1):
            l([foot(i*w,y,m) for y,w,t,m,h in rows],2.08,leather,5,k=2)
            l([foot(i*x,y,z) for x,y,z in [(22,-3,911),(22,-13,902),(20,-23,887),(14,-31,881),(5,-37,877),(0,-38,877)]],1.28,moss,5,k=2)
        for k in (.21,.28,.52):
            l([upper(i/48,k) for i in range(-12,13)],1.04,moss,6)
        box(xyz(foot(0,5,920)),(40*U,38*U,12*U),leather,U*2,(0,0,s*.14))
    section('Vented midnight coat')
    guide=profile([(149,31,34,0,3),(158,56,44,0,1),(176,95,52),(189,101,56),
          (207,92,59),(237,85,62,0,-3),(264,77,59,0,-2),(293,70,53),
          (317,64,49),(342,61,48),(380,68,55,0,2),(405,79,66,0,3),
          (436,89,72,0,4),(470,98,78,0,4)])
    def coat(a,t,d=0):
        w,h,x,y,_=guide(t)
        f=max(0,(t-380)/90)
        r=d+1.22*sin(8*a+.052*t)+f*(3.48*cos(12*a)+2.1*sin(6*a-.051*t))
        return Vector((x+(w+r)*sin(a),y-(h+r)*cos(a),t-f*(19*sin(a)**2+11*max(0,-cos(a))**2.5)))
    grid(lambda u,v:coat(u*tau,149+242*v),48,23,navy,True,True)
    for j in range(10):
        def tab(u,v,d=0):
            edge=.011+.043*v*v
            return coat(tau*(u+j)/10+edge*(1-2*u),383+87*v,d)
        grid(tab,8,9,navy if j%2 else satin)
        grid(lambda u,v:tab(u,1,-5*v),8,1,shadow)
        for k in (0,1):
            l([tab(k,i/12) for i in range(13)],1.66,shadow,5)
            l([tab(.093+.814*k,i/12,.79) for i in range(13)],.85,trim,5)
        l([tab(i/12,1) for i in range(13)],2,trim,6)
        stitch([tab(i/12,.942,1.35) for i in range(13)],thread,.68)
    for a in (0,pi,-.775,.775,pi+.78,pi-.78):
        l([coat(a,t,.91) for t in range(155,375,7)],1.69,shadow,5)
        l([coat(a+.025,t,1.13) for t in range(155,375,7)],.86,trim,5)
    section('Split high collar')
    def high(u,v,d=0):
        gap=.33*(1-v)+.031
        a=gap+u*(tau-2*gap)
        w=34-2.8*sin(pi*v)+2*v+d
        return Vector((w*sin(a),-(w+4+12*v*v)*cos(a),134+22*v+max(0,cos(a))*(14+5*v)))
    grid(high,36,9,navy)
    grid(lambda u,v:high(u,v,-4),36,8,shadow)
    for k in (0,1):
        l([high(k,i/10) for i in range(11)],2.3,ivory,6)
        l([high(i/40,k) for i in range(41)],2.02,ivory if not k else shadow,6)
    section('Five carved bars')
    for i in range(5):
        t=189+32.5*i
        w=guide(t)[0]
        def clasp(x,h,d=4):
            return coat(asin(x/w),t+h,d)
        for s in (-1,1):
            l([clasp(s*x,z) for x,z in [(1,1.8),(15,2),(19,4),(24,0),(19,-4),(15,-2),(1,-1.8)]],1.77,ivory,6)
            b(clasp(s*19,0,4.4),1.89,gold,8,5)
        l([clasp(5*sin(j*.39),5*cos(j*.39),6) for j in range(16)],1.71,ivory,6,True)
        b(clasp(0,0,5),3.12,gold,10,6)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' side cinches')
        for i in range(3):
            t=257+i*27
            def cinch(a,v=0,d=0):
                return coat(s*a,t+8*(a-.812)+v,d+3)
            grid(lambda u,v:cinch(.75+.76*u,10*v-5),8,2,leather)
            for k in (-4,4):
                l([cinch(.75+.079*j,k,1) for j in range(10)],.95,trim,5)
            b(cinch(.77,0,1.3),3.7,gold,9,6)
            l([cinch(.91+.067*sin(i*.39),6*cos(i*.39),3) for i in range(16)],1.46,gold,6,True)
        section(side+' brocade sleeve')
        sleeve=profile([(175,9,11,88,0),(184,20,20,91,0),
            (212,23,26,94,0),(232,25,29,97,1),(245,22,26,98,1),
            (263,24,26,100,2),(301,21,24,104,4),(313,19,23,105,4),
            (322,25,28,106,5),(331,21,23,107,5),(346,24,26,111,3),
            (358,23,25,115,2),(375,21,23,121,-4),(401,18,21,128,-12),
            (426,15,19,134,-21),(450,16,19,138,-26)])
        def arm(a,t,d=0):
            w,h,x,y,_=sleeve(t)
            q=exp(-((t-331)/36)**2)
            r=d+1.93*sin(5*a+.039*t)+.96*sin(8*a+.063*t)+q*(2.3*cos(3*a+.153*t)+2.64*cos(.276*t-2*a))
            return Vector((s*(x+(w+r)*sin(a)),y-(h+r)*cos(a),t+q*7*sin(2*a+.121*t)))
        grid(lambda u,v:arm(tau*u,175+274*v),28,39,navy,True,True)
        for a in (.94,pi-.2):
            l([arm(a,t,.7) for t in range(183,428,11)],1.26,blue,5)
            l([arm(a+.072,t,.85) for t in range(183,428,11)],.71,trim,4)
        section(side+' hand')
        hands(s,137,-26,462,skin)
        for k in (-1,0,1):
            l([(s*(140+5*k),-34+4*k,469),(s*(144+5*k),-36+5*k,483),
               (s*(144+6*k),-38+5*k,498)],[.42,1.25,.25],'d8926c',5)
        section(side+' peaked cuff')
        def cuff(u,v,d=0):
            a=u*tau
            q=19+1.17*cos(tau*v)+d+1.71*v*v
            return Vector((s*(132+7*v+q*sin(a)),-17-9*v-(q+3)*cos(a),410+31*v+v*(15*sin(a)+7*cos(a))))
        grid(cuff,32,8,navy,True)
        grid(lambda u,v:cuff(u,v,-4),28,5,shadow,True)
        for v,c in ((0,trim),(.92,trim),(1,ivory)):
            l([cuff(i/32,v,.89) for i in range(32)],1.12 if v!=1 else 2.21,c,6,True)
        l([cuff(-.089+.031*sin(j*tau/15),.76+.18*cos(j*tau/15),2) for j in range(15)],1.44,gold,6,True)
    section('Right bound shoulder')
    def edge(u,v):
        a=u*tau
        return Vector((-79-15*v-(8+9*v)*cos(a),-(40-8*v)*sin(a),211-(44-13*v)*cos(a)-6*sin(a)**2))
    grid(edge,36,4,navy,True)
    for k in (0,1):
        l([edge(i/36,k) for i in range(36)],2.3,trim if k else ivory,6,True)
    section('Left leaf cape')
    # A bias-cut panel wraps the shoulder without spanning the spine.
    # Narrow the back facing to keep its edge outside the root sockets.
    def cape(a,v,d=0):
        c=cos(a)
        j=sin(a)
        x=36+54*j+(1+45*j)*sin(pi*.5*v)**.71
        y=-(36+30*v+9*sin(pi*v)+d)*c+v*5*sin(a*4)
        x+=v*4.11*sin(a*7)+d*j
        z=151+14*j+v*(48+39*j)+3*v*sin(a*7)
        if c<0:
            x+=10*c*c
            y-=10*c*c*v**1.5
        return Vector((x,y,z))
    def facing(u,v):
        a=u*pi
        p=cape(a,0)
        q=Vector((.79*p.x,.85*p.y,p.z+14))
        return p.lerp(q,v)
    grid(facing,40,4,navy)
    l([facing(i/40,.18) for i in range(41)],1.13,trim,5)
    for k,col in [(0,satin),(-4,shadow)]:
        grid(lambda u,v:cape(pi*u,v,k),40,10,col)
    for v in (0,1):
        grid(lambda u,w:cape(pi*u,v,-4*w),48,1,shadow)
        l([cape(pi*i/48,v) for i in range(49)],2.18,thread if v else trim)
    for a in (0,pi):
        grid(lambda u,w:cape(a,u,-4*w),12,1,shadow)
        l([cape(a,j/12) for j in range(13)],1.91,thread)
    l([cape(i*pi/64,.89+.031*cos(i*.97),1.2) for i in range(65)],1.2,thread)
    for i in range(19):
        a=(i+.28)*pi/19
        flip=1 if i<10 else -1
        g=.129 if i%2 else .245
        def leaf(u,v,d=1.5):
            return cape(a+flip*(.08*v+.038*sin(pi*v)**.83*(2*u-1)),.87-g*v,d+.64*sin(pi*u))
        grid(leaf,4,6,thread)
        l([leaf(.5,t/6,2.4) for t in range(7)],.53,trim,4)
        if i%2:
            b(cape(a+.07*flip,.78,1.8),1.79,ivory,7,4)
    section('Crossed ochre sash')
    def belt(a,t,d=0):
        return coat(a,t+6*cos(a+1.45),d+5.25)
    grid(lambda u,v:belt(u*tau,336+61*v),56,12,ochre,True)
    for i in range(5):
        def wrap(u,v,d=0):
            a=tau*u
            h=10*cos(2.1*i)+12*sin(a+i*.41)
            t=344+11.25*i+h*.44+19*(v-.5)+3*cos(3*a+i)
            return belt(a,t,d+5.67*sin(pi*v)+1.62*cos(a*7+i+v*2)+1)
        grid(wrap,44,4,sand if i%2 else ochre,True)
        l([wrap(j/52,.27,1) for j in range(52)],1.37,hemp,6,True)
        l([wrap(j/52,.97) for j in range(52)],1.24,bark,5,True)
    def overlap(u,v,d=0):
        a=-.69+2.01*u
        t=382-47*u+22*v-11
        return belt(a,t,d+6.6+6.6*sin(pi*v)+1.5*cos(5.5*v+15*u))
    grid(overlap,28,9,sand)
    for v in (.04,.28,.96):
        l([overlap(j/28,v,1.04) for j in range(29)],1.38,hemp if v<.4 else ochre,5)
    section('Right sash knot and fringed ends')
    b((-43,-72,378),(18,21,17),sand,18,12,(-.03,.22,-.31))
    for k in (-1,0,1):
        l([(-42+4*k-15*sin(t*.211),-72+20*cos(t*.211),377+12*sin(t*.211)+4*k) for t in range(30)],3.76,ochre if k else hemp,7,True)
    for i in (0,1):
        def drape(u,v,d=0):
            w=11+(20 if i else 24)*sin(2.36*v)
            x=-41-12*v+w*u-4*sin(7*v)-6*i
            y=-81-2*sin(pi*v)-max(0,34*v-21)-16*i-5*u+(3+6*v)*sin(8*u-1.6*v)+4*cos(4*u+2*v)-d+(7+6*i)*exp(-(v/.17)**2)
            t=376+v*(285-130*i)+v*v*(-35*u+22*sin(4*u+.58*i))
            return Vector((x,y,t))
        grid(lambda u,v:drape(2*u-1,v),32,22,sand if i else ochre)
        for k in (-1,1):
            l([drape(k,t/22) for t in range(23)],1.99,hemp,6)
            l([drape(.917*k,t/22,1.23) for t in range(23)],.99,hemp,5)
        for k in (.9,.94,.98):
            l([drape(j/20,k,1.31) for j in range(-20,21)],1.04,hemp,5)
        for j in range(-15,16):
            p=drape(j/15,1)
            l([p,p+Vector((1,-1,6)),p+Vector((rng.uniform(-2,3),0,rng.uniform(8,15)))],[1.21,.88,.43],hemp,5)
    # Two distinct membranes per shoulder share a single welted opening.
    # The short membrane has an extra recurved vein field. A narrowing at
    # its lower tip suggests the nested amber lobes of the source painting.
    glass=mat('Clear amber cuticle','f8d7a4',.03,.34,.19)
    honey=mat('Honey border','f0bb78',.06,.39,.29)
    lightvein=mat('Fine ochre veins','d79f54',.24,.42)
    edgevein=mat('Amber chitin','a96225',.16,.31)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' reinforced wing apertures')
        b((s*26,55,199),(11,6,19),shadow,18,10)
        for w,r,c in ((9,1.39,trim),(11,1.07,ivory)):
            l([((26+w*sin(i*tau/28))*s,57,199+(w+6)*cos(i*tau/28)) for i in range(28)],r,c,6,True)
        for j in (0,1):
            section(side+' reinforced wing apertures')
            ox=25+4*j
            oy=65+14*j
            ot=196+8*j
            l([(s*ox,53,ot),(s*ox,oy-5,ot),(s*ox,oy,ot+3)],[5.87,4.85,3.8],coffee,10)
            l([((ox+4.91*sin(i*tau/24))*s,oy-1,ot+5*cos(i*tau/24)) for i in range(24)],1.51,gold,6,True)
            b((s*ox,oy+.59*j,ot+.9),(4.1,4.81,5.03),gold,12,8)
            section(side+(' lesser wing' if j else ' long wing'))
            def wing(u,v):
                h=max(0,sin(v*pi))**.744
                w=(21.5 if j else 34.3)*h*(.62+1.19*v)+1.48*(1-v)+.29
                x=ox+(23 if j else 36)*v+(4.2 if j else 6.7)*h+w*u
                q=(8+249*v)/425 if j else v
                rise=max(0,sin(pi*q))**.744
                guide=25+36*q+6.7*rise
                origin=65+63*q+16*rise
                y=origin+(.11*(1-u*u))*w-.53*(x-guide)+(14 if j else 0)
                z=ot+v*(249 if j else 425)+h*u*(7 if j else 4)
                return Vector((s*x,y,z))
            grid(lambda u,v:wing(2*u-1,v),10,36,lambda u,v:honey if u<.1 or u>.9 else glass)
            for k in (-1,1):
                l([wing(k,i/38) for i in range(39)],[1.88-i*.035 for i in range(39)],edgevein,6)
            def vein(x,v):
                return wing(x+(.083*sin(v*8.6+x*.99) if abs(x)<.97 else 0),v)
            channels=[-1,-.60,-.18,.27,.68,1]
            for a in channels[1:-1]:
                l([vein(a,i/31) for i in range(32)],[1.27-.031*i for i in range(32)],lightvein,5)
            for i,(lo,hi) in enumerate(zip(channels,channels[1:])):
                count=7 if j else 11
                for m in range(1,count+1):
                    t=(m+.37*(i%2)+rng.uniform(-.12,.12))/(count+1.44)
                    dv=(.022 if i>=2 else -.029)+rng.uniform(-.015,.015)
                    p=vein(lo,t); q=vein(hi,t+dv)
                    mid=wing((lo+hi)*.5,t+dv*.3)
                    l([p,mid,q],.53,lightvein,4)
                    if m%2==0 and m>2:
                        l([mid,vein((lo+hi)*.5+.035,t+.033),vein(hi,t+.054)],.41,lightvein,4)
            if j:
                for k in (0,1):
                    l([wing(-.42+.73*sin(pi*u)+k*.38*sin(pi*u),.054+.66*u) for u in [t/32 for t in range(33)]],
                        .91,edgevein,5)
