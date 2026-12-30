"""112 · Bathing at Hushfell. Open panels tied at the waist, bare feet."""
from form import *

U = 1.91/910
def xyz(p):
    return (p[0]*U,p[1]*U,(926-p[2])*U)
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
def hands(sign,x,y,t,skin,moon=None):
    """The back of the hand faces diagonally out, with a relaxed thumb."""
    s=sign
    def hand(u,v,w=0):
        return (s*(x+.56*u-.82*w+3*sin(v*.05)),y+.82*u+.56*w-.11*v,t+v)
    b(hand(0,22), (18.6,12.4,28),skin,14,9,(-.08,0,s*.973))
    l([hand(0,-12),hand(0,1),hand(0,16),hand(0,26)],[14.6,15.2,16,14],skin,12)
    for i,dl in enumerate((41,47,44,36)):
        u=-12+i*8.15
        h=34+i*.6
        w=(5.3,5.2,4.9,4.5)[i]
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


def build():
    rng=random.Random(112)
    freckle=mat('Oxide flecks','874227',.01,.67)
    skin=mat('Burnished copper skin','b76b43',.0,.56)
    copper='be721f'; orange='e79c35'; braid='8f4317'; silk='ffbc68'; seam='a75d21'
    base='493a35'; stone='453a36'; charcoal='453932'; knee='785139'; dark='362422'
    leather='493329'; cognac='674733'; saddle='865c3a'; soles='33251e'
    lace='bc9058'; hemp='bd8650'; straw='d8aa6d'; flax='eac68b'; twine='94602f'
    gold=mat('Spun gold','f6b960',.57,.35)
    bronze=mat('Aged brass','b37a3f',.57,.38)
    rim=mat('Polished buckle','db9d56',.63,.32)
    def stitch(ps,c,r=.78,step=9):
        for a,bp in zip(ps,ps[1:]):
            a,bp=Vector(a),Vector(bp)
            n=max(1,round((bp-a).length/step))
            for i in range(n):
                link(xyz(a.lerp(bp,(i+.16)/n)),xyz(a.lerp(bp,(i+.69)/n)),r*U,r*U,c,4)
    def strap(ps,w,h,c,edge=None,sew=None,out=(0,-1,0)):
        rows=[]
        for i,p in enumerate(ps):
            d=(Vector(ps[min(i+1,len(ps)-1)])-Vector(ps[max(0,i-1)])).normalized()
            v=d.cross(Vector(out)).normalized(); normal=v.cross(d)
            rows.append([Vector(p)+w*x*v*.5+h*y*normal*.5 for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        f=[]; k=len(rows)-1
        for i in range(k):
            for j in range(4):
                a=4*i+j; m=4*i+(j+1)%4; f.append((a,m,m+4,a+4))
        f.extend([(0,1,2,3),tuple(range(4*k,4*k+4))])
        mesh([xyz(v) for row in rows for v in row],f,c,False)
        for t in (0,1):
            if edge: l([row[t+2] for row in rows],1.2,edge,5)
            if sew: stitch([row[t+2].lerp(row[3-t],.14) for row in rows],sew,.74)
    def pin(p,r,c=gold): b(p,(r,.45*r,r),c,10,6)
    creamPaint='ffd9aa'
    def portrait():
        def off(p): return (p[0]*.89,p[1]*.959,p[2]*.978-21)
        def b0(p,r,*args): b(off(p),r,*args)
        def l0(ps,r,*args): l([off(q) for q in ps],r,*args)
        def grid0(fn,*args): grid(lambda u,v:off(fn(u,v)),*args)
        section('Cheekbones and broad jaw')
        face_rows=[(30,18,27,0,2),(39,29,41,0,2),(52,38,47,0,1),(67,42,49,0,0),
             (78,42,50,0,-1),(86,41.5,50,0,-1),(94,41,50,0,-1),
             (101,40.5,49,0,-2),(108,39,48,0,-3),(115,36.5,47,0,-4),
             (122,35,43,0,-7),(130,33,37,0,-12),(136,25.5,30,0,-18),
             (140,17,22,0,-23),(142,9,10,0,-29),(142.7,1,3,0,-28)]
        def sculpture(x,y,z,a,d):
            X=abs(x)
            def hill(u,v,w,h):
                return exp(-((X-u)/w)**2-((z-v)/h)**2)
            relief=(5.6*hill(19,80,14,5)-2.9*hill(17,89,10,6)+
                    7.6*hill(24,100,11,8)+-1.1*hill(19,108,9,7)+
                    7*hill(0,95,5.9,14)+10.6*hill(0,103,6.5,5.3)+
                    9*hill(7,104,4.4,3.4)+1.45*hill(0,106,2,4)+
                    2*hill(6,114,10,4)+2.36*hill(0,120,14,5)+
                    3.62*hill(0,133,12,6)+.45*hill(1.7,111,1.5,4)-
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
        lip=mat('Vermilion','723420',0,.47)
        lower=mat('Soft coral','a45138',0,.43)
        cocoa=mat('Coffee','321c18',0,.53)
        iris=mat('Hazel','9f5521',0,.42)
        pupil=mat('Darkest brown','1e1411',0,.47)
        white=mat('Pearl','f4dfc4',0,.28)
        freckle=mat('Oxide flecks','874227',.01,.67)
        for s in (-1,1):
            l0([face(x*s,z,d) for x,z,d in [(3.2,106.2,1),(5,105.5,1.65),(7,105.5,1.23),(8.15,106.5,.51)]],
              [.24,.76,.81,.21],cocoa,6,False,2)
        section('Brown eyes and ivory cheek paint')
        for s in (-1,1):
            def brow(x,z,d): return face(x*s,z,d)
            l0([brow(x,z,1.05) for x,z in [(6.5,81.6),(10,79.7),(16,76.8),(21.5,76.4),(26.5,78.5),(30,81)]],
              [1.88,2.9,3.8,3.41,1.25,.25],cocoa,8,False,3)
            def lens(u,v,d=0):
                w=sin(u*pi)**.77
                x=7+21*u
                z=91.6-1.6*u+(v-.57)*6.5*w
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
            for path in [[(19,99),(24,100),(30,99),(35,97)],[(23,104),(28,105),(34,103)],
                         [(29,109),(29,114),(27,119)],[(33,107),(35,110),(35,115)]]:
                l0([brow(x,z,1.14) for x,z in path],[.62]+[1.62]*(len(path)-2)+[.44],creamPaint,6,False,3)
            for path in [[(18,96),(24,97),(31,95)],[(21,108),(22,112),(24,118)],
                         [(29,90),(32,89),(36,89)],[(12,76),(15,74),(21,73),(25,74)]]:
                l0([brow(x,z,.5) for x,z in path],[.11]+[.57]*(len(path)-2)+[.13],ear,5,False,2)
        section('Mouth')
        def lips(u,v,top):
            x=(u-.5)*34
            n=abs(x/17)
            z=119-.45*n**2
            w=(sin(pi*u))**.76
            dz=-(2.39+1.04*exp(-((n-.30)/.17)**2)) if top else 3.8
            return face(x,z+dz*v*w,.61+w*(1.55*sin(v*pi)+1.98*(1-v)))
        for top in (True,False): grid0(lambda u,v:lips(u,v,top),24,5,lip if top else lower)
        l0([lips(i/22,0,True) for i in range(23)],[.21+.53*sin(pi*i/22) for i in range(23)],cocoa,6)
        for s in (-1,1):
            l0([face(x*s,z,.6) for x,z in [(12.5,117),(15.75,114.3),(17.36,114.64)]],[.22,.75,.19],lid,6,False,3)
    portrait()
    cream='f4ddba'; silver='d2c2b9'; pewter='83736a'; flaxen='eadad1'; ash='aea097'
    red=mat('Rust red reed cloth','a43e23',.0,.76)
    edge='7b2c1a'; welt='b7572f'; deep='65291d'; under='582a20'
    cord='d5a467'; highlight='e6c691'; tan='b88149'
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' long ear')
        # A tapering helix, concha and antihelix. The two blades sweep
        # distinctly backwards and remain free of headwear.
        def ear(u,v,d=0):
            x=s*(31+59*u+1.8*v*(1-u))
            y=-6+93*u-6*sin(pi*u)+4*sin(pi*v)*(1-u)+d
            t=68.5+2*u-2.4*sin(u*pi)+v*(28*(1-u)**2+.68)
            return Vector((x,y,t))
        for d,c in [(0,'9b4a2e'),(5,skin)]:
            grid(lambda u,v:ear(u,v,d*(1-.94*u)),21,7,c)
        for k in (0,1):
            grid(lambda u,v:ear(u,k,v*5*(1-.94*u)),18,1,skin)
            l([ear(j/20,k) for j in range(21)],[3.58*(1-j/21)**1.11 for j in range(21)],skin,8)
        l([ear(j/20,.6,-1.7) for j in range(16)],[2.5*(1-j/16) for j in range(16)],skin,7)
        b((35*s,-6,82),(8,7.5,12),skin,14,9)
        b((39*s,-12,80),(4,2,6),'8a402c',12,6)
        l([(s*37,-13,74),(s*40,-14,80),(s*36,-13,84),(s*36,-12,88)],[1.2,1.6,1.4,.4],skin,7,k=3)

    section('Goatee')
    for j in range(29):
        x=-11+j*.783
        y=-47+4*(x/10)**2
        t=102+rng.uniform(-1,4)
        l([(x,y,t),(x,y-1,t+4),(.85*x,y-1,t+9),(.79*x,y-4,t+17-abs(x)*.25)],
          [1.32,1.8,1.52,.23],rng.choice([pewter,silver,ash,'635045']),5)
    section('Swept silver hair')
    shape([(8,15,24,0,1),(15,25,38,0,2),(22,32,45,0,3),(34,39,48,0,2),(47,40,41,0,10),
        (62,42,37,0,17),(80,38,30,0,25),(107,33,21,0,32),(129,30,9,0,51),
        (148,33,8,0,65),(171,38,7,0,75),(208,35,6,0,88),(221,16,6,0,87)],ash,32,2,10)
    for s in (-1,1):
        for j in range(14):
            k=j/13
            path=[(s*(1+32*k),-44+20*k,39+29*k),(s*(6+32*k),-47+25*k,28+28*k),
                  (s*(14+25*k),-32+17*k,10+45*k),(s*(18+22*k),-2,12+45*k),
                  (s*(19+17*k),20,17+47*k),(s*(15+9*k),40,31+37*k),(s*7,57,65+6*k)]
            c=rng.choice([silver,pewter,ash,'97877d'])
            l(path,[2.1,3.2,4.2,5.1,6.2,5.4,3.6],c,7,k=3)
            l([(x+s*1.6,y-2 if y<0 else y+2,z-3) for x,y,z in path],1.03,flaxen,5,k=3)
        for j in range(12):
            q=j/11
            x=s*(2+33*q)
            path=[(x*.41,55,66),(x,53-22*q,93),(x*1.03,60-16*q,119),
                  (x*1.22,73-12*q,149),(x*1.46,87-11*q,169),(x*1.38,94-12*q,192),
                  (x*1.49,97-11*q,210),(x*1.51,99-11*q,246-24*q+9*sin(2*j))]
            l(path,[5,6.7,7,8,7.1,5,3.6,.33],rng.choice([pewter,ash,silver]),7,k=3)
            l([(a,y+5.9,z) for a,y,z in path],[1.12,1,1.65,1.2,1.24,1.3,1,.04],flaxen,5,k=3)
        for j in range(4):
            path=[(s*26,-31,39),(s*(36+j),-16,56),(s*(33+j),-20,72),
                  (s*(37+j),-16,82),(s*(32+j),-23,94+2*j)]
            l(path,[2.13,1.67,1.34,.9,.13],silver if j%2 else pewter,6,k=3)
        l([(s*28,-31,36),(s*37,-4,40),(s*35,21,48),(s*27,46,54),(s*7,58,66)],2.3,cognac,7,k=3)
    section('Hair knot and braided cord')
    for i in range(3):
        l([(12*sin(j*tau/20),61+3*i,67+7*cos(j*tau/20)) for j in range(20)],2.4,cord if i==1 else cognac,6,True)
        l([(4*sin(i*tau/3+j*.6),71+4*cos(i*tau/3+j*.6),68+2.7*j) for j in range(24)],2.55,tan if i==1 else cord,6)
    for i in range(7):
        l([(0,71,128),(6*sin(i),79+4*cos(i),142),(6*sin(i+.3),79+3*cos(i),155+4*cos(i))],
          [2.4,1.78,.11],tan if i%2 else flax,5)

    section('Neck chest and abdomen')
    body=[(93,20,19,0,4),(115,25,24,0,3),(136,26,27,0,3),(151,33,30,0,2),
          (164,61,37,0,1),(179,89,44,0,1),(191,91,49,0,1),(216,83,55,0,0),
          (237,77,57,0,-1),(251,75,56,0,0),(270,70,53,0,0),(289,65,50,0,0),
          (310,61,48,0,0),(335,60,49,0,0),(355,62,49,0,0),(371,67,53,0,1),(392,70,58,0,2)]
    def anatomy(x,y,t,a,d):
        xa=abs(x)
        def hill(u,v,w,h):return exp(-((xa-u)/w)**2-((t-v)/h)**2)
        pec=(10.8*hill(34,220,32,26)+4*hill(32,232,28,12)-3.65*hill(35,248,23,6)-
             2.6*hill(1,220,4,36))
        ab=(5.3*hill(14,266,16,13)+4.8*hill(14,287,15,12)+4.1*hill(13,309,14,14)-
            1.53*hill(1,293,2,44)-2.9*hill(0,335,4,3)+2.5*hill(23,327,18,23))
        ribs=sum(2.4*hill(50,k,21,4.35) for k in (250+.3*xa,263+.3*xa,276+.3*xa))
        neck=(3.15*hill(8+.31*(173-t),145,4,34)-3.3*hill(5,171,8,9)+
              3.4*hill(34,176-.18*xa,25,4)+3.12*hill(0,140,6,9))
        relief=(pec+ab+ribs+neck)*max(0,cos(a))**.35
        back=3.6*(hill(25,205,20,27)-hill(0,246,5,76))*max(0,-cos(a))**.32
        return x,y-relief+back,t
    torso=shape(body,skin,68,4,mod=anatomy)
    b(torso(0,335,1.32),(2.7,1.44,1.3),'874127',10,6)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' deltoid arm and forearm')
        def muscle(x,y,z,a,d):
            def mound(t,w):return exp(-((z-t)/w)**2)
            v=3.2*mound(216,32)+2.6*mound(278,32)+1.85*mound(366,38)
            return x+sin(a)*v,y-5.8*max(cos(a),0)**3*mound(260,34)+4*max(-cos(a),0)**2*mound(253,39),z
        arm=shape([(168,5,9,83*s,0),(175,14,22,87*s,1),(187,21,27,90*s,1),
               (208,23,31,91*s,0),(222,22,28,92*s,1),(238,18,25,94*s,2),
               (255,18,23,97*s,3),(270,17,22,99*s,3),(291,15,19,102*s,5),
               (308,16,18,105*s,6),(318,18,19,108*s,5),(340,20,23,114*s,3),
               (362,20,23,119*s,-1),(380,17,21,122*s,-5),(404,14,18,127*s,-12),
               (427,11,14,134*s,-18),(446,12,13,138*s,-22),(464,14,15,139*s,-24)],skin,32,2,mod=muscle)
        for j in (0,1):
            a=s*(.25+.64*j)
            l([arm(a+.18*sin(z*.06),z,.19) for z in range(347,448,6)],
                [.25+.96*sin(pi*k/17) for k in range(17)],'c77e55',5)
        section(side+' relaxed hand')
        hands(s,139,-24,452,skin)
    section('Cropped charcoal trousers')
    hips=shape([(356,56,47),(371,62,52,0,2),(397,76,62,0,2),(433,86,67,0,4),
            (472,88,67,0,5),(500,81,62,0,4),(527,58,50,0,3),(557,16,24,0,1)],stone,36,2)
    for a in (0,-.16,.16,pi):
        l([hips(a,t,1.21) for t in range(358,551,6)],1.32,charcoal)
    stitch([hips(-.1,t,1.61) for t in range(369,499,9)],cognac)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' broad trouser leg')
        pantrows=[(393,25,42,s*36,3,1),(427,37,48,41*s,7,2.1),(460,41,57,43*s,8,2.8),
            (490,45,63,s*45,6,3.5),(528,49,65,s*47,4,3.7),(560,50,63,s*51,2,3.2),
            (591,49,59,s*52,0,3.1),(612,48,54,s*52,-1,3.2),(633,50,56,s*53,-3,3.7),
            (657,55,59,s*56,-3,3.82),(673,49,55,s*57,-2,4.5),(686,55,57,s*57,2,5),
            (696,48,49,s*57,2,4.2),(703,50,50,s*57,1,5.1),(716,39,43,s*58,1,5.1),
            (723,28,30,s*58,1,2.1),(731,23,24,s*58,1,1.1)]
        def fold(x,y,t,a,d):
            k=exp(-((t-687)/96)**2)
            v=(4.5*sin(3*a-.073*t)+3.6*sin(5*a+.061*t)+2*cos(9*a-.13*t))*k
            return x+sin(a)*v,y-cos(a)*v,t+k*(6*cos(3*a+t*.064)+7*sin(2*a-t*.078))
        leg=shape(pantrows,stone,28,2,7,fold)
        ps=[leg(s*1.52,t,1.6) for t in range(415,728,8)]
        l(ps,1.23,charcoal,6)
        stitch(ps,cognac,.67)
        for a in (.73,2.11):
            l([leg(s*a,t,1.5) for t in range(433,621,9)],1.2,base,6)
        section(side+' strapped bellows pocket')
        def pkt(u,v,d=0):
            a=s*(1.32+.67*u)
            z=512+98*v+3*u
            return Vector(leg(a,z,8+d+4*sin(pi*v)+2*cos(u*pi)))
        def pgrid(fn,c):
            grid(lambda u,v:fn(2*u-1,v),18,10,c)
        pgrid(pkt,base)
        for s1 in (-1,1):
            path=[pkt(s1,j/12) for j in range(13)]
            l(path,2.25,cognac)
            grid(lambda u,v:pkt(s1,u,-16*v),13,1,charcoal)
            path=[pkt(.919*s1,j/12,1.4) for j in range(13)]
            stitch(path,twine,.74)
        for v in (0,1):
            l([pkt(j/9,v) for j in range(-9,10)],2.3,cognac)
            grid(lambda u,h:pkt(2*u-1,v,-14*h),18,1,charcoal)
        def flap(u,v):
            return pkt(u,-.033+(.38-.052*u*u)*v,3.5+3*v)
        pgrid(flap,'57483f')
        for v in (0,1):l([flap(j/9,v) for j in range(-9,10)],2.18,saddle)
        stitch([flap(j/9,.87) for j in range(-9,10)],hemp,.85)
        strap([pkt(-.07,j/10,4) for j in range(3,11)],13,5,cognac,saddle,twine,(s,0,0))
        l([flap(u,v)+Vector((5*s,0,0)) for u,v in [(-.28,.77),(.17,.77),(.17,1.13),(-.28,1.13)]],
            1.8,bronze,6,True)
        section(side+' ochre calf bindings')
        shin=shape([(712,25,27,s*58,1),(727,29,30,s*58,1),(749,27,29,s*58,2),
              (780,23,25,s*58,2),(811,16,19,s*58,1),(843,15,18,s*58,2)],hemp,24,2)
        for j in range(9):
            def turn(u,v):
                a=tau*u
                return shin(a,716+13*j+17*v+4*sin(a+.88*j),1.6*sin(pi*v)+1.4)
            grid(turn,22,4,'c6985f' if j%2 else cord,True)
            l([turn(i/26,.86) for i in range(26)],1.18,hemp,5,True)
        for k in (-1,1):
            path=[shin(k*j*tau/20,726+1.93*j,5.65+1.3*k) for j in range(54)]
            l(path,3.15,edge,7)
            l([shin(k*j*tau/20,725+1.93*j,8.48+1.3*k) for j in range(54)],1.02,welt,5)
        section(side+' ankle arch and heel')
        def foot(x,y,z):
            return Vector((s*(58+x-.21*y),y+.21*x,z))
        # The heel and the metatarsal heads share a ground plane. The arch is
        # higher on the medial side, and the Achilles tapers into the ankle.
        ankle=shape([(831,13,16,s*58,3),(851,14,16,s*58,2),(862,16,19,s*58,2),
            (873,17,21,s*58,1),(885,16,23,s*58,0),(899,17,22,s*58,1),
            (915,18,18,s*58,8),(921,16,16,s*58,9),(925,10,10,s*58,8)],skin,26,2)
        b(foot(15,1,877),(5.5,8,9),skin)
        b(foot(-14,-4,871),(5.1,7,8),skin)
        l([foot(0,16,841),foot(0,18,865),foot(0,21,882),foot(0,23,904)],[2.5,3.1,4.2,4],skin,7,k=3)
        rows=[(-95,8,909,922,0),(-90,19,902,925,-3),(-82,26,899,926,-2),
              (-68,27,895,925,-1),(-53,24,889,922,1),(-35,20,882,917,2),
              (-20,18,874,919,2),(-6,17,871,923,1),(9,18,878,926,0),
              (21,16,887,924,0),(27,11,896,920,0),(31,2,905,912,0)]
        footdata=profile([(i,w,y,top,bot,x) for i,(y,w,top,bot,x) in enumerate(rows)])
        def arch(u,v):
            a=tau*u
            w,y,top,bot,x=footdata(v*(len(rows)-1))
            ceiling=bot-(bot-top)*.47
            z=ceiling-(bot-top)*(.53 if cos(a)>0 else .47)*copysign(abs(cos(a))**.61,cos(a))
            z-=max(0,-sin(a))**2*6*exp(-((y+33)/16)**2)
            return foot(x+w*sin(a),y,min(z,926))
        grid(arch,28,26,skin,True,True)
        section(side+' five toes and nails')
        for j,(x,y,r) in enumerate([(-17,-113,8.6),(-3.2,-114,6.6),
                                              (7.4,-108,5.7),(16,-101,5.18),(23,-92,4.9)]):
            toe_base=-83+j*1.35
            def toe(u,v):
                d=tau*u
                w=r*(.89+.15*cos(v*tau)+.11*sin(v*pi))*min(1.0,((1-v)*5)**.43+.06)
                yy=toe_base+(y-toe_base)*v
                tx=x*(.83+.18*v)
                top=926-r*1.87-3*sin(pi*v)
                z=top+(926-top)*.5*(1-cos(d)*min(1.0,((1-v)*5)**.43+.06))
                return foot(tx+w*sin(d),yy,z)
            grid(toe,15,12,skin,True,True)
            b(foot(x,y+5,926-r*1.9-2.27),(r*.61,4.62 if j==0 else 3.47,1.65),'e49e78',11,6,(0,0,.2*s))
            l([foot(x*.93,-84,900+abs(j-2)*1.8),foot(x*.58,-56,890+abs(j-2)*1.8),
               foot(x*.35,-31,881+abs(j-2)*1.5),foot(x*.32,-16,862+abs(j-2))],[1,1.4,1.23,.56],skin,6,k=3)

    # Each sleeveless front is a separate double-faced panel, open over
    # the ribs and drawn into gathers only at the lower reed fastening.
    def cloth(s,u,t,d=0,rear=False):
        v=max(0,min(1,(t-300)/61))
        bottom=max(0,min(1,(t-360)/106))
        folds=(2.6+2.2*sin(v*pi))*sin(u*6*pi+.016*t)+1.2*sin(u*13*pi-.02*t)
        r=9.9+d+folds*(.46+.33*sin(u*pi))+sin(v*pi)*4
        if t<360:
            # Angular limits trace the armhole and the opening at the ribs.
            ends=profile([(172,.46,1.12),(192,.48,.92),(237,.46,.859),
                (272,.45,.932),(293,.41,1.05),(302,.388,1.21),(307,.364,1.571),
                (327,.34,1.576),(344,.27,1.572),(360,.13,1.575)])
            inner,outer=ends(t)[:2]
            back_gap=.43*max(0,(205-t)/33)**1.35
            a=s*((pi-back_gap-(outer-back_gap)*u) if rear else inner+(outer-inner)*u)
            p=Vector(torso(a,t,r))
            if t<185:p.z-=max(0,(185-t)/13)*10*(1-u)
            return p
        w,h,y=profile([(360,69,57,0),(375,76,63,1),(405,86,72,3),
                         (430,93,78,6),(466,95,80,7)])(t)[:3]
        gap=.13+.63*bottom**.77
        if rear: a=s*(pi-(pi/2-.382*bottom)*u-.382*bottom)
        else:a=s*(gap+(pi/2-gap)*u)
        r+=2*bottom*sin(16*u+1.6*t/100)
        return Vector(((w+r-6)*sin(a),y-(h+r-6)*cos(a),t))
    def vest(s,u,v,d=0,rear=False):
        t=172+(294-36*u)*v
        return cloth(s,u,t,d,rear)
    for s,side in [(-1,'Right'),(1,'Left')]:
        for rear in (False,True):
            section(side+(' back waistcoat' if rear else ' front waistcoat'))
            def page(u,v,d=0):return vest(s,u,v,d,rear)
            grid(page,24,38,red)
            grid(lambda u,v:page(u,v,-3.3),16,26,under)
            for k in (0,1):
                for f in [lambda q,d:page(k,q,d),lambda q,d:page(q,k,d)]:
                    grid(lambda u,v:f(u,-3.3*v),34,1,edge)
                    l([f(i/34,-.6) for i in range(35)],2.8,edge,6)
            for k in (.055,.946):
                path=[page(k,i/37,1.1) for i in range(38)]
                stitch(path,flax,.92,9)
            # Raised warp on the reed fabric, with an occasional pale pick.
            for k in range(1,8):
                path=[page(k/8,i/27,.64) for i in range(28)]
                l(path,.81,welt if k%2 else edge,4)
                for j in range(3):
                    a=rng.uniform(.09,.95)
                    l([page(k/8,a,.97),page(k/8,a+.013,1.3)],.89,hemp,4)
            for j in range(14):
                u=(j+.5)/14
                l([page(u,1,1.71),page(u+.012,.975,1.07)],1.26,cord,5)
        section(side+' shoulder seam and armhole')
        def bridge(u,v,d=0):
            p=vest(s,u,0,d)
            q=vest(s,u,0,d,True)
            h=p.lerp(q,v)
            h.z-=(11+4*(1-u))*sin(pi*v)+d*sin(pi*v)
            h.x+=s*sin(pi*v)*(3-1.6*u)
            return h
        grid(bridge,16,12,red)
        grid(lambda u,v:bridge(u,v,-2.5),12,8,under)
        for k in (0,1):
            l([bridge(k,i/14) for i in range(15)],3.24,edge)
            stitch([bridge(.05+.9*k,i/14,1.4) for i in range(15)],flax)
        # Tracing the low armhole leaves a continuous curved hem below the arm.
        a=cloth(s,1,305)
        q=cloth(s,1,305,0,True)
        l([a,(s*73,0,307),q],2.65,edge,6,k=3)
    section('Pale Y trim')
    def rearband(s,t,d=0):
        return cloth(s,max(0,(260-t)/88)*.76,t,d+3,True)
    for s in (-1,1):
        ps=[rearband(s,t,5) for t in range(172,261,4)]
        strap(ps,16.9,5,cord,highlight,flax,(0,1,0))
        for t in range(176,256,7):
            p=rearband(s,t,8)
            l([p+Vector((s*-6,0,-1)),p+Vector((0,.7,1)),p+Vector((s*6,1,6))],.97,cream,4)
    ps=[cloth(1,0,t,5,True) for t in range(258,359,4)]
    strap(ps,17.4,6,cord,flax,highlight,(0,1,0))
    for j in range(13):
        p=cloth(1,0,264+7*j,8.5,True)
        l([p+Vector((-8,0,-3)),p+Vector((0,1,1)),p+Vector((8,0,-3))],1.22,flax,5)

    section('Lake stone and braided necklace')
    for s in (-1,1):
        pts=[(0,-62,200),(s*11,-57,189),(s*23,-46,172),(s*29,-34,156),
            (s*31,-15,144),(s*30,11,136),(s*17,29,133),(0,35,135)]
        l(pts,2.4,cognac,7,k=4)
        l([(x+s*1.6,y-1.6,z) for x,y,z in pts],1.12,twine,5,k=4)
    for j in range(3):
        ring(xyz((0,-63,199+j*3)),5.4*U,3.8*U,1.53*U,bronze,16)
    b((0,-67.25,214),(9.1,6.6,9.3),mat('River nephrite','6a775b',.19,.25),21,12)
    b((-2,-73.25,211),1.38,cream,9,5)

    section('Reed waist sash')
    for k in (-1,0,1):
        pts=[]
        for i in range(54):
            a=tau*i/54
            pts.append((74*sin(a),-62*cos(a),357+5*k+9*cos(a*2+1.4*k)))
        l(pts,4.52,cord if k!=0 else tan,8,True)
        l([(1.056*x,1.065*y,z-1) for x,y,z in pts],1.19,flax,5,True)
    def twist(ps,r,c):
        # Three strands twist about the same centre line.
        pts=list(map(Vector,ps))
        tr=[[],[],[]]
        length=0
        for i,p in enumerate(pts):
            if i:length+=(p-pts[i-1]).length
            d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
            u=d.cross(Vector((0,-1,0))).normalized()
            v=u.cross(d)
            for j in range(3):
                w=length*.22+j*tau/3
                tr[j].append(p+r*.51*(u*cos(w)+v*sin(w)))
        for j in range(3):l(tr[j],r*.59,c[j],6)
    section('Front waist knot and tassels')
    strands=(tan,cord,flax)
    for s in (-1,1):
        l([(s*35,-54,357),(s*22,-63,361),(s*11,-68,365),(0,-70,365)],4.55,cord,7,k=3)
        path=[(s*12+10*sin(t*tau),-73+3*sin(pi*t),379+15*cos(t*tau)+6*sin(t*tau)*s) for t in [i/27 for i in range(28)]]
        twist(path,3.9,strands)
        length=88+22*s
        ps=[(s*(4+4*i/28+sin(i*.28)*2),-74-4*min(1,i/13),369+i*length/28) for i in range(29)]
        twist(ps,4.7,strands)
        x,y,z=ps[-1]
        for j in (-1,0,1):ring(xyz((x,y,z+j*3.1)),5.5*U,5.5*U,1.73*U,tan if j else cord,16)
        for j in range(13):
            a=tau*j/13
            l([(x+3*cos(a),y+3*sin(a),z),(x+6*cos(a),y+6*sin(a),z+18),
               (x+8*cos(a+.19),y+8*sin(a+.19),z+40+1.97*cos(4*a))],
               [1.5,1.77,1.5],strands[j%3],5,k=2)
    for i in range(3):
        l([(-8+5*i,-69,358),(-5+5*i,-78,361),(-1+5*i,-79,366),(2+5*i,-72,372)],
          [4.1,4,3.8,3.4],strands[i],7,k=3)
    section('Left hip rope coil')
    def hipline(a):
        return (66+16*sin(a)+3*cos(a),-69+11*sin(a)+5*cos(a),457-47*cos(a))
    twist([hipline(i*tau/84) for i in range(85)],5.4,strands)
    for j in (-1,0,1):
        l([(67+j*3,-39,398),(67+j*3,-61,402),(67+j*3,-70,413),(67+j*3,-63,423)],2.12,tan,6,k=3)
