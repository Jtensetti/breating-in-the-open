"""411 · The Pass Guard. An open-backed pointed storm hood and a bench-length coat."""
from form import *

U=1.695/915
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


def block(p,r,c,k=0,e=None):
    box(xyz(p),[x*U for x in r],c,k*U,e)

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

def framed(f,x,z,w,h,r,c):
    pts=[f(x+w*i,z+h*j,0) for i,j in [(-.82,-1),(.82,-1),(1,-.82),(1,.82),(.82,1),(-.82,1),(-1,.82),(-1,-.82)]]
    l(pts,r,c,7,True)
    l([f(x,z-h,0),f(x,z-h*.6,2),f(x,z+.24*h,1)],r*.72,c,6)

def puff(a,b):
    return abs(sin(pi*(a+b))*sin(pi*(a-b)))**.68


def build():
    rng=random.Random(411)
    star=mat('Gold dust','efc98c',.19,.47)
    skin=mat('Night violet','292139',0,.6)
    ink='181222'
    ivory=mat('Carved ivory','edd2a6',0,.47)
    bone=mat('Raised ridges','ffebbe',0,.41)
    shell='bb9061'
    glaze=mat('Enamel','0e0a12',.06,.22)
    pupil=mat('Mineral blue','46e4ec',.01,.22)
    red=mat('Crimson quilt','9f342c',0,.83)
    seam='70211e'
    fold='802722'
    binding='b85a39'
    thread='ffc476'
    brick='b54230'
    gold=mat('Old gold','c89347',.55,.37)
    bronze=mat('Lacquered brass','f6bf66',.55,.34)
    wool=mat('Warm grey wool','5e463d',0,.86)
    nut='422e2d'
    hide=mat('Studded leather','50362d',0,.61)
    coffee='312220'
    black='231d20'
    bark='92613d'
    linen='e6be8e'
    canvas=mat('Oat canvas','d6ac7d',0,.82)
    sand='bf8f63'
    hose='443941'

    section('Nape and speckled head')
    neck=shape([(112,28,30),(137,24,28),(162,25,29),(191,48,49)],skin,28)
    head=shape([(54,3,6,0,-13),(58,17,20,0,-13),(67,27,34,0,-15),(87,36,45,0,-16),
                (106,35,45,0,-15),(121,33,42,0,-16),(139,28,36,0,-21),(155,18,29,0,-27),
                (164,6,11,0,-31)],skin,38)
    for s in (-1,1):
        b((s*34,-17,116),(7.7,7,15),skin,14,9,(-.2,-s*.2,0))
        b((s*37,-22,115),(3.8,4,10),ink,12,8,(-.2,-s*.18,0))
    for j in range(123):
        z=rng.uniform(58,157)
        f=head if z<138 else neck
        b(f(rng.uniform(.28,tau-.28),z,.17),rng.uniform(.26,.89),star if j%3 else sand,5,3)

    # Sweep each half around a true almond-shaped cut in the mask.
    section('Ivory mask and carved ridges')
    spec=profile([(50,.8,2,0,-63),(54,14,8,0,-64),(66,26,14,0,-64),(80,33,18,0,-64),
                  (101,35,20,0,-63),(117,32,19,0,-62),(137,25,16,0,-59),
                  (152,17,12,0,-56),(163,7,7,0,-54),(167,.7,3,0,-53)])
    def mask(u,z,d=0):
        w,h,_,y,_=spec(z)
        return w*u,y-h*sqrt(max(0,1-u*u))-d,z
    for s in (-1,1):
        def eye(u,v,d=0):
            t=min(1,max(0,(u-.15)/.73))
            z=115.6-15.5*t+(v-.5)*19.4*sin(t*pi)**.77
            return mask(s*u,z,d)
        for k in (0,1):
            def face(u,v):
                az=eye(u,k)[2]
                z=az+(167-az)*v if k else az-(az-50)*v
                return mask(s*u,z)
            grid(face,30,15,ivory)
            if k:l([mask(s,z,.2) for z in range(51,167,3)],1.9,shell)
            grid(lambda u,v:eye(.15+.73*u,k,-4*v),22,2,shell)
            l([eye(.15+.73*i/24,k,.25) for i in range(25)],1.6 if k else 2.2,bone,7)
        section('Inlaid lenses')
        grid(lambda u,v:eye(.15+.73*u,v,-3.45),26,9,glaze)
        b(eye(.484,.53,-2.14),(2.84,2.4,3.25),pupil)
        b(eye(.484-.019*s,.46,-1.23),.63,'fffae8',7,4)
        section('Ivory mask and carved ridges')
        for q,z in enumerate([96,84,71]):
            def crest(t):
                return mask(s*.955*t,z-10.7*sin(t*pi)**.8-2.7*t,1.25)
            l([crest(i/24) for i in range(25)],[2.5+1.6*sin(i*pi/24)-1.9*(i/24)**3 for i in range(25)],bone,9)
            l([Vector(crest(i/24))+Vector((0,.15,3.54)) for i in range(24)],.95,shell,5)
        for j in range(7):
            b(mask(s*(.55+.21*sin(j*.47)),122+j*3,.51),.83,shell,7,4)
    l([mask(0,z,d) for z,d in [(88,0),(95,1),(102,2),(111,3),(127,1.4),(137,.4),(155,0)]],[2,5,4,3.4,2.1,1.3,.52],bone,9,False,4)

    # Keep the nape open below the pointed arch to reconcile rear and side views.
    section('Open nape storm hood')
    front=profile([(0,0,-73,37),(.16,30,-65,53),(.33,50,-54,85),(.53,68,-39,122),
                   (.65,76,-36,145),(.72,72,-42,155),(.87,42,-66,179),(1,0,-82,211)])
    back=profile([(0,0,90,13),(.16,23,71,43),(.33,44,55,80),(.53,62,38,119),
                  (.65,74,31,147),(.72,68,31,158),(.87,40,52,174),(1,0,58,183)])
    def hood(a,t,h=0):
        x1,y1,z1,*_=front(abs(a));x2,y2,z2,*_=back(abs(a))
        bulge=sin(t*pi)
        q=h+3.45*puff(a*4,t*3)
        x=x1+(x2-x1)*t+min(1,abs(a)*5)*(bulge*(6+4*sin(5*abs(a)))+q)
        y=y1+(y2-y1)*t
        z=z1+(z2-z1)*t-(q+bulge*6)*cos(a*pi)
        return (copysign(x,a),y,z)
    grid(lambda u,v:hood(2*u-1,v),72,26,red)
    grid(lambda u,v:hood(2*u-1,v,-4.8),44,12,'521e1b')
    for t in (0,1):
        l([hood(j/48,t,-1) for j in range(-48,49)],4.85,fold,9)
        l([hood(j/48,t,2.48) for j in range(-48,49)],2.25,binding,6)
        sew([hood(j/48,.036 if t==0 else .964,1.43) for j in range(-48,49)],thread,.86,8)
    for sign in (-1,1):
        for i in range(-3,4):
            path=[hood((i+sign*3*j/32)/4,j/32,.09) for j in range(33) if abs(i+sign*3*j/32)<4]
            if len(path)>1:l(path,.94,seam,5)
    # The cheek returns keep the two apertures open while cutting crosswinds.
    for sign in (-1,1):
        def return_panel(u,v):
            x,y,z=hood(sign*(.14+.52*u),.47,-3)
            return (x*(1-.56*v),y+6*v,z+3*v)
        grid(return_panel,22,5,'431c1b')
    section('Folded wool scarf')
    for i,c in enumerate([wool,nut,wool,fold]):
        def roll(a):
            k=cos(a)
            h=160+i*7.6+7*sin(2*a+.76*i)+16*max(0,k)**3
            return ((60+4*i)*sin(a),-(64+3.6*i)*k-3,h)
        l([roll(i*tau/56) for i in range(56)],12.7-i*.69,c,11,True)
        l([Vector(roll(i*tau/56))+Vector((10*sin(i*tau/56),-10*cos(i*tau/56),-4.8)) for i in range(56)],1.7,'86634b',6,True)
    section('Quilted guard coat')
    wrap=profile([(175,49,49),(192,74,63),(219,87,74,0,1),(256,83,83,0,-5),(278,78,79,0,-4),
                  (314,69,67),(336,66,61),(352,74,66),(392,97,81,0,4),(432,114,92,0,9),
                  (475,123,101,0,11),(520,129,111,0,9),(560,130,113,0,9)])
    def coat(a,t,d=0):
        x,y,_,cy,_=wrap(t)
        q=4.4*puff(a*10/tau,(t-175)/68)+d
        z=t+max(0,(t-412)/148)**2*(31*max(0,-cos(a))**4-54*max(0,cos(a))**8+3*cos(a*7))
        return Vector(((x+q)*sin(a),cy-(y+q)*cos(a),z))
    grid(lambda u,v:coat(u*tau,175+385*v),90,56,red,True,True)
    for sign in (-1,1):
        for i in range(10):
            l([coat((i+sign*(t-175)/68)*tau/10,t,.91) for t in range(175,561,10)],1,seam,5)
    for z,r,c in [(560,5.2,seam),(556,2.54,binding),(544,1.2,binding)]:
        loop(coat,z,r,c,1.1,92)
    sew([coat(tau*i/120,548,1.39) for i in range(121)],thread,.94)
    section('Front opening and lower lining')
    for s in (-1,1):
        def placket(u,v):
            z=189+371*v
            return coat(s*(.016+.125*u+.094*v**4),z,4)
        grid(placket,5,48,fold)
        for i in (0,1):l([placket(i,k/50) for k in range(51)],1.9,binding)
        sew([placket(.75,k/50) for k in range(51)],thread)
        def inset(u,v):
            a=s*(.008+.47*u+.086*v**2)
            return ((114+v*5)*sin(a),-88*cos(a),473+v*(98-14*u))
        grid(inset,17,12,fold)
        l([inset(0,i/16) for i in range(17)],2.3,binding)
        l([inset(i/16,1) for i in range(17)],2.9,binding)
        sew([inset(i/16,.95) for i in range(17)],thread)
    section('Bone toggles')
    for i,t in enumerate((220,263,302,358)):
        p=coat(0,t,11)
        def bt(x,y,z):return p+Vector((x,y,z+.09*x*(-1)**i))
        l([bt(x,y,z) for x,y,z in [(-20,0,0),(-16,0,1),(-9,-1,1),(3,-1,0),(16,0,1),(20,1,0)]],[6,5.8,4.6,4.4,6,6.6],ivory,9,False,3)
        for s in (-1,1):
            b(bt(19*s,0,0),(4,5.72,7.23),ivory)
            l([bt(8*s,-4,-1),bt(17*s,-5,0),bt(20*s,-3,1)],1.35,bone)
    for s,side in ((-1,'Right'),(1,'Left')):
        section(side+' star pocket')
        def pocket(x,z,d=0):
            a=s*(.885+x/122)
            return coat(a,z,d+8+3.2*cos(x*pi/74))
        def panel(u,v):
            return pocket((u-.5)*(69-10*v**7),369+v*101-4*(u-.5)**2)
        grid(panel,12,17,red)
        for j in (0,1):
            l([panel(j,k/20) for k in range(21)],3.3,seam)
        l([panel(k/20,1) for k in range(21)],3.8,seam)
        def flap(u,v):
            return pocket((u-.5)*75,365+v*(31+7*sin(pi*u)),6+2*v)
        grid(flap,18,6,brick)
        l([flap(k/20,1) for k in range(21)],3.6,seam)
        sew([Vector(flap(k/18,.83))+Vector((s,-1,0)) for k in range(19)],thread)
        b(flap(.5,.82),4.4,bronze)
        for i in range(8):
            a=i*tau/8
            l([pocket(sin(a)*k,433+cos(a)*k,1.7) for k in (0,6,13,22 if i%2==0 else 17)],[1.7,1.7,1.13,.53],thread,6)
        b(pocket(0,433,2),3.4,bronze)

        section(side+' quilted sleeve')
        sleeve=profile([(188,5,7,67,0),(198,24,31,76,1),(219,34,41,81,1),(244,37,44,90,3),
            (273,35,41,98,1),(308,32,37,110,1),(331,35,39,119,-3),(349,42,45,124,-5),
            (372,41,46,132,-8),(398,42,45,142,-13),(426,45,47,148,-21)])
        def arm(a,t,d=0):
            w,h,x,y,_=sleeve(t)
            q=d+3.4*puff(a*5/tau,(t-188)/68)
            return Vector((s*(x+(w+q)*sin(a)),y-(h+q)*cos(a),
               t-16*sin(a)*min(1,max(0,(t-214)/182))-5*cos(a)))
        grid(lambda u,v:arm(u*tau,188+238*v),44,30,red,True,True)
        for k in (-1,1):
            for i in range(5):
                l([arm((i+k*(t-188)/68)*tau/5,t,.94) for t in range(188,418,10)],.95,fold,5)
        loop(arm,228,2.1,fold)
        loop(arm,231,1.3,brick)
        section(side+' sawtooth cuff')
        grid(lambda u,v:arm(u*tau,388+38*v,4.2),46,7,fold,True)
        for t,r,c in [(390,2.5,binding),(421,2.4,binding),(426,3,bark)]:
            loop(arm,t,r,c,4,50)
        l([arm(i*tau/24,413-11*(i%2),6) for i in range(24)],1.35,thread,5,True)
        for z in (395,417):sew([arm(i*tau/44,z,6) for i in range(45)],thread,.86,11)

        section(side+' speckled hand and crescent')
        forearm=shape([(398,20,19,141*s,-18),(420,18,19,144*s,-21),
          (444,15,16,150*s,-23),(465,13,14,154*s,-24),(480,13,14,154*s,-24),
          (495,18,15,154*s,-25),(510,17,14,155*s,-26),(519,12,10,156*s,-26)],skin,22)
        def hand(u,w,v):
            return Vector((s*(154+.87*u-.5*w),-25+.5*u+.87*w,v))
        for j,t in enumerate((544,554,551,542)):
            u=-12+j*8.15
            p=[hand(u*.9,0,505),hand(u,1,518),hand(u+.5,1,530),hand(u-.8,4,t-4),hand(u-2,8+.5*j,t)]
            l(p,[5.25,4.72,4.6,4.3,3.8],skin,8,False,3)
            b(p[-1],3.76,skin,8,5)
        p=[hand(-8,0,490),hand(-16,1,499),hand(-22,2,512),hand(-20,5,524)]
        l(p,[8,7.15,5,4.25],skin,9,False,3)
        b(p[-1],4.24,skin,9,6)
        for j in range(52):
            b(forearm(rng.uniform(0,tau),rng.uniform(427,512),.06),rng.uniform(.24,.91),star,5,3)
        l([forearm(s*(.55+.53*sin(i*.27)),493+8.23*cos(i*.27),1.2) for i in range(-9,10)],
               [3.3*cos(i*pi/18) for i in range(-9,10)],star,7)
        b(forearm(s*.56,490,1.2),1.37,star,8,4)

        section(side+' gathered trouser leg')
        def pleat(x,y,t,a,d):
            u=exp(-((t-689)/63)**2)
            return (x,y,t+u*(8*sin(a*2+.057*t)+5*cos(a*3-.09*t)))
        leg=shape([(456,42,45,s*48,7),(502,53,62,s*49,4,2.3),(548,57,65,s*55,4,2.8),
             (577,58,66,s*59,1,3),(616,63,69,s*66,-6,3.7),(642,67,70,s*67,-13,4.2),
             (663,62,68,s*67,-12,4.5),(685,58,62,s*65,-8,3),(697,51,53,s*63,-2,3.1),
             (712,45,49,s*63,3,4),(725,49,47,s*63,6,3.6),(744,35,32,s*64,5,1.3),
             (762,30,30,s*65,6,2.4)],hose,32,2,10,pleat)
        for a in (1.36,1.48):
            l([leg(s*a,z,.78) for z in range(546,743,9)],1.31,nut)
        section(side+' riveted knee shell')
        def shield(u,v,d=0):
            return (s*(68+35*u*(1-.18*v**6)+3*v),-95+12*u*u+14*v*v-d,665+39*v*(1-.17*u**6)-3*u)
        grid(lambda u,v:shield(u*2-1,v*2-1),12,12,hide)
        # Recess the leather backing into the gathered folds at the knee.
        for sign in (-1,1):
            grid(lambda u,v:shield(u*2-1,sign,-27*v),10,2,coffee)
            grid(lambda u,v:shield(sign,v*2-1,-27*u),2,10,coffee)
        grid(lambda u,v:shield(u*2-1,v*2-1,-27),6,6,coffee)
        for j in (-1,1):
            l([shield(i/8,j) for i in range(-8,9)],2.3,bark)
            l([shield(j,i/8) for i in range(-8,9)],2.3,bark)
            for k in (-1,1):b(shield(j*.72,k*.68,2),3.1,gold,9,6)

        section(side+' calf bindings')
        shin=shape([(741,47,45,s*64,3),(755,39,42,s*64,4),(780,30,32,s*64,4),
                    (802,25,26,s*64,4),(832,22,22,s*64,3),(845,23,22,s*64,3)],sand,28)
        for i in range(8):
            def turn(u,v):
                a=tau*u
                return shin(a,741+12*i+v*15+5.25*sin(a+.88*i),2.2*sin(v*pi)+1.2)
            grid(turn,24,4,canvas if i%2 else 'b28b67',True)
            l([turn(j/32,.97) for j in range(32)],1.3,bark,5,True)

        section(side+' studded boot')
        shaft=shape([(819,20,20,s*64,3),(850,23,23,s*64,4),(859,21,24,s*64,3),
              (875,24,27,s*64,1),(894,26,34,s*64,0),(911,27,34,s*64,-1)],hide,24)
        def foot(x,y,z):
            return Vector((s*(64+x-.142*y),y+.142*x,z))
        shoe=profile([(-106,7,897),(-102,20,891),(-92,28,888),(-75,30,885),(-54,29,880),
            (-39,27,869),(-19,25,857),(1,25,857),(22,26,872),(31,17,886),(34,6,895)])
        def vamp(u,v):
            a=u*tau; y=-106+140*v
            w,z,*_=shoe(y)
            return foot(w*sin(a),y,909-(909-z)*max(0,cos(a))**.81+4*min(0,cos(a)))
        grid(vamp,20,22,hide,True,True)
        def sole(u,v):
            y=-106+140*v
            w,z,*_=shoe(y)
            a=tau*u
            return foot((w+1.6)*sin(a),y,915+6*cos(a)+4.8*exp(-((y+64)/32)**4))
        grid(sole,14,22,black,True,True)
        block(foot(0,9,920),(45,42,12),coffee,3,(0,0,.142*s))
        for j in (-1,1):
            l([foot(j*(shoe(y)[0]+1.5),y,911) for y in range(-106,35,5)],1.6,bark)
            l([foot(j*x,y,z) for x,y,z in [(28,-61,908),(29,-38,896),(25,-15,882),(24,6,868),(17,22,862)]],2.08,bark)
            for x,y,z in [(28,-78,900),(28,-47,892),(25,-20,887),(27,13,899),(23,3,859)]:
                b(foot(j*x,y,z),3.3,gold,9,5)
        for i,y in enumerate((-78,-56,-35,-16)):
            x,z,*_=shoe(y)
            l([foot((x+1)*sin(a),y,909-(910-z)*max(0,cos(a))**.8) for a in [j*pi/16 for j in range(-8,9)]],1.7,bark)
            if i<3:b(foot(0,y,z-1),3.2,bronze,10,6)

    section('Waist strap')
    def belt(a,t):
        return coat(a,334+11*cos(a)+t,6.9)
    grid(lambda u,v:belt(u*tau,12*v-6),64,4,bark,True)
    for t in (-6,6):
        l([belt(i*tau/64,t) for i in range(64)],1.31,sand,6,True)
    framed(lambda x,z,d:(x,-83-d,345+z),0,0,12,7,2.5,gold)
    section('Cross brace harness')
    for s in (-1,1):
        rail=profile([(0,62,-62,316),(.14,57,-86,269),(.23,51,-81,235),(.37,53,-53,198),
            (.49,64,-11,185),(.59,67,26,190),(.73,57,58,209),(.92,28,88,242),(1,18,92,266)])
        def shoulder(u,v):
            x,y,z,*_=rail(v)
            return Vector((s*(x+18*(u-.5)),y,z))
        grid(shoulder,4,32,canvas)
        for j in (0,1):
            l([shoulder(j,i/42) for i in range(43)],1.78,bark)
            sew([shoulder(.11+j*.78,i/42) for i in range(43)],linen,.8,11)
        framed(lambda x,z,d:(s*(57+x+.21*z),-89-d,267+z),0,0,10,8,2,gold)
        l([(s*62,-61,316),(s*77,-29,335),(s*74,28,337),(s*68,80,330)],6.8,sand,8,False,3)
    def cross(u,v):
        x=(u-.5)*99
        return (x,-100+.005*x*x,243+13*v)
    grid(cross,20,3,canvas)
    for v in (0,1):l([cross(i/20,v) for i in range(21)],1.5,bark)
    framed(lambda x,z,d:(x,-102-d,249+z),0,0,12,8,2.6,gold)

    section('Short canvas pack')
    block((0,112,331),(145,64,170),canvas,20)
    block((0,144,375),(121,30,71),sand,10)
    block((0,151,284),(138,27,64),linen,11)
    def seamloop(w,h,d,z):
        ps=[(w*x,d,z+h*y) for x,y in [(-.82,1),(.82,1),(1,.8),(1,-.8),(.82,-1),(-.82,-1),(-1,-.8),(-1,.8)]]
        l(ps,1.88,bark,6,True)
        sew([Vector((x*.94,y+1,z+.92*(t-z))) for x,y,t in ps+[ps[0]]],linen)
    seamloop(66,30,164,285)
    seamloop(58,33,159,375)
    for s in (-1,1):
        section('Side lacing and brass hooks')
        for k in (-1,1):
            p=[]
            for j in range(6):
                z=274+21*j
                y=112+21*k*(-1)**j
                b((s*73,y,z),3.5,gold,9,6)
                p.append((s*75,y,z))
            l(p,1.7,nut)
        section('Twin pack straps')
        block((s*36,163,364),(15,8,119),sand,3)
        block((s*36,147,410),(15,36,13),sand,3)
        for j in (-1,1):
            l([(36*s+6*j,167,z) for z in (306,423)],1.42,bark)
        framed(lambda x,z,d:(s*36+x,170+d,357+z),0,0,10,9,2.5,coffee)
        for i in range(5):b((s*36,167,323+19*i),1.5,hide,7,4)
        section('Sprig on canvas flap')
        for j in range(3):
            l([(0,166,300-j*11),(s*6,166,293-j*11),(s*(14-3*j),166,290-j*11)],[1,.99,.47],hide)
            b((s*(12-3*j),166,291-j*11),(3.3,1.8,1.8),bark,9,5,(0,-s*.42,0))
    l([(0,166,303),(0,166,264)],1.42,hide)
