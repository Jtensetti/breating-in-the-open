"""431 · The Harvest Dancer. Coordinates follow the plate from crown to shoe."""
from form import *

U = .002015
def xyz(p):
    return (p[0]*U,p[1]*U,(866-p[2])*U)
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
def bloom(f,x,y,s,gold,petal,light):
    for sign in (-1,1):
        for offset,dy,w,co in [(1,.58,.164,petal),(.56,.94,.18,light)]:
            leaf(f,x+sign*.055*s,y,x+sign*s*offset,y-dy*s,s*w,co,.1*s,sign*(-.1*s))
    leaf(f,x,y,x,y-s*1.25,s*.207,petal,.145*s)
    leaf(f,x,y,x,y-s*1.05,s*.065,gold,.17*s)
    b(f(x,y,1.2),(.235*s,.155*s,.15*s),gold,10,6)
def sprig(f,x,y,s,gold,petal,light,full=True):
    l([f(x+i*s,y+j*s,1.0) for i,j in [(0,0),(-.04,-.73),(.03,-1.7),(0,-2.36)]],max(.67,.074*s),gold,6,False,3)
    bloom(f,x,y-2.37*s,s,gold,petal,light)
    for sign in (-1,1):
        for h in ([.1,1.12] if full else [.43]):
            l([f(x+sign*s*dx,y-(h+dy)*s,.9) for dx,dy in [(0,0),(.37,.69),(.94,1.01)]],max(.5,.049*s),gold,5,False,3)
            leaf(f,x+sign*.45*s,y-(h+.76)*s,x+sign*1.58*s,y-(h+1.23)*s,.18*s,light,.075*s,-sign*.135*s)
            leaf(f,x+sign*.7*s,y-(h+.91)*s,x+sign*1.12*s,y-(h+1.59)*s,.137*s,gold,.085*s,-sign*.115*s)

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

def build(raised_hood=True):
    rng=random.Random(431)
    wine=mat('Madder velvet','982e26',0,.78)
    poppy=mat('Vermilion wool','b43a2e',0,.72)
    ruby=mat('Russet lining','671c1b',0,.75)
    maroon=mat('Hood shadows','42161b')
    dark=mat('Laced plum bodice','462127',0,.59)
    night=mat('Indigo violet','392644',0,.65)
    ink=mat('Nightfall','20162c',0,.68)
    brass=mat('Bronze','b9742a',.48,.29)
    amber=mat('Woven ochre','d88828',.13,.53)
    flax=mat('Silk stitch','ffdfa1',.08,.46)
    gold=mat('Spun gold','f6b957',.34,.4)
    cream=mat('Ivory linen','ffe0bc',0,.78)
    moss=mat('Moss braid','73926d')
    pine=mat('Spruce yarn','3a6157')
    orange=mat('Burnt orange','d46234')
    peach=mat('Summer wheat','f9ba76')
    light=mat('Chiffon','ffd69d',0,.8)
    leather=mat('Soft leather','ae5038')
    strap=mat('Oiled lace','c87844')
    sole=mat('Pressed hide','63382d')
    spark=mat('Stardust','ffd698',.23,.43)
    lavender=mat('Iris flecks','b586ba')
    porcelain=mat('Pearl mask','ffe4bc',.03,.44)
    snow=mat('Highlight','fff3d4',.05,.34)
    socket=mat('Obsidian','0d0a11',.04,.22)
    aqua=mat('Blue inlay','29f7f1',.19,.25)
    def dust(f,a0,a1,z0,z1,n):
        for i in range(n):
            a=rng.uniform(a0,a1);z=rng.uniform(z0,z1)
            r=rng.uniform(.36,1.05)
            b(f(a,z,.15),r,spark if i%4 else lavender,5,3)
            if i%22==0:
                l([f(a,z-r*2),f(a,z,.56),f(a,z+r*2)],[.12,.7,.12],flax,4)
    def fret(f,n):
        # A two-colour tablet-woven band with a gold lozenge in each repeat.
        for j in range(n):
            pts=[f((j+x)/n,y,1.03) for x,y in [(0,.5),(.5,.91),(1,.5),(.5,.09)]]
            l(pts,1.05,flax,4,True)
            p=f((j+.5)/n,.5,1.6)
            b(p,2.1,orange if j%2 else moss,6,4)
    section('Seat of the dance skirt')
    shape([(300,48,42),(340,58,50),(385,76,63,0,4),(422,82,63,0,6),(451,66,55,0,6),(456,38,35)],dark,32,1)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' leg')
        leg=shape([(353,27,38,32*s),(398,40,58,37*s,5),(436,43,59,39*s,4),
            (465,42,55,38*s,1),(504,37,48,35*s,-1),(537,31,37,33*s,-9),(562,27,31,31*s,-13),
            (583,26,32,31*s,-14),(609,25,30,31*s,-4),(642,28,33,31*s,6),(670,30,35,31*s,10),
            (699,27,32,30*s,10),(740,21,26,26*s,7),(773,16,19,23*s,3),
            (797,14,17,21*s,1),(815,15,18,21*s),(835,15,20,21*s,0),(849,15,19,21*s,-2)],night,24)
        dust(leg,-1.7,1.7,469,800,160 if s>0 else 38)
        section(side+' dance slipper')
        def foot(x,y,z):
            return (s*(21+x-y*.114),y+x*.114,z)
        shoe=profile([(-93,3,852,860),(-89,13,847,862),(-78,19,843,862),(-64,21,840,862),
             (-54,21,837,862),(-39,19,832,861),(-25,17,822,860),(-8,16,816,859),
             (8,17,816,858),(19,15,830,858),(23,11,836,858),(26,1,845,857)])
        def vamp(u,v,h=0):
            y=-93+119*v
            w,t,q,*_=shoe(y)
            a=u*tau
            return foot((w+h)*sin(a),y,t+(q-t)*(1-max(0,cos(a))**.81)-h*cos(a))
        def welt(u,v):
            y=-93+119*v;w,t,q,*_=shoe(y)
            return foot((w+1)*sin(u*tau),y,(q-2)+(868-q)*(.5-.5*cos(u*tau)))
        grid(vamp,22,22,lambda u,v: leather if v<.23 or (min(u,1-u)>.15 and v>.70) else night,True,True)
        grid(welt,16,19,sole,True,True)
        for k in (-1,1):
            l([vamp(k*.242,i/22,.6) for i in range(23)],1.36,strap)
            l([vamp(k*(.04+.133*v),.208+.72*v,1.05) for v in [j/21 for j in range(22)]],1.46,strap)
            l([vamp(k*(.18-.37*v),.26+.36*v,1.8) for v in [j/18 for j in range(19)]],1.9,strap)
            l([leg(k*(i/26*tau+.44),786+i*1.52,1.2) for i in range(27)],2.1,strap)
        l([vamp(i/24,.22,1) for i in range(25)],1.38,strap)
        loop(leg,790,2,strap,1.5)
        loop(leg,792,.8,flax,1.8)
        b(leg(.71*s,802,2.2),2.6,brass,9,5)

    # The long underlayer passes around the back. A second panel wraps
    # diagonally from the left hip and rises over the working knee.
    skirt=profile([(325,58,55),(345,67,61),(375,84,71),(407,96,79),(448,99,81),
                   (493,100,81),(565,102,79),(647,109,84),(716,112,89),(800,123,95)])
    def cloth(a,z,d=0):
        x,y,*_=skirt(z)
        v=(z-325)/480
        amp=d+(1.6+2.4*v)*cos(a*15+.009*z)+1.2*sin(a*22-.008*z)+1.1*cos(a*7)
        return (x+amp)*sin(a),5-(y+amp)*cos(a),z
    def under(u,v,d=0):
        slit=max(0,min(1,(v-.31)*1.99))**.8
        a=.476+slit*.26+u*(tau-slit*.775)
        h=790-82*max(0,cos(a+.45))**2+10*sin(3*a+.1)+8*cos(4*a)
        z=324+v*(h-324)
        return cloth(a,z,d)
    def outer(u,v,d=0):
        # The two edges meet at the hip knot and part over the left knee.
        t=max(0,min(1,(v-.32)/.68))
        right=.516+.29*t*t
        left=.512-.952*t
        a=right+u*(tau+left-right)
        hemlines=profile_outer(u)[0]
        z=327+(hemlines-327)*v
        return cloth(a,z,d+8+1.93*sin(13*a+.013*z))
    profile_outer=profile([(0,653),(.06,704),(.17,655),(.26,581),
              (.395,666),(.49,712),(.502,648),(.63,596),(.73,630),
              (.86,592),(.94,548),(1,478)])
    def stripe(u,v):
        j=int(u*88)%4
        return (orange,'df7942',peach,light)[j]
    for layer,name in [(under,'Long striped underskirt'),(outer,'Crossed and lifted overskirt')]:
        section(name)
        grid(layer,88,22,stripe)
        l([layer(i/132,1,.65) for i in range(133)],1.85,peach)
        l([layer(i/132,.982,1) for i in range(133)],.97,amber)
        for i in range(85):
            p=Vector(layer(i/85,1,.34))
            l([p,p+Vector((.45,0,rng.uniform(1.7,4.7)))],[.78,.51],flax,4)
        for u in (0,1):
            r=1 if u==0 else -1
            l([layer(u,j/41,1.03) for j in range(42)],2,light)
            l([layer(u+r*.014,j/41,1) for j in range(42)],1.39,flax)
            for i in range(22):
                l([layer(u+r*(.003 if j%2==0 else .011),(i+j*.5)/22,1.55) for j in range(3)],.89,moss if i%2 else wine,4)
    section('Broad folded side sash')
    def apron(u,v,d=0):
        a=2*pi*u
        t=326+v*(58-36*sin(a+.25)+5*sin(2*a+.42))
        return cloth(a,t,d+14+v*1.5)
    grid(apron,68,4,wine,True)
    for v in (.04,.21,.76,.98):
        l([apron(j/90,v,1.1) for j in range(90)],2 if v in (.04,.98) else 1.18,amber,6,True)
    fret(apron,25)
    def belt(u,v,d=0):
        a=tau*u
        t=301+v*43+4*sin(2*a-.9)
        k=4*v+3*sin(pi*v)+2.5*sin(2*pi*v+3*a)
        return (61+k+d+9*v)*sin(a),-(55+k+d+10*v)*cos(a),t
    grid(belt,64,7,pine,True)
    for v in (.04,.25,.8,1):
        l([belt(j/90,v,1.6) for j in range(90)],3 if v in (.04,1) else 1.87,amber,6,True)
    fret(lambda u,v,d:belt(u,.16+v*.74,d),17)
    section('Hip knot and fringed ends')
    b((59,-56,349),(17,14,17),amber,18,10,(0,.47,0))
    for j in range(-2,3):
        l([(45+j*3,-58,338),(48+j*4,-68,345),(58+j*4,-70,353),(69+j*3,-60,361)],2.44,orange if j%2 else flax,6,False,3)
    for i in range(2):
        def tassel(u,v,d=0):
            return (60+(u-.5)*(19+21*v)+(13+21*i)*v+8*sin(v*pi),
                    -61-12*sin(pi*v)-14*v+11*u+1.9*sin(u*12-v*5)-d+16*i,
                    349+v*(121+58*i+32*(u-.5)))
        grid(tassel,24,17,orange if i else pine)
        for u in (0,1):
            l([tassel(u,k/20) for k in range(21)],1.88,amber)
        fret(lambda u,v,d:tassel(.5+(v-.5)*.81,u,d),7)
        for k in range(14):
            p=Vector(tassel(k/13,1))
            l([p,p+Vector((1,1,6)),p+Vector((rng.uniform(-1,4),2,rng.uniform(12,21)))],[1.56,1.21,.66],amber,5)


    section('Shoulders and chest')
    def form_bust(x,y,t,a,d):
        v=max(0,cos(a))
        return x,y+v*v*exp(-((t-222)/28)**2)*(10*exp(-(x/9)**2)-7.2*exp(-((abs(x)-26)/19)**2)),t
    bust=shape([(112,25,24,0,2),(135,25,24),(147,33,30),(157,55,35),(167,73,42),
        (180,84,48),(193,80,57,0,-1),(208,74,63,0,-5),(223,73,68,0,-9),
        (237,69,67,0,-9),(253,61,58,0,-5),(270,56,48),(306,49,43)],night,46,2,mod=form_bust)
    dust(bust,-.8,.8,159,236,136)
    section('Laced bodice')
    bodice=shape([(222,72,76,0,-9),(229,73,76,0,-10),(237,70,75,0,-10),
                  (250,67,69,0,-9),(272,60,55,0,-3),(298,55,47),
                  (311,56,48),(323,60,50)],dark,44,2,mod=lambda x,y,t,a,d:(x,y,t+9*max(0,(246-t)/24)*max(0,cos(a))**2))
    loop(bodice,222,2.2,maroon)
    for s in (-1,1):
        l([bodice(s*(.339-.0021*(t-222)),t,1.3) for t in range(222,306,4)],1.35,ruby)
        for i in range(6):
            t=228+14*i
            p=bodice(s*(.31-.025*i),t,2)
            b(p,3.8,brass,9,5)
            b((p[0],p[1]-1.7,p[2]),2.4,ink,8,5)
            if i<5:
                l([bodice(s*(.31-.025*(i+k/7))*(1-2*k/7),t+14*k/7,4.7+s*.7) for k in range(8)],1.37,gold)
    section('Embroidered jacket')
    coat=profile([(141,37,34),(154,71,43),(168,89,52),(182,94,58),(207,85,72),
             (224,83,79,0,-9),(241,78,79,0,-8),(251,74,72,0,-7),(271,68,62),(296,71,57)])
    def panel(u,v,d=0):
        t=142+v*151
        cut=.66-.42*max(0,v-.62)+.029*cos(v*pi*3)
        a=cut+u*(tau-2*cut)
        x,y,c,e,*_=coat(t);k=1.42*sin(11*a+.02*t)+d
        return (x+k)*sin(a),e-(y+k)*cos(a),t-8*v*v*cos(a)
    grid(panel,68,17,wine)
    for v in (.04,.94,.995):
        l([panel(j/96,v,1.4) for j in range(97)],2 if v>.98 else 1.24,gold)
    for s,side in [(-1,'Right'),(1,'Left')]:
        u=0 if s==1 else 1
        for d,c,r in [(0,amber,2.3),(.009,flax,.91),(.089,orange,1.12)]:
            l([panel(u+s*d,k/40,1.1) for k in range(41)],r,c)
        def lapel(x,z,d):return panel(u+s*(.041+x/449),(z-142)/151,d+1)
        for n in range(5):
            z=277-21*n
            l([lapel(-1,z,1.3),lapel(2,z-9,1.3),lapel(-1,z-21,1.3)],1.53,flax,5,False,3)
            for k in (-1,1):
                leaf(lapel,1,z-5,k*12,z-18-(3 if k>0 else 0),3.1,moss if (n+k)%2 else gold,1.46,-k*1.3)
        bloom(lapel,1,173,10,gold,orange,flax)
        section(side+' linen sleeve')
        puff=shape([(232,22,25,s*90,1,1.4),(265,28,30,s*98,0,1.9),(296,36,37,s*108,0,2.6),
          (329,41,43,s*114,1,3.6),(345,37,39,s*116,1,3),(358,28,31,s*119,1,2),
          (367,18,23,s*121,0,1.5),(380,16,18,s*124,-1,.4)],cream,44,2,13,
          lambda x,y,t,a,d:(x,y,t-6*s*sin(a)))
        for j in range(13):
            a=(j*tau-2.0)/13
            l([puff(a-.00042*(t-317),t,.42) for t in range(252,368,7)],.85,light,4)
        section(side+' flowered cap sleeve')
        cap=shape([(163,13,16,s*73,1),(168,23,26,s*78,1),(184,28,38,s*85,1),
                   (216,30,39,s*88,1),(239,31,37,s*91,2),(255,34,41,s*94,3),(265,37,43,s*96,2)],
                  wine,40,2,mod=lambda x,y,t,a,d:(x,y,t-13*s*sin(a)*(t-164)/101))
        for t,r,c in [(254,1.36,gold),(261,1.35,flax),(265,2.25,ruby)]:loop(cap,t,r,c,.83)
        for j in range(19):
            a=tau*j/19
            b(cap(a,258,1),1.45,gold,6,4)
        for a in (1.13,3.54):
            def stamp(x,t,d):return cap(s*(a+x/32),t,d+1)
            sprig(stamp,0,250,18.3,flax,orange,moss)
        section(side+' brocade cuff')
        cuff=shape([(357,20,22,s*122),(362,21,24,s*123),(378,19,21,s*128),(383,20,22,s*129)],
                   orange,28,2,mod=lambda x,y,t,a,d:(x,y,t-5*s*sin(a)))
        for t,r,c in [(358,2.2,amber),(361,1.2,flax),(379,1.6,gold),(383,1.43,dark)]:loop(cuff,t,r,c,.3)
        fret(lambda u,v,d:cuff(u*tau,362+v*16,d),8)
        section(side+' speckled wrist and hand')
        wrist=shape([(373,15,16,s*128),(389,15,16,s*132),(410,12,13,s*139,-4),
                    (424,12,13,s*141,-6),(441,12,14,s*141,-7)],night,24,2)
        dust(wrist,0,tau,380,434,60)
        hands(s,141,-6,430,night,flax)
    section('Jacket back flower')
    def back(x,z,d):return panel(.5+x/389,(z-142)/151,d+1.31)
    sprig(back,0,281,22,flax,orange,moss)
    for s in (-1,1):
        l([back(s*x,z,1.66) for x,z in [(0,278),(16,257),(27,242),(31,224),(42,211),(56,202)]],1.53,gold,5,False,3)
        for i,(x,z) in enumerate([(9,268),(17,255),(25,242),(34,225),(42,214)]):
            leaf(back,s*x,z,s*(x+16),z-6,3,moss,1.89,-s*1.6)
            leaf(back,s*x,z,s*(x-3),z-14,2.5,gold,1.86,s*1.43)
    section('Saffron neck wrap')
    shape([(118,26,29),(126,28,32),(143,31,34),(154,37,38),(161,34,39)],amber,36,2)
    for j in range(6):
        def fold(a,t):
            z=122+j*6.2+t*9+4*sin(2*a+j*.9)+4*cos(a)
            r=27+2.55*j+2.25*sin(t*pi)+1.2*cos(a*3+2*t)
            return (r*sin(a),-(r+4)*cos(a),z)
        grid(lambda u,v:fold(u*tau,v),36,4,amber if j%2 else 'b6641a',True)
        l([fold(i*tau/42,.92) for i in range(42)],1.26,gold,5,True)
    section('Head and ears')
    skull=shape([(16,5,5,0,6),(20,19,22,0,5),(30,30,33,0,3),(47,38,43,0,2),(67,41,46,0,1),
        (81,40,47),(97,36,42,0,-3),(113,31,36,0,-7),(126,21,27,0,-13),(131,14,17,0,-24)],night,34,2)
    dust(skull,0,tau,21,124,106 if raised_hood else 245)
    for s in (-1,1):
        b((39*s,0,83),(6,9,14),night,16,9,(.14,0,.24*s))
        b((41*s,-5,83),(4,6,10),ink,12,7,(.14,0,.24*s))
    section('Folded nape')
    def hoodback(u,v,d=0):
        x=(u-.5)*140
        return x,55-28*(x/70)**2+15*sin(v*pi)+8*v+d,133+65*v-22*v*(x/70)**2+8*sin(pi*u)
    grid(hoodback,32,8,wine)
    for i,c,r in [(.09,maroon,7),(.26,ruby,8),(.65,poppy,6),(1,ruby,5)]:
        l([hoodback(j/48,i) for j in range(49)],r,c,8)
    for v in (.721,.931):l([hoodback(j/48,v,1.49) for j in range(49)],1.36,gold)
    fret(lambda u,v,d:hoodback(u,.73+.2*v,d),11)
    if raised_hood:
        section('Raised hood')
        # Crown through the shoulders. The face is completely open, with
        # the lining and the outer band meeting along the brow.
        prof=profile([(0,4,17,-8,.024),(7,25,42,-5,.34),(22,39,54,0,.79),
            (47,49,58,1,.958),(73,56,63,1,.954),(95,62,64,3,.94),
            (110,58,59,2,.997),(124,64,56,0,.96),(134,73,55,2,.94),
            (143,78,60,4,.83),(157,80,62,4,.57),(171,70,56,4,.55)])
        def hood(u,v,d=0):
            t=171*v**1.5
            w,r,y,cut,_=prof(t)
            a=cut+u*(tau-2*cut)
            k=d+min(1,t/45)*((1.3+t*.009)*sin(9*a+.019*t)+1.4*cos(a*6))
            return ((w+k)*sin(a),y-(r+k)*cos(a),t+10+v**3*6*sin(a*4))
        grid(hood,56,35,wine)
        for s in (-1,1):
            u=0 if s==1 else 1
            def braid(x,v,d=0):return hood(u+s*x*(.045+.08*(1-v)),v,d)
            grid(lambda x,v:braid(x,.2+.8*v,.81),8,42,ruby)
            for i,c,r in [(0,maroon,3.84),(.13,gold,1.41),(.83,gold,1.38),(1,amber,1.2)]:
                l([braid(i,k/50,1.35) for k in range(9,51)],r,c)
            fret(lambda x,v,d:braid(.16+v*.63,.27+x*.71,d+1.23),11)
            l([hood(u+s*.2,k/43,1.1) for k in range(8,41)],1.27,ruby)
        l([hood(.5,k/47,.3) for k in range(48)],1.5,ruby)
    section('Pearl mask with raised brow')
    spec=profile([(24,3,4,0,-37),(27,13,9,0,-37),(35,22,16,0,-37),(50,30,21,0,-38),
              (67,35,23,0,-39),(81,34,23,0,-41),(96,30,21,0,-43),
              (112,22,17,0,-45),(125,13,12,0,-48),(132,6,7,0,-50),(134,1,2,0,-52)])
    def face(x,z,d=0):
        w,h,_,y,_=spec(z)
        return x,y-h*sqrt(max(0,1-(x/w)**2))-d,z
    def shell(a,z,d=0):
        w,h,_,y,_=spec(z)
        return (w+d)*sin(a),y-(h+d)*cos(a),z
    grid(lambda u,v:shell(u*tau,24+v*110),42,28,porcelain,True,True)
    for z in [46,57,68]:
        w=spec(z)[0]-.5
        row=[face(i*w/22,z-9*cos(i*pi/44),2) for i in range(-22,23)]
        l(row,[.82+3.46*cos(i*pi/44) for i in range(-22,23)],snow,8)
        l([face(i*w/22,z+3.25-9*cos(i*pi/44),1.33) for i in range(-22,23)],1.08,'e2b378')
    l([face(0,z,d) for z,d in [(61,1),(66,2.8),(77,3),(99,2.4),(122,.8),(133,0)]],[3,4.5,4.2,2.3,1,.34],snow,9,False,3)
    for s in (-1,1):
        def lens(u,v,h=0):
            x=s*(7+22*u)
            z=84-7.5*u+(v-.5)*15.9*sin(u*pi)**.69
            return face(x,z,1.03+sin(u*pi)*2.12+h)
        grid(lens,17,6,socket)
        for j in [0,1]:
            l([lens(k/22,j,.22) for k in range(23)],1.55 if j==0 else .97,snow)
        b(lens(.494,.51,1.3),(3.15,2.5,3.04),aqua,14,9)
        b(lens(.445,.40,3),.87,snow,8,5)
        for j in range(32):
            z=rng.uniform(88,121)
            x=rng.uniform(.22,.86)*spec(z)[0]
            b(face(s*x,z,.15),rng.uniform(.24,.69),'cc955e',5,3)

