"""332 · At the Fruit Press. A winged orchard worker in the Kharoven highlands."""
from form import *

U = 1.795 / 915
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
    rng=random.Random(332)
    skin=mat('Weathered copper','c3754c',0,.67)
    freckles=mat('Sun freckles','833b24',0,.82)
    linen=mat('Cream shirt','eed2a9',0,.82)
    ivory=mat('Lime paint','ffedcf',0,.72)
    fine=mat('Linen thread','ffdfa8',0,.73)
    ochre=mat('Oat binding','bb8e62',0,.76)
    forest=mat('Bottle green felt','2d3826',0,.73)
    moss=mat('Leaf edge','65703e',0,.7)
    wine=mat('Vermilion wrap','b03521',0,.71)
    damson=mat('Fold shadow','802313',0,.72)
    berry=mat('Weft','d44b30',0,.76)
    chocolate=mat('Worn saddle','43291e',0,.9)
    buff=mat('Chestnut trousers','74452a',0,.88)
    hide=mat('Oiled apron leather','704329',0,.8)
    gold=mat('Yellow brass','ebb458',.36,.41)
    flax=mat('Ripe barley','f2bc62',.14,.55)
    dark=mat('Alder sole','5b351f',0,.79)
    honey=mat('Alder upper','78442b',0,.62)
    edge=mat('Worn edges','ca8846',0,.68)
    hair=mat('Dark brown hair','231719',0,.51)
    waves=mat('Sable curls','38211b',0,.57)
    roots=mat('Walnut hair','4f3026',0,.63)
    beard=mat('Dark beard','37201a',0,.65)
    copper=mat('Beard highlights','734a35',0,.6)
    bronze=mat('Red brass','9a592a',.4,.51)
    silver=mat('Silver streaks','c2ad92',0,.59)
    leather=mat('Binding','492c1f',0,.61)
    tobacco=mat('Worn seams','a26b39',0,.68)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' leg and foot')
        calf=shape([(684,32,36,s*65,3),(723,35,38,s*65,6),(755,30,36,s*65,4),(786,24,28,s*60,4),
            (821,19,23,s*60,6),(845,18,23,s*61,5),(854,21,24,s*61,4),
            (866,22,34,s*61,-3),(880,24,47,s*62,-15),(892,23,48,s*62,-15)],skin,28)
        for k in range(18):
            a=rng.uniform(-1.51,1.51)
            b(calf(a,rng.uniform(744,841),.17),rng.uniform(.36,1),freckles,5,4)
        section(side+' orchard shoe')
        shoe=profile([(-118,4,884,903),(-114,17,880,915),(-102,27,878,921),
              (-72,30,871,922),(-49,30,857,921),(-36,29,854,915),(-18,26,875,910),
              (9,26,878,918),(27,26,881,917),(40,22,878,916),(45,14,878,914),(47,4,883,912)])
        def turn(x,y,z):
            return s*(62+x-y*.161),y+x*.158,z
        def clog(u,v):
            y=-118+165*v
            w,t,f,*_=shoe(y)
            a=u*tau
            return turn(w*sin(a),y,f-pow(max(0,cos(a)),.63)*(f-t)+min(0,cos(a))*2)
        grid(clog,20,20,honey,True,True)
        def sole(u,v):
            y=-118+165*v
            w,t,f,*_=shoe(y)
            a=u*tau
            return turn((w+1)*sin(a),y,f-5+(.5-.5*cos(a))*11)
        grid(sole,16,19,dark,True,True)
        for j in (-1,1):
            l([turn(j*(shoe(y)[0]+1),y,shoe(y)[2]-5) for y in range(-118,48,5)],1.9,edge)
        shape([(907,26,23,s*60,18),(919,26,23,s*60,18),(930,23,22,s*60,18)],dark,24)

        def motif(u,t,r):
            return Vector(clog(u/162,(t+118)/165))+Vector((s*sin(u/162*tau),0,-cos(u/162*tau)))*r
        for sign in (-1,1):
            sidepath=[motif(sign*x,t,1.43) for x,t in [(3,-108),(12,-101),(20,-84),(15,-66),(9,-50),(15,-41)]]
            l(sidepath,1.33,flax,5,k=3)
            for i in range(4):
                t=-96+14*i
                leaf(motif,sign*14,t,sign*28,t+12,3,flax,1.1,sign*2.7)
                leaf(motif,sign*16,t,sign*5,t+10,2.1,edge,1.16,-sign*3)
        for t in (-97,-93):
            l([motif(i,t,1) for i in range(-34,35,3)],1.26,edge,5)
        l([turn(26*sin(tau*i/32),1-34*cos(tau*i/32),864-6*cos(tau*i/32)+10*sin(tau*i/32)**2)
           for i in range(32)],2.73,edge,6,True)
        section(side+' gathered breeches')
        leg=shape([(396,33,45,s*39,1,1.55),(433,36,47,s*37,2,1.3),(480,42,59,s*41,2,1.71),
          (547,51,70,s*52,5,3.8),(610,54,76,s*59,0,4.87),(639,56,71,s*60,-1,5.73),
          (672,59,76,s*62,5,6.11),(708,65,84,s*63,9,6.28),(730,63,73,s*65,6,6.33),
          (747,55,59,s*64,5,6.32),(756,37,43,s*65,5,3.5)],buff,40,2,10,
           lambda x,y,t,a,d:(x,y,t+min(1,(t-396)/251)*(11*sin(4*a+t*.013)+4.67*sin(7*a+.02*t))))
        l([leg(s*pi*.51,t,.57) for t in range(473,753,7)],1.53,chocolate,5)
        for j in range(11):
            a=(tau*j-.53)/11
            l([leg(a,t,.86) for t in range(514,757,16)],.9,'693d36',4)

        section(side+' calf bindings')
        cuff=shape([(744,36,43,65*s,5),(764,33,37,64*s,4),(786,29,33,62*s,4),
            (806,25,30,61*s,4),(812,24,27,61*s,4)],buff,28)
        for j in range(4):
            path=[cuff(tau*i/36,751+j*15+7*sin(tau*i/36+j*2.77),1.2) for i in range(36)]
            l(path,3.54,hide,6,True)
        knot=Vector(cuff(s*1.35,765,2))
        for sign in (-1,1):
            l([knot,knot+Vector((s*9,13*sign,2)),knot+Vector((s*13,14*sign,13)),
               knot+Vector((s*9,8*sign,11)),knot,knot+Vector((s*8,6*sign,21)),
               knot+Vector((s*8,9*sign,44+8*sign))],2.65,edge,5,k=3)
    section('Seat')
    shape([(373,66,55),(432,80,61,0,1),(485,87,68,0,0),(531,88,68,0,2),
           (562,57,51,0,2),(583,32,38,0,3)],buff,32)
    section('Orchard worker torso')
    def chest(x,y,t,a,d):
        k=max(0,cos(a))**2
        belly=exp(-((t-222)/39)**2)+.55*exp(-((t-297)/36)**2)
        return x,y+(7.5*exp(-(x/9)**2)-11*exp(-((abs(x)-41)/31)**2))*k*belly,t
    torso=shape([(91,30,32),(118,36,35),(143,39,41),(157,67,48),
         (171,93,54),(189,103,63,0,-1),(212,100,70,0,-5),(238,99,73,0,-7),
         (253,96,66,0,-8),(266,92,64,0,-5),(281,88,65,0,-4),
         (303,82,66,0,-4),(327,79,64,0,-4),(355,73,57)],skin,41,2,mod=chest)
    for s in (-1,1):
        l([torso(s*a,t,1.34) for a,t in [(.044,182),(.25,179),(.51,176),(.72,171)]],[1,1.96,2.2,.51],skin,6,False,4)
        for i in range(26):
            t=rng.uniform(171,220)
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
        start=.59*max(0,(247-t)/104)**.97
        a=start+u*(tau-2*start)
        r+=q*(sin(18*a-.026*t)+.47*sin(11*a+.02*t))
        return (w+r)*sin(a),y-(d+r)*cos(a),t+max(0,(t-421)/89)*(6*cos(3*a)+5*sin(9*a))
    # The same two openings are cut through both garments. A seam follows
    # every clipped edge of the outer layer. The wing stems are separate.
    def cut(fn,c,outer=False):
        vs=[];fs=[];seen={}
        def sample(p):
            x,y,t=p
            return ((abs(x)-33)/17.7)**2+((t-215)/34.5)**2-1 if y>0 else 4
        def idx(p):
            key=tuple(round(q,5) for q in p)
            if key not in seen:
                seen[key]=len(vs)
                vs.append(p)
            return seen[key]
        n=78
        rows=28
        prev=[Vector(fn(k/n,0)) for k in range(n+1)]
        for j in range(1,rows+1):
            row=[Vector(fn(k/n,j/rows)) for k in range(n+1)]
            for k in range(n):
                poly=[prev[k],prev[k+1],row[k+1],row[k]]
                face=[];edgepoints=[]
                for p,q in zip(poly,poly[1:]+poly[:1]):
                    d,e=sample(p),sample(q)
                    if d>=0:face.append(idx(p))
                    if (d>=0)!=(e>=0):
                        a=p.lerp(q,d/(d-e))
                        face.append(idx(a))
                        edgepoints.append(a)
                if len(face)>2:fs.append(face)
                if outer and len(edgepoints)==2:
                    l(edgepoints,3.8,leather,6)
                    l([p+Vector((0,3.32,0)) for p in edgepoints],1.28,gold,5)
            prev=row
        skinmesh(vs,fs,c)
    cut(lambda u,v:shirt(u,143+237*v),linen)
    for s in (-1,1):
        def opening(u,v,h=0):return shirt(u*.022 if s==1 else 1-u*.022,145+190*v,h+1.44)
        grid(opening,8,32,linen)
        for u in (0,1):l([opening(u,i/35,1) for i in range(36)],1.53,ochre if u else fine,5)
        def collar(u,v):
            a=s*(.87+(pi-.87)*u)
            return ((45+18*v)*sin(a),-(46+23*v)*cos(a),143+v*(22+26*max(0,cos(a))))
        grid(collar,27,6,linen)
        for v in (0,1):l([collar(i/27,v) for i in range(28)],2.14,fine)
    for t in (259,282,312,331):
        b(shirt(0,t,3.42),3.93,bronze,11,6)
    section('Forest waistcoat')
    def vest(u,t,r=0):
        w,d,x,y,q=shirtrows(t)
        start=.194+.51*max(0,(266-t)/109)**.94
        a=start+u*(tau-2*start)
        h=7.8+r+1.25*sin(11*a+.013*t)
        return (w+h)*sin(a),y-(d+h)*cos(a),t+6.6*max(0,cos(a))**4*max(0,(t-300)/43)
    cut(lambda u,v:vest(u,155+187*v),forest,True)
    for t,r,c in [(155,2.7,leather),(160,1.35,gold),(336,1.54,gold),(342,3.5,leather)]:
        l([vest(i/84,t,1.17) for i in range(85)],r,c,5)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' orchard embroidery')
        def lapel(u,t,r):return vest(u*.125 if s==1 else 1-u*.125,t,r+1.54)
        for u,r,c in [(0,2.57,leather),(.054,1.21,gold),(.93,1.33,bronze)]:
            l([lapel(u,157+5*i,1.11) for i in range(38)],r,c)
        def growth(x,t,r=0):return lapel(.427+x/67,t,r+1.44)
        l([growth(5.43*sin(j*.46),333-4*j,1.14) for j in range(39)],1.31,gold)
        for j in range(9):
            t=331-17*j
            x=5.43*sin((333-t)*.115)
            for sign in (-1,1):
                reach=17+4*sin(j*1.12*sign)
                leaf(growth,x,t,sign*reach,t-17+3*sign,2.71,flax if j%3 else gold,1.44,sign*3.1)
                b(growth(sign*reach,t-17+3*sign,1.17),1.81,gold,7,5)
        def back(x,t,r=0):
            return vest(.5-s*(.11+x/625),t,r+1.72)
        l([back(3*sin(j*.54),177+5*j,1.64) for j in range(31)],1.42,gold)
        for j in range(6):
            t=184+j*22
            for sign in (-1,1):
                leaf(back,0,t,sign*10,t+16,2.42,gold,1.43,sign*2.7)
        section(side+' leather side toggles')
        for k in range(3):
            z=292+21*k
            def sidepiece(a,d):return vest(.144*a if s==1 else 1-.144*a,z,d)
            l([sidepiece(.68+.049*j,6.27) for j in range(11)],5.26,leather)
            l([sidepiece(.68+.049*j,10.45) for j in range(11)],1.31,edge)
            for q in (.68,1.17):b(sidepiece(q,6.54),5.87,bronze,10,6)
    section('Press toggles')
    for t in (283,308,333):
        def fronttoggle(u):
            x,y,z=vest(0,t,3.73)
            return (u*(x+6),y-6*(1-u*u),z)
        l([fronttoggle(i/10) for i in range(-10,11)],2.68,edge,6)
        for s in (-1,1):
            b(fronttoggle(s),4.57,bronze,10,6)
            l([Vector(fronttoggle(s))+Vector((4*sin(tau*k/15),-2.7,5*cos(tau*k/15))) for k in range(15)],1.13,gold,5,True)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' forearm')
        arm=shape([(308,24,29,136*s,3),(337,30,34,141*s,4),(355,31,34,141*s,1),
          (374,30,33,141*s,-4),(396,27,30,145*s,-8),(427,19,23,155*s,-14),
          (455,16,19,159*s,-19),(472,18,20,158*s,-25)],skin,30)
        section(side+' hand')
        hands(s,159,-25,462,skin)
        for k in range(4):
            b((s*(149+7*k),-44+6*k,495),(4.36,4,5.63),skin,9,6)
        section(side+' loose sleeve')
        puff=shape([(178,12,22,s*101,1,1.33),(193,23,34,s*110,1,2.1),(208,32,41,s*114,2,2.77),
          (232,36,47,s*116,4,2.54),(253,33,42,s*117,4,2.7),(276,35,44,s*120,4,2.15),
          (297,37,45,s*130,3,3.56),(311,39,47,s*135,3,4.12),(325,35,41,s*140,1,3.14),
          (340,30,36,s*143,-2,2.7)],linen,44,2,12,
          lambda x,y,t,a,d:(x,y,t+(4*cos(3*a+.029*t)+4*sin(7*a+.044*t))*min(1,(t-178)/96)))
        for k in range(10):
            a=tau*k/10
            l([puff(a,t,.73) for t in range(189,327,6)],1.25,fine,4)
        section(side+' turned cuff')
        for k in range(3):
            t=307+11*k
            cuff=shape([(t,33,39,s*144,0,1.56),(t+5,38,43,s*145,-1,1.91),
              (t+11,39,43,s*146,-1,1.88),(t+17,38,41,s*146,-2,1.67),
              (t+21,35,41,s*146,-2,1.31)],linen,36,1,8,
              lambda x,y,z,a,d:(x,y,z-17*s*sin(a)+7*sin(2*a+.94*k)+2.4*sin(5*a)))
            loop(cuff,t+17,1.78,ochre if k!=2 else fine,.87,47)
    section('Red waist wrap')
    sash=shape([(343,86,80),(354,89,82),(369,86,78),(385,91,82),(400,93,85),
          (413,94,83)],wine,48,2,0,lambda x,y,t,a,d:(x,y,t+5*sin(2*a+.069*t)))
    for i in range(5):
        def wrap(a,v):
            t=349+11*i+v*16+6*sin(2*a+i*.88)
            return sash(a,t,2+sin(pi*v)*4.37)
        grid(lambda u,v:wrap(u*tau,v),48,4,wine,True)
        for v,r,c in [(0,2.22,damson),(.33,1.34,berry),(.79,1.52,berry)]:
            l([wrap(j*tau/56,v) for j in range(56)],r,c,5,True)
    section('Left hip knot')
    b((66,-67,394),(18,19,21),wine,18,11,(0,-.44,0))
    for j in range(5):
        l([(82-j*6,-68,381),(75-j*5,-79,393),(72-j*5,-83,406),(71-j*5,-66,415)],
          3.78,berry if j%2 else wine,6,False,3)
    for j in range(3):
        def end(u,v):
            return (65+v*(6+9*j)+(u-.5)*(28+16*v),-76-39*sin(v*1.79)-8*j+5*u+
                    3.7*cos(2*tau*u),404+v*(189-57*j)+(-11+9*j)*(.5-u))
        grid(end,12,16,wine)
        for u in (0,1):l([end(u,i/17) for i in range(18)],1.86,damson)
        for v in (.91,.965,1):l([end(i/15,v) for i in range(16)],1.43,berry if v!=1 else damson,5)
    section('Pointed hide apron')
    def apron(a,v,r=0):
        t=401+(107+89*(1-abs(sin(a)))+5.33*sin(4*a))*v
        h=1.94*cos(11*a-v)+1.55*sin(6.11*v+3*a)+r
        w=90+35*sin(v*pi*.53)
        d=81+20*sin(v*pi*.53)
        return (w+h)*sin(a),-(d+h)*cos(a),t
    grid(lambda u,v:apron(tau*u,v),80,18,hide,True)
    for v,r,c in [(.931,1.13,edge),(.971,1.27,tobacco),(1,3.53,leather)]:
        l([apron(tau*i/96,v,1.13) for i in range(96)],r,c,5,True)
    for i in range(61):
        l([apron(tau*(i+t)/61,.952,1.46) for t in (.23,.69)],.92,ochre,4)
    for sign in (-1,1):
        l([apron(sign*.76,t/17,1.41) for t in range(18)],1.24,leather,5)
    section('Press cloth ties')
    b((-66,-67,415),6.43,bronze,13,7)
    for j in (0,1):
        def tape(u,v):
            return -65-v*(23-16*j)+10*(u-.5),-71-25*sin(v*1.83)-4*j+u*3,418+v*(175+j*39)
        grid(tape,6,15,lambda u,v:linen if u<.27 or u>.75 else berry)
        for u in (0,1):l([tape(u,i/15) for i in range(16)],1,ochre,5)
    def portrait():
        def off(p): return (p[0]*1.07,p[1]*1.04,p[2]*.992-14)
        def b0(p,r,*args): b(off(p),r,*args)
        def l0(ps,r,*args): l([off(q) for q in ps],r,*args)
        def grid0(fn,*args): grid(lambda u,v:off(fn(u,v)),*args)
        # Keep the sculpting coordinates local to the related Wingfolk facial study.
        section('Neck and face')
        shape([(98,27,25,0,4),(125,25,26,0,2),(138,24,24,0,1),(154,25,23,0,0),(176,30,31,0,0),(187,39,33,0,0)],skin,26,mod=lambda x,y,z,a,d:off((x,y,z)))
        face_rows=[(41,13,23,0,2),(45,27,34,0,2),(53,38,44,0,1),(67,42,49,0,0),
             (78,42,50,0,-1),(86,41.5,50,0,-1),(94,41,50,0,-1),
             (101,40.5,49,0,-2),(108,39,48,0,-3),(115,36.5,47,0,-4),
             (122,33.5,43,0,-7),(130,33,38,0,-12),(136,25.5,31,0,-18),
             (140,19,23,0,-23),(142,5,9,0,-29),(142.7,1,3,0,-28)]
        def sculpture(x,y,z,a,d):
            X=abs(x)
            def hill(u,v,w,h):
                return exp(-((X-u)/w)**2-((z-v)/h)**2)
            relief=(6.7*hill(19,80,14,5)-2.9*hill(17,89,10,6)+
                    8.64*hill(24,100,11,8)+-1.1*hill(19,108,9,7)+
                    7*hill(0,95,5.9,14)+11.94*hill(0,103,7.72,5.3)+
                    11.28*hill(7,104,5.1,3.4)+1.45*hill(0,106,2,4)+
                    2*hill(6,114,10,4)+2.36*hill(0,120,14,5)+
                    3.4*hill(0,133,12,6)+.45*hill(1.7,111,1.5,4)-
                    1.14*hill(14,115,3.2,3.1))
            return x,y-relief*max(0,cos(a))**.35,z
        head=shape(face_rows,skin,68,2,mod=lambda *args:off(sculpture(*args)))
        spec=profile(face_rows)
        def face(x,z,d=0):
            w,h,_,y,_=spec(z)
            X,Y,Z=sculpture(x,y-h*sqrt(max(0,1-(x/w)**2)),z,asin(max(-1,min(1,x/w))),d)
            return X,Y-d,Z
        ear=mat('Warm blush','83412c')
        lid=mat('Rose shadow','883d28')
        lip=mat('Vermilion','713428',0,.47)
        lower=mat('Soft coral','b6664e',0,.43)
        cocoa=mat('Coffee','4c231b',0,.53)
        iris=mat('Hazel','775439',0,.42)
        pupil=mat('Darkest brown','1e1212',0,.47)
        white=mat('Pearl','f4dfc4',0,.28)
        pollen=mat('Orchard pollen','ffe3b2',.09,.45)
        for s in (-1,1):
            b0((41*s,-1,97),(9.5,7.8,14),skin,13,9,(.14,0,.4*s))
            b0((44*s,-6,97),(5,3.5,9),ear,10,6,(.09,0,.43*s))
            l0([(s*(41+6*sin(i*.3)),-9,97+9*cos(i*.3)) for i in range(14)],1.8,skin,6)
            b0((42*s,-7,109),2.65,skin,9,6)
            l0([face(x*s,z,d) for x,z,d in [(3.2,106.2,1),(5,105.5,1.65),(7,105.5,1.23),(8.15,106.5,.51)]],
              [.24,.76,.81,.21],cocoa,6,False,2)
        section('Eyes and pollen dots')
        for s in (-1,1):
            def brow(x,z,d): return face(x*s,z,d)
            l0([brow(x,z,1.05) for x,z in [(6.5,81.6),(10,79.7),(16,76.8),(21.5,76.4),(26.5,78.5),(30,81)]],
              [1.74,2.8,3.54,2.96,2.03,.14],cocoa,8,False,3)
            def lens(u,v,d=0):
                w=sin(u*pi)**.77
                x=7+20*u
                z=91.6-1.4*u+(v-.57)*5.11*w
                return brow(x,z,.85+(1.42+1.24*sin(pi*v))*w+d)
            grid0(lens,16,6,white)
            def disc(t,r,d):
                # The iris follows the curvature of the sculpted eye.
                u=.47+r*sin(t)*.198
                v=.485+r*cos(t)*.488
                return lens(u,v,d)
            grid0(lambda u,v:disc(u*tau,.01+v,.2),17,3,iris,True)
            l0([disc(i*tau/20,.98,.3) for i in range(20)],.44,cocoa,5,True)
            grid0(lambda u,v:disc(u*tau,.01+v*.63,.49),15,3,pupil,True)
            b0(lens(.47-.078*s,.28,.8),.97,white,8,5)
            b0(lens(.47+.09*s,.65,.7),.46,white,6,4)
            l0([lens(i/14,0,.45) for i in range(15)]+[brow(29.5,86.6,.68),brow(31,84.6,.41)],
                [.28+1.15*sin(i*pi/18) for i in range(15)]+[.83,.08],pupil,7)
            l0([lens(i/14,1,.28) for i in range(15)], [.25+.65*sin(i*pi/15) for i in range(15)],lid,6)
            l0([brow(x,z,.45) for x,z in ((9,85.8),(15,83),(20,82.5),(25,83.5),(29,85))],
               [.09,.77,.71,.55,.09],ear,6,False,3)
            for j in range(3):
                l0([lens(.75+.08*j,0,.7),brow(25.5+2.35*j,82.9+j*.56,.74)],[.94,.04],pupil,6)
            for i in range(26):
                x=rng.uniform(22,36)
                z=rng.uniform(94,103)-.023*(x-24)**2
                if i>=13:x,z=rng.uniform(21,35),rng.uniform(56,79)
                if i>=24:x,z=rng.uniform(10,30),rng.uniform(89,96)
                b0(brow(x,z,.71),rng.uniform(.53,1.7),pollen if i%5 else copper,5,3)
            for path in [[(11,83),(16,81),(24,82)],[(20,96),(26,96),(32,95)],[(6,75),(12,74),(21,73)]]:
                l0([brow(x,z,.61) for x,z in path],[.19,.47,.12],ear,5,False,2)
        section('Smile')
        def lips(u,v,top):
            x=(u-.5)*38
            n=abs(x/19)
            z=119-5.76*n**2
            w=(sin(pi*u))**.76
            dz=-(2.3+1.06*exp(-((n-.30)/.17)**2)) if top else 3.78
            return face(x,z+dz*v*w,.61+w*(1.55*sin(v*pi)+1.98*(1-v)))
        for top in (True,False): grid0(lambda u,v:lips(u,v,top),24,5,lip if top else lower)
        l0([lips(i/22,0,True) for i in range(23)],[.21+.53*sin(pi*i/22) for i in range(23)],cocoa,6)
        for s in (-1,1):
            l0([face(x*s,z,.6) for x,z in [(12.5,117),(15.75,114.3),(17.36,114.64)]],[.22,.75,.19],lid,6,False,3)
        l0([face(i,119.35-4.9*(i/16)**2,3.8) for i in range(-16,17)],
           [.24+1.53*sin(i*pi/32) for i in range(33)],ivory,6)
    portrait()
    section('Salt and pepper hair')
    b((0,6,56),(52,53,39),hair,20,13)
    b((0,32,77),(47,35,43),waves,19,12)
    def lock(p,r,c,highlight):
        l(p,r,c,6,k=2)
        pts=[]
        for (x,y,z),R in zip(p,r):
            d=Vector((x,y-14,z-64)).normalized()
            pts.append(Vector((x,y,z))+R*d*.94)
        l(pts,[max(.18,R*.126) for R in r],highlight,4)
    for s,side in [(-1,'Right'),(1,'Left')]:
        for j in range(10):
            q=j/9
            p=[(s*(4+22*q),-42+13*q,36+24*q),(s*(19+17*q),-43+10*q,34+26*q),
                  (s*(34+7*q),-27+6*q,36+35*q),(s*(45+3*q),-3,46+27*q),
                  (s*(48-12*q),20,41+43*q),(s*(45-16*q),42,53+39*q),
                  (s*(45-24*q),62,58+39*q),(s*(30-5*q),71,77+14*q)]
            lock(p,[3.2,6.14,6.71,7.15,7.56,6.4,5.7,3.12],
                 silver if j in (7,9) else hair if j%2 else waves,roots if j<6 else silver)
        for k in range(4):
            path=[(s*(11*k+5*sin(j*.7+k)),-43+8*j,42-23*sin(j*pi/11)+5*cos(j*1.35+k)+.92*k*k) for j in range(12)]
            lock(path,[4.34+2.18*sin(j*pi/11) for j in range(12)],hair if k%2 else waves,copper)
        for i in range(4):
            p=[(s*(32+.69*k+6*sin(1.34*k+.62*i)),5+9*i+6*cos(1.43*k+i),84+4.4*k) for k in range(13)]
            lock(p,[6.18-.43*i for i in range(13)],waves if i%2 else hair,copper)
    for j in range(8):
        q=j/7
        lock([(-18+36*q,-46,42),(-21+33*q,-49,36),(5+25*q,-41,24),
              (12+16*q,-27,19+3*sin(8*q)),(-8+35*q,-8,18+3*sin(5*q)),
              (-22+43*q,17,24+5*q),(-26+55*q,51,35),(-26+52*q,64,69)],
             [1.32,3.54,5.88,6.91,7.23,7.35,6.13,3.1],hair if j%2 else waves,copper)
    section('Tied bun')
    b((0,75,105),(34,22,25),waves,17,11)
    for i in range(-6,7):
        a=i/6
        path=[(a*11,66,79),(a*21,81,83),(a*28,95-12*a*a,99),
              (a*29,95-11*a*a,112),(a*22,84-9*a*a,123),(a*13,76,124)]
        lock(path,[3,5,6.3,6.8,5.44,2.1],hair if i%2 else waves,copper)
    for t in (78,81,84):
        l([(14*sin(i*tau/32),67+12*cos(i*tau/32),t+1.53*sin(i*tau/32)) for i in range(32)],2.21,edge,5,True)
    section('Peppered chin')
    shape([(98,31,17,0,-29),(108,39,23,0,-27),(118,37,28,0,-29),(131,34,26,0,-33),
           (138,24,21,0,-35),(143,9,12,0,-42)],beard,27)
    for k in range(-9,10):
        a=k/9
        p=[(a*(33+5*sin(j*pi/7)+2.17*cos(j*1.68+k)),-55+28*a*a-5*sin(j*pi/8)+3*sin(1.53*j+k),111+j*(4.73-1.31*a*a)) for j in range(8)]
        lock(p,[2.1,3.56,4.21,4.45,3.85,3.34,2.46,.44],hair if k%2 else beard,silver if k%4==0 else copper)
    for s in (-1,1):
        for k in range(4):
            lock([(s*x,y-k*.72,t+.92*k) for x,y,t in [(1,-68,97),(9,-61,95),(18,-58,94),(25,-49,97),(31,-43,105)]],
                 [2.41,3.67,3.45,2.88,.54],hair if k%2 else beard,roots)
    section('Four antennae')
    for s in (-1,1):
        for k in (0,1):
            p=[(s*(29+9*k),-28,46+k*4),(s*(44+7*k),13,28+k*11),(s*(65+7*k),47,19+k*21),
               (s*(78+11*k),73,21+22*k),(s*(83+10*k),96+8*k,29+27*k+s*4)]
            l(p,[1.44,1.21,.98,.91,.74],bronze,6,k=4)
            b(p[-1],(2.06,3.56,2.2),edge,9,6)
    clear=mat('Pearled amber membrane','faf0cd',.045,.33,.198)
    honey=mat('Amber margin','ebbc77',.05,.34,.316)
    lightvein=mat('Orchard cross vein','e7a75b',.13,.37)
    tawny=mat('Chitin edging','b55f2d',.22,.33)
    for s,side in [(-1,'Right'),(1,'Left')]:
        for j in (0,1):
            section(side+' wing roots')
            ox=39-13*j
            oy=95+31*j
            ot=206+20*j
            l([(s*ox,48,ot),(s*ox,68,ot-4),(s*ox,oy-5,ot),(s*ox,oy,ot+3)],
              [8.36,6.62,5.7,4.81],leather,10)
            l([((ox+6*sin(i*tau/24))*s,oy-1,ot+8*cos(i*tau/24)) for i in range(24)],1.9,bronze,6,True)
            section(side+(' lesser wing' if j else ' long wing'))
            def wing(u,v):
                h=max(0,sin(v*pi))**.685
                w=(24 if j else 39)*h*(.57+.96*v)+1.85*(1-v)+.51
                x=ox+(39 if j else 62)*v+(8 if j else 14)*h+w*u
                progress=(20+265*v)/447 if j else v
                rise=max(0,sin(pi*progress))**.685
                guide=39+62*progress+14*rise
                origin=95+65*progress+18*rise
                y=origin+(.11*(1-u*u))*w-.58*(x-guide)+(11+5*v if j else 0)
                z=ot+v*(265 if j else 447)-6*u*h
                return Vector((s*x,y,z))
            grid(lambda u,v:wing(2*u-1,v),10,38,lambda u,v:honey if u<.1 or u>.9 else clear)
            for k in (-1,1):
                l([wing(k,i/38) for i in range(39)],[2.1-i*.043 for i in range(39)],tawny,6)
            def vein(x,v):
                return wing(x+(.067*sin(v*9.7+x*.56) if abs(x)<.97 else 0),v)
            channels=[-1,-.60,-.18,.27,.68,1]
            for a in channels[1:-1]:
                l([vein(a,i/31) for i in range(32)],[1.37-.033*i for i in range(32)],lightvein,5)
            for i,(lo,hi) in enumerate(zip(channels,channels[1:])):
                count=9 if j else 14
                for m in range(1,count+1):
                    t=(m+.37*(i%2)+rng.uniform(-.12,.12))/(count+1.44)
                    dv=(.022 if i>=2 else -.029)+rng.uniform(-.015,.015)
                    p=vein(lo,t); q=vein(hi,t+dv)
                    mid=wing((lo+hi)*.5,t+dv*.3)
                    l([p,mid,q],.73,lightvein,4)
                    if m%2==0 and m>2:
                        l([mid,vein((lo+hi)*.5+.035,t+.033),vein(hi,t+.054)],.55,lightvein,4)
            if j:
                for k in (0,1):
                    l([wing(.45-.49*sin(pi*u)+k*.38*sin(pi*u),.054+.66*u) for u in [t/32 for t in range(33)]],
                        1.14,tawny,6)
