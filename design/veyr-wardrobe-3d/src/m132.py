"""132 · The Malt Carrier. A grain stitch and a knotted brewer’s sash."""
from form import *

U = 1.921 / 923
def xyz(p):
    return (p[0]*U,p[1]*U,(930-p[2])*U)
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
    for j in range(1,4):
        t=j/4
        w=sin(pi*t)**.86
        X,Y=x+dx*t+vx*sway*w,y+dy*t+vy*sway*w
        for sign,d in [(-1,0),(0,h),(1,0),(0,-.8)]:
            pp.append(f(X+sign*r*w*vx,Y+sign*r*w*vy,.55+d*w))
        for i in range(4):
            i0=2+4*(j-1)+i
            i1=i0+1 if i<3 else i0-3
            ff.append((0,i1,i0) if j==1 else (i0-4,i1-4,i1,i0))
            if j==3: ff.append((i0,i1,1))
    skinmesh(pp,ff,c)
def hands(sign,x,y,t,skin):
    """The back of the hand faces diagonally out, with a relaxed thumb."""
    s=sign
    def hand(u,v,w=0):
        return (s*(x+.93*u-.8*w+4*sin(v*.05)),y+.78*u+.84*w-.11*v,t+v*1.09)
    b(hand(0,22), (21,13.4,28),skin,14,9,(-.08,0,s*.77))
    l([hand(0,-12),hand(0,1),hand(0,16),hand(0,26)],[13,13.7,14,13],skin,12)
    for i,dl in enumerate((41,47,44,36)):
        u=-13+i*8.86
        h=34+i*.6
        w=(5.44,5.2,5.03,4.88)[i]
        p=[hand(u*.9,h-7),hand(u,h+5),hand(u*1.1,h+dl*.5,1.2),hand(u*1.13-1.6,h+dl*.81,5),hand(u*1.12-2,h+dl,10.5)]
        l(p,[w*1.12,w,w*.94,w*.87,.75*w],skin,8,False,2)
        b(p[-1],w*.75,skin,8,5)
    p=[hand(-8,9,1),hand(-16,21,3),hand(-21,32,8),hand(-22,45,11)]
    l(p,[8.3,7,5.5,4.55],skin,9,False,3)
    b(p[-1],4.5,skin,8,6)
def build():
    rng=random.Random(132)
    skin=mat('Weathered copper','b16440',0,.67)
    freckles=mat('Sun freckles','833b24',0,.82)
    linen=mat('Cream shirt','eed2a9',0,.82)
    ivory=mat('Lime paint','ffedcf',0,.72)
    fine=mat('Linen thread','ffdfa8',0,.73)
    ochre=mat('Oat binding','bb8e62',0,.76)
    claret=mat('Claret waistcoat','902a24',0,.73)
    red=mat('Binding','af3f2a',0,.7)
    wine=mat('Wine sash','741e24',0,.71)
    damson=mat('Fold shadow','4b191e',0,.72)
    berry=mat('Weft','a63d38',0,.76)
    chocolate=mat('Dark plum','352024',0,.9)
    plum=mat('Hopsack','533037',0,.88)
    apricot=mat('Madder apron','ab4725',0,.8)
    gold=mat('Yellow brass','ebb458',.36,.41)
    flax=mat('Ripe barley','f2bc62',.14,.55)
    dark=mat('Alder sole','5b351f',0,.79)
    honey=mat('Alder upper','9c5e2e',0,.62)
    edge=mat('Worn edges','ca8846',0,.68)
    hair=mat('Dark brown hair','231719',0,.51)
    waves=mat('Sable curls','38211b',0,.57)
    roots=mat('Walnut hair','4f3026',0,.63)
    beard=mat('Red beard','733518',0,.65)
    copper=mat('Beard highlights','a85224',0,.6)
    bronze=mat('Red brass','9a592a',.4,.51)
    stone=mat('Green river stone','607862',.23,.32)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' leg and foot')
        calf=shape([(684,32,36,s*65,3),(723,35,38,s*65,6),(755,30,36,s*65,4),(786,24,28,s*66,4),
            (821,19,23,s*66,6),(845,18,23,s*67,5),(854,21,24,s*67,4),
            (866,22,34,s*67,-3),(880,24,47,s*68,-15),(892,23,48,s*68,-15)],skin,28)
        for k in range(18):
            a=rng.uniform(-1.51,1.51)
            b(calf(a,rng.uniform(744,841),.17),rng.uniform(.36,1),freckles,5,4)
        section(side+' wooden clog')
        shoe=profile([(-118,4,873,908),(-114,17,871,917),(-102,26,876,921),
              (-72,28,875,922),(-49,28,866,921),(-36,27,862,915),(-18,26,875,910),
              (9,26,884,918),(27,26,881,917),(40,22,878,916),(45,14,878,914),(47,4,883,912)])
        def turn(x,y,z):
            return s*(67+x-y*.158),y+x*.158,z
        def clog(u,v):
            y=-118+165*v
            w,t,f,*_=shoe(y)
            a=u*tau
            return turn(w*sin(a),y,f-pow(max(0,cos(a)),.63)*(f-t)+min(0,cos(a))*2)
        grid(clog,22,25,honey,True,True)
        def sole(u,v):
            y=-118+165*v
            w,t,f,*_=shoe(y)
            a=u*tau
            return turn((w+1)*sin(a),y,f-5+(.5-.5*cos(a))*11)
        grid(sole,16,19,dark,True,True)
        for j in (-1,1):
            l([turn(j*(shoe(y)[0]+1),y,shoe(y)[2]-5) for y in range(-118,48,5)],1.9,edge)
        shape([(907,26,23,s*65,18),(919,26,23,s*65,18),(930,23,22,s*65,18)],dark,24)
        def strap(u,v):
            a=u*pi
            return turn(28*cos(a),-21-19*sin(a)+v*12,895-37*sin(a)+6*v)
        grid(strap,23,4,dark)
        for v in (0,1):l([strap(i/23,v) for i in range(24)],2.14,edge,6)
        for j in range(5):l([clog(.012*k,.072+j*.011) for k in range(-17,18)],.72,edge,4)
        section(side+' plum breeches')
        leg=shape([(396,33,45,s*39,1,1.55),(433,36,47,s*37,2,1.3),(480,42,59,s*41,2,1.71),
          (547,53,81,s*52,5,3.8),(610,59,86,s*59,0,4.87),(639,65,84,s*62,-1,5.73),
          (672,62,81,s*64,5,6.11),(708,68,85,s*65,9,6.28),(730,63,73,s*65,6,6.33),
          (747,55,59,s*64,5,6.32),(756,37,43,s*65,5,3.5)],plum,48,2,11,
           lambda x,y,t,a,d:(x,y,t+min(1,(t-396)/251)*(11*sin(4*a+t*.013)+4.67*sin(7*a+.02*t))))
        l([leg(s*pi*.51,t,.57) for t in range(473,753,7)],1.53,chocolate,5)
        for j in range(11):
            a=(tau*j-.53)/11
            l([leg(a,t,.86) for t in range(514,757,11)],.9,'693d36',4)
        cuff=shape([(733,38,43,65*s,5),(750,37,42,65*s,5),(761,32,38,65*s,4)],plum,28)
        loop(cuff,758,2.24,chocolate)
    section('Seat')
    shape([(373,66,55),(432,80,61,0,1),(485,87,68,0,0),(531,88,68,0,2),
           (562,57,51,0,2),(583,32,38,0,3)],plum,32)
    section('Brewer chest and neck')
    def chest(x,y,t,a,d):
        k=max(0,cos(a))**2
        belly=exp(-((t-222)/39)**2)+.55*exp(-((t-297)/36)**2)
        return x,y+(7.5*exp(-(x/9)**2)-11*exp(-((abs(x)-41)/31)**2))*k*belly,t
    torso=shape([(91,30,32),(118,36,35),(143,39,41),(157,67,48),
         (171,93,54),(189,103,63,0,-1),(212,100,70,0,-5),(238,99,73,0,-7),
         (253,96,66,0,-8),(266,92,64,0,-5),(281,88,65,0,-4),
         (303,82,66,0,-4),(327,79,64,0,-4),(355,73,57)],skin,60,2,mod=chest)
    for s in (-1,1):
        l([torso(s*a,t,1.34) for a,t in [(.044,182),(.25,179),(.51,176),(.72,171)]],[1,1.96,2.2,.51],skin,6,False,4)
        for i in range(48):
            t=rng.uniform(171,327)
            a=s*rng.uniform(.012,.433)
            l([torso(a,t,.54),torso(a+.021*s,t+3,.73),torso(a+.033*s,t+6,.71)],
              [.15,.51,.08],beard,4)
    section('Open linen shirt')
    shirtrows=profile([(143,47,44,0,1,1),(162,88,56,0,2,1.67),(183,112,71,0,1,1.96),
        (209,109,84,0,-4,2),(237,107,89,0,-6,2.66),(268,100,81,0,-4,2.76),
        (294,91,77,0,-2,3.1),(322,85,79,0,0,3.24),(339,88,81,0,0,4.33),(354,77,66,0,0,2.18),
        (388,79,66,0,0,2.44),(422,86,74,0,0,3.56),(457,104,89,0,0,4.1),(510,120,99,0,0,4.11)])
    def shirt(u,t,r=0):
        w,d,x,y,q=shirtrows(t)
        start=.74*max(0,(348-t)/205)**.61
        a=start+u*(tau-2*start)
        r+=q*(sin(18*a-.026*t)+.47*sin(11*a+.02*t))
        return (w+r)*sin(a),y-(d+r)*cos(a),t+max(0,(t-421)/89)*(6*cos(3*a)+5*sin(9*a))
    grid(lambda u,v:shirt(u,143+367*v),84,30,linen)
    for t,r,c in [(144,2.4,fine),(504,1.31,ochre),(510,2.14,linen)]:
        l([shirt(i/96,t,1) for i in range(97)],r,c,5)
    section('Felled shirt plackets')
    for s in (-1,1):
        def opening(u,v,h=0):return shirt(u*.022 if s==1 else 1-u*.022,145+204*v,h+1.44)
        grid(opening,8,35,linen)
        for u in (0,1):l([opening(u,i/42,1) for i in range(43)],1.53,ochre if u else fine,5)
        for i in range(4):
            p=opening(.56,.233+i*.214,2.6)
            b(p,3.74,bronze,10,6)
            b(Vector(p)+Vector((.57*s,-2,0)),2.61,fine,9,5)
    section('Cropped waistcoat')
    def vest(u,t,h=0):
        w,d,x,y,q=shirtrows(t)
        a=.54+u*(tau-1.08)
        h+=7+1.32*sin(13*a+.013*t)
        return (w+h)*sin(a),y-(d+h)*cos(a),t+(t-236)*.081*cos(2*a)
    grid(lambda u,v:vest(u,162+153*v),66,19,claret)
    for t,r,c in [(163,3.1,damson),(168,1.76,flax),(306,1.28,flax),(314,3.5,damson)]:
        l([vest(i/80,t,1.1) for i in range(81)],r,c,5)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' front barley')
        def lapel(u,t,r):
            return vest(u*.122 if s==1 else 1-u*.122,t,r+1.42)
        for u,r,c in [(0,2.8,damson),(.051,1.55,gold),(.93,1.3,flax),(1,3.2,damson)]:
            l([lapel(u,163+5*j,1.1) for j in range(31)],r,c)
        def stem(x,t,d):return lapel(.39+x/61,t,d+1)
        l([stem(4*cos(.44*k),300-4*k,.83) for k in range(32)],1.49,flax)
        for j in range(8):
            t=298-15*j
            for sign in (-1,1):
                leaf(stem,3.2*cos((300-t)*.11),t,sign*17,t-17+2*sign,2.96,flax,1.44,sign*3.1)
                b(stem(sign*16,t-14,1.1),1.91,gold,7,5)
    section('Three ears of barley')
    def grain(x,t,r=0):
        return vest(.5-x/535,t,r+.36)
    for s in (-1,0,1):
        def arc(j):return (s*(45+14*j+6*sin(pi*j)),293-(110-24*abs(s))*j)
        l([grain(*arc(i/25),1.32) for i in range(26)],1.77,flax)
        for k in range(7):
            x,t=arc(k/7)
            for d in (-1,1):
                reach=(23 if k<4 else 13)*(1-.18*abs(s))
                leaf(grain,x,t,x+d*reach,t-17,3.42,gold if k>2 else flax,1.91,d*2.7)
                leaf(grain,x+d*reach*.67,t-11,x+d*reach,t-26,1.38,flax,1.42,-d*1.16)
        x,t=arc(1)
        leaf(grain,x,t,x+2*s,t-13,2.24,flax,1.24,1)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' forearm')
        arm=shape([(308,24,29,129*s,3),(337,30,34,136*s,4),(355,31,34,138*s,1),
          (374,30,33,141*s,-4),(396,27,30,147*s,-8),(427,19,23,154*s,-14),
          (455,16,19,159*s,-19),(472,18,20,158*s,-25)],skin,30)
        section(side+' hand')
        hands(s,159,-25,462,skin)
        for k in range(4):
            b((s*(149+7*k),-44+6*k,495),(4.36,4,5.63),skin,9,6)
        section(side+' loose sleeve')
        puff=shape([(178,12,22,s*101,1,1.33),(193,23,34,s*110,1,2.1),(208,32,41,s*114,2,2.77),
          (232,34,44,s*116,4,2.54),(253,33,42,s*117,4,2.7),(276,34,43,s*120,4,2.15),
          (297,39,47,s*127,3,3.56),(311,41,48,s*130,3,4.12),(325,37,43,s*131,1,3.14),
          (340,30,36,s*135,-2,2.7)],linen,44,2,12,
          lambda x,y,t,a,d:(x,y,t+(4*cos(3*a+.029*t)+4*sin(7*a+.044*t))*min(1,(t-178)/96)))
        for k in range(10):
            a=tau*k/10
            l([puff(a,t,.73) for t in range(189,327,6)],1.25,fine,4)
        section(side+' turned cuff')
        for k in range(3):
            t=317+10*k
            cuff=shape([(t,35,41,s*133,0,1.56),(t+5,41,45,s*135,-1,1.91),
              (t+11,43,47,s*136,-1,1.88),(t+17,42,45,s*137,-2,1.67),
              (t+21,37,42,s*137,-2,1.31)],linen,36,1,8,
              lambda x,y,z,a,d:(x,y,z-15*s*sin(a)+7*sin(2*a+.94*k)+2.4*sin(5*a)))
            loop(cuff,t+17,1.78,ochre if k!=2 else fine,.87,47)
    for rear in (False,True):
        section(('Back' if rear else 'Front')+' malt apron')
        def tabard(u,v,r=0):
            x=(2*u-1)*(73+12*v)
            t=397+(240+13*rear)*v+5*sin(2*pi*u)*v
            y=84+34*sin(v*pi*.61)**.88-x*x*.0025+2.42*cos(29*u-v)+2.06*sin(17*u+2*v)+r
            return x,y if rear else -y,t
        def colours(u,v):
            k=int(112*abs(u-.5))
            return (apricot if k not in (12,13,16,17,20,21,42,46,47,50,51)
                    else flax if k in (12,16,20,42,46,50) else dark)
        grid(tabard,112,10,colours)
        for u in (0,1):l([tabard(u,j/24,1) for j in range(25)],1.8,honey,5)
        for v in (.948,.981,1):l([tabard(j/66,v,1.13) for j in range(67)],1.38,edge if v<1 else apricot,5)
        for j in range(52):
            p=Vector(tabard(j/51,1))
            l([p,p+Vector((.4,-1,5)),p+Vector((rng.uniform(-1,2),0,rng.uniform(8,16)))],[1.26,1,.71],flax if j%3 else honey,4)
    section('Brewer sash')
    sash=shape([(343,79,73),(350,84,76),(369,86,75),(387,88,77),(404,93,82),
          (414,94,83)],wine,48,2,0,lambda x,y,t,a,d:(x,y,t+5*sin(2*a+.069*t)))
    for i in range(5):
        def wrap(a,v):
            t=349+11*i+v*16+6*sin(2*a+i*.88)
            return sash(a,t,2+sin(pi*v)*4.37)
        grid(lambda u,v:wrap(u*tau,v),64,5,wine,True)
        for v,r,c in [(0,2.22,damson),(.33,1.34,berry),(.79,1.52,berry)]:
            l([wrap(j*tau/64,v) for j in range(64)],r,c,5,True)
    section('Knotted tails')
    b((-66,-66,394),(18,19,21),wine,18,11,(0,.44,0))
    for j in range(5):
        l([(-82+j*6,-68,381),(-75+j*5,-79,393),(-72+j*5,-83,406),(-71+j*5,-66,415)],
          3.78,berry if j%2 else wine,6,False,3)
    for j in range(3):
        def end(u,v):
            return (-66-v*(14+5*j)+(u-.5)*(28+16*v),-77-49*sin(v*1.79)-7*j+5*u+
                    3.7*cos(2*tau*u),404+v*(247-47*j)+(-11+9*j)*(.5-u))
        grid(end,15,20,wine)
        for u in (0,1):l([end(u,i/21) for i in range(22)],1.86,damson)
        for v in (.91,.965,1):l([end(i/15,v) for i in range(16)],1.43,berry if v!=1 else damson,5)
        for k in range(14):
            p=Vector(end(k/13,1))
            l([p,p+Vector((1,-3,19)),p+Vector((rng.uniform(-1,4),-6,rng.uniform(27,42)))],
              [1.73,1.52,1.19],(berry,wine,damson)[k%3],5,False,3)
    section('Face and cheek paint')
    face_rows=[(36,9,16,0,2),(43,25,36,0,2),(52,36,44,0,1),(67,42,49,0,0),
         (78,42,50,0,-1),(86,41.5,50,0,-1),(94,41,50,0,-1),
         (101,40.5,49,0,-2),(108,39,48,0,-3),(115,39.5,47,0,-4),
         (122,38,43,0,-7),(130,35,37,0,-12),(136,30,30,0,-18),
         (140,22,22,0,-23),(142,5,9,0,-29),(142.7,1,3,0,-28)]
    def sculpture(x,y,z,a,d):
        X=abs(x)
        def hill(u,v,w,h):
            return exp(-((X-u)/w)**2-((z-v)/h)**2)
        relief=(6.1*hill(19,80,14,5)-3.4*hill(17,89,10,6)+
                5.53*hill(24,100,11,8)+1.7*hill(19,108,9,7)+
                7*hill(0,95,5.9,14)+11.7*hill(0,103,6.1,5.8)+
                9.54*hill(7,104,4.5,3.4)+1.45*hill(0,106,2,4)+
                2*hill(6,114,10,4)+2.36*hill(0,120,14,5)+
                3.5*hill(0,133,12,6)+.45*hill(1.7,111,1.5,4)-
                1.14*hill(14,115,3.2,3.1))
        return x*1.065,y-relief*max(0,cos(a))**.35,z-26
    head=shape(face_rows,skin,64,3,mod=sculpture)
    spec=profile(face_rows)
    def face(x,z,d=0):
        w,h,_,y,_=spec(z)
        X,Y,Z=sculpture(x,y-h*sqrt(max(0,1-(x/w)**2)),z,asin(max(-1,min(1,x/w))),d)
        return X,Y-d,Z
    ear=mat('Warm blush','9f4d36')
    lid=mat('Rose shadow','883d28')
    lip=mat('Vermilion','8d422c',0,.47)
    lower=mat('Soft coral','b45b35',0,.43)
    cocoa=mat('Coffee','632819',0,.53)
    iris=mat('Olive iris','62805a',0,.42)
    pupil=mat('Darkest brown','1e1212',0,.47)
    white=mat('Pearl','fff1d9',0,.28)
    
    for s in (-1,1):
        section('Swept ears')
        def earshape(u,v,d=0):
            x=36+78*u
            y=-16+34*u
            top=68+3*u-1.6*sin(pi*u)
            height=(1-u)**1.65*28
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
          [.45,2,3.39,3.18,1.11,.14],cocoa,8,False,3)
        def lens(u,v,d=0):
            w=sin(u*pi)**.77
            x=6.8+22*u
            z=91.75-1.9*u+(v-.57)*6.91*w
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
        for j in range(2):
            l([brow(15+1.96*k+6*j,98+4.4*k/6+3*j,.77) for k in range(6)],
              [.63,1.62,1.84,1.77,1.21,.55],ivory,6)
        l([face(j*s,69-.022*j*j,1.11) for j in range(15)],[1.39-.063*k for k in range(15)],ivory)
    section('Smile')
    def lips(u,v,top):
        x=(u-.5)*31
        n=abs(x/15.5)
        z=118+1.6*n**2
        w=(sin(pi*u))**.76
        dz=-(3.2+1.17*exp(-((n-.30)/.17)**2)) if top else 4.55
        return face(x,z+dz*v*w,.61+w*(1.55*sin(v*pi)+1.98*(1-v)))
    for top in (True,False): grid(lambda u,v:lips(u,v,top),24,5,lip if top else lower)
    l([lips(i/22,0,True) for i in range(23)],[.21+.53*sin(pi*i/22) for i in range(23)],cocoa,6)
    for s in (-1,1):
        l([face(x*s,z,.6) for x,z in [(12.5,117),(15.75,114.3),(17.36,114.64)]],[.22,.75,.19],lid,6,False,3)
    section('Black curls')
    b((0,10,52),(51,54,44),hair,24,16)
    b((0,30,77),(52,32,49),hair,18,12)
    def lock(p,r,c,light):
        l(p,r,c,6,False,2)
        coords=[]
        for (x,y,z),R in zip(p,r):
            nx=x/55
            ny=(y-16)/55
            nz=min(.3,(z-75)/50)
            scale=max(.03,sqrt(nx*nx+ny*ny+nz*nz))
            coords.append((x+.93*R*nx/scale,y+.93*R*ny/scale,z+.93*R*nz/scale))
        l(coords,[max(.18,R*.134) for R in r],light,4)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section('Black curls')
        for k in range(4):
            path=[(s*(11*k+5*sin(j*.7+k)),-28+7*j,42-25*sin(j*pi/11)+5*cos(j*1.35+k)+.92*k*k) for j in range(12)]
            lock(path,[4.34+2.18*sin(j*pi/11) for j in range(12)],hair if k%2 else waves,roots)
        for j in range(5):
            lock([(s*x,y+j*13,z+2*j) for x,y,z in [(1,-37,32),(9,-41,18),(21,-36,18),
              (33,-32,27),(40,-27,42),(49,-21,50),(51,-11,60),(47,1,69)]],
                [2,8,9,9,8,8,7,2],hair if j%2 else waves,roots)
        lock([(s*x,y,z) for x,y,z in [(2,-41,32),(10,-45,25),(21,-42,29),(25,-41,43),(30,-37,50),
          (40,-29,56),(47,-23,54)]],[1,5,5.6,5.6,6,4,.28],waves,roots)
        section(side+' long curls')
        for i in range(9):
            a=i*pi/16
            phase=rng.random()*tau
            end=162+66*sin(a)**1.28+12*cos(i*3.4)
            points=[]
            for j in range(22):
                v=j/21
                t=62+v*(end-62)
                radius=50+32*sin(v*pi*.6)+9*sin(v*5*pi+phase)
                x=radius*cos(a)+6*sin(j*1.11+phase)
                y=radius*sin(a)+7*cos(j*1.11+phase)+min(32,max(0,t-110)*.64)+16*exp(-((t-77)/22)**2)
                points.append((x*s,y,t))
            lock(points,[10.7*(1-(j/21)**3.1)+.68 for j in range(22)],hair if i%2 else waves,roots)
        section(side+' reed ties')
        p=Vector((s*48,-17,105))
        for j in range(4):
            l([p+Vector((5*cos(tau*k/16),5*sin(tau*k/16),3*j)) for k in range(16)],1.74,bronze,5,True)
        for j in range(3):
            l([p,p+Vector((10*s,-2,24)),p+Vector((s*(13+5*j),-8+5*j,61-j*4))],
               [1.71,1.31,1.16],flax if j==1 else honey,5,False,3)
        section('Black curls')
    section('Back hair ribbon')
    for j in range(5):
        l([((10+j*.42)*cos(tau*k/19),71+10*sin(tau*k/19),79+j*3) for k in range(19)],
          1.94,honey if j%2 else edge,5,True)
    for j in range(4):
        l([(0,83,87),((j-1.5)*7,108,128),((j-1.5)*11,123,136+9*j)],1.62,edge,5,False,3)
    section('Moustache')
    for s in (-1,1):
        for k in range(5):
            lock([(s*x,y-k*.72,t+.92*k) for x,y,t in [(1,-62,86),(8,-62,86),(16,-58,89),
                   (21,-53,93),(24,-51,99)]],[1.71,2.1,2.3,1.91,.54],beard if k%2 else roots,copper)
    section('Red beard')
    beardbase=shape([(96,16,6,0,-55),(102,28,15,0,-47),(111,37,23,0,-41),(125,34,25,0,-45),
       (141,25,20,0,-58),(155,13,12,0,-73),(166,6,8,0,-85)],beard,28)
    for i in range(23):
        a=tau*i/23
        t=99+4*cos(a)+rng.uniform(-1,4)
        p=[Vector(beardbase(a+.11*sin(j*1.5),t+(163-t)*j/11,2.13)) for j in range(12)]
        lock(p,[4.31-.23*j for j in range(12)],(beard,roots,copper,beard)[i%4],copper)
    for s in (-1,1):
        for k in range(5):
            lock([(s*x,y+k*3,z) for x,y,z in [(39,-26,79),(37,-34,91),(33,-43,109),
                   (29,-57,131),(17,-67,147),(5,-80,159)]],[2.67,4.4,5.1,5.46,3.8,.73],
                 beard if k%2 else roots,copper)
    section('River stone beard slide')
    b((0,-84,165),(10,9,10),stone,16,10)
    for t in (159,171):
        l([(8*cos(j*tau/20),-84+8*sin(j*tau/20),t) for j in range(20)],1.43,gold,6,True)
    b((0,-93,164),2.27,gold)
    section('Braided beard')
    for k in range(3):
        path=[]
        for j in range(25):
            t=j/24
            a=t*tau*1.41+k*tau/3
            path.append((6.3*sin(a)*(1-.77*t),-85-14*t+4.41*cos(a),169+46*t))
        lock(path,[5.72-.191*j for j in range(25)],(beard,copper,roots)[k],copper)
