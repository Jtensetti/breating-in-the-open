"""312 · The Glacier Pilot. Field equipment clears four cambered wings."""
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
    rng=random.Random(312)
    skin=mat('Sunburnt amber','cc855b',.0,.56)
    copper='bb4714'; orange='e17124'; braid='913815'; silk='f39344'; seam='a74717'
    base='ad7236'; stone='d39a53'; charcoal='49362e'; knee='4c382a'; dark='292125'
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
        def off(p): return (p[0]*.929,p[1]*.957,p[2]*.95-15)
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
            relief=(5.4*hill(19,80,14,5)-2.9*hill(17,89,10,6)+
                    6.1*hill(24,100,11,8)+-1.1*hill(19,108,9,7)+
                    7*hill(0,95,5.9,14)+8.4*hill(0,103,6.5,5.3)+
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
              [1.74,2.8,3.54,2.96,2.03,.14],cocoa,8,False,3)
            def lens(u,v,d=0):
                w=sin(u*pi)**.77
                x=7+20*u
                z=91.6-1.6*u+(v-.57)*6.42*w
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
            for i in range(46):
                x=rng.uniform(8,36)
                z=rng.uniform(94,103)-.023*(x-24)**2
                if i>=27:x,z=rng.uniform(21,35),rng.uniform(56,79)
                if i>=39:x,z=rng.uniform(10,30),rng.uniform(89,96)
                b0(brow(x,z,.71),rng.uniform(.53,1.7),pollen if i%5 else copper,5,3)
            for path in [[(11,83),(16,81),(24,82)],[(20,96),(26,96),(32,95)],[(6,75),(12,74),(21,73)]]:
                l0([brow(x,z,.61) for x,z in path],[.19,.47,.12],ear,5,False,2)
        section('Smile')
        def lips(u,v,top):
            x=(u-.5)*34
            n=abs(x/17)
            z=119-1.24*n**2
            w=(sin(pi*u))**.76
            dz=-(2.3+1.06*exp(-((n-.30)/.17)**2)) if top else 3.78
            return face(x,z+dz*v*w,.61+w*(1.55*sin(v*pi)+1.98*(1-v)))
        for top in (True,False): grid0(lambda u,v:lips(u,v,top),24,5,lip if top else lower)
        l0([lips(i/22,0,True) for i in range(23)],[.21+.53*sin(pi*i/22) for i in range(23)],cocoa,6)
        for s in (-1,1):
            l0([face(x*s,z,.6) for x,z in [(12.5,117),(15.75,114.3),(17.36,114.64)]],[.22,.75,.19],lid,6,False,3)
    portrait()
    section('Windswept copper hair')
    flame,brick,ash,light='b1461c','8d3217','652217','d66b34'
    red=mat('Weatherproof madder','a13621',0,.76)
    welt,hem,lining,clay='843021','672116','62281f','bc4b2d'
    ochre=mat('Gold webbing','dc9125',.04,.72)
    cream='f4d7a2'; maroon='8c361f'; tan='b78048'
    b((0,11,45),(41,47,33),brick,20,12)
    b((1,32,63),(43,38,38),ash,20,11)
    shape([(11,9,24,0,2),(18,26,34,0,2),(29,36,47,0,4),(40,38,38,0,19),
           (60,41,31,0,29),(81,39,26,0,31),(104,32,21,0,28),(113,16,11,0,23)],brick,28,2)
    def lock(path,w,c):
        f=[w*(.8+.2*sin(i*.88)) for i in range(len(path))]
        f[-1]=.18;f[-2]*=.61
        l(path,f,c,6,k=2)
        for k in (-1,):
            shine=[]
            for j,(x,y,z) in enumerate(path):
                d=Vector((x,y-7,z-63)).normalized()
                shine.append(Vector((x,y,z))+f[j]*(d*.89+Vector((.21*k,.06,-.17))))
            l(shine,[r*.128 for r in f],light if k<0 else flame,4,k=2)
    for s in (-1,1):
        for j in range(10):
            q=j/9
            lock([(s*(5+19*q),-36+16*q,37+24*q),(s*(19+15*q),-40+12*q,35+27*q),
                  (s*(33+5*q),-27+6*q,36+35*q),(s*(44+3*q),-3,46+27*q),
                  (s*(49-12*q),20,41+43*q),(s*(53-16*q),42,53+39*q),
                  (s*(55-24*q),62,48+63*q),(s*(43-5*q),76+13*sin(5*q),40+66*q)],
                  rng.uniform(4.5,7.9),rng.choice([flame,brick,ash]))
        for j in range(6):
            q=j/5
            lock([(s*29,7,67+6*j),(s*36,22,71+6*j),(s*32,42,76+6*j),
                  (s*31,55,80+6*j),(s*26,65,75+6*j),(s*17,72,78+6*j)],7,rng.choice([brick,ash]))
    for j in range(11):
        q=j/10
        lock([(-17+37*q,-41,40),(-7+33*q,-46,35),(6+26*q,-38,26),
              (13+18*q,-22,19+6*sin(8*q)),(-9+36*q,-8,15+6*sin(5*q)),(-24+43*q,21,23+5*q),
              (-26+55*q,52,36),(-29+65*q,75,35+8*sin(j)),(-35+63*q,81,22+10*sin(j))],
             rng.uniform(4.5,7.3),rng.choice([brick,flame,'9f3615']))
    for j in range(11):
        q=j/10
        lock([(-36+64*q,24,29+12*cos(3*q)),(-28+59*q,49,44+9*sin(7*q)),
              (-22+54*q,66,58+11*sin(6*q)),(-19+45*q,71,79+5*sin(5*q)),
              (-20+40*q,62,92+5*cos(8*q)),(-23+39*q,44,106+7*sin(6*q))],
             6.14,brick if j%2 else flame)
    section('Sensory antennae')
    for s in (-1,1):
        for j,(x,y,z) in enumerate([(78,99,19),(91,106,38),(91,91,57),(76,77,79)]):
            p=[(s*32,14,54),(s*(39+2*j),40,45+5*j),(s*(52+3*j),63,29+9*j),
               (s*(64+3*j),y-13,17+11*j),(s*x,y,z+3*s)]
            l(p,[1.52,1.21,.93,.84,.72],braid,6,k=4)
            b(p[-1],(1.86,1.83,2.2),copper,9,6)
            b(Vector(p[-1])+Vector((s*.62,-1,.21)),1.02,gold,7,4)

    def buckle(p,w,h,r=1.77,c=bronze):
        x,y,z=p
        l([(x+w*u,y,z+h*v) for u,v in [(-.39,-.5),(.39,-.5),(.5,-.4),(.5,.4),(.39,.5),(-.39,.5),(-.5,.4),(-.5,-.4)]],r,c,7,True)
        l([(x-.5*w,y-1,z),(x,y-2,z)],r*.72,c)
    section('Dark saddle seat')
    hips=shape([(353,59,46,0,2),(376,68,56,0,3),(401,81,65,0,5),(436,89,71,0,6),
                (469,95,72,0,7),(502,88,67,0,7),(541,65,54,0,4),(566,26,30,0,3),
                (581,14,18,0,3)],knee,36,2)
    for a in (0,.16,-.16,pi):
        path=[hips(a,t,1.21) for t in range(369,566,8)]
        l(path,1.41,dark)
        stitch(path,saddle,.78)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' ochre flight trousers')
        pantrows=[(383,29,44,s*41,2,1.2),(412,41,57,s*46,7,2.4),(455,50,68,s*49,8,2.8),
            (499,54,70,s*52,5,3.5),(538,57,70,s*55,5,4.4),(583,60,67,s*61,2,5),
            (609,68,72,s*66,1,6.1),(628,68,72,s*67,0,5.9),(645,62,70,s*66,-1,6.4),
            (665,65,69,s*64,-2,7.1),(676,57,63,s*61,-1,6.2),(692,46,56,s*60,2,5),
            (704,29,35,s*59,1,3.1),(718,25,30,s*58,1,2.8)]
        def fold(x,y,t,a,d):
            k=exp(-((t-650)/67)**2)
            v=(5.4*sin(3*a-.057*t)+3.6*sin(5*a+.061*t)+2*cos(9*a-.13*t))*k
            return x+sin(a)*v,y-cos(a)*v,t+k*(6*cos(3*a+t*.064)+7*sin(2*a-t*.078))
        leg=shape(pantrows,stone,36,2,8,fold)
        for a in (.37,1.52,2.38):
            path=[leg(s*a,t,.87) for t in range(401,696,8)]
            l(path,1.36,base,6)
            stitch(path,straw,.72,12)
        # Contrast seat wraps around the inner thigh, meeting at the fly.
        def reinforcement(u,v,d=0):
            t=402+183*v
            a=-pi/2+(1.78-1.09*v*v)*(u*2-1)
            return Vector(leg(s*a,t,2.2+d))
        grid(reinforcement,18,19,knee)
        for k in (0,1):
            l([reinforcement(k,i/19,1) for i in range(20)],1.97,cognac,6)
            stitch([reinforcement(k*.95+.025,i/19,1.5) for i in range(20)],hemp,.86)
        if s<0:
            section('Right thigh cargo pocket')
            def pocket(u,v,d=0):
                return Vector(leg(s*(.636+.56*u),487+90*v-4*u,8+d+5*sin(pi*v)))
            grid(lambda u,v:pocket(u*2-1,v),16,12,stone)
            for k in (-1,1):
                grid(lambda u,v:pocket(k,u,-17*v),14,1,base)
                l([pocket(k,j/12) for j in range(13)],2.2,base)
                stitch([pocket(k*.91,j/12,1.21) for j in range(13)],flax,.87)
            for k in (0,1):
                grid(lambda u,v:pocket(u*2-1,k,-17*v),14,1,base)
                l([pocket(i/9,k) for i in range(-9,10)],2.2,base)
            def flap(u,v):return pocket(u,-.033+(.38-.052*u*u)*v,3.5+3*v)
            grid(lambda u,v:flap(2*u-1,v),16,6,'e0a763')
            for v in (0,1):l([flap(j/9,v) for j in range(-9,10)],2.18,saddle)
            stitch([flap(j/9,.87) for j in range(-9,10)],flax,.85)
            b(flap(0,.62),5.08,bronze,11,6)
        section(side+' tall boot and crossed straps')
        bootrows=[(693,32,35,s*60,1,.65),(702,34,38,s*60,0,1.2),(715,31,32,s*60,1,1.5),
             (733,30,32,s*60,1,1.3),(751,28,30,s*60,1,1.2),(774,24,26,s*60,0,1.3),
             (794,19,22,s*60,0,1.1),(805,21,24,s*60,0,.7),(822,20,22,s*60,0,1),
             (844,21,24,s*60,-2,.8),(854,24,26,s*60,-3,.9),
             (864,22,25,s*60,-4,1.7),(875,24,28,s*60,-4,1.8),(885,25,31,s*60,-5,1.4),
             (898,26,34,s*60,-6,1)]
        boot=shape(bootrows,leather,24,2,6)
        for a in (0,1.58):
            path=[boot(s*a,z,1.27) for z in range(696,886,12)]
            l(path,1.36,saddle,5)
            stitch(path,hemp,.83)
        for z,r,c in [(699,2.51,cognac),(751,1.41,dark),(814,2.48,cognac),(822,2.57,dark)]:
            loop(boot,z,r,c,1.7,30)
        for z,h in [(722,14),(795,10),(848,17)]:
            def wrap(u,v,d=0):
                a=tau*u
                return boot(s*a,z+12*sin(a+.06*z)+h*(v-.5),d+5)
            grid(wrap,24,2,cognac,True)
            for k in (0,1):l([wrap(i/24,k) for i in range(24)],1.59,saddle,5,True)
            def bb(u,v):return Vector(wrap(.14+.086*u,v*1.35-.17,3.8))
            l([bb(u,v) for u,v in [(-1,0),(1,0),(1,1),(-1,1)]],1.86,bronze,7,True)
            b(bb(0,.5),2.52,rim,8,5)
        def foot(x,y,z): return (s*(60+x-.117*y),y+.116*x,z)
        rows=[(-113,3,904,913,925),(-108,15,897,912,925),(-101,23,890,912,925),(-93,29,885,911,925),
             (-70,31,884,911,925),(-45,27,877,909,922),(-29,25,864,904,916),(-18,24,863,902,913),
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
        grid(upper,24,14,leather,True,True)
        for k in (-1,1):
            ps=[foot(x*k,y,z) for x,y,z in [(21,18,899),(23,11,890),(24,-6,878),(22,-22,886),(25,-30,901)]]
            l(ps,1.1,cognac,6,False,3)
        for v in (.35,.46):
            l([upper((i/24-.5)*.49,v) for i in range(25)],1.23,cognac,6)
        for y in (-44,-60,-78,-94):
            box(xyz(foot(0,y,925)),(43*U,9*U,4*U),soles,U*1.12,(0,0,s*.14))
        path=[foot(x,y,z) for x,y,z in [(-23,-17,873),(-19,-29,861),(0,-35,856),(19,-29,861),(23,-17,873)]]
        strap(path,13,5,cognac,saddle,None,(0,-.8,-.4))

    section('Diamond quilted flight coat')
    guide=profile([(149,32,31,0,2),(158,59,46,0,1),(173,96,55,0,2),(184,99,59,0,1),
          (207,92,64,0,-1),(239,85,69,0,-5),(264,77,64,0,-2),(284,70,58,0,-1),
          (310,65,56,0,0),(341,64,54,0,1),(368,69,59,0,3),
          (391,78,66,0,3),(410,86,74,0,4),(437,95,82,0,6)])
    def puff(u,v):
        return abs(sin(pi*(u+v))*sin(pi*(u-v)))**.68
    def shell(a,t,d=0):
        w,h,x,y,_=guide(t)
        r=d+5.4*puff(a*10/tau,(t-161)/54)
        r+=2.8*sin(9*a+.06*t)*max(0,(t-354)/83)+1.4*cos(5*a-.11*t)
        hem=max(0,(t-357)/80)**1.39
        z=t-hem*(31*sin(a)**2+36*max(0,-cos(a))**2.5)
        return Vector((x+(w+r)*sin(a),y-(h+r)*cos(a),z))
    def split(t):
        return .011+.106*max(0,(t-384)/53)
    def coat(u,v,d=0):
        t=149+288*v
        a=split(t)
        return shell(a+u*(tau-2*a),t,d)
    grid(coat,72,48,red)
    grid(lambda u,v:coat(u,.72+.28*v,-6),42,8,lining)
    grid(lambda u,v:coat(u,1,-6*v),84,1,hem)
    l([coat(i/90,1) for i in range(91)],3.3,hem)
    stitch([coat(i/72,.979,1.3) for i in range(73)],hemp,.88,10)
    for k in (0,1):
        path=[coat(k,i/49) for i in range(50)]
        l(path,3.35,hem)
        stitch([coat(.008+.984*k,i/49,1.47) for i in range(50)],clay,.93)
        grid(lambda u,v:coat(k,.71+.29*u,-6*v),18,1,hem)
    # Piping follows the quilt channels rather than crossing their padded centres.
    for sign in (-1,1):
        for i in range(10):
            path=[]
            for j in range(37):
                t=149+8*j
                a=((i+sign*(t-161)/54)*tau/10)%tau
                if a<split(t)+.038 or a>tau-split(t)-.038 or (path and (shell(a,t)-path[-1]).length>29):
                    if len(path)>1:l(path,1.12,hem,4)
                    path=[]
                else:path.append(shell(a,t,1))
            if len(path)>1:l(path,1.12,hem,4)
    for a in range(10):
        for i in range(6):
            b(shell((a+.5*(i%2))*tau/10,188+27*i,1.42),1.42,clay,5,3)
    for t in (203,233,269,382):
        b(shell(.043,t,3.3),3.7,bronze,10,5)

    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' side closures')
        for k in range(5):
            t=272+k*31
            f=lambda a,d:shell(s*a,t,d)
            a=.936
            for u in (-1,1):
                p=f(a+u*.195,3)
                b(p,(6.4,6.6,6),cognac,11,6)
                b(f(a+u*.195,6.7),4.13,bronze,10,6)
            strap([f(a+j*.06,7.1) for j in range(-4,5)],8.3,4,leather,saddle,None,(s*.75,-.66,0))
            l([f(a+u*.085,11.3)+Vector((0,0,5*v)) for u,v in
              [(-1,-1),(1,-1),(1,1),(-1,1)]],1.61,rim,6,True)
        section(side+' padded sleeve')
        sleeve=profile([(170,8,11,85,1),(181,21,24,90,1),(202,25,30,95,0),
            (224,23,29,100,0),(237,19,25,102,0),(255,24,29,104,1),
            (274,21,25,107,2),(292,20,24,109,3),(309,25,29,115,3),
            (320,22,25,118,2),(331,28,30,122,1),(345,25,28,125,-1),
            (360,28,31,131,-4),(377,25,28,136,-9),(393,21,24,140,-15),
            (415,20,23,144,-20),(438,17,18,147,-25)])
        def sp(a,t,d=0):
            w,h,x,y,_=sleeve(t)
            p=4.2*puff(a*4/tau,(t-172)/49)
            g=exp(-((t-319)/36)**2)
            r=d+p+g*1.6*sin(a*3+.081*t)
            return Vector((s*(x+(w+r)*sin(a)),y-(h+r)*cos(a),
                           t+4.8*g*sin(a*2+.114*t)))
        grid(lambda u,v:sp(u*tau,170+264*v),30,42,red,True,True)
        for k in (-1,1):
            for i in range(4):
                path=[]
                for j in range(37):
                    t=173+j*6.5
                    a=tau*(i+k*(t-172)/49)/4
                    path.append(sp(a,t,.91))
                l(path,1.21,hem,4)
        for a in (0,pi):
            path=[sp(a,t,1.2) for t in range(180,420,9)]
            l(path,1.44,hem,5)
        for z in (180,192):
            l([sp(i*tau/32,z,1.5) for i in range(32)],2.3,hem,6,True)
        section(side+' cuff')
        def cuff(u,v,d=0):
            a=u*tau
            q=20.8+1.6*sin(v*tau)+d
            return (s*(144+5*v+q*sin(a)),-21-5*v-(q+2)*cos(a),411+32*v+4*sin(a))
        grid(cuff,26,6,maroon,True,True)
        for t in (0,.16,.58,.88,1):
            l([cuff(i/32,t,1.18) for i in range(32)],2.32 if t in (0,1) else 1.6,hem if t in (0,.58,1) else tan,6,True)
        section(side+' hand')
        hands(s,149,-25,452,skin)
        for k in (-1,0,1):
            l([(s*(152+6*k),-33+4*k,459),(s*(155+6*k),-34+4*k,471),
               (s*(156+6*k),-36+5*k,486)],[.52,1.4,.42],'d8956e',5)

    section('Rolled storm scarf')
    for j in range(4):
        def scarf(a,t):
            w=49.5+3*j
            r=w+2.6*sin(3*a+1.7*j)+1.7*cos(7*a+j)+11*sin(t*tau)
            y=-6-2*j-(r+4)*cos(a)
            return Vector((r*sin(a),y,131+j*10+12*cos(t*tau)+
                6*sin(a+j*2)+7*cos(a)+7*sin(a*2+2*j)))
        grid(lambda u,v:scarf(u*tau,v),38,10,maroon if j%2 else red,True)
        l([scarf(i*tau/42,.24) for i in range(42)],1.86,clay,5,True)
    section('Fringed scarf end')
    def tassel(u,v,d=0):
        w=13+4*v
        x=47+9*v+w*u
        y=-80-10*sin(pi*v)+u*4+1.5*cos(9*u+3*v)-d
        return Vector((x,y,154+102*v+4*u))
    grid(lambda u,v:tassel(u*2-1,v),18,16,red)
    for k in (-1,1):l([tassel(k,i/18) for i in range(19)],2.8,hem,6)
    for k in (.84,.9,.98):
        l([tassel(i/12,k,1.6) for i in range(-12,13)],1.3,hemp,5)
    for j in range(13):
        a=tassel(j/6-1,1)
        l([a,a+Vector((1,1,11)),a+Vector((2,0,25+2*cos(j)))],[1.24,1.13,.53],tan if j%2 else flax,5)

    section('Gold flight harness')
    for s in (-1,1):
        # The load splits at the top of each socket. Only the single
        # vertical strap and ladder buckle remain between the root pairs.
        route=[(s*x,y,t) for x,y,t in [(7,-84,239),(22,-81,220),(36,-72,202),
               (47,-63,187),(59,-46,172),(64,-28,162)]]
        strap(route,18,6,ochre,twine,flax)
        strap([(s*x,y,t) for x,y,t in [(65,-31,163),(66,-15,157),
                (67,0,155),(68,17,159),(69,29,165),(67,38,172)]],
                19,7,ochre,twine,straw,(0,0,-1))
        strap([(s*x,y,t) for x,y,t in [(68,38,171),(66,47,181),(62,53,190)]],
                19,7,ochre,twine,straw,(0,1,0))
        strap([(s*x,y,t) for x,y,t in [(43,59,170),(32,64,185),
            (25,66,201),(15,70,219),(6,75,232)]],15.7,6,ochre,twine,flax,(0,1,0))
        strap([(s*x,y,t) for x,y,t in [(56,-47,177),(66,-48,192),(73,-43,218),
            (78,-38,244),(77,-24,256),(69,-9,270)]],12,5,ochre,twine,None,(.61*s,-.79,0))
        buckle((s*67,-52,193),13,10,1.58,rim)
    strap([(0,-85,233),(0,-84,247),(0,-79,265),(0,-74,286)],19,6,ochre,twine,flax)
    for y,t in [(-88,237),(76,236)]:
        path=[(x,y,t+q) for x,q in [(-12,-5),(0,-14),(12,-5),(9,9),(-9,9)]]
        l(path,2.52,ochre,6,True)
        b((0,y,t),(10.8,4.2,12.5),ochre,11,7)
        for k in (-1,1):
            stitch([(-7,y+copysign(4.5,y),t+7*k),(7,y+copysign(4.5,y),t-7*k)],cream,.86,6)
    section('Centre back webbing')
    strap([(0,69,231),(0,71,256),(0,66,280),(0,61,308),(0,59,344),(0,63,361)],
           18,6,ochre,twine,flax,(0,1,0))
    section('Central ladder buckle')
    buckle((0,69,289),23,22,2.73,rim)
    for z in (276,300):
        l([(-8,69,z),(8,69,z)],2.33,cognac,7)
    section('Chest pouch anchors')
    for s in (-1,1):
        strap([(s*24,-61,286),(s*24,-69,300),(s*24,-69,331),(s*24,-57,348)],
              11,7,saddle,cognac,None,(0,-1,0))
    section('Front pouch')
    # A continuous U-shaped wall with a rolled upper lip and an inner
    # floor, allowing the hinged lid to be moved independently of the bag.
    bagdata=profile([(277,35,13,-84),(284,37,14,-85),(306,38,16,-82.5),
             (335,37,16,-79.2),(345,34,14,-78),(357,24,10,-77),(362,8,7,-76)])
    def pouch(a,t,d=0):
        w,h,y=bagdata(t)[:3]
        q=d+1.12*sin(a*7+.053*t)*min(1,(t-277)/20)
        return Vector(((w+q)*copysign(abs(sin(a))**.61,sin(a)),
               y-(h+q)*copysign(abs(cos(a))**.61,cos(a)),t))
    for k,c in ((0,'e7c698'),(-3.3,'b68755')):
        grid(lambda u,v:pouch(u*tau,277+85*v,k),36,21,c,True)
    grid(lambda u,v:pouch(u*tau,277,-3.3*v),32,1,cream,True)
    b((0,-76,360),(13,8,3),lace,13,6)
    for k in (-1,1):
        path=[pouch(k*1.11,277+i*4,.88) for i in range(22)]
        l(path,1.86,tan,6)
        stitch([pouch(k*.92,277+i*4,1.32) for i in range(22)],cream,1,7)
    section('Pouch lid and fastening')
    lidCurve=profile([(0,-72,276),(.19,-92,273),(.33,-104,278),(.53,-102,294),(1,-100,317)])
    def lid(u,v,d=0):
        y,z=lidCurve(v)[:2]
        return Vector((u*(36-2*v+1.5*sin(pi*v)),y+6*u*u-d,z-12*u*u*v**2))
    for d,c in [(0,cream),(-4,'d4a674')]:
        grid(lambda u,v:lid(2*u-1,v,d),16,12,c)
    for k in (-1,1):
        grid(lambda u,v:lid(k,u,-4*v),14,1,tan)
        l([lid(k,i/12) for i in range(13)],2.1,hemp)
    grid(lambda u,v:lid(2*u-1,1,-4*v),16,1,tan)
    l([lid(i/12,1) for i in range(-12,13)],2.2,hemp)
    stitch([lid(i/12,.93,1) for i in range(-12,13)],tan,1,6)
    strap([(0,-103,305),(0,-104,317),(0,-99,335),(0,-92,349)],12,4,saddle,cognac,lace)
    pin((0,-106,307),3.7,rim)
    buckle((0,-108,322),14,17,1.98,rim)
    # The upper and lower sockets are individually seated in leather pads.
    # A separate, recurved field on each short wing echoes the overlapping
    # amber lobes painted inside the outlines in the rear view.
    clear=mat('Clear amber cuticle','f9dfb6',.055,.33,.23)
    honey=mat('Honey border','efb05d',.045,.34,.31)
    lightvein=mat('Gold cross vein','e8a353',.14,.36)
    tawny=mat('Chitin edging','b86531',.2,.35)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' reinforced wing apertures')
        b((s*50,51,190),(20,13,23),leather,20,10)
        l([((50+18*sin(i*tau/32))*s,57,190+20*cos(i*tau/32)) for i in range(32)],3.7,ochre,8,True)
        for j in (0,1):
            section(side+' reinforced wing apertures')
            ox=48+9*j
            oy=68+15*j
            ot=188+9*j
            l([(s*ox,53,ot),(s*ox,oy-5,ot),(s*ox,oy,ot+3)],[8.6,6.6,4.82],dark,10)
            l([((ox+6*sin(i*tau/24))*s,oy-1,ot+8*cos(i*tau/24)) for i in range(24)],1.9,bronze,6,True)
            section(side+(' lesser wing' if j else ' long wing'))
            def wing(u,v):
                h=max(0,sin(v*pi))**.73
                w=(21 if j else 34.4)*h*(.58+.91*v)+1.85*(1-v)+.48
                x=ox+(11 if j else 59)*v+(-2.2 if j else 12)*h+w*u
                progress=(9+247*v)/407 if j else v
                rise=max(0,sin(pi*progress))**.73
                # Both pairs follow the same cambered leading edge in side
                # projection. Recess the smaller vane to prevent contact.
                guide=48+59*progress+12*rise
                origin=68+46*progress+20*rise
                y=origin+(.13*(1-u*u))*w-.63*(x-guide)+(17 if j else 0)
                z=ot+v*(247 if j else 407)-5*u*h
                return Vector((s*x,y,z))
            grid(lambda u,v:wing(2*u-1,v),10,36,lambda u,v:honey if u<.1 or u>.9 else clear)
            for k in (-1,1):
                l([wing(k,i/38) for i in range(39)],[2.5-i*.049 for i in range(39)],tawny,6)
            def vein(x,v):
                return wing(x+(.067*sin(v*9.7+x*.56) if abs(x)<.97 else 0),v)
            channels=[-1,-.60,-.18,.27,.68,1]
            for a in channels[1:-1]:
                l([vein(a,i/31) for i in range(32)],[1.68-.038*i for i in range(32)],lightvein,5)
            for i,(lo,hi) in enumerate(zip(channels,channels[1:])):
                count=8 if j else 12
                for m in range(1,count+1):
                    t=(m+.37*(i%2)+rng.uniform(-.12,.12))/(count+1.44)
                    dv=(.022 if i>=2 else -.029)+rng.uniform(-.015,.015)
                    p=vein(lo,t); q=vein(hi,t+dv)
                    mid=wing((lo+hi)*.5,t+dv*.3)
                    l([p,mid,q],.73,lightvein,4)
                    if m%2==0 and m>2:
                        l([mid,vein((lo+hi)*.5+.035,t+.033),vein(hi,t+.054)],.55,lightvein,4)
            if j:
                for k in (0,1):
                    l([wing(.45-.49*sin(pi*u)+k*.38*sin(pi*u),.054+.66*u) for u in [t/32 for t in range(33)]],
                        1.14,tawny,6)
