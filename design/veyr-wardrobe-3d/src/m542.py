"""542 · The City Interpreter. Asymmetric pin and embroidered mantle leave both hands free."""
from form import *

U = 1.847 / 916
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
def hands(sign,x,y,t,skin):
    """The back of the hand faces diagonally out, with a relaxed thumb."""
    s=sign
    def hand(u,v,w=0):
        return (s*(x+.97*u-.84*w+4*sin(v*.05)-v*.08),y+.78*u+.84*w-.11*v,t+v*1.14)
    b(hand(0,22), (23,14.7,30),skin,14,9,(-.08,0,s*.77))
    l([hand(0,-12),hand(0,1),hand(0,16),hand(0,26)],[15,16.7,16,15],skin,12)
    for i,dl in enumerate((41,47,44,36)):
        u=-14.4+i*9.59
        h=34+i*.6
        w=(6.03,5.82,5.49,5.14)[i]
        p=[hand(u*.9,h-7),hand(u,h+5),hand(u*1.1,h+dl*.5,1.2),hand(u*1.13-1.6,h+dl*.81,5),hand(u*1.12-2,h+dl,10.5)]
        l(p,[w*1.12,w,w*.94,w*.87,.75*w],skin,8,False,2)
        b(p[-1],w*.75,skin,8,5)
    p=[hand(-8,9,1),hand(-16,21,3),hand(-21,32,8),hand(-25,49,11)]
    l(p,[8.3,7,5.5,4.55],skin,9,False,3)
    b(p[-1],4.5,skin,8,6)

def build():
    rng=random.Random(542)
    skin=mat('Weathered umber','a25a39',0,.56)
    hair=mat('Dark walnut','291e23',0,.62)
    pepper,ash,mist,silver='3b3033','695852','918076','beae9f'
    gold=mat('Gilt bronze','d99b48',.65,.32)
    light=mat('Polished edge','ffce76',.5,.34)
    thread=mat('Gold twist','e4ad62',.17,.54)
    bone=mat('Weathered horn','e2b782',.04,.44)
    grain,tint,gloss='a87244','ca904e','ffe0aa'
    linen=mat('Cream linen','efcca0',0,.81)
    ivory,flax,ochre,lace='ffe4bc','d5a570','b77846','e7ac70'
    russet=mat('Waxed russet','753120',.03,.54)
    oxblood,welt,red,sole='53271c','8c4728','a55833','37231e'
    coat=mat('Blackberry silk','32253f',0,.58)
    damask,crease,cord='463256','22182e','614158'
    sash=mat('Pale mist silk','9daebd',0,.53)
    blue,shadow,milk='768da2','536577','d1d1cb'
    mantle=mat('Dusk teal','294753',0,.69)
    navy,river,reed='162835','365463','c8a373'
    def lock(p,r,c,h):
        l(p,r,c,6,k=2)
        pts=[]
        for (x,y,z),R in zip(p,r):
            d=Vector((x,y-5,z-69)).normalized()
            pts.append(Vector((x,y,z))+R*d*.93)
        l(pts,[max(.12,R*.125) for R in r],h,4,k=1)
    def portrait():
        def off(p): return (p[0]*1.011,p[1]*1.053-6,p[2]*1.036-18)
        def b0(p,r,*args): b(off(p),r*1.01 if isinstance(r,(float,int)) else [t*1.01 for t in r],*args)
        def l0(ps,r,*args): l([off(q) for q in ps],r*1.01 if isinstance(r,(float,int)) else [t*1.01 for t in r],*args)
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
            relief=(7.31*hill(19,82,15,7)-2.9*hill(17,89,10,6)+
                    8.64*hill(24,100,11,8)+-1.1*hill(19,108,9,7)+
                    7*hill(0,95,5.9,14)+13.31*hill(0,103,8.9,6.3)+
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
            l0([brow(x,z,1.05) for x,z in [(4,83.1),(10,80.8),(16,79),(22,78),(27,79),(32,82)]],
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
                if i>=13:x,z=rng.uniform(17,26),rng.uniform(65,79)
                if i>=24:x,z=rng.uniform(10,30),rng.uniform(89,96)
                b0(brow(x,z,.71),rng.uniform(.28,1.02),freckle,5,3)
            for path in [[(11,83),(16,81),(24,82)],[(20,96),(26,96),(32,95)],[(6,75),(12,74),(21,73)]]:
                l0([brow(x,z,.61) for x,z in path],[.19,.47,.12],ear,5,False,2)
        section('Quiet smile')
        def lips(u,v,top):
            x=(u-.5)*38
            n=abs(x/19)
            z=118-1.11*n**2
            w=(sin(pi*u))**.76
            dz=-(2.3+1.06*exp(-((n-.30)/.17)**2)) if top else 3.78
            return face(x,z+dz*v*w,.61+w*(1.55*sin(v*pi)+1.98*(1-v)))
        for top in (True,False): grid0(lambda u,v:lips(u,v,top),24,5,lip if top else lower)
        l0([lips(i/22,0,True) for i in range(23)],[.21+.53*sin(pi*i/22) for i in range(23)],cocoa,6)
        for s in (-1,1):
            l0([face(x*s,z,.6) for x,z in [(13,118),(16,119.3),(22,122.4)]],[.22,.75,.19],lid,6,False,3)
        section('Swept moustache and silver beard')
        for s in (-1,1):
            for i in range(7):
                path=[face(s*x,z,1.3+i*.31) for x,z in [(1+i*.7,109),(9,109+i*.8),(17,111+i*.74),(20,118+i*.55),(20-i*.53,123+i*.41)]]
                l0(path,[1.5,2.1,1.8,1.35,.1],(pepper,ash,mist)[i%3],6,False,3)
            for i in range(14):
                q=i/13
                x=.6+17*q
                path=[face(s*x,125-3*q,1),face(s*x,131-3*q,2),face(s*x,136-2*q,3.8),
                      (s*x*.93,-58+q*7,142-5*q),(s*x*.84+1.21*sin(i),-51+q*8,152-10*q+rng.uniform(-2,2))]
                l0(path,[1.67,3.08,4.23,3.6,.24],rng.choice([ash,mist,pepper,silver,silver]),6,False,2)
            for i in range(13):
                q=i/12
                path=[(s*(35+4*q),-22+7*q,92+9*q),
                      (s*(32+5*q),-34+11*q,103+7*q),(s*(21+14*q),-44+22*q,114+2*q),
                      (s*(19+13*q),-48+22*q,124+3*q),(s*(14+14*q),-51+22*q,134+3*q),
                      (s*(10+11*q),-48+18*q,146-8*q+2*sin(i))]
                l0(path,[1.53,2.36,3.44,3.97,3.11,.26],rng.choice([mist,ash,ash,silver,pepper]),6,False,2)
    portrait()
    section('Brushed waves and nape curls')
    b((0,21,63),(43,47,45),pepper,16,12)
    b((0,-8,36),(38,45,19),hair,16,10)
    b((0,35,93),(43,38,34),hair,16,10)
    for s,side in ((-1,'Right'),(1,'Left')):
        section('Brushed waves and nape curls')
        for j in range(7):
            q=j/6
            p=[(s*(2+26*q),-48+12*q,45+12*q),(s*(9+22*q),-51+14*q,36+17*q),
               (s*(17+22*q),-39+9*q,27+36*q),(s*(28+14*q),-19,26+37*q),
               (s*(32+8*q),4,32+39*q),(s*(29+9*q),25,42+35*q),(s*23,41,57+22*q)]
            lock(p,[1.36,5.13,5.97,5.68,6.72,6.1,.38],ash if j in (2,7) else hair if j%2 else pepper,silver if j%3==0 else mist)
        for k in range(5):
            path=[(s*(7*k+4.4*sin(j*.92+k)), -47+8.54*j,39-20*sin(j*pi/10)+2.36*cos(j*1.35+k)+.92*k*k) for j in range(12)]
            lock(path,[4.31+1.63*sin(j*pi/11) for j in range(12)],hair if k%2 else pepper,ash)
        for j in range(7):
            q=j/6
            p=[(s*((43*q+6.7*cos(.87*k+j))*(1+.12*k/10)),30+43*sin(pi*k/13)-25*q*q+5*sin(j+.93*k),38+k*8.9+3*sin(1.7*k+j)) for k in range(11)]
            p.extend([(s*(41*q+7),56-19*q*q,125+7*cos(j)),(s*(43*q+11),60-24*q*q,114+5*cos(j))])
            lock(p,[4.21,5.46,6.34,6.52,6.71,6.94,7.21,7.67,6.73,6.1,5.97,3.34,.34],hair if j%2 else pepper,ash)
        section(side+' pale ram horn')
        horn=profile([(0,34,-23,54),(.09,41,-25,43),(.21,54,-8,36),(.32,65,11,38),
                      (.46,74,31,53),(.57,76,37,70),(.68,74,31,87),
                      (.77,68,16,98),(.89,60,-4,102),(.95,56,-14,96),(1,55,-19,84)])
        def centre(t):
            x,y,z,*_=horn(t)
            return Vector((s*x,y,z))
        def flank(t,a,d=0):
            vec=(centre(t+.003)-centre(t-.003)).normalized()
            u=vec.cross(Vector((.18*s,-1,.21))).normalized()
            v=vec.cross(u)
            w=(18.8*(1-t**1.72)**.78+.42)*(1+.035*sin(4*a+t*3)+.052*cos(tau*15*t+1.6))
            return centre(t)+(u*sin(a)+v*cos(a))*(w+d)
        grid(lambda a,t:flank(t,a*tau),16,63,bone,True,True)
        for k in range(15):
            t=(k+.39)/15
            f=(1-t*.68)
            l([flank(t+.005*sin(3*a),a,.09) for a in [i*tau/14 for i in range(14)]],1.13*f,grain,5,True)
            l([flank(t+.014+.005*sin(3*a),a,.25) for a in [i*tau/14 for i in range(14)]],1.15*f,gloss,5,True)
        for j in range(4):
            l([flank(t,j*pi*.5+.7*t,.21) for t in (i/38 for i in range(38))],.53,tint,5)

    section('Broad chest')
    shape([(87,28,30,0,-6),(117,32,31,0,-5),(139,44,38),(156,62,43),
           (182,84,66),(216,92,67),(262,90,64),(347,83,60)],skin,38)
    section('Pleated trouser seat')
    shape([(367,78,58),(400,90,66),(444,97,69),(498,97,71),(535,78,64),(571,21,32)],linen,30)
    for s,side in ((-1,'Right'),(1,'Left')):
        section(side+' gathered cream trousers')
        def pleat(x,y,t,a,d):
            q=exp(-((t-704)/53)**2)
            r=q*(6.61*cos(a*3+.069*t)+3.7*sin(a*5-.091*t)+2.13*sin(3*a+.16*t))
            return x+r*sin(a),y-r*cos(a),t+q*(8.1*sin(3*a+.073*t)+3.2*cos(a*5-.024*t))
        leg=shape([(386,35,53,s*42,1,1.4),(440,46,61,s*46,4,2.37),
                   (493,50,62,s*51,4,2.5),(565,53,64,s*55,3,2.7),(627,58,66,s*62,2,2.8),
                   (667,61,68,s*68,1,3.79),(695,65,73,s*74,0,4.87),(716,63,70,s*75,1,5.4),
                   (731,59,64,s*75,2,6.17),(749,49,51,s*75,0,5.32),(763,38,41,s*76,0,4.34),
                   (772,31,33,s*76,0,2.96)],linen,40,3,9,pleat)
        for a in (.73,1.51,2.35):
            l([leg(s*a,z,1.2) for z in range(566,767,6)],1.26,flax,5)
        section(side+' russet boot')
        def crush(x,y,z,a,d):
            q=exp(-((z-848)/28)**2)
            r=q*(3.52*cos(3*a+.13*z)+2.23*sin(2*a-.095*z)+1.4*cos(7*a+.085*z))
            return x+r*sin(a),y-r*cos(a),z+q*6*sin(a*2+.11*z)
        shoe=shape([(748,40,44,s*76,2,1.68),(756,41,44,s*76,2,1.8),
             (773,39,42,s*76,2,.97),(795,36,39,s*76,2,1.6),(817,30,34,s*76,0,1.73),
             (833,28,32,s*76,0,1.5),(847,30,33,s*76,-2,1.2),(858,28,34,s*76,-3,1.15),
             (866,32,37,s*76,-4,1.44),(880,31,39,s*76,-7,1.33),(900,31,39,s*76,-7,1.4)],russet,32,2,7,crush)
        for a in (0,1.42,pi):
            l([shoe(s*a,t,1.76) for t in range(751,896,9)],1.83,red,5)
            l([shoe(s*(a+.066),t,1.51) for t in range(751,896,9)],1.14,oxblood,5)
        grid(lambda u,v:shoe(tau*u,750+16*v+4*cos(tau*u),3.7),32,3,russet,True)
        for z,c in ((750,oxblood),(753,red),(766,oxblood)):
            l([shoe(a,z+4*cos(a),3.77) for a in (i*tau/34 for i in range(34))],2.08,c,6,True)
        def foot(x,y,z):
            return Vector((s*(76+x-.167*y),y+.167*x,z))
        rows=[(-119,4,897,912,923),(-114,17,888,912,924),(-107,29,880,912,924),
              (-95,36,876,912,924),(-73,35,874,911,923),(-52,33,867,909,920),
              (-29,30,853,907,917),(-18,29,849,906,916),(0,30,857,907,917),
              (19,29,875,908,918),(28,22,882,908,918),(32,6,889,909,919)]
        def profile_shoe(u,v,base=False):
            i=min(10,int(v*11))
            y,w,t,m,h=[a+(bp-a)*(v*11-i) for a,bp in zip(rows[i],rows[i+1])]
            a=tau*u
            if base:
                return foot((w+1)*copysign(abs(sin(a))**.35,sin(a)),y,(m+h)/2-(h-m)*.55*copysign(abs(cos(a))**.43,cos(a)))
            return foot(w*sin(a),y,m-(m-t)*max(0,cos(a))**.78+min(0,cos(a))*2)
        grid(profile_shoe,22,20,russet,True,True)
        grid(lambda u,v:profile_shoe(u,v,True),14,20,sole,True,True)
        box(xyz(foot(0,8,919)),(49*U,42*U,14*U),oxblood,2.6*U,(0,0,s*.167))
        for k in (-1,1):
            l([foot(k*w,y,m+1) for y,w,t,m,h in rows],2.22,welt,6,k=2)
            l([foot(k*x,y,z) for x,y,z in [(28,16,907),(29,5,889),(29,-12,874),(28,-27,879),(31,-35,905)]],1.62,red,6,k=2)
        for v in (.23,.32,.49):
            l([profile_shoe(i/48,v) for i in range(-12,13)],1.69,welt,6)
    # Scribe broad paired leaves on a parameterised fabric surface.
    # The midrib is separate so the gold work follows the nap in profile.
    def leaf(fn,p,q,w,c=thread):
        a,b0=p
        x,y=q
        def at(u,v,d=0):
            r=sin(pi*v)**.78*(u*2-1)
            return fn(a+v*(x-a)+w[0]*r,b0+v*(y-b0)+w[1]*r,d+.78*sin(pi*u))
        grid(at,3,5,c)
        l([at(.5,i/6,1.14) for i in range(7)],.62,grain,4)
    guide=profile([(141,44,40),(153,69,55),(171,100,66),
              (187,117,73),(205,118,78),(237,114,83,0,-2),(270,108,80,0,-1),
              (288,104,75),(311,99,72),(327,101,74),(348,94,69),
              (371,89,65),(394,97,70),(421,105,78,0,2),
              (470,115,84,0,3),(526,126,91,0,4),(589,139,97,0,4),
              (631,148,104,0,4),(680,157,110,0,4)])
    def cloth(a,t,d=0):
        w,h,x,y,_=guide(t)
        f=max(0,(t-385)/295)
        g=exp(-((t-313)/52)**2)
        r=d+1.62*cos(6*a+.036*t)+1.08*sin(11*a+.032*t)
        r+=g*(2.88*sin(3*a+.097*t)+2.26*cos(6*a-.113*t))
        r+=f*(4.97*sin(11*a+.018*t)+2.24*cos(7*a+.013*t))
        drop=f*f*(39*sin(a)**2+15*max(0,-cos(a))**2.5)
        return Vector((x+(w+r)*sin(a),y-(h+r)*cos(a),t-drop))
    def opening(t):
        return .015+.594*max(0,(212-t)/71)**1.11+.217*max(0,(t-398)/282)**.81
    def panel(u,v,d=0):
        t=142+538*v
        a=opening(t)
        return cloth(a+u*(tau-2*a),t,d)
    section('Split violet court coat')
    grid(panel,60,46,coat)
    grid(lambda u,v:panel(u,.85+.15*v,-4),56,6,crease)
    grid(lambda u,v:panel(u,1,-4*v),63,1,crease)
    for k in (0,1):
        l([panel(k,i/60,1.52) for i in range(61)],2.3,flax,6)
        l([panel(.009+.982*k,i/60,1.67) for i in range(61)],1.26,cord,5)
    for v,r,c in ((1,2.1,crease),(.985,1.77,thread),(.972,1.16,flax)):
        l([panel(i/78,v,1.74) for i in range(79)],r,c,5)
    for a in (1.21,pi,2.61,-1.21,-2.61):
        l([cloth(a,t,.97) for t in range(146,681,12)],1.65,cord,5)
    for a in (-1,1):
        def tuck(u,v):
            angle=a*(.337+1.14*u)
            t=388+v*(16+65*u)
            return cloth(angle,t,5+2.2*sin(v*pi))
        grid(tuck,18,6,damask)
        l([tuck(i/18,1) for i in range(19)],1.36,flax,5)
    section('Cream inset and throat')
    def placket(u,v,d=0):
        t=172+510*v+24*(1-(2*u-1)**2)*(1-v)**37
        gap=opening(t)+.14
        return cloth(gap*(2*u-1),t,d-5.3+1.39*sin(u*16+.032*t))
    grid(placket,18,43,linen)
    for k in (-1,1):
        l([placket(.5+.32*k,j/40,1.71) for j in range(41)],1.55,flax,5)
    l([placket(j/12,1,1.86) for j in range(13)],1.77,flax,5)
    l([placket(i/26,0,1.35) for i in range(27)],2.3,flax,5)
    section('Violet leaf facings')
    for s in (-1,1):
        def facing(u,v,d=0):
            t=397+280*v
            a=.096+.266*u+.15*v
            return cloth(s*a,t,5.17+d)
        grid(facing,10,26,damask)
        for k in (0,1):
            l([facing(k,i/27,1) for i in range(28)],1.32,thread,5)
        l([facing(.49,i/29,1.6) for i in range(30)],1.21,thread,5)
        for i in range(10):
            t=.98-i*.091
            for k in (-1,1):
                leaf(lambda u,v,d:facing(u,v,1.64+d),(.5,t),(.5+.35*k,t-.082),(.094,.011*k))
    section('Standing split collar')
    def high(u,v,d=0):
        gap=.614-.21*v
        a=gap+u*(tau-2*gap)
        w=51-2.6*sin(pi*v)+2*v+d
        return Vector((w*sin(a),-(w+2+18*v*v)*cos(a),126+28*v+max(0,cos(a))*(27+4*v)))
    grid(high,32,8,coat)
    grid(lambda u,v:high(u,v,-4),32,6,crease)
    for k in (0,1):
        l([high(k,i/10) for i in range(11)],2.02,thread,6)
        l([high(i/40,k) for i in range(41)],2.34,thread if not k else cord,6)
    l([high(i/38,.16,1.2) for i in range(39)],1.07,flax,5)
    section('Four openwork clasps')
    for i in range(4):
        t=218+37*i
        w=guide(t)[0]
        def clasp(x,h,d=4):
            return cloth(asin(x/w),t+h,d)
        for s in (-1,1):
            l([clasp(s*x,z,6) for x,z in [(1,1.9),(15,2),(21,4.62),(26,4),(28,0),(26,-4),(21,-4.62),(15,-2),(1,-1.9)]],1.67,gold,6)
            for k in (-1,1):
                b(clasp(s*21,k*4.3,7),2.52,light,8,5)
            b(clasp(s*24,0,6.42),2.21,light,8,5)
        b(clasp(0,0,6),6.36,gold,10,7)
        b(clasp(0,0,10),3.12,light,9,5)
    for s,side in ((-1,'Right'),(1,'Left')):
        section(side+' rolled violet sleeve')
        arm=profile([(179,11,14,100,2),(191,24,28,109,3),
              (209,31,37,115,4),(236,34,41,119,4),(263,33,42,122,5),
              (278,36,43,126,6),(294,39,45,129,7),(309,43,48,132,7),(325,39,45,132,7),
              (341,42,48,134,3),(354,41,46,135,0),(366,33,36,137,-4),
              (381,27,30,140,-9),(393,24,26,142,-12)])
        def sleeve(a,t,d=0):
            w,h,x,y,_=arm(t)
            q=exp(-((t-328)/42)**2)
            r=d+2.31*sin(6*a+.037*t)+1.53*cos(9*a-.031*t)
            r+=q*(4.62*cos(3*a+.142*t)+3.6*sin(2*a+.121*t))
            pos=x+(w+r)*sin(a)
            if t>275 and pos<126:
                pos+=(126-pos)*.7*min(1,(t-275)/48)
            return Vector((s*pos,y-(h+r)*cos(a),t+q*7*sin(2*a+.102*t)))
        grid(lambda u,v:sleeve(u*tau,179+207*v),30,36,coat,True,True)
        for a in (.65,1.74):
            l([sleeve(a,t,1.3) for t in range(185,376,6)],1.34,cord,5)
        def band(u,v,d=0):
            a=u*tau
            return Vector((s*(100+13*v+(13+7*v+d)*cos(a)),-(53-8*v+d)*sin(a),228-(52-13*v)*cos(a)-8*sin(a)**2))
        grid(band,32,6,coat,True)
        for k in (.19,.88):
            l([band(i/32,k,1) for i in range(32)],1.62,thread if k>.4 else cord,5,True)
        section(side+' rolled linen cuff')
        def turn(a,v,d=0):
            q=33+2.9*cos(tau*v)+d+3.1*sin(3*a+.81*v)
            x=143+4*v+q*sin(a)
            x+=max(0,122-x)*.74
            return Vector((s*x,-8-12*v-(q+4)*cos(a),368+31*v+7.61*sin(a+.7*v)+4.27*cos(3*a+1.83*v)))
        grid(lambda u,v:turn(u*tau,v),32,9,linen,True,True)
        for v,r,c in ((0,3.8,flax),(.26,2.22,ivory),(.64,2.43,flax),(.95,2.79,linen)):
            l([turn(i*tau/32,v,1.42) for i in range(32)],r,c,6,True)
        section(side+' forearm')
        def carve(x,y,z,a,d):
            flex=exp(-((z-420)/29)**2)
            return x+1.35*flex*sin(2*a),y+2.15*flex*sin(3*a),z
        forearm=shape([(377,27,30,s*140,-11),(392,30,33,s*142,-19),
             (404,28,31,s*144,-23),(421,25,29,s*146,-31),(438,22,25,s*149,-37),
             (457,18,21,s*152,-45),(472,18,20,s*154,-48),(487,18,20,s*155,-51)],skin,30,2,mod=carve)
        for j in range(72):
            b(forearm(tau*rng.random(),rng.uniform(395,472),.32),rng.uniform(.49,1.62),'c98a60',5,3)
        section(side+' signing hand')
        hands(s,155,-51,465,skin)
        for i in range(4):
            u=-14.4+i*9.59
            def hand(v,w):
                return Vector((s*(155+.97*u-.84*w+4*sin(v*.05)-v*.08),-51+.78*u+.84*w-.11*v,465+v*1.14))
            l([hand(v,w) for v,w in [(4,-8),(14,-11),(23,-11.7),(32,-9)]],[.43,1.37,1.52,.46],'bb764f',5,k=3)
            b(hand(39,-1.6),(5.33,5.21,5.17),skin,9,6)
            b(hand(39,-5.66),1.49,'c6865c',8,5)

    section('Cross wound mist sash')
    def band(a,t,d=0):
        p=cloth(a,t+4*sin(2*a+.7)+2.1*cos(4*a),d+6.11)
        p.x-=copysign(max(0,abs(p.x)-97)*.48,p.x)
        return p
    grid(lambda u,v:band(u*tau,346+57*v),56,10,shadow,True)
    for j in range(5):
        def wrap(u,v,d=0):
            a=tau*u
            t=352+11.31*j+7.61*sin(a+1.53*j)+4*cos(2*a+2*j)+(v-.5)*17
            r=2.1+5.88*sin(pi*v)+1.65*cos(5*a+.86*j+2.21*v)
            return band(a,t,r+d)
        grid(wrap,40,4,blue if j%2 else sash,True)
        l([wrap(i/40,.27,1.24) for i in range(40)],1.57,milk,5,True)
        l([wrap(i/40,.96,1.05) for i in range(40)],1.54,shadow,5,True)
    def cross(u,v,d=0):
        return band(-1.09+1.68*u,345+38*u+18*(v-.5),d+10.43+3.4*sin(pi*v)+1.87*cos(11*u+v))
    grid(cross,30,6,sash)
    for v in (.04,.32,.94):
        l([cross(i/31,v,1.43) for i in range(32)],1.41,milk if v<.4 else blue,5)
    section('Left hip knot and woven ends')
    b((45,-87,377),(23,19,17),blue,18,10)
    for k in (-1,0,1):
        for j in range(2):
            l([(45+8*k+3*j-9*sin(t*.262),-89+(17+j*4)*cos(t*.262),377+16*sin(t*.262)+5*k) for t in range(24)],
              5.41 if j==0 else .92,sash if j==0 else milk,6,True)
    for j in range(3):
        def flag(u,v,d=0):
            w=11+10*sin(v*1.62)
            x=43+v*(47-29*j)+w*u+3*cos(5*v)
            t=386+(223-48*j)*v+14*u*v+v*v*6*cos(4*u+2*j)
            y=-92-9*j-13*sin(pi*.64*v)-3*u+3.7*cos(7*u-1.6*v)+1.61*u-d
            return Vector((x,y,t))
        grid(lambda u,v:flag(2*u-1,v),12,16,blue if j==1 else sash)
        for k in (-1,1):
            l([flag(k,i/19) for i in range(20)],1.62,shadow)
            l([flag(k*.88,i/19,1.53) for i in range(20)],1.01,thread,5)
        for v in (.65,.688,.91,.968):
            l([flag(i/11,v,1.52) for i in range(-11,12)],1.47,thread,5)
        for k in range(2):
            t=.71+.091*k
            l([flag(x,t+q*.087,1.83) for x,q in [(0,0),(.78,.5),(0,1),(-.78,.5)]],1.43,thread,5,True)
            b(flag(0,t+.041,2.),1.81,light,7,5)
        for k in range(-8,9):
            p=flag(k/8,1)
            l([p,p+Vector((.4,-1.7,7)),p+Vector((rng.uniform(-1,2),0,rng.uniform(14,22)))],[1.38,1.19,.64],thread,5)
    # Five rails run from pin to hem. The leading edge clears the elbow
    # laterally before the cloth drops behind the signing forearm.
    rails=[
        [(0,57,-76,182),(.08,107,-74,211),(.17,184,-51,249),(.26,210,-34,319),
         (.36,221,-15,395),(.48,204,21,453),(.65,226,-3,550),(.81,200,39,651),(1,227,35,753)],
        [(0,65,-40,158),(.08,139,-50,182),(.17,185,-25,237),(.26,205,5,311),
         (.36,215,13,370),(.48,211,52,448),(.65,204,36,550),(.81,218,58,681),(1,214,78,782)],
        [(0,74,2,146),(.08,143,11,166),(.17,179,26,226),(.26,193,52,303),
         (.36,189,76,362),(.48,179,93,446),(.65,187,94,546),(.81,183,116,661),(1,189,127,776)],
        [(0,71,34,152),(.08,104,61,184),(.17,141,72,231),(.26,139,81,285),
         (.36,146,91,352),(.48,147,107,427),(.65,140,123,523),(.81,143,133,630),(1,132,142,715)],
        [(0,55,52,156),(.08,48,69,181),(.17,43,89,223),(.26,37,93,274),
         (.36,32,93,330),(.48,29,111,390),(.65,20,118,481),(.81,17,131,562),(1,9,144,664)]]
    paths=[profile(p) for p in rails]
    def cape(u,v,d=0):
        points=[(k*.25,*path(v)[:3]) for k,path in enumerate(paths)]
        x,y,z,*_=profile(points)(u)
        angle=pi*.95*u+.52*v
        fold=(4.5+5*v)*sin(21*u+2.6*v)+2.41*cos(33*u-5*v)
        q=d+fold+5.88*cos(31*v-2*u)*exp(-((v-.061)/.083)**2)
        return Vector((-x-q*sin(angle),y-q*cos(angle),z+2.75*cos(14*u+6*v)))
    section('Right half mantle')
    grid(cape,36,46,mantle)
    grid(lambda u,v:cape(u,v,-4.47),36,46,reed)
    for k in (0,1):
        grid(lambda u,v:cape(k,u,-4.47*v),46,1,flax)
        grid(lambda u,v:cape(u,k,-4.47*v),36,1,flax)
        l([cape(k,i/49) for i in range(50)],2.61,thread,6)
        l([cape(i/38,k) for i in range(39)],2.16,thread,6)
    for k in (-1,1):
        l([cape(.5+.473*k,i/48,1.19) for i in range(49)],1.42,thread,5)
    l([cape(i/36,.981,1.19) for i in range(37)],1.96,thread,5)
    for j in range(2):
        l([cape(.33+j*.23+.042*sin(9*v),v,1.32) for v in (i/45 for i in range(1,45))],1.21,river,5)
    section('Mantle gold laurel')
    for j in (0,1):
        def face(u,v,d=0):
            return cape(1-u if j else u,v,1.94+d)
        def centre(v):
            return (.127 if j else .088)+.019*sin(11*v)
        l([face(centre(t),t) for t in (i/48 for i in range(2,47))],1.66,thread,5)
        for i in range(12):
            t=.927-.071*i
            for k in (-1,1):
                leaf(face,(centre(t),t),(centre(t)+(.078 if j else .048)*k,t-.059),(.022 if j else .016,.009*k))
    for j in range(9):
        u=.928-.093*j
        leaf(lambda u,v,d:cape(u,v,1.86+d),(u,.963),(u-.099,.924),(-.012,.013))
    section('Sun wheel pin')
    l([(-57,-57,184),(-57,-82,184)],[6.36,5.51],gold,10)
    b((-57,-81,184),(20,9,17),gold,18,11,(0,.27,-.11))
    b((-57,-87,184),(16,4,13),oxblood,18,9,(0,.27,-.11))
    for j in range(8):
        a=j*tau/8
        l([(-57+r*sin(a),-92,184+r*.89*cos(a)) for r in (2,7,12)],[.85,3.52,.62],light,6)
    b((-57,-95,184),4.09,thread,9,6)
    l([(-57+17*sin(i*tau/28),-89,184+14*cos(i*tau/28)) for i in range(28)],1.16,light,6,True)
