"""V304. Kharoven candle maker. Pattern coordinates follow the painted elevation."""
from form import *

U = .001735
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

def slippers(s,base,upper,sole,edge,gold,flower,accent,clog=True):
    # Profiles from the curled toe to the back counter. Separate upper, welt and heel.
    shoe=profile([(-119,2,876,888),(-115,19,871,892),(-107,32,870,900),
           (-94,40,871,911),(-72,42,869,914),(-45,40,854,911),
           (-30,37,843,905),(-23,35,842,902),(-2,33,853,898),(18,34,854,897),
           (37,33,848,898),(46,27,845,897),(51,19,846,895),(54,3,853,888)])
    def turn(x,y,z):
        return s*(base+x-.098*y),y+.098*x,z
    def top(x,y,d):
        w,h,bt,*_=shoe(y)
        return turn(x,y,h+(bt-h)*(1-sqrt(1-min(.999,(x/w)**2)))-d)
    def vamp(u,v):
        y=-119+173*v
        w,h,bt,*_=shoe(y)
        a=tau*u
        return turn(w*sin(a),y,h+(bt-h)*(1-cos(a))**(1.0 if y < -33 else 1.65) if cos(a)>0 else bt-cos(a)*2)
    grid(vamp,26,34,upper,True,True)
    def welt(u,v):
        y=-119+173*v
        w,h,bt,*_=shoe(y)
        w+=1.65
        k=max(0,min(1,(y+57)/42))
        depth=min(15,925-bt)*(1-k)+(9*k)
        return turn(w*sin(tau*u),y,bt-3+(.5-.5*cos(tau*u))*depth)
    grid(welt,22,32,sole,True,True)
    for side in (-1,1):
        for dh,co,r in [(-2,edge,2.1),(2,sole,1.3)]:
            l([turn(side*(shoe(y)[0]+1.0),y,shoe(y)[2]+dh) for y in range(-119,55,3)],r,co)
    if clog:
        shape([(897,34,34,s*(base-2),17),(905,34,34,s*(base-2),17),(921,31,31,s*(base-2),17),(923,29,30,s*(base-2),17)],sole,24)
        b(turn(0,-71,911),(39,25,12),sole,18,8)
    else:
        shape([(898,33,34,s*(base-2),18),(916,33,34,s*(base-2),18),(921,31,31,s*(base-2),18),(923,29,29,s*(base-2),18)],sole,24)
        b(turn(0,-71,911),(39,25,12),sole,18,8)
    sprig(top,0,-56,10,gold,flower,accent,False)
    for sign in (-1,1):
        l([top(sign*xx,yy,.6) for xx,yy in ((1,-69),(11,-68),(20,-64),(29,-57),(34,-47))],.94,gold,6,False,2)
        leaf(top,sign*14,-67,sign*25,-73,2.35,gold,1)
        leaf(top,sign*23,-61,sign*24,-51,2,accent,1)
        def quarters(y,z,d):
            w,h,bt,*_=shoe(y)
            return turn(sign*(w*sqrt(1-max(0,min(1,(bt-z)/(bt-h)))**2)+d),y,z)
        l([quarters(y,z,1) for y,z in [(-27,889),(-7,885),(5,876),(17,873),(35,866)]],1,gold,5,False,2)
        for y,z in ((-15,886),(-3,881),(7,875),(17,872)):
            leaf(quarters,y,z,y+2,z-9,1.75,accent,1,1.32)
            leaf(quarters,y,z,y+12,z+2,1.92,gold,1,1.2)
    l([turn(29*sin(tau*i/28),6-42*cos(tau*i/28),846-6*cos(tau*i/28)+6*sin(tau*i/28)**2) for i in range(28)],2.9,upper,7,True)

def build():
    rng=random.Random(304)
    wine=mat('Aubergine broadcloth','552c31')
    claret=mat('Damson binding','693730')
    bark=mat('Walnut piping','3d2126')
    bib=mat('Smoked plum linen','34232c',0,.82)
    ink=mat('Midnight velvet','291b29')
    skin=mat('Starry umber','322436')
    gold=mat('Bullion stitch','efa21e',.36,.41)
    flax=mat('Old flax','ffe3a2',.18,.48)
    straw=mat('Braid','c77c20',.21,.56)
    copper=mat('Gilt brocade','e29a2e',.16,.54)
    honey=mat('Marigold linen','da8d23',0,.77)
    light=mat('Daffodil silk','f7b347')
    orange=mat('Madder petals','ce4721')
    red=mat('Cochineal buds','9b331e')
    star=mat('Lake dust','e2af7c',.2,.46)
    cream=mat('Lace','fbdcb1')
    milk=mat('Parchment lace','fff0d6')
    oak=mat('Oak soles','5b331e',0,.76)
    suede=mat('Cordovan','834630')
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' shoe')
        slippers(s,65,suede,oak,straw,gold,flax,light)
        section(side+' stocking')
        leg=shape([(750,32,30,s*65),(797,29,28,s*65),(818,25,25,s*65),(833,24,25,s*65),(852,24,24,s*65),(867,19,21,s*65)],skin,22)
        for j in range(39):
            b(leg(rng.uniform(0,tau),rng.uniform(792,849),.1),rng.uniform(.32,.84),star,5,3)
        section(side+' gathered trouser leg')
        pants=shape([(353,28,44,47*s,4,0),(375,46,54,50*s,2,2),(408,70,84,53*s,5,3),
              (464,83,115,55*s,7,4.8),(508,84,119,57*s,6,3.8),(558,80,112,65*s,5,4.6),
              (604,82,107,71*s,4,5),(667,86,111,78*s,2,6),
              (697,84,107,79*s,1,6.1),(728,73,96,76*s,2,6.3),
              (745,59,76,71*s,3,5.6),(758,44,52,68*s,3,2.5),(766,41,43,67*s,1,1)],honey,64,3,11)
        # A few long, doubled creases breaking up the gathering
        for i in range(11):
            a=(i*tau-3.98)/11
            l([pants(a-.006*(t-676)/11,t,.28) for t in (550,583,606,639,667,691,718,739,751)],
              [.15,.4,.6,.87,.94,.98,1.14,1.3,.25],copper,5,False,2)
        section(side+' removable ankle braid')
        ankle=shape([(751,48,53,67*s,3),(757,49,54,67*s,3),(776,45,47,66*s,2),
                     (790,43,43,66*s,1),(795,41,42,66*s,1)],copper,36)
        for z,r,c in [(756,1.8,straw),(762,1.23,gold),(786,1.4,gold),(791,2,straw)]:
            loop(ankle,z,r,c)
        def tape(u,v,d): return ankle(u/46,v,d)
        l([ankle(i*tau/80,777-2*sin(i*tau/16),.34) for i in range(80)],1,wine,5,True)
        for j in range(25):
            x=j*46*tau/25
            h=777-2*sin(j*tau/5)
            leaf(tape,x,h,x-8,h-9,2.7,wine,1.1,-1.7)
            leaf(tape,x+2,h,x+7,h+5,1.7,red if j%3==0 else claret,1.1,1.2)
        for j in range(5): bloom(tape,j*46*tau/5,777,7,wine,red,wine)
    section('Jacket and waist sash')
    shape([(153,47,45),(180,89,55),(207,101,66),(232,103,71),(258,90,78,0,-5),(280,84,78,0,-9),(298,77,67,0,-7),(312,67,60),(328,67,59),(347,70,61),(385,90,71)],bib)
    coat=shape([(160,49,46),(177,79,56),(195,106,65),(221,110,75),(241,102,83,0,-4),
                (268,96,91,0,-7),(284,96,91,0,-9),(303,90,82,0,-5),(322,81,72),
                (330,77,69),(346,78,69),(355,92,77),(368,106,86),(381,117,95),(389,122,98)],wine,48,2,mod=lambda x,y,t,a,d:(x,y,t-42*(max(cos(a),0)**3)*max(0,(t-339)/50)))
    sash=shape([(317,81,73),(323,82,74),(331,80,73),(338,81,72),(346,80,71),(351,83,73)],bark,38)
    loop(sash,327,1.45,claret)
    loop(sash,346,1.25,claret)
    loop(coat,386,3.8,gold,0,60)
    loop(coat,380,1.15,straw,0,60)
    for a0 in (-2.32,2.32,pi):
        l([coat(a0,t,1.4) for t in range(219,386,3)],1,bark,6)
        for t in range(227,385,10):
            l([coat(a0,t,1.9),coat(a0,t+4,2)],.94,gold,5)
    for i in range(37):
        a=pi*.27+pi*1.46*i/36
        l([coat(a,379,1),coat(a,374 if i%2 else 371,1.4)],.89,gold,5)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' jacket facing')
        # The two forward lapels are separate, lightly quilted over the placket.
        def front(x,z,d):
            a=asin(min(1,x/((95 if z<303 else 95-(z-303)*.7))))
            X,Y,T=coat(s*a,z)
            return X,Y-d-2,T
        def lapel(u,v):
            z=199+118*v
            return front(24+59*u+5*(1-v),z,1+2*sin(v*pi)*sin(u*pi))
        grid(lapel,18,18,claret)
        l([lapel(0,i/24) for i in range(25)]+[lapel(i/16,1) for i in range(1,17)],3.7,gold,7)
        for i in range(11):
            l([lapel(.045,.1+.079*i),lapel(.112,.1+.079*i)],1.0,flax,5)
        for i in range(7):
            l([lapel(.15+.119*i,.985),lapel(.15+.119*i,.947)],.95,flax,5)
        sprig(lambda x,z,d: front(x,z,d+2.25),53,307,12.4,gold,cream,flax,False)
        section(side+' slashed sleeve')
        sleeve=shape([(186,24,32,s*94,0),(204,35,48,s*112,1),(227,39,49,s*123,2),
                    (253,42,48,s*130,4,1),(283,41,45,s*136,4,1.25),(303,40,43,s*139,7,1.6),
                    (320,40,43,s*141,6,2.0),(328,37,41,s*145,6,1),
                    (337,40,42,s*146,6,2),(346,39,42,s*149,5,1.7),(368,40,42,s*153,5,1),
                    (380,39,40,s*155,4,0)],wine,36,2,6,
                    lambda x,y,t,a,d:(x,y,t-12*s*sin(a)*max(0,(t-305)/75)))
        loop(sleeve,378,4,gold)
        loop(sleeve,371,1.3,straw)
        for j in range(24):
            a=j*tau/24
            l([sleeve(a,369,.75),sleeve(a,364 if j%2 else 360,.55)],.92,flax,5)
        def arm(x,z,d): return sleeve(s*(.55+x/42),z,d+.75)
        sprig(arm,0,350,28,gold,orange,copper)
        b(arm(0,242,1.2),2.1,flax,7,5)
        section(side+' hand and forearm')
        armlo=shape([(341,27,29,s*148,6),(382,30,31,s*157,4),(403,27,27,s*164,3),
                 (426,22,22,s*173,1),(453,17,17,s*181,-3),(470,15,16,s*184,-6),(486,14,15,s*184,-8)],skin,26)
        for i in range(89):
            b(armlo(rng.uniform(0,tau),rng.uniform(372,477),0),rng.uniform(.32,1.0),star if i%4 else gold,5,3)
        hands(s,184,-6,467,skin,milk)
    section('Flowered apron')
    bibwidth=profile([(347,53,91,16),(382,75,111,25),(413,97,122,28),(456,114,136,36),
                  (502,128,143,41),(553,139,145,47),(597,148,142,54),(661,149,138,55),(713,148,134,54)])
    def apron(x,z,d):
        w,f,h,*_=bibwidth(z)
        a=x/w
        y=-f+h*a*a-d+2.1*sin(a*12+.004*z)-1.5*cos(a*7-z*.006)
        return x,y,z
    def hem(a):
        if abs(a)<.375: return 640+66*sqrt(max(0,1-(a/.375)**2))
        return 635+45*sqrt(max(0,1-((abs(a)-.6875)/.3125)**2))-14*abs(a)
    def outer(u,v,d=0):
        a=u*2-1
        z=348+v*(hem(a)-348)
        return apron(bibwidth(z)[0]*a,z,d)
    grid(outer,64,28,bib)
    def band(u,v,lower):
        a=u*2-1
        if lower:
            z=620-40*a*a+(hem(a)-634+40*a*a)*v
        else: z=469-33*a*a+42*v
        return apron(bibwidth(z)[0]*a,z,1.8)
    for lower in [False,True]:
        section('Gilt scalloped hem' if lower else 'Gold apron stripe')
        grid(lambda u,v:band(u,v,lower),64,6,copper)
        for v in (0,1):
            l([band(j/64,v,lower) for j in range(65)],1.26,gold,5)
            for i in range(23):
                l([band((i+.5)/23,v,lower),band((i+.51)/23,abs(v-.093),lower)],.78,flax,5)
    l([outer(j/112,1,1) for j in range(113)],3.8,straw,7)
    for j in range(56):
        u=(j+.5)/56
        l([outer(u,1,4.2),outer(u,.981,2.4)],.92,flax,5)
    for u in (0,1):
        section('Flowered apron')
        l([outer(u,k/38,1.5) for k in range(39)],3.1,straw,7)
        for j in range(31):
            l([outer(u,j/31,4),outer(abs(u-.023),j/31,1.72)],1,flax,5)
        l([outer(abs(u-.146),i/50,2) for i in range(14)],2.3,red,6)
        for j in range(9):
            l([outer(abs(u-.14),j/34,3),outer(abs(u-.17),j/34,3)],.93,gold,5)
    sprig(apron,0,461,23,gold,orange,flax)
    sprig(apron,0,612,24,flax,orange,copper,False)
    for s in (-1,1):
        l([apron(s*x,z,1.6) for x,z in [(16,587),(45,575),(70,581),(91,572),(101,549)]],1.26,flax,6,False,3)
        for x,z in [(62,580),(89,574)]:
            leaf(apron,s*x,z,s*(x-13),z-21,4.4,copper,1.8,-s*3)
            leaf(apron,s*x,z,s*(x+14),z+8,3.8,flax,1.5,s*2.9)
        bloom(apron,s*101,551,20,gold,orange,copper)
    # Traces of pale wax caught in the ornamental hem.
    section('Gilt scalloped hem')
    for u in (.118,.20,.29,.45,.57,.72,.825,.91):
        x,y,z=band(u,.86,True)
        for j in range(5):
            dx=rng.uniform(-7,7)
            h=rng.uniform(3,14)
            b(apron(x+dx,z-h*.64,2.32),(h*.41,1.3,h),cream,7,5)
    section('Double fluted collar')
    for j in (0,1):
        # Starched radial knife pleats, much longer in front.
        def flounce(u,v):
            a=u*tau
            q=a*(38-j*3)+j*pi*.3+v*.78
            ct=cos(a)
            ripple=(cos(q)+.24*cos(2*q))*v**.67
            radius=48+(96-17*j)*v+2.4*ripple+2*cos(a*7)*v
            y=-(44+(85-11*j)*v)*ct
            z=144-9*j+11*ct+v*(56-11*j+33*ct+3*ct*ct)+7.3*ripple+v*1.6*sin(a*9)
            return radius*sin(a),y,z
        grid(flounce,228,7,cream if not j else milk,True)
        l([flounce(i/228,1) for i in range(228)],1.68,milk,5,True)
        for i in range(38-j*3):
            u=(i+.002)/(38-j*3)
            l([flounce(u-.78*v/(tau*(38-j*3)),v) for v in (.04,.28,.5,.75,.93,.99)],
                [.35,.58,.73,.77,.71,.24],cream if j else flax,5)
        for i in range(76-6*j):
            b(flounce((i+.24)/(76-6*j),1),1.9,cream,6,4)
    section('Head and ears')
    shape([(106,32,31),(129,38,36),(167,45,43),(186,50,53)],skin)
    head=shape([(15,5,7,0,3),(18,21,24,0,3),(26,35,43,0,5),(40,45,53,0,5),(59,50,56,0,5),
                (78,49,56,0,4),(96,45,53),(117,40,44,0,-4),(135,29,39,0,-8),(146,15,24,0,-21),(149,4,8,0,-32)],skin,34,2)
    for s in (-1,1):
        b((48*s,-2,92),(9,14,18),skin,14,8,(.21,0,s*.19))
        b((53*s,-9,91),(4,7,11),ink,10,6,(.09,0,s*.19))
    for j in range(91):
        b(head(rng.uniform(0,tau),rng.uniform(23,120),.2),rng.uniform(.4,.96),star,5,3)
    section('Folded nape and cowl')
    def cowl(u,v,d=0):
        a=u*tau
        z=120+(30+19*cos(a*2)-6*cos(a))*v+5*cos(a)
        r=52+18*v+4*sin(2.5*v*pi-1.6*cos(a))+d
        return r*sin(a),-r*cos(a),z
    grid(cowl,64,12,wine,True)
    l([cowl(i/64,1) for i in range(64)],5.4,claret,8,True)
    l([cowl(i/64,.47) for i in range(64)],6.3,bark,8,True)
    l([(x,69-.008*x*x,121+.002*x*x) for x in range(-65,66,5)],
      [15-.00165*x*x for x in range(-65,66,5)],wine,12)
    def nape(x,z,d):
        return x,77-.006*x*x+(z-111)*1.55+d,z
    def mantle(u,v):
        x=(u-.5)*146
        return nape(x,111+10*(x/74)**2+v*(44-35*(x/74)**2),0)
    grid(mantle,30,8,claret)
    for v in (0,1):
        l([mantle(j/36,v) for j in range(37)],5,bark,8)
    sprig(nape,0,151,10,gold,orange,copper,False)
    for s in (-1,1):
        l([nape(x*s,z,1) for x,z in [(3,149),(20,143),(36,135),(53,123)]],1.5,gold,5,False,3)
        leaf(nape,31*s,137,29*s,119,3.7,gold,2)
        leaf(nape,36*s,135,56*s,129,3.7,gold,2)
    section('Raised hood and vine stitch')
    hood=shape([(11,4,8,0,-4),(14,22,32,0,-6,1),(24,38,53,0,-5,2),
                (46,53,69,0,0,2.6),(72,63,76,0,6,2.8),(91,66,79,0,6,3.1),
                (104,63,76,0,4,2.9),(119,59,68,0,0,3),(140,56,61,0,-1,2.3),
                (156,53,58,0,-2,2),(163,43,43,0,-3)],wine,48,3,7)
    for s in (-1,1):
        l([hood(s*a,z,1.2) for a,z in [(2.6,97),(2.18,102),(1.6,124),(1.22,141),(.77,152),(.31,164),(-.38,168)]],
          [2,5,7.2,9,10,8,1.5],claret,8,False,4)
        l([hood(s*a,z,1.8) for a,z in [(1.8,18),(1.24,29),(1.03,54),(.99,87),(.98,117),(.69,145),(.31,169)]],
           [1.5,4,5.3,5.5,5,4.7,1],claret,8,False,4)
        def wreath(x,z,d):
            return hood(s*(1.47+.006*(89-z)+x/57),z,d+1)
        sprig(wreath,0,116,19,gold,orange,copper)
        bloom(wreath,4,47,12,gold,orange,copper)
        l([wreath(x,z,1.6) for x,z in [(1,78),(5,65),(4,45)]],1,gold,5,False,4)
    # Oval hood opening; tapered under the chin.
    def oval(a,d=0,k=0):
        return (47+d)*(1+.115*cos(a))*sin(a),-72-6*cos(a)+8*sin(a)**2-k,92-(68+d)*cos(a)
    b((0,-61,89),(51,25,72),ink,32,20)
    l([oval(tau*i/64,4) for i in range(64)],7.3,bark,8,True)
    l([oval(tau*i/64,12,-2) for i in range(64)],4.64,claret,8,True)
    l([oval(tau*i/64,0,7) for i in range(64)],2.25,gold,7,True)
    for i in range(34):
        a=(i-.5)*tau/34
        l([oval(a+j*tau/136,1.1+4*sin(j*pi/4),7) for j in range(5)],1.16,gold,5)
        b(oval(a+tau/68,1.4,7),1.32,flax,6,4)
    section('Ivory mask')
    ivory=mat('Unbleached ivory','ffe1b2',0,.42)
    ridge=mat('Burnished ivory','ffefd5',0,.39)
    glaze=mat('Obsidian eyes','0c0a10',0,.29)
    pupil=mat('Azure inlay','33e9ff',.1,.22)
    maskrows=[(36,5,7,0,-76),(39,15,13,0,-76),(48,26,19,0,-77),(64,35,24,0,-77),
             (80,38,25,0,-76),(95,37,23,0,-74),(113,31,20,0,-72),(131,23,17,0,-70),
             (147,12,11,0,-68),(154,4,6,0,-68),(155,1,2,0,-68)]
    shape(maskrows,ivory,40,3)
    spec=profile(maskrows)
    def face(x,z,d):
        w,h,_,y,_=spec(z)
        return x,y-h*sqrt(max(0,1-(x/w)**2))-d,z
    def eye(u,v,d=0):
        # Almond lens below the mask lip, rising outward
        w=sin(u*pi)**.69
        x=8+25*u
        z=98-10*u+(v-.55)*17.6*w
        return face(x*s,z,1+w*(1.15-(v-.5)**2)+d)
    for s in (-1,1):
        grid(eye,16,6,glaze)
        for v in (0,1):
            l([eye(i/16,v) for i in range(17)],1.17 if v else 1.77,ridge,7)
        b(face(18.9*s,92.9,2.92),(2.86,2.36,3.54),pupil,11,7)
        b(face(18.4*s,92.15,4.2),.74,milk,7,5)
    for j,z in enumerate([77,66,56]):
        w=36-j*5
        l([face(w*i/20,z-9*sin(pi*abs(i/23))**.81,1.35) for i in range(-20,21)],
          [1+(1-abs(i/20)**3)*(3.02-j*.32) for i in range(-20,21)],ridge,8)
    l([face(0,z,d) for z,d in [(72,1),(77,2.5),(85,3),(99,4.5),(111,3.8),(121,2.5),(135,.3)]],
       [4,6.6,6.3,4.65,3.15,1.52,.5],ridge,10,False,4)
