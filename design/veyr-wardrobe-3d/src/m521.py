"""521 · At the Night Camp. Stormkin, Tavara. Pattern coordinates follow the painted elevation."""
from form import *

U = 1.84 / 908
def xyz(p):
    return (p[0]*U,p[1]*U,(919-p[2])*U)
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
    rng=random.Random(521)
    skin=mat('Warm earth','a86141',0,.56)
    gold=mat('Gilt bronze','e8ab43',.64,.33)
    silver=mat('Brushed silver','e3d6c6',.72,.34)
    pewter=mat('Antique silver','776564',.66,.44)
    brass=mat('Hammered bronze','ad632b',.59,.48)
    light=mat('Woven gold','ffd489',.18,.56)
    thread=mat('Madder embroidery','d18b46',0,.64)
    honey=mat('Border brocade','ab5e24',0,.66)
    wine=mat('Claret wool','522134',0,.82)
    berry=mat('Cranberry panel','832131',0,.73)
    plum=mat('Shaded wool','371627',0,.86)
    suede=mat('Brown suede','482b20',0,.82)
    chestnut=mat('Oiled leather','543026',0,.52)
    brandy=mat('Saddle tan','764029',0,.55)
    tar=mat('Welt','251413',0,.64)
    cream=mat('Shearling','f6dab1',0,.97)
    biscuit=mat('Wool shadows','d8a76c',0,.95)
    linen=mat('Linen','fbe6cc',0,.79)
    bone=mat('Sunlit horn','d7af80',0,.44)
    darkbone=mat('Horn ridges','8a5d40',0,.54)
    hairs=['796764','a09088','ccbbab','edd9c4','655557']
    section('Jaw and neck')
    shape([(74,27,32,0,6),(117,32,34,0,5),(138,31,34,0,3),(158,39,41),(181,45,48)],skin,30,2)
    face_rows=[(30,15,28,0,2),(39,29,41,0,2),(52,38,47,0,1),(67,46,49,0,0),
         (78,46,50,0,-1),(86,45.5,50,0,-1),(94,45,50,0,-1),
         (101,44,49,0,-2),(108,42,48,0,-3),(115,40,47,0,-4),
         (122,38,43,0,-7),(130,33,37,0,-12),(136,25,30,0,-18),
         (140,17,22,0,-23),(142,5,9,0,-29),(142.7,1,3,0,-28)]
    def sculpture(x,y,z,a,d):
        X=abs(x)
        def hill(u,v,w,h):
            return exp(-((X-u)/w)**2-((z-v)/h)**2)
        relief=(2.8*hill(19,80,14,5)-3.4*hill(17,89,10,6)+
                4.7*hill(24,100,11,8)+1.7*hill(19,108,9,7)+
                7*hill(0,95,5.9,14)+7.5*hill(0,103,6.5,5.3)+
                7.7*hill(6.6,104,4,3.4)+1.45*hill(0,106,2,4)+
                2*hill(6,114,10,4)+2.36*hill(0,120,14,5)+
                2.45*hill(0,133,12,6)+.45*hill(1.7,111,1.5,4)-
                1.14*hill(14,115,3.2,3.1))
        return x,y-relief*max(0,cos(a))**.35,z-18
    head=shape(face_rows,skin,62,3,mod=sculpture)
    spec=profile(face_rows)
    def face(x,z,d=0):
        w,h,_,y,_=spec(z)
        X,Y,Z=sculpture(x,y-h*sqrt(max(0,1-(x/w)**2)),z,asin(max(-1,min(1,x/w))),d)
        return X,Y-d,Z
    ear=mat('Warm blush','7f412a')
    lid=mat('Rose shadow','70331c')
    lip=mat('Vermilion','733123',0,.47)
    lower=mat('Soft coral','aa5a3b',0,.43)
    cocoa=mat('Coffee','4c231b',0,.53)
    iris=mat('Hazel','894814',0,.42)
    pupil=mat('Darkest brown','1e1212',0,.47)
    white=mat('Pearl','fff1d9',0,.28)
    pollen=mat('Ochre freckles','ffe4b2',.09,.45)
    for s in (-1,1):
        b((44*s,-1,79),(9.5,7.8,14),skin,13,9,(.14,0,.4*s))
        b((48*s,-6,79),(5,3.5,9),ear,10,6,(.09,0,.43*s))
        l([(s*(45+6*sin(i*.3)),-9,79+9*cos(i*.3)) for i in range(14)],1.8,skin,6)
        b((45*s,-7,91),2.65,silver,9,6)
        l([face(x*s,z,d) for x,z,d in [(3.2,106.2,1),(5,105.5,1.65),(7,105.5,1.23),(8.15,106.5,.51)]],
          [.24,.76,.81,.21],cocoa,6,False,2)
    section('Eyes and cheek markings')
    for s in (-1,1):
        def brow(x,z,d): return face(x*s,z,d)
        l([brow(x,z,1.05) for x,z in [(6.5,81),(10,79.7),(16,78),(21.5,77.4),(26.5,78.5),(30,81)]],
          [.86,3.03,3.38,2.84,1.85,.54],cocoa,8,False,3)
        def lens(u,v,d=0):
            w=sin(u*pi)**.77
            x=9+22*u
            z=90.1-1.6*u+(v-.57)*6.91*w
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
        for j in range(3):
            l([lens(.75+.08*j,0,.7),brow(25.5+2.35*j,82.9+j*.56,.74)],[.94,.04],pupil,6)
        for i in range(19):
            x=rng.uniform(18,36)
            z=rng.uniform(96,102.2)-.024*(x-24)**2
            if i>=13: x,z=rng.uniform(25,34),rng.uniform(62,77)
            b(brow(x,z,.58),rng.uniform(.43,1.17),pollen,6,3)
    section('Lips and expression lines')
    def lips(u,v,top):
        x=(u-.5)*31
        n=abs(x/15.5)
        z=118-.86*n**2
        w=(sin(pi*u))**.76
        dz=-(3.2+1.17*exp(-((n-.30)/.17)**2)) if top else 4.55
        return face(x,z+dz*v*w,.61+w*(1.55*sin(v*pi)+1.98*(1-v)))
    for top in (True,False): grid(lambda u,v:lips(u,v,top),24,5,lip if top else lower)
    l([lips(i/22,0,True) for i in range(23)],[.21+.53*sin(pi*i/22) for i in range(23)],cocoa,6)
    for s in (-1,1):
        l([face(x*s,z,.6) for x,z in [(14.5,117),(16.75,117.3),(18.36,120.64)]],[.22,.75,.19],lid,6,False,3)

        for k in range(3):
            l([face(s*x,z+k*(x-26)*.55,.46) for x,z in [(28,91),(33,89),(38,86)]],[.14,.57,.09],ear,5)
        for k in range(2):
            l([face(s*x,z+3.06*k,.6) for x,z in [(11,95),(20,97),(28,96),(33,93)]],[.12,.66,.47,.16],ear,5,False,3)
        l([face(s*x,z,.54) for x,z in [(10,106),(16,110),(21,117),(23,125)]],[.16,.85,.77,.17],ear,5,False,3)
        l([face(s*x,z,.65) for x,z in [(14,109),(20,113),(23,119),(25,124)]],[.13,1.15,.84,.17],skin,6,False,3)
    for k in [0,1]:
        l([face(x,65+4*k-1.6*sin(abs(x)*.23),.51) for x in range(-19,20,2)],[.14+.44*cos(abs(i-9)*.14) for i in range(20)],ear,5)
    section('Centre part and swept hair')
    b((0,6,40),(41,47,30),hairs[0],22,13)
    b((0,21,65),(51,48,57),hairs[0],26,17)
    b((0,-7,35),(44,46,24),hairs[1],20,13)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section('Centre part and swept hair')
        for i in range(7):
            f=i/6
            path=[(s*x,y,z) for x,y,z in [(2+f*10,-46+f*10,34+f*3),(14+f*14,-42+f*9,22+10*f),
                (25+f*15,-26+f*6,21+22*f),(32+f*16,2,26+37*f),(36+f*6,31,43+45*f),
                (24,56,70+26*f),(8,62,107)]]
            rad=[3,8.5,12,12,12,11,6]
            l(path,rad,hairs[2 if i%2 else 1],9,False,3)
            for k in [-1]:
                l([(x+s*w*.73,y-w*.37,z-w*.63+3*k) for (x,y,z),w in zip(path,rad)],
                  [.31,1.22,1.63,1.53,1.37,.93,.32],hairs[3 if k>0 else 0],5,False,3)
        for i in range(2):
            l([(s*x,y+i*2,z+i*3) for x,y,z in [(12,-46,35),(32,-35,32),(43,-26,45),(47,-17,63),(43,-22,75),(48,-18,91)]],
              [1.32,3.8,4.2,2.4,1.7,.34],hairs[3-i],7,False,3)
        section(side+' ridged horn')
        # Wide root below the part, then out and back around the ear.
        trace=profile([(0,38,-8,38,19),(.17,58,8,31,20),(.32,72,37,35,18),
              (.48,76,62,57,15.5),(.63,74,60,82,12.5),(.76,68,42,94,10),
              (.87,61,24,90,7.5),(1,58,18,70,1.01)])
        def centre(t):return Vector(trace(t)[:3])
        def horn(t,a,d=0):
            mid=centre(t)
            v=(centre(t+.006)-centre(t-.006)).normalized()
            u=Vector((1,0,0));u=(u-u.dot(v)*v).normalized()
            w=u.cross(v)
            radius=trace(t)[3]*(1+.045*cos(15*tau*t+.7*sin(3*a))+.018*sin(a*7))+d
            p=mid+radius*(u*cos(a)+w*sin(a))
            return (s*p.x,p.y,p.z)
        grid(lambda u,v:horn(v,tau*u),18,75,lambda u,v:bone if v<.4 else 'c4996b' if v<.78 else 'ab7b4f',True,True)
        for i in range(15):
            t=(i+.52)/15
            l([horn(t-.007*sin(j*tau*3/16),j*tau/16,.23) for j in range(16)],1.26-.57*t,darkbone,5,True)
            if i<9:l([horn(t-.01-.007*sin(j*tau*3/16),j*tau/16,.38) for j in range(16)],.65,cream,5,True)
        section('Silver drop earrings')
        l([(s*46,-10,91),(s*46,-18,99),(s*47,-21,112)],1.43,silver)
        b((47*s,-22,114),(6,3,10),pewter)
        l([(s*(47+6*cos(tau*j/22)),-25,114+9*sin(tau*j/22)) for j in range(22)],1.5,silver,6,True)
        b((s*47,-25,114),(3.4,2.4,6),silver)
    def braid(points,spins,depth):
        path=profile(points)
        def plait(i,t,h=0):
            x,y,z,r,_=path(t)
            a=t*tau*spins+i*tau/3
            return (x+.56*r*sin(a),y+depth*r*(h+.33*cos(2*a)),z)
        n=int(14*spins)
        for i in range(3):
            l([plait(i,j/n) for j in range(n+1)],[path(j/n)[3]*.54 for j in range(n+1)],hairs[i],8)
            l([plait(i,j/n,.48) for j in range(n+1)],[path(j/n)[3]*.082 for j in range(n+1)],hairs[3],5)
        x,y,z,r,_=path(1)
        for h in [-8,5]:
            l([(x+r*1.04*cos(tau*j/24),y+r*.83*sin(tau*j/24),z+h) for j in range(24)],2.3,silver,6,True)
        l([(x,y,z-8),(x,y,z+6)],r,pewter,16)
        for i in range(7):
            a=tau*i/7
            l([(x+d*r*cos(a),y+d*r*sin(a)*.69,z+h) for d,h in [(.4,6),(.98,23),(.86,41),(.45,55),(.19,68+i)]],
              [3.7,6,5.3,3.46,.21],hairs[i%4],6,False,2)
    section('Rear plait and silver clasp')
    braid([(0,0,57,38,18),(.19,0,71,90,37),(.34,0,96,142,36),(.58,0,110,210,29),
           (.76,0,111,276,19),(.9,0,105,318,15),(1,0,105,349,12)],3.3,1)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' temple plait')
        braid([(0,41*s,7,90,10),(.22,s*48,-32,122,16),(.5,64*s,-74,166,15),(.8,74*s,-92,207,14),(1,78*s,-97,236,10)],2.2,-1)
    section('Standing undercollar')
    blouse=shape([(149,39,39),(158,44,43),(183,56,57,0,-1),(223,68,66,0,-9),
          (261,72,69,0,-10),(307,66,59,0,-6),(354,64,59)],linen,38,2)
    for s in (-1,1):
        for c,h in [(berry,1.5),(honey,2.45)]:
            l([blouse((1-v/24)*.88*s,153+59*v/24,h) for v in range(25)],3 if c==berry else .93,c)
        l([blouse((1-v/24)*.99*s,156+62*v/24,2.2) for v in range(25)],1.8,honey)
    section('Wine coat')
    def form(x,y,t,a,h):
        return x,y+max(0,cos(a))**4*exp(-((t-253)/44)**2)*(5*exp(-(x/18)**2)-3),t
    bod=shape([(158,61,51),(169,101,68),(183,113,77),(203,105,72,0,-6),(225,99,81,0,-10),
          (254,98,90,0,-12),(278,92,87,0,-11),(306,86,75,0,-6),(339,79,67,0,-2),
          (361,87,72),(388,94,80)],wine,48,2,mod=lambda x,y,t,a,h:(x,y,t+max(0,1-(t-158)/73)*max(0,cos(a))**12*71))
    for s in (-1,1):
        l([bod(s*i*.034,155,1.15) for i in range(31)],3.2,honey)
        l([bod(s*i*.034,159,1.15) for i in range(31)],1.4,light)
    section('Golden swing clasps')
    l([bod(.25-(t-226)*.0035,t,1.4) for t in range(226,356,3)],2.1,honey)
    for i in range(3):
        t=242+i*44
        def pin(u,d=0):return bod(.42+.08*(-i)-.73*u,t-15+29*u,4+d)
        l([pin(j/15) for j in range(16)],5.4,brass)
        l([pin(j/15,4.8) for j in range(16)],2.33,gold)
        for j in (0,1):
            x,y,z=pin(j,2)
            r=11-j*3
            b((x,y,z),(r,5,r),gold,12,8)
            for k in range(7):
                a=tau*k/7
                b((x+r*.86*cos(a),y-3,z+r*.86*sin(a)),r*.3,brass,8,5)
            b((x,y-6,z),r*.41,light,9,6)
    section('Brown belt and mountain buckle')
    belt=shape([(349,90,78,0,-1),(355,93,82,0,-1),(374,97,84,0,-1),(380,98,85,0,-1)],chestnut,44)
    for t in [351,377]:loop(belt,t,2.1,thread)
    for s in (-1,1):
        for j in range(4):b(belt(s*(.39+j*.2),365,2),3.7,brass,9,6)
    b((0,-85,365),(33,9,24),pewter,22,10)
    l([(31*sin(tau*j/36),-90,365+21*cos(tau*j/36)) for j in range(36)],2.52,silver,6,True)
    l([(x,-94,t) for x,t in [(-24,369),(-16,361),(-12,366),(0,352),(12,366),(17,360),(24,368)]],1.61,silver)
    l([(-14,-95,377),(0,-95,361),(14,-95,377)],1.71,silver)


    # Model fibre bunches only where the fleece breaks the silhouette.
    def tuft(path,r,n):
        for i in range(n):
            x,y,z=path((i+rng.random()*.45)/n)
            w=r*rng.uniform(.66,1.08)
            b((x+rng.uniform(-.26,.26)*r,y+rng.uniform(-.21,.21)*r,z+rng.uniform(-.33,.33)*r),
                (.98*w,w,1.12*w),cream if i%7 else 'e6bf8c',6,3,(rng.uniform(-1,1),.43*i,0))
    section('Fleece collar')
    def collar(u,v,d=0):
        a=.72+(tau-1.44)*u
        k=cos(a)
        r=44+89*v-46*v*k*k+3*sin(3*a)*v**2+d
        return (r*sin(a),-(r*.76+28*v*k*k+8)*k,130+12*k+v*(31+46*k*k)+6*sin(a*4)*v)
    grid(collar,54,9,cream)
    l([collar(j/64,1) for j in range(65)],12,cream,9)
    l([collar(j/64,0) for j in range(65)],8.3,cream,8)
    for i in range(5):tuft(lambda u:collar(u,i*.24,1),10,31+5*i)
    section('Woven petticoat')
    inner=shape([(379,79,67,0,-1),(416,104,97,0,2,1.2),(504,119,108,0,6,2.1),
           (590,126,116,0,8,2.7),(694,132,120,0,9,3.8),(721,132,120,0,9,3.5)],suede,52,2,14)
    def tabard(x,t,d=0):
        return inner(x*.009,t,4+d)
    grid(lambda u,v:tabard(74*(u-.5),379+303*v),24,24,berry)
    for s in (-1,1):
        for i in [31,36,47,55]:
            l([tabard(i*s,t,2) for t in range(381,682,7)],1.9 if i==47 else 1.18,thread)
        for k in range(13):
            l([tabard((45+6*(-1)**j)*s,390+21*k+10.5*j,1.4) for j in range(3)],1,light)
    for t in [546,568,593,621,659,676]:
        l([tabard(x,t,2.5) for x in range(-37,38,3)],1.4,thread)
    for k in range(3):
        l([tabard(x,557+26*k+5*cos(pi*x/11),2.5) for x in range(-33,34,2)],1.06,light)
    for i in range(23):
        l([tabard(i*3-33,t,4) for t in (678,700,721+rng.random()*5)],[2.5,2.1,1.6],berry if i%3 else honey,6)
    section('Open sheepskin skirts')
    hip=profile([(354,82,69,0),(380,94,78,1),(417,121,109,3),
            (473,141,127,7),(557,162,134,9),(642,181,141,12),(746,197,158,15),(849,208,171,17),(897,212,176,17)])
    def panel(a,t,d=0):
        w,h,y,*_=hip(t)
        v=(t-354)/543
        q=d+v*(3.25*sin(12*a+t*.013)+2.5*sin(7*a+.021*t))
        return ((w+q)*sin(a),y-(h+q)*cos(a),t)
    def hem(a):return 835-37*cos(a)+6*sin(8*a)+3*cos(5*a)
    def start(t):return .5+.105*max(0,(t-500)/340)+.061*sin((t-347)/86)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' long coat panel')
        def robe(u,v,d=0):
            a=s*(pi*u+(1-u)*start(365+459*v))
            t=361+(hem(a)-361)*v
            return panel(a,t,d)
        grid(robe,40,28,wine)
        grid(lambda u,v:robe(u,v,-4),24,16,biscuit)
        def border(u,h,d=0):
            a=s*(pi*u+(1-u)*start(824))
            return panel(a,hem(a)-h,d+2)
        grid(lambda u,v:border(u,30*v),48,3,honey)
        for z in (2,28):
            l([border(j/56,z,1.3) for j in range(57)],2,thread)
        l([border(j/96,14+8*cos(pi*j/3),2.5) for j in range(97)],1.84,light,5)
        for i in range(16):
            b(border((i+.5)/16,16,2),1.85,gold,6,4)
        l([border(i/64,-10,-3) for i in range(65)],15,cream,9)
        tuft(lambda u:border(u,-17,1),11.5,46)
        section(side+' ochre facing and fleece')
        def facing(t,d=0):return panel(s*(.55+.05*sin(.02*t)),t,d)
        def strip(u,v,d=0):
            t=377+v*427
            w=hip(t)[0]
            a=s*(start(t)+(u*25+9)/w)
            return panel(a,t,d+3)
        grid(strip,6,53,honey)
        for u in (0,1):l([strip(u,i/56,1) for i in range(57)],1.7,thread)
        l([strip(.5+.32*cos(pi*i/3),i/78,1.6) for i in range(79)],1.6,light)
        for k in range(3):
            def shear(v):
                t=379+432*v
                return panel(s*(start(t)-.05+.054*sin(7*pi*v)+k*.043),t,5-3*k)
            l([shear(i/48) for i in range(49)],[10.5+2.6*sin(i*.63+k) for i in range(49)],cream,8)
            tuft(shear,9.52,34)
        def lapel(t):
            return bod(s*(.79+.2*cos(t*.023)),t,3.3)
        l([lapel(t) for t in range(158,384,4)],11,cream,8)
        tuft(lambda v:lapel(165+212*v),10.2,25)
        l([bod(s*(1.16+.11*cos(.024*t)),t,2) for t in range(170,368,4)],8,honey,8)
        l([bod(s*(1.16+.11*cos(.024*t)),t,10) for t in range(170,368,4)],1.7,thread)
    section('Gold sunset and embroidered peaks')
    def back(x,t,d=0):
        a=pi-asin(x/hip(t)[0])
        return panel(a,t,d+.72)
    def sun(u,v):
        x=48*cos(pi*u)
        top=708-48*sin(pi*u)
        low=min(708+48*sin(pi*u),690+abs(x)*.89)
        return back(x,top+(low-top)*v,1.32)
    grid(sun,36,7,gold)
    l([sun(i/34,0) for i in range(35)],2.31,thread,6)
    for i in range(7):
        a=(i-3)*.430
        r=[144,190,228,263,228,190,144][i]
        leaf(back,56*sin(a),708-56*cos(a),r*sin(a),708-r*cos(a),4.4 if i!=3 else 5.3,gold,2.1)
    for k in range(4):
        for s in (-1,1):
            a=(k+.5)*.394*s
            l([back(sin(a)*r,708-cos(a)*r,2) for r in range(55,140,6)],
              [2.4*(1-j/16) for j in range(15)],berry)
    def ridge(x):
        return 689+min(abs(x)*.89,20+.81*abs(abs(x)-85),31+.78*abs(abs(x)-119))
    def mountain(u,v):
        x=(u-.5)*318
        end=hem(pi-asin(x/hip(820)[0]))-29.5
        return back(x,ridge(x)+v*(end-ridge(x)),1.6)
    grid(mountain,72,9,berry)
    l([mountain(i/80,0) for i in range(81)],2.55,light)
    for s in (-1,1):
        for z,x,w in [(689,0,92),(709,85,38),(720,119,26)]:
            for j in (-1,1) if x else (1,):
                l([back(s*(x+j*k*w/12),z+7+k*w/12.35+4*sin(2*k),3.7) for k in range(13)],
                  [2.2-k*.13 for k in range(13)],thread)
                l([back(s*(x+j*k*w/13),z+23+k*w/12.3+6*cos(1.7*k),3.7) for k in range(12)],
                  [1.71-k*.14 for k in range(12)],honey)
        l([back(s*x,z,4) for x,z in [(0,725),(19,748),(26,744),(52,771),(68,778),(90,806)]],
          [2.8,2.13,1.77,1.6,1.22,.21],light)


    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' broad sleeve')
        def crumple(x,y,t,a,h):
            k=exp(-((t-331)/46)**2)
            v=k*(3.52*sin(a*3+.17*t)+1.2*sin(a*5-.095*t))
            return x+sin(a)*v,y-cos(a)*v,t+k*4.4*cos(2*a+.13*t)
        arm=shape([(172,17,28,95*s,0),(179,31,42,s*103,1),(203,42,50,s*108,1),
               (223,39,47,s*111,0),(245,37,44,s*114,1),(274,39,44,s*121,0),
               (298,37,43,s*128,0),(309,43,43,s*131,0),(323,39,41,s*136,1),
               (337,44,47,s*141,0),(352,38,44,s*147,-4),(376,38,42,s*154,-8),
               (406,40,44,s*164,-16),(437,41,43,s*174,-22),(453,38,40,s*178,-25)],
               wine,28,2,mod=crumple)
        def band(a,z,h=0):return arm(s*a,z+11*sin(a),h)
        for t in (364,370,396,401):l([band(tau*j/44,t,2.4) for j in range(44)],1.26,thread,5,True)
        l([band(tau*j/64,383+8*cos(pi*j/4),2.1) for j in range(64)],1.83,light,5,True)
        for j in range(16):b(band(j*tau/16,383-6*(-1)**j,2.4),1.87,light,7,5)
        l([band(tau*j/44,438,1) for j in range(44)],12,cream,8,True)
        tuft(lambda u:band(tau*u,438,7),10.8,29)
        section(side+' hand')
        shape([(416,20,20,s*171,-22),(440,18,18,s*175,-25),(468,14,16,s*178,-26),(483,15,16,s*180,-28)],skin,20,2)
        hands(s,178,-26,463,skin)
        section(side+' riding boot')
        shape([(586,50,53,s*56,0),(654,45,46,s*61,2),(700,41,44,s*66,3),(743,37,40,s*67,2),(775,32,35,s*74,0)],suede,24,2)
        boot=shape([(732,40,43,s*68,3),(744,41,44,s*69,3),(765,37,42,s*70,3),(795,32,36,s*73,1),
                    (817,28,31,s*76,0),(828,29,33,s*77,0),(839,26,29,s*78,0),
                    (851,29,31,s*80,-3),(864,24,29,s*81,-3),(883,25,30,s*82,-3),
                    (899,22,25,s*83,-3)],chestnut,27,2)
        for t,r,c in [(746,3.8,brandy),(753,1.3,thread),(840,2.2,brandy),(851,1.4,thread)]:
            loop(boot,t,r,c)
        for k in (0,1):
            t=771+29*k
            l([boot(s*a,t+z,2) for a,z in [(-.22,0),(0,-13),(.22,0),(0,14)]],1.2,thread,5,True)
            b(boot(0,t,2),1.93,brass,8,6)
        def foot(x,y,z):return (s*(82+x-y*.114),y+x*.114,z)
        shoe=profile([(-123,4,901,917),(-118,20,894,918),(-107,31,883,919),
                 (-82,34,879,919),(-57,33,870,917),(-38,30,859,911),(-23,27,848,902),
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

