"""532 · At the Forge. A notched ram horn and a ring-bound copper plait.

The portrait, coiled horn frame and drafting utilities descend from 512.
The gloved finger paths and boot sole construction are adapted from 432.
"""
from form import *

U = 1.958 / 909
def xyz(p):
    return (p[0]*U,p[1]*U,(927-p[2])*U)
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

def build():
    rng=random.Random(532)
    skin=mat('Volcanic ash','b68f7c',0,.66)
    hair=mat('Copper locks','903714',0,.63)
    pepper='692714'
    ash='c5581c'
    tan=mat('Greased hide','623a28',.03,.56)
    lap=mat('Warmed high points','915939',.03,.63)
    deep='44291f'
    seam='49251c'
    gold=mat('Aged brass','c29155',.67,.33)
    shine=mat('Worn clasp','ebbb7b',.5,.4)
    iron=mat('Worked steel','92827b',.71,.37)
    rust=mat('Russet twill','78321e',0,.87)
    cuff='6d271f'
    coal=mat('Slate work trousers','3a2f2c',0,.86)
    boot=mat('Waxed boot','563c2d',0,.57)
    stitch='e3ac6f'
    def sew(pts,col=stitch,r=.74,step=5):
        points=[Vector(v) for v in pts]
        for j in range(0,len(points)-1,step):
            k=min(j+step-1,len(points)-1)
            if k>j:l([points[j],points[k]],r,col,5)
    def lock(p,r,c,h):
        l(p,r,c,7,k=2)
        pts=[]
        for (x,y,z),R in zip(p,r):
            d=Vector((x,y-5,z-51)).normalized()
            pts.append(Vector((x,y,z))+R*d*.93)
        l(pts,[max(.12,R*.125) for R in r],h,4,k=2)
    def portrait():
        def off(p): return (p[0]*1.085,p[1]*1.08-15,p[2]*.986-12)
        def b0(p,r,*args): b(off(p),r*1.065 if isinstance(r,(float,int)) else [t*1.065 for t in r],*args)
        def l0(ps,r,*args): l([off(q) for q in ps],r*1.065 if isinstance(r,(float,int)) else [t*1.065 for t in r],*args)
        def grid0(fn,*args): grid(lambda u,v:off(fn(u,v)),*args)
        # Age the shared facial study with a broader nose, lowered brow and heavier jaw.
        section('Neck and face')
        shape([(98,39,37,0,4),(125,45,43,0,2),(138,43,42,0,1),(154,42,37,0,0),(176,56,48,0,0),(187,61,55,0,0)],skin,26,mod=lambda x,y,z,a,d:off((x,y,z)))
        face_rows=[(41,13,23,0,2),(45,27,34,0,2),(53,38,44,0,1),(67,42,49,0,0),
             (78,42,50,0,-1),(86,41.5,50,0,-1),(94,41,50,0,-1),
             (101,40.5,49,0,-2),(108,39,48,0,-3),(115,36.5,47,0,-4),
             (122,36.5,43,0,-7),(130,35,38,0,-12),(136,25.5,31,0,-18),
             (140,19,23,0,-23),(142,5,9,0,-29),(142.7,1,3,0,-28)]
        def sculpture(x,y,z,a,d):
            X=abs(x)
            def hill(u,v,w,h):
                return exp(-((X-u)/w)**2-((z-v)/h)**2)
            relief=(8.4*hill(19,82,15,7)-2.9*hill(17,89,10,6)+
                    8.64*hill(24,100,11,8)+-1.1*hill(19,108,9,7)+
                    7*hill(0,95,5.9,14)+15.4*hill(0,103,8.5,6.3)+
                    11.28*hill(7,104,5.1,3.4)+1.45*hill(0,106,2,4)+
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
        iris=mat('Hazel','b37427',0,.42)
        pupil=mat('Darkest brown','1e1212',0,.47)
        white=mat('Pearl','f4dfc4',0,.28)
        freckle=mat('Deep russet','70483b',0,.78)
        for s in (-1,1):
            b0((41*s,-1,97),(9.5,7.8,14),skin,13,9,(.14,0,.4*s))
            b0((44*s,-6,97),(5,3.5,9),ear,10,6,(.09,0,.43*s))
            l0([(s*(41+6*sin(i*.3)),-9,97+9*cos(i*.3)) for i in range(14)],1.8,skin,6)
            b0((42*s,-7,109),2.65,skin,9,6)
            l0([face(x*s,z,d) for x,z,d in [(3.2,106.2,1),(5,105.5,1.65),(7,105.5,1.23),(8.15,106.5,.51)]],
              [.24,.76,.81,.21],cocoa,6,False,2)
        section('Crow lines and walnut eyes')
        for s in (-1,1):
            def brow(x,z,d): return face(x*s,z,d)
            l0([brow(x,z,1.05) for x,z in [(4,86),(10,83.8),(16,80),(22,78),(27,79),(32,83)]],
              [2.1,3.6,4.14,3.3,2.72,.28],hair,8,False,3)
            def lens(u,v,d=0):
                w=sin(u*pi)**.77
                x=7+20*u
                z=91.6-3*u+(v-.57)*6.21*w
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
            for i in range(26):
                x=rng.uniform(22,36)
                z=rng.uniform(94,103)-.023*(x-24)**2
                if i>=13:x,z=rng.uniform(21,35),rng.uniform(56,79)
                if i>=24:x,z=rng.uniform(10,30),rng.uniform(89,96)
                b0(brow(x,z,.71),rng.uniform(.28,1.02),freckle,5,3)
            for path in [[(11,83),(16,81),(24,82)],[(20,96),(26,96),(32,95)],[(6,75),(12,74),(21,73)]]:
                l0([brow(x,z,.61) for x,z in path],[.19,.47,.12],ear,5,False,2)
        section('Set mouth')
        def lips(u,v,top):
            x=(u-.5)*38
            n=abs(x/19)
            z=117+3.4*n**2
            w=(sin(pi*u))**.76
            dz=-(2.3+1.06*exp(-((n-.30)/.17)**2)) if top else 3.78
            return face(x,z+dz*v*w,.61+w*(1.55*sin(v*pi)+1.98*(1-v)))
        for top in (True,False): grid0(lambda u,v:lips(u,v,top),24,5,lip if top else lower)
        l0([lips(i/22,0,True) for i in range(23)],[.21+.53*sin(pi*i/22) for i in range(23)],cocoa,6)
        for s in (-1,1):
            l0([face(x*s,z,.6) for x,z in [(13,118),(16,119.3),(22,122.4)]],[.22,.75,.19],lid,6,False,3)
    portrait()


    section('Nape curls')
    b((0,11,67),(49,42,40),pepper,24,14)
    for s,side in ((-1,'Right'),(1,'Left')):
        section('Nape curls')
        for k in range(7):
            q=k/6
            p=[(s*2,-52+8*q,44+2*k),(s*(13+2*k),-51+8*q,32+2*k),
               (s*32,-36,37+3*k),(s*41,-16,48+3*k),(s*41,2,57+4*k),(s*37,9,83+2*k)]
            lock(p,[1.1,5,7.2,7,5,.46],hair if k%2 else pepper,ash)
            p=[(s*(6*k+3*sin(j*1.3+k)), -41+9*j,44-14*sin(j*pi/10)+1.85*cos(j*1.35+k)+.46*k*k) for j in range(10)]
            lock(p,[6.1+1.6*sin(j*pi/10) for j in range(10)],hair if k%2 else pepper,ash)
            p=[(s*(6*k+4.1*cos(j+k)),36+20*sin(pi*j/10)-k*1.68,42+j*11+4*sin(1.7*j+k)) for j in range(10)]
            lock(p,[5,6.6,7,8,8,8,7.1,7,5.6,.64],hair if k%2 else pepper,ash)
        section(side+' ridged horn')
        horn=profile([(0,41,-32,52),(.11,52,-29,43),(.26,68,-9,41),(.42,78,16,52),
                      (.56,82,24,72),(.68,80,20,90),(.8,73,4,103),(.92,63,-14,105),(1,58,-26,94)])
        keratin=mat('Hazel horn','835b3c',.04,.45)
        annulus=mat('Winter grain','482c1a',.07,.6)
        worn=mat('Horn wear','c09263',.09,.49)
        def centre(t):
            x,y,z,*_=horn(t)
            return Vector((s*x,y,z))
        def flank(t,a,d=0):
            vec=(centre(t+.003)-centre(t-.003)).normalized()
            u=vec.cross(Vector((.49*s,-1,.2))).normalized()
            v=vec.cross(u)
            w=(23.4*(1-t**1.62)**.74+.28)*(1+.035*sin(4*a+t*3)+.052*cos(tau*16*t+1.6))
            # Worn break on the outer curve of the left horn.
            if s==1:
                w*=1-.42*exp(-((t-.405)/.052)**4)*max(0,(u*sin(a)+v*cos(a)).x)**2
            return centre(t)+(u*sin(a)+v*cos(a))*(w+d)
        grid(lambda a,t:flank(t,a*tau),21,70,keratin,True,True)
        for k in range(16):
            t=(k+.39)/16
            f=(1-t*.68)
            l([flank(t+.005*sin(3*a),a,.09) for a in [i*tau/20 for i in range(20)]],1.57*f,annulus,5,True)
            l([flank(t+.016+.005*sin(3*a),a,.2) for a in [i*tau/20 for i in range(20)]],1.48*f,worn,5,True)
        for j in range(3):
            l([flank(t,j*pi*.66+.7*t,.12) for t in (i/45 for i in range(45))],.46,lap,5)
    section('Split whiskers')
    shape([(106,38,19,0,-38),(117,45,25,0,-46),(133,49,32,0,-55),
           (152,42,33,0,-62),(171,23,20,0,-76),(178,12,12,0,-81)],pepper,32)
    for k in range(-10,11):
        a=k/10
        p=[(a*(41+6*sin(j*pi/6)+2.21*cos(j*1.68+k))*(1-.59*(j/7)**3),
            -76+28*a*a-13*sin(j*pi/8)+2*sin(1.33*j+k)-2*j,
            109+j*(10.3-2.6*a*a)) for j in range(8)]
        lock(p,[2.8,5.5,7,7.6,7.3,6.1,5,.72],hair if k%3 else ash,ash if k%3 else 'e78136')
    for s in (-1,1):
        for j in range(4):
            lock([(s*x,y+5*j,z+1.6*j) for x,y,z in [(42,-36,70),(41,-44,87),(43,-42,102),(46,-41,120),(46,-49,134),(38,-66,152)]],
                 [2.4,4.2,5.2,6,6,.56],hair if j%2 else pepper,ash)
            lock([(s*x,y-1.6*j,z+1.26*j) for x,y,z in [(2,-77,98),(9,-76,98),(18,-74,101),(27,-67,109),(34,-65,123)]],
                 [2.72,4.7,5.23,4.6,.52],pepper if j%2 else hair,ash)
    section('Bound plait')
    for k in range(3):
        def strand(t):
            a=2*pi*(k/3+t)
            return (10-4*t)*sin(a)+5*t,-92-26*t+5*cos(2*a),161+43*t
        p=[strand(j/24) for j in range(25)]
        lock(p,[7-j*.08 for j in range(25)],hair if k%2 else ash,'e78136')
    ferrule=shape([(194,8,9,5,-112),(198,10,10,5,-114),(205,9,10,5,-119),(208,8,9,5,-120)],iron,20)
    for z in (197,204,207):loop(ferrule,z,1.35,gold)
    for k in range(-3,4):
        lock([(k*2+5,-120,205),(k*3+5,-125,220),(k*3.25+5,-132,233),(k*1.4+5,-131,248-abs(k)*3)],
             [3.1,4.2,3.8,.4],hair if k%2 else ash,'e78136')

    section('Rust jacket')
    jacket=shape([(152,60,54),(167,95,67),(185,132,78),(209,140,87),
        (237,136,97,0,-3,1),(267,123,98,0,-4,2),(291,119,98,0,-6,2),
        (321,112,106,0,-8,3),(337,111,104,0,-9,1.6),(354,112,96,0,-6),
        (395,106,91,0,-4),(427,115,98,0,-2,2),(467,123,100,0,-2,3),
        (500,125,103,0,0,3.1),(514,125,100,0,0,2.1)],rust,54,3,13)
    for a in (.126,pi):
        l([jacket(a,t,1) for t in range(174,515,4)],2.3,cuff)
        for t in range(179,513,10):
            l([jacket(a+u*.039,t+u*.9,2.65) for u in (-1,1)],.95,stitch)
    loop(jacket,510,2.6,cuff)
    sew([jacket(i*tau/260,505,1.7) for i in range(261)])
    for t in (198,227,256,286,316):
        a=.237
        l([jacket(a+.05*k,t,1.45) for k in (-1,0,1,2)],1.9,cuff)
        b(jacket(a,t,3.4),(6.1,3.4,6.1),gold,12,7)
        b(jacket(a,t,6),(2.3,1.6,2.4),shine,9,5)
    section('High split collar')
    for s in (-1,1):
        def collar(u,v,d=0):
            a=.57+(pi-.57)*u
            z=133+10*cos(a)+v*(46-5*cos(a))
            rx=69+9*v+d
            ry=65+8*v+d
            return s*rx*sin(a),-ry*cos(a),z
        grid(collar,33,7,rust)
        l([collar(i/40,0) for i in range(41)],3.7,cuff,7)
        sew([collar(i/96,.1,1.6) for i in range(97)])
        p=[collar(0,0),collar(0,.68),jacket(s*.32,181,4),jacket(s*.159,211,4),jacket(s*.081,252,4)]
        l(p,[4,5,4,3,1.2],cuff,8,k=4)
        l([(x+s*3,y-2,z) for x,y,z in p],1.3,lap,6,k=4)
        l([jacket(s*a,178+43*sin(i*pi/26),1.2) for i,a in enumerate([.76+i*.054 for i in range(27)])],1.75,lap)

    for s,side in ((-1,'Right'),(1,'Left')):
        section(side+' hammer sleeve')
        sleeve=shape([(190,14,24,116*s),(206,33,44,124*s),(235,43,56,133*s,1,1.6),
           (267,45,55,146*s,1,2.7),(292,46,54,157*s,0,3),(317,50,54,169*s,0,4),
           (332,46,46,174*s,1,2.9),(349,45,48,179*s,1,2.3),(368,39,40,182*s)],rust,36,3,8)
        rolled=shape([(339,42,46,s*178),(345,49,52,s*179),(358,48,51,s*181),
                     (371,46,49,s*182),(379,38,40,s*184)],rust,32)
        for t in (346,372):loop(rolled,t,2.1,cuff)
        sew([rolled(i*tau/156,350,1.5) for i in range(157)])
        section(side+' freckled elbow')
        arm=shape([(343,34,32,181*s),(369,40,42,183*s),(390,39,41,186*s,-5),
             (413,35,38,191*s,-12),(443,27,30,193*s,-16),(471,21,23,191*s,-21)],skin,30)
        for i in range(39):
            b(arm(rng.random()*tau,rng.uniform(375,407),.25),rng.uniform(.8,2.2),'81503f',5,3)
        section(side+' riveted vambrace')
        guard=shape([(401,38,40,189*s,-9),(408,43,46,191*s,-11),(422,39,43,192*s,-13),
           (444,33,38,194*s,-17),(461,30,33,193*s,-20),(470,31,34,193*s,-21),
           (477,26,28,193*s,-23)],tan,36)
        for t in (406,466,473):loop(guard,t,2.42,lap)
        for a in (-.6,.52,1.77,2.78):
            l([guard(s*a,z,1) for z in range(406,469,4)],1.46,deep)
            for z in (416,457):
                b(guard(s*a,z,2.1),6,deep)
                b(guard(s*a,z,4),4.86,iron)
                b(guard(s*a,z,7),1.82,shine,7,5)
        section(side+' hammer glove')
        palm=shape([(455,18,21,s*191,-15),(459,20,23,s*192,-17),
            (467,19,21,s*192,-21),(489,23,25,s*192,-25),
            (509,24,27,s*192,-27),(519,21,23,s*193,-27),(525,13,16,s*193,-27)],boot,30)
    
        def digit(u,w,z):
            return s*(193+u*.68+w*.733),-27+.733*u-.68*w,z
        for j,h in enumerate((554,567,562,553)):
            t=j*11.5-17.25
            p=[digit(t*.89,3,508),digit(t,5,520),digit(t,3,536-j*1.2),
               digit(.98*t,-4,h-6),digit(.93*t,-11,h)]
            l(p,[7,6.4,6,5.45,4.8],boot,10,False,4)
            b(p[-1],4.8,boot)
            b(p[1],(6.52,6,6.6),tan)
            b(digit(t,9.3,535-j*1.2),.9,lap,6,4)
        p=[digit(-9,-7,477),digit(-16,-13,490),digit(-21,-18,507),digit(-23,-20,534)]
        l(p,[13.7,10.6,8.2,6.2],boot,10,False,4)
        b(p[-1],6.3,boot)

        def metacarpal(u,v):
            x=2*u-1
            return palm(s*(.91+.89*x),479+40*v+4*sin(u*pi),4.8)
        grid(metacarpal,14,9,tan)
        for k in (0,1):
            l([metacarpal(i/16,k) for i in range(17)],1.9,lap)
            l([metacarpal(k,i/12) for i in range(13)],1.9,lap)
            for w in (.12,.88):b(metacarpal(w,.1+.8*k),2.52,iron)
        section(side+' gathered breeches')
        def wrinkles(a,z):
            t=exp(-((z-780)/44)**2)
            return (1-t)*(.87*cos(a*8+.017*z*s)+.47*sin(a*5-.035*z))+t*(
                 .86*sin(4*a-s*z*.105)+.47*sin(2*a+s*z*.167)+.36*cos(6*a-.08*z))
        leg=shape([(393,36,49,46*s),(461,49,62,54*s,1,1.8),
             (553,51,59,57*s,1,2.4),(630,54,60,66*s,0,3.8),
             (685,55,61,76*s,-2,4.7),(722,64,76,88*s,0,7),
             (761,57,65,89*s,4,7.2),(790,60,70,88*s,2,7),
             (807,51,58,88*s,1,5),(819,30,34,89*s,1,2.2)],coal,44,3,7)
        section(side+' protective boot')
        def block(p,r,c,k):
            box(xyz(p),[x*U for x in r],c,k)
        foot=shape([(795,31,34,s*82),(812,34,38,s*82),(833,36,41,s*82,0,2),
             (845,31,38,s*82,1,1),(858,34,40,s*83,0,1.9),(867,32,41,s*85,-4),
             (888,34,60,s*93,-28),(904,36,76,s*97,-40),(917,35,77,s*97,-40)],boot,36,3,4)
        loop(foot,843,3.1,tan)
        for t in (853,858):
            l([foot(a,t+9*cos(a),1.6) for a in [tau*i/48 for i in range(48)]],2.1,tan,6,True)
        block((s*83,10,916),(61,63,22),deep,4*U)
        block((s*99,-75,918),(73,93,18),deep,6*U)
        block((s*98,-73,901),(68,86,33),boot,11*U)

        block((s*99,-76,914),(75,94,6),tan,2*U)
        shape([(869,6,6,s*99,-95),(875,24,19,s*99,-96),(887,35,28,s*99,-97),
               (906,38,33,s*99,-97),(914,38,33,s*99,-97)],iron,30)
        for a in range(-2,3):
            b((s*99+37*sin(.66*a),-97-32*cos(.66*a),906),2.62,gold,9,5)
        for z in range(830,878,11):
            for k in (-1,1):
                l([foot(k*a,z+8*u,3) for a,u in [(-.55,0),(0,.5),(.55,1)]],1.74,lap,6,k=3)

    section('Seat')
    shape([(393,104,68),(441,112,71),(504,107,68),(552,36,27)],coal,32)
    section('Soot apron')
    leather=mat('Spark stained leather','513628',0,.6)
    def apron(u,v,d=0):
        a=(2*u-1)*1.48
        t=390+v*(326+44*cos(a)+6*sin(4*a))
        r=119+104*v-52*v*v
        d+=(4*cos(8*a+.016*t)+1.4*sin(11*a-.018*t)+5*sin(3*a+7*v))*(.36+.7*v)
        return (r+d)*sin(a),-(115+34*v+d)*cos(a),t
    grid(apron,58,35,leather)
    for k in (0,1):
        l([apron(k,i/40) for i in range(41)],3.22,tan)
        sew([apron(.017+.966*k,i/176,1.3) for i in range(177)],lap,1.3)
    l([apron(i/60,1) for i in range(61)],3,tan)
    sew([apron(i/236,.98,1.61) for i in range(237)],stitch,1)
    for j in range(32):
        x=rng.uniform(.15,.83)
        y=rng.uniform(.23,.89)
        dx,dy=(.21,-.27) if j==0 else (rng.uniform(.02,.12),rng.uniform(-.13,.14))
        if not j:x,y=.61,.81
        for k,c in enumerate([deep,lap]):
            l([apron(x+dx*(i/6-.5),y+dy*(i/6-.5)+.004*sin(i*1.1+j)+.006*k,.94)
              for i in range(7)],[.15,.88,1.31,1.56,1.25,.78,.1],c,5)
        if j<3:
            for q in (-.32,-.05,.26):
                l([apron(x+dx*q-w*dy,y+dy*q+.004*sin((3+6*q)*1.1+j)+w*dx,1.2)
                     for w in (-.08,.08)],1.04,stitch,5)
    def patch(u,v):
        return apron(.728+.118*u+.016*v,.615+.13*v-.024*u,3.8)
    grid(patch,9,8,tan)
    for k in (0,1):
        l([patch(k,j/9) for j in range(10)],2,deep)
        l([patch(j/9,k) for j in range(10)],2,deep)
        for w in (.18,.44,.77):
            l([patch(w,k+t) for t in (-.12,.12)],1.53,stitch)
            l([patch(k+t,w) for t in (-.12,.12)],1.53,stitch)

    section('Checked sash')
    colours=[rust,'b77945','614641','e1a868',tan,'92341c','d7a260']
    def colour(u,v):
        return colours[int(u*34+v*.45)%7]
    shape([(336,110,114),(356,112,118),(394,112,119),(405,112,117)],cuff,42)
    for j in range(3):
        def wrap(u,v,d=0):
            a=u*tau
            t=340+21*j+27*v+8*cos(2*a+.57*j)
            r=114+2*j+5*sin(pi*v)+2.5*sin(3*a+j)+d
            return (r*sin(a),-(r+8)*cos(a),t)
        grid(wrap,102,5,colour,True)
        for k in (0,1):
            l([wrap(i/74,k) for i in range(74)],1.7,tan,6,True)
    section('Tucked knot and fringe')
    for j in range(2):
        def fall(u,v):
            a=-.42-.26*j*v+.26*(u-.5)+.03*sin(v*4)
            t=372+(198+31*j)*v
            return apron(.5+a/2.96,max(0,(t-390)/363),28-7*j+2.6*sin(u*4*pi))[:2]+(t,)
        grid(fall,14,24,lambda u,v:colour(v*.4,u))
        for k in (0,1):
            l([fall(k,i/26) for i in range(27)],1.8,tan)
        for k in range(10):
            x,y,z=fall((k+.5)/10,1)
            l([(x,y,z),(x-1,y-2,z+20),(x-2,y-5,z+rng.uniform(32,43))],
                  [1.71,1.62,1.12],lap if k%3==0 else stitch,6,k=3)
    b((-56,-124,377),(26,21,21),rust,18,9)
    for j in range(-2,3):
        l([(-72+j*5,-124,357),(-62+j*5,-142,370),(-48+j*5,-140,384),(-47+j*5,-127,395)],
              3.65,colours[j],7,k=4)
