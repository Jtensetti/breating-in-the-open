"""921 · The Guardian at the Spring. Tavara, Stormkin. Units follow the painted plate.
The face, hand and boot last are derived from the Hornfolk stock in 521.
"""
from form import *

U = 1.876 / 911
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
def hands(sign,x,y,t,skin,nails):
    """The back of the hand faces diagonally out, with a relaxed thumb."""
    s=sign
    def hand(u,v,w=0):
        return (s*(x+.72*u-.69*w+3*sin(v*.05)-max(0,v-41)*.163),y+.69*u+.72*w-.11*v,t+v)
    b(hand(0,22), (17,10.5,26),skin,14,9,(-.08,0,s*.77))
    l([hand(0,-12),hand(0,1),hand(0,16),hand(0,26)],[13,13.7,14,13],skin,12)
    for i,dl in enumerate((41,47,44,36)):
        u=-12+i*8.15
        h=34+i*.6
        w=(4.8,4.7,4.4,4.0)[i]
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
    rng=random.Random(921)
    skin=mat('Cinderweald umber','8f4e36',0,.56)
    gold=mat('Old gold','ce9141',.65,.3)
    brass=mat('Hammered bronze','a4672e',.59,.48)
    light=mat('Gilt thread','e8b868',.18,.56)
    thread=mat('Leather stitch','af7752',0,.64)
    chestnut=mat('Oiled leather','543026',0,.52)
    brandy=mat('Saddle tan','764029',0,.55)
    tar=mat('Welt','251413',0,.64)
    linen=mat('Undyed piping','e8c591',0,.77)
    ivory=mat('Ivory stitch','ffe0ab',0,.78)
    reed=mat('Olive green wool','424328',0,.87)
    fern=mat('Moss facing','565633',0,.81)
    shade=mat('Lining','262821',0,.89)
    rust=mat('Madder wrap','b14c29',0,.84)
    fold=mat('Rust shadow','782916',0,.8)
    ridge=mat('Russet highlight','cd6031',0,.77)
    red=mat('Red thread','c03921',0,.77)
    scarlet=mat('Bright red','e94922',0,.76)
    leather=mat('Suede breeches','826040',0,.84)
    suede=mat('Roughout patches','67432f',0,.78)
    bark=mat('Living horn','714122',0,.68)
    resin=mat('Amber grain','ad6834',0,.55)
    leaves=['d85f18','ea842c','be471e']
    hairs=['201613','34221c','462d21','71492e','291d18']
    section('Jaw and neck')
    shape([(85,21,24,0,7),(114,24,29,0,4),(136,23,25,0,2),(154,25,29),(176,35,38)],skin,30,2)
    face_rows=[(44,9,16,0,2),(48,24,29,0,2),(55,32,36,0,1),(67,36,43,0,0),
         (78,37,44,0,-1),(86,36.5,43,0,-1),(94,36,44,0,-1),
         (101,36,44,0,-2),(108,33,43,0,-3),(115,31,42,0,-4),
         (122,29,38,0,-6),(130,25,34,0,-9),(136,20,26,0,-14),
         (140,13,20,0,-18),(142,5,9,0,-24),(142.7,1,3,0,-25)]
    def sculpture(x,y,z,a,d):
        X=abs(x)
        def hill(u,v,w,h):
            return exp(-((X-u)/w)**2-((z-v)/h)**2)
        relief=(3.12*hill(16,80,14,5)-3.4*hill(17,89,10,6)+
                5.11*hill(21,100,11,8)+1.7*hill(19,108,9,7)+
                8.6*hill(0,95,6.43,14)+7.5*hill(0,103,6.5,5.3)+
                8.12*hill(6.3,104,4,3.4)+1.45*hill(0,106,2,4)+
                2*hill(6,114,10,4)+2.36*hill(0,120,14,5)+
                2.45*hill(0,133,12,6)+.45*hill(1.7,111,1.5,4)-
                1.14*hill(14,115,3.2,3.1))
        return x,y-relief*max(0,cos(a))**.35,z-8
    head=shape(face_rows,skin,62,3,mod=sculpture)
    spec=profile(face_rows)
    def face(x,z,d=0):
        w,h,_,y,_=spec(z)
        X,Y,Z=sculpture(x,y-h*sqrt(max(0,1-(x/w)**2)),z,asin(max(-1,min(1,x/w))),d)
        return X,Y-d,Z
    ear=mat('Warm blush','633324')
    lid=mat('Rose shadow','70331c')
    lip=mat('Vermilion','56251f',0,.47)
    lower=mat('Soft coral','ad5e45',0,.43)
    cocoa=mat('Coffee','341b13',0,.53)
    iris=mat('Hazel','954f18',0,.42)
    pupil=mat('Darkest brown','1e1212',0,.47)
    white=mat('Pearl','fff1d9',0,.28)
    pollen=mat('Mycelium','ffe4b2',.09,.45)
    for s in (-1,1):
        b((35*s,-1,92),(9.5,7.8,14),skin,13,9,(.14,0,.4*s))
        b((39*s,-6,92),(5,3.5,9),ear,10,6,(.09,0,.43*s))
        l([(s*(36+6*sin(i*.3)),-9,92+9*cos(i*.3)) for i in range(14)],1.8,skin,6)
        b((37*s,-7,105),2.38,gold,9,6)
        l([face(x*s,z,d) for x,z,d in [(3.2,106.2,1),(5,105.5,1.65),(7,105.5,1.23),(8.15,106.5,.51)]],
          [.24,.76,.81,.21],cocoa,6,False,2)
    section('Eyes and cheek markings')
    for s in (-1,1):
        def brow(x,z,d): return face(x*s*.791,z,d)
        l([brow(x,z,1.05) for x,z in [(6.5,81),(10,79.7),(16,78),(21.5,77.4),(26.5,78.5),(30,81)]],
          [.86,3.03,3.38,2.84,1.85,.54],cocoa,8,False,3)
        def lens(u,v,d=0):
            w=sin(u*pi)**.77
            x=9+22*u
            z=90.1-1.6*u+(v-.57)*6.47*w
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

        # Pale branching scars spread over both cheeks and into the brow.
        for pattern in [
            [(13,104),(21,100),(30,99),(37,93),(44,92)],
            [(23,100),(29,106),(32,112),(38,115)],
            [(30,99),(37,103),(44,104)],
            [(21,100),(18,97),(15,95)],
            [(27,105),(24,108),(24,114)],
            [(37,94),(40,89),(38,84)],
            [(31,77),(24,72),(20,63)],
            [(33,106),(37,110),(35,114)]]:
            l([brow(x,z,1.11) for x,z in pattern],[.18]+[.87]*(len(pattern)-2)+[.23],pollen,5,False,3)
        for x,z in [(13,104),(33,99),(31,112),(20,96),(20,67),(29,73)]:
            b(brow(x,z,.88),.95,pollen,7,4)
        l([(s*37,-7,105),(s*37,-7,113),(s*36,-8,121)],.84,gold,6)
        b((s*36,-8,119),(1.72,1.6,4.35),resin,9,6)
    section('Lips and expression lines')
    def lips(u,v,top):
        x=(u-.5)*25.8
        n=abs(x/12.9)
        z=120-.66*n**2
        w=(sin(pi*u))**.76
        dz=-(3.21+1.35*exp(-((n-.30)/.17)**2)) if top else 4.15
        return face(x,z+dz*v*w,.61+w*(1.55*sin(v*pi)+1.98*(1-v)))
    for top in (True,False): grid(lambda u,v:lips(u,v,top),24,5,lip if top else lower)
    l([lips(i/22,0,True) for i in range(23)],[.21+.53*sin(pi*i/22) for i in range(23)],cocoa,6)
    for s in (-1,1):
        l([face(x*s,z,.6) for x,z in [(12.3,119),(14.4,119.3),(16.32,122.64)]],[.22,.75,.19],lid,6,False,3)

    section('Swept dreadlocks')
    # The centre part runs from the widow's peak to the three plaits.
    b((0,-3,47),(31,39,14),hairs[0],26,13)
    for i in range(-4,5):
        d=i*.25
        l([(d*13,-41,53-4*abs(d)),(d*14,-36,43),(d*17,-20,37),
           (d*19,3,36),(d*15,24,43),(d*12,43,60)],
           [2.41,3.8,4.52,5.6,6.42,6.72],hairs[abs(i)%3],7,False,3)
    b((0,11,67),(40,43,34),hairs[0],26,17)
    b((0,18,87),(39,39,39),hairs[0],21,16)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section('Swept dreadlocks')
        for i in range(10):
            t=i/9
            p=[(s*x,y,z) for x,y,z in [(2+14*t,-41+6*t,51+2*t),(10+18*t,-35+8*t,44+13*t),
                (18+21*t,-20+8*t,41+21*t),(25+20*t,-2+5*t,40+35*t),
                (28+14*t,22,48+43*t),(18+8*t,46,61+46*t),(6,58,87)]]
            rad=[3,6.5,7.61,8.35,8.73,8.16,6.9]
            l(p,rad,hairs[i%3],8,False,3)
            l([(x+s*w*.56,y-w*.47,z-w*.63) for (x,y,z),w in zip(p,rad)],
                [.24,.97,1.11,1.34,1.08,.87,.23],hairs[3 if i%4==0 else 0],5,False,3)
        for i in range(3):
            p=[(s*x,y+2*i,z+3.1*i) for x,y,z in [(27,-31,58),(38,-19,64),(44,-7,72),(41,8,81),(38,22,86),(29,40,91),(11,58,96)]]
            l(p,[2.1,4.21,6.74,7.15,7.24,6.21,3.42],hairs[i],8,False,3)
        section(side+' living antler')
        def branch(path,widths):
            p=[(s*x,y,z) for x,y,z in path]
            l(p,widths,bark,10,False,4)
            l([(x-s*r*.21,y-r*.94,z-r*.14) for (x,y,z),r in zip(p,widths)],
                [.196*r for r in widths],resin,5,False,4)
        sign=1 if s==1 else -1
        branch([(24,-28,68),(28,-32,64),(36,-34,59),(46,-29,52),
             (52,-18,42),(51,-7,32),(39,2,27),(31,5,21+sign)],[6.35,5.86,4.86,4.25,3.24,2.4,1.88,.18])
        branch([(36,-34,59),(48,-35,55),(55,-33,55),(60,-29,51-sign)],[3.57,2.93,1.77,.16])
        branch([(47,-28,51),(58,-23,41),(64,-17,30),(64,-11,23)],[3.76,3.46,2.31,.72])
        branch([(57,-22,42),(69,-21,38),(77,-19,35-2*sign)],[2.46,1.72,.59])
        branch([(42,1,29),(50,6,25),(54,8,19),(53+sign*2,9,15)],[2.37,2.05,1.53,.21])
        branch([(48,6,27),(56,12,26),(61,15,21)],[1.84,1.13,.14])
        if s>0:
            branch([(64,-16,32),(70,-14,24),(75,-11,22)],[1.79,1.41,.63])
        else:
            branch([(64,-15,28),(61,-12,21),(56,-12,17)],[1.59,1.15,.12])
        for i in range(4):
            p=[(s*(24+i*2),-32-i*.07,66-i*1.3),(s*(22+i*2),-37+2*i,69+i),
               (s*(20+i*3),-39+i*3.1,71+i*2)]
            l(p,[1.55,1.31,.11],resin,6,False,3)
        section(side+' seasonal leaves')
        def blade(start,end,w,c):
            p=Vector((s*start[0],start[1],start[2]))
            q=Vector((s*end[0],end[1],end[2]))
            d=q-p
            v=Vector((-d.z,0,d.x)).normalized()
            def surface(u,t):
                k=sin(pi*t)**.79*(1+.11*cos(t*8*pi))
                return p.lerp(q,t)+v*(w*(2*u-1)*k-.28*w*k)+Vector((0,-3.15*k*(1-abs(2*u-1)),0))
            grid(surface,6,12,c)
            l([surface(.5,i/11) for i in range(12)],.44,light,4)
            for i in [-1,1]:
                for t in (.23,.43,.63):
                    l([surface(.54,t),surface(.5+.39*i,t+.19)],[.38,.13],fold,4)
        if s>0:
            blade((64,-11,23),(50,-10,9),4.96,leaves[2])
            blade((75,-11,22),(95,-6,23),6.34,leaves[1])
            blade((77,-19,33),(92,-25,54),7.46,leaves[0])
        else:
            blade((77,-19,37),(97,-20,43),6.51,leaves[0])
            blade((76,-18,37),(87,-16,30),3.38,leaves[1])

    section('Green shoots and buds')
    for s in (-1,1):
        for j in range(3):
            q=(s*(6+j*7.9),66-j*2,35+9*j)
            l([(s*3,42,62),(s*(4+j*4),56,59+j*1.41),q],[2.32,1.76,.81],bark,7,False,3)
            b(q,(3.7,3.8,6.61),'829539',10,7,(.11,-s*.43,.21))
            b((q[0],q[1]-1,q[2]-3),(2.65,2.76,4.37),'b5b040',9,6)
    l([(0,-36,53),(0,-36,45),(0,-31,34)],[2.42,1.86,.97],bark,7,False,3)
    b((0,-31,32),(4.22,3.84,6.12),'8a9532',11,8)
    b((-.61,-32.8,30),(2.61,2.15,3.58),'bdc654',8,6)
    def braid(points,spins,depth):
        path=profile(points)
        def plait(i,t,h=0):
            x,y,z,r,_=path(t)
            a=t*tau*spins+i*tau/3
            return (x+.56*r*sin(a),y+depth*r*(h+.33*cos(2*a)),z)
        n=int(14*spins)
        for i in range(3):
            l([plait(i,j/n) for j in range(n+1)],[path(j/n)[3]*.54 for j in range(n+1)],hairs[i],8)
            l([plait(i,j/n,.48) for j in range(n+1)],[path(j/n)[3]*.082 for j in range(n+1)],resin if i==0 else hairs[3],5)
        x,y,z,r,_=path(1)
        for h in [-8,5]:
            l([(x+r*1.04*cos(tau*j/24),y+r*.83*sin(tau*j/24),z+h) for j in range(24)],1.65,gold,6,True)
        l([(x,y,z-8),(x,y,z+6)],r,bark,16)
        for i in range(7):
            a=tau*i/7
            l([(x+d*r*cos(a),y+d*r*sin(a)*.69,z+h) for d,h in [(.4,6),(.98,23),(.86,41),(.45,55),(.19,68+i)]],
              [2.3,3.16,2.3,1.46,.16],hairs[i%4],6,False,2)

    section('Rear plait and woven tendril')
    braid([(0,0,44,73,11),(.17,0,62,102,22),(.34,0,72,138,20),
        (.57,0,89,189,18),(.81,0,86,244,14),(1,0,83,279,8)],3.49,1)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' shoulder plait')
        braid([(0,32*s,28,81,8),(.23,43*s,43,116,11),(.51,48*s,55,152,11),
               (.78,46*s,66,191,8),(1,39*s,71,216,6)],2.8,1)
        for j in (0,1):
            t=j*5
            l([(s*x,y+t,z+2*t) for x,y,z in [(34,4,91),(43,14,109),(45,32,126),
                (53,45,148),(56,60,167),(51,66,189),(45,71,220),(47,72,231)]],
                [3,5.7,5.1,4.63,4.11,3.86,2.31,.11],hairs[j+1],6,False,4)

    lower_nail=lower
    section('Clavicles and abdomen')
    body=[(154,21,24,0,1),(162,33,30,0,0),(172,59,39,0,1),(182,78,43,0,0),
         (190,82,46,0,0),(207,77,49,0,-1),(223,72,56,0,-4),
         (240,68,64,0,-8),(253,66,64,0,-8),(265,61,55,0,-5),
         (278,56,47,0,-4),(296,52,43,0,-3),(314,51,43,0,-2),
         (330,55,46,0,-2),(351,63,52,0,-1),(363,66,53,0,0),(378,64,51,0,0)]
    def anatomy(x,y,z,a,d):
        k=max(0,cos(a))
        chest=exp(-((z-245)/27)**2)*(7.31*exp(-(x/15)**2)-5.8*exp(-((abs(x)-29)/24)**2))
        navel=exp(-((z-330)/4.21)**2-(x/3.51)**2)
        core=exp(-((z-313)/21)**2)*(1.72*cos(x*.22)+2.4*sin(z*.13))
        return x,y+(chest+core+navel*3.86)*k**.66,z
    torso=shape(body,skin,52,2,mod=anatomy)
    for s in (-1,1):
        l([torso(s*a,t,d) for a,t,d in [(.09,182,.3),(.28,178,.2),(.46,177,.21),(.74,179,.26)]],
          [.24,1.63,1.47,.24],skin,7,False,4)
        l([(s*19,-15,130),(s*16,-21,150),(s*12,-28,165),(s*8,-37,177)],
          [1.71,2.1,1.57,.14],skin,6,False,3)
    b(torso(0,330,4.92),(2.56,1.69,2.8),lid,11,7)
    l([torso(.061*sin(t),330+3.46*cos(t),1.81) for t in [-1.57+j*.39 for j in range(9)]],.95,skin)

    section('Overlapping rust wrap')
    # Two broad laps cross the chest. The selvedge gathers above the navel.
    def panel(s,u,t,h=0):
        z=195+t*84
        start=.48-.93*t
        a=s*(start+u*(1.015-start))
        k=max(0,cos(a))**4
        return torso(a,z,h+(1.71 if s<0 else 3.8)+(1.12 if s<0 else 1.48)*k+.53*sin(105*t+8*a))
    for s in (-1,1):
        grid(lambda u,v:panel(s,u,v),40,33,rust)
        l([panel(s,0,i/40,.81) for i in range(41)],2.04,fold,6)
        l([panel(s,.018,i/40,1.21) for i in range(41)],1.26,ridge)
        for k in range(4):
            path=[panel(s,.712*j/16,.906-.071*k-.171*j/16,1.21) for j in range(17)]
            l(path,[.31+1.5*sin(j*pi/16) for j in range(17)],ridge if k%2 else fold)
    def sash(u,t,h=0):
        a=u*tau
        z=268+24*t-7*sin(a)
        return torso(a,z,3.8+3.46*max(0,cos(a))**4+h+1.51*sin(4*pi*t+sin(2*a)))
    grid(sash,44,12,rust,True)
    for t,col,r in [(0,fold,1.81),(.19,ridge,1.34),(.56,fold,1.14),(.95,fold,1.72)]:
        l([sash(i/56,t,.66) for i in range(56)],r,col,5,True)
    section('Gathered side knot and tails')
    b((22,-68,280),(11,12,11),fold,14,9)
    for i in range(3):
        l([(14+4*i,-62,271),(14+4*i,-74,272),(18+4*i,-79,277),
           (23+4*i,-77,286),(25+4*i,-67,289)],[2.1,3.4,4.35,3.86,1.67],rust if i!=1 else ridge,7,False,3)
    for j in range(2):
        def ribbon(u,t,d=0):
            w=8.67*(1-t**4)+.41
            x=23+13*t+4*t*t+j*9*sin(pi*t)+w*(u*2-1)
            y=-70+5*t-4*sin(pi*t)-3.4*sin(2*tau*u+t*4)-d
            return (x,y,283+(82-22*j)*t+9*(u-.5)*t)
        grid(ribbon,13,22,rust if j==0 else fold)
        for u in (0,.58,1):
            l([ribbon(u,i/21,.91) for i in range(22)],1.21,ridge if u else fold,5)

    # A reusable stem fragment for the long rear vines, cuffs and front.
    def vine(f,span,col,tip,mirror=1,wide=1):
        def p(x,t,h=0):return f(x*mirror*wide,t,h)
        def x(t):return 5.77*sin(t*.051+.72)+2.6*cos(.077*t)
        n=int(span/5)
        l([p(x(t),t,1.11) for t in (span*i/n for i in range(n+1))],1.53,col)
        for i in range(int(span/12)):
            side=(-1)**i
            t=span-5-i*12.01
            if t<15:break
            h=10+6*sin(1.7*i)**2
            q=x(t)+side*h
            l([p(x(t),t,1.14),p(q-side*6,t-5,1.37),p(q,t-14,1.24)],
              [1.42,1.09,.52],col,5,False,2)
            leaf(p,q-side*4,t-8,q+side*2,t-21,3.23,col,1.72,side*1.57)
            leaf(p,q-side*5,t-7,q+side*4,t-12,2.68,tip,1.54,side*1.72)
            if i%3==0:
                l([p(q-side*3+side*6.1*cos(k*.38),t-15-6*sin(k*.38),1.47) for k in range(10)],
                    1.03,col,4)
                b(p(q-side*8,t-16,1.61),1.66,tip,7,4)
        leaf(p,x(17),17,2,1.9,3.21,tip,1.56,1.7)
    # A single back slit rises from the two pointed peplum corners.
    jacket=[(145,36,33,0,1),(154,35,32,0,1),(163,37,35,0,1),
          (172,67,48,0,1),(181,85,51,0,1),(190,93,57,0,1),(209,87,61,0,0),
          (225,83,68,0,-4),(241,80,78,0,-8),(254,78,78,0,-8),(269,73,67,0,-6),
          (281,69,59,0,-3),(296,63,55,0,-2),(313,62,54,0,-1),(329,68,58,0,-1),
          (345,76,73,0,0),(361,83,77,0,1),(376,89,80,0,2),(386,88,84,0,3)]
    cut=profile(jacket)
    def vent(z):
        return max(.058+.033*exp(-((z-153)/25)**2),.052+(z-319)*.00184)
    def opening(z):
        return .685+.125*exp(-((z-298)/61)**2)-.168*exp(-((z-198)/42)**2)
    section('Centre back facing')
    def facing(u,t):
        z=150+168*t
        w,h,x,y,_=cut(z)
        a=(u-.5)*.24
        return (w*sin(a),y+(h-1.6)*cos(a),z)
    grid(facing,4,36,shade)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' split jacket')
        def coat(a,z,d=0):
            w,h,x,y,_=cut(z)
            p=anatomy(s*(w+d)*sin(a),y-(h+d)*cos(a),z,a,d)
            return p
        def piece(u,t,d=0):
            top=149+5*cos(pi*u)
            hem=326+55*(u**1.58)+5*sin(u*pi*1.6)
            z=top+t*(hem-top)
            a=opening(z)*(1-u)+u*(pi-vent(z))
            return coat(a,z,d)
        grid(piece,36,42,reed)
        for u in (0,1):
            grid(lambda i,j:piece(u,j,-4*i),3,41,fern)
            l([piece(u,i/52,.74) for i in range(53)],2.9,linen,6)
            l([piece(abs(u-.026),i/52,.84) for i in range(53)],1.26,shade,5)
        for t in (0,1):
            grid(lambda i,j:piece(i,t,-4*j),38,2,fern)
            l([piece(i/46,t,.74) for i in range(47)],2.65,linen,6)
            l([piece(i/46,abs(t-.022),.74) for i in range(47)],1.33,shade,5)
        l([coat(2.04+.001*(z-178),z,.82) for z in range(178,344,4)],1.29,shade)
        b(coat(1.06,161,1.81),3.56,gold,9,6)
        b(coat(1.17,161,1.81),2.64,brass,9,6)
        section(side+' back embroidery')
        def back(x,t,h):
            z=187+t
            a=pi-vent(z)-(.456+.064*sin(.037*t))-(x/cut(z)[0])
            return coat(a,z,.78+h)
        vine(back,169,red if s>0 else linen,scarlet if s>0 else ivory,1,1.09)
        section(side+' front embroidery')
        def front(x,t,h):
            z=182+t
            a=opening(z)+(.325+.038*cos(.026*t))+(x/cut(z)[0])
            return coat(a,z,1.12+h)
        vine(front,101,red,scarlet,1,.76)
        def inner(x,t,h):
            return front(x-12,t+13,h+.41)
        vine(inner,90,linen,ivory,-1,.49)
        section(side+' flared three quarter sleeve')
        def crumple(x,y,z,a,h):
            k=exp(-((z-302)/38)**2)
            v=k*(1.73*sin(3*a+.18*z)+.94*cos(.23*z+5*a+s))+.67*sin(6*a-.016*z)
            return x+sin(a)*v,y-cos(a)*v,z+k*3.3*cos(3*a+.18*z+s)
        arm=shape([(182,6,10,s*82,2),(187,12,18,s*84,2),(196,18,24,s*85,1),
               (207,21,27,s*85,1),(227,22,29,s*86,1),(249,20,26,s*88,3),(274,20,24,s*94,5),
               (293,19,23,s*99,6),(306,22,25,s*103,5),(318,21,25,s*106,4),
               (333,22,24,s*110,1),(354,23,24,s*114,-4),(371,25,26,s*116,-8),
               (389,26,27,s*117,-12),(398,26,27,s*117,-13)],reed,30,2,mod=crumple)
        def sleeve(a,z,h=0):return arm(s*a,z,h)
        for z,r,c in [(397,2.86,linen),(391,1.36,shade),(389,.89,fern)]:
            l([sleeve(j*tau/38,z,1.01) for j in range(38)],r,c,5,True)
        l([sleeve(-1.32,z,1.1) for z in range(221,398,5)],1.27,shade)
        section(side+' climbing sleeve embroidery')
        def upper(x,t,h=0):return sleeve(.71+x/21,t+208,h+.63)
        def lower_spray(x,t,h=0):return sleeve(.41+x/23,t+285,h+.79)
        vine(upper,108,red,scarlet,-1,.83)
        vine(lower_spray,92,linen,ivory,1,.75)
        for a in range(5):
            leaf(lambda x,y,h:sleeve(x/22,y,h+1),10,382,-15+13*a,359+10*sin(a*.86),
                  3.19,red,1.58,2.2*(a-2))
        section(side+' hand and forearm')
        shape([(361,18,17,s*115,-7),(384,17,17,s*117,-10),(400,16,16,s*118,-15),
               (416,14,15,s*122,-19),(437,11,12,s*126,-23),(451,11,12,s*127,-25),
               (463,12,12,s*127,-25)],skin,20,2)
        hands(s,127,-25,450,skin,lower_nail)

    section('Saddle breeches')
    seat=shape([(341,60,54,0,0),(359,64,57,0,0),(376,72,64,0,1),(401,81,69,0,4),
                (423,78,65,0,5),(439,54,54,0,3),(449,29,39,0,2),(453,8,17,0,1)],leather,32,2)
    for a in (0,pi):
        l([seat(a,t,1.21) for t in range(355,451,4)],1.27,suede)
    l([seat(.16,t,1.36) for t in range(361,421,4)]+[seat(0,431,.91)],1.21,suede)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' suede thigh and saddle patch')
        def wrinkle(x,y,z,a,d):
            k=exp(-((z-623)/40)**2)
            r=k*(1.84*sin(.31*z+3*a+s)+1.08*cos(4*a-.16*z))+.74*sin(4*a-.012*z)
            return x+sin(a)*r,y-cos(a)*r,z+4.71*k*cos(a*3+z*.13+s)
        leg=shape([(359,19,39,s*35,2),(383,33,54,s*38,4),(403,40,62,s*41,7),
              (423,44,66,s*43,6),(449,47,64,s*46,4),(474,46,60,s*48,1),
              (508,43,54,s*50,-3),(545,37,47,s*52,-6),(571,32,43,s*53,-8),
              (588,28,37,s*54,-10),(601,29,35,s*54,-11),(610,26,33,s*55,-10),
              (621,27,34,s*56,-7),(631,28,32,s*57,-3),(642,27,30,s*58,0),
              (650,28,28,s*60,2),(663,25,26,s*62,4),(684,23,24,s*63,5)],leather,32,2,mod=wrinkle)
        def thigh(a,z,d=0):return leg(a*s,z,d)
        for a in (.27,pi-.39):
            l([thigh(a,z,1.19) for z in range(378,663,4)],1.31,suede)
        arc=profile([(470,.001),(485,.49),(511,.88),(539,1.26),(571,1.34),(608,1.19),(640,.81),(663,.57)])
        def patch(u,t):
            z=472+t*187
            return thigh(-1.57+arc(z)[0]*(u*2-1),z,1.7)
        grid(patch,19,27,suede)
        for u in [0,1]:l([patch(u,t/36) for t in range(37)],1.55,thread)
        for a in (.81,pi-.91):
            l([thigh(a+.014*i,375+3*i,1.52) for i in range(19)],2.67,chestnut)
            l([thigh(a+.063+.014*i,375+3*i,1.58) for i in range(19)],1.21,thread)
        section(side+' tall riding boot')
        boot=shape([(664,29,30,s*64,6),(686,31,34,s*65,7),(716,32,36,s*66,7),
                   (742,30,34,s*67,5),(770,24,29,s*67,4),(787,23,27,s*68,3),
                   (804,20,22,s*69,2),(812,22,25,s*70,0),(821,19,22,s*70,0),
                   (830,22,24,s*71,-1),(841,19,23,s*71,-1),(848,21,25,s*72,-2),
                   (863,20,24,s*72,-3),(879,20,24,s*72,-3),(895,20,24,s*72,-3)],chestnut,28,2)
        def bootleg(a,z,h=0):return boot(a*s,z,h)
        def cuff(u,t,d=0):
            a=u*tau
            z=671-10*sin(a)+t*(55+15*cos(a))
            x,y,Z=bootleg(a,z,d+2)
            return x,y,z
        grid(cuff,34,11,chestnut,True)
        for t,r,c in [(0,2.22,thread),(.06,1.35,brandy),(1,1.64,brandy)]:
            l([cuff(i/40,t,1) for i in range(40)],r,c,6,True)
        for a in (.21,1.61,pi):
            l([bootleg(a,z,3.12 if z<724 else 1.03) for z in range(680,882,6)],1.27,brandy)
        for z in (809,827,842):
            l([bootleg(i*.29,z+4*cos(i*.61+s),1.37) for i in range(-5,6)],
                [.25,1.11,1.41,1.72,2.11,1.81,1.76,1.5,1.33,.75,.17],brandy)
        def foot(x,y,z):return (s*(72+.789*x-y*.105),y*.912+x*.103,z)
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

    section('Tooled leather belt')
    def belt(a,t,h=0):
        return seat(a,t,h+3.52)
    grid(lambda u,t:belt(u*tau,344+23*t),42,4,chestnut,True,True)
    for z,col,r in [(344,tar,1.82),(348,thread,.86),(364,thread,.88),(367,tar,1.96)]:
        l([belt(tau*j/44,z,1.11) for j in range(44)],r,col,6,True)
    for a in [.91,-.91,2.43,-2.43,pi]:
        grid(lambda u,t:belt(a+.14*(u-.5),342+27*t,3.91),4,5,suede)
        for i in [-1,1]:
            l([belt(a+i*.071,z,4.1) for z in range(342,371,4)],1.09,brandy)
    section('Round flower buckle')
    b((0,-63,357),(21,7,16),brass,24,12)
    l([(19.45*sin(tau*i/32),-68,357+14*cos(tau*i/32)) for i in range(32)],2.12,gold,6,True)
    def stamp(x,z,h=0):return (x,-69.4-h,357+z)
    for i in range(10):
        a=tau*i/10
        leaf(stamp,0,0,14.2*sin(a),10.57*cos(a),2.25,gold,1.64,.72)
    b((0,-72,357),3.13,light)
    for a in [-.67,-.44,.44,.67]:
        b(belt(a,356,1),2.08,tar,9,6)
