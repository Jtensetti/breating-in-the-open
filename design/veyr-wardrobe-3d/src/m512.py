"""512 · The Snow Clearer. Skeld rain cape over a linen work shirt.
Portrait and hands developed from the orchard worker. The horn ridges use
the swept sections from 511 with new anchors, growth and turn radii.
"""
from form import *

U = 1.858 / 683
def xyz(p):
    return (p[0]*U,p[1]*U,(694-p[2])*U)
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
def hands(sign,x,y,t,skin):
    """The back of the hand faces diagonally out, with a relaxed thumb."""
    s=sign
    def hand(u,v,w=0):
        return (s*(x+.93*u-.8*w+4*sin(v*.05)-v*.08),y+.78*u+.84*w-.11*v,t+v*.93)
    b(hand(0,22), (21,13.4,28),skin,14,9,(-.08,0,s*.77))
    l([hand(0,-12),hand(0,1),hand(0,16),hand(0,26)],[13,13.7,14,13],skin,12)
    for i,dl in enumerate((41,47,44,36)):
        u=-13+i*8.86
        h=34+i*.6
        w=(5.44,5.2,5.03,4.88)[i]
        p=[hand(u*.9,h-7),hand(u,h+5),hand(u*1.1,h+dl*.5,1.2),hand(u*1.13-1.6,h+dl*.81,5),hand(u*1.12-2,h+dl,10.5)]
        l(p,[w*1.12,w,w*.94,w*.87,.75*w],skin,8,False,2)
        b(p[-1],w*.75,skin,8,5)
    p=[hand(-8,9,1),hand(-16,21,3),hand(-21,32,8),hand(-22,45,11)]
    l(p,[8.3,7,5.5,4.55],skin,9,False,3)
    b(p[-1],4.5,skin,8,6)

def build():
    rng=random.Random(512)
    skin=mat('Burnished sienna','bf764c',0,.64)
    hair=mat('Peat brown','302425',0,.57)
    ash=mat('Iron grey','675c53',0,.62)
    silver='b4a694'
    pepper='443838'
    tan=mat('Oiled storm leather','744324',.03,.59)
    lap=mat('Warmed high points','915939',.03,.63)
    deep='44291f'
    seam='49251c'
    linen=mat('Unbleached linen','e5c597',0,.82)
    fold='be9160'
    ivory='ffe2af'
    red=mat('Oxblood harness','a24629',0,.48)
    light='d87443'
    teak='682d1c'
    belt=mat('Worn strap','513426',0,.51)
    gold=mat('Aged brass','c29155',.67,.33)
    shine=mat('Worn clasp','ebbb7b',.5,.4)
    rust=mat('Red snow trousers','993528',0,.87)
    cuff='6d271f'
    grey=mat('Slate knee cloth','685e54',0,.92)
    seal=mat('Dark seal fleece','362825',0,.91)
    boot=mat('Boot hide','6b4936',0,.65)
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
        def off(p): return (p[0]*.78,p[1]*.83-13,p[2]*.777-18)
        def b0(p,r,*args): b(off(p),r*.78 if isinstance(r,(float,int)) else [t*.78 for t in r],*args)
        def l0(ps,r,*args): l([off(q) for q in ps],r*.78 if isinstance(r,(float,int)) else [t*.78 for t in r],*args)
        def grid0(fn,*args): grid(lambda u,v:off(fn(u,v)),*args)
        # Age the shared facial study with a broader nose, lowered brow and heavier jaw.
        section('Neck and face')
        shape([(98,27,25,0,4),(125,25,26,0,2),(138,24,24,0,1),(154,25,23,0,0),(176,30,31,0,0),(187,39,33,0,0)],skin,26,mod=lambda x,y,z,a,d:off((x,y,z)))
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
        iris=mat('Hazel','775439',0,.42)
        pupil=mat('Darkest brown','1e1212',0,.47)
        white=mat('Pearl','f4dfc4',0,.28)
        freckle=mat('Deep russet','8e482b',0,.78)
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
              [2.1,3.6,4.14,3.3,2.72,.28],cocoa,8,False,3)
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

    section('Rough swept hair')
    b((0,2,47),(34,31,34),hair,24,14)
    b((0,-15,25),(29,27,11),pepper,20,11)
    for s,side in ((-1,'Right'),(1,'Left')):
        for j in range(10):
            q=j/9
            p=[(s*(1+19*q),-42+8*q,29+18*q),(s*(9+14*q),-43+8*q,22+16*q),
               (s*(18+11*q),-33,20+22*q),(s*(23+10*q),-16,25+23*q),
               (s*(27+5*q),2,31+24*q),(s*(24+5*q),15,43+22*q),(s*19,21,62+10*q)]
            lock(p,[1.36,4,4.87,5.21,6.2,5.1,.62],ash if j in (2,7) else hair if j%2 else pepper,silver if j%3==0 else ash)
        for k in range(5):
            path=[(s*(6*k+3.4*sin(j*.92+k)), -39+6*j,27-13*sin(j*pi/10)+1.85*cos(j*1.35+k)+.92*k*k) for j in range(12)]
            lock(path,[3.2+1.23*sin(j*pi/11) for j in range(12)],hair if k%2 else pepper,ash)
        for j in range(5):
            p=[(s*((6*j+3.1*cos(k+j))*(1-.18*k/10)),14+17*sin(pi*k/10)-j*1.56,20+k*6+2*sin(1.7*k+j)) for k in range(11)]
            lock(p,[3.7,4.4,5.3,6.2,5.86,5.37,5.12,5.11,4.84,4.28,.6],hair if j%2 else ash,ash if j%2 else silver)
        section(side+' ridged horn')
        horn=profile([(0,28,-19,35),(.12,36,-20,27),(.25,46,-7,26),(.41,54,10,35),
                      (.55,56,19,47),(.68,55,17,58),(.8,48,5,66),(.92,41,-10,64),(1,39,-18,55)])
        keratin=mat('Hazel horn','805332',.04,.45)
        annulus=mat('Winter grain','482c1a',.07,.6)
        worn=mat('Horn wear','c09263',.09,.49)
        def centre(t):
            x,y,z,*_=horn(t)
            return Vector((s*x,y,z))
        def flank(t,a,d=0):
            vec=(centre(t+.003)-centre(t-.003)).normalized()
            u=vec.cross(Vector((.49*s,-1,.2))).normalized()
            v=vec.cross(u)
            w=(15.4*(1-t**1.62)**.74+.28)*(1+.035*sin(4*a+t*3)+.052*cos(tau*16*t+1.6))
            return centre(t)+(u*sin(a)+v*cos(a))*(w+d)
        grid(lambda a,t:flank(t,a*tau),21,70,keratin,True,True)
        for k in range(16):
            t=(k+.39)/16
            f=(1-t*.68)
            l([flank(t+.005*sin(3*a),a,.09) for a in [i*tau/20 for i in range(20)]],1.29*f,annulus,5,True)
            l([flank(t+.016+.005*sin(3*a),a,.2) for a in [i*tau/20 for i in range(20)]],1.05*f,worn,5,True)
        for j in range(3):
            l([flank(t,j*pi*.66+.7*t,.12) for t in (i/45 for i in range(45))],.46,lap,5)
        section('Rough swept hair')
    section('Forks of grey beard')
    shape([(66,27,18,0,-28),(74,30,22,0,-28),(84,29,25,0,-29),(97,23,22,0,-34),
           (103,19,18,0,-39),(108,5,9,0,-40)],ash,32)
    for k in range(-10,11):
        a=k/10
        p=[(a*(26+3.6*sin(j*pi/7)+2.21*cos(j*1.68+k)),-54+18*a*a-7*sin(j*pi/8)+2*sin(1.33*j+k),76+j*(4.7-1.6*a*a)) for j in range(8)]
        lock(p,[1.86,3.54,4.08,4.15,3.7,3.41,2.4,.4],ash if k%3 else '82786f',silver if k%3 else pepper)
    for s in (-1,1):
        for j in range(5):
            lock([(s*x,y+4*j,z+1.6*j) for x,y,z in [(28,-30,54),(27,-37,63),(30,-35,72),(28,-32,79),(25,-32,88),(21,-28,96)]],
                 [1.71,3.26,4.54,4.91,3.08,.61],ash if j%2 else pepper,silver)
        for k in range(4):
            lock([(s*x,y-.92*k,z+.83*k) for x,y,z in [(1,-60,66),(6,-59,65),(12,-56,66),(17,-54,70),(21,-50,78)]],
                 [2.41,3.67,3.72,2.98,.54],pepper if k%2 else ash,silver)


    section('Broad chest')
    shape([(76,23,22,0,-8),(101,24,24,0,-5),(129,59,40),(154,85,54),(205,82,57),
           (242,73,53),(280,74,55)],skin,36)
    section('Split linen shirt')
    shirt=profile([(116,38,38,0,0,1.3),(129,68,47,0,0,2.1),(162,86,60,0,0,2.1),
           (196,85,65,0,0,2.1),(241,85,65,0,0,2.4),(259,86,67,0,0,3.8),(273,77,59,0,0,1)])
    for s,side in [(-1,'Right'),(1,'Left')]:
        section('Split linen shirt')
        def chest(u,v,d=0):
            z=116+v*157
            a0=.72*max(0,1-v*2.08)**1.4
            a=a0+(pi-a0)*u
            x,y,_,_,m=shirt(z)
            d+=m*(cos(15*a+.023*z)+.61*sin(8*a-.084*z))
            return s*(x+d)*sin(a),-(y+d)*cos(a),z
        grid(chest,37,32,linen)
        for u,r,c in [(0,2.4,fold),(.032,1.1,ivory)]:
            l([chest(u,j/40,1.25) for j in range(24)],r,c)
        for z in range(193,225,12):
            b(chest(.019,(z-116)/157,1.6),2.52,fold)
        section(side+' rolled sleeve')
        arm=shape([(143,9,10,s*69),(164,23,26,s*77),(188,28,30,s*88),
              (231,31,34,s*104,0,2.1),(267,34,32,s*113,-5,2.6),
              (281,30,31,s*117,-12,1.3),(296,22,20,s*119,-18,1.8)],linen,32,3,7)
        for k in range(3):
            z=284+7*k
            l([arm(a,z-5.3*cos(a+.7*k),.8+1.6*k) for a in (i*tau/44 for i in range(44))],
              6.5-k*.4,fold if k==1 else linen,8,True)
        section(side+' forearm')
        shape([(282,18,18,s*118,-18),(293,19,19,s*119,-19),
             (320,16,16,s*121,-26),(338,14,15,s*128,-46),(352,14,14,s*132,-57)],skin,26)
        section(side+' weathered hand')
        hands(s,133,-58,330,skin)
        for j in range(4):
            q=-13+8.86*j
            p=[(s*(133+.93*q+4*sin(v*.05)+6-v*.08),-58+.78*q-7-.11*v,330+v*.93) for v in (6,14,22,31)]
            l(p,[.36,1.1,1.37,.7],'ce8459',5,k=3)

    section('Belt and square brass buckle')
    waist=shape([(262,81,62),(265,84,66),(286,85,66),(299,84,65),(302,82,64)],belt,48)
    for z in (265,298):
        loop(waist,z,2.26,deep)
        sew([waist(a,z+(3 if z==265 else -3),1.2) for a in (j*tau/180 for j in range(181))],fold,.72,4)
    for x in (-26,27):
        b((x,-62,283),(6.3,5.9,22),lap,12,8)
    l([(x,-70,z) for x,z in [(-10,273),(19,273),(23,277),(23,294),(19,298),(-10,298),(-13,294),(-13,276)]],3.1,gold,9,True)
    l([(22,-71,286),(11,-74,286),(4,-72,286)],1.9,shine,8)
    section('Red gathered seat')
    shape([(268,75,53),(303,87,64,0,0,3.5),(343,94,63,0,0,4),(382,84,58,0,0,4.2),(414,36,33)],rust,54,3,16)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' red breeches')
        def pleat(x,y,z,a,d):
            amp=exp(-((z-527)/35)**2)
            v=amp*(5*sin(a*3+z*.138)+4*cos(a*5-.092*z))
            return x+sin(a)*v,y-cos(a)*v,z
        leg=shape([(300,42,59,42*s,1,1.2),(331,48,62,47*s,0,3.52),
          (370,54,63,51*s,2,4.5),(407,53,61,55*s,0,4.53),(448,53,56,56*s,-3,2.9),
          (489,54,56,58*s,-2,2.2),(515,52,54,58*s,2,3.5),(538,47,50,59*s,1,2.6),
          (551,41,40,59*s,3,2.6),(564,29,32,s*59,1,1.1)],rust,50,4,8,pleat)
        l([leg(s*1.52,310+i*4,.36) for i in range(63)],1.02,cuff)
        section(side+' knee patch')
        def patch(a,v,d=0):
            x=copysign(abs(cos(a))**.59,cos(a))
            y=copysign(abs(sin(a))**.64,sin(a))
            return leg(s*(.087+.644*x*v),485+36*y*v,1.4+3.1*(1-v*v)+d)
        grid(lambda a,v:patch(a*tau,.001+.999*v),40,8,grey,True)
        l([patch(i*tau/48,1) for i in range(48)],1.36,deep,6,True)
        for j in range(23):
            a=j*tau/23
            l([patch(a-.036,.9,.72),patch(a,1,1.7),patch(a+.024,1.094,-.9)],.99,stitch)
        section(side+' stitched boot')
        last=shape([(592,24,30,59*s,0),(641,28,30,59*s,0),(656,31,39,60*s,-7),
          (668,32,52,62*s,-19),(675,31,57,65*s,-25),(682,31,57,65*s,-25),
          (688,28,54,65*s,-25)],boot,38)
        sole=shape([(681,31,57,65*s,-25),(686,32,59,65*s,-25),
          (690,32,59,65*s,-25),(694,31,58,65*s,-25)],deep,42)
        loop(sole,685,1.73,lap,1)
        sew([sole(j*tau/116,685,2.7) for j in range(117)],fold,.72,4)
        l([last(a,669+6*(1-cos(a)),1.18) for a in [tau*i/48 for i in range(48)]],1.22,fold,6,True)

        section(side+' shag fleece')
        gaiter=shape([(544,36,38,s*59),(561,45,43,s*60),(574,43,42,s*60),
           (592,36,36,s*60),(635,34,34,s*60),(654,30,32,s*60),(660,25,30,s*60)],seal,32)
        for k in range(6):
            for j in range(20):
                a=tau*(j+.45*k)/20
                z=546+k*18+rng.uniform(-2.7,2.7)
                p=[gaiter(a+.073*sin(t*1.36+j),z+3.25*t,2+1.28*sin(t*1.49)) for t in range(7)]
                l(p,[2.8,5.4,6.65,7,5.9,3.7,.58],rng.choice((seal,hair,'392e29','48382f')),6)
                if j%2:l([gaiter(a+.073*sin(t*1.36+j),z+3.25*t,7.53+1.28*sin(t*1.49)) for t in range(6)],.62,'705447',5)
        section(side+' boot ties')
        for k in (-1,1):
            l([gaiter(a,590+k*2*sin(a),6.2) for a in [tau*j/46 for j in range(46)]],2.1,lap,7,True)
            l([gaiter(s*(.1+k*.46*sin(a)),590+16*sin(a/2),10.4) for a in [j*tau/23 for j in range(24)]],1.85,lap)
        b(gaiter(.1*s,590,10.48),4.6,fold)
        l([gaiter(s*(.1+.024*i),590+3*i,11) for i in range(13)],1.93,lap)


    # A front slit and a lower storm flap cover the knee patches from the side.
    cut=profile([(117,62,54),(139,95,67),(184,93,76),(227,89,82),
        (283,91,84),(316,110,87),(342,121,96),(388,131,105),(416,132,107),(462,136,104),(528,132,102)])
    def coat(a,z,d=0):
        x,y,*_=cut(z)
        # Recess the side below the sleeve while opening out over the thigh.
        x-=13*exp(-((a-1.10)/.51)**2)*exp(-((z-360)/66)**2)
        d+=sin(7*a+.021*z)*2.1+cos(13*a+.006*z)*2.17
        return s*(x+d)*sin(a),-(y+d)*cos(a)+max(0,(z-282)*.026),z
    cape_pattern=profile([(0,62,-78,219),(.14,105,-71,237),(.29,159,-46,271),
        (.40,170,-10,300),(.48,150,22,388),(.60,133,77,414),
        (.77,81,98,444),(.94,14,118,520),(1,.01,123,550)])
    upper=profile([(0,49,-54,124),(.17,74,-42,118),(.4,87,-5,123),(.6,77,39,119),
                   (.77,57,55,115),(1,0,57,110)])
    def cape(u,v,d=0):
        x,y,z,*_=upper(u)
        a,b0,t,*_=cape_pattern(u)
        w=sin(pi*v)
        ripple=3.7*sin(u*31-v*2.7)+2.4*sin(u*15+v*1.1)
        p=.66*v+.34*sin(v*pi/2)
        cx=x+(a-x)*p+(16+ripple)*sin(pi*u)*w
        cy=y+(b0-y)*p-cos(pi*u)*w*(31+ripple)
        return s*(cx+d*sin(pi*u)),cy-d*cos(pi*u),z+(t-z)*v+2.7*w*sin(8*u)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' long storm flap')
        def flap(u,v,d=0):
            a=.21+.23*v**2
            a=a+u*(pi-a)
            z=126+v*(286+105*(sin(a)**8)+8*sin(9*a))
            return coat(a,z,d)
        grid(flap,54,30,lambda u,v:lap if u<.02 or v>.97 else tan)
        l([flap(0,j/45,1.3) for j in range(46)],3.16,deep)
        sew([flap(.026,j/160,1.65) for j in range(161)],ivory,.83,4)
        l([flap(j/80,1) for j in range(81)],2.14,deep)
        sew([flap(j/200,.98,1.7) for j in range(201)],stitch,.92,4)
        section(side+' pointed rain cape')
        grid(cape,60,35,lambda u,v:lap if v>.96 or u<.031 or v<.038 else tan)
        l([cape(j/84,1) for j in range(85)],2.1,deep)
        sew([cape(j/240,.976,1.81) for j in range(241)],ivory,.83,4)
        l([cape(j/60,0) for j in range(61)],2.85,lap)
        l([cape(0,j/28,1) for j in range(29)],1.9,lap)
        sew([cape(j/124,.042,1.25) for j in range(125)],stitch,.79,4)
        section(side+' shoulder piece')
        def yolk(u,v,d=0):
            a=.68+u*1.93
            return s*(55+51*v+d)*sin(a),-(52+11*v+d)*cos(a),105+37*v-7*sin(v*pi)-7*u
        grid(yolk,32,12,tan)
        l([yolk(j/40,1) for j in range(41)],2.3,lap)
        sew([yolk(j/112,.91,1.3) for j in range(113)],ivory,.82,4)
        section(side+' front harness')
        route=profile([(110,62,-47),(124,64,-53),(142,63,-85),(169,62,-100),
          (186,61,-99),(210,60,-91),(231,60,-81),(256,62,-74),(285,67,-70),(303,70,-66)])
        def strap(u,v,d=0):
            t=110+193*v
            x,y,*_=route(t)
            return s*(x+19*u-9.5),y+4*u-2-d,t
        grid(strap,5,39,red)
        for u in (0,1):
            l([strap(u,j/40) for j in range(41)],1.9,teak)
            sew([strap(.1+.8*u,j/111,1) for j in range(112)],light,.63,4)
        def end(u,v):return strap(u,.39+.26*v,5)
        grid(end,4,10,red)
        l([end(u,v) for u,v in [(0,.02),(0,.96),(.5,1.03),(1,.96),(1,.02)]],1.61,teak)
        for k in (0,1):
            l([strap(k,.55,6),strap(1-k,.62,6)],.81,stitch)
            l([strap(k,.88,1),strap(1-k,.97,1)],.83,stitch)
        l([strap(u,v,6.43) for u,v in [(-.16,.33),(1.16,.33),(1.16,.435),(-.16,.435)]],2.42,gold,7,True)
        l([strap(.5,.32,7.53),strap(.5,.4,8.2)],1.71,shine)
        section('Yoke and back ring')
        def yoke(u,v,d=0):
            return cape(.729+.271*v+.026*(u-.5),.016+.162*v+.054*(u-.5),d+4)
        grid(yoke,5,23,red)
        for u in (0,1):
            l([yoke(u,j/27) for j in range(28)],1.66,teak)
            sew([yoke(.14+.72*u,j/84,1.2) for j in range(85)],light,.72,4)
        for k in (0,1):
            l([yoke(k,.79,1),yoke(1-k,.94,1)],.82,stitch)
    s=1
    l([cape(1,j/48,1.1) for j in range(49)],2.12,deep)
    sew([cape(.987,j/176,1.51) for j in range(177)],stitch,.76,4)
    def back(u,v,d=0):
        x,y,z=cape(1,.17+.267*v,4+d)
        return (u-.5)*16,y,z
    grid(back,5,32,red)
    for k in (0,1):
        l([back(k,j/30) for j in range(31)],1.52,teak)
        l([back(k,.82,1),back(1-k,.955,1)],1.05,stitch)
        sew([back(.12+.76*k,j/78,1.5) for j in range(79)],light,.75,4)
    for v in (.04,.76,.99):l([back(0,v,1),back(1,v,1)],2.12,teak)
    l([(14*sin(a),cape(1,.157+.032*cos(a),10)[1],178+14*cos(a)) for a in (i*tau/44 for i in range(44))],3.24,gold,9,True)

    section('Upturned collar')
    for s in (-1,1):
        def collar(u,v,d=0):
            a=.39+u*(pi-.39)
            w=sin(pi*v)
            x=(65+21*v+4*sin(pi*u))*sin(a)
            y=-(62+16*v)*cos(a)+4*v
            z=158-50*v-32*u**.57-5*sin(pi*u)+4*sin(tau*u)*w
            return s*(x+sin(a)*d),y-cos(a)*d,z
        grid(collar,46,15,lambda u,v:lap if v>.9 else tan)
        l([collar(j/50,1) for j in range(51)],2.5,deep)
        sew([collar(j/114,.89,1.43) for j in range(115)],ivory,1,4)
        for u in (0,.05):
            l([collar(u,j/20,1) for j in range(21)],1.6,lap)

