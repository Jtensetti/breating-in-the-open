"""733 · The Harvest Dance. Foxfolk of Salt Hoof, Hearthbound. Pattern coordinates follow the painted elevation."""
from form import *

U = .001326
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
def hands(sign,x,y,t,skin,pads):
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
        b(p[-1],w*.78,skin,8,5)
        b(hand(u*1.12-2,h+dl-2,7.9),(w*.56,w*.5,w*.8),pads,7,5)
    p=[hand(-8,9,1),hand(-16,21,3),hand(-21,32,8),hand(-22,45,11)]
    l(p,[8.3,7,5.5,4.55],skin,9,False,3)
    b(p[-1],4.5,skin,8,6)
def slippers(s,base,upper,sole,edge,gold,worn):
    # Profiles from the curled toe to the back counter. Separate upper, welt and heel.
    shoe=profile([(-119,3,888,897),(-115,20,881,902),(-107,32,875,906),
           (-94,40,871,911),(-72,42,869,914),(-45,39,868,911),
           (-30,37,871,905),(-23,35,876,902),(-2,33,876,898),(18,34,868,897),
           (37,33,864,898),(46,27,862,897),(51,19,861,895),(54,3,871,888)])
    def turn(x,y,z):
        return s*(base+x-.151*y),.94*y+.151*x,z
    def top(x,y,d):
        w,h,bt,*_=shoe(y)
        return turn(x,y,h+(bt-h)*(1-sqrt(1-min(.999,(x/w)**2)))-d)
    def vamp(u,v):
        y=-119+173*v
        w,h,bt,*_=shoe(y)
        a=tau*u
        return turn(w*sin(a),y,h+(bt-h)*(1-cos(a))**(1.0 if y < -33 else 1.65) if cos(a)>0 else bt-cos(a)*2)
    grid(vamp,20,26,upper,True,True)
    def welt(u,v):
        y=-119+173*v
        w,h,bt,*_=shoe(y)
        w+=1.65
        k=max(0,min(1,(y+57)/42))
        depth=min(15,925-bt)*(1-k)+(9*k)
        return turn(w*sin(tau*u),y,bt-3+(.5-.5*cos(tau*u))*depth)
    grid(welt,18,23,sole,True,True)
    for side in (-1,1):
        for dh,co,r in [(-2,edge,2.1),(2,sole,1.3)]:
            l([turn(side*(shoe(y)[0]+1.0),y,shoe(y)[2]+dh) for y in range(-119,55,6)],r,co)
    shape([(898,34,34,s*(base-2),17),(905,34,34,s*(base-2),17),(921,31,31,s*(base-2),17),(923,29,30,s*(base-2),17)],sole,24)
    b(turn(0,-71,911),(39,25,12),sole,18,8)
    def strap(u,v):
        a=u*pi
        return turn(35.5*cos(a),-15-22*sin(a)+v*15,877-33*sin(a)+4*v)
    grid(strap,20,3,upper)
    for v in (0,1): l([strap(i/20,v) for i in range(21)],2.14,edge,6)
    b(turn(35,-7,878),(3,5,5),gold,10,7)
    l([turn(32*sin(tau*i/32),6-44*cos(tau*i/32),863+9*cos(tau*i/32)+12*sin(tau*i/32)**2) for i in range(32)],2.9,edge,7,True)
    l([top(0,y,.7) for y in range(-119,-69,5)],1.26,edge,5)
    for sign in (-1,1):
        for i in range(3):
            leaf(top,sign*(3+7*i),-100+i*2,sign*(10+7*i),-99+i*4,1.35,worn,.8,1.43)
            leaf(top,sign*(11+7*i),-98+i*3,sign*(8+6*i),-92+i*3,1.14,worn,.84,-1.23)

def tuft(p,q,w,c,out=(0,-1,0),bow=0,depth=.58):
    p,q=Vector(p),Vector(q)
    v=(q-p).normalized()
    x=v.cross(Vector(out)).normalized()
    y=x.cross(v)
    def at(u,t):
        k=sin((.04+t*.956)*pi)**.74*(1.45-.85*t)
        return p.lerp(q,t)+sin(t*pi)*bow*y+w*k*(cos(tau*u)*x+sin(tau*u)*depth*y)
    grid(at,6,4,c,True,True)

def build():
    rng=random.Random(733)
    red=mat('Madder velvet','902632',0,.72)
    wine=mat('Dark claret edging','5d1a26')
    shoe=mat('Cherry leather','b33429',0,.45)
    ox=mat('Ox-blood piping','7d241e')
    worn=mat('Worn toe caps','c77d45')
    oak=mat('Oak soles','573221')
    cocoa=mat('Tobacco linen','66422b')
    bark=mat('Walnut facing','51301e')
    ash=mat('Cinnamon topstitch','97683f')
    cream=mat('Natural linen','f3d9b2',0,.8)
    ivory=mat('Ivory thread','fff2d6',0,.65)
    stripe=mat('Flax blue','626878',0,.72)
    blue=mat('Indigo silk','314766',0,.46)
    denim=mat('Blue silk facing','526781',0,.46)
    ink=mat('Indigo hem','233551')
    gold=mat('Goldwork','e1a237',.43,.44)
    honey=mat('Fruit silk','e8a63e',.17,.54)
    gilt=mat('Pale silk','ffdb82',.13,.53)
    bronze=mat('Bronze','b47731',.54,.4)
    paws=mat('Dark guard hairs','442b21',0,.79)
    pads=mat('Chestnut pads','734630',0,.64)
    rust=mat('Russet','ac5020',0,.68)
    sienna=mat('Burnt sienna','974424',0,.74)
    marmalade=mat('Apricot','c56327',0,.67)
    biscuit=mat('Biscuit','eeb276',0,.66)
    milk=mat('White guard hairs','ffe9c9',0,.71)
    snow=mat('Snow','fff9e9',0,.69)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' shoe')
        slippers(s,57,shoe,oak,ox,gold,worn)
        section(side+' wool sock')
        sock=shape([(769,23,24,s*54,0,1),(791,24,24,s*54,0,.8),(799,27,27,s*54,0,1.25),
              (808,27,26,s*54,0,1.3),(817,23,22,s*54,2,.75),
              (829,24,23,s*54,3,1.2),(835,25,26,s*54,2,1.21),
              (841,23,25,s*55,1,.75),(852,24,27,s*55,-1,.78),
              (868,26,33,s*56,-5,.56),(882,29,40,s*57,-13,.48),(893,27,38,s*57,-15,0)],cream,40,2,14)
        for t,r in [(794,2.1),(812,2.6),(833,1.7),(840,1.8)]:loop(sock,t,r,cream,.7,44)
        section(side+' breeches')
        leg=shape([(411,51,60,s*41,3,1),(456,63,76,s*45,4,1.5),(506,66,79,s*47,5,1.9),
            (573,61,73,s*52,3,2),(627,58,66,s*54,4,2.2),(663,57,68,s*56,3,2.4),
            (692,60,70,s*57,3,3.2),(714,58,64,s*57,4,3.8),(732,49,59,s*56,2,3.6),
            (749,34,38,s*55,1,3.28),(757,31,32,s*54,1,1.8)],cocoa,52,2,9)
        l([leg(s*pi*.51,t,.57) for t in range(490,751,7)],1.53,bark,6)
        for i in range(9):
            a=(tau*i-4.42)/9
            l([leg(a,t,.4) for t in (550,610,657,688,714,729,747)],[.1,.36,.78,1,1.6,1.2,.35],ash,5,False,2)
        knee=shape([(748,35,38,s*55,1),(753,34,36,s*55,1),(764,33,34,s*55,2),(774,34,34,s*54,1),
                    (781,32,31,s*54,0),(786,26,27,s*54,0)],cocoa,28,2)
        for t,r,c in [(751,1.7,bark),(774,.87,ash),(781,1.9,bark)]:loop(knee,t,r,c)
    section('Seat and waistband')
    shape([(346,62,54),(385,76,65),(435,94,77,0,5),(486,102,79,0,4),(531,93,69,0,3),(563,52,49,0,5)],cocoa,28,2)
    section('Ruffled linen shirt')
    shirt=shape([(189,33,35),(213,34,34),(223,49,42),(232,68,55,0,-1,1.3),
                 (257,79,61,0,-3,1.4),(302,78,62,0,-5,1.75),(328,76,62,0,-5,1.83),(351,66,57,0,-2,1.6),
                 (368,66,56),(391,67,61)],cream,56,2,15)
    for a in (-.077,.077):
        l([shirt(a,z,1.5) for z in range(224,349,5)],1.27,ivory)
    for t in (228,253,282,308,336):
        b(shirt(0,t,2.7),(3.3,1.7,3.5),gold,9,5)
    frill=shape([(195,37,37,0,1,2.1),(200,38,38,0,1,2),(207,35,35,0,1,1.84),(222,33,33,0,1,1.48),
                 (226,36,36,0,1,1.76)],cream,64,2,16,lambda x,y,t,a,d:(x,y,t+5*cos(a)+2.4*sin(11*a)))
    loop(frill,196,1.38,ivory,0,76)
    section('Blue striped apron')
    def apron(u,v,d=0):
        a=2*u-1
        z=388+v*(271-24*a*a)+2*cos(3*a+5*v)+1.4*sin(14*a-3*v)
        x=(69+68*v+6*sin(v*pi))*a
        y=-72-38*sin(.86*pi*v)+(.27+.14*v)*a*a*94-d
        y+=3*sin(7*pi*u+.3*sin(v*4.3))+1.8*cos(17*pi*u+v*1.2)
        return x,y,z
    grid(apron,68,22,cream)
    # Pairs of woven pinstripes grow wider at the hem with the cut of the apron.
    for j in range(8):
        for side in (-1,1):
            u=(j+.5)/8+side*.007
            l([apron(u,k/28,1) for k in range(29)],[.58+.58*k/28 for k in range(29)],stripe,5)
    for v,r,c in [(1,2.83,cream),(.945,1.07,stripe),(.931,.6,stripe)]:
        l([apron(i/68,v,.75) for i in range(69)],r,c,5)
    for u in (0,1):l([apron(u,j/24,0) for j in range(25)],2.02,cream,6)
    section('Indigo sash')
    sash=shape([(337,69,62,0,-1),(345,73,67,0,-2),(351,72,65,0,-2),(364,74,68,0,-3),
         (372,73,69,0,-2),(384,76,68,0,-2),(394,76,70,0,-2),(398,72,66,0,-1)],blue,36,2)
    for i in range(4):
        l([sash(tau*j/50,347+14*i+3.46*sin(tau*j/50*3+i*1.66),1.37) for j in range(50)],3.24,denim if i==2 else blue,8,True)
    b((58,-54,388),(17,16,17),blue,14,9)
    for i in range(3):
        l([(45+5*i,-57,373),(50+6*i,-68,378),(54+6*i,-69,391),(57+6*i,-60,404)],2.5,denim,6,False,3)
    for h in (0,1):
        def sashend(u,v):
            x=55+(22 if not h else -7)*v+(u-.5)*(20+v*11)
            y=-56-48*sin(pi*v*.62)+2.9*sin(u*3*pi)-v*6-7*h
            z=393+v*(182-86*h)-6*u+2.6*sin(pi*u)
            return x,y,z
        grid(sashend,10,15,blue)
        for u in (0,1):l([sashend(u,i/16) for i in range(17)],1.8,denim,5)
        l([sashend(i/12,1) for i in range(13)],3,ink,6)
        for j in range(5): b(sashend(.2+.14*j,.92),1.37,bronze,6,4)
    section('Embroidered jacket')
    def apple(f,x,z,w):
        def fruit(u,v):
            a=tau*u
            t=pi*(.008+.984*v)
            r=sin(t)**.86*(1+.165*cos(t))
            return f(x+w*r*sin(a),z+w*(-cos(t)+.18*exp(-abs(3.21*r*sin(a))**2)*cos(t)),.95+w*.285*r*cos(a))
        grid(fruit,16,9,honey,True,True)
        l([f(x,z-.79*w,1.21),f(x-.14*w,z-1.11*w,1.23),f(x-.1*w,z-1.42*w,.94)],1.24,gold,5)
        leaf(f,x-.07*w,z-1.1*w,x+.8*w,z-1.62*w,.183*w,gold,1.46,-.08*w)
        leaf(lambda x,z,d:f(x,z,d+.18*w),x-.64*w,z-.02*w,x-.39*w,z-.56*w,.075*w,gilt,1.9,-.08*w)
    coatrows=profile([(205,40,39),(219,65,55),(232,84,63),(253,89,65),(281,88,69),(317,87,68),
             (340,83,67),(355,82,69),(379,86,74),(411,94,82),(452,105,87),(510,115,91)])
    def panel(s,u,v,d=0):
        # The front stops above the sash. The back edges form the sides of the vent.
        z=(210+17*(1-u)**7)*(1-v)+v*(351+17*sin(pi*u)+141*u**3)
        w,h,*_=coatrows(z)
        front=.181+.21*v*v
        back=pi-max(0,(z-370)*.00345)
        a=front*(1-u)+back*u
        return s*(w+d)*sin(a),-(h+d)*cos(a)-3*cos(a),z
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' jacket facing and skirt')
        grid(lambda u,v:panel(s,u,v),36,30,red)
        for u in (0,1):
            l([panel(s,u,i/36,1) for i in range(37)],2.67,wine,6)
        for v in (0,1):
            l([panel(s,i/44,v,1) for i in range(45)],2.68,wine,6)
            l([panel(s,i/44,abs(v-.027),1.1) for i in range(45)],1.16,gold,5)
        l([panel(s,.018,i/36,1.44) for i in range(37)],1.06,gold,5)
        def jacket(x,z,d):
            w,h,*_=coatrows(z)
            a=asin(min(.99,x/w))
            return s*(w+d+1.6)*sin(a),-(h+d+4.4)*cos(a),z
        apple(jacket,50,305,15.2)
        apple(jacket,43,256,11.5)
        for z in (239,278,333):
            for k in (-1,1):
                leaf(jacket,46,z,46+k*13,z-11,3.6,gold,1.4,1.34*k)
                leaf(jacket,49,z+4,49+k*13,z+11,3.2,honey,1.4,-1.38*k)
        section('Split back and cream binding')
        l([panel(s,1,i/50,2) for i in range(27,51)],5.8,cream,8)
        l([panel(s,.988,i/50,3.5) for i in range(27,51)],1.34,wine,5)
        for i in range(10):
            u=.993
            v=.572+i*.044
            p=panel(s,u,v,7.4)
            q=panel(s,.981,v+.025,7.2)
            l([p,q],[2.46,.63],red,5)
        section(side+' shirt sleeve')
        under=shape([(329,28,33,s*110,3,1),(369,33,36,s*121,3,1.22),(407,33,35,s*126,0,1.38),
            (427,35,39,s*131,-2,2.8),(442,34,37,s*136,-5,3.1),(455,27,30,s*139,-8,2.6),
            (465,19,23,s*140,-9,1.56),(478,17,20,s*141,-10,.46)],cream,44,2,10)
        wrist=shape([(459,21,24,s*139,-8),(466,20,22,s*140,-9),(481,20,22,s*142,-12),(486,19,22,s*143,-13)],cream,24,2,
           mod=lambda x,y,t,a,d:(x,y,t-3*s*sin(a)))
        for t,c in [(461,cream),(482,ivory)]:loop(wrist,t,2.1,c)
        b(wrist(s*1.13,474,1.5),3.49,gold,8,5)
        section(side+' bell sleeve')
        sleeve=shape([(230,8,17,s*72,2),(244,21,27,s*81,3),(273,29,34,s*91,4,.79),
            (315,34,39,s*103,4,1.19),(342,34,40,s*111,3,1.22),(366,38,42,s*117,3,1.22),
            (395,42,45,s*122,2,.51),(401,41,43,s*123,2,.48)],red,36,2,7,
             lambda x,y,t,a,d:(x,y,t-16*s*sin(a)*min(1,(t-230)/125)))
        for z,r,c in [(400,3.6,wine),(394,1.1,gold)]:loop(sleeve,z,r,c)
        def arm(x,z,d): return sleeve(s*(.55+x/42),z,d+1)
        for x,w in [(-32,7),(0,10),(33,7)]:
            apple(arm,x,377,w)
            for k in (-1,1):
                leaf(arm,x+k*9,375,x+k*15,364,2.76,gold,1.2,-k*1.92)
                leaf(arm,x+k*9,377,x+k*16,383,2.5,honey,1.2,k*1.75)
        section(side+' paw')
        hands(s,144,-13,481,paws,pads)
    section('White-tipped brush')
    # The brush emerges behind the sash, then arcs clear of the legs.
    brush=shape([(394,8,11,0,63),(421,16,20,0,72),(453,25,28,0,89),(503,42,38,0,118),
              (547,49,44,0,135),(604,53,49,0,144),(655,56,49,0,147),
              (695,53,44,0,146),(730,43,38,0,138),(772,27,25,0,120),
              (801,10,12,0,99),(815,2,3,0,89)],
              lambda u,v: rust if v<.605 else milk,36,3)
    for i in range(10):
        for j in range(13):
            a=tau*(j+.45*(i%2)+rng.uniform(-.135,.135))/13
            z=462+i*31+rng.uniform(-12,10)
            bottom=min(z+rng.uniform(56,85),812)
            colour=rng.choice([marmalade,rust,rust,sienna]) if z<634 else rng.choice([milk,snow,milk,cream])
            w=min(15,5.3+(z-398)*.04)*min(1,(840-z)/122)
            tuft(brush(a,z,-6),brush(a+.11,bottom,1.53),w,colour,(sin(a),-cos(a),.04),3.7,.64)
    section('Neck and cheek ruff')
    shape([(161,38,37,0,4),(180,36,35,0,0),(199,31,33,0,0),(219,33,34,0,0)],milk,26)
    section('Fox cub')
    head=shape([(59,7,9,0,4),(63,27,31,0,3),(72,45,46,0,4),
            (85,57,55,0,4),(101,65,62,0,4),(117,69,66,0,4),
            (133,70,65,0,4),(148,72,61,0,5),(159,65,55,0,4),
            (174,52,48,0,3),(183,32,34,0,-1),(189,14,20,0,-9)],
             lambda u,v: milk if v>.69 and cos(tau*u)>.16 else rust,48,3)
    # A low forehead, short muzzle and cheek patches follow the cub's round skull.
    snoot=profile([(-113,4,5,157),(-108,12,9,158),(-94,20,13,157),(-82,24,17,154),
              (-66,27,22,148),(-54,32,24,142),(-38,42,26,138)])
    def snout(u,v):
        y=-113+v*75
        x,h,z,*_=snoot(y)
        return x*sin(u*tau),y,z-h*cos(tau*u)
    grid(snout,32,15,lambda u,v: rust if cos(u*tau)>.69-.24*v else milk,True,True)
    b((0,-69,174),(23,34,12.34),milk,18,10,(-.11,0,0))
    barknose=mat('Velvet nose','2b1d1b',0,.32)
    rim=mat('Umber liner','472219')
    iris=mat('Chestnut iris','995127',.02,.37)
    glint=mat('Pupil','251617',.05,.26)
    black=mat('Charcoal guard hairs','45271e',0,.67)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section('Neck and cheek ruff')
        b((s*36,-45,159),(29,19,17),milk,17,10,(.01,s*.21,s*.48))
        b((s*12,-89,163),(13,22,10.5),snow,15,8,(-.16,0,s*.27))
        for i in range(7):
            x=17+(i%2)*2
            y=-63+i*2.35
            z=149+4.31*i
            tip=81-abs(i-1)*3.9
            tuft((x*s,y,z),((tip+rng.uniform(-2,3))*s,-20+i*3.1,z-6+i*.51),8.7,
                 (biscuit,milk,snow,milk,snow,milk,cream)[i],(s*.34,-1,0),4.6,.64)
        section('Fox cub')
        l([(s*x,y,z) for x,y,z in [(0,-103,174),(9,-101,174.8),(21,-87,172),(27,-72,167),(33,-65,161),(38,-64,162)]],
            [1.32,1.18,1.22,1.54,1.34,.32],rim,7,False,3)
        for k in range(3):
            b((s*(13+k*4),-108+7*k,164.5+k%2*2),1.08,pads,7,5)
            l([(s*(14+4*k),-106+7*k,165),(s*(33+k*4),-102+k*6,164+k*3),(s*(52+3*k),-96+k*3,160+6*k)],[.38,.36,.076],cream,5,False,2)
        section('Amber eyes')
        def eye(x,d,z):
            return (s*(29+.898*x+.46*d),-57+.44*x-.899*d,127.5+z-.15*x)
        for dx,d,z,r,c in [(0,.25,0,(17,7.3,12.5),sienna),(0,3,.43,(15,6.65,11.93),rim),
                           (-.5,4.4,.4,(13.7,6.3,10.13),cream),(-.98,7,.2,(10.24,6.31,10.27),iris),
                           (-2,10,-.3,(6.96,4.83,8.12),glint)]:
            b(eye(dx,d,z),r,c,17,10,(0,-.139*s,.47*s))
        b(eye(-2.2-2.2*s,14.33,-3.94),1.8,snow,9,6)
        b(eye(-2+3.26*s,14.21,2.1),.83,gilt,7,5)
        l([eye(-12,5,4),eye(-10,6,-3),eye(-5,7.6,-9),eye(3,8.4,-10),eye(11,7.6,-6.5),eye(16,3.8,-1.7),eye(21,1,-1.38)],
           [.51,1.6,2.3,2.42,2,1.78,.17],rim,7,False,3)
        l([eye(-12,5,3),eye(-6,7,9),eye(2,7,10),eye(13,5,5)],[.3,.91,1.13,.14],rim,6,False,3)
        l([eye(-11,.5,-11),eye(-7,1,-17),eye(-1,.6,-20),eye(8,-.4,-19)],
           [.43,2.4,2.13,.32],sienna,7,False,3)
    section('Fox cub')
    shape([(153,6,5,0,-108),(155,10,6,0,-109),(160,11,7,0,-110),(165,7.4,5,0,-110),
           (169,2.1,2.4,0,-109)],barknose,22,2)
    for s in (-1,1):
        b((s*5.7,-115.3,160.8),(2.83,1.5,1.87),glint,10,6)
    b((-2.65,-114.4,156.1),(3,.89,1),ash,8,5)
    l([(0,-110,166),(0,-107,171),(0,-104,174)],1.32,rim,7)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' tufted ear')
        earrows=[(9,1,1,s*68,6),(15,8,5,s*67,6),(29,16,9,s*62,4),(48,24,13,s*56,2),
             (69,29,17,s*51,2),(87,26,17,s*49,2),(102,15,11,s*48,1)]
        def fold(x,y,t,a,d): return x,y+.34*s*(x-s*profiles(t)[2]),t
        profiles=profile(earrows)
        e=shape(earrows,lambda u,v:black if v<.63 else sienna,28,3,mod=fold)
        def inside(u,v,d=0):
            t=17+74*v
            w=(.6+.27*sin(pi*v))*(1-.39*v**4)
            return e(s*(2*u-1)*w,t,d+1.73+4*(2*u-1)**2)
        grid(inside,12,17,pads)
        for u in (0,1):
            l([inside(u,i/18) for i in range(19)],[1.3+2.6*sin(i*pi/20) for i in range(19)],black,7)
        for i in range(10):
            u=.08+i*.092
            tuft(inside(u,.92,3.1),inside(.58+(u-.5)*.81,.16+.83*abs(u-.48),4.1),4.44,
                  (biscuit,milk,cream,milk)[i%4],(0,-1,0),3.3,.61)
        for k in range(8):
            t=21+8*k
            tuft(e(1.47*s,t,-2),e(1.51*s,t+13,3.4),3.72,black if k<5 else sienna,(s,0,0),1.8)
    section('Crown and nape')
    for j in range(5):
        for i in range(18):
            a=1.04+(i+.41*(j%2))*(tau-2.08)/17.7
            t=76+19*j+rng.uniform(-5,5)
            z=min(187,t+rng.uniform(32,46))
            c=rng.choice((marmalade,rust,sienna,rust))
            tuft(head(a,t,-4),head(a+.145,z,10),10.75,c,(sin(a),-cos(a),0),3.6,.59)
    for s in (-1,1):
        for k in range(5):
            tuft(head(s*(.55+.05*k),80+11*k,1.23),
                 (s*(66+k*5),-17+k*4,107+10.55*k),9,rust if k%2 else marmalade,(.46*s,-1,0),4)
        for i in range(5):
            tuft((s*(2+i*4),-18+i,80),(s*(1+7*i),-7,53+4*i),4,rust if i%2 else marmalade,(0,-1,0),2.73)
