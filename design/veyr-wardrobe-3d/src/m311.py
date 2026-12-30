"""311 · In the Rope Workshop. Four individually modelled Wingfolk membranes."""
from form import *

U = 1.74/919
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
    rng=random.Random(311)
    skin=mat('Warm chestnut','975431',.0,.56)
    copper='bb4714'; orange='e17124'; braid='913815'; silk='f39344'; seam='a74717'
    base='514d4d'; stone='605b57'; charcoal='373236'; knee='342d30'; dark='292125'
    leather='493329'; cognac='674733'; saddle='865c3a'; soles='33251e'
    lace='bc9058'; hemp='bd8650'; straw='d8aa6d'; flax='eac68b'; twine='94602f'
    gold=mat('Spun gold','f6b960',.57,.35)
    bronze=mat('Aged brass','b37a3f',.57,.38)
    rim=mat('Polished buckle','db9d56',.63,.32)
    def stitch(ps,c,r=.78,step=9):
        for a,bp in zip(ps,ps[1:]):
            a,bp=Vector(a),Vector(bp)
            n=max(1,round((bp-a).length/step))
            for i in range(n):
                link(xyz(a.lerp(bp,(i+.16)/n)),xyz(a.lerp(bp,(i+.69)/n)),r*U,r*U,c,4)
    def strap(ps,w,h,c,edge=None,sew=None,out=(0,-1,0)):
        rows=[]
        for i,p in enumerate(ps):
            d=(Vector(ps[min(i+1,len(ps)-1)])-Vector(ps[max(0,i-1)])).normalized()
            v=d.cross(Vector(out)).normalized(); normal=v.cross(d)
            rows.append([Vector(p)+w*x*v*.5+h*y*normal*.5 for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        f=[]; k=len(rows)-1
        for i in range(k):
            for j in range(4):
                a=4*i+j; m=4*i+(j+1)%4; f.append((a,m,m+4,a+4))
        f.extend([(0,1,2,3),tuple(range(4*k,4*k+4))])
        mesh([xyz(v) for row in rows for v in row],f,c,False)
        for t in (0,1):
            if edge: l([row[t+2] for row in rows],1.2,edge,5)
            if sew: stitch([row[t+2].lerp(row[3-t],.14) for row in rows],sew,.74)
    def pin(p,r,c=gold): b(p,(r,.45*r,r),c,10,6)
    def portrait():
        def off(p): return (p[0]*.94,p[1]*.94,p[2]-16)
        def b0(p,r,*args): b(off(p),r,*args)
        def l0(ps,r,*args): l([off(q) for q in ps],r,*args)
        def grid0(fn,*args): grid(lambda u,v:off(fn(u,v)),*args)
        # Keep the sculpting coordinates local to the related Wingfolk facial study.
        section('Neck and face')
        shape([(98,27,25,0,4),(125,25,26,0,2),(138,24,24,0,1),(154,25,23,0,0),(176,30,31,0,0),(187,39,33,0,0)],skin,26,mod=lambda x,y,z,a,d:off((x,y,z)))
        face_rows=[(30,15,28,0,2),(39,29,41,0,2),(52,38,47,0,1),(67,42,49,0,0),
             (78,42,50,0,-1),(86,41.5,50,0,-1),(94,41,50,0,-1),
             (101,40.5,49,0,-2),(108,39,48,0,-3),(115,36.5,47,0,-4),
             (122,33.5,43,0,-7),(130,28.5,37,0,-12),(136,21,30,0,-18),
             (140,13,22,0,-23),(142,5,9,0,-29),(142.7,1,3,0,-28)]
        def sculpture(x,y,z,a,d):
            X=abs(x)
            def hill(u,v,w,h):
                return exp(-((X-u)/w)**2-((z-v)/h)**2)
            relief=(3.1*hill(19,80,14,5)-2.9*hill(17,89,10,6)+
                    4.7*hill(24,100,11,8)+1.7*hill(19,108,9,7)+
                    7*hill(0,95,5.9,14)+7.5*hill(0,103,6.5,5.3)+
                    8.1*hill(7,104,4.4,3.4)+1.45*hill(0,106,2,4)+
                    2*hill(6,114,10,4)+2.36*hill(0,120,14,5)+
                    2.45*hill(0,133,12,6)+.45*hill(1.7,111,1.5,4)-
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
        lip=mat('Vermilion','7c332a',0,.47)
        lower=mat('Soft coral','ae5643',0,.43)
        cocoa=mat('Coffee','4c231b',0,.53)
        iris=mat('Hazel','6d361a',0,.42)
        pupil=mat('Darkest brown','1e1212',0,.47)
        white=mat('Pearl','f4dfc4',0,.28)
        pollen=mat('Pollen','fff0c1',.09,.45)
        for s in (-1,1):
            b0((41*s,-1,97),(9.5,7.8,14),skin,13,9,(.14,0,.4*s))
            b0((44*s,-6,97),(5,3.5,9),ear,10,6,(.09,0,.43*s))
            l0([(s*(41+6*sin(i*.3)),-9,97+9*cos(i*.3)) for i in range(14)],1.8,skin,6)
            b0((42*s,-7,109),2.65,gold,9,6)
            l0([face(x*s,z,d) for x,z,d in [(3.2,106.2,1),(5,105.5,1.65),(7,105.5,1.23),(8.15,106.5,.51)]],
              [.24,.76,.81,.21],cocoa,6,False,2)
        section('Eyes and pollen dots')
        for s in (-1,1):
            def brow(x,z,d): return face(x*s,z,d)
            l0([brow(x,z,1.05) for x,z in [(6.5,81.6),(10,79.7),(16,76.8),(21.5,76.4),(26.5,78.5),(30,81)]],
              [.45,2,2.32,1.95,1.11,.14],cocoa,8,False,3)
            def lens(u,v,d=0):
                w=sin(u*pi)**.77
                x=7+20*u
                z=91.6-2.6*u+(v-.57)*8.35*w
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
            for i in range(32):
                x=rng.uniform(20,36)
                z=rng.uniform(96,102.2)-.024*(x-24)**2
                if i>=15: x,z=rng.uniform(22,34),rng.uniform(54,77)
                b0(brow(x,z,.58),rng.uniform(.43,1.17),pollen,6,3)
        section('Smile')
        def lips(u,v,top):
            x=(u-.5)*34
            n=abs(x/17)
            z=118-3*n**2
            w=(sin(pi*u))**.76
            dz=-(3.2+1.17*exp(-((n-.30)/.17)**2)) if top else 4.55
            return face(x,z+dz*v*w,.61+w*(1.55*sin(v*pi)+1.98*(1-v)))
        for top in (True,False): grid0(lambda u,v:lips(u,v,top),24,5,lip if top else lower)
        l0([lips(i/22,0,True) for i in range(23)],[.21+.53*sin(pi*i/22) for i in range(23)],cocoa,6)
        for s in (-1,1):
            l0([face(x*s,z,.6) for x,z in [(12.5,117),(15.75,114.3),(17.36,114.64)]],[.22,.75,.19],lid,6,False,3)
    portrait()
    section('Silver locks')
    frost='cbbdac'; silver='aa9f95'; soot='66544d'; moon='f2dac0'; ash='8a796c'
    b((0,18,59),(44,46,46),soot,24,14)
    b((0,0,38),(37,40,24),ash,21,13)
    b((0,34,72),(43,38,43),ash,26,15)
    # Locks run from staggered roots to individually tapered tips.
    def lock(points,w,c,bead=None):
        rr=[w*(.91+.1*sin(t*4.38)) for t in range(len(points))]
        rr[0]*=.76; rr[-1]*=.56
        l(points,rr,c,7,False,2)
        b(points[-1],rr[-1],c,7,5)
        sheen=[]
        for i,(p,r) in enumerate(zip(points,rr)):
            n=Vector((p[0],p[1]-8,p[2]-65)).normalized()
            sheen.append(Vector(p)+r*(n*.86+Vector((.25*sin(i*3),0,.22*cos(i*2)))))
        l(sheen,[r*.16 for r in rr],moon if c==frost else frost,5,False,1)
        if bead:
            a,bp=Vector(points[bead]),Vector(points[bead+1])
            v=(bp-a).normalized()
            for h in (.28,.50):
                q=a.lerp(bp,h)
                link(xyz(q-v*1.16),xyz(q+v*1.16),U*w*1.09,U*w*1.09,bronze if h<.4 else gold,12)
    for i in range(25):
        a=.95+(tau-1.9)*i/24
        z=rng.uniform(89,118)+(1-cos(a))*4
        points=[]
        for j,(r,h) in enumerate([(9,17),(25,20),(39,29),(47,42),(54,58),(55,76),(52,z-9),(48,z)]):
            t=a+.32*(1-j/7)+rng.uniform(-.075,.075)
            points.append((r*sin(t)+rng.uniform(-2,2),9-r*1.28*cos(t),h+rng.uniform(-3,3)))
        lock(points,rng.uniform(5.2,6.6),rng.choice([ash,frost,silver,'cfbfaf']),4 if i%5==1 else None)
    for i in range(11):
        a=1.35+(tau-2.7)*i/10
        points=[(r*sin(a+.08*cos(z)),22-r*cos(a)*1.21,z) for r,z in
                [(16,21),(32,30),(44,54),(48,80),(42,101),(35,rng.uniform(110,126))]]
        lock(points,6,ash if i%2 else silver,4 if i%4==0 else None)
    for s in (-1,1):
        for j in range(5):
            k=j/4
            points=[(s*(8+10*k),-5+k*8,25),(s*(1+7*k),-24+8*k,15+2*k),
              (s*(9+14*k),-37+14*k,22-2*k),(s*(23+11*k),-37+21*k,34-5*k),
              (s*(34+10*k),-30+20*k,46-6*k),(s*(41+11*k),-20+17*k,56),
              (s*(44+11*k),-17+19*k,72+8*k)]
            if j<2 and s<0: points[-1]=(s*(41+j*4),-21,85+j*16)
            lock(points,rng.uniform(4.5,5.7),[silver,ash,frost,silver,frost][j],2 if j==2 else None)
    for j in range(4):
        lock([(8+4*j,-4+j*9,22),(10,-17+j*9,11+j*.7),(-8,-20+j*8,12),(-20,-14+j*9,27),(-33,-10+j*11,39)],5.2,frost if j%2 else silver,2 if j==2 else None)
    lock([(10,-19,20),(3,-38,24),(-12,-44,27),(-23,-40,37),(-30,-36,53),(-36,-30,65),(-35,-29,78)],5.3,frost,3)
    section('Antennae and drop earrings')
    for s in (-1,1):
        feeler=[(s*25,-34,45),(s*46,-51,28),(s*66,-65,21),(s*82,-74,24),(s*87,-78,33)]
        l(feeler,[1.9,1.26,1.05,.86,.62],bronze,7,False,5)
        b(feeler[-1],(1.7,1.65,4.1),gold,10,6,(0,-s*.3,0))
        b((s*40,-8,95),3,bronze,12,7)
        l([(s*40,-9,94),(s*40,-16,101),(s*40,-19,110)],.92,gold,6)
        b((s*40,-16,104),2.16,gold,8,5)
        l([(s*(40+3.6*sin(i*tau/20)),-19+.7*cos(i*tau/20),120+12*cos(i*tau/20)) for i in range(20)],1.26,bronze,6,True)
        b((s*40,-19,120),(1.6,1.6,8),gold,10,6)
    l([(-33,-18,56),(-63,-34,55),(-82,-57,66),(-94,-66,83)],[1.5,1.1,.8,.58],bronze,6,False,5)
    b((-95,-66,84),(1.85,1.65,4.46),gold,9,6,(0,.47,0))
    section('Torso')
    body=[(138,22,22,0,2),(148,30,27,0,2),(158,47,34,0,2),(165,67,39,0,1),
          (177,82,45,0,1),(190,81,48,0,0),(208,75,54,0,-1),(223,73,58,0,-1),
          (239,71,59,0,-1),(255,67,56,0,1),(277,61,51,0,0),(296,57,47,0,0),
          (312,54,47,0,1),(327,57,49,0,1),(341,62,54,0,2),(361,70,62,0,4),(382,73,65,0,5)]
    def anatomy(x,y,t,a,d):
        xa=abs(x)
        def hill(u,v,w,h): return exp(-((xa-u)/w)**2-((t-v)/h)**2)
        relief=(31*hill(33,230,30,35)+6*hill(30,242,22,24)+
                3*hill(6,310,17,33)+2.4*hill(28,303,18,25)-3*hill(0,337,3,5)+
                1.8*hill(31,168,24,3))*max(0,cos(a))**.35
        return x,y-relief,t
    torso=shape(body,skin,54,2,mod=anatomy)
    b((0,-52,337),(2.2,1.25,3.2),'6c3523',10,6)
    for s in (-1,1):
        section(('Right' if s<0 else 'Left')+' arm and hand')
        shape([(166,5,10,67*s,1),(170,17,21,71*s,1),(180,25,30,75*s,1),
               (198,29,33,78*s,1),(214,29,32,79*s,1),(229,25,28,81*s,1),
               (252,22,25,87*s,1),(269,21,25,91*s,1),(290,18,21,96*s,3),
               (305,17,20,99*s,4),(318,19,21,103*s,4),(340,21,22,111*s,1),
               (357,20,21,117*s,-2),(380,17,17,124*s,-6),(408,14,15,133*s,-12),
               (429,11,13,139*s,-18),(447,11,13,142*s,-23),(458,13,14,142*s,-25)],skin,28,2)
        hands(s,142,-25,451,skin)
    section('Wrap blouse')
    # Both sides follow the same sculpt as the skin, allowing an open armhole.
    line=profile([(149,1.09,1.52),(161,.79,1.24),(180,.56,.95),(200,.46,.99),
          (226,.27,1.16),(243,.14,1.58),(259,.005,1.61),(278,-.02,1.57),(295,.24,1.51)])
    for s in (-1,1):
        def front(u,v,add=0):
            t=149+v*146
            lo,hi,*_=line(t); a=lo+u*(hi-lo)
            pleat=(1.4+1.6*sin(pi*u))*sin(13*u+.13*t)*exp(-((t-261)/29)**2)
            x,y,z=torso(s*a,t)
            h=3.5+pleat+add
            return (x+s*h*sin(a),y-h*cos(a)-1.4,z-13*max(0,(v-.83)/.17)**2*(1-u))
        grid(front,18,37,copper)
        for u in (0,1):
            l([front(u,i/37,.7) for i in range(38)],2.1,braid,7)
            l([front(.055 if not u else .945,i/37,.85) for i in range(38)],.92,orange,6)
        for v in (0,1): l([front(i/18,v,1) for i in range(19)],1.85,seam,7)
        for k in range(3):
            ps=[front(i/14,.79+(i/14-.1)*(k-1)*.12,1.1) for i in range(15)]
            l(ps,[.4+1.95*sin(i*pi/14) for i in range(15)],seam if k%2 else orange,7)
        def back(u,v,add=0):
            t=149+v*146
            a=pi-u*(1.46-.61*exp(-((t-179)/43)**2))
            if t<169: a-=u*(169-t)*.033
            x,y,z=torso(s*a,t)
            h=3.8+add+1.4*sin(14*u+.17*t)*exp(-((t-275)/15)**2)
            return (x+s*h*sin(a),y-h*cos(a),z)
        grid(back,18,32,copper)
        l([back(1,i/32,1) for i in range(33)],2.2,braid,7)
        for v in (0,1): l([back(i/18,v,1) for i in range(19)],1.9,seam,7)
        # Strap over the crest of the shoulder joins the two facings.
        strap([(s*44,-35,178),(s*40,-27,160),(s*32,-13,149),(s*31,0,145),(s*35,14,150),(s*41,29,164),(s*49,34,179)],
              16,4,copper,seam,orange,(0,0,-1))
        section('Side lacing')
        for k in range(3):
            t=258+17*k; x=66-4*k
            for y in (-10,12):
                b((s*x,y,t),(2.6,5.2,5.2),bronze,10,6)
                b((s*(x+1.7),y,t),(1.5,3.6,3.6),leather,10,6)
            l([(s*x,-10,t),(s*(x+4),-5,t+1),(s*(x+3),5,t+3),(s*x,12,t+4)],1.5,flax,6,False,3)
        section('Wrap blouse')
    section('Front knot and ties')
    b((0,-75,264),(11,12,10),seam,15,9)
    b((0,-83,265),(6,7,10),orange,14,9,(0,.28,0))
    for s in (-1,1):
        def tie(u,v):
            w=10*sin(pi*v)**.57+3*(1-v)
            return (s*(5+14*v+w*(u*2-1)),-79+11*v-4*sin(v*6+u*2),267+57*v-7*sin(pi*v)*u)
        grid(tie,7,15,copper)
        for u in (0,1): l([tie(u,i/12) for i in range(13)],1.15,seam,5)
        l([tie(.48,i/12) for i in range(13)],.85,orange,5)
    section('Slate work trousers')
    hips=shape([(337,66,56,0,2),(351,73,61,0,3),(373,82,69,0,6),(399,94,77,0,10),
        (431,101,82,0,11),(468,102,83,0,12),(495,92,76,0,10),(516,68,65,0,7),
        (535,46,46,0,4),(545,18,16,0,5)],base,40,2,
        mod=lambda x,y,t,a,d:(x,y,t+(28*max(0,cos(a))**3+6*max(0,sin(a)**2))*max(0,(411-t)/74)))
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' trouser leg')
        pantrows=[(393,35,49,s*45,3,1),(427,47,63,46*s,8,2.1),(460,52,70,48*s,9,3.8),
            (490,54,75,s*51,6,3.5),(528,56,76,s*54,4,3.7),(560,56,74,s*55,2,3.2),
            (591,58,67,s*58,0,2.8),(622,61,68,s*61,-1,3.2),(647,56,67,s*61,-3,4.7),
            (668,46,57,s*59,-3,4.2),(686,48,54,s*60,-2,4.5),(703,55,61,s*61,2,6),
            (720,54,57,s*62,2,4.5),(740,50,53,s*61,0,5.1),(759,46,46,s*59,1,6.1),
            (774,36,38,s*56,1,5),(788,25,29,s*55,1,3.8),(808,20,24,s*55,1,1.1)]
        def fold(x,y,t,a,d):
            k=exp(-((t-709)/96)**2)
            v=(4.5*sin(3*a-.073*t)+3.6*sin(5*a+.061*t)+2*cos(9*a-.13*t))*k
            return x+sin(a)*v,y-cos(a)*v,t+k*(6*cos(3*a+t*.064)+7*sin(2*a-t*.078))
        leg=shape(pantrows,stone,32,2,7,fold)
        ps=[leg(s*1.52,t,1.6) for t in range(415,790,8)]
        l(ps,1.23,charcoal,6)
        stitch(ps,cognac,.67)
        for a in (.73,2.11):
            l([leg(s*a,t,1.5) for t in range(433,621,9)],1.2,base,6)
        def panel(u,v):
            t=601+101*v+5*(u*2-1)**2*(1-2*v)
            w=.49+.46*sin(pi*v)**.6
            return leg(s*(.055+w*(2*u-1)),t,3.5)
        grid(panel,12,17,knee)
        for k in (0,1):
            for ps in [[panel(k,j/18) for j in range(19)],[panel(j/18,k) for j in range(19)]]:
                l(ps,1.7,dark,6)
                stitch([Vector(p)+Vector((0,-1.7,0)) for p in ps],lace,.94,10)
        section(side+' scuffed boot')
        bootrows=[(782,29,30,s*55,1,.65),(786,30,31,s*55,1,.6),(794,27,30,s*55,0,1.7),
            (805,27,29,s*55,0,2),(814,23,26,s*55,0,1.7),(826,21,24,s*55,0,2.2),
            (835,24,28,s*55,-2,2),(844,21,24,s*55,-2,1.8),(854,24,26,s*55,-3,2),
            (864,22,25,s*55,-4,1.7),(875,24,28,s*55,-4,1.8),(885,25,31,s*55,-5,1.4),
            (898,26,34,s*55,-6,1)]
        def wrinkle(x,y,t,a,d):
            v=sin(3*a-t*.135)+sin(2*a+t*.24)
            r=exp(-((t-842)/55)**2)
            return x+sin(a)*v*1.65*r,y-cos(a)*v*1.65*r,t+4*v*r
        boot=shape(bootrows,leather,28,2,6,wrinkle)
        for z,r,c in [(784,2.2,saddle),(799,1.4,cognac),(804,1.1,dark)]: loop(boot,z,r,c,1,30)
        ps=[boot(s*1.44,z,1.5) for z in range(784,896,4)]
        l(ps,1.26,cognac,6)
        stitch(ps,lace,.73)
        def foot(x,y,z): return (s*(55+x-.117*y),y+.116*x,z)
        rows=[(-103,3,904,913,925),(-100,15,897,912,925),(-94,23,890,912,925),(-84,27,885,911,925),
             (-62,29,884,911,925),(-45,27,877,909,922),(-29,25,864,904,916),(-18,24,863,902,913),
             (0,24,871,904,916),(18,24,878,906,917),(26,16,886,907,917),(29,5,893,908,918)]
        def sole(y,w,t,m,h):
            return [foot(x*w,y,z) for x,z in [(-1,m),(-1.04,h-3),(-1,h),(1,h),(1.04,h-3),(1,m)]]
        for j in range(len(rows)-1):
            q=[sole(*row) for row in rows[j:j+2]]
            skinmesh(q[0]+q[1],[(k,(k+1)%6,(k+1)%6+6,k+6) for k in range(6)]+([(5,4,3,2,1,0)] if j==0 else [])+([(6,7,8,9,10,11)] if j==len(rows)-2 else []),soles)
        for j in (-1,1):
            ps=[foot(j*w,y,m+1) for y,w,t,m,h in rows]
            l(ps,2.2,saddle,6,False,2)
            stitch(ps,lace,.73)
        for y,w in [(-4,22),(10,22),(19,20)]:
            box(xyz(foot(0,y,916)),(w*U*2,15*U,20*U),leather,U*2,(0,0,s*.117))
        def upper(u,v):
            j=min(len(rows)-2,int(v*(len(rows)-1)))
            g=v*(len(rows)-1)-j
            y,w,t,m,h=[a+(bp-a)*g for a,bp in zip(rows[j],rows[j+1])]
            a=tau*u
            return foot(w*sin(a),y,m-(m-t)*max(0,cos(a))**.81+min(0,cos(a))*2)
        grid(upper,26,22,leather,True,True)
        for k in (-1,1):
            ps=[foot(x*k,y,z) for x,y,z in [(21,18,899),(23,11,890),(24,-6,878),(22,-22,886),(25,-30,901)]]
            l(ps,1.1,cognac,6,False,3)
        for v in (.35,.46):
            l([upper((i/24-.5)*.49,v) for i in range(25)],1.23,cognac,6)
    section('Saddle reinforcement')
    for s in (-1,1):
        def patch(u,v):
            x=(82+6*sin(pi*v))*u
            t=425+121*v-21*u*u*v
            y=99-30*u*u-24*v*v+13*v*u
            return x*s,y,t
        grid(patch,14,18,knee)
        for k in (0,1):
            ps=[patch(i/18,k) for i in range(19)]
            l(ps,1.6,dark,6)
            stitch([Vector(q)+Vector((0,1.8,0)) for q in ps],lace,.78)
        grid(lambda u,v:(s*(88-23*v),patch(1,u)[1]-29*v,patch(1,u)[2]),16,4,knee)
        grid(lambda u,v:(patch(u,1)[0],patch(u,1)[1]-29*v,patch(u,1)[2]-9*v),16,4,knee)
    section('Load bearing harness')
    def belt(a,t):
        return hips(a,337+29*t,3)
    grid(lambda u,v:belt(u*tau,v),64,4,charcoal,True)
    for k in (0,.5,1): l([belt(a*tau/56,k) for a in range(56)],1.55,saddle if k!=.5 else dark,7,True)
    for s in (-1,1):
        strap([(s*53,-44,357),(s*45,-55,384),(s*30,-66,406),(s*15,-72,431),(0,-74,455)],13,5,leather,dark,saddle)
        strap([(s*34,67,349),(s*26,76,371),(s*14,81,397),(0,91,428)],13,5,leather,dark,saddle,(0,1,0))
    strap([(0,-60,374),(0,-68,404),(0,-73,446),(0,-68,488)],13,6,knee,leather,saddle)
    strap([(0,62,343),(0,91,404),(0,101,432),(0,98,471),(0,89,512)],12,6,knee,leather,saddle,(0,1,0))
    for y,z in [(-68,382),(-79,452),(-74,479),(99,426)]: pin((0,y,z),4,bronze)
    section('Hip rings and line coils')
    for s in (-1,1):
        strap([(s*39,-44,357),(s*47,-55,374),(s*51,-60,393)],12,7,leather,dark,lace)
        p=Vector((s*53,-60,389)); u=Vector((s*.78,.64,0)); v=Vector((0,0,1))
        l([p+u*13*sin(i*tau/26)+v*14*cos(i*tau/26) for i in range(26)],2.8,bronze,8,True)
        # Each line is a twisted pair in a catenary between the belt and hip ring.
        def line(t,k):
            f=sin(pi*t)
            a=.65+t*1.59
            return Vector((s*(91+(18+3*k)*f**.65)*sin(a),7-(85+8*f)*cos(a),
                           404-11*t+(43+34*k)*f**.8))
        for k in range(3):
            ps=[line(j/29,k) for j in range(30)]
            l(ps,4.4,hemp,8)
            for i in range(78):
                t=i/78; p=line(t,k)
                a=(line((i+1)/78,k)-line(max(0,(i-1)/78),k)).normalized()
                u=a.cross(Vector((s*1,-.28,0))).normalized(); v=u.cross(a)
                if i==0: ply=[]
                q=tau*t*(19+k*6)
                ply.append(p+3.8*(u*sin(q)+v*cos(q)))
            l(ply,1.51,straw,4)
        for i in range(3):
            l([(s*(58+8*cos(j*tau/14)),-65+7*sin(j*tau/14),404+4*i) for j in range(14)],2.1,twine if i==1 else hemp,6,True)
        b((s*70,58,389),(9,9,16),leather,10,6)
        for i in range(2):
            l([(s*(71+8*cos(j*tau/14)),59+7*sin(j*tau/14),394+4*i) for j in range(14)],2.1,hemp,6,True)
    section('Wing sockets')
    nectar=mat('Clear amber membrane','ffd69d',.03,.31,.23)
    pearl=mat('Opalescent membrane','fdd4ae',.05,.41,.19)
    amber=mat('Amber crossveins','d58a36',.23,.43)
    tawny=mat('Chitin edging','a85a32',.27,.37)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section('Wing sockets')
        b((25*s,47,190),(11,11,22),leather,15,10)
        b((25*s,54,190),(7,7,18),dark,12,8)
        l([((25+10*sin(i*tau/24))*s,55,190+19*cos(i*tau/24)) for i in range(24)],2.3,bronze,7,True)
        for k in (0,1):
            section(side+(' inner wing' if k else ' outer wing'))
            def wing(u,v):
                h=sin(pi*v)
                w=(34 if k else 31)*h**.77*(.53+.99*v)+2.4*(1-v)+.37
                x=25+(68 if k else 96)*v+(.5 if k else 12)*h
                y=54+(88 if k else 118)*v+(20 if k else 34)*h+3*(1-k)
                t=185+v*(395 if k else 397)
                return s*(x+w*u),y+w*(.23*(1-u*u)-.28*u),t-7*u*h
            grid(lambda u,v:wing(2*u-1,v),8,34,pearl if k else nectar)
            for h in (-1,1):
                l([wing(h,i/36) for i in range(37)],[2.5-i*.049 for i in range(37)],tawny,6)
            def vein(x,v):
                offset=.082*sin(v*9.7+x*.56) if abs(x)<.97 else 0
                return wing(x+offset,v)
            channels=[-1,-.60,-.18,.27,.68,1]
            for a in channels[1:-1]:
                l([vein(a,i/28) for i in range(29)],[1.68-.042*i for i in range(29)],amber,4)
            for i,(lo,hi) in enumerate(zip(channels,channels[1:])):
                for j in range(2,12):
                    t=(j+.45*(i%2)+rng.uniform(-.13,.14))/13
                    dv=.036 if i>=2 else -.034
                    p=vein(lo,t); q=vein(hi,t+dv)
                    l([p,wing((lo+hi)*.5,t+dv*.3),q],.67,amber,4)
