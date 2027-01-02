"""441 · Listening for the Bells. The bare ears and the dropped cowl are separate forms."""
from form import *

U = .00197
def xyz(p):
    return (p[0]*U,p[1]*U,(923-p[2])*U)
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


def build():
    rng=random.Random(441)
    skin=mat('Vault violet','302a47',0,.58)
    skinhi=mat('Ear edge','49364b',0,.59)
    night=mat('Velvet shadow','181829',0,.84)
    coil=mat('Salt linen','bfab95',0,.8)
    pale=mat('Flax highlights','e3ccb1',0,.72)
    navy=mat('Merrowen wool','242a42',0,.83)
    midnight=mat('Deepest fold','1b2036',0,.82)
    drape=mat('Brushed indigo','303957',.03,.72)
    blue=mat('Cowl piping','48506a',.02,.66)
    silk=mat('Verdigris silk','2a5559',.04,.47)
    jade=mat('Warp thread','517873',.1,.42)
    copper=mat('Clasp shadow','774622',.56,.36)
    gold=mat('Worn brass','ce9355',.66,.32)
    glint=mat('Pale chased metal','f9d99d',.54,.34)
    thread=mat('Flax cord','c2a073',.05,.65)
    seed=mat('Dusted pearl','f4e1b5',.11,.45)
    ivory=mat('Bone porcelain','edd5ae',0,.46)
    glaze=mat('Lustre glaze','fff0d9',.06,.31)
    bone=mat('Ochre recess','b89168',0,.62)
    eye=mat('Deep well','0c1723',.24,.18)
    water=mat('Pool glass','277c91',.22,.16)
    iris=mat('Daylight turquoise','68edff',.12,.16)
    sole=mat('Oiled leather','382621',0,.54)
    def dust(p,count,size=1):
        for i in range(count):
            b(p(i),rng.uniform(.32,1.08)*size,(seed,thread,skinhi,blue,gold)[i%5],5,4)
    section('Bare crown and throat')
    neck=shape([(62,24,29,0,9),(83,27,32,0,7),(114,21,24,0,4),(136,22,25,0,3),
              (159,33,33),(178,49,41)],skin,34,2)
    head=shape([(13,6,6,0,4),(16,19,23,0,5),(25,31,37,0,6),(39,38,44,0,6),
                (54,40,47,0,6),(70,39,45,0,3),(80,36,39,0,-1),
                (92,31,32,0,-5),(107,24,26,0,-9),(118,15,21,0,-15),(121,7,10,0,-18)],skin,52,3)
    section('Starlit crown')
    dust(lambda i:head(rng.uniform(.64,5.64),rng.uniform(16,106),.25),324,1.14)
    dust(lambda i:neck(rng.uniform(.81,5.31),rng.uniform(97,134),.2),65,.9)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' ear')
        b((37*s,-2,77),(8,11,14),skinhi,18,11,(.44,-.4*s,0))
        b((s*42,-5,76),(4.1,7.85,10),night,16,8,(.4,-.54*s,.2*s))
        l([(s*(41+4*cos(a)),-5+8*cos(a)+3*sin(a),76-11*sin(a)-6*cos(a))
           for a in [tau*i/30 for i in range(30)]],1.65,skinhi,7,True)
        l([(s*x,y,t) for x,y,t in [(39,-12,84),(44,-8,81),(46,-3,75),(46,-5,72),(44,-7,77)]],
          [1.8,2,2,1.55,.6],skinhi,7,False,4)

    # A curved porcelain cap with two actual almond apertures. Radial eye rims
    # cover the sampled cut edges and meet the recessed glass on the other side.
    section('Mask gasket')
    def edge(a):
        return 36*sin(a)*(1+.19*cos(a)),-32-7*cos(a)+5*sin(a)**2,70-55*cos(a)
    l([edge(i*tau/84) for i in range(84)],4.45,night,9,True)
    def mask(x,t,d=0):
        v=(70-t)/55
        q=x/(36*(1+.19*v))
        f=max(0,1-v*v-q*q)
        ridge=exp(-((t-84)/26)**2-(x/6)**2)
        return x,-32-7*v+5*q*q-31*sqrt(f)-3.4*ridge-d,t
    def at(a,d):
        x,y,t=edge(a)
        return mask(x,t,d)
    n,m=68,58
    def point(i,j):
        a=.018+(pi-.036)*j/m
        return mask(36*(1+.19*cos(a))*sin(a)*sin(pi*(i/n-.5)),70-55*cos(a))
    vs=[point(i,j) for j in range(m+1) for i in range(n+1)]
    faces=[]
    for j in range(m):
        for i in range(n):
            k=j*(n+1)+i
            x,y,t=point(i+.5,j+.5)
            if ((abs(x)-16.7)/8.6)**2+((t-70+.57*(abs(x)-16.7))/5.3)**2<1:continue
            faces.append((k,k+1,k+n+2,k+n+1))
    section('Pierced porcelain mask')
    skinmesh(vs,faces,ivory)
    l([at(i*tau/80,2.1) for i in range(80)],1.9,bone,7,True)
    for side in (-1,1):
        l([mask(side*x,z,.5) for x,z in [(30,77),(28.4,83),(22,94),(13,107),(6,113)]],
          [1.75,1.15,.88,.57,.1],glaze,6,False,3)
    for i in range(3):
        w=33-i*3.1
        z=60-i*8.45
        path=[(w*j/24,z-14.9*(1-(abs(j)/24)**2)**.78) for j in range(-24,25)]
        for dz,c,r in [(2.6,bone,1.26),(0,glaze,2.28)]:
            l([mask(x,t+dz,.86) for x,t in path],[.52+r*(1-(abs(x)/w)**3) for x,t in path],c,7)
    for i in range(136):
        t=rng.uniform(81,115)
        x=rng.uniform(-.74,.74)*37*sqrt(max(0,1-((70-t)/55)**2))*(1+.19*(70-t)/55)
        b(mask(x,t,.3),rng.uniform(.23,.52),glaze if i%2 else bone,5,3)
    section('Inset eyes')
    for s in (-1,1):
        def lens(u,v,h=0):
            x=5.8+22*u
            z=75.7-11.4*u+(v-.5)*16*(max(0,sin(u*pi))**.81)
            return mask(s*x,z,-2+1.6*sin(pi*u)*sin(pi*v)+h)
        grid(lens,26,9,eye)
        for k in (0,1):
            l([lens(j/24,k,1.87) for j in range(25)],2.3,bone,7)
            l([lens(j/24,k,2.6) for j in range(25)],1.33,night,7)
        b(lens(.5,.53), (4.2,1.95,4.52),water,18,9,(0,-.17*s,.39*s))
        b(lens(.5,.53,1.72), (2.18,1,2.75),iris,12,8)
        b(lens(.5-.04*s,.44,2.59),1.09,'ffffff',9,5)
    section('Gathered throat wraps')
    shape([(112,24,24),(127,31,32),(143,37,40),(166,44,42),(184,42,37)],coil,40,2)
    for j in range(4):
        def layers(u,v):
            a=u*tau
            q=27+4*j+2.7*sin(v*pi)+1.4*cos(6*a-.63*j)
            return (q*sin(a),-(q+4)*cos(a),114+j*10+v*14+(4+j*2)*cos(a*1.1-.6*j)+4*sin(a*2-v))
        grid(layers,48,5,pale if j==2 else coil,True)
        l([layers(i/64,.92) for i in range(64)],1.61,'978574',6,True)
    section('Fitted robe')
    bodice=shape([(149,41,38),(161,72,48),(171,82,52),(189,80,54),(205,73,55,0,-1,1.4),
                 (227,69,62,0,-7,1.1),(239,68,64,0,-9,1.1),(258,65,58,0,-7,1.5),
                 (274,60,51,0,-4,1.5),(295,52,46,0,-1,1.3),(327,53,44,0,0,.7),(350,60,50)],navy,72,2,23)
    for s in (-1,1):
        seam=[(1,167),(.77,188),(.57,211),(.37,231),(.18,249),(.055,270),(0,294)]
        l([bodice(s*a,t,1.1) for a,t in seam],2.55,thread,7,False,4)
        l([bodice(s*(a+.06),t,1.8) for a,t in seam],1.5,blue,6,False,4)

    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' flaring sleeve')
        def sleeve(a,t,d=0):
            w,r,x,y,f=sleeve_shape(t)
            q=f*(sin(a*9+t*.009)+.49*cos(a*14-t*.006))
            return (s*(x+(w+d+q)*sin(a)),y-(r+d+q)*cos(a),t+(t-157)/228*(-14*sin(a)-11*cos(a)+3*sin(6*a)))
        sleeve_shape=profile([(157,6,8,66,2,.53),(167,18,19,73,1,1.2),(188,26,29,77,0,1.7),
                   (216,25,29,82,0,1.6),(265,22,26,88,0,1.8),(300,24,29,92,3,1.72),
                   (330,26,34,96,2,1.8),(366,29,38,100,-3,2.36),(392,31,41,103,-8,2.58)])
        grid(lambda u,v:sleeve(u*tau,157+v*235),46,20,navy,True)
        grid(lambda u,v:sleeve(u*tau,312+80*v,-2.5),46,6,midnight,True)
        for z,r,c in [(392,2.1,blue),(384,1.25,thread)]:
            l([sleeve(i*tau/66,z,.3) for i in range(66)],r,c,6,True)
        for k in range(9):
            l([sleeve((tau*k+1.3-.009*t)/9,t,0) for t in range(210,390,8)],.73,drape,5)
        section(side+' speckled arm')
        arm=shape([(301,17,19,91*s,1),(342,19,20,98*s,-3),(379,14,16,104*s,-9),(414,12,13,112*s,-14),
             (443,10,11,119*s,-19),(455,12,12,121*s,-20)],skin,24,2)
        dust(lambda i:arm(rng.random()*tau,rng.uniform(368,449),.25),91)
        section(side+' crescent hand')
        hands(s,121,-20,452,skin,glint)
        for i in range(18):
            x=rng.uniform(-10,10)
            b((s*(121+.72*x+9),-20+.69*x-11,464+rng.uniform(-3,19)),rng.uniform(.3,.81),seed,5,3)
    section('Ankles')
    for s in (-1,1):
        shape([(603,32,34,s*36,1),(686,33,35,s*37,2),(777,21,26,s*37,0),(825,15,19,s*37,3),
               (870,13,16,s*37,2),(899,15,24,s*37,0)],skin,26,2)
        section(('Right' if s<0 else 'Left')+' bell slipper')
        def shoe(u,v):
            a=u*tau
            w,r,h,x,y=shoe_shape(v)
            return s*(37+x+w*sin(a)-.11*y),y+.095*w*sin(a),r-h*cos(a)
        shoe_shape=profile([(0,3,916,4,0,-89),(.07,18,911,8,0,-82),(.18,23,907,13,0,-64),
                 (.35,23,905,15,0,-47),(.58,19,898,16,0,-22),(.8,17,894,19,0,4),(1,12,895,19,0,19)])
        grid(shoe,26,24,navy,True,True)
        def welt(u,v):
            x,y,z=shoe(u,v)
            return x,y,919-4*cos(u*tau)-(max(0,v-.62)*21 if cos(u*tau)>0 else 0)*max(0,cos(u*tau))
        grid(welt,28,21,sole,True,True)
        shape([(905,15,20,s*37,0),(913,16,19,s*37,0),(921,16,18,s*37,0),(923,15,17,s*37,0)],sole,24,1)
        for i in (-1,1):
            l([shoe(i*.233,k/18) for k in range(19)],1.45,thread,6)
            def fig(x,t,h):
                a=x/132
                p=shoe(a,t/110)
                return p[0],p[1],p[2]-h
            leaf(fig,0,47,i*16,24,2.5,glint,1.1,2*i)
        leaf(fig,0,46,0,14,2.8,thread,1)
        section('Ankles')


    section('Column skirt')
    folds=profile([(313,51,46,0,1.9),(338,58,51,1,1.7),(383,73,64,3,2.1),(418,79,71,6,2.4),
                 (484,83,70,6,2.7),(587,87,74,5,3.8),(686,94,83,4,4.2),(738,99,87,4,4.8),
                 (815,104,89,6,5.3),(869,109,91,9,5.7)])
    def robe(a,t,d=0):
        w,r,y,m,_=folds(t)
        q=d+m*(sin(a*16+.002*t)+.47*cos(a*7-.005*t)+.24*sin(a*22-.008*t))
        return ((w+q)*sin(a),y-(r+q)*cos(a),t+(t/856)**6*(6*sin(a*5)-9*cos(2*a)))
    grid(lambda u,v:robe(tau*u,312+555*v),88,18,midnight,True)
    grid(lambda u,v:robe(tau*u,312+539*v,3.6),96,22,navy,True)
    for z,col in ((866,thread),(851,blue),(843,thread)):
        l([robe(tau*i/144,z,3.9 if z<=851 else .4) for i in range(144)],1,col,5,True)
    section('Sweeping robe overlap')
    def panel(u,v,d=0):
        # Free curved hem sweeping from the last toggle towards the right calf.
        a=-3.20+u*3.21+.23*sin(v*pi)*sin(pi*u)
        end=545+248*sin(pi*(.005+.952*u))**.89
        t=323+(end-323)*v
        opening=max(0,(t-541)/282)
        a-=opening**1.7*1.52*u**2
        q=11.4+3.4*sin(11*a+.02*t)+2*cos(23*a+.043*t)
        return robe(a,t,q+d)
    grid(panel,56,31,drape)
    for u in (0,1):
        l([panel(u,i/58,.4) for i in range(59)],1.86,thread)
    l([panel(i/72,1,.62) for i in range(73)],1.52,thread,7)
    for j in range(4):
        l([panel(.27+.144*j+.095*sin(v*.05),v/50,.45) for v in range(51)],.84,navy,5)
    section('Six horn toggles')
    for j,t in enumerate([238,271,356,411,469,531]):
        if t<290:y=bodice(0,t)[1]-5
        else:y=robe(0,t,10)[1]-3
        for sign in (-1,1):
            b((sign*17,y+2,t),(4.1,3.65,5.1),copper,12,8)
            b((sign*17,y-1,t),(3,2,3.4),glint)
        l([(-18,y,t),(-12,y-2,t),(0,y-3,t+.85),(12,y-2,t),(18,y,t)],[2.6,3,4,3,2.6],pale,10)
        for k in (-3,0,3):
            l([(k,y-2+4*cos(i*tau/15),t+.48+4*sin(i*tau/15)) for i in range(15)],1.33,gold,6,True)
    section('Sea green sash')
    for j in range(4):
        def sash(u,v):
            a=u*tau
            q=59+2.55*j+sin(v*pi)*2.65+.062*(j-2)**2+.95*sin(6*a+3*v)
            t=288+11*j+19*v+(-1)**j*6*sin(a+.35)-4*sin(2*a)
            return q*sin(a),-(q-2)*cos(a)-1,t
        grid(sash,52,5,silk,True)
        for v in (0,.57,.97):
            l([sash(i/65,v) for i in range(65)],1.28 if v!=.57 else .64,jade if v else midnight,6,True)
    section('Knot and fringed ends')
    b((48,-44,329),(18,14,16),silk,20,11,(0,.6,0))
    for j in range(-2,3):
        l([(39+j*4,-47,318),(45+j*4,-59,325),(51+j*4,-57,334),(55+j*4,-48,341)],
          [1,2.3,1.9,.7],jade,7,False,4)
    for k in (0,1):
        def ribbon(u,v,d=0):
            t=335+v*(286-107*k)+v*(u-.5)*16*(-1)**k
            a=.68+.39*(u-.5)+k*.27-.19*v
            return robe(a,t,12+7*k+3*cos(4*pi*u+3*v)+d)
        grid(ribbon,19,29,silk)
        for v in (.04,.56,.96):
            l([ribbon(v,j/31,.46) for j in range(32)],1,jade)
        for j in range(15):
            x,y,t=ribbon(j/14,1)
            l([(x,y,t-1),(x+.7,y-1,t+12+rng.random()*6)],.95,thread if j%4==0 else jade,5)
    # A faced cape with a diagonally rising back edge. Its centre sits outside
    # the sleeve even where the sleeve flares towards the wrist.
    section('Leaf edged shoulder panel')
    guide=profile([(0,-15,-84,191,.4),(.1,-49,-68,238,1),(.2,-79,-60,301,1),
             (.3,-110,-54,343,1),(.4,-141,-30,369,1),(.5,-150,8,388,1),
             (.57,-137,50,365,1),(.66,-93,67,334,1),(.78,-28,83,304,1),
             (.90,42,70,266,1),(1,94,30,213,1)])
    def panelcap(u,v,d=0):
        x,y,z,*_=guide(u)
        a=pi*(1.17*u-.068)
        f=sin(v*pi)
        rx=-59*sin(a)
        ry=-55*cos(a)
        rz=147+15*cos(a)
        outward=Vector((-sin(a),-cos(a),0))
        puff=(28+7*sin(11*u+v))*f+4*sin(32*u+v)*v+d
        puff+=22*exp(-((u-.492)/.155)**2-((v-.155)/.185)**2)
        return Vector((rx+(x-rx)*v,ry+(y-ry)*v,rz+(z-rz)*v-7*f))+outward*puff
    grid(panelcap,72,21,drape)
    for u in (0,1):
        l([panelcap(u,j/30,1) for j in range(31)],2.2,thread)
    for v,r,c in ((1,2.55,thread),(.982,1.22,glint),(.945,1.1,blue)):
        l([panelcap(i/108,v,1.25) for i in range(109)],r,c,6)
    def moss(x,z,h=0):return panelcap(x/501,1-z/156,h+1.8)
    l([moss(x,16+4*sin(x/15),1.4) for x in range(9,495,3)],1.37,thread)
    for j in range(14):
        a=18+j*33
        t=16+4*sin(a/15)
        bend=1 if j%2 else -1
        l([moss(a,t),moss(a+5,28),moss(a+4+7*bend,38),moss(a-1+6*bend,48)],
          [1.32,1.16,.94,.33],glint,6,False,3)
        leaf(moss,a+5,29,a+17,42,3.55,pale,1.6,-2)
        leaf(moss,a+1,19,a-11,28,2.9,thread,1.3,1.9)
        b(moss(a-1+6*bend,48,1.7),2.02,glint,8,5)
    section('Lowered hood')
    def hood(a,v,d=0):
        # Cloth hangs deeper behind the head. Front edges meet just below the throat.
        f=sin(pi*v)
        g=(1-cos(a))/2
        r=44+37*v+9*f+2.1*sin(5*a+2*v)+d-8*(1-g)**4
        return (r*sin(a)-14*(1-g)**4,-(r+9+4*g)*cos(a),
                125+v*(37+34*g)+24*abs(cos(a))**4+7*(1-g)-7*f)
    grid(lambda u,v:hood(tau*u,v),80,20,navy,True)
    for k in range(3):
        v=.15+k*.38
        path=[hood(i*tau/80,v,4) for i in range(80)]
        l(path,8.5,navy if k==1 else drape,12,True)
        l([hood(i*tau/80,v,12) for i in range(80)],1.15,blue,6,True)
    section('Bell clasp')
    b((-16,-96,191),(16,6.5,16),copper,25,11)
    b((-16,-102,191),(13,3,13),gold,23,9)
    for r in (11,14.4):
        l([(-16+r*sin(i*tau/30),-104,191+r*cos(i*tau/30)) for i in range(30)],1.06,glint,6,True)
    for j in range(8):
        a=tau*j/8
        leaf(lambda x,y,h:(x-16,-104-h,y+191),0,0,9*cos(a),9*sin(a),1.63,copper,1.2,.66)
    b((-16,-106,191),2.77,glint,12,8)

