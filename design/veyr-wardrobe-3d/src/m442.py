"""442 · The Ferryman. Raised hood, one-shouldered vine mantle and reefed trousers."""
from form import *

U=1.905/916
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


def sew(pts,col,r=.87,step=9):
    pts=[Vector(p) for p in pts]
    ds=[0]
    for a,b0 in zip(pts,pts[1:]):ds.append(ds[-1]+(b0-a).length)
    count=max(1,int(ds[-1]/step))
    i=1
    def point(v):
        nonlocal i
        while ds[i]<v:i+=1
        return pts[i-1].lerp(pts[i],(v-ds[i-1])/max(.001,ds[i]-ds[i-1]))
    for j in range(count):
        l([point((j+t)*ds[-1]/count) for t in (.04,.69)],r,col,5)

def build():
    rng=random.Random(442)
    skin=mat('Drowned violet','39263d',.02,.58)
    star=mat('Lake mica','dfbc8e',.27,.46)
    rose,plum,ink,pearl='57374b','24192c','16111d','beb4c8'
    ivory=mat('Bone mask','f1d7b4',0,.47)
    crest=mat('Polished ridges','ffebc5',.07,.31)
    underside='b98758'
    glaze=mat('Obsidian lens','0b0c13',.02,.21)
    blue=mat('Aquamarine','40d0e7',.21,.23)
    gold=mat('Drawn gold','deb05d',.43,.37)
    gilt=mat('Crescent inlay','ffe09a',.28,.34)
    rope,twist,dark='c89154','f4c27e','714325'
    straw,toast,russet,dune='e7ab53','b36b26','7a3d19','ca8639'
    cream=mat('Warm flax','dfbe8e',.0,.76)
    oat,sand,ochre,bark='f4d8ac','c59360','a7642c','7c4c2b'
    purple=mat('Port violet','362342',.01,.67)
    damask=mat('Warp highlights','513456',.0,.55)
    violet,hem,shade='68445e','362034','201729'

    def dust(surface,a,b0,count):
        for i in range(count):
            angle=rng.random()*tau
            t=rng.uniform(a,b0)
            p=surface(angle,t,.07)
            b(p,rng.choice([.36,.71,.65,.82,1.08]),star if i%3 else pearl,4,3)

    section('Nape and speckled head')
    neck=shape([(96,22,22),(108,26,28),(132,24,26),(154,31,34),(179,44,40)],skin,28)
    head=shape([(21,4,8),(25,16,22),(39,29,39),(62,36,47,0,-1),
                (78,36,46,0,-2),(95,31,42,0,-6),(115,24,30,0,-13),
                (129,12,17,0,-21),(134,5,8,0,-25)],skin,38)
    dust(neck,111,161,53)
    dust(head,53,125,80)
    for s in (-1,1):
        b((s*34,-4,78),(7.7,7,15),skin,14,9,(-.2,-s*.2,0))
        b((s*37,-10,77),(4.5,4,10),ink,12,8,(-.2,-s*.18,0))
        l([(s*(35+5*sin(i*.27)),-11,78+12*cos(i*.27)) for i in range(15)],1.96,rose,6)
        b((s*35,-8,90),2.27,star)
    section('Dark mask seat')
    shape([(23,4,6,0,-27),(26,16,13,0,-29),(43,27,17,0,-34),
           (70,33,18,0,-35),(91,30,17,0,-35),(106,24,16,0,-35),
           (121,17,13,0,-35),(132,6,9,0,-36),(134,2,5,0,-36)],ink,44)
    section('Oval mask with two tactile crests')
    m=profile([(28,2,3,0,-46),(31,12,8,0,-45),(42,23,15,0,-47),
               (57,29,19,0,-48),(71,30,20,0,-48),(87,29,20,0,-49),
               (102,25,18,0,-49),(119,18,15,0,-49),(128,11,10,0,-48),
               (132,6,7,0,-47),(133,1,2,0,-46)])
    def mask(u,t,d=0):
        w,h,_,y,_=m(t)
        return Vector((w*u,y-h*sqrt(max(0,1-u*u))-d,t))
    for s in (-1,1):
        def eye(u,v,d=0):
            q=min(1,max(0,(u-.29)/.52))
            return mask(s*u,79.8-3.1*q+(v-.5)*18.4*(4*q*(1-q))**.56,d)
        for k in (0,1):
            def face(u,v):
                z=eye(u,k).z
                return mask(s*u,z+((133 if k else 28)-z)*v)
            grid(face,32,15,ivory)
            grid(lambda u,v:eye(.29+.52*u,k,-4*v),22,2,underside)
            l([eye(.29+.52*i/24,k,.21) for i in range(25)],1.18 if k else 1.47,crest,6)
        l([mask(s,z) for z in range(29,134,2)],1.66,underside)
        grid(lambda u,v:mask(s,28+105*u,-11*v),48,1,underside)
        section('Inlaid lenses')
        grid(lambda u,v:eye(.29+.52*u,v,-3.47),20,6,glaze)
        b(eye(.53,.48,-2.61),(2.09,1.6,2.52),blue,12,8)
        b(eye(.53-.026*s,.44,-1.23),.93,'e9ffff',7,5)
        section('Oval mask with two tactile crests')
        for q,z in enumerate([61,49]):
            def ridge(t):
                return mask(s*.965*t,z-6.57*sin(t*pi)**1.39-.46*t,1.11)
            l([ridge(i/24) for i in range(25)],[2.98+1.02*sin(i*pi/24)-1.81*(i/24)**3 for i in range(25)],crest,9)
            l([ridge(i/24)+Vector((0,.29,3.54)) for i in range(24)],.95,underside)
        for j in range(6):
            b(mask(s*(.55+.18*sin(j*.47)),91+j*2.35,.31),.69,sand,6,4)
        l([mask(s*u,z,.51) for u,z in [(.11,111),(.28,106),(.36,99)]],[.11,.7,.2],sand,5,k=3)
    l([mask(0,z,d) for z,d in [(59,0),(66,1),(74,1.99),(85,1.11),(94,.33),(104,0)]],[2.13,3,2.43,1.32,.81,.21],crest,9,k=3)

    # The atlas paints the hood up in three views and down in one. Carry
    # a continuous hood over the crown, with ear room inside both cheeks.
    section('Raised ochre hood')
    def hood(a,v,d=0):
        k=cos(a)
        h=sin(a)
        f=1-.57*v**3-.41*v**12
        w=56-15*k+4*max(0,-k)+8*sin(pi*v)+3.7*sin(a*7+v*5)
        x=(w+d)*h*f
        y=-50-7*k+124*v+9*h*h+3.3*sin(6*a+v*4)+7*exp(-((v-.87)/.22)**2)
        t=90-77*k-5.8*max(0,k)*sin(pi*v)+2.9*sin(a*8+v*5)*sin(a)**2-3.31*cos(4*pi*v+3*a)*sin(pi*v)-d*k
        return Vector((x,y,(t-81)*f+81-18*v*v))
    grid(lambda u,v:hood(tau*u,v),54,24,toast,True)
    grid(lambda u,v:hood(tau*u,v,-4.7),40,11,russet,True)
    for k in (0,1):
        grid(lambda u,v:hood(tau*u,k,-4.7*v),56,1,russet,True)
    b((0,81,63),(4,5,5),toast)
    for v,r,c in ((0,3.8,dune),(.051,2.18,sand),(.08,1.24,russet),(.123,1.3,straw)):
        l([hood(i*tau/68,v,.85) for i in range(68)],r,c,6,True)
    for a in range(-2,3):
        path=[hood(a*1.1,t/32,1.) for t in range(33)]
        l(path,1.82,dune,6)
        sew([hood(a*1.1+.055,t/32,1.) for t in range(33)],straw,.69,9)

    section('Folded ochre cowl')
    for j in range(4):
        def cowl(a,v,d=0):
            c=cos(a)
            x=46+10*j
            y=41+8*j
            r=d+12*sin(v*tau)+3*sin(3*a+2*j)+2*cos(5*a+j)
            t=125+11*j+27*max(0,c)**2.1+25*max(0,-c)**2.61+5*sin(2*a+2*j)+12*cos(v*tau)
            return Vector(((x+r)*sin(a),-(y+r)*c,t))
        grid(lambda u,v:cowl(tau*u,v),40,8,toast if j%2 else dune,True)
        l([cowl(i*tau/46,.21,1) for i in range(46)],1.8,straw if j%2 else toast,5,True)
        l([cowl(i*tau/46,.33,1) for i in range(46)],1.28,russet,5,True)

    section('Speckled torso')
    guide=profile([(131,27,25),(151,64,32),(168,89,44),(184,94,49),
         (206,89,54,0,-1),(232,82,56,0,-1),(256,75,53),
         (280,68,48),(308,61,44),(336,61,43,0,1),(355,64,44,0,2),
         (383,69,50,0,3),(421,74,56,0,3)])
    def bust(a,t,d=0):
        w,h,x,y,_=guide(t)
        x=(w+d)*sin(a)
        def hill(u,z,r,e):
            return exp(-((abs(x)-u)/r)**2-((t-z)/e)**2)
        r=(10*hill(33,221,24,23)-5.8*hill(0,217,5,33)+
           4*hill(40,255,16,27)+3.26*hill(15,268,13,13)+
           5.2*hill(16,292,13,14)+5.49*hill(16,317,15,13)+
           3.78*hill(16,343,15,14)-4.5*hill(0,349,3.42,4.14)-
           1.55*hill(0,302,4.11,77))*max(0,cos(a))
        return Vector((x,y-(h+d)*cos(a)-r,t))
    grid(lambda u,v:bust(tau*u,131+290*v),48,41,skin,True,True)
    dust(bust,177,373,209)
    b(bust(0,349,.37),(2.26,1.12,3.28),plum)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' bare arm')
        def muscle(x,y,z,a,d):
            flex=exp(-((z-270)/39)**2)
            r=exp(-((z-367)/37)**2)
            return (x+s*(1.9*r*sin(2*a+.4)+2.4*flex*cos(3*a)),y-6*flex*max(0,cos(a))**4+2.31*r*sin(3*a),z)
        arm=shape([(165,11,9,s*83),(177,24,27,s*87),(199,30,34,s*91),
              (215,29,35,s*91),(231,25,31,s*93),(248,23,27,s*96),
              (268,24,28,s*99,-1),(294,21,24,s*103,1),(313,18,22,s*107,5),
              (326,18,22,s*108,5),(342,22,25,s*113,3),(365,24,26,s*118,-2),
              (387,22,25,s*123,-8),(411,17,21,s*128,-15),(433,14,16,s*132,-21),
              (449,13,14,s*133,-24),(462,14,15,s*134,-25),(472,14,14,s*134,-25)],skin,30,2,mod=muscle)
        dust(arm,180,458,196)
        section(side+' crescent hand')
        def hand(u,t,w=0):
            return Vector((s*(134+.65*u+.76*w+2*sin(.049*t)),-25+.76*u-.65*w-.087*t,451+t))
        b(hand(0,30),(19,13.4,29),skin,15,9,(-.07,0,s*.86))
        l([hand(0,1),hand(0,15),hand(0,31)],[12.6,15,15],skin,12)
        for j,dl in enumerate((44,51,48,38)):
            u=-13.7+9.1*j
            t=44+.66*j
            w=(5.28,5.3,4.95,4.63)[j]
            p=[hand(u*.9,t-11),hand(u,t+2,1.54),hand(u*1.07,t+dl*.46,-1.77),
               hand(u*1.14-1.6,t+dl*.81,-7.2),hand(u*1.13-2,t+dl,-14)]
            l(p,[w*1.16,w,w*.94,w*.87,.75*w],skin,8,False,3)
            b(p[-1],w*.75,skin,8,5)
            b(p[1],(w,w,w*1.16),rose,9,5)
        p=[hand(-9,11,-1),hand(-17,23,-4),hand(-24,34,-8),hand(-25,47,-10),hand(-24,62,-8)]
        l(p,[8.73,7.44,6.26,5.31,4.55],skin,9,False,3)
        b(p[-1],4.5,skin,8,6)
        for j in range(39):
            u=rng.uniform(-15,15)
            t=rng.uniform(14,44)
            b(hand(u,t,13.64*sqrt(max(.01,1-(u/19)**2-((t-30)/29)**2))),rng.uniform(.43,.88),star,5,3)
        def moon(u,v):
            angle=-2.41+4.82*u
            r=8+(v-.5)*6.12*sin(pi*u)**1.48
            x=r*sin(angle-.46*s)
            z=r*cos(angle-.46*s)
            return hand(x,27+z,14.4-.021*x*x-.009*z*z)
        grid(moon,24,5,gilt)
        l([moon(i/24,.5) for i in range(25)],[.39+1.14*sin(pi*i/24) for i in range(25)],gilt,5)
    # Pull each vest half into the front knot. The scye is a real open
    # edge, raised high at the back and low under the extended left arm.
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' tied linen vest')
        def vest(u,v,d=0):
            gap=.072+.418*(1-v)**1.17
            a=gap+u*(pi-gap)
            c=cos(a)
            pit=exp(-((a-pi/2)/.67)**4)
            t0=153+113*pit+7*c
            t1=309+29*sin(a)**2-23*max(0,c)**3
            t=t0+(t1-t0)*v
            w,h,_,y,_=guide(t)
            q=max(0,c)**2
            r=d+6.01+1.66*sin(12*a+2*v)+1.55*sin(6*a-5*v)
            r+=q*(1.9*sin(17*a+2*v)+2.3*sin(29*v+3*a)*v**2)
            x=(w+r+v*1.5)*sin(a)
            y-=(h+r+q*(5+6*exp(-((t-219)/27)**2)))*c
            return Vector((s*x,y,t+q*3.35*sin(11*a+11*v)*v))
        grid(vest,40,24,cream)
        for u,r,c in ((0,2.1,sand),(.031,1.26,oat),(.079,1.35,ochre),(.093,1.21,oat),(.75,1.52,sand),(.77,1.23,oat)):
            l([vest(u,i/25,1.27) for i in range(26)],r,c,5)
        for v,r,c in ((0,2.4,sand),(.05,1.25,ochre),(.938,1.32,oat),(1,2.65,sand)):
            l([vest(i/48,v,.81) for i in range(49)],r,c,6)
        for j in range(12):
            q=.125+j*.061
            l([vest(.077,q,2),vest(.061,q+.008,2),vest(.05,q+.033,1.66)],[.39,1.68,.22],ochre,5)
        for j in range(4):
            def gather(u,v):
                a=.035+1.6*u
                t=284+u*(-13+17*j)+(1-u)*3.1*j+v*(4+10*u)
                w,h,x,y,_=guide(t)
                r=8.7+3.1*sin(v*pi)+1.7*cos(2*a+.5*j)
                return Vector((s*(w+r+1.54)*sin(a),y-(h+r+8*max(0,cos(a))**4)*cos(a),t))
            grid(gather,18,3,cream)
            l([gather(i/24,.7) for i in range(25)],1.53,oat,6)
    section('Chest knot')
    b((0,-73,282),(16,14,15),cream,16,10)
    for s in (-1,1):
        for j in range(3):
            l([(s*(6+j*2-4*cos(t*.23)),-73+(14-j)*cos(t*.23),282+(14-j)*sin(t*.23)) for t in range(27)],2.93,sand if j==1 else oat,6,True)
    p=[(-10,-73,289),(-19,-72,298),(-27,-62,310),(-32,-54,324)]
    l(p,[8.6,6.52,5.25,.84],cream,8,k=3)
    l([Vector(q)+Vector((0,-3.89,0)) for q in p],[1.81,1.56,1.49,.18],oat,6,k=3)

    section('Right vine mantle')
    # The leading corner lies above the chest knot. The opposite corner
    # falls behind the elbow so that the vine can be read on the turn.
    def cape(a,v,d=0):
        c=cos(a)
        h=sin(a)
        y=-(40+30*v+13*sin(pi*v)+d)*c+4*v*sin(a*7)
        x=31+50*h+v**.6*(8+73*h)+d*h
        z=151+5*h+v*(79+46*h+20*max(0,-c)**2)+v*7*sin(4*a+1.19)+v*4*cos(11*a)
        if c<0:
            y-=6.9*c*c*v
            x-=11*c*c*v
            z+=16*max(0,-c)*v
        return Vector((-x,y,z))
    for k,c in ((0,purple),(-5,shade)):
        grid(lambda u,v:cape(pi*u,v,k),44,11,c)
    for k in (0,1):
        grid(lambda u,v:cape(pi*u,k,-5*v),48,1,hem)
        l([cape(i*pi/48,k) for i in range(49)],2.53,gold,6)
        l([cape(i*pi/48,.935 if k else .06,1.63) for i in range(49)],1.42,star,6)
    for a in (0,pi):
        grid(lambda u,v:cape(a,u,-5*v),12,1,hem)
        l([cape(a,j/12) for j in range(13)],1.76,gold,6)
    sew([cape(i*pi/82,.97,2.11) for i in range(83)],gilt,.88,6.7)
    def vine(a):return .891-.047*sin(12*a)
    l([cape(i*pi/87,vine(i*pi/87),1.26) for i in range(88)],1.32,gold,6)
    for j in range(11):
        a=.088+j*.284
        m=1 if a<pi/2 else -1
        h=.49 if j%3==1 else .275
        def stem(t):
            return a+.121*m*sin(pi*t*.78),vine(a)-h*t
        l([cape(*stem(i/15),1.64) for i in range(16)],[1.53-.75*i/15 for i in range(16)],gold,6)
        for k in range(4 if h>.35 else 2):
            sign=1 if k%2 else -1
            q,z=stem(.28+.186*k)
            def leaf(u,v,d=0):
                return cape(q+sign*.083*v+.027*sin(v*pi)*(2*u-1),z-.121*v+sign*.028*sin(v*pi)*(2*u-1),2.16+d)
            grid(leaf,3,6,gold)
            l([leaf(.5,i/6,.56) for i in range(7)],.69,shade,4)
        b(cape(*stem(1),2.35),2.36,gilt,8,5)

    section('Trouser seat')
    seat=shape([(382,64,47,0,3),(404,69,55,0,4),(437,74,57,0,4,1.2),
                (468,80,61,0,5,1.7),(491,69,57,0,4,1.4),(518,46,43),
                (534,15,19)],cream,42,2,12)
    for a in (-.03,.03,pi):
        l([seat(a,t,1.53) for t in range(397,530,7)],1.47,sand,5)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' bare calf')
        shin=shape([(467,25,28,s*40,1),(504,30,34,s*48,1),(581,25,31,s*58,0),(612,28,34,s*61,0),(642,28,33,s*65,2),
             (678,31,37,s*68,4),(707,32,38,s*70,5),(737,28,36,s*72,5),
             (773,23,29,s*74,4),(804,19,24,s*75,2),(833,16,20,s*76,0),
             (851,17,21,s*76,0),(871,19,23,s*76,-2),(886,20,25,s*76,-5),
             (899,21,28,s*76,-6)],skin,28)
        dust(shin,627,879,106)
        section(side+' split linen trousers')
        spec=profile([(383,29,41,38,5,.9),(411,34,48,40,4,1.22),
             (446,44,54,43,4,1.73),(489,48,60,48,5,2.45),(539,49,60,53,4,2.73),
             (589,48,58,56,1,2.52),(625,49,58,59,1,3.31),(653,46,55,64,0,3.62),
             (702,50,59,70,2,3.37),(739,53,61,73,4,3.4),(779,56,64,75,5,3.88)])
        def leg(a,t,d=0):
            w,h,x,y,m=spec(t)
            q=exp(-((t-645)/46)**2)
            r=d+m*(sin(10*a+.013*t)+.47*sin(7*a-.031*t)+.24*cos(13*a+.045*t))
            r+=q*(3.46*sin(2*a+.064*t)+1.53*cos(4*a-.101*t))
            t+=q*6*sin(a*3+.07*t)+((t-385)/394)**4*(8*cos(a*3)+5*sin(a*5))
            return Vector((s*(x+(w+r)*sin(a)),y-(h+r)*cos(a),t))
        for j in range(2):
            def split(u,v,d=0):
                t=386+393*v
                gap=.007+.407*max(0,(t-611)/168)**.84
                a=j*pi+gap+(pi-2*gap)*u+.17
                return leg(a,t,d)
            grid(split,21,31,cream)
            for k in (0,1):
                grid(lambda u,v:split(k,.56+.44*u,-3.36*v),18,1,sand)
                l([split(k,t/34,1) for t in range(35)],1.58,sand)
                l([split(.029+.942*k,t/34,1.25) for t in range(35)],1.17,ochre,5)
                for i in range(19):
                    v=.267+.0375*i
                    l([split(.022+.956*k,v,1.75),split(.058+.884*k,v+.008,1.74),
                       split(.063+.874*k,v+.021,1.03)],[.41,1.81,.41],ochre,5)
            grid(lambda u,v:split(u,1,-3.36*v),23,1,sand)
            l([split(i/24,1) for i in range(25)],1.95,sand,6)
            l([split(i/24,.979,1.27) for i in range(25)],1.34,ochre,5)
            sew([split(i/24,.992,1.66) for i in range(25)],oat,.74,7.3)
            for i in range(19):
                p=split(i/18,1)
                l([p,p+Vector((.93,0,rng.uniform(3,8)))],[.83,.21],sand,4)
        section(side+' foot and toes')
        def foot(x,y,z):
            return Vector((s*(76+x-.163*y),y+.163*x,z))
        instep=profile([(-87,19,892),(-80,26,888),(-72,29,884),(-58,27,878),
              (-34,23,863),(-14,21,857),(6,21,865),(22,18,881),(27,9,888),(29,3,892)])
        def arch(u,v):
            y=-87+116*v
            w,z,*_=instep(y)
            a=tau*u
            return foot(w*sin(a),y,908-(908-z)*max(0,cos(a))**.81+4*min(0,cos(a)))
        grid(arch,20,20,skin,True,True)
        for i,(x,y,r) in enumerate([(-19,-100,8.2),(-5,-99,6.3),(6,-96,5.5),(16,-92,5.14),(25,-86,4.24)]):
            p=[foot(x*.84,-70,897),foot(x,-83,896),foot(x,y,901)]
            l(p,[r*1.19,r*1.04,r],skin,9,k=3)
            b(p[-1],(r,r+1.6,r*.92),skin,11,7)
            b(foot(x,y-2,901-.835*r),(r*.69,r*.66,1.27),rose,9,5,(-.12,0,s*.14))
        section(side+' plaited rope sandal')
        sole=profile([(-113,4),(-110,16),(-102,25),(-89,31),(-69,32),(-47,28),(-20,25),
              (2,25),(22,23),(31,16),(34,4)])
        def pad(u,v):
            a=u*tau
            y=-113+147*v
            w=sole(y)[0]
            return foot(w*copysign(abs(sin(a))**.51,sin(a)),y,916+8*cos(a))
        grid(pad,20,26,bark,True,True)
        def plait(p,r):
            l(p,r,rope,7)
            pts=[]
            for j,pt in enumerate(p):
                e=(p[min(len(p)-1,j+1)]-p[max(0,j-1)]).normalized()
                g=e.cross(Vector((0,0,1))).normalized()
                f=e.cross(g)
                pts.append(pt+.79*r*(g*sin(j*1.64)+f*cos(j*1.64)))
            l(pts,.45*r,twist,4)
        for k in (-1,1):
            plait([foot(k*sole(y)[0],y,917) for y in range(-113,35,4)],5.04)
        for j in range(2):
            def lash(a):
                return Vector(shin(a,841+j*12+4*cos(2*a+j),2.63))
            plait([lash(tau*i/32) for i in range(33)],3.91)
        for k in (-1,1):
            # Heel cords share a crossover above the heel. The forward
            # branch terminates at the instep and the aft one at the sole.
            p=[foot(k*x,y,z) for x,y,z in [(17,18,914),(17,24,901),(13,24,886),(5,23,874),(-5,21,866),(-15,13,855),(-17,5,850)]]
            l(p,[3.19,3.54,3.41,3.31,3.02,2.96,2.62],rope,6,k=2)
            l([pt+Vector((0,2.23,-1.27)) for pt in p],1.11,twist,5,k=2)
            route=[(k*26,-42,913),(k*22,-40,889),(k*11,-38,871),(0,-31,861),(-k*13,-24,858),
                   (-k*19,-11,860),(-k*21,4,873),(-k*22,13,894),(-k*19,21,914)]
            plait([foot(*p) for p in route],3.72)
        plait([foot(30*sin(k*pi/26),-74,911-30*cos(k*pi/26)) for k in range(-13,14)],3.87)
        l([foot(-28,-83,921),foot(-16,-83,923),foot(17,-83,923),foot(27,-83,921)],3,rope,6)
        l([foot(-16,14,923),foot(16,14,923)],3,rope,6)
    section('Violet hip wrap')
    def sash(a,v,d=0):
        c=cos(a-.571)
        h=sin(a-.571)
        q=(1-c)**.57
        t=361+7*cos(a)+6*sin(3*a)+v*(49+65*abs(h)**1.39+18*q)
        w=69+26*v+v*7*abs(h)+d
        r=52+22*v+d
        e=.81-.19*v
        return Vector((w*copysign(abs(sin(a))**e,sin(a)),3-r*copysign(abs(cos(a))**e,cos(a)),t))
    grid(lambda u,v:sash(tau*u,v),56,12,purple,True)
    # A turned-in facing seats the wrap on the waist even where the wide
    # lower folds stand off the linen.
    def facing(u,v):
        a=tau*u
        p=sash(a,0)
        q=bust(a,p.z+9,-1.25)
        return p.lerp(q,v)+Vector((0,0,-2.36*sin(pi*v)))
    grid(facing,48,4,purple,True)
    l([facing(i/48,.5) for i in range(48)],1.86,damask,6,True)
    for j in range(5):
        def wrap(u,v,d=0):
            a=tau*u
            q=.08+.2*j+.242*(v-.5)+.085*sin(a*2+2.6*j)
            return sash(a,q,1.8+6.6*sin(pi*v)+2.2*sin(4*a+j)+d)
        grid(wrap,40,4,damask if j%2 else purple,True)
        l([wrap(i/40,.26,1) for i in range(40)],1.56,violet,5,True)
        l([wrap(i/40,.98,1) for i in range(40)],1.48,hem,5,True)
        sew([wrap(i/48,.77,1.68) for i in range(49)],gold,.77,10.38)
    section('Left hip knot and lozenge fringe')
    b((43,-77,403),(23,19,23),purple,18,11)
    for k in (-1,0,1):
        for j in range(2):
            l([(43+7*k+3*j-16*sin(t*.262),-78+(18+j*3)*cos(t*.262),403+15*sin(t*.262)+5*k) for t in range(24)],
              5.3 if j==0 else .98,damask if j==0 else gold,6,True)
    for j in range(2):
        def flag(u,v,d=0):
            w=12+15*sin(v*1.72)
            x=42-8*j+20*v+w*u+3*cos(5*v)
            t=409+(221-110*j)*v+13*u*v+v*v*8*cos(4*u+2*j)
            y=-73-10*j-4*sin(pi*v)-16*(1-v)**4+4*cos(8*u-1.6*v)+3.6*u-d
            return Vector((x,y,t))
        grid(lambda u,v:flag(2*u-1,v),16,16,purple if j else damask)
        for k in (-1,1):
            l([flag(k,i/19) for i in range(20)],1.76,hem)
            l([flag(k*.917,i/19,1.72) for i in range(20)],1.04,gold,5)
        for v in (.79,.85,.98):
            l([flag(i/12,v,1.57) for i in range(-12,13)],1.41,gold,5)
        if not j:
            for k in range(8):
                t=.108+.083*k
                l([flag(x,t+q*.079,1.63) for x,q in [(0,0),(.38,.5),(0,1),(-.38,.5)]],1.22,gold,5,True)
                b(flag(0,t+.041,2.),1.81,gilt,7,5)
        for k in range(-10,11):
            p=flag(k/10,1)
            l([p,p+Vector((.4,-1.7,7)),p+Vector((rng.uniform(-1,2),0,rng.uniform(14,22)))],[1.32,1.12,.63],gold,5)
