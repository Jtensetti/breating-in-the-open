"""531 · The Feast by the Hearth. A flowered kerchief between two sweeping horns."""
from form import *

U = .00217
def xyz(p):
    return (p[0]*U,p[1]*U,(873-p[2])*U)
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

def build():
    rng=random.Random(531)
    skin=mat('Warm copper complexion','af5f3d',0,.59)
    fleck=mat('Warm freckles','6c3120',0,.62)
    sand=mat('Honey highlights','db8955',0,.58)
    wool=mat('Coal wool','342a2b',0,.86)
    inner=mat('Underskirt','261f24',0,.83)
    cream=mat('Unbleached linen','ffe2b7',0,.82)
    bone=mat('Pleats','ffeecf',0,.82)
    tobacco=mat('Tobacco cord','8f5436')
    gold=mat('Aged gold','e1a34b',.62,.36)
    brass=mat('Brass eyelets','ae743a',.51,.39)
    yellow=mat('Amber canvas','d28129',0,.78)
    sunlight=mat('Straw','eaa53c',0,.67)
    sienna=mat('Russet stripe','9e3820',0,.76)
    ochre=mat('Lacing','dd8534',0,.62)
    dark=mat('Oxhide','432926',0,.67)
    wine=mat('Claret twill','6c1a21',0,.75)
    ruby=mat('Madder piping','93282b',0,.73)
    damson=mat('Shade of plum','420f1a',0,.78)
    silk=mat('Red kerchief','9f2d22',.04,.53)
    coral=mat('Coral yarn','d66037',0,.66)
    bud=mat('Wild roses','ffb977',0,.6)
    leafgreen=mat('Dried leaves','868244',0,.72)
    hair=mat('Black curls','211718',0,.57)
    chestnut=mat('Walnut hair','362223',0,.58)
    gloss=mat('Hair sheen','5b3730',0,.55)
    leather=mat('Shoe leather','995c36',0,.62)
    def freckles(f,n,start,end):
        for i in range(n):
            a=rng.uniform(-1.75,1.75)
            t=rng.uniform(start,end)
            b(f(a,t,.21),rng.uniform(.4,1.23),fleck if i%5 else sand,5,3)

    # Each clog has a turned-up toe and a small stacked heel.
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' leg')
        leg=shape([(353,25,40,s*32,3),(392,38,53,s*41,5),(410,44,59,s*45,6),(458,52,77,s*48,4),
            (515,46,61,s*49,-2),(572,36,39,s*50,-11),(588,35,41,s*50,-12),
            (615,34,41,s*50,-2),(655,41,46,s*51,7),(684,39,45,s*51,11),
            (726,32,36,s*51,8),(764,25,30,s*51,4),(791,22,25,s*52,2),
            (809,22,26,s*52,2),(832,23,28,s*52,-3),(846,21,24,s*52,-3)],skin,26,2)
        section(side+' leather clog')
        def foot(x,y,t):
            return (s*(52+x-.15*y),y+.15*x,t)
        shoe=profile([(-113,4,836,852),(-109,19,832,861),(-102,26,830,867),
            (-87,31,829,868),(-69,33,828,868),(-54,32,826,866),(-42,30,823,862),
            (-20,27,812,856),(-4,26,811,850),(13,26,816,849),(23,23,818,850),(31,17,820,850),(34,4,826,849)])
        def upper(u,v,d=0):
            a=tau*u;y=-113+147*v
            w,t,q,*_=shoe(y)
            return foot((w+d)*sin(a),y,q-(q-t)*max(0,cos(a))**.81-d*cos(a))
        def welt(u,v,d=0):
            a=tau*u;y=-113+147*v
            w,t,q,*_=shoe(y)
            return foot((w+d+1.4)*sin(a),y,q-2-5*cos(a))
        grid(upper,32,30,lambda u,v: leather if min(u,1-u)>.167 or v<.4 else skin,True,True)
        grid(welt,16,24,dark,True,True)
        shape([(847,26,27,s*50,8),(853,27,27,s*50,8),(866,24,24,s*50,8),(872,23,23,s*50,8)],dark,22,1)
        for k in (-1,1):
            l([welt(.252*k,j/28,1) for j in range(29)],1.26,tobacco)
            l([upper(.171*k,.39+j*.60/25,1.1) for j in range(26)],1.87,tobacco)
        l([upper(t/80,.40,1.04) for t in range(-14,15)],1.8,tobacco)
        l([upper(t/80,.365,1.04) for t in range(-14,15)],.91,ochre)
        for i in range(11):
            a=(i-5)/32
            l([upper(a,.338,1.2),upper(a,.32,1.1)],.85,ochre)
        loop(leg,800,1.2,skin)
    section('Gathered charcoal skirt')
    dims=profile([(323,70,58,2),(349,82,69,4),(382,105,86,8),(426,126,101,12),
        (482,139,112,14),(549,148,121,15),(615,160,129,15),(690,173,140,14),(780,190,154,17)])
    def folds(a,t):
        v=(t-323)/457
        return (3+5*v)*sin(16*a+1.4*v)+2.5*sin(9*a-2*v)+1.4*cos(32*a-v)
    def skirt(a,t,d=0):
        rx,ry,y,*_=dims(t)
        v=(t-323)/457
        h=folds(a,t)+d
        return ((rx+h)*sin(a),y-(ry+h)*cos(a),t+v*v*(14*cos(2*a)+4*sin(11*a)+3*cos(5*a)))
    grid(lambda u,v:skirt(tau*u,323+v*457),116,25,wool,True)
    for t,r,c in [(776,2.4,inner),(762,1.22,'634736')]:
        l([skirt(i*tau/137,t,.72) for i in range(137)],r,c,5,True)
    grid(lambda u,v:skirt(tau*u,762+v*16,-10),110,3,inner,True)
    for i in range(16):
        a=tau*i/16
        l([skirt(a-.086*k/24,350+k*412/24,.48) for k in range(25)],
            [.25+.65*sin(k*pi/24) for k in range(25)],'453436',4)

    section('Pinstriped amber apron')
    def apron(u,v,h=0):
        a=(2*u-1)*(1.08-.23*v)
        z=340+17*cos(a)**3+v*(308-22*abs(2*u-1)**2)
        x,y,c,*_=dims(z)
        r=8+2.3*sin(13*a+.008*z)+1.65*cos(21*a-.003*z)+max(-1,folds(a,z)*.51)+h
        return ((x+r)*sin(a),c-(y+r)*cos(a),z)
    def stripes(u,v):
        j=int(u*56)%12
        return (sienna,sienna,sienna,yellow,sunlight,yellow,ochre,leather,ochre,yellow,sunlight,yellow)[j]
    grid(apron,56,28,stripes)
    for u in (0,1):l([apron(u,j/38,1.1) for j in range(39)],1.53,ochre)
    for v in (0,.026,.964,1):
        l([apron(i/70,v,1.22) for i in range(71)],2.3 if v<.1 else 1.28,sienna)
    for i in range(60):
        p=Vector(apron(i/60,1))
        l([p,p+Vector((.56,-.1,rng.uniform(1,3)))],[.86,.39],yellow,4)
    section('Apron strings and bow')
    def waistband(a,h):
        return skirt(a,331+21*max(0,cos(a))**4+h,9)
    for r,c,h in [(4.1,sienna,4),(2.3,ochre,7),(1.6,sunlight,1.2)]:
        l([waistband(tau*j/96,h) for j in range(96)],r,c,6,True)
    for s in (-1,1):
        def looplay(u,v):
            x=s*(v*42+2+8*sin(pi*v))
            z=337+v*19+15*sin(v*pi*1.72)+(u-.5)*(11+4*v)
            return x,91+18*sin(v*pi)+8*v+3*sin(3*pi*u),z
        grid(looplay,12,16,lambda u,v: (yellow,sienna,yellow)[min(2,int(3*u))])
        for u in (0,1):l([looplay(u,j/20) for j in range(21)],1.4,sunlight)
        def end(u,v):
            t=338+v*(241+16*s)+u*8
            x=s*(6+v*21)+(u-.5)*(16+18*v)
            w,d,c,*_=dims(t)
            return (x,d+c+12+4*sin(9*v+.52*s)+2*sin(u*12)+max(0,folds(pi-x/w,t)),t)
        grid(end,12,20,lambda u,v: stripes(u*12/56,v))
        for u in (0,1):l([end(u,j/25) for j in range(26)],1.48,ochre)
        for i in range(13):
            p=Vector(end(i/12,1))
            l([p,p+Vector((0,.4,rng.uniform(2,5)))],.85,yellow,4)
    b((0,92,338),(12,12,12),sienna,17,9)
    for x in (-5,1,7):l([(x,93,329),(x-2,104,338),(x-2,93,348)],2.8,ochre,7,False,3)

    section('Neck and upper torso')
    def chest(x,y,t,a,d):
        k=max(0,cos(a))**2*exp(-((t-234)/38)**2)
        return x,y+(16*exp(-(x/11)**2)-8*exp(-((abs(x)-36)/27)**2))*k,t
    torso=shape([(104,28,30),(125,31,31),(143,34,33),(156,49,39),(166,80,48),
            (177,91,53),(193,88,62,0,-6),(212,89,80,0,-12),(225,88,85,0,-15),
            (239,87,85,0,-14),(251,85,85,0,-14),(267,81,67,0,-5),(289,72,61),(348,69,56)],
            skin,64,2,mod=chest)
    freckles(torso,146,153,242)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' arm')
        arm=shape([(180,25,30,s*91),(212,33,36,s*103,1),(255,31,35,s*110,3),
            (281,30,33,s*115,4),(312,27,30,s*126,6),(324,29,30,s*131,3),
            (345,30,31,s*139,0),(365,26,28,s*146,-2),(393,20,22,s*156,-8),
            (415,16,18,s*162,-14),(438,15,16,s*163,-16),(455,17,17,s*164,-16)],skin,28,2)
        freckles(arm,121,254,442)
        b((131*s,25,321),(17,14,21),skin)
        section(side+' hand')
        hands(s,164,-16,437,skin)
        # A visible edge of the thumb and knuckles where the fingers curve.
        for j in range(4):b((s*(154+6*j),-30+5*j,468),3.7,skin,8,4)
        section(side+' gathered upper sleeve')
        puff=shape([(167,12,21,s*91,0,.7),(174,22,31,s*94,1,1.1),(192,28,40,s*100,1,1.6),
          (212,35,47,s*105,1,2.6),(231,40,47,s*109,1,3.8),(243,36,40,s*110,1,3.4),
          (250,29,35,s*110,1,1),(255,31,37,s*111,1,.65),(265,35,39,s*111,1,2.4)],
          cream,56,2,14,lambda x,y,t,a,d:(x,y,t-8*s*sin(a)))
        for j in range(14):
            a=(j*tau-1.23)/14
            l([puff(a,t,.4) for t in (177,187,198,211,222,230,240,249)],
              [.3,.7,.9,1,1.1,1,.8,.2],bone,5,False,2)
        loop(puff,251,2.04,'e3b57d')
        loop(puff,264,1.5,bone,.5,56)


    section('Claret bodice')
    bodice=shape([(231,92,90,0,-17),(243,93,90,0,-16),(255,92,89,0,-17),
                   (270,88,82,0,-13),(288,79,70,0,-5),(299,76,65),(316,75,63),
                   (327,77,65),(334,80,68)],wine,60,2,mod=lambda x,y,t,a,d:
                   (x,y,t+max(0,(246-t)/15)*11*cos(a)**2+max(0,(t-317)/17)*21*max(0,cos(a))**4))
    loop(bodice,231,2.3,damson,.4,60)
    loop(bodice,232,1.34,gold,2.52,60)
    loop(bodice,237,1.3,ruby,.5,60)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' shoulder piece')
        trace=profile([(0,69,-78,244),(.08,71,-73,230),(.18,73,-59,206),(.28,73,-41,186),
           (.41,72,-26,163),(.48,72,1,156),(.56,72,29,166),(.69,73,45,187),(.84,74,55,216),(1,74,52,244)])
        def strap(u,v):
            x,y,z,*_=trace(v)
            w=(u-.5)*(20+8*(v-.5)**2)
            return s*(x+w),y+cos(pi*v)*w,z+.16*w
        grid(strap,10,26,wine)
        for u,r,c in [(0,2.1,damson),(.16,1.08,gold),(.93,1.46,ruby),(1,2.1,damson)]:
            l([strap(u,j/26) for j in range(27)],r,c)
        # Fill the back from the shoulders to the waist under the kerchief.
        def back(u,v):
            a=s*(1.04+u*(pi-1.04))
            t=169+v*87
            return torso(a,t,4+4*sin(v*pi))
        grid(back,28,21,wine)
        for a in (.69,2.53):
            l([bodice(s*a,t,.74) for t in range(232,335,4)],1.26,damson)
            l([bodice(s*(a+.028),t,1) for t in range(232,335,4)],.75,ruby)
        def cup(u,v):
            a=.857+u*(1.33-.23*v)
            t=235-62*v
            k=5+4*sin(v*pi)
            x,y,t=torso(s*a,t,k)
            return x,y-(1-v)*5*cos(a),t
        grid(cup,19,21,wine)
        l([cup(0,j/24) for j in range(25)],2.3,damson)
        l([cup(.017,j/24) for j in range(25)],1.22,gold)
    section('Three laced openings')
    for centre,t,n in [(0,236,6),(-1.35,265,4),(1.35,265,4)]:
        def holes(s,i,d):
            a=centre+s*(.181 if not centre else .20)
            z=t+i*(18.78 if not centre else 20.5)
            return bodice(a,z,d)
        for s in (-1,1):
            for i in range(n):
                b(holes(s,i,1.3),4.13,brass,10,6)
                b(holes(s,i,3.3),2.6,dark,8,5)
                if i==n-1: continue
                pts=[]
                for j in range(9):
                    u=j/8
                    angle=centre+s*(1-2*u)*(.181 if not centre else .20)
                    z=t+(i+u)*(18.78 if not centre else 20.5)
                    pts.append(bodice(angle,z,5+s*.84))
                l(pts,1.33,ochre)
        if not centre:
            l([bodice(0,tj,1.08) for tj in range(233,335,3)],1.8,damson)
            l([bodice((j/8-.5)*.352,236,4.55) for j in range(9)],1.56,ochre)
        else:
            s=1 if centre>0 else -1
            for k in (-1,1):
                l([(s*76,-22,333),(s*89,-27+13*k,345),(s*95,-29+20*k,370),
                   (s*89,-25+12*k,368),(s*76,-22,338),(s*95,-43+18*k,370),(s*101,-53+14*k,391+7*k)],
                   [2,2,2,2,2,1.9,1.66],ochre,6,False,4)
                b((s*101,-53+14*k,391+7*k),2.8,gold,8,5)
    section('Portrait')

    face_rows=[(30,16,24,0,2),(38,28,37,0,1),(52,39,47,0,0),(67,43,51,0,0),
         (78,42,50,0,-1),(86,41.5,50,0,-1),(94,41,50,0,-1),
         (101,42.5,50,0,-2),(108,41,49,0,-3),(115,39,49,0,-4),
         (122,36.5,46,0,-7),(130,32,40,0,-12),(136,26,33,0,-18),
         (140,17,22,0,-23),(142,5,9,0,-29),(142.7,1,3,0,-28)]
    def sculpture(x,y,z,a,d):
        X=abs(x)
        def hill(u,v,w,h):
            return exp(-((X-u)/w)**2-((z-v)/h)**2)
        relief=(4.4*hill(19,80,14,5)-3.4*hill(17,89,10,6)+
                4.7*hill(24,100,11,8)+1.7*hill(19,108,9,7)+
                8*hill(0,95,7.2,15)+7.3*hill(0,103,7.2,5.3)+
                7.7*hill(6.6,104,4,3.4)+1.45*hill(0,106,2,4)+
                2*hill(6,114,10,4)+2.36*hill(0,120,14,5)+
                2.45*hill(0,133,12,6)+.45*hill(1.7,111,1.5,4)-
                1.14*hill(14,115,3.2,3.1))
        return x,y-relief*max(0,cos(a))**.35,z-9
    head=shape(face_rows,skin,72,3,mod=sculpture)
    spec=profile(face_rows)
    def face(x,z,d=0):
        w,h,_,y,_=spec(z)
        X,Y,Z=sculpture(x,y-h*sqrt(max(0,1-(x/w)**2)),z,asin(max(-1,min(1,x/w))),d)
        return X,Y-d,Z
    ear=mat('Warm blush','9f4d36')
    lid=mat('Rose shadow','883d28')
    lip=mat('Vermilion','9f3c2c',0,.47)
    lower=mat('Soft coral','c65840',0,.43)
    cocoa=mat('Coffee','4c231b',0,.53)
    iris=mat('Hazel','71421b',0,.42)
    pupil=mat('Darkest brown','1e1212',0,.47)
    white=mat('Pearl','fff1d9',0,.28)
    pollen=fleck
    for s in (-1,1):
        l([face(x*s,z,d) for x,z,d in [(3.2,106.2,1),(5,105.5,1.65),(7,105.5,1.23),(8.15,106.5,.51)]],
          [.24,.76,.81,.21],cocoa,6,False,2)
    section('Hazel eyes and freckles')
    for s in (-1,1):
        def brow(x,z,d): return face(x*s,z,d)
        l([brow(x,z,1.05) for x,z in [(6.5,82),(10,80.7),(16,79),(21.5,78.4),(26.5,79.5),(30,80)]],
          [.45,2.3,2.85,2.43,1.11,.14],cocoa,8,False,3)
        def lens(u,v,d=0):
            w=sin(u*pi)**.77
            x=7+20*u
            z=91.6-2.6*u+(v-.57)*7.16*w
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
        for i in range(31):
            x=rng.uniform(18,36)
            z=rng.uniform(96,102.2)-.024*(x-24)**2
            if i>=25: x,z=rng.uniform(25,34),rng.uniform(62,77)
            b(brow(x,z,.58),rng.uniform(.43,1.17),pollen,6,3)
    section('Smile')
    def lips(u,v,top):
        x=(u-.5)*31
        n=abs(x/15.5)
        z=118-2*n**2
        w=(sin(pi*u))**.76
        dz=-(3.2+1.17*exp(-((n-.30)/.17)**2)) if top else 4.55
        return face(x,z+dz*v*w,.61+w*(1.55*sin(v*pi)+1.98*(1-v)))
    for top in (True,False): grid(lambda u,v:lips(u,v,top),24,5,lip if top else lower)
    l([lips(i/22,0,True) for i in range(23)],[.21+.53*sin(pi*i/22) for i in range(23)],cocoa,6)
    for s in (-1,1):
        l([face(x*s,z,.6) for x,z in [(12.5,117),(15.75,114.3),(17.36,114.64)]],[.22,.75,.19],lid,6,False,3)

    section('Nape and parting')
    b((0,18,60),(50,49,45),hair,24,14)
    b((0,-2,32),(43,38,14),hair,21,11)
    def lock(p,r,c):
        l(p,r,c,8,False,3)
        l([(x,y-k*.94,z) for (x,y,z),k in zip(p,r)],[max(.23,k*.17) for k in r],gloss,5,False,3)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' temple curls')
        for j in range(4):
            lock([(s*x,y+j*5,z-j*3.1) for x,y,z in [(0,-45,46),(11,-49,38),(22,-47,40),(28,-44,49),
                (30,-38,51),(40,-31,56),(45,-26,64),(42,-27,74),(37,-30,78),(41,-33,87)]],
                [4,6,6.6,5.3,4.7,5.7,5.7,3.8,2,.56],hair if j%2 else chestnut)
        for i in range(4):
            path=[]
            for j in range(14):
                path.append((s*(40+i*4+5*sin(j*1.65+i)),i*17-19+5*cos(1.6*j)+i*j*.36,95+j*(6.4+.55*i)))
            lock(path,[6.8*(1-(j/13)**2)+.55 for j in range(14)],hair if i%2 else chestnut)
        section(side+' ear')
        def flared(u,v,h=0):
            x=s*(48+v*22*cos(u)+6*v*sin(u))
            z=86-v*13*sin(u)-.32*(s*x-48)
            y=-10-6*v**2-2*cos(u)*v-h
            return x,y,z
        grid(lambda a,t:flared(tau*a,.025+.975*t),27,6,ear,True)
        l([flared(tau*i/28,1) for i in range(28)],3.3,skin,7,True)
        l([flared(-2+i*.25,.58,2) for i in range(16)],1.86,skin)
        b((41*s,-15,94),(5,5,4),skin)
        b((48*s,-18,98),2.72,gold,9,6)
        section(side+' annulated horn')
        # Broad at the temple, then turning behind and below the projecting ear.
        curvepath=profile([(-.03,25,-20,53,22),(0,28,-20,50,21),(.13,42,-19,39,20),
                 (.26,60,-9,34,18.3),(.39,74,11,38,17),(.51,81,35,54,15.2),
                 (.62,83,43,73,13.2),(.73,80,40,91,11),(.83,72,29,101,8.5),
                 (.93,61,13,102,5.6),(1,52,1,93,.7),(1.04,49,-2,88,.19)])
        def centre(t):
            x,y,z,*_=curvepath(t)
            return Vector((s*x,y,z))
        def ridge(a,t,h=0):
            d=(centre(t+.006)-centre(t-.006)).normalized()
            axis=d.cross(Vector((.6*s,-.62,.65))).normalized()
            if axis.length<.05:axis=d.orthogonal().normalized()
            axis2=d.cross(axis)
            rr=curvepath(t)[3]
            r=rr*(.98+.055*cos(tau*19*t)+.019*cos(4*a))+h
            return centre(t)+r*(axis*cos(a)+axis2*sin(a))
        def hornpigment(u,v):
            if v>.92:return '573623'
            ix=int(v*19*6)%6
            return ('9a623b','b07b50','69452f','573422','825033','a57049')[ix]
        grid(lambda u,v:ridge(tau*u,v),16,114,hornpigment,True,True)
        for j in range(1,19):
            l([ridge(tau*i/17,j/19+.0028*sin(i*.74),.17) for i in range(17)],1.55-j*.045,'c59668',5,True)
    section('Scarf crown')
    # The long back folds begin at the crown rather than covering the horns.
    def scarf(a,t,h=0):
        width,depth,y=sd(t)[:3]
        p=h+1.62*sin(a*7+t*.03)
        return ((width+p)*sin(a),y+(depth+p)*cos(a),t)
    sd=profile([(16,6,11,11),(19,26,28,12),(35,43,48,18),(57,50,52,23),
             (84,49,53,26),(106,48,50,31),(128,44,32,29),(143,41,20,20)])
    grid(lambda u,v:scarf((u-.5)*3.58,16+127*v**1.5),60,28,silk)
    for t in (19,24):
        l([scarf(-1.59+i*3.18/38,t,1.3) for i in range(39)],2.3,ruby)
    section('Flowered kerchief')
    def falling(u,v,d=0):
        t=76+v*(160-71*abs(u)**1.21)
        x=u*(47+27*sin(v*1.62))+.038*v*t
        y=sd(76)[1]+sd(76)[2]+v*25-26*u*u+6*sin(9*u+3*v)+2.5*cos(18*u+v)+d
        return x,y,t
    grid(lambda u,v:falling(u*2-1,v),55,26,silk)
    for u in (-1,1):
        l([falling(u,j/28,1.25) for j in range(29)],1.87,ruby)
    for v in (.942,.99):
        l([falling(j/30,v,1.18) for j in range(-30,31)],1.37,coral)
    def rose(f,x,z,r):
        for i in range(6):
            a=tau*i/6
            leaf(f,x,z,x+cos(a)*r,z+sin(a)*r,.274*r,bud,2.1,1.21)
            leaf(f,x,z,x+cos(a+.37)*r*.69,z+sin(a+.37)*r*.69,.185*r,coral,3.3,.77)
        b(f(x,z,2.76),.215*r,cream,8,5)
        for a in [.77,1.78,3.76,4.44,5.81]:
            leaf(f,x+r*.85*cos(a),z+r*.85*sin(a),x+r*1.72*cos(a+.19),z+r*1.72*sin(a+.19),.19*r,leafgreen,1.77,1.66)
    def roses(x,z,d):return falling(x/63,z/154,d+1.15)
    for x,z,r in [(8,83,18.4),(-29,56,11),(-34,105,14),(33,46,12),(39,107,9)]:
        rose(roses,x,z,r)
    def top(x,z,d):return scarf(x/46,z,d+1.29)
    for x,z,r in [(-7,55,16),(-47,65,12),(48,57,14)]:
        rose(top,x,z,r)
    section('Individual kerchief fringes')
    for i in range(-17,18):
        t=i/17
        p=Vector(falling(t,1))
        m=rng.uniform(27,39)+9*(1-abs(t))
        l([p,p+Vector((1,2,m*.36)),p+Vector((0,4,m*.76)),p+Vector((1,3,m))],[1.68,1.44,1.54,.9],silk if i%2 else ruby,5,False,2)
        b(p+Vector((1,3,m-3)),1.62,coral,6,4)

