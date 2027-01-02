"""131. The harvest dancer of Willowmere. Pattern coordinates follow the painted elevation."""
from form import *

U = .00196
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

def slippers(s,base,upper,sole,edge,skin):
    # Profiles from the curled toe to the back counter. Separate upper, welt and heel.
    shoe=profile([(-119,2,905,910),(-115,15,898,913),(-107,24,893,914),
           (-94,31,888,916),(-72,32,880,916),(-45,30,869,914),
           (-30,28,866,914),(-23,26,869,914),(-2,25,885,914),(18,25,879,914),
           (37,24,869,914),(46,20,864,914),(51,14,867,913),(54,3,879,907)])
    def turn(x,y,z):
        return s*(base+.855*x-.205*y),.85*y+.205*x,z
    def top(x,y,d):
        w,h,bt,*_=shoe(y)
        return turn(x,y,h+(bt-h)*(1-sqrt(1-min(.999,(x/w)**2)))-d)
    def vamp(u,v):
        y=-119+173*v
        w,h,bt,*_=shoe(y)
        a=tau*u
        return turn(w*sin(a),y,h+(bt-h)*(1-cos(a)) if cos(a)>0 else bt-cos(a)*2)
    grid(vamp,20,23,skin,True,True)
    def cover(u,v):
        x,y,z=vamp(u,v*.324)
        return x+s*sin(tau*u)*1.6,y-1.6,z-1.6*cos(tau*u)
    grid(cover,20,8,upper,True,True)
    def heel(u,v):
        x,y,z=vamp(u,.765+.235*v)
        return x+1.35*s*sin(tau*u),y+1,z-1.6*cos(tau*u)
    grid(heel,16,6,upper,True,True)
    l([cover(tau_i/28,1) for tau_i in range(28)],1.74,edge,6,True)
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

    for side in (-1,1):
        l([turn(x*side,y,z) for x,y,z in [(24,19,913),(22,18,899),(21,13,883),(17,-11,873),(4,-30,870),(-10,-31,873),(-21,-37,889),(-25,-39,914)]],2.65,upper,7,False,3)
        l([turn(x*side,y,z) for x,y,z in [(20,20,895),(22,1,872),(17,-17,862),(0,-24,849),(-16,-16,840),(-19,0,832),(-15,16,828),(0,21,827)]],2.4,upper,7,False,3)
        l([turn(x*side,y,z) for x,y,z in [(21,-28,913),(22,2,911),(22,24,899),(15,45,889),(0,50,887)]],4.7,upper,7,False,3)
        l([top(side*x,y,2.4) for x,y in [(15,-74),(13,-82),(5,-88),(8,-95),(18,-95)]],[.43,1,1.3,1,.28],edge,5,False,2)
    for t in (824,829):
        l([turn(18.6*sin(i*tau/28),-23*cos(i*tau/28),t) for i in range(28)],2.5,upper,7,True)
    b(turn(0,-95,885),2.66,edge,9,5)

def build():
    rng=random.Random(131)
    gold=mat('Weathered gold','c89349',.5,.4)
    straw=mat('Plaited reed','ca9053',0,.66)
    flax=mat('Sunlit reed','e1b178')
    cream=mat('Cream linen','efcca4',0,.78)
    ivory=mat('White face paint','fff4d6')
    skin=mat('Peach','d59066',0,.56)
    freckles=mat('Cinnamon','a75534')
    olive=mat('Moss velvet','414021',0,.78)
    binding=mat('Peat binding','292619')
    seam=mat('Olive seam','656033')
    red=mat('Wine red','721d24',0,.78)
    deep=mat('Oxblood','5b1c22',0,.85)
    rose=mat('Pomegranate','a13d32',0,.64)
    ochre=mat('Ochre','d48733',0,.72)
    umber=mat('Leather','69351f',0,.58)
    sole=mat('Sole','402621')
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' slipper and ankle ties')
        slippers(s,60,umber,sole,straw,skin)
        section(side+' leg')
        leg=shape([(498,47,51,s*51,3),(563,41,43,s*55,-2),(624,31,34,s*57,-3),
         (649,32,33,s*57,-1),(684,31,37,s*58,6),(718,34,41,s*59,12),
         (745,32,38,s*59,11),(780,25,30,s*60,6),(818,19,21,s*60,1),
         (845,18,21,s*60,1),(862,19,22,s*60,1),(883,19,22,s*60,1),(900,19,25,s*60,-5)],skin,26,2)
        for i in range(24):
            b(leg(rng.uniform(0,tau),rng.uniform(632,815),.22),rng.uniform(.36,1),freckles,5,3)
    section('Neck and shoulders')
    torso=shape([(94,23,24,0,5),(111,26,26,0,3),(130,25,25,0,1),(148,29,30,0,0),
         (156,53,42),(164,84,48),(177,97,51),(192,98,59,0,-4),
         (204,89,67,0,-8),(219,86,76,0,-13),(236,84,78,0,-17),
         (250,81,73,0,-14),(268,77,64,0,-6),(291,67,57),(338,62,54)],skin,58,2,
         mod=lambda x,y,z,a,d:(x,y+max(0,cos(a))*13*exp(-x*x/96)*exp(-((z-243)/26)**2),z))
    for j in range(97):
        b(torso(rng.uniform(-1.3,1.3),rng.uniform(165,237),.24),rng.uniform(.37,1.08),freckles,5,3)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' arm')
        upper=shape([(159,8,19,s*85,1),(165,19,26,s*89,0),(179,26,32,s*94,1),
          (206,27,33,s*99,1),(247,25,29,s*110,2),(285,22,25,s*118,4),(326,22,23,s*128,5)],skin,30,2)
        lowerarm=shape([(298,21,24,s*123,7),(336,23,26,s*131,4),(360,23,24,s*135,1),(389,20,20,s*144,-2),
          (417,16,16,s*154,-8),(441,13,14,s*161,-12),(460,14,15,s*163,-13)],skin,26,2)
        hands(s,164,-12,448,skin)
        for i in range(84):
            pos=upper if i<49 else lowerarm
            z=rng.uniform(171,215) if i<49 else rng.uniform(337,452)
            b(pos(rng.uniform(-pi,pi),z,.24),rng.uniform(.46,1.08),freckles,5,3)
        section(side+' gathered sleeve')
        puff=shape([(214,32,35,s*102,2,1.7),(223,30,36,s*103,1,2.2),
            (241,39,42,s*108,2,2.3),(265,47,50,s*113,4,3),
            (287,49,54,s*120,4,4),(301,46,51,s*123,4,4.7),
            (316,31,39,s*127,3,3.8),(324,29,31,s*128,2,1),
            (335,34,37,s*129,1,2.5),(350,39,41,s*131,1,3.8)],cream,52,2,12,
            mod=lambda x,y,t,a,d:(x,y,t+(1+3*sin((t-202)/55)**2)*cos(5*a+.03*t)+max(0,t-322)*.23*sin(a*s)+max(0,t-330)*.32*cos(a)))
        for z,r,c in [(219,5,cream),(225,2.2,flax),(321,4.5,flax),(324,3.7,cream),(350,1.78,cream)]:
            loop(puff,z,r,c,.2,60)
        l([puff(i*tau/96,218+4*cos(i*tau*18/96),2.6) for i in range(96)],4.52,cream,6,True)
    section('Wine skirt')
    # A local gather shortens the left hem. Deep radial folds fan away from the pin.
    dims=profile([(0,71,63,0),(.09,94,77,3),(.19,113,88,5),(.30,123,100,6),(.48,131,112,8),(.74,150,125,10),(1,160,137,13)])
    def cloth(a,t,d=0):
        w,f,h,*_=dims(t)
        q=atan2(sin(a-.69),cos(a-.69))
        lift=exp(-abs(q/.48)**1.56)
        pull=exp(-(q/1.26)**2)
        angle=a+.041*sin(t*4.8+a*3)+.032*sin(3*a-t*3)
        z=333+503*t-lift*(187*t+44*t**3)+9*t*t*sin(6*a+1.5)
        z+=7*sin(9*a+t*3)*t
        z+=lift*42*sin(pi*t)
        b0=(t-.43)
        g=hypot(q,b0*2.7)
        fan=atan2(b0*3,q)
        gathered=sin(12*fan-5*g+1.3*sin(3*fan))+.29*cos(18*fan-9*g)
        base=sin(17*angle+.005*z)+.46*cos(9*angle+.012*z)+.31*sin(32*angle-.005*z)
        k=pull*min(1,t*3.1)
        ridge=d+(1.7+10.5*t**.56)*base*(1-.83*k)+k*(7.8*gathered+3*sin(32*t+3*a))*min(1,g*7)
        return ((w+ridge)*sin(angle),h-(f+ridge)*cos(angle),z)
    grid(lambda u,v:cloth(u*tau,v),126,44,red,True)
    grid(lambda u,v:cloth(u*tau,.62+.38*v,-5),100,9,deep,True)
    l([cloth(i*tau/156,1,0) for i in range(156)],2.42,deep,6,True)
    l([cloth(i*tau/156,.988,1) for i in range(156)],.98,rose,5,True)
    # Tasselled gathering cord.
    section('Left hip knot')
    x,y,z=cloth(.69,.43,11)
    b((x,y,z),(11,12,10),umber,12,7)
    for j in range(3):
        l([(x+10*sin(a)*cos(j*pi/3)+5*cos(a)*sin(j*pi/3),y-6-5*cos(2*a),z+10*sin(a)*sin(j*pi/3)-5*cos(a)*cos(j*pi/3)) for a in [tau*i/20 for i in range(20)]],2.5,straw,6,True)
    for j in range(3):
        l([(x+j*2-2,y-2,z+4),(x+3*j,y-7,z+32),(x+5*j-4,y-15,z+68+j*5)],[2.65,2.1,2.54],straw,6,False,4)
        l([(x+5*j-4,y-15,z+63+j*5),(x+5*j-4,y-15,z+66+j*5)],3,umber,7)
    section('Ochre striped apron')
    def apron(u,v):
        a=(-1.5+2.35*u)*(1-.16*v)-.062*v
        depth=.633+.04*sin(pi*u)-.179*u*u-.086*u**3
        t=.026+v*depth
        return cloth(a,t,9.3-20*max(0,1-v*9)+2.24*sin(9*pi*u+6*v)+2.1*sin(4*pi*v-u*4))
    grid(apron,56,30,lambda u,v: ochre if int(14*u)%2==0 else rose)
    for j in range(2):
        l([apron(j,i/31) for i in range(32)],1.43,straw,5)
    for j in range(69):
        x,y,z=apron(j/68,1)
        l([(x,y,z-1),(x+1,y-1,z+4),(x+rng.uniform(-2,1),y-2,z+rng.uniform(6,11))],[1.35,1.23,.56],straw if j%10<5 else rose,5)
    section('Moss bodice')
    vest=shape([(244,86,79,0,-16),(252,84,78,0,-14),(263,82,73,0,-9),(281,76,66,0,-5),(302,69,60,0,-1),
          (317,66,58,0,-1),(332,72,65,0,1),(342,81,73,0,0),(351,85,76,0,0)],olive,52,2,
          mod=lambda x,y,t,a,d:(x,y,t+max(0,(t-321)/30)*(19-33*abs(sin(a))**.81)-max(0,(275-t)/31)*(24*sin(a)**4-5)))
    for z,r,c in [(244,3.3,binding),(247,1.3,gold),(347,1,gold),(351,3.2,binding)]:
        loop(vest,z,r,c,1.1,64)
    for s in (-1,1):
        for a in (.28,.91,1.65,2.28,2.85):
            l([vest(a*s,t,1.1) for t in range(245,352,5)],1.7,binding,6)
        for a in (.54,2.58):
            def stitch(x,z,d): return vest(s*(a+x/73),z,d+.71)
            l([stitch(x,z,1) for x,z in [(0,339),(-4,312),(-2,284),(6,254)]],1.16,gold,5,False,3)
            for i in range(7):
                x=-3+.09*i*i
                z=332-i*10
                k=(-1)**i
                leaf(stitch,x,z,x+k*10,z-16,2.55,gold,1.2,k*1.6)
                leaf(stitch,x,z-3,x-k*9,z-15,2.14,seam,1.15,-k*1.73)
        section('Shoulder straps')
        path=profile([(0,66,-68,238),(.12,69,-60,212),(.23,71,-44,184),(.35,70,-30,163),
          (.49,64,-2,152),(.63,65,34,164),(.76,68,46,185),(.89,67,47,206),(1,64,42,235)])
        def strap(u,v):
            x,y,z,*_=path(v)
            w=(u-.5)*16
            return s*(x+w),y+.65*w*cos(pi*v),z+.21*w*sin(pi*v)
        grid(strap,5,26,olive)
        for u in (0,1):
            l([strap(u,i/26) for i in range(27)],2.02,binding,6)
        section('Moss bodice')
    section('Reed lacing')
    for i in range(5):
        for s in (-1,1):
            a=s*.235
            t=251+18*i
            b(vest(a,t,1.9),3.7,gold,9,5)
            b(vest(a,t,4.3),2.1,binding,7,4)
            l([vest(a*(1-j/4),t+18*j/8,5.5+s) for j in range(9)],1.88,straw,6)
    for s in (-1,1):
        x,y,z=vest(0,339,5)
        l([(x,y,z),(s*20,y-5,z+4),(s*17,y-5,z+11),(0,y-3,z),(s*8,y-7,z+25),(s*10,y-17,z+53)],1.82,straw,6,False,4)
    section('Face and cheek paint')
    face_rows=[(36,9,16,0,2),(43,25,36,0,2),(52,36,44,0,1),(67,42,49,0,0),
         (78,42,50,0,-1),(86,41.5,50,0,-1),(94,41,50,0,-1),
         (101,40.5,49,0,-2),(108,39,48,0,-3),(115,36.5,47,0,-4),
         (122,33.5,43,0,-7),(130,28.5,37,0,-12),(136,21,30,0,-18),
         (140,13,22,0,-23),(142,5,9,0,-29),(142.7,1,3,0,-28)]
    def sculpture(x,y,z,a,d):
        X=abs(x)
        def hill(u,v,w,h):
            return exp(-((X-u)/w)**2-((z-v)/h)**2)
        relief=(3.3*hill(19,80,14,5)-3.4*hill(17,89,10,6)+
                4.7*hill(24,100,11,8)+1.7*hill(19,108,9,7)+
                7*hill(0,95,5.9,14)+9.1*hill(0,103,5.5,5.8)+
                7.7*hill(6.6,104,4,3.4)+1.45*hill(0,106,2,4)+
                2*hill(6,114,10,4)+2.36*hill(0,120,14,5)+
                3.5*hill(0,133,12,6)+.45*hill(1.7,111,1.5,4)-
                1.14*hill(14,115,3.2,3.1))
        return x*.96,y-relief*max(0,cos(a))**.35,z-23
    head=shape(face_rows,skin,76,3,mod=sculpture)
    spec=profile(face_rows)
    def face(x,z,d=0):
        w,h,_,y,_=spec(z)
        X,Y,Z=sculpture(x,y-h*sqrt(max(0,1-(x/w)**2)),z,asin(max(-1,min(1,x/w))),d)
        return X,Y-d,Z
    ear=mat('Warm blush','9f4d36')
    lid=mat('Rose shadow','883d28')
    lip=mat('Vermilion','9f3c2c',0,.47)
    lower=mat('Soft coral','c65840',0,.43)
    cocoa=mat('Coffee','632819',0,.53)
    iris=mat('Olive iris','62805a',0,.42)
    pupil=mat('Darkest brown','1e1212',0,.47)
    white=mat('Pearl','fff1d9',0,.28)
    pollen=mat('Pollen','ffe4b2',.09,.45)
    for s in (-1,1):
        section('Swept ears')
        def earshape(u,v,d=0):
            x=35+69*u
            y=-7+28*u
            top=67+4*u-2.2*sin(pi*u)
            height=(1-u)**1.79*26
            return s*x,y+(1-u)*(4.2*sin(v*pi)-4.5*sin(2*pi*v))-d,top+height*v
        grid(earshape,17,8,skin)
        grid(lambda u,v:earshape(u,v,-4.2*(1-u)),17,8,ear)
        for v in (0,1):
            l([earshape(i/16,v,-.8) for i in range(17)],[3.24-2.91*i/16 for i in range(17)],skin,8)
        l([earshape(i/16,.53,1.3) for i in range(13)],[2.5-i*.17 for i in range(13)],skin,7)
        b((s*40,-4,83),(6.8,5.3,9.3),skin,10,7)
        b((s*43,-8,89),2.82,gold,9,5)
        section('Face and cheek paint')
        l([face(x*s,z,d) for x,z,d in [(3.2,106.2,1),(5,105.5,1.65),(7,105.5,1.23),(8.15,106.5,.51)]],
          [.24,.76,.81,.21],cocoa,6,False,2)
    section('Eyes and brows')
    for s in (-1,1):
        def brow(x,z,d): return face(x*s,z,d)
        l([brow(x,z,1.05) for x,z in [(6.5,81),(10,79.7),(16,78),(21.5,77.4),(26.5,78.5),(30,81)]],
          [.45,2,2.32,1.95,1.11,.14],cocoa,8,False,3)
        def lens(u,v,d=0):
            w=sin(u*pi)**.77
            x=6.8+22*u
            z=91.75-4.1*u+(v-.57)*8.35*w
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
            b(brow(x,z,.58),rng.uniform(.35,.76),freckles,5,3)
        for i in range(2):
            l([brow(15+2.6*j+3*i,98+7*i+(i*1.65-1)*j*.7,.9) for j in range(8-i)],
              [1.01,1.56,1.71,1.83,1.75,1.66,1.26,.55][:8-i],ivory,6)
    section('Smile')
    def lips(u,v,top):
        x=(u-.5)*31
        n=abs(x/15.5)
        z=118-2.36*n**2
        w=(sin(pi*u))**.76
        dz=-(3.2+1.17*exp(-((n-.30)/.17)**2)) if top else 4.55
        return face(x,z+dz*v*w,.61+w*(1.55*sin(v*pi)+1.98*(1-v)))
    for top in (True,False): grid(lambda u,v:lips(u,v,top),24,5,lip if top else lower)
    l([lips(i/22,0,True) for i in range(23)],[.21+.53*sin(pi*i/22) for i in range(23)],cocoa,6)
    for s in (-1,1):
        l([face(x*s,z,.6) for x,z in [(12.5,117),(15.75,114.3),(17.36,114.64)]],[.22,.75,.19],lid,6,False,3)
    section('Copper hair')
    auburn=mat('Auburn','6a2415',0,.49)
    nut=mat('Burnt sienna','7c2d18',0,.51)
    copper=mat('Copper','943b1e',0,.5)
    shine=mat('Copper glints','d37537',.07,.42)
    b((0,9,48),(50,49,43),auburn,24,16)
    b((0,30,73),(53,32,49),auburn,18,12)
    def lock(p,r,c,highlight=True):
        l(p,r,c,7,False,2)
        if highlight:
            hl=[]
            for (x,y,z),R in zip(p,r):
                nx=x/55
                ny=(y-16)/55
                nz=min(.3,(z-75)/50)
                m=max(.03,sqrt(nx*nx+ny*ny+nz*nz))
                hl.append((x+.93*R*nx/m,y+.93*R*ny/m,z+.93*R*nz/m))
            l(hl,[max(.18,R*.103) for R in r],shine,5,False,2)
    for s in (-1,1):
        for j in range(4):
            lock([(s*x,y+j*13,z+2*j) for x,y,z in [(1,-37,32),(9,-39,19),(21,-36,18),(33,-32,27),(40,-27,42),(49,-21,50),(51,-11,60),(47,1,69)]],
                [2,8,9,9,8,8,7,2],(nut,auburn,copper,nut)[j])
        lock([(s*x,y,z) for x,y,z in [(2,-41,32),(10,-45,25),(21,-42,29),(25,-41,43),(30,-37,50),(40,-29,56),(47,-23,54)]],
          [1,5,5.6,5.6,6,4,.28],copper)
        lock([(s*x,y,z) for x,y,z in [(38,-26,49),(39,-27,61),(44,-21,73),(39,-23,85),(42,-27,97),(37,-29,119),(38,-30,132)]],
          [4,4,3.8,3.4,2.1,1.6,.33],nut)
        lock([(s*x,y,z) for x,y,z in [(39,1,79),(49,-6,104),(43,-14,122),(48,-30,142),(45,-47,163),(54,-61,177),(75,-59,194),(84,-56,210),(83,-57,223)]],
          [6,7,5.5,5.2,4,3.6,2.7,1.6,.24],nut)
        for i in range(3):
            lock([(s*x,y,z+6*i) for x,y,z in [(43,3,36),(43,23,29),(34,46,36),(20,57,51),(14,63,69),(5,63,78)]],
              [6,10,12,11,8,1.4],(nut,auburn,copper)[i])
        for j in range(3):
            lock([(s*x,y+10*j,z) for x,y,z in [(1,-26,20),(12,-23,14),(20,-8,14),(25,8,19),(28,19,29),(22,28,38)]],
                 [2.4,6,9,9,7,1],(nut,auburn,copper)[j])
    section('Loose waves')
    for i in range(14):
        s=(-1)**i
        n=(i//2)/6
        length=247+65*(1-n)+rng.uniform(-24,17)
        phase=rng.uniform(0,tau)
        points=[]; widths=[]
        for j in range(16):
            u=j/15
            z=56+(length-30)*u
            x=s*((35+26*sin(pi*u))*n+sin(7*pi*u+phase)*(3+6*u))
            y=(51+35*sin(pi*u*.72))*(1-.38*n*n)+6*cos(9*pi*u+phase)+max(0,(z-92)*.073)
            points.append((x,y,z))
            widths.append(12.8*(1-.98*u**6)+2.25*sin(8*pi*u+phase))
        lock(points,[max(.28,w) for w in widths],(auburn,nut,nut,copper)[i%4],i%3!=0)
    for s in (-1,1):
        lock([(s*x,y,z) for x,y,z in [(42,14,74),(57,13,87),(61,15,113),(77,24,138),(62,36,167),(77,56,203),(72,57,236),(58,67,252),(61,66,273)]],
             [7,7,6,5,4,3.25,2.84,1.8,.26],nut)
    section('Plaited hair ties')
    stone=mat('Green amber','8a9b5b',.22,.31)
    for s in (-1,1):
        for j in (-1,1):
            l([(s*(43-42*u+1.4*j*cos(13*pi*u)),30+54*u+1.4*j*sin(13*pi*u),77+38*u) for u in [i/31 for i in range(32)]],1.6,straw,5)
        for i in range(2):
            l([(s*3,84,119),(s*5,94,137),(s*(9+i*3),100,163),(s*(11+i*3),97,196+15*s)],[2.36,2.36,1.82,1.63],straw,6,False,3)
        for j in range(5):
            b((s*44,-29-2*j,123+6*j),(3.4,3.31,3.4),straw if j%2==0 else umber,8,5)
    b((0,85,116),(10,8,10),gold,12,7)
    b((0,90,116),(8,6,7.8),stone,12,7)
