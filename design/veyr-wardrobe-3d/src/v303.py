"""V303. Kharoven basket dancer. Pattern coordinates follow the painted elevation."""
from form import *

U = .001872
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

def slippers(s,base,upper,sole,edge,gold,flower,accent,clog=False):
    # Profiles from the curled toe to the back counter. Separate upper, welt and heel.
    shoe=profile([(-119,2,905,910),(-115,15,898,913),(-107,24,893,914),
           (-94,31,888,916),(-72,32,880,916),(-45,30,869,914),
           (-30,28,866,914),(-23,26,869,914),(-2,25,885,914),(18,25,879,914),
           (37,24,869,914),(46,20,864,914),(51,14,867,913),(54,3,879,907)])
    def turn(x,y,z):
        return s*(base+x-.172*y),.88*y+.172*x,z
    def top(x,y,d):
        w,h,bt,*_=shoe(y)
        return turn(x,y,h+(bt-h)*(1-sqrt(1-min(.999,(x/w)**2)))-d)
    def vamp(u,v):
        y=-119+173*v
        w,h,bt,*_=shoe(y)
        a=tau*u
        return turn(w*sin(a),y,h+(bt-h)*(1-cos(a)) if cos(a)>0 else bt-cos(a)*2)
    grid(vamp,20,23,upper,True,True)
    def welt(u,v):
        y=-119+173*v
        w,h,bt,*_=shoe(y)
        w+=1.65
        k=max(0,min(1,(y+57)/42))
        depth=min(10,925-bt)*(1-k)+(9*k)
        return turn(w*sin(tau*u),y,bt-3+(.5-.5*cos(tau*u))*depth)
    grid(welt,16,24,sole,True,True)
    for side in (-1,1):
        for dh,co,r in [(-2,edge,2.1),(2,sole,1.3)]:
            l([turn(side*(shoe(y)[0]+1.0),y,shoe(y)[2]+dh) for y in range(-119,55,6)],r,co)
    shape([(913,24,26,s*(base-2),17),(921,24,25,s*(base-2),17),(923,23,24,s*(base-2),17)],sole,24)
    b(turn(0,-71,917),(30,24,6),sole,18,8)
    sprig(top,0,-54,9,gold,flower,accent,False)
    for sign in (-1,1):
        l([top(sign*xx,yy,.6) for xx,yy in ((1,-69),(11,-68),(20,-64),(25,-57),(28,-47))],.94,gold,6,False,2)
        leaf(top,sign*14,-67,sign*25,-73,2.35,gold,1)
        leaf(top,sign*23,-61,sign*24,-51,2,accent,1)
    l([turn(23*sin(tau*i/28),6-40*cos(tau*i/28),865+20*sin(tau*i/28)**2) for i in range(28)],2.2,edge,7,True)
    l([top(0,y,.7) for y in range(-118,-43,5)],.8,flower,5)

def build():
    rng=random.Random(303)
    red=mat('Wool hose','9c3022',0,.81)
    skin=mat('Warm amber','bd714c',0,.56)
    gold=mat('Spun gold','f2af4b',.42,.37)
    bronze=mat('Antique brass','ba6730',.58,.36)
    goldsilk=mat('Wheat','e29a26',0,.68)
    straw=mat('Marigold','d7851e',0,.7)
    sunlight=mat('Light silk','ffc656',.04,.52)
    coffee=mat('Dark leather','4b241b')
    cream=mat('Biscuit linen','f8d7a4',0,.76)
    flax=mat('Cream silk','fff0c1',.1,.42)
    orange=mat('Harvest poppy','c24921')
    leafgreen=mat('Willow stitch','67632c')
    green=mat('Fern wool','444829',0,.77)
    moss=mat('Green satin','666536',.12,.53)
    trim=mat('Deep olive','292a18')
    basket=mat('Rust weave','95381f',0,.8)
    brick=mat('Terracotta','a6431f',0,.8)
    loam=mat('Brown weave','79321e')
    umber=mat('Umber petticoat','4a241d',0,.82)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' slipper')
        slippers(s,36,straw,coffee,gold,leafgreen,orange,flax)
        section(side+' stocking')
        leg=shape([(610,40,44,s*46,7,0),(690,41,43,s*43,4,.6),
                   (733,38,43,s*41,8,.7),(763,33,39,s*39,11,.58),
                   (804,24,30,s*37,9,.65),(829,20,25,s*36,6,.47),
                   (847,21,24,s*36,5,.5),(859,22,25,s*36,3,.6),
                   (873,21,26,s*36,2,.52),(894,23,33,s*36,-1,0)],red,36,1,12)
        loop(leg,850,1.3,red)
        loop(leg,856,1.26,red)
    section('Gathered petticoat')
    # The crossing bands alternately dip and rise over a continuous gathered skirt.
    # Warp and weft are independent mesh sections. Their maximum radii agree at each crossing.
    dims=profile([(340,62,55,0),(361,77,66,2),(382,97,77,4),(422,124,96,7),(460,136,104,10),
        (522,151,117,12),(588,165,128,14),(647,177,142,16),(694,189,153,16),(725,192,158,15)])
    def skirt(a,t,d=0):
        rx,ry,y,*_=dims(t)
        v=(t-340)/385
        r=d+(2+3.4*v)*sin(11*a+.003*t)+2.4*sin(7*a+.021*t)
        hem=6*sin(9*a+.7)+4*cos(4*a)+2*cos(17*a)
        return (rx+r)*sin(a), y-(ry+r)*cos(a), t+v*v*hem+1.6*v*sin(8*a+.016*t)
    grid(lambda u,v:skirt(tau*u,342+381*v),100,17,umber,True)
    # Turned under hem and lining close the underside of the raised weaving.
    grid(lambda u,v:skirt(tau*u,723-7*v,-11*v),120,1,loam,True)
    grid(lambda u,v:skirt(tau*u,716-223*v,-11),100,2,umber,True)
    section('Skirt • upright bands')
    count=20
    step=tau/count
    def warp(i,u,t):
        a=step*(i+.33*(u-.5)*1.62)
        d=9.7-5*cos(pi*((t-389)/62+i))+.5*sin(6*pi*u)
        if u<.05 or u>.95: d=-.4
        return skirt(a,t,d)
    for i in range(count):
        def panel(u,v):
            u=(0,.06,.49,.94,1)[round(4*u)]
            return warp(i,u,345+378*v)
        grid(panel,4,27,lambda u,v: (basket if i%3 else brick) if .25<u<.75 else loam)

    section('Skirt • crossing bands')
    for j in range(6):
        def course(u,v):
            a=u*tau
            t=389+j*62+(v-.5)*33
            d=9.7+5*cos(pi*(count*u+j))
            if v<.05 or v>.95: d=-.42
            return skirt(a,t,d)
        grid(lambda u,v:course(u,(0,.07,.5,.93,1)[round(4*v)]),120,4,
             lambda u,v: brick if .25<v<.75 else loam,True)
    section('Gathered petticoat')
    l([skirt(i*tau/140,721,6) for i in range(140)],6.9,basket,8,True)
    l([skirt(i*tau/140,719,12) for i in range(140)],1.42,bronze,5,True)
    for i in range(85):
        a=i*tau/85
        l([skirt(a,716,11),skirt(a+.003,722,13.3),skirt(a+.005,727,9)],1.16,gold,5)
    section('Embroidered apron')
    # Three lobes and two short side pieces, stitched all round.
    aw=profile([(357,45,66),(382,58,93),(425,62,112),(487,73,121),(553,92,134),(599,96,142),(660,99,154)])
    def cloth(x,z,d):
        w,f,*_=aw(z)
        a=x/w
        return x,-f+(.14*f)*a*a-d+1.66*sin(7*a+z*.015),z
    def tip(a):
        if abs(a)<.43: return 577+74*sqrt(max(0,1-(a/.43)**2))
        return 558+41*sqrt(max(0,1-((abs(a)-.715)/.285)**2))+9*(1-abs(a))
    def apron(u,v,d=0):
        a=u*2-1
        z=367+v*(tip(a)-367)
        return cloth(a*aw(z)[0],z,d)
    grid(apron,56,14,cream)
    l([apron(j/84,1,1) for j in range(85)],2.8,orange,6)
    for k in range(49):
        u=(k+.5)/49
        l([apron(u,1,3.8),apron(u,.971,1)],.95,orange,5)
    for s in (-1,1):
        u=(s+1)*.5
        l([apron(u,k/24,1) for k in range(25)],2.4,orange,6)
        for k in range(21):
            l([apron(u,k/21,2.1),apron(abs(u-.04),k/21,1)],.96,orange,5)
        def flap(u,v,d=0):
            x=s*(50+v*34+(u-.5)*(14+21*v))
            z=385+v*(97+10*sin(pi*u))
            return cloth(x,z,d+8)
        grid(flap,8,10,cream)
        l([flap(0,j/16,1) for j in range(17)]+[flap(j/9,1,1) for j in range(1,10)]+[flap(1,j/16,1) for j in range(15,-1,-1)],2,orange,6)
        l([flap(.5,j/16,1) for j in range(1,16)],1.26,leafgreen,5)
        for k in range(4):
            x=59+k*6
            z=410+19*k
            for sign in (-1,1):
                leaf(lambda x,z,d:cloth(x,z,8+d),s*x,z,s*(x-3+sign*7),z-13,2.4,leafgreen,1.8)
        b(flap(.5,.015,2),(6.1,4.7,7),bronze,10,7)
        b(flap(.5,.01,6),3.7,flax,9,6)
        sprig(cloth,s*61,579,14,leafgreen,orange,leafgreen,False)
        l([cloth(s*x,z,1.6) for x,z in [(0,551),(9,526),(20,505),(34,493)]],2,leafgreen,6,False,3)
        bloom(cloth,35*s,493,14,leafgreen,orange,orange)
    sprig(cloth,0,547,32,leafgreen,orange,leafgreen)
    sprig(cloth,0,620,19,leafgreen,leafgreen,leafgreen)
    for s in (-1,1):
        leaf(cloth,0,545,s*32,510,6.6,leafgreen,2,-s*4)
        leaf(cloth,0,469,s*29,449,7,orange,2,s*3)
    section('Pleated silk blouse')
    bodice=shape([(144,27,26),(153,29,30),(164,31,34,0,1,.6),(173,52,47,0,1,.7),(188,79,58,0,-1,.88),
       (205,88,69,0,-6,1.15),(226,88,80,0,-10,1.28),(243,87,83,0,-14,1.5),
       (257,82,80,0,-14,1),(270,77,68,0,-10,.6),(284,70,58,0,-5,0),(316,58,48),(350,60,55)],
       goldsilk,64,1,23,lambda x,y,t,a,d:(x,y+.10*max(0,56-abs(t-245))*exp(-x*x/74)*max(0,cos(a)),t))
    stand=shape([(144,29,31),(149,30,31),(162,32,34),(168,39,39)],straw,32)
    for z in (146,166): loop(stand,z,1.8,bronze)
    for a in (0,pi):
        l([bodice(a,t,1.52) for t in range(146,270,4)],1.83,bronze,6)
        for s in (-1,1):
            def neck(x,z,d): return bodice(a+s*(.34+x/58),z,d+1)
            sprig(neck,0,207 if a==0 else 192,10.7,leafgreen,orange,cream,False)
            bloom(neck,0,171,8,orange,orange,cream)
    section('Green bodice')
    corset=shape([(258,84,80,0,-12),(270,81,75,0,-10),(282,77,69,0,-8),(297,71,63,0,-5),
             (317,65,58,0,-1),(334,65,60,0,0),(350,72,65,0,-2),(365,84,78,0,-4),
             (382,95,89,0,-6)],green,40,2,mod=lambda x,y,t,a,d:(x,y,t-max(0,t-348)*.8*sin(a)**2+8*cos(a*3+pi)*max(0,(282-t)/24)))
    for z,r,c in [(258,4.2,trim),(262,1.2,gold),(378,2,bronze),(382,4.7,trim)]:
        loop(corset,z,r,c,1)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' shoulder strap')
        path=profile([(0,49,-69,268),(.078,53,-80,250),(.15,59,-78,235),(.25,65,-60,211),(.37,68,-39,188),
                      (.52,68,0,174),(.67,66,33,188),(.79,62,46,207),(.91,58,55,234),(1,53,49,265)])
        def strap(u,v,d=0):
            x,y,z,*_=path(v)
            w=23*(u-.5)
            return s*(x+w+.54*d),y+cos(pi*v)*(.83*w-d),z+sin(pi*v)*(.28*w-d)
        grid(strap,5,26,green)
        for u in (0,1):
            l([strap(u,j/28,1) for j in range(29)],3.3,trim,6)
            l([strap(abs(u-.17),j/28,1.75) for j in range(29)],.95,gold,5)
        section('Green bodice')
        def vine(x,z,d): return corset(s*(.55+x/76),z,d+.66)
        sprig(vine,0,360,18,cream,orange,gold)
        for a in (.96,2.12):
            l([corset(s*a,z,1) for z in range(264,379,6)],2,moss,6)
    section('Brass eyelets and laces')
    for a in (0,pi):
        for s in (-1,1):
            l([corset(a+s*.105,z,1.1) for z in range(260,383,5)],3,trim,6)
            for i in range(6):
                b(corset(a+s*.151,272+18*i,2),3.8,bronze,7,4)
                b(corset(a+s*.151,272+18*i,5.25),2,coffee,6,3)
        for i in range(5):
            for s in (-1,1):
                l([corset(a+s*(.15-.3*k/5),272+18*(i+k/5),6+s*.8) for k in range(6)],1.46,gold,6)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' tiered sleeve')
        # Flaring upper edges fall over gathered under-sleeves.
        for j,(x,z) in enumerate(((95,181),(116,228),(139,280),(159,339))):
            rx=[40,44,48,54][j]
            h=[58,64,61,61][j]
            start=j==0
            coords=[(z,15 if start else 27,23 if start else 35,s*(x-13),0,1.3),
                 (z+9,23 if start else 28,34,s*(x-7),0,2.1),
                 (z+h*.56,rx*.83,45,s*x,0,2.82),
                 (z+h-8,rx,53,s*(x+3),0,3.8),
                 (z+h,rx*.994,54,s*(x+4),0,4.4),
                 (z+h+4,rx*.83,48,s*(x+4),0,3)]
            if j<3: coords.append((z+h+10,29,30,s*(x+5),0,1))
            else: coords.extend([(409,42,46,s*165,-1,3.3),(421,31,34,s*168,-2,2.6),(427,19,23,s*171,-3,1)])
            def tier(x,y,t,a,d):
                v=min(1,(t-z)/h)
                return x,y,t-v*(11*s*sin(a)+4*cos(4*a+j*.9)+2*sin(7*a+j))
            puff=shape(coords,straw if j%2 else goldsilk,44,2,11,tier)
            loop(puff,z+h-2,1.7,sunlight,0,44)
            for i in range(11):
                a=(tau*i-(z+h)*.006)/11
                l([puff(a,t,.18) for t in (z+5,z+15,z+29,z+h-11,z+h-4)],[.2,.53,.78,.85,.66],sunlight,5)
        section(side+' cuff and hand')
        wrist=shape([(416,20,23,s*167,-2),(420,21,24,s*168,-3),(449,18,19,s*186,-8),
                (456,18,19,s*188,-9)],goldsilk,24,2,mod=lambda x,y,t,a,d:(x,y,t-6*s*sin(a)))
        for t in (419,452): loop(wrist,t,2.1,bronze)
        for a in range(4):
            def cuff(x,z,d): return wrist(a*pi/2+x/22,z,d)
            sprig(cuff,0,449,7.3,leafgreen,orange,flax,False)
        hands(s,190,-9,451,skin)
    section('Wing sockets')
    nectar=mat('Amber glass','e8b476',.08,.32,.23)
    opal=mat('Opal glass','eabca8',.05,.39,.17)
    vein=mat('Amber tracery','df9145',.19,.41)
    edge=mat('Wing edging','b86532',.22,.44)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section('Wing sockets')
        b((32*s,49,202),(14,7,17),trim,13,7)
        l([((32+13*sin(i*tau/24))*s,56,203+16*cos(i*tau/24)) for i in range(24)],2.8,bronze,7,True)
        for j in (0,1):
            section(side+(' lesser wing' if j else ' long wing'))
            def wing(u,v):
                # Camber keeps the trailing edge above the raised basket weave.
                h=sin(v*pi)
                w=(47 if j==0 else 34)*(h**.69)*(.47+.98*v)+2.4*(1-v)+.35
                x=32+(50 if not j else 34)*v+(8 if j else 4)*h
                y=54+(148 if not j else 119)*v+(16 if not j else 29)*h
                z=203+v*(428 if j==0 else 230)
                return s*(x+w*u),y+w*(.23*(1-u*u)-.28*u),z-6*u*h
            grid(lambda u,v:wing(2*u-1,v),6,26,opal if not j else nectar)
            for h in (-1,1):
                l([wing(h,i/36) for i in range(37)],[2.65-i*.048 for i in range(37)],edge,6)
            for a in (-.58,-.16,.31,.68):
                l([wing(a+.064*sin(i*.36+a),i/24) for i in range(25)],
                  [1.73-.052*i for i in range(25)],vein,5)
            for i in range(5):
                lower=(-1,-.58,-.16,.31,.68,1)[i]
                upper=(-1,-.58,-.16,.31,.68,1)[i+1]
                for k in range(3,12,2):
                    v=(k+.5*(i%2)+rng.uniform(-.14,.14))/13
                    dv=.052 if i>=2 else -.038
                    q1=lower+(.06*sin(v*8.64+lower) if lower>-1 else 0)
                    q2=upper+(.06*sin((v+dv)*8.64+upper) if upper<1 else 0)
                    l([wing(q1,v),wing((q1+q2)*.5,v+dv*.36),wing(q2,v+dv)],.79,vein,5)
    section('Neck and face')
    shape([(98,29,27,0,4),(125,26,25,0,0),(138,24,24,0,0),(154,25,23,0,0),(166,28,28)],skin,26)
    face_rows=[(30,15,28,0,2),(39,29,41,0,2),(52,38,47,0,1),(67,42,49,0,0),
         (78,42,50,0,-1),(86,41.5,50,0,-1),(94,41,50,0,-1),
         (101,40.5,49,0,-2),(108,39,48,0,-3),(115,36.5,47,0,-4),
         (122,33.5,43,0,-7),(130,28.5,37,0,-12),(136,21,30,0,-18),
         (140,13,22,0,-23),(142,5,9,0,-29),(142.7,1,3,0,-28)]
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
        return x,y-relief*max(0,cos(a))**.35,z
    head=shape(face_rows,skin,88,3,mod=sculpture)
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
    iris=mat('Hazel','6d361a',0,.42)
    pupil=mat('Darkest brown','1e1212',0,.47)
    white=mat('Pearl','fff1d9',0,.28)
    pollen=mat('Pollen','ffe4b2',.09,.45)
    for s in (-1,1):
        b((41*s,-1,97),(9.5,7.8,14),skin,13,9,(.14,0,.4*s))
        b((44*s,-6,97),(5,3.5,9),ear,10,6,(.09,0,.43*s))
        l([(s*(41+6*sin(i*.3)),-9,97+9*cos(i*.3)) for i in range(14)],1.8,skin,6)
        b((42*s,-7,109),2.65,gold,9,6)
        l([face(x*s,z,d) for x,z,d in [(3.2,106.2,1),(5,105.5,1.65),(7,105.5,1.23),(8.15,106.5,.51)]],
          [.24,.76,.81,.21],cocoa,6,False,2)
    section('Eyes and pollen dots')
    for s in (-1,1):
        def brow(x,z,d): return face(x*s,z,d)
        l([brow(x,z,1.05) for x,z in [(6.5,81),(10,79.7),(16,78),(21.5,77.4),(26.5,78.5),(30,81)]],
          [.45,2,2.32,1.95,1.11,.14],cocoa,8,False,3)
        def lens(u,v,d=0):
            w=sin(u*pi)**.77
            x=7+20*u
            z=91.6-2.6*u+(v-.57)*8.35*w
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
    section('Smile')
    def lips(u,v,top):
        x=(u-.5)*31
        n=abs(x/15.5)
        z=118-3.5*n**2
        w=(sin(pi*u))**.76
        dz=-(3.2+1.17*exp(-((n-.30)/.17)**2)) if top else 4.55
        return face(x,z+dz*v*w,.61+w*(1.55*sin(v*pi)+1.98*(1-v)))
    for top in (True,False): grid(lambda u,v:lips(u,v,top),24,5,lip if top else lower)
    l([lips(i/22,0,True) for i in range(23)],[.21+.53*sin(pi*i/22) for i in range(23)],cocoa,6)
    for s in (-1,1):
        l([face(x*s,z,.6) for x,z in [(12.5,117),(15.75,114.3),(17.36,114.64)]],[.22,.75,.19],lid,6,False,3)
    section('Gathered curls')
    nut=mat('Chestnut curls','783f25',0,.56)
    copper=mat('Copper curls','995025',0,.54)
    caramel=mat('Honey curls','b5672e',0,.45)
    glint=mat('Sunlit locks','dd9148',0,.46)
    b((0,23,79),(54,50,58),nut,23,15)
    b((0,-5,45),(49,46,26),nut,23,14)
    b((0,56,76),(51,33,45),copper,18,11)
    def lock(p,r,c):
        l(p,r,c,8,False,3)
        # One loose filament catching the light on the outside of each curl.
        q=[]
        for (x,y,z),R in zip(p,r):
            nx=x/55
            ny=(y-16)/55
            nz=(z-75)/50
            m=sqrt(nx*nx+ny*ny+nz*nz)
            q.append((x+.86*R*nx/m,y+.86*R*ny/m,z+.86*R*nz/m))
        l(q,[max(.28,R*.15) for R in r],glint,5,False,2)
    for s in (-1,1):
        for j in range(3):
            y=21-18*j
            lock([(s*x,y+dy,z) for x,dy,z in [(7,-10,46),(24,1,28+j*4),(45,7,36+j*3),(54,14,52+j*5),(49,16,75),(56,12,87),(70,13,93),(69,14,105),(57,13,112)]],
                 [11,14,12,11,11,8,7,4,.46],(nut,caramel,copper)[j])
        lock([(s*x,y,z) for x,y,z in [(0,-43,59),(8,-48,52),(17,-47,50),(24,-42,56),(27,-40,63),(35,-32,68),(39,-27,62)]],
             [1,6.4,6,5.7,4.4,2.4,.32],copper)
        lock([(s*x,y,z) for x,y,z in [(0,-42,55),(10,-45,42),(22,-44,41),(32,-39,52),(35,-32,68),(45,-26,79),(53,-28,76),(55,-29,67)]],
             [4,10,9,8.5,6.6,5.9,3.8,.56],caramel)
        lock([(s*x,y,z) for x,y,z in [(12,-37,38),(33,-32,47),(43,-27,62),(42,-27,80),(36,-23,91),(39,-24,103),(48,-25,111),(49,-28,121),(43,-32,127),(44,-33,138),(51,-35,144),(50,-36,152),(42,-34,155)]],
             [6,9,10,7,4,3.4,3.1,2.7,2.2,2,1.35,1,.28],copper)
        lock([(s*x,y,z) for x,y,z in [(34,36,78),(47,29,92),(51,15,114),(42,10,122),(37,13,130),(41,19,139),(47,16,141)]],
             [13,13,10,6,4.2,2.6,.33],caramel)
        lock([(s*x,y,z) for x,y,z in [(43,15,63),(57,5,65),(63,4,83),(60,9,102),(66,10,107),(76,9,104),(80,10,93)]],
             [12,12,9.3,6.7,4,3,.52],caramel)
    lock([(-8,34,32),(-11,27,22),(-4,20,16),(7,20,17),(14,26,23),(14,30,31),(6,31,34)],
         [4,5,6.5,6,4.5,2,.56],caramel)
    # A nest of swept spirals around the bun, keeping the headband visible below it.
    for i in range(9):
        a=tau*i/9
        cx=42*sin(a)
        cy=54+9*sin(a*3)
        cz=69-36*cos(a)
        b((cx,cy,cz),(16,19,16),copper if i%2 else nut,12,7)
        p=[];rr=[]
        for j in range(12):
            q=a+tau*j/7
            r=16-1.03*j
            p.append((cx+r*sin(q),cy+7+10*sin(j*pi/13),cz-r*cos(q)))
            rr.append((9.7-7.7*(j/11)**1.85)*(1 if j else .25))
        l(p,rr,caramel if i%3 else copper,8,False,2)
        l([(x,y+R*.9,z) for (x,y,z),R in zip(p,rr)],[R*.115 for R in rr],glint,5,False,2)
    lock([(10,86,56),(-6,87,52),(-20,83,60),(-21,84,78),(-7,88,90),(8,86,91),(19,83,78),(17,85,63),(8,87,62),(0,90,68),(2,91,76)], [8,11,10,9,8,7.3,6.8,6,5,4,.96],caramel)
    section('Floral headband')
    def ribbon(u,v,d=0):
        a=tau*u
        x=(57+3*cos(a*3)+d)*sin(a)
        y=12-(48+2*max(0,-cos(a))+d)*cos(a)
        z=80-42*cos(a)+6*sin(3*a)+(v-.5)*23
        return x,y,z
    grid(ribbon,56,4,cream,True)
    for v in (0,1): l([ribbon(j/56,v,.5) for j in range(56)],2.3,orange,6,True)
    for i in range(24):
        b(ribbon(i/24,.5,1.4),2.65,orange,8,5)
    def band(x,z,d): return x,63-.008*x*x+d,z
    sprig(band,0,133,6,leafgreen,orange,orange,False)
    for s in (-1,1):
        for j,(x,y,z) in enumerate([(55,-24,66),(66,-16,75),(64,-17,87)]):
            if s==1 and j>0: continue
            for k in range(6):
                a=k*tau/6
                b((s*(x+5*sin(a)),y-3,z+5*cos(a)),(2.7,2.9,4.9),flax if j!=2 else goldsilk,8,5,(.05,a,.18*s))
            b((s*x,y-6,z),3.7,orange,8,6)
            l([(s*(x+4),y,z+3),(s*(x+10),y+5,z+10),(s*(x+7),y+9,z+20)],[1.3,3.3,.3],leafgreen,6,False,2)
    section('Antennae')
    for s in (-1,1):
        for j in (0,1):
            p=[(s*x,y,z) for x,y,z in ([(37,-18,56),(47,-21,38),(61,-24,26),(76,-24,22),(93,-24,28),(101,-24,39)] if j==0 else
                                     [(30,-11,52),(38,-12,32),(48,-11,21),(62,-10,15),(75,-8,17)])]
            l(p,[2.45-1.61*i/(len(p)-1) for i in range(len(p))],bronze,7,False,4)
            b(p[-1],(2.2,2,4.5) if not j else (2.7,1.33,1.55),bronze,8,5,(0,-s*.55,0))
