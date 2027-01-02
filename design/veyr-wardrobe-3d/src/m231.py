"""231. Kharoven jam maker. Pattern coordinates follow the painted elevation."""
from form import *

U = .001278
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

def slippers(s,base,upper,sole,edge,gold,flower,accent,clog=True):
    # Profiles from the curled toe to the back counter. Separate upper, welt and heel.
    shoe=profile([(-119,2,876,888),(-115,19,871,892),(-107,32,870,900),
           (-94,40,871,911),(-72,42,869,914),(-45,40,854,911),
           (-30,37,843,905),(-23,35,842,902),(-2,33,853,898),(18,34,854,897),
           (37,33,848,898),(46,27,845,897),(51,19,846,895),(54,3,853,888)])
    def turn(x,y,z):
        return s*(base+x-.242*y),y+.242*x,z
    def top(x,y,d):
        w,h,bt,*_=shoe(y)
        return turn(x,y,h+(bt-h)*(1-sqrt(1-min(.999,(x/w)**2)))-d)
    def vamp(u,v):
        y=-119+173*v
        w,h,bt,*_=shoe(y)
        a=tau*u
        return turn(w*sin(a),y,h+(bt-h)*(1-cos(a))**(1.0 if y < -33 else 1.65) if cos(a)>0 else bt-cos(a)*2)
    grid(vamp,18,23,upper,True,True)
    def welt(u,v):
        y=-119+173*v
        w,h,bt,*_=shoe(y)
        w+=1.65
        k=max(0,min(1,(y+57)/42))
        depth=min(15,925-bt)*(1-k)+(9*k)
        return turn(w*sin(tau*u),y,bt-3+(.5-.5*cos(tau*u))*depth)
    grid(welt,16,23,sole,True,True)
    for side in (-1,1):
        for dh,co,r in [(-2,edge,2.1),(2,sole,1.3)]:
            l([turn(side*(shoe(y)[0]+1.0),y,shoe(y)[2]+dh) for y in range(-119,55,6)],r,co)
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


# Modelled in the same family as V110. The Knytling facial scutes sit on a
# continuous surface, here with a smaller, rounder muzzle and a wider eye line.
def knytling(rng):
    from mathutils import Euler
    def at(p,e,q):
        return Vector(p)+Euler(e).to_matrix()@Vector(q)
    def transformed(p): return (.856*p[0],.81*p[1]-14,230-.867*(p[2]-647))
    def sph(p,r,c,n=14,m=8,e=None):
        if isinstance(r,(int,float)): r=(r,)*3
        ball(xyz(transformed(p)),tuple(U*.87*a for a in r),c,n,m,e)
    def pipe(ps,r,c,n=7,k=1,cl=False):
        l([transformed(p) for p in ps],r,c,n,cl,k)
    def spow(x,e): return copysign(abs(x)**e,x)
    def skin(grid,c,n):
        pts=[transformed(v) for row in grid for v in row]
        faces=[]
        colors=[]
        for j in range(len(grid)-1):
            for i in range(n):
                a=j*n+i
                k=j*n+(i+1)%n
                faces.append((a,k,k+n,a+n))
                colors.append(c(j,i))
        faces.extend([tuple(range(n-1,-1,-1)),tuple(range(len(pts)-n,len(pts)))])
        colors.extend([c(0,0),c(j,0)])
        skinmesh(pts,faces,colors)
    section('Head and throat')
    reed='91a33b'; lime='b7bd4c'; fern='789039'; bay='697e34'; speck='cfca5c'
    jaw='efca8a'; throat='dab071'
    # Continuous sculpt from throat to crown. A wave around the jaw raises the corners of the grin.
    skull=[(647,24,-51,9),(651,54,-87,38),(658,79,-111,69),(669,98,-129,84),
           (685,113,-146,97),(696,119,-150,101),(701,119,-151,104),(707,118,-150,106),
           (717,115,-141,108),(731,109,-124,109),(745,105,-112,108),(762,101,-103,105),
           (781,96,-95,99),(801,90,-84,90),(817,79,-69,76),(833,62,-55,59),
           (843,42,-36,38),(848,21,-18,20),(850,4,-3,4)]
    def head(j,a):
        i=min(int(j),len(skull)-2)
        z,w,lo,hi=[x+(j-i)*(y-x) for x,y in zip(skull[i],skull[i+1])]
        d=cos(a)
        y=lo*spow(d,.86) if d>0 else hi*(-d)
        z+=11*exp(-((j-6)/3.3)**2)*exp(-((acos(cos(a))-.85)/.32)**2)
        return Vector((w*spow(sin(a),.92),y,z))
    def facecolour(j,i):
        if j<6: return jaw if j>1 else throat
        if j<9 and cos(i*tau/48)>.05: return ('d7c579','b6be63','96af56')[j-6]
        return fern
    skin([[head(j,i*tau/48) for i in range(48)] for j in range(len(skull))],facecolour,48)
    # Each scute is a shallow faceted domed hexagon fitted to the head.
    def tile(p,t,b,n,c,r=1):
        vv=[p+t*(q*cos(a))+b*(q*sin(a))+n*e for q,e in ((1,-.8),(.68,r*.75)) for a in [tau*i/6 for i in range(6)]]
        vv.append(p+r*n)
        fs=[(0,1,2,3,4,5)]
        for i in range(6):
            k=(i+1)%6; fs+=[(i,k,k+6,i+6),(6+i,6+k,12)]
        skinmesh([transformed(v) for v in vv],fs,c)
    section('Facial scales')
    for j in [3.1,4,4.87,6.83,7.63,8.33,9.1,9.98,10.8,11.65,12.41,13.2,14.04,14.82,15.63,16.4]:
        count=int(skull[round(j)][1]*tau/(13 if j<6 else 14))
        for i in range(count):
            a=(i+j*.56+rng.uniform(-.087,.087))*tau/count
            v=head(j,a); x,y,z=v
            if (y>18 and z>695) or (y<0 and 31<abs(x)<98 and 718<z<782) or (z<700 and y>25): continue
            t=(head(j,a+.02)-head(j,a-.02)).normalized()
            b=(head(j+.1,a)-head(j-.1,a)).normalized()
            normal=t.cross(b).normalized()
            c=rng.choice([jaw,'eacd98','dbb77e']) if j<6 else rng.choice([reed,lime,'98ac5b',speck]) if (j<8.95 and y<-22) or (j<13 and y<-68 and abs(x)<48) else rng.choice(['748c36','899e42','96aa48','a3b54a','849848'])
            tile(v,t*rng.uniform(6,7.8),b*rng.uniform(5.5,8),normal,c,1.3 if j<6 else 2.4)
    section('Smile and eyes')
    lip=[head(6,i*.047) for i in range(-23,24)]
    pipe(lip,[.8+1.25*sin(i*pi/46) for i in range(47)],'562b1f',8)
    for s in (-1,1):
        a=.89*s; v=head(6,a)
        pipe([v+Vector((s*-10,-11,-1)),v+Vector((0,-1,1)),v+Vector((s*9,8,1)),v+Vector((s*14,15,-3))],[1,2.7,2.6,.3],'5d3123',7,3)
        p=(18*s,-135,728)
        sph(p,(9,6,8),'b2b65a',12,7,(-.3,0,s*.14))
        sph((s*18,-140,728),(3.1,2.8,5.5),'553d21',12,7,(-.55,s*.62,0))
        p=(s*64,-94,750); e=(0,0,s*.56)
        def eye(x,y,z): return at(p,e,(s*x,y,z))
        sph(p,(34,17,32),'6f803b',18,11,e)
        sph(eye(0,-8,0),(30,15,27),'4b2a1c',18,11,e)
        sph(eye(0,-11,0),(26,15,24),mat('Amber iris','dc7f10',.1,.22),19,12,e)
        sph(eye(-2,-18,-2),(20.5,9,18.3),mat('Honey iris','ffb813',.16,.22),18,11,e)
        sph(eye(-10,-25,0),(10.2,5.2,15.2),mat('Reptile pupil','301712',.1,.13),16,11,e)
        sph(eye(-11,-28,7),2.6,'fff5d8',10,7)
        sph(eye(-1,-27,4),1.25,'ffe697',8,6)
        for k in range(9):
            u=pi*(1+k/8); x=cos(u)*19; z=sin(u)*16-1
            sph(eye(x,-20,z),(1.2,1.2,1.7),'ffd766',7,4)
        pipe([eye(*v) for v in [(-36,-9,-5),(-29,-14,9),(-18,-11,23),(-3,-8,31),(14,-6,28),(28,-5,15),(35,-1,-1)]],[2,6,8,8,7,5,.5],lime,9,3)
        pipe([eye(*v) for v in [(-30,-10,-3),(-24,-13,11),(-13,-15,21),(3,-14,24),(18,-13,19),(25,-11,8),(29,-6,-2)]],[1,3,3.8,3.8,3.5,2,.8],'d3bd58',7,3)
        pipe([eye(*v) for v in [(-33,-21,-4),(-16,-19,-16),(1,-17,-21),(21,-12,-20),(29,-8,-10),(40,1,-14)]],[1,4,5,5,3,.8],'baca67',8,3)
        for k in range(6):
            q=pi*(.15+.13*k); sph(eye(cos(q)*30,-13,30*sin(q)+1),(3.8,2.5,3.8),speck,9,5,e)
def build():
    rng=random.Random(231)
    red=mat('Claret twill','872128',0,.78)
    wine=mat('Claret piping','651c23')
    madder=mat('Poppy underskirt','9f3032')
    leather=mat('Nut brown','794328')
    oak=mat('Oak','482c1c')
    gold=mat('Beaten brass','d38e32',.55,.37)
    ochre=mat('Ochre linen','dd9222',0,.75)
    marigold=mat('Golden kerchief','df8c0c',0,.71)
    olive=mat('Olive serge','535022',0,.74)
    moss=mat('Moss binding','676128')
    cream=mat('Muslin','fff0d6',0,.74)
    sand=mat('Flax','eccaa2')
    silk=mat('Pale silk','ffe0a2',.09,.49)
    thread=mat('Reed cord','d79943')
    green=mat('Yellow green scales','a8ac45')
    shadow=mat('Moss green scales','878e33')
    bright=mat('Citron scales','d3c751')
    ivory=mat('Golden claws','d5a355')
    def scute(p,r,c):
        b(p,(r,r,r*.98),c,6,3)
    knytling(rng)
    section('Head and throat')
    neck=shape([(187,56,54),(212,48,49,0,-1),(239,45,43,0,0),(251,69,55,0,1),(267,82,61,0,-6),
      (285,88,69,0,-12),(308,86,74,0,-14),(336,79,71,0,-15)],green,36,2)
    for i in range(6):
        a0=1.27-i*.025
        for j in range(17):
            a=a0*(j-8+(i%2)*.5)/8
            scute(neck(a,241+i*9,-3),rng.uniform(4.5,6.6),rng.choice((green,bright,green,shadow)))
    for i in range(3):
        l([neck(a*.09,233+i*8,1) for a in range(-9,10)],1.8,sand,6)
    section('Knotted kerchief')
    # The edge of the cloth turns from the forehead, under the cheek, to a low rear knot.
    hood=profile([(43,6,7,0,12,0),(48,42,55,0,12,.02),(59,72,81,0,12,.48),(73,88,96,0,12,.78),
         (98,101,109,0,12,1.08),(126,112,118,0,10,1.25),(151,116,112,0,12,1.45),(174,109,102,0,11,1.69),
         (188,98,90,0,10,1.92),(198,81,77,0,7,2.38),(203,65,68,0,7,3.10)])
    def scarf(u,t,d=0):
        z=43+160*t
        w,f,_,y,a=hood(z)
        q=a+2*u*(pi-a)
        r=d+min(1,t*3)*(2.6*cos(9*q+5*t)+1.4*sin(13*q-9*t)+3.6*sin(4*q-7*t))
        return (w+r)*sin(q),y-(f+r)*cos(q),z+1.5*sin(6*q)*t+4*sin(3*q)*t*t
    grid(scarf,56,25,marigold)
    for side in (-1,1):
        for j in (0,1):
            l([scarf((0 if side==-1 else 1)-side*.051*j,t/40,2) for t in range(1,41)],4 if not j else 1.65,ochre if not j else silk,7)
        for i in range(4):
            def fan(x,z,d):
                return scarf(.5+side*(.29-.0021*x),.17+z/169,d+.61)
            l([fan(i*6,z,1.2) for z in range(21,101,6)],1,silk,5)
            for k in range(4):
                z=37+k*17
                leaf(fan,6*i,z,6*i+13*(-1)**k,z-13,2.25,silk,1.31)
    def garland(x,z,d):
        return scarf(.5+x/(535-1.6*z),.06+z/164,d+1)
    sprig(garland,0,109,22,silk,silk,silk)
    b((0,84,198),(18,15,17),ochre,15,9)
    for s in (-1,1):
        def ribbon(u,v):
            x=s*(6+42*v+(u-.5)*(7+27*sin(pi*v)**.84))
            y=84+32*v+11*sin(pi*v)+10*cos(pi*u)
            z=199+90*v+7*sin(4*v)
            return x,y,z
        grid(ribbon,7,15,marigold)
        l([ribbon(.46,j/20) for j in range(21)],1.6,ochre,5)
        l([(s*9,85,184),(s*5,99,190),(s*4,99,201),(s*8,90,209)],3,marigold,6,False,3)
    section('Crown spines')
    for x,y,z,r in [(0,-16,48,9),(0,-54,58,7.8),(0,-78,79,6),(-25,-13,50,6.4),(25,-13,50,6.4)]:
        shape([(z-15,r*.22,r*.22,x,y+3),(z-11,r*.6,r*.6,x,y+1),(z-1,r,r,x,y),
               (z+10,r,r,x,y),(z+15,r*.72,r*.71,x,y)],gold,13,2)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' shoe')
        slippers(s,63,leather,oak,thread,gold,ochre,silk)
        section(side+' ankle')
        leg=shape([(718,43,41,s*57,3),(770,37,39,s*57,4),(791,32,34,s*58,5),(817,25,24,s*61,2),
            (839,27,25,s*62,1),(866,28,30,s*62,0)],green,24,2)
        for j in range(7):
            for i in range(18):
                scute(leg(tau*(i+.5*(j%2))/18,778+10*j,-3),5.31,rng.choice((green,bright,shadow,green)))
    section('Claret bodice')
    bodice=shape([(304,96,87,0,-13),(321,103,91,0,-16),(344,96,84,0,-11),(364,86,76,0,-5),
      (379,81,72,0,-1),(386,83,74,0,0),(397,81,72,0,0),(406,91,77,0,1),(425,106,88,0,2),(449,115,98,0,2)],
      red,52,2,mod=lambda x,y,t,a,d:(x,y,t-max(0,(342-t)/38)*(58*sin(a)**4+52*max(0,-cos(a))**2-19)+
            max(0,(t-405)/44)*(31*max(0,cos(a))**9-14*sin(a)**2-13*exp(-sin(a)**2*30))))
    for t,r,c in [(304,3.4,wine),(310,1.4,thread),(440,1.33,thread),(449,3.7,wine)]:
        loop(bodice,t,r,c,1,72)
    for a in [-.79,.79,-2.36,2.36,pi]:
        l([bodice(a,t,1.1) for t in range(305,449,4)],1.66,wine)
        for i in range(12):
            t=307+i*11
            l([bodice(a,t,2.5),bodice(a,t+6,2.5)],1.05,thread,5)
    section('Muslin neckline')
    for j in range(2):
        l([bodice(a/36,304,0)[:2]+(bodice(a/36,304,0)[2]-9-j*7+2.9*cos(a*3.1),) for a in range(-35,36)],8 if not j else 6.1,cream,6)
    section('Laced placket')
    for s in (-1,1):
        l([bodice(s*.303,t,1) for t in range(307,448,5)],3.7,wine)
        for i in range(5):
            a=s*.254
            t=317+23*i
            b(bodice(a,t,2.4),5.4,gold,9,5)
            b(bodice(a,t,5.9),3.12,oak,8,4)
            if i<4:l([bodice(a*(1-j/4),t+23*j/8,6.1+s) for j in range(9)],2.39,thread,6)
        x,y,z=bodice(0,409,6)
        l([(x,y,z),(s*18,y-5,z+4),(s*22,y-6,z+12),(s*12,y-8,z+12),(x,y-8,z),(s*9,y-14,z+31),(s*9,y-18,z+58)],2.6,thread,7,False,3)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' shoulder')
        path=profile([(0,71,-77,318),(.13,75,-61,291),(.25,78,-46,258),(.41,79,-20,244),(.56,77,14,242),(.72,73,46,253),(.89,67,59,276),(1,65,58,297)])
        def strap(u,v):
            x,y,z,*_=path(v)
            w=(u-.5)*21
            return s*(x+w),y+.56*w*cos(pi*v),z+.21*w*sin(pi*v)
        grid(strap,5,26,red)
        for u in (0,1):
            l([strap(u,i/26) for i in range(27)],2.71,wine,6)
            l([strap(abs(u-.17),i/26) for i in range(27)],.87,thread,5)
        section(side+' puff sleeve')
        sleeve=shape([(247,9,18,s*99,2,0),(253,23,29,s*102,2,1.6),(268,31,37,s*108,3,2.2),
            (289,39,45,s*114,4,2.1),(316,44,50,s*120,6,2.94),(344,53,56,s*126,6,3.2),
            (358,53,55,s*129,6,4),(375,47,52,s*131,5,4),(385,32,35,s*135,3,2.2),
            (393,30,35,s*137,2,1.6),(404,39,40,s*141,0,2.9),(415,41,43,s*142,0,3.6)],
            cream,48,2,10,lambda x,y,t,a,d:(x,y,t+4*cos(4*a+t*.035)-min(1,max(0,(t-340)/58))*11*s*sin(a)))
        for t,r,c in [(385,3,sand),(392,2.45,cream),(411,1.34,thread),(415,2.52,sand)]:loop(sleeve,t,r,c,0,52)
        section(side+' forearm and digits')
        fore=shape([(375,24,27,s*139,1),(404,29,30,s*147,0),(429,26,26,s*155,-3),
           (449,22,23,s*164,-7),(477,18,18,s*174,-15),(499,20,20,s*177,-19),
           (518,25,22,s*179,-21),(535,21,19,s*180,-22)],green,24,2)
        for j in range(12):
            for i in range(12):
                scute(fore(i*.387-1.69+(j%2)*.194,414+10*j,-3),rng.uniform(4.6,5.6),rng.choice((green,green,bright,shadow)))
        for k in range(4):
            x=k*10-14
            h=(42,56,52,41)[k]
            p=[(s*(181+.63*x),-22+.93*x,524),(s*(185+.71*x),-23+.96*x,539),
               (s*(184+.76*x),-24+.97*x,527+.62*h),(s*(175+.71*x),-22+x,526+.9*h),(s*(168+.71*x),-19+x,526+h)]
            l(p,[8.8,8.4,8.6,7.7,6],green,9,False,3)
            b(p[-1],6.1,ivory,9,5)
        l([(s*167,-26,505),(s*157,-32,520),(s*152,-34,537),(s*151,-32,546)],[12,11,9.5,7.7],green,10,False,3)
        b((s*151,-36,545),(6,6,9),ivory,9,6)
    section('Claret underskirt')
    petticoat=shape([(416,86,75,0,1,1),(441,104,89,0,3,1.3),(471,122,110,0,6,2.4),
       (507,131,125,0,8,2.5),(541,131,126,0,9,3.8),(570,128,121,0,9,2.2),(592,126,115,0,8,1.7)],madder,64,3,13)
    section('Olive skirt')
    skirt=shape([(536,119,107,0,7,1),(563,130,117,0,8,1.9),(600,138,121,0,9,2.4),(654,144,127,0,10,3),
              (708,152,132,0,10,3.8),(765,162,141,0,11,4.7),(778,164,143,0,11,4.7)],olive,80,2,16,
              lambda x,y,t,a,d:(x,y,t+max(0,(t-636)/142)*(7*cos(2*a)+4*sin(7*a))))
    loop(skirt,776,3,moss,0,96)
    loop(skirt,769,1.38,moss,0,96)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' side gather')
        # The outer fabric fans down from a brass button and hangs over the red bloomers.
        def drape(u,v):
            a=s*(.69+1.76*u)
            w=sin(pi*u)**1.45
            z=441+115*w+v*(207-103*w)+47*v*sin(pi*u)**4
            f=sin(9*pi*v+3*pi*u+5*w)+.38*cos(19*pi*v-4*pi*u)
            k=(1+6*sqrt(v))*w
            r=8+4*sin(8*a+v*7)*(1-w)+k*f+7*v*w-14*(1-w)**3*(1-v)**3
            return skirt(a,z,r) if z>=565 else petticoat(a,z,r)
        grid(drape,37,21,olive)
        for v in (0,1): l([drape(i/46,v) for i in range(47)],2,moss,6)
        for j in (0,1): l([drape(j,i/24) for i in range(25)],2,moss,6)
        for i in range(3):
            p=[petticoat(s*(.55+i*.12+u*.88),431+128*u,5.1) for u in [j/19 for j in range(20)]]
            l(p,[2+2.7*sin(pi*j/19) for j in range(20)],red,7)
        x,y,z=drape(.325,0)
        b((x+s*3,y,z),(8.5,14,14),gold,12,8)
        b((x+s*8,y,z),(5.5,10,10),leather,12,8)
        for k in (-1,1):
            b((x+s*12,y+3*k,z+3*k),2.6,gold,7,5)
    for rev in (False,True):
        section('Striped back panel' if rev else 'Striped front apron')
        def tab(u,v,d=0):
            a=2*u-1
            q=(.952-.113*v)*a
            z=432+v*(288-13*a*a)-12*a*a*(1-v)
            mult=sin(pi*min(1,v*3.1))*.42
            w,f= (74+27*v,90+53*v) if rev else (79+44*v,90+51*v)
            depth=profile([(421,81),(443,92),(475,108),(521,130),(556,132),(602,133),(658,137),(729,146)])(z)[0]
            x=w*a*(1+.066*sin(pi*v))
            y=-depth+d*(-1)-6-2*cos(5*a+4*v)+(.245*depth)*a*a-4*sin(6*pi*u+.007*z)
            y+=max(0,1-v*7)*(32 if rev else 34)+9*v**2
            if rev: return x+10,-y+16,z
            return x,y,z
        grid(tab,44,26,lambda u,v:ochre if int(u*11)%2==0 else olive)
        for u in (0,1):l([tab(u,i/28,1) for i in range(29)],2.3,ochre,6)
        l([tab(i/44,1,.6) for i in range(45)],2.3,moss,6)
        for i in range(22):
            l([tab((i+.06)/22,.968,1),tab((i+.81)/22,.968,1)],1.27,silk,5)
    section('Tail opening')
    b((-95,108,563),(28,13,26),moss,17,9)
    l([(-95+23*cos(i*tau/28),117,563+22*sin(i*tau/28)) for i in range(28)],2.6,thread,7,True)
    section('Prehensile tail')
    # A skewed, tapering spiral reads in both profile and rear elevation.
    ps=[Vector(v) for v in [(-90,94,554),(-96,119,567),(-99,136,587),(-97,150,609),(-98,163,632)]]
    rs=[20,19,17,15.8,15.5]
    for i in range(81):
        a=-2.43+.116*i
        r=54*exp(-i*.023)
        ps.append(Vector((-136-.83*r*cos(a),215+.78*r*cos(a),609-r*sin(a))))
        rs.append(15.1*exp(-i*.018))
    l(ps,rs,green,14)
    for i in range(1,len(ps)-1,2):
        u=(ps[i+1]-ps[i-1]).normalized()
        v=u.cross(Vector((.74,.65,0))).normalized()
        w=u.cross(v)
        r=rs[i]
        for j in range(6):
            a=tau*(j+i*.15)/6
            scute(ps[i]+(r*.78)*(v*cos(a)+w*sin(a)),r*.318,rng.choice((bright,green,shadow)))
    b(ps[-1],rs[-1],bright,8,6)
