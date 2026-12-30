"""322 · At the Noonday Well. Stormkin, Tavara.
Wingfolk facial planes, boot last and chitin study adapted from 312.
Coordinates follow the elevation. The front is negative Y.
"""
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
def leaf(f,x,y,xx,yy,r,c,h=1.6,sway=0):
    """A domed stitch with a raised central vein, tapering at both ends."""
    dx=xx-x
    dy=yy-y
    a=max(.001,hypot(dx,dy))
    vx,vy=-dy/a,dx/a
    pp=[f(x,y,.4), f(xx,yy,.35)]
    ff=[]
    for j in range(1,5):
        t=j/5
        w=sin(pi*t)**.86
        X,Y=x+dx*t+vx*sway*w,y+dy*t+vy*sway*w
        for sign,d in [(-1,0),(0,h),(1,0),(0,-.8)]:
            pp.append(f(X+sign*r*w*vx,Y+sign*r*w*vy,.55+d*w))
        for i in range(4):
            i0=2+4*(j-1)+i
            i1=i0+1 if i<3 else i0-3
            ff.append((0,i1,i0) if j==1 else (i0-4,i1-4,i1,i0))
            if j==4: ff.append((i0,i1,1))
    skinmesh(pp,ff,c)
def hands(sign,x,y,t,skin,nails):
    """The back of the hand faces diagonally out, with a relaxed thumb."""
    s=sign
    def hand(u,v,w=0):
        return (s*(x+.72*u-.69*w+3*sin(v*.05)-max(0,v-41)*.163),y+.69*u+.72*w-.11*v,t+v)
    b(hand(0,22), (19,12,26),skin,14,9,(-.08,0,s*.77))
    l([hand(0,-12),hand(0,1),hand(0,16),hand(0,26)],[14,15.7,15,14],skin,12)
    for i,dl in enumerate((41,47,44,36)):
        u=-13+i*8.8
        h=34+i*.6
        w=(5.36,5.21,4.91,4.5)[i]
        p=[hand(u*.9,h-7),hand(u,h+5),hand(u*1.1,h+dl*.5,1.2),hand(u*1.13-1.6,h+dl*.81,5),hand(u*1.12-2,h+dl,10.5)]
        l(p,[w*1.12,w,w*.94,w*.87,.75*w],skin,8,False,2)
        b(p[-1],w*.75,skin,8,5)
        b(hand(u*1.12-2,h+dl-3,5.79),(w*.63,1.15,3.98),nails,8,5,(.63,0,s*.77))
        l([hand(u*.91,h-2,-4.32),hand(u*.75,h-11,-9),hand(u*.48,h-18,-8.97)],
          [1.71,1.25,.18],skin,6,False,2)
    p=[hand(-8,9,1),hand(-16,21,3),hand(-21,32,8),hand(-22,45,11)]
    l(p,[8.3,7,5.5,4.55],skin,9,False,3)
    b(p[-1],4.5,skin,8,6)


def build():
    rng=random.Random(322)
    skin=mat('Fired umber','945030',.0,.56)
    copper='bb4714'; orange='e17124'; braid='913815'; silk='f39344'; seam='a74717'
    base='ad7236'; stone='c29559'; charcoal='49362e'; knee='4c382a'; dark='292125'
    leather='573526'; cognac='703f26'; saddle='865c3a'; soles='33251e'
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

    green=mat('Orchard velour','303c2a',0,.84)
    moss=mat('Moss selvage','4d512e',0,.79)
    binding='b48842'; inner='262f20'
    rust='9a3521'; flame='cb502c'; vermilion='dd6633'
    umber='421e13'; curls='a53a11'; ginger='ca551b'

    def portrait():
        def off(p): return (p[0]*.995,p[1]*1.015,p[2]*1.01+5)
        def b0(p,r,*args): b(off(p),r,*args)
        def l0(ps,r,*args): l([off(q) for q in ps],r,*args)
        def grid0(fn,*args): grid(lambda u,v:off(fn(u,v)),*args)
        # Keep the sculpting coordinates local to the related Wingfolk facial study.
        section('Neck and face')
        shape([(98,27,25,0,4),(125,25,26,0,2),(138,29,30,0,1),(154,30,32,0,0),(176,34,36,0,0),(198,49,43,0,0)],skin,26,mod=lambda x,y,z,a,d:off((x,y,z)))
        face_rows=[(30,15,28,0,2),(39,29,41,0,2),(52,38,47,0,1),(67,42,49,0,0),
             (78,42,50,0,-1),(86,41.5,50,0,-1),(94,41,50,0,-1),
             (101,40.5,49,0,-2),(108,39,48,0,-3),(115,36.5,47,0,-4),
             (122,33.5,43,0,-7),(130,34,39,0,-12),(136,28.5,33,0,-18),
             (140,19,23,0,-23),(142,5,9,0,-29),(142.7,1,3,0,-28)]
        def sculpture(x,y,z,a,d):
            X=abs(x)
            def hill(u,v,w,h):
                return exp(-((X-u)/w)**2-((z-v)/h)**2)
            relief=(6.5*hill(19,80,14,5)-2.9*hill(17,89,10,6)+
                    6.1*hill(24,100,11,8)+-1.1*hill(19,108,9,7)+
                    7*hill(0,95,5.9,14)+9.0*hill(0,103,6.5,5.3)+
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
        ear=mat('Warm blush','542718')
        lid=mat('Rose shadow','883d28')
        lip=mat('Vermilion','572018',0,.47)
        lower=mat('Soft coral','965139',0,.43)
        cocoa=mat('Coffee','4c231b',0,.53)
        iris=mat('Hazel','532b1a',0,.42)
        pupil=mat('Darkest brown','1e1212',0,.47)
        white=mat('Pearl','f4dfc4',0,.28)
        pollen=mat('Rust pollen','d48b59',.09,.45)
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
            for i in range(21):
                x=rng.uniform(8,36)
                z=rng.uniform(94,103)-.023*(x-24)**2
                if i>=16:x,z=rng.uniform(21,35),rng.uniform(56,79)

                b0(brow(x,z,.71),rng.uniform(.31,1.1),pollen if i%5 else copper,5,3)
            for path in [[(11,83),(16,81),(24,82)],[(20,96),(26,96),(32,95)],[(6,75),(12,74),(21,73)]]:
                l0([brow(x,z,.61) for x,z in path],[.19,.47,.12],ear,5,False,2)
        section('Mouth')
        def lips(u,v,top):
            x=(u-.5)*34
            n=abs(x/17)
            z=119+.46*n**2
            w=(sin(pi*u))**.76
            dz=-(2.3+1.06*exp(-((n-.30)/.17)**2)) if top else 3.78
            return face(x,z+dz*v*w,.61+w*(1.55*sin(v*pi)+1.98*(1-v)))
        for top in (True,False): grid0(lambda u,v:lips(u,v,top),24,5,lip if top else lower)
        l0([lips(i/22,0,True) for i in range(23)],[.21+.53*sin(pi*i/22) for i in range(23)],cocoa,6)

        section('Ginger beard and hoops')
        for s in (-1,1):
            l0([face(s*x,z,1.35) for x,z in [(0,111),(5,112),(12,113),(17,116),(21,122)]],[2.5,3.8,3.6,2.4,.4],umber,8,False,3)
            l0([face(s*x,z,1.2) for x,z in [(13,108),(18,111),(22,119),(21,124)]],[.22,.74,.5,.1],'692e1b',6,False,3)
            l0([(s*(41+4.4*cos(a)),-5+6*cos(a),119+9*sin(a)) for a in [tau*i/28 for i in range(28)]],2.42,gold,9,True)
            b0((s*41,-5,110),3,rim)
        for i in range(-4,5):
            p=Vector(face(1.48*i,130+abs(i)*.78,1.8))
            l0([p,p+Vector((.29*i,-1,5)),p+Vector((.64*i,-1,12)),p+Vector((.46*i,1.3,18-abs(i)))],[.8,3.45,3.84,.78],rng.choice([ginger,curls,umber]),7,False,2)
    portrait()
    section('Cropped curls')
    b((0,35,93),(43,29,39),curls,22,12)
    for j in range(8):
        for i in range(25):
            a=.57+(tau-1.14)*(i+.5*(j%2))/24
            z=54+9*j-13*cos(a)
            if z>95 and cos(a)>-.27:continue
            if z>80 and cos(a)>.58:continue
            x=(42+3*sin(j*.77))*sin(a)
            y=4-53*cos(a)
            q=rng.uniform(4.5,7.8)
            b((x,y,z),(q,q,q*1.18),rng.choice([curls,ginger,'88310f']),7,5)
            if i%2==0:
                l([(x+4*cos(k)*cos(a)+4*sin(a),y+4*cos(k)*sin(a)-4*cos(a),z+4*sin(k)) for k in range(7)],1.26,ginger,5)
    for i in range(-4,5):
        b((i*5.2,-50+i*i*.49,62+1.6*sin(i)),(6,5,7),curls if i%2 else ginger,8,5)
    section('Wind-curled brim')
    # Tilt the entire hat with a slight asymmetric sweep at the upturned tips.
    def brim(a,t,d=0):
        notch=22*exp(-((acos(cos(a))-.995)/.246)**2)*max(0,1-t*3)
        x=(42+notch+t*66)*sin(a)
        y=5-(52+t*64)*cos(a)
        return (x,y,72+.41*y+7*sin(3*a+.3)-27*t**4*sin(a)**6+6*t*t+d)
    grid(lambda u,v:brim(tau*u,v,-2),68,12,'73512b',True)
    grid(lambda u,v:brim(tau*u,v,2),68,12,'422b19',True)
    l([brim(i*tau/84,1) for i in range(84)],3.7,'986333',7,True)
    l([brim(i*tau/84,.94,-2.16) for i in range(84)],1.01,hemp,6,True)
    section('Pinched felt crown')
    def tilt(x,y,t,a,d):
        return (x,y,t+.38*y+3*sin(3*a+.3))
    crown=shape([(15,15,19,0,4,.9),(17,23,26,0,4,1.7),(27,29,36,0,5,2.7),(43,33,45,0,5,2.5),
           (52,38,47,0,4,1.4),(65,42,52,0,5,1.9),(73,45,54,0,5,1)],'6c4a26',36,2,5,tilt)
    section('Madder hat cord')
    for j in range(3):
        l([crown(a,54+5*j+3.5*sin(a+j),2-3.8*exp(-((acos(cos(a))-1.06)/.20)**2)) for a in [tau*i/48 for i in range(48)]],3.7,(rust,flame,rust)[j],7,True)
    section('Pollen feelers')
    for s in (-1,1):
        for j,(x,z) in enumerate([(74,13),(96,26),(74,41)]):
            path=[(s*43,-22,69),(s*45,-25,43+4*j),(s*58,-34,25+7*j),
                  (s*(x-13),-32,z-5),(s*x,-30,z+2*s)]
            l(path,[1.15,.84,.71,.64,.53],copper,6,k=4)
            b(path[-1],(2,2,2.8),gold,9,6)
    section('Sternum and abdomen')
    def torso(x,y,t,a,d):
        X=abs(x)
        def hill(u,z,w,h):return exp(-((X-u)/w)**2-((t-z)/h)**2)
        pec=(15.5*hill(38,235,37,29)+10.8*hill(35,250,27,13)-
             3.7*hill(0,241,4,38)+4.6*hill(29,198,29,5)-
             3.9*hill(22,265,24,4))
        belly=sum(9*hill(18,z,15,14) for z in (281,312,341))
        side=8*hill(49,321,22,38)+5*hill(15,370,38,21)
        navel=-5*hill(0,349,5,2.4)
        return x,y-(pec+belly+side+navel)*max(0,cos(a))**.45,t
    chest=shape([(158,25,29),(173,40,37),(188,78,43),(202,93,55),(218,99,59),(236,93,61),(257,88,61),
           (269,84,59),(281,80,56),(295,77,54),(310,75,53),(324,71,52),(340,70,53),
           (350,69,55),(366,70,56),(382,74,57),(409,78,58)],skin,64,3,mod=torso)
    l([chest(i*.032,349+abs(i)*.48,.9) for i in range(-3,4)],[.2,.72,1.2,1.42,1.2,.72,.2],umber,6)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' arm')
        def muscle(x,y,z,a,d):
            flex=exp(-((z-287)/31)**2)
            palm=exp(-((z-379)/42)**2)
            return x+sin(a)*(4*flex+3.4*palm),y-cos(a)*(6*flex+3.8*palm),z
        arm=shape([(197,11,18,91*s,1),(206,23,27,92*s,1),(227,30,37,95*s,0),(247,29,36,98*s,2),
                 (262,24,29,108*s,5),(279,23,27,119*s,7),(302,22,26,126*s,7),(320,21,24,129*s,6),
                 (332,18,22,131*s,4),(346,22,23,134*s,-1),(371,23,24,137*s,-8),(395,20,23,140*s,-15),
                 (421,17,19,146*s,-21),(446,13,16,152*s,-27),(460,13,15,156*s,-31),(477,13,15,157*s,-35)],skin,28,2,mod=muscle)
        for a,t in [(.42,334),(-.39,364)]:
            l([arm(s*(a+.2*sin(i*.36)),t+6*i,.18) for i in range(13)],[1.22*sin((i+.3)*pi/13)**.51 for i in range(13)],'a55d3b',5)
        section(side+' hand')
        hands(s,157,-34,473,skin,'b26b4c')
    section('Gathered saddle seat')
    hips=shape([(369,64,51,0,2),(376,68,56,0,3),(401,81,65,0,5),(436,89,71,0,6),
                (469,95,72,0,7),(502,88,67,0,7),(541,65,54,0,4),(566,26,30,0,3),
                (581,14,18,0,3)],stone,36,2)
    for a in (0,.16,-.16,pi):
        path=[hips(a,t,1.21) for t in range(369,566,8)]
        l(path,1.14,base)
        stitch(path,saddle,.78)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' ochre flight trousers')
        pantrows=[(383,29,44,s*41,2,1.2),(412,41,57,s*46,7,2.4),(455,50,68,s*49,8,2.8),
            (499,54,70,s*52,5,3.5),(538,57,70,s*55,5,4.4),(583,60,67,s*61,2,5),
            (609,57,68,s*66,1,6.1),(628,58,68,s*67,0,5.9),(645,62,70,s*66,-1,6.4),
            (665,54,67,s*64,-2,7.1),(676,49,62,s*61,-1,6.2),(692,46,56,s*60,2,5),
            (704,29,35,s*59,1,3.1),(718,25,30,s*62,1,2.8)]
        def fold(x,y,t,a,d):
            k=exp(-((t-650)/67)**2)
            v=(7.7*sin(3*a-.057*t)+5.5*sin(5*a+.061*t)+2.5*cos(9*a-.13*t))*k
            return x+sin(a)*v,y-cos(a)*v,t+k*(10*cos(3*a+t*.064)+8*sin(2*a-t*.078))
        leg=shape(pantrows,stone,36,2,8,fold)
        for a in (1.48,2.41):
            path=[leg(s*a,t,.87) for t in range(401,696,8)]
            l(path,1.36,base,6)
            stitch(path,straw,.72,12)
        section(side+' tall boot and turned cuff')
        bootrows=[(699,36,40,s*64,1,.65),(708,37,42,s*64,0,1.2),(720,35,38,s*64,1,1.5),
             (739,33,36,s*64,1,1.3),(751,28,30,s*64,1,1.2),(774,24,26,s*64,0,1.3),
             (794,19,22,s*64,0,1.1),(805,21,24,s*64,0,.7),(822,20,22,s*64,0,1),
             (844,21,24,s*64,-2,.8),(854,24,26,s*64,-3,.9),
             (864,22,25,s*64,-4,1.7),(875,24,28,s*64,-4,1.8),(885,25,31,s*64,-5,1.4),
             (898,26,34,s*64,-6,1)]
        boot=shape(bootrows,leather,24,2,6)
        for a in (0,1.58):
            path=[boot(s*a,z,1.27) for z in range(696,886,12)]
            l(path,1.36,saddle,5)
            stitch(path,hemp,.83)
        for z,r,c in [(699,2.51,cognac),(751,1.41,dark),(814,2.48,cognac),(822,2.57,dark)]:
            loop(boot,z,r,c,1.7,30)

        def cuff(u,v):
            a=tau*u
            return boot(s*a,707+30*v-7*cos(a)+6*sin(a*2+v),3)
        grid(cuff,32,4,cognac,True)
        for v in (0,1):
            l([cuff(i/32,v) for i in range(32)],2.3,saddle,6,True)
        for k in (-1,1):
            path=[boot(s*a,718+7*a*k,4) for a in [i*.1 for i in range(-15,16)]]
            l(path,1.38,saddle,5)
        def foot(x,y,z): return (s*(64+x-.179*y),y+.116*x,z)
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

    section('Broad belt')
    belt=shape([(363,72,64,0,0),(367,81,69,0,0),(386,84,72,0,1),(404,88,75,0,2),(414,89,75,0,2)],leather)
    for t in (368,406):
        loop(belt,t,1.9,saddle,1.2)
        stitch([belt(i*tau/48,t+(4 if t==368 else -4),1.2) for i in range(49)],hemp,.69)
    section('Chased sun oval')
    b((0,-75,390),(39,10,29),bronze,32,12)
    for q,r in [(1,2.57),(.89,1.16)]:
        l([(37*q*cos(a),-80-2*(1-q),390+26*q*sin(a)) for a in [tau*i/48 for i in range(48)]],r,gold,7,True)
    def chase(x,y,d):return (x,-75-10*sqrt(max(.02,1-(x/39)**2-(y/29)**2))-d,390+y)
    for s in (-1,1):
        for j in range(3):
            leaf(chase,1*s,15-j*6,s*(18+4*j),-13+7*j,3.5,gold,2.1,-s*6)
        l([chase(s*x,y,1.2) for x,y in [(0,-19),(6,-13),(4,-3),(0,14)]],1.45,gold,6,k=3)
    b((0,-85,373),3.6,gold)

    # Each side is sampled as one lined overcoat pattern. Armholes and flight
    # slits are cut right through both layers and sewn along every open edge.
    dimensions=profile([(157,49,46),(164,48,46),(175,56,48),(183,76,51),
                       (191,96,60),(204,107,69),(218,111,72),(237,104,78),(258,98,75),
                       (278,91,70),(298,86,69),(317,83,67),(346,83,68),(365,91,78),
                       (390,98,84),(419,107,91),(467,118,99),(512,129,109),
                       (550,135,111),(605,145,111),(665,149,112)])
    def slit(t):
        return min(.314,max(0,(t-414)*.00123))
    front=profile([(157,39),(177,34),(193,37),(234,42),(277,44),(317,48),(365,55),(410,62),(507,68),(665,72)])
    def facing(t):
        return asin(front(t)[0]/dimensions(t)[0])
    def layout(t):
        arm=.125+.544*max(0,1-((t-237)/48)**2)**.52
        root=.052+.065*sqrt(max(0,1-((t-215)/22)**2))
        return [facing(t),pi/2-arm,pi/2+arm,2.68-root,2.68+root,pi-.003-slit(t)]
    def cut(a,t,d=0):
        rx,ry=dimensions(t)[:2]
        drop=max(0,(t-430)/235)
        # Keep the long back points and collapse the front into a curved lip.
        rear=max(0,cos(a-2.22))
        z=t-drop*(159-107*rear**2-10*max(0,sin(a-.7)))
        rx,ry=dimensions(z)[:2]
        y=2-ry*cos(a)
        flounce=1.6*sin(a*8-t*.023)+drop*2.7*sin(a*12+t*.012)
        chest=exp(-((z-239)/35)**2)
        return Vector((s*(rx+d+flounce)*sin(a),y-(d+flounce+19*chest*max(0,cos(a)))*cos(a),z))
    def petal(f,x,y,r):
        for j,(dx,dy,w) in enumerate([(-.9,-.35,.17),(.94,-.6,.18),(-.6,.63,.18),(.86,.43,.22),
                       (-.41,-1,.27),(.17,-1.06,.27),(-.13,-.78,.16)]):
            leaf(f,x,y,x+dx*r,y+dy*r,r*w,(flame,rust,vermilion)[j%3],2.42,r*.185*(-1)**j)
            l([f(x,y,2.1),f(x+dx*r*.42,y+dy*r*.42,2),f(x+dx*r*.89,y+dy*r*.89,.87)],[.69,.75,.22],vermilion,4)
        b(f(x,y,1.8),r*.127,gold,9,6)
    def runner(f,r,stops,n):
        def drift(z):return 5*sin(z*.069)
        l([f(drift(i*n/38),i*n/38,1.38) for i in range(39)],1.35,binding,5)
        for i in range(7,n-3,13):
            if min(abs(i-h) for h in stops)<r*.7:continue
            k=1 if (i//13)%2 else -1
            leaf(f,drift(i),i,drift(i)+k*11,i-14,2.27,binding,1.4,-3*k)
        for z in stops:petal(f,drift(z),z,r)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' split vest')
        ts=[157,164,173,179,184,189,193,198,203,210,217,225,230,237,245,254,265,272,279,285,
            292,300,314,330,346,361,371,383,398,413,420,436,452,469,482,499,517,540,552,570,590,616,640,665]
        steps=[8,7,5,4,6]
        def angles(t):
            r=layout(t)
            return [r[i]+j*(r[i+1]-r[i])/n for i,n in enumerate(steps) for j in range(n)]+[r[5]]
        w=sum(steps)+1
        verts=[]; faces=[]; cols=[]
        # Share vertices at the ends of the openings. Bind any unmatched edge.
        ids={}; rim_edges={}
        def idof(q,k):
            if (q,k) not in ids:
                j,i=divmod(q,w)
                ids[q,k]=len(verts)
                verts.append(cut(angles(ts[j])[i],ts[j],-3*k))
            return ids[q,k]
        for j,t in enumerate(ts[:-1]):
            for i in range(w-1):
                if (189<=t<285 and 8<=i<15) or (193<=t<237 and 20<=i<24):continue
                q=j*w+i
                face=[q,q+1,q+1+w,q+w]
                faces.extend([tuple(idof(k,0) for k in face),tuple(idof(k,1) for k in reversed(face))])
                cols.extend([green,inner])
                for a,c in zip(face,face[1:]+face[:1]):
                    if (c,a) in rim_edges:del rim_edges[c,a]
                    else:rim_edges[a,c]=True
        for a,c in rim_edges:
            faces.append((idof(a,0),idof(c,0),idof(c,1),idof(a,1)))
            cols.append(binding)
        skinmesh(verts,faces,cols)
        section(side+' bound edges')
        for q in (0,-1):
            l([cut(layout(t)[q],t) for t in ts],2.16 if q==0 else 1.53,binding if q==0 else inner,6)
        for t in (157,665):
            l([cut(a,t) for a in angles(t)],2.14,binding,6)
        for j in (1,3):
            use=[t for t in ts if (189<=t<=285 if j==1 else 193<=t<=237)]
            path=[cut(layout(t)[j],t) for t in use]+[cut(layout(t)[j+1],t) for t in reversed(use)]
            l(path,2.33 if j==1 else 2.85,binding if j==1 else bronze,7,True)
        section(side+' front lilies')
        runner(lambda x,z,d:cut(facing(195+z)+.185+x/115,195+z,d),15,[27],102)
        section(side+' saddle lilies')
        def floral(x,z,d):
            t=276+z
            return cut(pi-slit(t)-.29-x/dimensions(t)[0],t,d-.09)
        runner(floral,22,[43,154],375)
        l([cut(layout(t)[5]-.04,t,1.33) for t in range(420,664,6)],1.23,binding,6)
        section(side+' side fastenings')
        for j,t in enumerate((302,338,376,412,469,515,564)):
            def closure(u,v,d=0):
                return cut(1.05+(.8 if j<4 else .61)*u,t+v*5.1+(u-.5)*(3 if j<4 else -15),3+d)
            grid(lambda u,v:closure(u,v*2-1),12,2,saddle)
            for k in (-1,1):
                l([closure(i/12,k,.5) for i in range(13)],1.27,binding,5)
            for k in (0,1):
                p=closure(k,0,1.4)
                b(p,(6,7.8,7.85),bronze,11,7)
                b(p+Vector((s*4,-1 if k==0 else 1,0)),(3.54,5.46,5.46),gold,10,6)
        l([cut(1.05,t,1.2) for t in range(296,566,8)],1.54,binding)
        for i in range(15):
            z=309+16*i
            leaf(lambda x,y,d:cut(1.05+x/100,y,d),0,z+9,(-1)**i*8,z-5,1.74,binding,1.5,2)
    # Amber veins and fine recurved subdivisions follow each cambered sheet.
    clear=mat('Clear amber cuticle','f9dfb6',.055,.33,.19)
    honey=mat('Honey border','efb05d',.045,.34,.31)
    lightvein=mat('Gold cross vein','e8a353',.14,.36)
    tawny=mat('Chitin edging','b86531',.2,.35)
    for s,side in [(-1,'Right'),(1,'Left')]:

        for j in (0,1):
            section(side+' wing hinges')
            ox=44+10*j
            oy=75+13*j
            ot=217-16*j
            l([(s*ox,46,ot),(s*ox,65,ot),(s*ox,oy,ot+1)],[7.2,5.55,3.98],saddle,10)
            l([((ox+6*sin(i*tau/24))*s,oy-1,ot+8*cos(i*tau/24)) for i in range(24)],1.75,bronze,6,True)
            section(side+(' lesser wing' if j else ' long wing'))
            def wing(u,v):
                h=max(0,sin(v*pi))**.69
                w=(23 if j else 34.2)*h*(.68+.72*v)+1.85*(1-v)+.48
                x=ox+(29 if j else 87)*v+(8 if j else 20)*h+w*u
                progress=max(0,(-16+318*v)/427) if j else v
                rise=max(0,sin(pi*progress))**.69
                guide=44+87*progress+20*rise
                origin=73+59*progress+25*rise
                y=origin+(.11*(1-u*u))*w-.64*(x-guide)+(20.5 if j else 0)
                z=ot+v*(318 if j else 427)-7*u*h
                return Vector((s*x,y,z))
            grid(lambda u,v:wing(2*u-1,v),10,36,lambda u,v:honey if u<.1 or u>.9 else clear)
            for k in (-1,1):
                l([wing(k,i/38) for i in range(39)],[2.1-i*.039 for i in range(39)],tawny,6)
            def vein(x,v):
                return wing(x+(.067*sin(v*9.7+x*.56) if abs(x)<.97 else 0),v)
            channels=[-1,-.60,-.18,.27,.68,1]
            for a in channels[1:-1]:
                l([vein(a,i/31) for i in range(32)],[1.37-.031*i for i in range(32)],lightvein,5)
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
