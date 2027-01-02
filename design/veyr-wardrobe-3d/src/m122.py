"""122 · The Winter Migration. Tavara. Coordinates follow the painted elevation.
Skin and tailoring helpers adapted from 921, winter boot last from 521.
"""
from form import *

U = 1.948 / 925
def xyz(p):
    return (p[0]*U,p[1]*U,(930-p[2])*U)
def b(p,r,c,n=12,m=7,rot=None):
    if isinstance(r,(int,float)): r=(r,)*3
    ball(xyz(p),tuple(U*t for t in r),c,n,m,rot)
def l(pts,r,c,n=5,cl=False,k=1):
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
            d+=m*(1.53 if t>410 else 1)*(cos(a*folds+.006*t)+.43*sin(a*(folds-2)-.009*t)+.23*sin(a*2*folds-.02*t))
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
    rng=random.Random(122)
    skin=mat('Weathered ochre','ad5e3d',0,.6)
    gold=mat('Brushed gold','d2a15d',.61,.39)
    brass=mat('Burnished brass','966635',.62,.39)
    light=mat('Old gold thread','e8b868',.18,.56)
    thread=mat('Hide stitch','ae7650',0,.64)
    chestnut=mat('Oiled leather','543026',0,.54)
    brandy=mat('Saddle tan','764029',0,.55)
    tar=mat('Welt','271a16',0,.64)
    linen=mat('Undyed piping','e8c591',0,.77)
    ivory=mat('Ivory stitch','ffe0ab',0,.78)
    wool=mat('Winter indigo','272947',0,.87)
    blue=mat('Indigo facing','373854',0,.82)
    shade=mat('Lining','181928',0,.91)
    rust=mat('Red brocade','983724',0,.84)
    fold=mat('Sash shadows','66241f',0,.8)
    ridge=mat('Raised scroll','c75b37',0,.77)
    cream=mat('Cream fleece','f6dab1',0,.97)
    biscuit=mat('Fleece shadow','cc9864',0,.97)
    suede=mat('Winter trousers','a37e58',0,.78)
    jade=mat('Willowmere nephrite','82afa2',.13,.31)
    hairs=['3e3433','665650','897871','c7b09c','44332c']
    section('Elven jaw and neck')
    shape([(106,24,28,0,6),(136,32,34,0,4),(160,32,35,0,2),
           (176,34,36,0,0),(199,45,43,0,1)],skin,26,2)
    face_rows=[(34,12,23,0,2),(42,28,35,0,2),(55,37,43,0,1),(67,42,49,0,0),
         (78,42,48,0,-1),(86,40.5,49,0,-1),(94,40,49,0,-1),
         (101,41,49,0,-2),(108,39,48,0,-3),(115,38,47,0,-4),
         (122,36,44,0,-6),(130,32,39,0,-11),(137,24,30,0,-18),
         (144,16,20,0,-25),(146,6,9,0,-28),(147,1,3,0,-27)]
    def sculpture(x,y,z,a,d):
        X=abs(x)
        def hill(u,v,w,h):
            return exp(-((X-u)/w)**2-((z-v)/h)**2)
        relief=(4.22*hill(16,80,14,5)-3.4*hill(17,89,10,6)+
                5.53*hill(23,100,11,8)+1.7*hill(19,108,9,7)+
                10.3*hill(0,95,6.77,14)+7.5*hill(0,103,6.5,5.3)+
                9.44*hill(7.6,104,4.7,3.4)+1.45*hill(0,106,2,4)+
                2*hill(6,114,10,4)+2.36*hill(0,120,14,5)+
                2.45*hill(0,133,12,6)+.45*hill(1.7,111,1.5,4)-
                1.14*hill(14,115,3.2,3.1))
        return x,y-relief*max(0,cos(a))**.35,z+16
    head=shape(face_rows,skin,54,3,mod=sculpture)
    spec=profile(face_rows)
    def face(x,z,d=0):
        w,h,_,y,_=spec(z)
        X,Y,Z=sculpture(x,y-h*sqrt(max(0,1-(x/w)**2)),z,asin(max(-1,min(1,x/w))),d)
        return X,Y-d,Z
    ear=mat('Warm blush','89422e')
    lid=mat('Rose shadow','70331c')
    lip=mat('Vermilion','743320',0,.47)
    lower=mat('Soft coral','ad5e45',0,.43)
    cocoa=mat('Coffee','42281e',0,.53)
    iris=mat('Hazel','954f18',0,.42)
    pupil=mat('Darkest brown','1e1212',0,.47)
    white=mat('Pearl','fff1d9',0,.28)
    for s in (-1,1):
        l([face(x*s,z,d) for x,z,d in [(3.2,106.2,1),(5,105.5,1.65),(7,105.5,1.23),(8.15,106.5,.51)]],
          [.24,.76,.81,.21],cocoa,6,False,2)
    section('Cheek paint and gaze')
    for s in (-1,1):
        def brow(x,z,d): return face(x*s*.873,z,d)
        l([brow(x,z,1.05) for x,z in [(6.5,81),(10,79.7),(16,77.35),(21.5,76.4),(26.5,76.3),(30,77.6)]],
          [.86,3.57,3.92,3.13,1.85,.54],cocoa,8,False,3)
        def lens(u,v,d=0):
            w=sin(u*pi)**.77
            x=8.6+21.7*u
            z=90.1-1.6*u+(v-.57)*5.93*w
            return brow(x,z,.85+(1.42+1.24*sin(pi*v))*w+d)
        grid(lens,16,6,white)
        def disc(t,r,d):
            # The iris follows the curvature of the sculpted eye.
            u=.47+r*sin(t)*.198
            v=.485+r*cos(t)*.488
            return lens(u,v,d)
        grid(lambda u,v:disc(u*tau,.01+v,.2),17,3,iris,True)
        l([disc(i*tau/20,.98,.3) for i in range(20)],.44,cocoa,5,True)
        grid(lambda u,v:disc(u*tau,.01+v*.63,.49),15,3,pupil,True)
        b(lens(.47-.078*s,.28,.8),.97,white,8,5)
        b(lens(.47+.09*s,.65,.7),.46,white,6,4)
        l([lens(i/14,0,.45) for i in range(15)]+[brow(29.5,86.6,.68),brow(31,84.6,.41)],
            [.28+1.15*sin(i*pi/18) for i in range(15)]+[.83,.08],pupil,7)
        l([lens(i/14,1,.28) for i in range(15)], [.25+.65*sin(i*pi/15) for i in range(15)],lid,6)
        l([brow(x,z,.45) for x,z in ((9,85.8),(15,83),(20,82.5),(25,83.5),(29,85))],
           [.09,.77,.71,.55,.09],ear,6,False,3)

        for j in (0,1):
            l([face(x*s,z+j*6.43,1.56) for x,z in [(16,100),(21,98),(28,96.7),(35,97.7)]],
              [.21,1.14,1.47,.31],ivory,6,False,3)
        for j in range(3):
            l([brow(x,z+j*(x-26)*.4,.74) for x,z in ((25,91),(31,88),(37,87))],
                [.14,.59,.1],ear)
        l([brow(x,z,.83) for x,z in [(13,108),(18,113),(23,120),(25,128)]],
          [.21,.98,.69,.14],ear,5,False,3)
    section('Lips and expression lines')
    def lips(u,v,top):
        x=(u-.5)*29.7
        n=abs(x/14.85)
        z=120-.94*n**2
        w=(sin(pi*u))**.76
        dz=-(2.3+.85*exp(-((n-.30)/.17)**2)) if top else 3.61
        return face(x,z+dz*v*w,.61+w*(1.55*sin(v*pi)+1.98*(1-v)))
    for top in (True,False): grid(lambda u,v:lips(u,v,top),24,5,lip if top else lower)
    l([lips(i/22,0,True) for i in range(23)],[.21+.53*sin(pi*i/22) for i in range(23)],cocoa,6)
    for s in (-1,1):
        l([face(x*s,z,.6) for x,z in [(12.3,119),(14.4,119.3),(16.32,122.64)]],[.22,.75,.19],lid,6,False,3)

    section('Grey moustache and chin beard')
    for s in (-1,1):
        for i in range(7):
            t=i/6
            l([face(s*x,z,h) for x,z,h in [(1.26+5*t,113,1.36),(8+5*t,114+2*t,2.78),
                    (15+2*t,115+3*t,2.57),(19,119+2*t,2.77),(20,124+3*t,2)]],
                    [1.71,2.11,2.22,1.53,.1],hairs[[0,4,0,1][i%4]],6,False,3)
    for i in range(19):
        t=i/9-1
        z=170-12*t*t
        l([face(t*7,128,1),face(t*10,134,3),(t*10,-46,157),(t*9,-53,z-3),(t*6,-57-2*sin(i),z+2)],
            [1.42,3.52,3.21,2.56,.14],hairs[i%5 if i%5!=3 else 4],7,False,3)

    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' long elven ear')
        # A cupped concha blends into the wind-swept needle tip.
        cross=profile([(0,33,-6,125,9,5),(.12,40,-9,124,11,7),
              (.26,49,-7,123,9,5.5),(.48,62,1,122,5.53,4),
              (.77,82,16,121,2.6,2.1),(1,98,33,117,.31,.29)])
        def earpoint(t,a,d=0):
            x,y,z,h,w=cross(t)
            c=cos(a)
            u=sin(a)
            return Vector((s*(x+.21*w*u),y-w*c+d+3.86*max(0,c)**4*(1-t),z+h*u+.6*sin(3*a)*(1-t)))
        grid(lambda u,v:earpoint(v,u*tau),20,22,
             lambda u,v:ear if cos(tau*u)>.51 and v<.4 else skin,True,True)
        for a in (-1.19,.89):
            l([earpoint(t/24,a,-1) for t in range(25)],[2.12*(1-t/25) for t in range(25)],skin,6)
        l([earpoint(t/28,.23,-1.2) for t in range(20)],[1.84*(1-t/21) for t in range(20)],lid,5)
        b((37*s,-9,130),(4.5,4.6,6),skin,10,7)
        b((38*s,-13,132),2.73,gold,9,6)
    section('Grey mantle of hair')
    b((0,21,111),(43,38,56),hairs[0],22,13)
    for s in (-1,1):
        for j in range(8):
            t=j/7
            p=[(s*x,y,z) for x,y,z in [(3+9*t,-42,74),(21+9*t,-39,76+9*t),
                (32+6*t,-22,78+12*t),(43,1,80+18*t),
                (36+5*t,17,112),(35+5*t,32,134),(32,44,159),(16,49,175)]]
            rad=[4,6,7.44,7.61,8.35,8.73,8.16,4.9]
            l(p,rad,hairs[j%3],7,False,3)
            l([(x+s*w*.56,y-w*.47,z-w*.63) for (x,y,z),w in zip(p,rad)],
                [.25,.24,.97,1.11,1.34,1.08,.87,.23],hairs[3 if j%4==0 else 0],5,False,2)
        for j in range(3):
            l([(s*x,y+j*1.1,t) for x,y,t in [(29,-32,88),(35,-27,101),(35,-25,115),
                (34,-27,133),(31-j*2,-28,151)]],[2.13,3.06,2.47,1.84,.12],hairs[j+1],6,False,3)
    def tuft(path,r,n,colour=cream):
        for i in range(n):
            x,y,z=path((i+rng.random()*.45)/n)
            w=r*rng.uniform(.66,1.08)
            b((x+rng.uniform(-.26,.26)*r,y+rng.uniform(-.21,.21)*r,z+rng.uniform(-.33,.33)*r),
                (.88*w,w,1.31*w),colour if i%5 else biscuit,6,3,(rng.uniform(-1,1),.43*i,0))
    section('Peaked cap')
    capdata=profile([(0,4,5,57,9),(.14,14,18,51,19),(.33,24,31,42,36),
               (.56,39,45,28,54),(.79,51,56,14,75),(1,56,62,6,91)])
    def cap(a,t,h=0):
        w,d,y,z,_=capdata(t)
        return Vector(((w+h)*sin(a),y-(d+h)*cos(a),z-25*cos(a)*t**1.62))
    grid(lambda u,v:cap(u*tau,v),42,16,wool,True,True)
    for j in range(5):
        a0=tau*j/5
        for sign in (-1,1):
            path=[(.0,.93),(.18,.79),(.34,.72),(.39,.58),(.31,.52),(.18,.58),(.22,.67)]
            ps=[cap(a0+a*sign,t,1.81) for a,t in path]
            l(ps,[2.16,2.73,3.1,2.85,2.47,1.91,.56],ridge,6,False,3)
            l([cap(a0+a*sign,t,3.76) for a,t in path],.77,light,4,False,3)
        b(cap(a0,.74,2.25),3.22,gold,8,6)
    for t,col,r in [(1,fold,2.1),(.89,gold,1),(.94,rust,3.64)]:
        l([cap(tau*j/46,t,1.65) for j in range(46)],r,col,6,True)
    section('Fur rolled hat edge and crest')
    def edge(u):return cap(u*tau,1,2.43)
    l([edge(j/48) for j in range(48)],10.77,biscuit,9,True)
    tuft(edge,11.31,52,'a77c56')
    tuft(lambda u:cap(tau*u,.96,8.72),7.57,45,'cfaa7f')
    tuft(lambda u:cap(pi,u,5.36),7.25,18,'a87c59')

    def braid(points,spins,depth):
        path=profile(points)
        def plait(i,t,h=0):
            x,y,z,r,_=path(t)
            a=t*tau*spins+i*tau/3
            return (x+.56*r*sin(a),y+depth*r*(h+.33*cos(2*a)),z)
        n=int(13*spins)
        for i in range(3):
            l([plait(i,j/n) for j in range(n+1)],[path(j/n)[3]*.54 for j in range(n+1)],hairs[i],8)
            l([plait(i,j/n,.48) for j in range(n+1)],[path(j/n)[3]*.082 for j in range(n+1)],hairs[3],5)
        x,y,z,r,_=path(1)
        for h in [-10,-4,2,8,14]:
            l([(x+r*1.04*cos(tau*j/15),y+r*.83*sin(tau*j/15),z+h) for j in range(15)],1.65,gold,6,True)
        l([(x,y,z-11),(x,y,z+14)],r,brass,16)
        for i in range(7):
            a=tau*i/7
            l([(x+d*r*cos(a),y+d*r*sin(a)*.69-depth*max(0,h-14)*.23,z+h) for d,h in [(.4,6),(.98,23),(.86,41),(.45,55),(.19,78+i)]],
              [2.7,3.88,2.81,1.57,.14],hairs[i%4],6,False,2)

    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' shoulder plait')
        braid([(0,35*s,20,138,7),(.15,42*s,-27,151,9),(.26,44*s,-52,162,10),(.44,54*s,-90,195,13),
              (.62,63*s,-106,230,12),(.81,69*s,-112,266,10),(.91,70*s,-102,288,8),(1,71*s,-91,303,7)],2.98,-1)
        section(side+' rear plait')
        braid([(0,s*20,49,125,7),(.22,s*21,94,163,15),(.46,s*20,118,209,16),
              (.68,s*19,129,245,16),(.89,s*16,131,279,12),(1,s*15,114,299,8)],2.64,1)
    section('High double collar')
    neck=shape([(168,34,39),(176,41,46),(194,51,60),(218,66,79)],linen,28,1)
    for s in (-1,1):
        def collar(u,t,d=0):
            a=s*(.33*(1-t)+u*(pi-.33*(1-t)))
            return neck(a,170+42*t+5*cos(a),5.41+d)
        grid(collar,23,6,rust)
        for t in (.05,.22,.85):
            l([collar(j/26,t,.76) for j in range(27)],1.56 if t!=.22 else .8,brandy if t!=.22 else gold)
        l([collar(0,t/14,1) for t in range(15)],2.07,brass)
        for j in range(6):
            l([collar(.054*j+.063+.043*sin(i*tau/15),.53+.24*cos(i*tau/15),1.6) for i in range(15)],
               .81,light,4,True)
    section('Storm cape of cream fleece')
    def cape(u,v,d=0):
        a=.53+.19*v+(tau-1.06-.38*v)*u
        k=cos(a)
        r=48+92*v-27*v*k*k+2*sin(3*a)*v**2+13*sin(pi*v)+d
        return (r*sin(a),-(r*.791+11*v*k*k+8)*k,163+16*k+v*(74+53*k*k)+5*sin(a*4)*v)
    grid(cape,48,10,cream)
    l([cape(j/54,1) for j in range(55)],10.4,cream,8)
    l([cape(j/54,0) for j in range(55)],7.3,cream,7)
    for i in range(6):
        tuft(lambda u:cape(u,i*.193,2),10.82,24+6*i)
    for i in range(43):
        f=(i+.52)/43
        t=rng.uniform(.36,.79)
        l([cape(f+.012*sin(1.72*j),min(.96,t+.091*j),6+3.16*sin(j)) for j in range(4)],
          [1.73,3.83,2.76,.14],ivory if i%2 else cream,5,False,2)
    for s in [0,1]:
        l([cape(s,j/18) for j in range(19)],8.41,cream,8)
        tuft(lambda t:cape(s,t),8.56,14)
    section('Indigo underlap')
    coat=shape([(181,33,38),(192,51,49),(213,90,64,0,0),(230,104,75,0,-1),
       (249,107,81,0,-3),(274,106,82,0,-5),(304,99,81,0,-5),
       (338,92,77,0,-3),(359,92,77,0,-1),(372,85,76,0,0),
       (387,82,73,0,0),(408,83,74,0,1)],wool,42,2)
    # The upper storm flap passes well beyond the centre line before it
    # crosses to the neck. Each height has an independent underlayer.
    section('Diagonal overlap')
    angle=profile([(202,.47),(216,.31),(232,.07),(246,-.15),(261,-.23),
                   (295,-.33),(347,-.49),(399,-.61)])
    def lap(u,t,h=0):
        a=angle(t)[0]
        return coat(a+u*(1.41-a),t,3.36+1.2*cos(5.3*u+.02*t)+h)
    grid(lambda u,v:lap(u,202+192*v),20,35,wool)
    grid(lambda u,v:lap(.092*u,202+192*v,2),5,34,rust)
    for u,r,c in [(0,2.32,fold),(.014,1.06,light),(.079,1.04,light),(.091,1.83,fold)]:
        l([lap(u,t,3.23) for t in range(202,393,5)],r,c,5)
    for j in range(7):
        a=212+j*7.8
        l([lap(.042+.018*sin(k*tau/8),a+2.86*cos(k*tau/8),3.13) for k in range(8)],.79,gold,4,True)
    def fastening(p,stem=10.7):
        for x in (-17,17):
            l([p(x,0,-stem),p(x,0,1.56)],[2.12,2.14],brass,7)
            b(p(x,0,1.46),(6.1,3.54,6.33),brass,11,7)
            b(p(x,0,3.67),(4.33,2.56,4.44),gold,10,6)
            b(p(x,0,6),2.27,chestnut,7,5)
        l([p(x,0,5.64) for x in (-16,-10,-6,0,5,11,16)],
            [1.66,1.79,2.67,1.69,1.74,2.58,1.61],gold,7)
        for z in (-1,1):
            l([p(x,z*h,5.53) for x,h in [(-12,0),(-8,4),(-4,3),(2,0),(9,3),(15,0)]],
              1.21,light,5,False,2)
    section('Three chest frogs')
    for z in (263,305,348):
        fastening(lambda x,d,h:lap(.043+x/162,z+d,h+3.7))

    section('Turned red sash')
    def belt(a,t,h=0):
        r=91.6+3*sin((t-369)*pi/54)+h
        return Vector((r*sin(a),-(r-6)*cos(a),t+.73*sin(4*a)+2*cos(a)))
    def wrap(a,t,h=0):
        return belt(a,t,h+.82*sin(6*a+t*.13)+1.2*cos(t*.412+sin(5*a)))
    grid(lambda u,v:wrap(tau*u,369+51*v),42,11,rust,True)
    for t,col,r in [(370,fold,1.56),(375,ridge,1.89),(380,rust,1.88),(408,fold,1.74),(414,ridge,1.75),(419,fold,1.33)]:
        l([wrap(j*tau/44,t+1.23*sin(j*.7),.71) for j in range(44)],r,col,5,True)
    section('Leather keeper belt')
    grid(lambda u,v:belt(u*tau,382+22*v,2.4),44,3,chestnut,True)
    for z,col,r in [(382,tar,1.83),(385,thread,.78),(401,thread,.78),(404,tar,1.82)]:
        l([belt(i*tau/46,z,3.22) for i in range(46)],r,col,5,True)
    for a in [-1.25,-.44,.45,1.34,pi]:
        grid(lambda u,v:belt(a+.11*(u-.5),379+28*v,5.4),4,3,brandy)
        for u in (-.055,.055):
            l([belt(a+u,t,6) for t in (379,388,398,407)],1.26,thread)
    for a in [-.31,-.59,.31,.63]:
        b(belt(a,393,3.5),2.34,gold,9,6)
    b((0,-96,395),(16,4,10),brass,14,9)
    l([(x,-99,395+z) for x,z in [(-14,-10),(14,-10),(16,-8),(16,8),(14,10),(-14,10),(-16,8),(-16,-8)]],2.42,gold,6,True)
    for s in (-1,1):
        l([(s*x,-101,z+395) for x,z in [(10,-3),(4,-4),(0,0),(4,4),(10,3)]],1.27,brandy)
    b((0,-102,395),3.41,light)
    def pendant(x,y,z,drop):
        b((x,y,z),(9.46,9.21,11.31),jade,15,9)
        b((x-3,y+(-1 if y<0 else 1)*8.34,z-3.32),1.71,ivory,8,5)
        for i in (-1,1):
            b((x,y,z+11*i),(5.15,5.15,3.38),brass,9,5)
            b((x,y,z+14*i),3.13,gold,9,5)
        for j in range(9):
            a=tau*j/9
            l([(x+d*cos(a),y+d*sin(a),z+h) for d,h in [(3.1,14),(4.1,27),(6,drop*.71),(8.2,drop+4*sin(2*a))]],
              [1.73,1.81,1.52,.47],light if j%2 else thread,5,False,2)
    section('Cord and two nephrite pendants')
    for s in (-1,1):
        l([(s*58+7.82*cos(tau*j/18),-77,403+8.41*sin(tau*j/18)) for j in range(18)],2.03,gold,6,True)
    for k in (0,1):
        path=[]
        for i in range(64):
            a=(i/63-.5)*1.32
            h=cos(pi*a/1.32)
            p=belt(a,407+15*h,5.8)
            path.append(p+Vector((0,1.26*cos(i*1.53+pi*k),1.26*sin(i*1.53+pi*k))))
        l(path,1.57,light if k else brass)
    l([(58,-77,406),(53,-85,424),(47,-93,450),(46,-102,472)],2.25,brass,6)
    for j in range(6):
        b((55-j*1.86,-83-j*3.46,424+j*8.15),2.51,gold,7,5)
    pendant(46,-103,483,81)
    l([(0,90,402),(0,102,410),(0,115,429)],2.43,gold,6)
    b((0,106,414),5.87,jade,10,6)
    pendant(0,115,441,79)
    section('Long sash ends')
    b((73,-64,408),(15,19,17),fold,14,8)
    for i in (-1,0,1):
        l([(60,-68,396+6*i),(70,-81,402+6*i),(82,-77,411+6*i),(90,-64,426+6*i)],
            [3.7,4.87,4.33,2.73],rust if i else ridge,7,False,3)
    for k in (0,1):
        def runner(u,t,d=0):
            s=2*u-1
            x=72+11*t+sin(1.37*pi*t)*6+(u-.5)*(28+6*k+9*sin(t*pi))+k*3
            y=-74-29*t-7*k+sin(2*pi*t)*4+4.5*sin(3*pi*u+3*t)+9*s-d
            z=412+t*(243-55*k)+7*sin(5*u)*t**3
            return x,y,z
        grid(runner,13,26,rust)
        for u,c in [(0,fold),(.09,ridge),(.91,ridge),(1,fold)]:
            l([runner(u,t/29,.83) for t in range(30)],1.17,c)
        for i in range(16):
            p=Vector(runner(i/15,1))
            l([p,p+Vector((1,1,6+rng.random()*5))],[.94,.53],ridge if i%2 else rust,4)
    section('Cream inner robe')
    inner=shape([(382,80,74,0,1,.6),(422,86,78,0,2,1.11),(486,95,85,0,4,.9),
        (562,103,88,0,5,1.14),(652,121,96,0,5,1.46),(711,128,100,0,4,2.13)],linen,42,2,11)
    for z,c in [(699,thread),(706,ivory)]:
        loop(inner,z,1.71,c,.61,42)
    # Both skirts use the same offset division down the chest. At the back
    # their moving edges part below the embroidered shoulders of the horses.
    flare=profile([(390,89,82,0),(431,96,85,1),(492,107,94,4),
            (561,119,103,4),(620,132,111,5),(679,144,117,6),(732,152,123,6),(764,155,126,6)])
    def split(t):
        return min(12,5.35+.027*max(0,t-510))
    def point(a,t,d=0):
        w,h,y,*_=flare(t)
        r=d+(1.51+max(0,t-536)*.006)*(sin(10*a+.007*t)+.64*cos(7*a+.013*t))
        return Vector(((w+r)*sin(a),y-(h+r)*cos(a),t))
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' independent coat skirt')
        def panel(u,v,d=0):
            hem=719+40*u**4+(14 if s<0 else 36)*(1-u)**5+5*cos(5*u*pi)
            z=403+(hem-403)*v
            w=flare(z)[0]
            mid=-55+6*v
            gap=5.1+max(0,z-490)**1.11*.056
            a=asin((mid+s*gap)/w)
            q=s*(pi-asin(split(z)/w))
            return point(a+(q-a)*u,z,d)
        grid(panel,33,27,wool)
        for u in (0,1):
            grid(lambda i,j:panel(abs(u-i*.033),j,1.27),3,29,rust)
            grid(lambda i,j:panel(u,j,-i*4.54),1,29,shade)
            l([panel(u,j/40,1.58) for j in range(41)],2.61,fold)
            l([panel(abs(u-.005),j/40,1.91) for j in range(41)],1.05,light,4)
            l([panel(abs(u-.029),j/40,1.62) for j in range(41)],1.08,thread)
        grid(lambda u,v:panel(u,.956+.044*v,1.48),36,2,rust)
        for v,r,c in [(1,2.64,fold),(.989,.9,light),(.955,1.17,thread)]:
            l([panel(i/40,v,1.65) for i in range(41)],r,c,5)
        for j in range(7):
            def scroll(u,v,h=0):return panel(.065+.128*j+u*.00223,.923+v*.003,h+1.86)
            for k in (-1,1):
                leaf(scroll,0,0,25*k,-6*k,3.67,ridge,1.11,4.54)
                l([scroll(x*k,z*k,1.01) for x,z in [(1,0),(8,-6),(19,-8),(24,-3),(21,1),(16,0)]],
                    .85,light,4,False,2)
        if s>0:
            section('Fourth frog below the belt')
            fastening(lambda x,z,h:point(asin((-52+x)/flare(455+z)[0]),455+z,h+3.26),4.61)
        section(side+' rearing horse')
        # Raised appliqué. Every hoof, mane and rein follows its own panel,
        # including the convex fold over the outside hind leg.
        def equine(x,z,d=0):
            a=s*(pi-asin(x/flare(z)[0]))
            return point(a,z,d+2.32)
        def horse(path,width,c=ivory,d=2.24):
            l([equine(x,t,d) for x,t in path],width,c,5,False,2)
        def pad(x,z,w,h,col,d=1.6):
            def sample(u,v):
                a=tau*u
                return equine(x+w*v*sin(a),z+h*v*cos(a),d+2.08*(1-v*v))
            grid(sample,15,4,col,True)
        # Far limbs first, then the barrel, chest, poll and arched neck.
        horse([(53,638),(42,624),(29,633),(31,644)],[4.32,3.56,2.4,1.53],linen)
        horse([(89,660),(100,674),(104,685),(115,689)],[5.01,4.36,2.28,1.67],linen)
        for x,t in [(32,645),(115,690),(41,657),(109,703)]:pad(x,t,3.1,3.56,brass)
        pad(84,651,14.61,14.43,linen)
        leaf(equine,45,628,96,660,14.37,linen,2.66,-3.85)
        pad(60,632,13,15.46,ivory)
        leaf(equine,41,588,60,641,11.12,ivory,2.11,-9.6)
        leaf(equine,43,588,59,628,5.61,linen,1.37,-11)
        pad(42,593,9.62,8.34,ivory)
        leaf(equine,47,589,25,609,6.42,ivory,2.61,-2.36)
        pad(28,606,4.38,4.56,linen,2.32)
        b(equine(38,595,4.63),1.59,tar,7,4)
        b(equine(27,605,3.46),.92,tar,6,4)
        for x in (37,45):leaf(equine,x+3,592,x-4,580,2.88,linen,2.1,1.67)
        horse([(60,634),(49,642),(35,635),(34,650),(41,656)],[5.51,4.92,3.41,2.35,1.86],ivory,3.32)
        horse([(84,647),(95,669),(98,685),(107,699)],[7,4.91,2.5,1.75],ivory,3.62)
        horse([(29,600),(34,607),(46,619),(49,631),(54,635)],
               [.52,.75,.86,.75,.37],brass,4.27)
        horse([(42,589),(47,597),(50,610),(58,619),(71,627)],
               [.67,.89,1.08,1.22,.31],light,4.01)
        horse([(57,642),(71,643),(81,646),(88,654)],
               [.44,1.22,1.08,.44],thread,4.56)
        # Russet mane and brush, gold highlights and ground curls.
        for j in range(5):
            horse([(43+j*4,586+j*5),(59+j*4,584+j*6),(73+j*3,590+j*6),(83+j*2,588+j*7)],
               [1.1,3.45,2.4,.31],ridge if j%2 else rust,2.28)
            horse([(45+j*4,585+j*5),(59+j*4,582+j*6),(73+j*3,588+j*6),(85+j*2,587+j*7)],
               [.66,1.26,.98,.15],light,3.54)
        for j in range(3):
            horse([(94,646+j*2),(106,644+j*3),(114,652+j*5),(119,664+j*4),(126,662+j*4)],
              [2.38,3.8,3.12,2.4,.24],rust if j%2 else ridge)
            horse([(95,645+j*2),(106,643+j*3),(114,651+j*5),(119,662+j*4),(126,662+j*4)],1.12,light,4.1)
        for j in (0,1):
            x,t=35+j*9,693+j*16
            horse([(x,t),(x+15,t+2),(x+23,t-10),(x+34,t-14),(x+44,t-3)],
              [1.34,4.44,6.23,4.87,1.33],blue if j else rust)
            horse([(x,t-2),(x+13,t-3),(x+19,t-12),(x+35,t-17),(x+46,t-4),(x+40,t+2)],
              1.26,light,3.16)

    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' winter sleeve')
        def crumple(x,y,z,a,d):
            k=exp(-((z-360)/41.4)**2)
            r=k*(3.74*sin(3*a+.16*z+s)+1.8*cos(2*a+.13*z))+1.56*sin(6*a+z*.016)
            return x+r*sin(a),y-r*cos(a),z+k*5.17*cos(3*a+.17*z+s)
        arm=shape([(216,15,19,s*104,1),(228,24,31,s*106,3),(250,31,43,s*111,4),
               (281,34,41,s*117,3),(307,34,40,s*125,6),(333,35,39,s*133,8),
               (345,38,44,s*137,7),(355,36,39,s*140,4),(367,38,40,s*142,3),
               (381,36,41,s*146,0),(397,34,38,s*149,-3),(421,35,37,s*154,-8),
               (452,34,35,s*159,-14),(469,32,34,s*161,-19)],wool,28,2,mod=crumple)
        for a in (1.51,-1.47):
            l([arm(a*s,z,1.04) for z in range(248,462,6)],1.27,shade)
        for z in (344,362,384):
            l([arm(s*.25*i,z+7*sin(.32*i+s),1.54) for i in range(-5,6)],
                [.24,.76,1.68,2.1,2.41,2.6,2.44,2.1,1.67,.88,.14],blue)
        section(side+' scroll cuff')
        def cuff(a,t,h=0):
            r=36.62+2.35*t+h
            return Vector((s*(158+5*t+r*sin(a)),-13-7*t-r*cos(a),
                  438+40*t+6*sin(a)-6*cos(a)))
        grid(lambda u,v:cuff(u*tau,v),34,6,rust,True,True)
        for t,r,c in [(0,2.67,fold),(.09,1.18,thread),(.82,1.25,thread),(.99,2.16,fold)]:
            l([cuff(tau*i/34,t,1.38) for i in range(34)],r,c,5,True)
        for i in range(5):
            def ribbon(x,z,d=0):return cuff(tau*i/5+x/38,.48+z*.024,d+1.86)
            for k in (-1,1):
                leaf(ribbon,0,0,k*19,k*4,4.36,ridge,1.74,2.3)
                l([ribbon(x*k,z*k,1.34) for x,z in [(0,0),(7,-4),(14,-7),(19,-4),(16,1),(13,0)]],
                    .85,light,4,False,2)
        section(side+' linen wrist and hand')
        wrist=shape([(460,23,24,s*161,-20),(475,22,25,s*162,-21),(489,20,21,s*163,-22),
              (498,22,22,s*164,-23)],linen,19,2,7)
        for t,c in [(488,thread),(496,ivory)]:loop(wrist,t,1.69,c,1.15,26)
        hands(s,164,-23,484,skin,lower)

        section(side+' winter breeches')
        def knee(x,y,z,a,d):
            k=exp(-((z-743)/27)**2)
            r=k*(4.44*sin(3*a+.16*z+s)+1.83*cos(4*a+.24*z))+1.67*sin(7*a+.013*z)
            return x+r*sin(a),y-r*cos(a),z+k*5.17*cos(2*a+.17*z+s)
        leg=shape([(459,29,42,s*36,4),(510,37,44,s*42,4),(582,37,42,s*49,-2),
              (636,40,47,s*52,-5),(682,38,44,s*53,-8),(712,42,45,s*57,-7),
              (733,43,42,s*60,-2),(744,46,43,s*62,1),(752,42,43,s*63,3),
              (765,32,34,s*64,4),(782,27,29,s*65,5)],suede,26,2,mod=knee)
        for z in [727,746]:
            l([leg(s*.28*i,z+6*sin(.34*i+s),1.5) for i in range(-4,5)],
              [.15,.78,1.74,2.24,2.56,2.34,2,1.4,.15],linen)
        section(side+' embroidered boot')
        def crease(x,y,z,a,h):
            k=exp(-((z-854)/24)**2)
            r=k*(2.44*sin(3*a+.23*z+s)+1.68*cos(2*a+.29*z))
            return x+r*sin(a),y-r*cos(a),z+k*3.47*cos(2*a+.23*z+s)+7*exp(-((z-770)/19)**2)*cos(3*a)
        boot=shape([(758,36,38,s*65,6),(773,34,36,s*66,7),(795,31,34,s*67,7),
                   (812,26,28,s*68,5),(829,24,27,s*69,4),(841,25,26,s*70,3),
                   (849,21,24,s*71,1),(858,24,26,s*72,0),(868,23,25,s*72,-1),
                   (877,25,26,s*73,-2),(893,26,27,s*74,-2),(906,23,24,s*74,-2)],
                   chestnut,26,2,mod=crease)
        for t,r,c in [(762,2.11,tar),(766,1.17,thread)]:loop(boot,t,r,c,.89,32)
        for a in (.06,1.57,pi):
            l([boot(s*a,z,1.53) for z in range(760,906,5)],1.47,brandy)
        for z in [842,855,868]:
            l([boot(s*.38*i,z+4*sin(.61*i+s),1.56) for i in range(-4,5)],
              [.18,.98,1.83,2.14,2.37,2.13,1.73,.91,.18],brandy)
        for j in (-1,1):
            l([boot(s*j*a,t,1.41) for a,t in [(0,813),(.19,795),(.42,781),(.71,775),(.94,783),
              (.77,789),(.54,791)]],[1.83,1.63,1.56,1.44,1.24,1.08,.41],thread,5,False,2)
            l([boot(s*j*a,t,1.41) for a,t in [(.09,805),(.43,797),(.57,791),(.51,786)]],1.28,thread)
        b(boot(0,813,1.47),2.52,brass,8,5)
        section(side+' upturned boot toe')
        def foot(x,y,z):return (s*(74+.94*x-y*.148),y+.148*x,z+11)
        shoe=profile([(-123,2,889,897),(-118,15,889,905),(-107,27,894,914),
                 (-82,30,888,919),(-57,29,873,919),(-38,27,863,912),(-23,27,848,902),
                 (-5,26,843,899),(10,26,854,898),(21,26,865,898),(29,17,874,898),(33,6,890,898)])
        def upper(u,v):
            y=-123+156*v
            w,high,z,*_=shoe(y)
            a=u*tau
            return foot(w*sin(a),y,z-5+(high+5-z)*max(0,cos(a))**.61)
        grid(upper,20,22,chestnut,True,True)
        def welt(u,v):
            y=-123+156*v
            w,high,z,*_=shoe(y)
            a=u*tau
            return foot((w+1.6)*sin(a),y,z-3-3*cos(a))
        grid(welt,18,20,tar,True,True)
        for j in (-1,1):
            l([welt(.25*j,i/36) for i in range(37)],1.4,thread)
            l([foot(j*x,y,z) for x,y,z in [(25,-3,895),(26,0,877),(25,12,866),(17,24,872)]],1.54,brandy,6,False,3)
        grid(lambda u,v:foot(21*sin(tau*u),10-20*cos(tau*u),894+25*v),24,2,tar,True,True)
        for i in (.177,.386):l([upper(j/48,i) for j in range(-12,13)],1.79,thread)
