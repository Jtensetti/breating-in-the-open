"""831 · The Baker of Old Kettle. Adult Bearfolk, Haldren to Hullfast. Original plate elevations in pixels are converted to metres at the surface."""
from form import *

U = 2.035 / 885
def xyz(p):
    return (p[0]*U,p[1]*U,(915-p[2])*U)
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
    rng=random.Random(831)
    fur=mat('Auburn fur','764326',0,.82)
    amber=mat('Amber tips','96522b',0,.77)
    shade=mat('Deep brown','502b1e',0,.76)
    brown=mat('Walnut fur','66321d',0,.79)
    honey=mat('Cinnamon','ad6730',0,.75)
    tan=mat('Muzzle','c48e59',0,.74)
    wheat=mat('Pale muzzle','e4b987',0,.75)
    eye=mat('Eye','3a1b10',.04,.22)
    onyx=mat('Pupil','191011',.04,.17)
    horn=mat('Horn','39221d',.01,.36)
    dark=mat('Nose','322122',.03,.31)
    pad=mat('Paw pads','412523',0,.54)
    kerchief=mat('Indigo linen','354366',0,.76)
    weave=mat('Washed blue','556388',0,.79)
    deep=mat('Kerchief edge','242944',0,.77)
    claret=mat('Claret wool','812224',0,.73)
    piping=mat('Oxblood','561c20',0,.81)
    hem=mat('Faded madder','ad4737',0,.74)
    linen=mat('Flour white','f5dcba',0,.84)
    thread=mat('Cream silk','fff0d4',0,.69)
    oat=mat('Linen shadow','d9b182',0,.79)
    brick=mat('Apron stripe','b34231',.01,.78)
    wool=mat('Bark wool','72422b',0,.89)
    coffee=mat('Dark facing','49302a',0,.78)
    mustard=mat('Mustard sash','df9437',0,.7)
    ochre=mat('Sash trim','a76026',0,.77)
    maize=mat('Sash fringes','ffc65a',0,.69)
    flax=mat('Embroidery','f5c381',.13,.53)
    bronze=mat('Antique brass','996035',.47,.38)
    brass=mat('Raised gold','d99b42',.58,.35)
    gilt=mat('Gold highlights','ffdb82',.44,.32)
    hide=mat('Battered hide','a2693d',0,.56)
    leather=mat('Shoe binding','d99e5b',0,.49)

    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' broad clog')
        shoe=profile([(-118,4,868,901),(-113,28,858,906),(-102,39,855,910),
              (-72,44,854,912),(-49,42,847,911),(-36,41,849,909),(-18,40,864,904),
              (9,41,872,903),(30,40,869,905),(45,38,861,904),(54,26,858,903),(58,4,861,902)])
        def turn(x,y,z):
            return s*(83+x-y*.158),y+x*.158,z
        def clog(u,v):
            y=-118+176*v
            w,t,f,*_=shoe(y)
            a=u*tau
            return turn(w*sin(a),y,f-pow(max(0,cos(a)),.63)*(f-t)+min(0,cos(a))*2)
        grid(clog,28,32,hide,True,True)
        def sole(u,v):
            y=-118+176*v
            w,t,f,*_=shoe(y)
            a=u*tau
            return turn((w+1)*sin(a),y,f-5+(.5-.5*cos(a))*7)
        grid(sole,20,25,coffee,True,True)
        for j in (-1,1):
            l([turn(j*(shoe(y)[0]+1),y,shoe(y)[2]-5) for y in range(-118,59,5)],2.3,leather)
        shape([(897,36,28,s*79,23),(906,36,28,s*79,23),(915,33,27,s*79,23)],coffee,24)
        b(turn(0,-75,909),(36,29,6),coffee,18,8)
        l([turn(39*sin(tau*i/36),4-46*cos(tau*i/36),861-10*cos(tau*i/36)+9*sin(tau*i/36)**2)
           for i in range(36)],3.16,leather,7,True)
        for j in range(12):
            u=(j-5.5)/22
            l([clog(u,v) for v in (.11,.13,.16)],.84,leather,4)
        section(side+' leg')
        leg=shape([(431,51,59,s*59,0),(505,60,74,s*64,1),(610,55,60,s*69,-4),
                   (691,47,51,s*75,-3),(727,49,54,s*78,2),(797,40,43,s*80,6),
                   (862,37,42,s*81,4),(893,39,47,s*82,-3)],brown,28)
        for j in range(19):
            a=tau*j/19
            tuft(leg(a,797,-3),leg(a+.07,850+rng.uniform(-6,10),3),8.35,
                 rng.choice([fur,brown,amber]),(sin(a),-cos(a),0),3.7)
    section('Gathered brown skirt')
    skirtrows=profile([(393,110,97,0,3,3.8),(425,131,117,0,4,4),
            (480,146,136,0,6,6),(555,155,147,0,5,7.3),(648,170,155,0,1,7.8),
            (731,181,160,0,0,9.3),(830,195,170,0,-1,12)])
    def skirt(a,t,r=0):
        w,d,x,y,q=skirtrows(t)
        h=q*(cos(16*a+.003*t)+.47*sin(11*a-.002*t)+.18*sin(26*a+.008*t))+r
        return (w+h)*sin(a),y-(d+h)*cos(a),t+(t-393)/437*(3.92*sin(5*a)+2.4*sin(11*a))
    grid(lambda u,v:skirt(tau*u,393+433*v),112,21,wool,True)
    for t,r,c in [(815,1.5,coffee),(820,1.2,hide),(826,2.7,wool)]:
        loop(skirt,t,r,c,1.23,112)
    section('Striped apron')
    def apron(u,v,r=0):
        a=(2*u-1)*(1.04+.26*v**2)
        t=401+(325-71*abs(2*u-1)**2.4)*v
        w,d,x,y,q=skirtrows(t)
        f=8+q*1.52+4.33*cos(23*a+2.6*v)+1.4*cos(11*a-3*v)+r
        return (w+f)*sin(a),y-(d+f)*cos(a),t+v*5.6*cos(a*7)
    grid(apron,132,22,lambda u,v:(brick if int(22*u)%2==0 else linen))
    for v,r,c in [(1,2.52,brick),(.96,1.55,hem),(.948,.93,oat)]:
        l([apron(j/132,v,1.22) for j in range(133)],r,c,5)
    for u in (0,1):l([apron(u,j/24,1) for j in range(25)],2.73,brick)
    section('Short brown tail')
    tail=shape([(404,6,9,0,105),(412,15,20,0,120),(425,22,25,0,137),
               (443,20,22,0,148),(455,11,14,0,150),(461,3,4,0,148)],brown,22)
    for i in range(3):
        for j in range(14):
            a=tau*(j+.41*i)/14
            z=410+10*i
            tuft(tail(a,z,-2),tail(a+.14,z+rng.uniform(21,30),3),5.41,
                 rng.choice([fur,brown,amber]),(sin(a),-cos(a),0),3.45)
    section('Braided mustard sash')
    sash=shape([(361,106,94,0,-3),(370,114,102,0,-1),(381,115,105,0,0),
           (395,119,109,0,0),(403,124,111,0,1),(414,127,116,0,2),(420,126,116,0,3)],
           mustard,68,2,0,lambda x,y,t,a,d:(x,y,t+5*sin(2*a+.048*t)-11*max(0,-cos(a))**4))
    for i in range(4):
        def wrap(a,v):
            t=367+12*i+v*16+6*sin(2*a+i*.91)
            return sash(a,t,2+sin(pi*v)*4)
        grid(lambda u,v:wrap(u*tau,v),64,5,mustard,True)
        for v,r,c in [(0,1.65,ochre),(.85,1.27,maize)]:
            l([wrap(j*tau/64,v) for j in range(64)],r,c,5,True)
    section('Sash ends and fringes')
    b((84,-93,397),(24,19,21),mustard,18,11,(0,.44,0))
    for j in range(5):
        l([(68+j*6,-97,383),(74+j*5,-109,393),(78+j*5,-107,404),(83+j*4,-97,414)],
          3.78,maize if j%2 else mustard,6,False,3)
    for j in (0,1):
        def end(u,v):
            return (81+v*(25-35*j)+(u-.5)*(28+16*v),-100-61*sin(v*1.78)+2*j*sin(v*1.4)+9*u+
                    3.7*cos(2*tau*u),404+v*(134-62*j)+(9-21*j)*(.5-u))
        grid(end,15,17,mustard)
        for u in (0,1):l([end(u,i/18) for i in range(19)],1.86,ochre)
        for v in (.91,.965,1):l([end(i/15,v) for i in range(16)],1.43,maize if v!=1 else ochre,5)
        for k in range(14):
            p=Vector(end(k/13,1))
            l([p,p+Vector((1,-3,19)),p+Vector((rng.uniform(-1,4),-6,rng.uniform(27,42)))],
              [1.73,1.52,1.19],(mustard,ochre,maize)[k%3],5,False,3)
    section('Gathered neckline')
    chemise=shape([(161,69,67,0,2,2.1),(180,103,84,0,1,1.9),(204,118,92,0,0,2.14),
         (244,119,103,0,-6,2.41),(296,115,110,0,-9,1.83),(333,106,98,0,-6,1.79),
         (371,100,86,0,-2,1.6),(413,113,102,0,0,1.13)],linen,68,2,20,
         lambda x,y,t,a,d:(x,y,t+(64*max(0,cos(a))**4+9*exp(-abs(sin(a))*8))*max(0,(246-t)/85)))
    def frill(u,v):
        a=tau*u
        return chemise(a,162+v*15,4.87*cos(29*a)+3.27*(1-v))
    grid(frill,124,3,linen,True)
    l([frill(i/124,0) for i in range(124)],1.74,thread,5,True)
    for s in (-1,1):
        for j in range(7):
            a=s*(.084+j*.146)
            l([chemise(a+s*.007*k,165+5*k,1.78) for k in range(17)],1.44,thread,5)
    section('Claret waistcoat')
    bodice=profile([(168,77,75,0,5),(182,112,87,0,5),(201,130,94,0,4),(228,128,105,0,1),
          (261,124,116,0,-5),(282,121,119,0,-7),(303,118,116,0,-7),
          (327,115,110,0,-6),(348,112,104,0,-4),(377,112,99,0,-2)])
    def vest(a,t,r=0):
        w,d,x,y,q=bodice(t)
        return (w+r)*sin(a),y-(d+r)*cos(a),t
    def top(a):
        return 171+73*exp(-(abs(a)/.81)**4.65)+21*sin(a)**2
    def panel(a,v,r=0):
        return vest(a,top(a)*(1-v)+v*(366+6.6*cos(a*3)),r)
    grid(lambda u,v:panel((2*u-1)*pi,v),96,21,claret)
    for v,r,c in [(0,4.3,piping),(.032,1.43,hem),(.94,1.3,hem),(1,4.6,piping)]:
        l([panel((j/56-1)*pi,v,.8) for j in range(112)],r,c,5,True)
    for a in [-2.46,-.871,-.058,.056,.87,2.46,pi]:
        l([panel(a,k/29,1.53) for k in range(30)],1.85,piping)
        for k in range(11):
            l([panel(a+.014,(k+.2)/11,2.33),panel(a+.014,(k+.77)/11,2.33)],.78,ochre,4)
    section('Three loaf clasps')
    for i in range(3):
        t=262+44*i
        for s in (-1,1):
            l([vest(s*(.139+.054*cos(a*tau/20)),t+5*sin(a*tau/20),3.7) for a in range(20)],2.3,bronze,6,True)
        y=vest(0,t,5)[1]
        box(xyz((0,y,t)),tuple(U*n for n in (33,9,18)),bronze,3.8*U)
        def face(x,z,d):return (x,y-4-d,t+z)
        l([face(14*cos(tau*j/24),7*sin(tau*j/24),1) for j in range(24)],1.44,brass,5,True)
        for j in range(6):
            a=tau*j/6
            leaf(face,0,0,11.4*cos(a),5.87*sin(a),1.65,gilt,1.37,.85)
        b(face(0,0,1.4),1.81,gilt,7,5)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' golden wheat embroidery')
        for rear in (0,1):
            def pattern(x,t,r=0):
                return vest(s*((pi if rear else 0)+(-1 if rear else 1)*(.546+x/118)),t,r+1.6)
            l([pattern(4.5*sin(j*.47),350-4.1*j,.84) for j in range(26)],1.27,brass,5)
            for k in range(5):
                t=350-k*19
                for j in (-1,1):
                    x=4.5*sin(.47*k*19/4.1)
                    leaf(pattern,x,t,x+j*13.2,t-16-3*j,2.37,flax,1.3,j*2.7)
                    b(pattern(x+j*12,t-15-j*3,1.07),1.78,mustard,7,5)
        section(side+' waist ties')
        def cord(u,t,d=0):return vest(s*(1.171+u*.175),t,d)
        for i in range(3):
            z=309+i*24
            for j in (-1,1):
                b(cord(j,z,1.4),5.23,bronze,10,6)
                b(cord(j,z,4),3.8,coffee,9,5)
                if i<2:l([cord(j*(1-2*u/8),z+24*u/8,5+j) for u in range(9)],2.24,ochre)
        x,y,z=cord(0,359,4)
        b((x,y,z),4.15,ochre,10,6)
        for j in (-1,1):
            l([(x,y,z),(x+8*s,y+10*j,z-3),(x+11*s,y+15*j,z+7),
               (x+10*s,y+6*j,z+7),(x+6*s,y,z),(x+11*s,y+j*6,z+26)],1.64,mustard,5,False,4)
        section(side+' baker sleeve')
        sleeve=shape([(195,11,26,118*s,1,1.66),(211,27,43,127*s,5,2.74),(242,39,57,139*s,9,3.64),
              (286,46,62,151*s,9,4.41),(322,45,65,161*s,7,4.66),(347,49,66,167*s,2,6),
              (374,56,70,173*s,-6,6.42),(393,53,64,178*s,-11,5.62),(405,46,55,180*s,-18,5.83),
              (420,31,34,183*s,-24,3.64)],linen,60,2,12,
              lambda x,y,t,a,d:(x,y,t+min(1,(t-195)/100)*(6*sin(5*a+.03*t)+4.22*sin(8*a+.04*t))))
        for k in range(12):
            a=(tau*k-1.6)/12
            l([sleeve(a-.0006*t,t,.86) for t in range(203,415,8)],1.32,thread,5)
        section(side+' gathered cuff')
        cuff=shape([(406,37,42,s*181,-21,.8),(415,36,39,182*s,-24,1.02),
            (429,36,40,185*s,-26,.99),(439,36,41,188*s,-28,1.41)],linen,40,2,8,
            lambda x,y,t,a,d:(x,y,t+5*sin(a)*s+2.7*cos(4*a)))
        for t,r,c in [(409,2.11,oat),(414,1.48,thread),(432,1.51,oat),(438,2.15,thread)]:
            loop(cuff,t,r,c,.74)
        for d,r,c in [(1.3,9.64,bronze),(4.1,7.44,brass),(6.3,4.42,bronze)]:
            b(cuff(s*1.1,423,d),r,c,12,7)
        section(side+' paw')
        paw=shape([(417,22,23,s*183,-28),(441,26,28,s*188,-31),(469,30,31,s*194,-38),
              (490,28,30,s*197,-42),(514,23,26,s*198,-44)],fur,27,2)
        b((s*181,-39,489),(13,22,25),pad,14,9)
        for j in range(4):
            x=s*(178+j*12)
            y=-65+j*12
            t=[538,546,542,531][j]
            pts=[(x,-57+j*9,486),(x+s*4,y,507),(x+s*3,y+1,t-12),(x-s*2,y+2,t)]
            l(pts,[11.8,10.45,8.73,7.11],brown,10,False,3)
            l([pts[-1],(x-s*8,y+3,t+8),(x-s*18,y+4,t+14)],[6.36,4.13,.37],horn,9,False,3)
            b((x-5*s,y+4,t-4),(5,5,8),pad,9,6)
            for i in range(3):
                tuft((x+s*(i-1)*3,y-6,485+i*4),(x+s*(i-1)*4,y-8,t-6-i*5),4.65,
                     rng.choice([fur,brown,amber]),(s*.3,-1,0),2.27)
        l([(s*184,-46,469),(s*172,-62,486),(s*168,-70,499),(s*172,-72,509)],
          [14,12,10,7.5],brown,10,False,3)
        l([(s*172,-72,510),(s*172,-74,520),(s*176,-74,527)],[5.8,4,.45],horn,9,False,3)
        for i in range(2):
            for j in range(19):
                a=tau*(j+.41*i)/19
                t=442+i*25
                tuft(paw(a,t,-3),paw(a+.14,t+rng.uniform(35,51),3),6.87,
                     rng.choice([brown,fur,amber]),(sin(a),-cos(a),0),3.95,.74)
    section('Broad head and neck')
    head=shape([(36,18,24,0,-8),(46,41,44,0,-6),(65,60,61,0,-7),(88,70,72,0,-8),
               (117,75,78,0,-5),(137,78,79,0,-3),(161,75,76,0,-1),
               (184,77,76,0,-4),(204,63,70,0,-9),(223,48,66,0,-13),(248,34,53,0,-19)],
               fur,46,2)
    for i in range(7):
        for j in range(29):
            a=tau*(j+.41*(i%2))/29
            t=74+18*i+rng.uniform(-3,4)
            if t<111 and cos(a)>.71:continue
            if t<105 and cos(a)<.16:continue
            if t>=145 and cos(a)<.72:continue
            end=t+rng.uniform(25,41)
            tuft(head(a,t,-3),head(a+.12*sin(a),end,3.8),7.51,
                 rng.choice([fur,amber,brown,honey if t<110 else fur]),(sin(a),-cos(a),0),6.43,.67)
    section('Muzzle and nose')
    muzzle=profile([(-133,7,9,119),(-128,18,17,119),(-113,24,22,118),
              (-94,26,27,114),(-78,30,32,107),(-66,35,34,105),(-54,37,35,105)])
    def snout(u,v):
        y=-133+79*v
        w,d,t,*_=muzzle(y)
        return w*sin(tau*u),y,t-d*cos(tau*u)
    grid(snout,32,18,lambda u,v:wheat if cos(tau*u)>.67 else tan,True,True)
    b((0,-97,130),(23,33,14),honey,21,11)
    for s in (-1,1):
        b((11*s,-114,124),(15,19,13),tan,17,10,(0,.14*s,0))
        l([(0,-132,131),(s*9,-131,135),(s*17,-128,136),(s*24,-115,132),(s*29,-97,126)],
          [1.71,2.1,1.93,1.4,.46],dark,7,False,3)
        for k in range(6):
            b((s*(9+3.1*(k%3)),-132+1.66*(k%3),122+4*(k//3)+k%3*.65),.9,amber,7,4)
        for k in range(9):
            y=rng.uniform(-117,-99)
            tuft((21*s,y,113+2*k),(s*32,y+21,123+k*2),3.12,
                 tan if k%2 else wheat,(s,-.45,0),2.73)
    nose=shape([(99,7,5,0,-126),(101,14,9,0,-128),(108,16,11,0,-130),
                (114,13,9,0,-131),(120,5,5,0,-131)],dark,24)
    for s in (-1,1):
        b((s*8,-138,110),(4.85,3.26,5.4),onyx,14,8,(.1,s*.57,0))
        l([(s*3,-139,103),(s*9,-138,104),(s*14,-134,107)],[.4,1.1,.2],'694c41',6,False,3)
    l([(0,-134,114),(0,-134,123),(0,-132,131)],1.46,dark,6)
    section('Bright eyes and brows')
    for s in (-1,1):
        def eyept(x,d,z):return (s*(24+.93*x+.36*d),-74+.36*x-.93*d,88+z)
        for x,d,z,r,c in [(0,.3,0,(16,8,12),brown),(0,3,0,(11,8,9),shade),
                (0,5.4,0,(8.6,7.3,7.83),eye),(-1,10.43,0,(5,3.8,5.7),honey),
                (-1.6,12.41,0,(3.8,2.3,4.7),onyx)]:
            b(eyept(x,d,z),r,c,16,10,(0,0,s*.369))
        b(eyept(-2.2-1.6*s,14.74,-2.61),1.25,thread,9,6)
        for path,r,c in [([(-11,9,1),(-7,12,-4),(-1,11,-7),(7,11,-5),(12,9,0),(17,7,0)],[.5,1.7,2.4,2.4,1,.2],shade),
            ([(-11,9,1),(-5,11,5),(2,11,6),(8,10,4),(12,8,1)],[.4,1.5,2,1.7,.3],honey),
            ([(-14,4,-4),(-8,5,-10),(0,4,-13),(11,3,-10),(21,0,-5),(27,-6,-1)],[1,4,5,6,4,.2],amber)]:
            l([eyept(*p) for p in path],r,c,7,False,3)
        for k in range(7):
            tuft(eyept(7+k,6,9-2*k),eyept(28+k,1,18-2*k),3.24,
                 rng.choice([fur,amber,honey]),(.41*s,-1,0),1.2)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' rounded ear')
        def ear(x,d,z):return (s*(59+.91*x+.42*d),-23+.42*x-.91*d,57+z)
        for d,r,c in [(0,(22,16,24),fur),(9,(16,8,18),shade),(14,(10,3,13),brown)]:
            b(ear(0,d,0),r,c,18,11,(0,.17*s,.43*s))
        l([ear(15*sin(tau*k/24),9,18*cos(tau*k/24)) for k in range(24)],4.81,amber,7,True)
        for j in range(25):
            a=tau*j/25
            tuft(ear(13*sin(a),8,16*cos(a)),ear(24*sin(a),9,27*cos(a)),
                 3.91,rng.choice([amber,fur,honey]),(.42*s,-1,0),2.94)
    section('Blue kerchief')
    # The front band clears the eyes and rises over the brow. At the nape
    # a drawn-in centre carries the knot and the two embroidered corners.
    def cap(a,v,r=0):
        q=v*pi*.5
        h=sin(q)
        front=max(0,cos(a))
        back=max(0,-cos(a))
        t=32+(89-67*front**2+5*back)*pow(1-cos(q),.95)
        t+=back*(7*sin(q*2)-4*cos(4*a)*h)
        wrinkle=(3.1*sin(12*a+2.6*v)+1.62*cos(7*a-2*v))*h
        x=(84+r+wrinkle)*h*sin(a)
        y=6-(90+back*(18*sin(q*2)-9*h)+r+wrinkle)*h*cos(a)
        if front:y+=18*front**2*h
        return x,y,t-r*cos(q)
    # Clip each panel at two slanted oval ear holes. Duplicate border points
    # are reused by adjacent faces to preserve a continuous edge.
    def distance(p):
        x,y,t=abs(p[0])-59,p[1]+23,p[2]-57
        return ((.91*x+.42*y)/32)**2+((.42*x-.91*y)/24)**2+(t/34)**2-1
    vs=[]
    fs=[]
    samples={}
    def index(p):
        key=tuple(round(q,5) for q in p)
        if key not in samples:
            samples[key]=len(vs)
            vs.append(p)
        return samples[key]
    def field(i,j):return Vector(cap(tau*i/96,.014+.986*j/31))
    for j in range(31):
        for i in range(96):
            boxrow=[field(i,j),field(i+1,j),field(i+1,j+1),field(i,j+1)]
            polygon=[]
            border=[]
            for p,q in zip(boxrow,boxrow[1:]+boxrow[:1]):
                d,e=distance(p),distance(q)
                if d>=0:polygon.append(index(p))
                if (d>=0)!=(e>=0):
                    point=p.lerp(q,d/(d-e))
                    polygon.append(index(point))
                    border.append(point)
            if len(polygon)>=3:fs.append(polygon)
            if len(border)==2:l(border,1.51,weave,5)
    skinmesh(vs,fs,kerchief)
    for v,r,c in [(.975,2.24,deep),(1,3.11,weave)]:
        l([cap(j*tau/84,v,1.22) for j in range(84)],r,c,5,True)
    for k in range(14):
        a=tau*k/14
        if .6 < abs(atan2(sin(a),cos(a))) < 1.74:continue
        for sign in (-1,1):
            l([cap(a+sign*i*.019,.81+.006*i,2.32) for i in range(11)],1.23,flax,5)
        b(cap(a,.852,2.41),2.64,flax,8,5)
    section('Gold flowers')
    for a in [-.27,.27,1.91,2.4,2.9,-1.91,-2.4,-2.9]:
        def embroidery(x,z,r):return cap(a+x/65,.53+z/117,2.13+r)
        for j in range(6):
            q=tau*j/6
            leaf(embroidery,0,0,13*cos(q),12*sin(q),2.67,flax,1.62,.76)
        b(embroidery(0,0,1.3),2.63,maize,8,5)
        leaf(embroidery,3,12,16,19,2.16,flax,1.3,2.6)
        leaf(embroidery,-3,-12,-12,-24,2.12,flax,1.3,-1.7)
    section('Nape knot')
    b((0,91,122),(23,20,19),kerchief,18,12,(0,.32,0))
    for k in range(3):
        l([(-12+k*7,99,108),(-9+k*7,112,117),(-4+k*7,109,129),(3+k*7,97,135)],
          3.77,weave if k!=1 else deep,6,False,3)
    for s in (-1,1):
        def corner(u,v,d=0):
            w=8*(1-v)+19.71*sin(pi*v)+.71*v
            return s*(11+12*v+u*w),96+26*sin(2.4*v)+4.96*cos(4*u)+d,123+v*(101+4*s)+8*u
        grid(lambda u,v:corner(2*u-1,v),16,21,kerchief)
        for u in (-1,1):
            l([corner(u,j/21) for j in range(22)],1.88,weave,5)
            l([corner(.76*u,j/21,1.41) for j in range(22)],1.38,flax,5)
        def pattern(x,t,r):return corner(x/21,t/108,1.9+r)
        for j in range(5):
            q=j*tau/5
            leaf(pattern,0,53,13*cos(q),53+13*sin(q),2.37,flax,1.63,1)
        b(pattern(0,53,1.21),2.11,flax,7,5)
