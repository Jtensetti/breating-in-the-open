"""331 · The Pollen Festival. Hearthbound in Kharoven. Pattern coordinates follow the painted elevation."""
from form import *

U = .001823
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

def slippers(s,base,upper,sole,edge,gold,flower,accent,skin):
    # Profiles from the curled toe to the back counter. Separate upper, welt and heel.
    shoe=profile([(-119,2,905,910),(-115,15,898,913),(-107,24,893,914),
           (-94,31,888,916),(-72,32,880,916),(-45,29,880,914),
           (-30,26,886,914),(-23,25,892,914),(-2,25,896,914),(18,24,888,914),
           (37,23,876,914),(46,20,874,914),(51,14,875,913),(54,3,879,907)])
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
    def arch(u,v):
        x,y,z=vamp(u,.324+.487*v)
        return x-s*3.3*sin(tau*u),y,z-17*(sin(pi*v)**1.65)*max(0,cos(tau*u))**2.5
    grid(arch,12,10,skin,True,True)
    grid(vamp,16,20,upper,True,True)
    def welt(u,v):
        y=-119+173*v
        w,h,bt,*_=shoe(y)
        w+=1.65
        k=max(0,min(1,(y+57)/42))
        depth=min(10,925-bt)*(1-k)+(9*k)
        return turn(w*sin(tau*u),y,bt-3+(.5-.5*cos(tau*u))*depth)
    grid(welt,14,19,sole,True,True)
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
    l([turn(23*sin(tau*i/28),6-40*cos(tau*i/28),878+17*sin(tau*i/28)**2) for i in range(28)],2.2,edge,7,True)
    l([top(0,y,.7) for y in range(-118,-43,5)],.8,flower,5)


def build():
    rng=random.Random(331)
    red=mat('Burgundy velvet','78232e',0,.75)
    wine=mat('Cordovan piping','511923',0,.56)
    poppy=mat('Madder stripe','b96451',0,.8)
    pale=mat('Biscuit linen','eec99e',0,.78)
    under=mat('Saffron underskirt','d78926',0,.76)
    amber=mat('Marigold linen','eea12c',0,.72)
    light=mat('Sunlit gold','ffc663',0,.64)
    cream=mat('Lace','fff1d2',0,.66)
    gold=mat('Spun gold','edae4d',.48,.37)
    bronze=mat('Old gold','c0803b',.46,.41)
    rose=mat('Wild rose','e39086',0,.67)
    blush=mat('Rose blossom','ffd7bf',0,.63)
    green=mat('Laurel','61622b')
    moss=mat('Willow','8d8a43')
    oak=mat('Leather soles','542c20')
    skin=mat('Chestnut skin','b96d45',0,.57)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' embroidered slipper')
        slippers(s,51,red,oak,wine,gold,blush,rose,skin)
        section(side+' leg')
        leg=shape([(430,52,61,s*46,4),(494,47,51,s*47,-3),(542,44,47,s*48,-6),
           (590,39,42,s*49,-7),(632,32,36,s*49,-10),(651,31,34,s*50,-7),
           (677,32,36,s*50,0),(701,36,39,s*50,7),(726,36,41,s*50,12),
           (748,32,38,s*51,11),(786,22,29,s*51,6),(818,17,21,s*51,1),
           (841,17,21,s*51,1),(852,19,23,s*51,1),(868,19,24,s*51,-2),
           (881,18,26,s*51,-6),(901,18,29,s*51,-14)],skin,24,2)
    section('Neck and shoulders')
    torso=shape([(106,24,24,0,5),(125,26,26,0,3),(140,25,25,0,1),(156,31,34,0,0),
         (163,56,41),(172,84,48),(185,88,52),(198,88,59,0,-6),
         (211,85,69,0,-10),(226,83,77,0,-13),(242,81,78,0,-16),
         (256,78,72,0,-13),(268,73,62,0,-5),(291,62,54),(338,54,49)],skin,42,2,
         mod=lambda x,y,z,a,d:(x,y+max(0,cos(a))*13*exp(-x*x/96)*exp(-((z-243)/26)**2),z))
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' arm')
        upper=shape([(175,10,11,s*83,0),(181,18,19,s*85,0),(199,21,24,s*88,0),
          (224,28,32,s*95,1),(251,26,30,s*100,2),(286,22,26,s*107,5),
          (311,22,25,s*114,5),(324,19,21,s*118,4),(338,21,24,s*124,3),
          (355,22,23,s*131,0),(379,19,20,s*142,-4),
          (411,15,16,s*156,-8),(437,12.5,14,s*165,-12),(455,13,14,s*166,-13)],skin,25,2)
        hands(s,167,-12,445,skin)
        section(side+' muslin sleeve')
        puff=shape([(169,15,27,s*83,0,1.3),(184,30,39,s*84,-1,1.76),
          (206,35,42,s*92,-1,2.1),(225,36,41,s*94,-2,2.45),(243,43,48,s*100,-2,2.8),
          (257,45,51,s*103,-1,3.8),(271,40,47,s*105,-1,3.2),
          (282,29,35,s*106,-1,2.5),(288,27,32,s*107,-1,.87),
          (298,32,38,s*110,-2,2.71),(312,39,39,s*113,-3,4)],pale,44,2,12,
          lambda x,y,t,a,d:(x,y,t+5*cos(3*a+.031*t)-min(1,max(0,(t-240)/50))*8*s*sin(a)))
        for t,r,c in [(282,2.6,cream),(288,2.7,pale),(309,1.28,cream),(312,2,cream)]:loop(puff,t,r,c,.1,60)
        for k in range(12):
            a=(k*tau-1.6)/12
            l([puff(a,t,.31) for t in (187,208,225,246,257,269,282)],[.18,.39,.55,.68,.78,.62,.22],cream,5,False,2)
    # The left tie is higher than the right one. Two layers follow the same pinch
    # at each hip but have independent folds and unequal hems.
    section('Saffron underskirt')
    dims=profile([(0,62,55,0),(.09,76,65,1),(.2,97,81,4),(.36,111,93,6),
            (.57,119,99,6),(.78,125,108,7),(1,132,108,8)])
    def folds(a,t,level=0,d=0):
        x,y,h,*_=dims(t)
        def delta(q):return atan2(sin(q),cos(q))
        p=delta(a-.97)
        q=delta(a+1.21)
        left=exp(-abs(p/.915)**1.7)
        right=exp(-abs(q/.74)**1.74)
        front=max(0,cos(a))
        back=max(0,-cos(a))
        lift=(1.03*left+.47*right)
        z=337+(383-146*left-24*right)*t-14*front*t+15*front*right*t
        if level==1:
            z-=(49+31*back+6*sin(3*a-1.5))*t
        if level==2:
            z=340+(241-126*left-79*right)*t
            z+=6*sin(3*a+5*t)*t+7*sin(4*t+12*a)*sin(pi*t)
        z+=7.8*sin(10*a+1.2*level)*t**2+3.16*sin(17*a+2*t)*t
        z+=5.1*sin(6*a+t*3)*t
        fan=sin(14*a+.012*z+1.25*level)+.47*sin(23*a+3*t)+.32*sin(8*a+4*t)
        gathers=sin(10*atan2((t-.64)*2.8,p)+1.2*t)+sin(8*atan2((t-.65)*2.5,q)-t)
        r=(2.7+4.8*t)*fan+4.5*gathers*lift*sin(pi*t)
        if level==1:
            r+=11+4.5*sin(6*pi*t+3.1*lift)
        if level==2:
            r=24+3.1*fan+4.8*sin(6.7*pi*t+3*lift-1.6*sin(a))+3*gathers*lift
            r+=5.92*cos(5.5*pi*t+2.1*sin(a)+7.1*lift)*sin(pi*t)
        r=d+r*min(1,t*3.1)
        return (x+r)*sin(a),h-(y+r)*cos(a),z
    for level in (0,1):
        section('Gathered marigold skirt' if level else 'Saffron underskirt')
        grid(lambda u,v:folds(u*tau,v,level),96,21,amber if level else under,True)
        l([folds(i*tau/124,1,level) for i in range(124)],2.3,light if level else amber,5,True)
        l([folds(i*tau/124,.969,level,.57) for i in range(124)],1,light,5,True)
    # The rear apron is cut away at the wing roots.
    for side in (0,1):
        section('Striped apron' if not side else 'Striped back drape')
        def tab(u,v):
            half=(1.19-.34*v+.04*sin(pi*v)) if not side else (1.21-.11*v)
            a=(2*u-1)*half+side*pi+.11*sin(pi*v)*sin(2.4*pi*v+.6*side)
            return folds(a,v,2,2.33*sin(8*pi*u+v))
        grid(tab,72,18,lambda u,v:poppy if int(72*u)%8 in (3,4) else pale)
        for u in (0,1):
            l([tab(u,k/30) for k in range(31)],2.6,pale,6)
        l([tab(i/72,1) for i in range(73)],2.2,pale,6)
    section('Burgundy gathering bows')
    for s in (-1,1):
        a=.97 if s==1 else -1.21
        x,y,z=folds(a,.68,1,8)
        x=s*(115 if s>0 else 123)
        y=-70 if s>0 else -61
        z=481 if s>0 else 527
        b((x,y,z),(9,9,10),red,12,7)
        for j in (-1,1):
            l([(x,y,z),(x+18*j,y-6,z+8),(x+23*j,y-8,z+23),(x+16*j,y-6,z+24),(x,y-4,z+1)],
               3.64,red,7,False,4)
            l([(x,y,z),(x+6*j,y-6,z+16),(x+9*j,y-9,z+38),(x+13*j,y-10,z+72+j*8)],[4.3,4.7,4.25,4.6],red,7,False,3)
    section('Burgundy bodice')
    def corset_edge(a):
        return 16*exp(-sin(a)**2*15)*cos(a)-19*sin(a)**4-39*max(0,-cos(a))
    corset=shape([(235,85,78,0,-18),(248,84,78,0,-16),(261,82,72,0,-10),(276,74,65,0,-6),
             (299,65,58,0,-1),(318,62,54,0,0),(332,68,60,0,-2),(351,77,71,0,-4),
             (364,83,78,0,-6)],red,40,2,mod=lambda x,y,t,a,d:(x,y,t-max(0,t-321)*.61*sin(a)**2+
                        11*max(0,cos(a))**4*max(0,(t-335)/29)+corset_edge(a)*max(0,(278-t)/43)))
    for z,r,c in [(235,3.3,wine),(239,1.16,gold),(360,1.4,gold),(364,3.4,wine)]:
        loop(corset,z,r,c,1,62)
    l([tuple(Vector(corset(i*.012,235,.16))+Vector((0,-.8,-2.62+1.61*sin(i*1.93)))) for i in range(-81,82,2)],2.91,cream,6)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' shoulder')
        path=profile([(0,61,-72,227),(.13,65,-58,205),(.25,71,-48,180),(.38,73,-25,165),
                      (.52,72,0,162),(.68,69,31,174),(.84,64,43,193),(1,60,46,217)])
        def strap(u,v,d=0):
            x,y,z,*_=path(v)
            w=23*(u-.5)
            return s*(x+w+.54*d),y+cos(pi*v)*(.74*w-d),z+sin(pi*v)*(.28*w-d)
        grid(strap,5,22,red)
        for u in (0,1):
            l([strap(u,j/26,1) for j in range(27)],2.7,wine,6)
            l([strap(abs(u-.15),j/26,1.75) for j in range(27)],1.02,gold,5)
        section('Gold and rose embroidery')
        def vine(x,z,d): return corset(s*(.55+x/76),z,d+.66)
        sprig(vine,0,343,15,gold,rose,bronze)
        bloom(vine,0,267,11,gold,rose,bronze)
        for a in (.96,2.12):
            l([corset(s*a,z,1) for z in range(240,364,6)],1.6,wine,6)
        section('Side buckles')
        for z in (295,320):
            l([corset(s*(1.15+.84*k/12),z,1.26) for k in range(13)],6,wine,7)
            l([corset(s*(1.56+.165*cos(k*tau/18)),z+7*sin(k*tau/18),7) for k in range(18)],1.75,gold,6,True)
            l([corset(s*a,z,7) for a in (1.57,1.64,1.76)],1.38,bronze,6)
    section('Gold and rose embroidery')
    def back(x,z,d): return corset(pi+x/71,z,d+.83)
    for z,k in [(284,18),(349,16)]:
        sprig(back,0,z,k,gold,rose,bronze)
    section('Brass eyelets and laces')
    for s in (-1,1):
        l([corset(s*.262,z,1) for z in range(245,365,4)],2.84,wine,6)
        for i in range(6):
            b(corset(s*.223,244+21*i,2),3.7,bronze,7,4)
            b(corset(s*.223,244+21*i,5.25),1.94,oak,6,3)
        for i in range(5):
            l([corset(s*(.223-.446*k/6),244+21*(i+k/6),6+s*.8) for k in range(7)],1.83,gold,6)
    section('Wing sockets')
    nectar=mat('Amber glass','e8b476',.08,.32,.23)
    opal=mat('Opal glass','eabca8',.05,.39,.17)
    vein=mat('Amber tracery','ad602d',.19,.41)
    edge=mat('Wing edging','985024',.22,.44)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section('Wing sockets')
        b((38*s,49,194),(14,7,17),wine,13,7)
        l([((38+13*sin(i*tau/24))*s,56,195+16*cos(i*tau/24)) for i in range(24)],2.8,bronze,7,True)
        for j in (0,1):
            section(side+(' lesser wing' if j else ' long wing'))
            def wing(u,v):
                # Offset the two roots within each socket and clear the apron.
                h=sin(v*pi)
                w=(54 if j==0 else 38)*(h**.69)*(.47+.98*v)+2.4*(1-v)+.35
                x=(35 if not j else 41)+(61 if not j else 73)*v+(3 if j else -3)*h
                y=(53 if not j else 59)+(145 if not j else 143)*v+(26 if not j else 34)*h
                z=(199 if not j else 191)+v*(470 if j==0 else 366)
                return s*(x+w*u),y+w*(.23*(1-u*u)-.28*u),z-6*u*h
            grid(lambda u,v:wing(2*u-1,v),6,26,opal if not j else nectar)
            for h in (-1,1):
                l([wing(h,i/30) for i in range(31)],[2.34-i*.054 for i in range(31)],edge,6)
            for a in (-.58,-.16,.31,.68):
                l([wing(a+.064*sin(i*.43+a),i/20) for i in range(21)],
                  [1.54-.048*i for i in range(21)],vein,5)
            for i in range(5):
                lower=(-1,-.58,-.16,.31,.68,1)[i]
                upper=(-1,-.58,-.16,.31,.68,1)[i+1]
                for k in range(3,12,2):
                    v=(k+.5*(i%2)+rng.uniform(-.14,.14))/13
                    dv=.052 if i>=2 else -.038
                    q1=lower+(.06*sin(v*8.64+lower) if lower>-1 else 0)
                    q2=upper+(.06*sin((v+dv)*8.64+upper) if upper<1 else 0)
                    l([wing(q1,v),wing((q1+q2)*.5,v+dv*.36),wing(q2,v+dv)],.79,vein,5)
    section('Face and earrings')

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
                3.96*hill(24,100,11,8)+1.7*hill(19,108,9,7)+
                7*hill(0,95,5.9,14)+8.7*hill(0,103,5.8,5.9)+
                6.9*hill(6.6,104,4,3.4)+1.45*hill(0,106,2,4)+
                2*hill(6,114,10,4)+2.36*hill(0,120,14,5)+
                3.3*hill(0,133,12,6)+.45*hill(1.7,111,1.5,4)-
                1.14*hill(14,115,3.2,3.1))
        return x*.96,y-relief*max(0,cos(a))**.35,z-8.5
    head=shape(face_rows,skin,72,3,mod=sculpture)
    spec=profile(face_rows)
    def face(x,z,d=0):
        w,h,_,y,_=spec(z)
        X,Y,Z=sculpture(x,y-h*sqrt(max(0,1-(x/w)**2)),z,asin(max(-1,min(1,x/w))),d)
        return X,Y-d,Z
    ear=mat('Warm blush','9f4d36')
    lid=mat('Rose shadow','883d28')
    lip=mat('Vermilion','8d3226',0,.47)
    lower=mat('Soft coral','b44535',0,.43)
    cocoa=mat('Coffee','4c231b',0,.53)
    iris=mat('Hazel','59311f',0,.42)
    pupil=mat('Darkest brown','1e1212',0,.47)
    white=mat('Pearl','fff1d9',0,.28)
    pollen=mat('Pollen','ffe4b2',.09,.45)
    for s in (-1,1):
        b((40*s,-1,90),(9.5,7.8,14),skin,13,9,(.14,0,.4*s))
        b((42*s,-6,90),(5,3.5,9),ear,10,6,(.09,0,.43*s))
        l([(s*(40+6*sin(i*.3)),-9,90+9*cos(i*.3)) for i in range(14)],1.8,skin,6)
        b((41*s,-7,102),2.65,gold,9,6)
        l([(s*(41+3*sin(i*tau/15)),-8,109+7*cos(i*tau/15)) for i in range(15)],1.13,gold,5,True)
        b((41*s,-8,121),(3.36,3.36,6.3),gold,10,6)
        b((41*s,-11,120),1.88,blush,8,4)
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
            z=90.6-2.78*u+(v-.57)*7.35*w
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
        z=117.7-2.46*n**2
        w=(sin(pi*u))**.76
        dz=-(3.6+1.13*exp(-((n-.30)/.17)**2)) if top else 4.21
        return face(x,z+dz*v*w,.61+w*(1.55*sin(v*pi)+1.98*(1-v)))
    for top in (True,False): grid(lambda u,v:lips(u,v,top),24,5,lip if top else lower)
    l([lips(i/22,0,True) for i in range(23)],[.21+.53*sin(pi*i/22) for i in range(23)],cocoa,6)
    for s in (-1,1):
        l([face(x*s,z,.6) for x,z in [(12.5,117),(15.75,114.3),(17.36,114.64)]],[.22,.75,.19],lid,6,False,3)
    section('Gathered curls')
    nut=mat('Dark chestnut','3d211b',0,.56)
    copper=mat('Mahogany curls','53241b',0,.54)
    caramel=mat('Cinnamon curls','5a2a19',0,.45)
    glint=mat('Sunlit locks','8b4a2d',0,.46)
    b((0,23,79),(54,50,58),nut,23,15)
    b((0,-3,43),(48,45,24),nut,23,14)
    b((0,56,76),(51,33,45),copper,18,11)
    def lock(p,r,c):
        l(p,r,c,6,False,2)
        # One loose filament catching the light on the outside of each curl.
        q=[]
        for (x,y,z),R in zip(p,r):
            nx=x/55
            ny=(y-16)/55
            nz=(z-75)/50
            m=sqrt(nx*nx+ny*ny+nz*nz)
            q.append((x+.86*R*nx/m,y+.86*R*ny/m,z+.86*R*nz/m))
        l(q,[max(.28,R*.15) for R in r],glint,5)
    for s in (-1,1):
        for j in range(3):
            y=21-18*j
            lock([(s*x,y+dy,z) for x,dy,z in [(7,-10,46),(24,1,28+j*4),(45,7,36+j*3),(54,14,52+j*5),(49,16,75),(56,12,87),(70,13,93),(69,14,105),(57,13,112)]],
                 [11,14,12,11,11,8,7,4,.46],(nut,caramel,copper)[j])
        lock([(s*x,y,z) for x,y,z in [(0,-43,47),(8,-48,39),(17,-47,39),(24,-42,56),(27,-40,63),(35,-32,68),(39,-27,62)]],
             [1,6.4,6,5.7,4.4,2.4,.32],copper)
        lock([(s*x,y,z) for x,y,z in [(0,-42,46),(10,-45,35),(22,-44,35),(32,-39,52),(35,-32,68),(45,-26,79),(53,-28,76),(55,-29,67)]],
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
        l(p,rr,caramel if i%3 else copper,7,False,2)
        l([(x,y+R*.9,z) for (x,y,z),R in zip(p,rr)],[R*.115 for R in rr],glint,5)
    lock([(10,86,56),(-6,87,52),(-20,83,60),(-21,84,78),(-7,88,90),(8,86,91),(19,83,78),(17,85,63),(8,87,62),(0,90,68),(2,91,76)], [8,11,10,9,8,7.3,6.8,6,5,4,.96],caramel)

    # Layered long ringlets end just outside the wing sockets.
    section('Cascading curls')
    for s in (-1,1):
        for j in range(4):
            q=14*j
            p=[]
            for i in range(18):
                t=i/17
                a=t*3.1*tau+j*.76
                x=s*(23+11*j+(22+3*j)*sin(2.36*t)+8.7*cos(a))
                y=49-10*j+13*sin(a)+31*t
                z=62+t*(143+9*j)
                p.append((x,y,z))
            rad=[12.3*(1-.98*(i/17)**5.6) for i in range(18)]
            lock(p,rad,(copper,nut,caramel,nut)[j])
        lock([(s*x,y,z) for x,y,z in [(36,9,92),(43,4,111),(54,-7,119),(63,-18,135),(57,-28,149),(44,-37,156),(43,-43,165),(50,-48,173),(47,-51,181),(42,-52,185)]],
             [7,7,6,6,5.75,4.7,3.6,2.4,1.44,.36],nut)
        lock([(s*x,y,z) for x,y,z in [(12,68,71),(33,75,92),(25,78,112),(13,74,130),(23,76,151),(11,79,167),(9,77,179)]],
             [18,18,16,12,11,8,.95],copper)
    section('Apple blossoms')
    for s in (-1,1):
        for j,(x,y,z,r) in enumerate([(49,-27,52,15),(60,-16,66,12),(59,12,61,13),(58,39,68,14)]):
            for k in range(5):
                a=tau*k/5+j*.35
                b((s*(x+r*.61*cos(a)),y-3,z+r*.61*sin(a)),(r*.56,r*.25,r*.35),
                  blush if k%2 else rose,7,5,(0,-s*a,.29*s))
            b((x*s,y-6,z),r*.28,gold,9,5)
            l([(s*(x+3),y+2,z+6),(s*(x+8),y+4,z+12),(s*(x+11),y+4,z+27)],
               [1.73,5.6,.24],green if j%2 else moss,7,False,3)
    section('Antennae')
    for s in (-1,1):
        for j in (0,1):
            p=[(s*x,y,z) for x,y,z in ([(36,-30,49),(45,-35,31),(57,-37,20),(72,-39,15),(84,-42,15),(90,-44,18)] if j==0 else
                                     [(36,-24,47),(49,-32,37),(63,-36,31),(80,-38,30),(91,-41,38)])]
            l(p,[1.68-.94*i/(len(p)-1) for i in range(len(p))],bronze,7,False,4)
            b(p[-1],(2.2,2,4.5) if not j else (2.7,1.33,1.55),bronze,8,5,(0,-s*.55,0))
