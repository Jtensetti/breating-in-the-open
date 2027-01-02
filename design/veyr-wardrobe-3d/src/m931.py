"""931 · The Seed Bearer. Forest guardian of the Cinderweald, Kharoven."""
from form import *

U = .002018
def xyz(p):
    return (p[0]*U,p[1]*U,(927-p[2])*U)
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
            d+=m*(1.13 if t>410 else 1)*(cos(a*folds+.006*t)+.43*sin(a*(folds-2)-.009*t)+.23*sin(a*2*folds-.02*t))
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
def hands(sign,x,y,t,skin):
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
def build():
    rng=random.Random(931)
    skin=mat('Chestnut complexion','86482f',0,.59)
    fleck=mat('Warm freckles','6c3120',0,.62)
    sand=mat('Honey highlights','db8955',0,.58)
    wool=mat('Coal wool','342a2b',0,.86)
    inner=mat('Underskirt','261f24',0,.83)
    cream=mat('Unbleached linen','ffe2b7',0,.82)
    bone=mat('Pleats','ffeecf',0,.82)
    tobacco=mat('Tobacco cord','8f5436')
    gold=mat('Aged gold','e1a34b',.62,.36)
    brass=mat('Brass eyelets','ae743a',.51,.39)
    yellow=mat('Amber canvas','c17b2c',0,.78)
    sunlight=mat('Straw','de9134',0,.67)
    sienna=mat('Russet stripe','8b4321',0,.76)
    ochre=mat('Lacing','dd8534',0,.62)
    dark=mat('Oxhide','432926',0,.67)
    wine=mat('Oxblood twill','622a23',0,.75)
    ruby=mat('Madder piping','93282b',0,.73)
    damson=mat('Shade of plum','420f1a',0,.78)
    bark=mat('Antler bark','57301e',0,.82)
    coral=mat('Coral yarn','d66037',0,.66)
    stitch=mat('Mycelium','ffddb0',0,.6)
    maple=mat('Maple leaf','c64d15',0,.72)
    hair=mat('Black curls','211718',0,.57)
    chestnut=mat('Walnut hair','362223',0,.58)
    gloss=mat('Hair sheen','5b3730',0,.55)
    leather=mat('Shoe leather','67402c',0,.62)

    hide=mat('Spotted leather','9b6740',0,.71)
    basalt=mat('Cinder wool','41312b',0,.88)
    fungus=mat('Pale mycelium','e5bd92',0,.68)
    russet=mat('Sleeve embroidery','954a28',.03,.62)
    shell=mat('Seed pocket lining','4b3021',0,.68)
    straw=mat('Pale grain','f7cd8b',0,.72)
    bean=mat('Chocolate beans','63301c',0,.63)
    corn=mat('Ochre seed','c57427',0,.69)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' leg')
        leg=shape([(353,25,40,s*32,3),(392,38,53,s*37,5),(410,44,59,s*39,6),(458,41,58,s*41,4),
            (515,46,61,s*49,-2),(572,36,39,s*62,-11),(588,35,41,s*62,-12),
            (615,34,41,s*62,-2),(655,41,46,s*65,7),(684,39,45,s*65,11),
            (726,32,36,s*65,8),(764,25,30,s*65,4),(791,22,25,s*69,2),
            (809,22,26,s*69,2),(832,23,28,s*69,-3),(846,21,24,s*69,-3)],skin,26,2)
        section(side+' ankle boot')
        def foot(x,y,t):
            return (s*(69+x-.15*y),y+.15*x,t+54)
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
        grid(upper,24,21,leather,True,True)
        grid(welt,16,24,dark,True,True)
        shape([(901,26,27,s*68,8),(907,27,27,s*68,8),(920,24,24,s*68,8),(926,23,23,s*68,8)],dark,22,1)
        for k in (-1,1):
            l([welt(.252*k,j/28,1) for j in range(29)],1.26,tobacco)
            l([upper(.171*k,.39+j*.60/25,1.1) for j in range(26)],1.87,tobacco)
        l([upper(t/80,.40,1.04) for t in range(-14,15)],1.8,tobacco)
        l([upper(t/80,.365,1.04) for t in range(-14,15)],.91,ochre)
        for i in range(11):
            a=(i-5)/32
            l([upper(a,.338,1.2),upper(a,.32,1.1)],.85,ochre)
        ankle=shape([(784,27,32,s*69,1),(812,26,31,s*69,1),(849,22,28,s*69,1),
                (866,24,32,s*69,-4),(880,25,40,s*69,-12),(888,26,42,s*69,-17)],leather,28)
        for k in (-1,1):
            l([ankle(k*.65,t,1.3) for t in range(811,885,5)],1.26,dark)
            for i in range(5):
                t=824+i*12
                b(ankle(k*.51,t,1.4),3.12,brass,8,4)
                if i<4:l([ankle(k*.51*(1-2*u/6),t+12*u/6,3.8+k*.7) for u in range(7)],1.27,ochre)
    # Radial cloth layers. The four lower edges fall at different heights.
    dims=profile([(329,60,54,0,1.88),(364,72,61,1,2.4),(407,92,76,3,3.66),
          (471,106,82,4,4.4),(536,113,89,6,5.63),(640,126,102,7,6.51),
          (710,134,115,8,6.63),(752,145,120,7,7.77),(800,155,126,5,8.52),(864,154,128,4,8.14)])
    def folds(a,t,h=0):
        w,d,y,q,_=dims(t)
        r=q*(1+.29*max(0,(t-520)/290))*(cos(14*a+.003*t)+.56*sin(8*a+.006*t)+.31*cos(25*a-.005*t))+h
        return (w+r)*sin(a),y-(d+r)*cos(a),t
    def root(f,x,z,size,c):
        # A long filament forks on both sides. Every vein follows the local
        # cloth point, including the raised ribs of the lower skirt.
        def twig(points,r):
            l([f(x+i*size,z-j*size,2.74) for i,j in points],[a*size for a in r],c,4)
        twig([(0,0),(-4,19),(1,33),(-2,58),(8,73),(6,84)],[1.91,1.83,1.4,1.32,.93,.33])
        for s in (-1,1):
            twig([(0,9),(11*s,19),(17*s,32),(36*s,40),(43*s,51)],[1.82,1.31,1.2,.92,.28])
            twig([(17*s,32),(19*s,45),(27*s,57),(25*s,64)],[1.12,.84,.59,.19])
            twig([(11*s,19),(30*s,22),(35*s,28),(45*s,29)],[1.11,.93,.61,.23])
            twig([(-1,53),(10*s,57),(13*s,66),(19*s,73)],[1.21,.92,.64,.26])
            for i,j in [(25,64),(43,51),(19,73)]:
                b(f(x+i*size*s,z-j*size,2.74),1.28*size,c,6,4)
    for k,(begin,end,reach,c,name) in enumerate([(506,836,-9,inner,'Dark underlayer'),
           (467,802,3,wool,'Mycelium tier'),(402,715,7,basalt,'Middle tier'),(337,632,12,wool,'Short upper tier')]):
        section(name)
        def tier(a,v,h=0):
            hem=end+8*sin(5*a+.35*k)+10*cos(3*a+.76*k)+7*sin(9*a+.56*k)
            if k==1:hem-=21*abs(sin(a))**4
            if k==3:hem-=60*abs(sin(a))**3
            return folds(a,begin+v*(hem-begin),reach+h)
        grid(lambda u,v:tier(tau*u,v),91,13,c,True)
        for v,r,col in [(1,2.13,dark),(.977,1.21,hide)]:
            l([tier(tau*j/112,v,.93) for j in range(112)],r,col,5,True)
        if k==1:
            for j in range(10):
                a=tau*(j+.5)/10
                def veins(x,t,r):return tier(a+x/150,1-(801-t)/322,r)
                root(veins,0,790,.97 if j%2 else 1.15,fungus)
    # Two distinct panels leave some charcoal wool visible at the hips.
    for back in (False,True):
        section(('Rear' if back else 'Front')+' saffron apron')
        def apron(u,v,h=0,back=back):
            a=(u-.5)*2*(.86+.024*cos(v*pi))+(pi if back else 0)
            t=342+v*((263 if back else 318)-48*abs(2*u-1)**2)
            w,d,y,q,_=dims(t)
            r=20+q+3.26*cos(22*a+t*.005)+1.55*sin(31*a+t*.003)+h
            return (w+r)*sin(a),y-(d+r)*cos(a),t
        def colour(u,v):
            return (sienna,sienna,russet,yellow,yellow,yellow,sunlight,yellow,ochre,yellow)[int(u*100)%10]
        grid(apron,100,18,colour)
        for v in (.953,1):
            l([apron(j/100,v,1.2) for j in range(101)],1.46,ochre if v==1 else sunlight)
        for u in (0,1):
            l([apron(u,j/25,1.01) for j in range(26)],1.72,sienna)
        for j in range(72):
            p=Vector(apron(j/72,1))
            l([p,p+Vector((.5,.3,rng.uniform(3,8)))],[1.26,.78],ochre,4)
        for x in (-73,0,73):
            def pattern(x,t,r):return apron(.5+x/256,1-(640-t)/(262 if back else 318),r)
            root(pattern,x,633,.78 if x else .69,stitch)

    # Each bag is a hollow lined shell. Separate tabs secure it to the cloth
    # without joining adjacent seed lots. Contents are distinct mesh groups.
    for j,(name,c) in enumerate([('Pale',straw),('Dark',bean),('Amber',corn)]):
        section(name+' seed pocket')
        x=(j-1)*56
        y=-129 if j==1 else -117
        z=464 if j==1 else 443
        def pocket(a,t,h=0):
            w=(1+.036*sin(t*pi)-.28*max(0,t)**5)
            return (x+(24.2*w+h)*sin(a),y-(17.1*w+h)*cos(a)-3*t,
                    z+64*t+cos(a)*(8*(1-t)+2))
        def lining(u,v):
            a=tau*u
            if v<=.45:
                return pocket(a,.967-v/.45*.967,0)
            elif v<=.55:
                return pocket(a,0,-2*(v-.45)/.1)
            else:
                return pocket(a,.902*(v-.55)/.45,-2)
        grid(lining,23,20,lambda u,v:shell if v>.534 else hide,True,True)
        l([pocket(tau*i/32,0,-.96) for i in range(32)],2.14,tobacco,6,True)
        l([pocket(tau*i/32,.913,.51) for i in range(32)],1.74,leather,5,True)
        for s in (-1,1):
            l([pocket(s*1.35,t/16,1.03) for t in range(16)],1.16,leather)
            def tab(u,v):
                p=Vector(pocket(s*(2.18+u*.88),.17+v*.39))
                q=Vector(apron(.5+(x+s*(22-16*u))/222,(z-354+v*45)/305,-4,False))
                return p.lerp(q,v)
            grid(tab,8,5,leather)
            b(pocket(s*.96,.14,1.1),1.66,brass,7,4)
        # A low welt reinforces the turned base and the striped edge.
        for h in (.06,.85):
            l([pocket(a*tau/24,h,.92) for a in range(24)],.95,leather,4,True)
        for k in range(-5,6):
            l([pocket(k*.23+.03,.11,.85),pocket(k*.23+.14,.11,.85)],.71,fungus,4)
        section(name+' seeds')
        b((x,y-1.6,z+30),(16.4,11.44,25.12),c,13,7)
        for n,r,hz in [(12,.73,3.4),(6,.38,1.4),(1,0,-1.62)]:
            for k in range(n):
                a=tau*k/n+.18*j
                b((x+22*r*sin(a),y-13*r*cos(a),z+hz+rng.random()),
                    (3.4,2.56,2.97),c,9,5,(.16*rng.random(),.34*sin(a),a*.43))
    section('Wound ochre sash')
    sash=shape([(326,69,62,0,-2),(331,74,65,0,-2),(340,77,68),(350,79,71),
                (358,81,73),(362,80,73)],tobacco,48,2,0,
               lambda x,y,t,a,d:(x,y,t+4*cos(2*a+.11*t)))
    for i in range(4):
        path=[sash(tau*j/65,332+7*i+3*sin(j*tau/65*2+.85*i),2.1) for j in range(65)]
        l(path,4.53,yellow if i%2 else hide,8,True)
    b((52,-61,349),(15,14,16),yellow,17,9,(0,.63,0))
    for j in range(-2,3):
        l([(41+5*j,-63,335),(50+4*j,-74,346),(55+4*j,-73,355),(63+4*j,-62,358)],2.84,
          sunlight if j%2 else sienna,5,False,3)
    for s in (-1,1):
        def sashend(u,v):
            return (53+v*(23+29*s)+(u-.5)*(19+7*v),-63-(27-12*s)*sin(1.95*v)+4*u+2.6*cos(10*u),
                    356+v*(74+s*11)+4*sin(pi*u))
        grid(sashend,12,16,yellow)
        for u in (0,1):l([sashend(u,j/17) for j in range(18)],1.7,tobacco)
        for k in range(9):
            p=Vector(sashend(k/8,1))
            l([p,p+Vector((s*3,-1,rng.uniform(4,9)))],1.23,sunlight,4)
    section('Shoulders and chest')
    def chest(x,y,t,a,d):
        k=max(0,cos(a))**2*exp(-((t-231)/37)**2)
        return x,y+(19*exp(-(x/9)**2)-9*exp(-((abs(x)-36)/27)**2))*k,t
    torso=shape([(112,25,26),(137,25,29),(155,31,34),(169,63,44),
            (180,80,48),(193,79,56,0,-6),(212,78,72,0,-12),(226,76,78,0,-13),
            (239,77,79,0,-13),(251,76,79,0,-14),(267,74,63,0,-5),(289,63,54),(353,61,51)],
            skin,64,2,mod=chest)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' arm')
        arm=shape([(182,19,24,s*82),(209,28,30,s*88,1),(255,26,29,s*95,3),
            (281,24,28,s*102,4),(311,23,26,s*111,6),(335,24,27,s*118,3),
            (355,23,25,s*124,0),(379,21,24,s*133,-2),(401,17,19,s*143,-8),
            (424,14,16,s*151,-14),(445,13,14,s*158,-17),(467,12,15,s*160,-21)],skin,28)
        section(side+' hand')
        hands(s,160,-20,451,skin)
        section(side+' embroidered sleeve')
        puff=shape([(175,9,16,s*79,1,1.33),(188,21,29,s*87,1,2.1),(209,31,41,s*94,2,2.77),
          (232,33,45,s*98,4,3.54),(253,31,39,s*99,4,2.7),(276,30,39,s*103,4,2.15),
          (297,33,41,s*109,3,3.56),(315,42,45,s*113,3,4.12),(331,37,43,s*114,1,3.14),
          (340,22,28,s*118,-2,2.7)],cream,52,2,12,
          lambda x,y,t,a,d:(x,y,t+(4*cos(3*a+.029*t)+4*sin(7*a+.044*t))*min(1,(t-175)/96)))
        def vine(x,z,r):return puff(s*(1.09+x/34),z,r+1.23)
        for x in (-11,0,11):l([vine(x,t,.86) for t in range(188,333,4)],1.35 if not x else .78,russet)
        for k in range(10):
            t=199+14*k
            for j in (-1,1):
                leaf(vine,0,t,j*8.6,t-9,1.65,russet,1.41,.7*j)
        cuff=shape([(333,24,30,118*s,-1,1.3),(345,25,30,121*s,-1,1.07),
          (358,24,29,123*s,-1,1.22),(367,26,30,126*s,-2,1.45)],cream,36,2,11,
          lambda x,y,t,a,d:(x,y,t-8*sin(a)*s))
        for t,r,c in [(336,2.66,'dbb082'),(347,1.54,bone),(361,1.53,'dbb082'),(367,1.44,bone)]:
            loop(cuff,t,r,c,.52)
    section('Laced bodice')
    bodice=shape([(232,83,84,0,-15),(248,84,87,0,-15),(257,82,86,0,-14),
             (272,78,78,0,-10),(291,71,63,0,-4),(310,65,56),(330,63,56),(356,68,58)],
             wine,64,2,mod=lambda x,y,t,a,d:(x,y,t+5*max(0,(246-t)/14)*cos(2*a)))
    for t,r,c in [(232,2.84,damson),(236,1.38,russet)]:
        loop(bodice,t,r,c,1.34,64)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' shoulder piece')
        trace=profile([(0,62,-75,243),(.18,64,-57,206),(.38,64,-34,172),
              (.48,64,1,162),(.58,63,28,170),(.78,65,45,199),(1,66,48,244)])
        def strap(u,v):
            x,y,z,*_=trace(v)
            w=(u-.5)*(26+9*(v-.5)**2)
            return s*(x+w),y+cos(pi*v)*w,z+.16*w
        grid(strap,10,26,wine)
        for u,r,c in [(0,2.1,damson),(.16,1.06,hide),(.93,1.46,russet),(1,2.1,damson)]:
            l([strap(u,j/26) for j in range(27)],r,c)
        def upperpart(u,v):
            a=s*(.8+u*(pi-.8))
            t=169+v*80
            return torso(a,t,5+3*sin(v*pi))
        grid(upperpart,30,20,wine)
        l([upperpart(0,j/24) for j in range(25)],2.3,damson)
        def branch(x,t,d):return bodice(s*(.55+x/76),t,d+1.55)
        l([branch(10*sin(k*.24),329-k*3,1) for k in range(29)],1.21,fungus)
        for i in range(5):
            z=327-i*16
            x=10*sin((329-z)*.08)
            for k in (-1,1):
                leaf(branch,x,z,x+14*k,z-14,1.87,fungus,1.07,k*1.52)
                b(branch(x+14*k,z-14,1.3),1.46,gold,7,5)
    section('Cross lacing')
    for s in (-1,1):
        for i in range(5):
            t=245+i*20
            b(bodice(s*.213,t,1.51),4.34,brass,10,6)
            b(bodice(s*.213,t,4.26),2.65,dark,8,5)
            if i<4:l([bodice(s*.213*(1-2*u/8),t+20*u/8,5.6+s*.78) for u in range(9)],1.54,ochre)
        l([bodice(.136*s,t,2.2) for t in range(232,333,4)],2.5,damson)
    grid(lambda u,v:bodice((u-.5)*.257,232+v*104,1.58),6,17,inner)
    section('Portrait')

    face_rows=[(39,16,22,0,2),(43,28,34,0,1),(52,39,47,0,0),(67,43,51,0,0),
         (78,42,50,0,-1),(86,41.5,50,0,-1),(94,41,50,0,-1),
         (101,42.5,50,0,-2),(108,41,49,0,-3),(115,39,49,0,-4),
         (122,36.5,46,0,-7),(130,32,40,0,-12),(136,26,33,0,-18),
         (140,18,22,0,-23),(142,5,9,0,-29),(142.7,1,3,0,-28)]
    def sculpture(x,y,z,a,d):
        X=abs(x)
        def hill(u,v,w,h):
            return exp(-((X-u)/w)**2-((z-v)/h)**2)
        relief=(4.4*hill(18,79,15,5)-3.4*hill(17,89,10,6)+
                6.7*hill(24,100,11,8)+1.7*hill(19,108,9,7)+
                10.3*hill(0,95,7.6,15)+7.3*hill(0,103,7.2,5.3)+
                8.65*hill(6.6,104,4.5,3.4)+1.45*hill(0,106,2,4)+
                2*hill(6,114,10,4)+2.36*hill(0,120,14,5)+
                2.45*hill(0,133,12,6)+.45*hill(1.7,111,1.5,4)-
                1.14*hill(14,115,3.2,3.1))
        return x,y-relief*max(0,cos(a))**.35,z-4
    head=shape(face_rows,skin,64,3,mod=sculpture)
    spec=profile(face_rows)
    def face(x,z,d=0):
        w,h,_,y,_=spec(z)
        X,Y,Z=sculpture(x,y-h*sqrt(max(0,1-(x/w)**2)),z,asin(max(-1,min(1,x/w))),d)
        return X,Y-d,Z
    ear=mat('Warm blush','8e4931')
    lid=mat('Rose shadow','70331c')
    lip=mat('Vermilion','762923',0,.47)
    lower=mat('Soft coral','a45541',0,.43)
    cocoa=mat('Coffee','4c231b',0,.53)
    iris=mat('Hazel','926029',0,.42)
    pupil=mat('Darkest brown','1e1212',0,.47)
    white=mat('Pearl','fff1d9',0,.28)

    for s in (-1,1):
        l([face(x*s,z,d) for x,z,d in [(3.2,106.2,1),(5,105.5,1.65),(7,105.5,1.23),(8.15,106.5,.51)]],
          [.24,.76,.81,.21],cocoa,6,False,2)
    section('Brown eyes and markings')
    for s in (-1,1):
        def brow(x,z,d): return face(x*s,z,d)
        l([brow(x,z,1.05) for x,z in [(6.5,82),(10,80.7),(16,79),(21.5,78.4),(26.5,79.5),(30,80)]],
          [.45,2.3,2.85,2.43,1.11,.14],cocoa,8,False,3)
        def lens(u,v,d=0):
            w=sin(u*pi)**.77
            x=6+21*u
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
    section('Smile')
    def lips(u,v,top):
        x=(u-.5)*31
        n=abs(x/15.5)
        z=118-1*n**2
        w=(sin(pi*u))**.76
        dz=-(3.7+1.37*exp(-((n-.30)/.17)**2)) if top else 5.13
        return face(x,z+dz*v*w,.61+w*(1.55*sin(v*pi)+1.98*(1-v)))
    for top in (True,False): grid(lambda u,v:lips(u,v,top),24,5,lip if top else lower)
    l([lips(i/22,0,True) for i in range(23)],[.21+.53*sin(pi*i/22) for i in range(23)],cocoa,6)
    for s in (-1,1):
        l([face(x*s,z,.6) for x,z in [(12.5,117),(15.75,114.3),(17.36,114.64)]],[.22,.75,.19],lid,6,False,3)

    section('Mycelium cheek marks')
    for s in (-1,1):
        for line in [[(36,70),(33,81),(34,95),(25,99),(16,100)],[(33,81),(25,74),(20,74)],
              [(29,98),(25,104),(26,111)],[(23,99),(17,104)],[(34,95),(36,101)],
              [(0,61),(7,66),(13,64)],[(0,68),(7,72),(11,70)]]:
            l([face(x*s,z,1.36) for x,z in line], [.91-.68*i/len(line) for i in range(len(line))],stitch,5,False,3)
        b(face(24*s,100,1.35),1.33,stitch,8,4)
        section(('Right' if s<0 else 'Left')+' ear')
        b((s*40,-4,98),(8,11,15),skin,14,9)
        b((s*44,-9,98),(4,7,10),ear,12,8)
        l([(s*43,-6,111),(s*44,-8,120)],.81,brass)
        b((s*44,-8,121),(2.2,1.41,3.8),brass)
        section('Mycelium cheek marks')
    section('Dark ringlets')
    b((0,19,80),(50,49,42),hair,24,14)
    b((0,2,58),(46,51,26),hair,21,11)
    def lock(p,r,c):
        l(p,r,c,7,False,2)
        l([(x,y+k*.92,z) for (x,y,z),k in zip(p,r)],[max(.23,k*.17) for k in r],gloss,4)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' temple curls')
        for k in range(5):
            lock([(s*x,y+k*7,t-2*k) for x,y,t in [(1,-49,55),(6,-45,42),(17,-38,37),
                (26,-34,40),(38,-23,54),(47,-6,65),(44,9,83)]],
                [3,5,6,6,7,7,4],hair if k%2 else chestnut)
        for j in range(5):
            lock([(s*x,y+j*8,z-j*2.7) for x,y,z in [(0,-44,55),(11,-48,47),(22,-46,49),(28,-44,58),
                (30,-38,61),(40,-31,65),(45,-26,73),(42,-27,83),(37,-30,87),(41,-33,96)]],
                [4,6,6.6,5.3,4.7,5.7,5.7,3.8,2,.56],hair if j%2 else chestnut)
        section(side+' falling hair')
        for i in range(10):
            a=i*pi/18
            phase=rng.random()*tau
            end=185+133*sin(a)**1.28+18*cos(i*3.4)
            points=[]
            for j in range(25):
                v=j/24
                t=76+v*(end-76)
                radius=51+32*sin(v*pi*.6)+9*sin(v*5*pi+phase)
                x=radius*cos(a)+6*sin(j*1.11+phase)
                y=radius*sin(a)+7*cos(j*1.11+phase)+max(0,t-141)*.22
                points.append((x*s,y,t))
            lock(points,[11.87*(1-(j/24)**3.1)+.68 for j in range(25)],hair if i%2 else chestnut)
        section('Woven roots')
        for k in range(3):
            path=[]
            for j in range(25):
                t=j/24
                a=t*1.76
                x=49*cos(a)+4*cos(j*.76+tau*k/3)
                y=11+68*sin(a)
                z=65+31*t+4.4*sin(j*.76+tau*k/3)
                path.append((x*s,y,z))
            l(path,3.47,leather if k==1 else bark,6)
        for k in range(2):
            path=[(s*(12*sin(j*.45)+9+7*k),80+1.88*j+6*cos(j*.52),91+8*j) for j in range(20)]
            l(path,[4.67*(1-i/20)+.44 for i in range(20)],tobacco,6,False,2)
    b((0,84,95),(17,11,12),leather,15,9)
    for k in (-1,0,1):
        l([(-13+6*k,85,89),(-6+6*k,94,93),(6+6*k,94,98),(10+6*k,85,105)],3.31,bark,6,False,3)
    def foliage(p,q,r,c,back=False):
        a,bv=Vector(p),Vector(q)
        d=bv-a
        n=Vector((.12,1 if back else -1,.07)).normalized()
        u=d.cross(n).normalized()
        def blade(x,z,h):return a+d*z/r+u*x+n*(h+sin(pi*z/r)*2.1)
        leaf(blade,0,0,.4,r,r*.224,c,r*.16,.4)
        for k in (-1,1):
            leaf(blade,0,0,k*r*.41,r*.69,r*.167,c,r*.155,k*1.3)
        l([blade(.1,r*i/7,1.18+sin(i*pi/7)*r*.16) for i in range(8)],.57,ochre,4)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' antler')
        def branch(path,width):
            l([(x*s,y,z) for x,y,z in path],width,bark,9,False,3)
        branch([(22,-42,62),(29,-46,58),(43,-43,49),(51,-35,39),(48,-26,23),(42,-19,16),(33,-16,16),(27,-14,10)],
               [6,5.7,5.24,4.45,3.17,2.1,1.48,.67])
        branch([(49,-32,34),(59,-30,25),(61,-22,14),(57,-18,8)],[3.6,2.25,1.83,.77])
        branch([(41,-18,16),(38,-11,11),(39,-9,8)],[1.84,1.37,.56])
        branch([(31,-44,56),(46,-43,50),(62,-36,53),(72,-32,49),(76,-29,41),(76,-28,28)],[3.95,3.4,2.7,2.5,1.57,.54])
        branch([(58,-38,52),(64,-36,60),(71,-34,62)],[1.77,1.43,.5])
        branch([(73,-32,47),(80,-31,43),(83,-31,37)],[2.46,1.31,.61])
        branch([(60,-24,20),(70,-22,16),(74,-18,17)],[1.94,1.47,.52])
        section(side+' autumn leaves')
        for p,q,r,c in [((74,-30,31),(94,-35,48),23,maple),((73,-29,30),(91,-29,33),17,coral),
            ((70,-21,16),(83,-24,24),13,yellow),((61,-21,16),(70,-20,7),11,maple),((68,-34,61),(71,-31,71),9,coral)]:
            foliage((s*p[0],*p[1:]),(s*q[0],*q[1:]),r,c)
        for j,(x,y,z) in enumerate([(49,28,125),(57,78,131),(69,49,161),(30,128,208)]):
            l([(s*(x-13),y-13,z-19),(s*(x-2),y-3,z-5),(s*x,y,z)],[2.33,1.55,.82],leather)
            foliage((s*x,y,z),(s*(x+15),y+9,z+21),25,maple if j%2 else yellow,True)
