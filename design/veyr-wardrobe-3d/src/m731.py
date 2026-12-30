"""731 · The Cherry Picker. Adult Foxfolk, Salt Hoof. Original plate elevations in pixels are converted to metres at the surface."""
from form import *

U = .001905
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
def hands(sign,x,y,t,skin,pads):
    """The back of the hand faces diagonally out, with a relaxed thumb."""
    s=sign
    def hand(u,v,w=0):
        return (s*(x+.51*u-.78*w+5*sin(v*.05)),y+.78*u+.62*w-.17*v,t+v*1.05)
    b(hand(0,22), (17,10.5,26),skin,14,9,(-.08,0,s*.77))
    l([hand(0,-12),hand(0,1),hand(0,16),hand(0,26)],[13,13.7,14,13],skin,12)
    for i,dl in enumerate((41,47,44,36)):
        u=-12+i*8.15
        h=34+i*.6
        w=(4.8,4.7,4.4,4.0)[i]
        p=[hand(u*.9,h-7),hand(u,h+5),hand(u*1.1,h+dl*.5,1.2),hand(u*1.13-1.6,h+dl*.81,5),hand(u*1.12-2,h+dl,10.5)]
        l(p,[w*1.12,w,w*.94,w*.87,.75*w],skin,8,False,2)
        b(p[-1],w*.78,skin,8,5)
        l([p[-1],hand(u*1.12-2,h+dl+4,13),hand(u*1.12-2,h+dl+6.6,17)],[w*.67,w*.53,.46],"3b221d",6)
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
        return s*(base+.721*x-.102*y),.79*y+.13*x,923-(923-z)*.81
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
    shape([(902,24,26,s*(base-2),14),(908,25,26,s*(base-2),14),(920,23,24,s*(base-2),14),(923,21,23,s*(base-2),14)],sole,24)
    b(turn(0,-71,911),(28,20,9.7),sole,18,8)
    def strap(u,v):
        a=u*pi
        return turn(35.5*cos(a),-15-22*sin(a)+v*15,884-18*sin(a)+3*v)
    grid(strap,20,3,upper)
    for v in (0,1): l([strap(i/20,v) for i in range(21)],2.14,edge,6)
    b(turn(35,-7,884),(3,5,5),gold,10,7)
    l([turn(32*sin(tau*i/32),6-44*cos(tau*i/32),871+7*cos(tau*i/32)+12*sin(tau*i/32)**2) for i in range(32)],2.9,edge,7,True)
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
    grid(at,5,4,c,True,True)

def build():
    rng=random.Random(731)
    red=mat('Madder velvet','943323',0,.72)
    wine=mat('Dark claret edging','5d1a26')
    shoe=mat('Aged hide','955a32',0,.45)
    ox=mat('Leather welt','c0834a')
    worn=mat('Worn toe caps','c77d45')
    oak=mat('Oak soles','573221')
    cocoa=mat('Tobacco linen','795133')
    bark=mat('Walnut facing','51301e')
    ash=mat('Cinnamon topstitch','97683f')
    cream=mat('Natural linen','f3d9b2',0,.8)
    ivory=mat('Ivory thread','fff2d6',0,.65)
    stripe=mat('Apron stripe','d7b574',0,.72)
    blue=mat('Thyme linen','62613a',0,.46)
    denim=mat('Deep thyme','3d4129',0,.46)
    ink=mat('Pale thyme','8d8451')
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
    orange=mat('Marigold thread','d87230',.04,.5)
    yellow=mat('Cornsilk','f9c779',.07,.52)
    linen=mat('Shaded linen','dbb489',0,.82)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' shoe')
        slippers(s,43,shoe,oak,ox,gold,worn)
        section(side+' leg')
        shank=shape([(433,36,48,35*s,2),(499,38,47,38*s,3),(601,32,36,43*s,-7),
                    (663,27,33,45*s,-14),(690,30,37,44*s,-7),(748,26,34,44*s,2),
                    (796,21,26,43*s,6),(842,16,19,41*s,7),(867,20,20,40*s,5),
                    (887,20,30,41*s,-2),(898,20,37,43*s,-12)],paws,24,2)
        for k in range(10):
            a=k*tau/10
            tuft(shank(a,771,-2),shank(a+.06,832,1.3),6.1,pads if k%4==0 else paws,
                 (sin(a),-cos(a),0),3.3,.52)
    section('Clove skirt')
    # The upper vent encloses the root of the brush. Its seams meet again
    # below the root, leaving a continuous sweep at the embroidered selvedge.
    skirt=profile([(354,56,48,0,0,1.2),(391,67,61,0,2,2),(442,82,73,0,4,2.4),
            (499,88,78,0,4,2.5),(565,100,88,0,1,3.8),(641,112,101,0,0,5.4),
            (709,127,111,0,-1,7.3),(779,139,117,0,-3,10)])
    def folds(a,t,h=0):
        w,d,x,y,q=skirt(t)
        f=h+q*(sin(13*a+.003*t)+.49*cos(9*a-.006*t)+.25*sin(23*a+.008*t))
        return x+(w+f)*sin(a),y-(d+f)*cos(a),t+max(0,(t-598)/181)*(3*cos(5*a)+2.4*sin(12*a)+3*cos(a))
    def petticoat(u,v):
        t=355+v*420
        cut=.52*max(0,1-abs((t-466)/106)**1.43)
        return folds((2*u-1)*(pi-cut),t)
    grid(petticoat,88,18,cocoa)
    section('Marigold hem')
    def hem(u,v):return folds(tau*u,716+48*v,1.1)
    grid(hem,108,5,bark,True)
    for t,r,c in [(714,1.33,ash),(717,2.13,orange),(721,1.48,honey),(758,1.72,orange),(762,1.1,honey),(770,1.3,ash),(775,2.3,bark)]:
        loop(folds,t,r,c,1.35,112)
    for i in range(28):
        a=tau*(i+.33)/28
        def embroidery(x,z,d):return folds(a+x/136,740+z,d+2.35)
        for j in range(6):
            q=tau*j/6+i*.21
            leaf(embroidery,0,0,11.31*cos(q),14.32*sin(q),2.71,orange if (i+j)%3 else honey,1.25,1.5)
        b(embroidery(0,0,1.43),2.2,gilt,7,5)
        leaf(embroidery,11,-7,16,3,1.94,ash,1.2,.83)
        leaf(embroidery,12,10,16,5,1.63,honey,1.17,-.76)
    section('Striped apron and tail opening')
    def apron(a,v,h=0):
        # The cloth is pulled furthest up at the two side pins. The back
        # panels splay, preserving room for the brush on either side.
        side=exp(-abs((abs(a)-1.0)/.32)**1.38)
        t=371+v*(271-109*side+5*cos(3*a))
        w,d,x,y,q=skirt(t)
        r=h+8.3+q+3.46*sin(31*a+.008*t)+2*cos(16*a-.018*t)
        r+=v*side*(5.32*sin(v*7*pi-abs(a))+3*cos(15*pi*v))
        r+=sin(pi*v)*5
        a1=a*(1-(.298*v+.085*sin(pi*v))*max(0,abs(a)-1.37)**1.48/2.5)
        return (w+r)*sin(a1),y-(d+r+4*max(0,cos(a1)))*cos(a1),t
    def woven(u,v):
        n=int(u*270)
        return (denim, stripe, blue, blue, blue, blue, blue, blue, ink, blue)[n%10]
    grid(lambda u,v:apron(pi*(2*u-1),v),270,21,woven)
    for a in (-pi,pi):
        l([apron(a,k/32,1) for k in range(33)],2.14,ink,6)
    for v,r,c in [(1,2.44,ink),(.966,1.18,stripe)]:
        l([apron(pi*(k/90-1),v,1.11) for k in range(181)],r,c,5)
    section('Open cherry fold')
    # The turned portion is joined at the hem. The middle of the mouth
    # bows forward to form a real cavity behind the striped lip.
    def fold(u,v,h=0):
        x=2*u-1
        a=1.014*x
        f=1-x*x
        p=Vector(apron(a,.457+.543*v,8.22+h))
        p.y-=f**.8*(23*(1-v)+12*sin(pi*v)+7.1*sin(3*pi*v))
        p.z+=f*(19*sin(v*2*pi)+3*cos(3*x))
        return p
    grid(fold,90,17,lambda u,v:woven(u/3,v))
    for v,r,c in [(0,2.72,ink),(.042,1.1,stripe),(.96,1,stripe),(1,1.65,ink)]:
        l([fold(i/90,v,1.11) for i in range(91)],r,c,5)
    section('Cherry pocket gussets')
    def gusset(u,v,r):
        return Vector(apron((2*u-1)*1.014,.457+.543*v,-1.23)).lerp(fold(u,v),r)
    for u in (0,1):
        grid(lambda v,r:gusset(u,v,r),26,3,denim)
        l([fold(u,k/26) for k in range(27)],2.3,ink)
    grid(lambda u,r:gusset(u,1,r),90,3,blue)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' apron tie')
        x,y,z=fold(.5+.5*s,0)
        b((x,y,z),(9,9,10),bark)
        b((x+3*s,y-4,z),(7.7,6,8),bronze)
        b((x+6*s,y-7,z),4.3,gilt)
        for j in (-1,1):
            l([(x+5*s,y-7,z),(x+(5+9*j)*s,y-15,z+12),(x+s*(5+11*j),y-13,z+26),
               (x+s*(6+7*j),y-10,z+34-j*5)],[2.5,2.6,2.44,.8],honey,6,False,3)
        for k in range(4):
            path=[apron(s*(1.035+.113*j),.45+.063*k+.044*j,2) for j in range(8)]
            l(path,[1,2.5,3.31,3.3,3.2,2.8,1.51,.64],ink,5,False,2)
    section('White-tipped tail')
    brush=shape([(391,8,7,0,48),(414,12,13,0,74),(449,20,25,0,97),(483,25,31,0,124),
            (535,33,39,0,149),(612,39,45,0,167),(675,42,43,0,175),
            (715,38,38,0,178),(749,31,32,0,177),(790,19,19,0,167),
            (817,6,6,0,156),(829,1,1,0,151)],lambda u,v:rust if v<.592 else milk,32,3)
    for i in range(12):
        for j in range(14):
            a=tau*(j+.41*(i%2)+rng.uniform(-.15,.15))/14
            z=433+i*30+rng.uniform(-10,10)
            bottom=min(z+rng.uniform(51,76),822)
            c=rng.choice([marmalade,rust,rust,sienna]) if z<656 else rng.choice([biscuit,milk,snow,milk,cream])
            w=min(13,5.3+(z-393)*.04)*min(1,(840-z)/122)
            tuft(brush(a,z,-6),brush(a+.11,bottom,2.3),w,c,(sin(a),-cos(a),.04),3.9,.56)
    section('Gathered chemise')
    body=[(178,37,34,0,1),(190,62,47,0,0),(204,72,49,0,0),(232,69,55,0,-6),
          (259,65,68,0,-11),(281,62,65,0,-9),(304,54,49,0,-6),
          (321,50,45,0,-3),(344,52,47,0,-2),(368,59,53,0,0),(404,70,62,0,3)]
    def cut(x,y,t,a,d):
        return x,y,t+39*max(cos(a),0)**3*max(0,(246-t)/68)
    chemise=shape([(*r,1.5) for r in body],cream,60,2,18,cut)
    for s,side in [(-1,'Right'),(1,'Left')]:
        l([chemise(s*(.19-j*.008),180+4*j,1.56) for j in range(18)],2.3,linen)
        for i in range(8):
            a=s*(.25+.167*i)
            l([chemise(a-.025*j*s,179+j*5,1.27) for j in range(13)],1.32,ivory,5)
    def frill(u,v):
        a=tau*u
        return chemise(a,178+v*11,3.55*cos(29*a)+3.27*(1-v))
    grid(frill,124,3,cream,True)
    l([frill(i/124,0) for i in range(124)],1.7,ivory,5,True)
    section('Fitted rust bodice')
    bodice=profile([(175,40,37,0,1),(186,69,51,0,2),(202,77,54,0,0),(219,76,59,0,-3),(236,74,68,0,-6),
          (249,72,75,0,-10),(266,70,78,0,-11),(279,68,73,0,-10),(304,60,57,0,-5),
          (324,57,53,0,-3),(334,58,54,0,-3)])
    def vest(a,t,r=0):
        w,d,x,y,q=bodice(t)
        return (w+r)*sin(a),y-(d+r)*cos(a),t
    def top(a):
        u=abs(a)
        return 179+67*exp(-(u/.752)**3.65)+13*sin(a)**2-7*abs(sin(a))
    def vestpanel(a,v,r=0):
        return vest(a,top(a)*(1-v)+v*(330+3.4*cos(a*3)),r)
    grid(lambda u,v:vestpanel((2*u-1)*pi,v),72,21,red)
    for v,r,c in [(0,3.5,wine),(.029,1.45,ash),(.94,1.29,ash),(1,3.31,wine)]:
        l([vestpanel((j/50-1)*pi,v,.8) for j in range(100)],r,c,5,True)
    for a in [-2.49,-.65,.65,2.49,pi]:
        l([vestpanel(a,j/27,1.3) for j in range(28)],2.05,wine)
        l([vestpanel(a+.033,j/27,1.46) for j in range(28)],.88,ash)
    section('Four button placket')
    def placket(u,v,r=0):
        return vestpanel((u-.35)*.335,v,1.6+r)
    grid(placket,8,20,red)
    for u,w,c in [(1,2.4,wine),(.92,.9,ash)]:
        l([placket(u,j/24,1.35) for j in range(25)],w,c)
    for i in range(4):
        t=257+i*21
        l([vest(u*.06,t,3.21) for u in (-2,-1,0,1)],1.9,ash)
        for d,r,c in [(3.49,7.57,bark),(5,6.42,gold),(6.16,4.96,bronze),(7.2,2.22,gilt)]:
            b(vest(.067,t,d),(r,2.71,r),c,14,7)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' side lacing')
        def cord(u,t,d=0):return vest(s*(1.243+u*.284),t,d)
        for i in range(5):
            z=273+i*11
            for j in (-1,1):
                b(cord(j,z,1.4),3.4,bronze,9,5)
                b(cord(j,z,3.72),2.28,bark,8,5)
                if i<4:l([cord(j*(1-2*u/8),z+11*u/8,5+j*.8) for u in range(9)],1.33,honey)
        x,y,z=cord(0,320,4)
        b((x,y,z),4.15,honey,10,6)
        for j in (-1,1):
            l([(x,y,z),(x+8*s,y+10*j,z-3),(x+11*s,y+15*j,z+7),
               (x+10*s,y+6*j,z+7),(x+6*s,y,z),(x+11*s,y+j*6,z+26)],1.64,honey,5,False,4)
        section(side+' puffed sleeve')
        sleeve=shape([(192,7,18,74*s,3,1.77),(203,15,28,79*s,4,2.2),(231,22,32,85*s,5,2.44),
            (258,26,34,89*s,5,2.8),(280,24,32,95*s,6,2.53),(298,30,34,98*s,4,3.07),
            (318,36,37,105*s,0,3.56),(332,37,40,108*s,-5,4.43),(343,32,35,110*s,-8,3.2),
            (355,17,21,111*s,-9,2.15)],cream,44,2,10,
            lambda x,y,t,a,d:(x,y,t+(5.2*sin(4*a+t*.024)+4.8*cos(7*a+.021*t))*min(1,(t-192)/99)))
        for k in range(10):
            a=tau*k/10
            l([sleeve(a-.0006*t,t,.86) for t in range(202,356,6)],1.4,ivory,4)
        cuff=shape([(348,23,25,111*s,-8,1.68),(354,20,23,111*s,-8,1.35),
                    (359,20,23,112*s,-8,1.43),(364,25,26,112*s,-9,2.43),(376,27,27,113*s,-10,3.66)],
                    cream,52,2,13,lambda x,y,t,a,d:(x,y,t-5*sin(a)*s+1.94*cos(11*a)))
        for t,r,c in [(351,1.83,linen),(357,2.23,linen),(375,1.41,ivory)]:loop(cuff,t,r,c,.72,56)
        section(side+' dark forearm and paw')
        arm=shape([(355,15,19,111*s,-7),(380,20,23,113*s,-10),(401,19,21,119*s,-15),(422,16,19,126*s,-19),
             (441,13,15,133*s,-22),(455,12,14,138*s,-26),(474,14,16,141*s,-31)],lambda u,v:rust if v<.36 else paws,28)
        for i in range(3):
            for j in range(11):
                a=tau*(j+.34*i)/11
                t=369+i*19+rng.uniform(-3,4)
                c=rng.choice((rust,sienna,marmalade)) if i==0 else rng.choice((pads,paws,sienna)) if i==1 else paws
                tuft(arm(a,t,-2.4),arm(a+.18,t+rng.uniform(29,43),1.4),5.6,c,(sin(a),-cos(a),0),2.2)
        hands(s,142,-31,458,paws,pads)
    section('Ochre sash')
    sash=shape([(340,55,52,0,-2),(346,62,55,0,-3),(354,60,54,0,-4),
         (364,66,59,0,-2),(374,70,63,0,0),(383,73,68),(387,71,65)],ash,56,2,0,
         lambda x,y,t,a,d:(x,y,t+4*cos(2*a+t*.112)+1.2*sin(4*a)))
    for i in range(4):
        l([sash(tau*j/56,344+i*13+2.67*sin(tau*j/56*2.00+1.4*i),.76) for j in range(56)],
          3.64,bark if i in (0,3) else orange,6,True)
    for j in range(14):
        a=tau*j/14
        for k in (0,1):
            l([sash(a+u*tau/14,367+v*(9-4*k),2.21) for u,v in [(0,0),(.5,1),(1,0),(.5,-1)]],
                1.53,honey if not k else denim,5,True)
        b(sash(a+pi/14,367,3.2),2.5,gilt,7,5)
    for i in range(-1,2):
        l([sash(a,356+3*i+7.5*sin(a+.41*i),3) for a in [tau*(j/57) for j in range(57)]],
          2.22,orange if i else honey,5,True)
    section('Fringed sash knot')
    b((51,-52,368),(16,17,15),orange,15,8)
    for i in range(5):
        l([(41+4*i,-56,355),(43+4*i,-69,364),(48+4*i,-68,373),(50+4*i,-53,380)],
          2.67,honey if i%2 else blue,5,False,3)
    for j in (0,1):
        def tie(u,v,r=0):
            return 50+13*v*(1+j)+(u-.5)*(28+v*18),-60-64*sin(pi*v*.53)+11*j+2.2*cos(4*pi*u)+9*u-r,375+v*(107-29*j)+7*u
        grid(tie,12,18,orange)
        for u in (0,1):
            l([tie(u,i/21,1) for i in range(22)],1.93,bark,5)
        for k in range(4):
            for f in (0,1):
                l([tie(u,(k+t)/4,1.76) for u,t in [(0,.5),(.5,1),(1,.5),(.5,0)]],
                    2.72-f*1.36,blue if not f else honey,5,True)
            b(tie(.5,(k+.5)/4,1.83),2.6,yellow,7,5)
        for v in (.87,.92,.97):l([tie(i/14,v,1.81) for i in range(15)],1.71,honey if v!=.92 else bark)
        for k in range(14):
            p=Vector(tie(k/13,1))
            l([p,p+Vector((1,-3,27)),p+Vector((rng.uniform(-1,4),-6,rng.uniform(43,58)))],
              [1.73,1.52,1.19],(honey,ash,orange)[k%3],5,False,3)
    section('White throat')
    neck=shape([(121,36,33,0,4),(148,38,39,0,6),(176,32,31,0,3),(195,33,36,0,-1),
                (215,27,34,0,-5),(238,14,20,0,-5)],
                lambda u,v:milk if cos(tau*u)>.38 else rust,28)
    for k in range(19):
        a=tau*k/19
        t=195+19*max(0,cos(a))
        tuft(neck(a,139,-2),neck(a+.03,t,2),8.16,milk if cos(a)>.34 else sienna,
             (sin(a),-cos(a),0),3.7)
    section('Fox head')
    head=shape([(49,6,9,0,1),(57,29,30,0,3),(72,45,46,0,4),
            (85,50,53,0,2),(100,54,55,0,1),(115,56,52,0,0),
            (128,53,47,0,1),(140,43,43,0,2),(149,33,37,0,4),
            (157,21,24,0,-5),(162,11,15,0,-10)],
             lambda u,v: milk if v>.66 and cos(tau*u)>.13 else rust,42,3)
    # The long bridge lifts slightly at the nose. A cream jaw sits below it.
    snoot=profile([(-113,4,4,131),(-109,10,7,132),(-96,16,11,133),(-84,20,14,132),
                   (-74,21,16,130),(-63,23,20,123),(-49,26,24,117),(-34,29,24,114)])
    def snout(u,v):
        y=-113+v*79
        x,h,z,*_=snoot(y)
        return x*sin(u*tau),y,z-h*cos(tau*u)
    grid(snout,32,23,lambda u,v: rust if cos(u*tau)>.7-.31*v else milk,True,True)
    b((0,-69,141),(17,35,10.22),milk,18,10,(-.09,0,0))
    barknose=mat('Velvet nose','2b1d1b',0,.32)
    rim=mat('Umber liner','472219')
    iris=mat('Cider iris','bf7026',.04,.37)
    glint=mat('Pupil','251617',.05,.26)
    black=mat('Charcoal guard hairs','45271e',0,.67)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section('Cheek ruff')
        b((s*29,-37,130),(23,19,15),milk,17,10,(.01,s*.21,s*.48))
        b((s*11,-87,134),(9.88,19,8.52),snow,15,8,(-.16,0,s*.27))
        for i in range(8):
            x=18+(i%2)*2
            y=-54+i*2.35
            z=119+3.46*i
            tip=80-abs(i-1)*4.3
            tuft((x*s,y,z),((tip+rng.uniform(-2,3))*s,-20+i*3.1,z-6+i*.51),8.7,
                 (biscuit,biscuit,milk,snow,milk,snow,milk,cream)[i],(s*.34,-1,0),4.6,.64)
        section('Fox head')
        l([(s*x,y,z) for x,y,z in [(0,-103,142),(9,-101,142.8),(17,-89,141),(21,-76,137),(28,-62,133),(32,-54,130)]],
            [1.32,1.18,1.22,1.54,1.34,.32],rim,7,False,3)
        for k in range(4):
            b((s*(11+k*3),-105+7*k,134.5+k%2*2),1.08,pads,7,5)
            l([(s*(11+3*k),-105+7*k,134),(s*(33+k*4),-99+k*6,133+k*3),(s*(52+3*k),-92+k*3,129+6*k)],[.38,.36,.076],cream,5,False,2)
        section('Almond eyes')
        def eye(x,d,z):
            return (s*(23+.88*x+.46*d),-48+.44*x-.899*d,99.5+z-.15*x)
        for dx,d,z,r,c in [(0,.25,0,(15,6.1,10),sienna),(0,3,.43,(12.4,6.15,8.21),rim),
                           (-.5,4.4,.4,(10.6,5.3,6.82),cream),(-.98,7,.2,(7.24,5.31,7.37),iris),
                           (-2,10,-.3,(3.86,3.83,6.12),glint)]:
            b(eye(dx,d,z),r,c,17,10,(0,-.139*s,.47*s))
        b(eye(-2.2-1.6*s,13.43,-2.14),1.35,snow,9,6)
        b(eye(-2+2.86*s,13.21,1.6),.61,gilt,7,5)
        l([eye(-11,5,4),eye(-9,6,-3),eye(-4,7.6,-7),eye(3,8.3,-7),eye(8,7.2,-4.5),eye(13,3.8,-1.7),eye(21,1,-1.38)],
           [.51,1.6,2.1,2.36,2,1.78,.17],rim,7,False,3)
        l([eye(-11,5,3),eye(-6,7,6),eye(2,7,7),eye(12,5,3)],[.3,.91,1.13,.14],rim,6,False,3)
        l([eye(-11,.5,-9),eye(-7,1,-14),eye(-1,.6,-16),eye(10,-.4,-12)],
           [.43,2.4,2.13,.32],biscuit,7,False,3)
        section('Cheek ruff')
        for k in range(6):
            tuft(eye(-3+k*2,0,-12+k*5), (s*(59+k*3),-17+k,83+k*6),
                 6.43,rust if k%2 else marmalade,(.33*s,-1,0),3.22,.49)
    section('Fox head')
    shape([(124,6,5,0,-108),(126,9,6,0,-109),(130,9,7,0,-110),(134,5.4,5,0,-110),
           (136,2.1,2.4,0,-109)],barknose,22,2)
    for s in (-1,1):
        b((s*5.7,-115.3,130.8),(2.83,1.5,1.87),glint,10,6)
    b((-2.65,-114.4,126.1),(3,.89,1),ash,8,5)
    l([(0,-110,134),(0,-107,138),(0,-104,142)],1.32,rim,7)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' tufted ear')
        earrows=[(6,1,1,s*64,6),(12,7,5,s*63,6),(28,15,9,s*57,4),(42,21,13,s*50,2),
             (56,24,17,s*46,2),(70,23,17,s*43,2),(84,13,11,s*41,1)]
        def fold(x,y,t,a,d): return x,y+.34*s*(x-s*profiles(t)[2]),t
        profiles=profile(earrows)
        e=shape(earrows,lambda u,v:black if v<.63 else sienna,28,3,mod=fold)
        def inside(u,v,d=0):
            t=14+62*v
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
            t=14+7*k
            tuft(e(1.47*s,t,-2),e(1.51*s,t+13,3.4),3.72,black if k<5 else sienna,(s,0,0),1.8)
    section('Crown and nape')
    for j in range(5):
        for i in range(18):
            a=1.04+(i+.41*(j%2))*(tau-2.08)/17.7
            t=63+15*j+rng.uniform(-5,5)
            z=min(161,t+rng.uniform(29,39))
            c=rng.choice((marmalade,rust,sienna,rust))
            tuft(head(a,t,-4),head(a+.145,z,10),10.75,c,(sin(a),-cos(a),0),3.6,.59)
    for s in (-1,1):
        for k in range(5):
            tuft(head(s*(.55+.05*k),63+9*k,1.23),
                 (s*(58+k*4),-17+k*4,87+9.55*k),9,rust if k%2 else marmalade,(.46*s,-1,0),4)
        for i in range(5):
            tuft((s*(2+i*4),-18+i,71),(s*(1+7*i),-7,43+3*i),4,rust if i%2 else marmalade,(0,-1,0),2.73)
