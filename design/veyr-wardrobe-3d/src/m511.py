"""511 · In the Anchor Workshop. Split harness, high knot and layered tool cases."""
from form import *

U = 1.805/916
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
        return (s*(x+.72*u-.69*w+3*sin(v*.05)),y+.69*u+.72*w-.11*v,t+v)
    b(hand(0,22), (18.6,12.4,28),skin,14,9,(-.08,0,s*.77))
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
    rng=random.Random(511)
    freckle=mat('Oxide flecks','874227',.01,.67)
    skin=mat('Burnished copper skin','b36842',.0,.56)
    copper='be721f'; orange='e79c35'; braid='8f4317'; silk='ffbc68'; seam='a75d21'
    base='75604e'; stone='8b7560'; charcoal='453932'; knee='785139'; dark='362422'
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
    def portrait():
        def off(p): return (p[0]*1.012,p[1]*.966,p[2]-16)
        def b0(p,r,*args): b(off(p),r,*args)
        def l0(ps,r,*args): l([off(q) for q in ps],r,*args)
        def grid0(fn,*args): grid(lambda u,v:off(fn(u,v)),*args)
        # Shorter face and wider jaw, on the same anatomical datum as 311.
        section('Neck and face')
        shape([(98,27,25,0,4),(125,25,26,0,2),(138,24,24,0,1),(154,25,23,0,0),(176,30,31,0,0),(187,39,33,0,0)],skin,26,mod=lambda x,y,z,a,d:off((x,y,z)))
        face_rows=[(30,18,27,0,2),(39,29,41,0,2),(52,38,47,0,1),(67,42,49,0,0),
             (78,42,50,0,-1),(86,41.5,50,0,-1),(94,41,50,0,-1),
             (101,40.5,49,0,-2),(108,39,48,0,-3),(115,36.5,47,0,-4),
             (122,35,43,0,-7),(130,31,37,0,-12),(136,23.5,30,0,-18),
             (140,16,22,0,-23),(142,9,10,0,-29),(142.7,1,3,0,-28)]
        def sculpture(x,y,z,a,d):
            X=abs(x)
            def hill(u,v,w,h):
                return exp(-((X-u)/w)**2-((z-v)/h)**2)
            relief=(4*hill(19,80,14,5)-2.9*hill(17,89,10,6)+
                    5.65*hill(24,100,11,8)+1.7*hill(19,108,9,7)+
                    7*hill(0,95,5.9,14)+8.84*hill(0,103,6.5,5.3)+
                    9*hill(7,104,4.4,3.4)+1.45*hill(0,106,2,4)+
                    2*hill(6,114,10,4)+2.36*hill(0,120,14,5)+
                    2.45*hill(0,133,12,6)+.45*hill(1.7,111,1.5,4)-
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
        lip=mat('Vermilion','7c332a',0,.47)
        lower=mat('Soft coral','ae5643',0,.43)
        cocoa=mat('Coffee','321c18',0,.53)
        iris=mat('Hazel','6d361a',0,.42)
        pupil=mat('Darkest brown','1e1411',0,.47)
        white=mat('Pearl','f4dfc4',0,.28)
        freckle=mat('Oxide flecks','874227',.01,.67)
        for s in (-1,1):
            b0((41*s,-1,97),(9.5,7.8,14),skin,13,9,(.14,0,.4*s))
            b0((44*s,-6,97),(5,3.5,9),ear,10,6,(.09,0,.43*s))
            l0([(s*(41+6*sin(i*.3)),-9,97+9*cos(i*.3)) for i in range(14)],1.8,skin,6)
            b0((42*s,-7,109),2.4,skin,9,6)
            l0([face(x*s,z,d) for x,z,d in [(3.2,106.2,1),(5,105.5,1.65),(7,105.5,1.23),(8.15,106.5,.51)]],
              [.24,.76,.81,.21],cocoa,6,False,2)
        section('Dark amber eyes and freckles')
        for s in (-1,1):
            def brow(x,z,d): return face(x*s,z,d)
            l0([brow(x,z,1.05) for x,z in [(6.5,81.6),(10,79.7),(16,76.8),(21.5,76.4),(26.5,78.5),(30,81)]],
              [1.25,2.65,3,2.5,1.25,.25],cocoa,8,False,3)
            def lens(u,v,d=0):
                w=sin(u*pi)**.77
                x=7+21*u
                z=91.6-2.6*u+(v-.57)*7.4*w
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
            for i in range(29):
                x=rng.uniform(10,36)
                z=rng.uniform(96,107)-.024*(x-24)**2
                if i>=19: x,z=rng.uniform(22,34),rng.uniform(54,77)
                b0(brow(x,z,.58),rng.uniform(.43,1.17),freckle,6,3)
        section('Mouth')
        def lips(u,v,top):
            x=(u-.5)*34
            n=abs(x/17)
            z=118-1.6*n**2
            w=(sin(pi*u))**.76
            dz=-(3.2+1.17*exp(-((n-.30)/.17)**2)) if top else 4.55
            return face(x,z+dz*v*w,.61+w*(1.55*sin(v*pi)+1.98*(1-v)))
        for top in (True,False): grid0(lambda u,v:lips(u,v,top),24,5,lip if top else lower)
        l0([lips(i/22,0,True) for i in range(23)],[.21+.53*sin(pi*i/22) for i in range(23)],cocoa,6)
        for s in (-1,1):
            l0([face(x*s,z,.6) for x,z in [(12.5,117),(15.75,114.3),(17.36,114.64)]],[.22,.75,.19],lid,6,False,3)
    portrait()
    section('Coal black curls')
    coal=mat('Black curls','251a1a',0,.66)
    warmth=mat('Brown undercurl','412822',0,.64)
    highlight=mat('Burnished ends','694534',0,.5)
    b((0,18,55),(50,48,52),coal,24,17)
    b((0,30,87),(40,32,36),coal,20,14)
    b((0,-4,36),(38,42,19),warmth,19,10)
    def curl(p,n,r,phase):
        axis=Vector(n).normalized()
        u=axis.orthogonal().normalized()
        v=axis.cross(u)
        a=[];rr=[]
        for i in range(14):
            t=i/13
            q=t*2.7*pi+phase
            a.append(Vector(p)+r*(sin(q)*u+cos(q)*v)*(1-.68*t)+axis*r*(.88*sin(t*pi*.56)))
            rr.append(r*(.56-.24*t-.24*t**4))
        l(a,rr,warmth if phase>4 else coal,6)
        l([x+axis*h*.94 for x,h in zip(a,rr)],[.15*x for x in rr],highlight if phase>4 else warmth,4)
    for i in range(6):
        a=.26+.47*i
        for j in range(12):
            q=tau*(j+.46*i)/12
            if cos(q)>.38 and i>1 or cos(q)>.66 and i>0:continue
            v=Vector((sin(a)*sin(q),-sin(a)*cos(q),-cos(a)))
            p=(v.x*46,18+v.y*45,64+v.z*43)
            curl(p,v,rng.uniform(9,14),rng.random()*tau)
    for s,side in ((-1,'Right'),(1,'Left')):
        for j in range(3):
            p=[(s*x,y+j*8,z-5*j) for x,y,z in [(0,-36,27),(10,-44,23),(26,-37,28),(34,-30,42),(40,-19,54),(37,-24,67),(41,-18,76)]]
            l(p,[4,8,7.3,7,5,3.8,.4],coal if j%2==0 else warmth,8,False,4)
        l([(s*x,y,z) for x,y,z in [(2,-31,22),(10,-44,24),(20,-44,35),(16,-49,46),(11,-48,42)]],
          [6,5.1,3.55,2.4,.22],coal,8,False,4)
        l([(s*x,y,z) for x,y,z in [(35,-22,62),(38,-23,76),(32,-30,83),(33,-32,88)]],
          [5.4,4,2.3,.25],warmth,7,False,4)
        section(side+' rolled horn')
        # The base sits above the temple. The lower end turns forwards clear of the ear.
        horn=profile([(0,28,-19,43),(.12,47,-15,35),(.25,65,-3,40),(.41,78,15,54),
                (.55,80,27,71),(.68,75,27,87),(.8,64,16,97),(.92,54,1,93),(1,51,-8,81)])
        keratin=mat('Smoked horn','624235',.05,.44)
        annulus=mat('Growth rings','382521',.08,.54)
        worn=mat('Polished high points','966e51',.09,.42)
        def centre(t):
            x,y,z,*_=horn(t)
            return Vector((s*x,y,z))
        def axis(t):
            return (centre(t+.003)-centre(t-.003)).normalized()
        def flank(t,a,d=0):
            vec=axis(t)
            u=vec.cross(Vector((.38*s,-1,.09))).normalized();v=vec.cross(u)
            w=(20.5*(1-t**1.49)**.78+.36)*(1+.035*sin(4*a+t*3)+.053*cos(tau*14*t+1.6))
            return centre(t)+(u*sin(a)+v*cos(a))*(w+d)
        grid(lambda a,t:flank(t,a*tau),18,59,keratin,True,True)
        for k in range(14):
            t=(k+.39)/14
            f=(1-t*.61)
            l([flank(t+.006*sin(3*a),a,.12) for a in [i*tau/16 for i in range(16)]],1.66*f,annulus,5,True)
            l([flank(t+.012+.006*sin(3*a),a,.13) for a in [i*tau/16 for i in range(16)]],1.1*f,worn,5,True)
        for j in range(4):
            l([flank(t,j*pi*.5+.52*t,.12) for t in (i/40 for i in range(40))],.53,cognac,5)
        section('Coal black curls')

    section('Broad torso')
    body=[(112,25,24,0,2),(135,27,26,0,2),(149,31,31,0,1),(157,53,36,0,1),
          (164,69,42,0,1),(174,90,52,0,0),(190,92,55,0,0),(208,87,59,0,-1),
          (224,85,62,0,-2),(240,82,65,0,-1),(255,80,63,0,-1),(269,76,58,0,-2),
          (279,76,56,0,-1),(296,73,53,0,0),(318,67,51,0,0),(330,70,53,0,0),
          (349,76,59,0,1),(359,76,62,0,3),(387,77,65,0,5)]
    def anatomy(x,y,t,a,d):
        xa=abs(x)
        def hill(u,v,w,h):return exp(-((xa-u)/w)**2-((t-v)/h)**2)
        relief=(31*hill(37,232,32,33)+8*hill(36,240,23,23)+
                3*hill(18,307,18,29)+3.6*hill(19,333,17,14)-2.5*hill(0,344,3,5)+
                3.2*hill(36,169,22,4)-3*hill(3,167,6,12))*max(0,cos(a))**.35
        return x,y-relief,t
    torso=shape(body,skin,64,2,mod=anatomy)
    b((0,-56,344),(2,1.22,2.9),'8b4530',11,6)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' arm')
        def muscle(x,y,z,a,d):
            h=exp(-((z-270)/65)**2)
            return (x+s*3.4*sin(a*s)*h,y-5.8*max(cos(a),0)**3*h,z)
        arm=shape([(168,5,9,79*s,0),(175,20,27,85*s,1),(187,30,37,88*s,1),
               (208,37,40,90*s,0),(222,38,38,91*s,1),(238,33,33,94*s,2),
               (255,31,32,100*s,3),(270,30,31,104*s,3),(291,27,27,108*s,5),
               (308,22,23,114*s,5),(318,22,23,118*s,6),(340,27,30,130*s,3),
               (362,26,28,140*s,-1),(380,24,26,149*s,-5),(404,19,21,159*s,-12),
               (427,15,17,171*s,-18),(446,14,14,176*s,-23),(463,16,15,176*s,-23)],skin,36,2,mod=muscle)
        for j in range(91):
            z=rng.uniform(179,231) if j<73 else rng.uniform(242,401)
            b(arm(s*rng.uniform(-.35,pi+.45),z,.09),rng.uniform(.37,1.42),freckle if j%3 else 'cc8b61',5,3)
        section(side+' workshop hand')
        hands(s,176,-23,453,skin)
        for j in range(24):
            b(torso(s*rng.uniform(.03,.44),rng.uniform(166,198),.12),rng.uniform(.3,1.19),freckle,5,3)

    section('Ochre work blouse')
    line=profile([(147,.98,1.54),(162,.86,1.35),(178,.58,.95),(202,.43,.98),
          (226,.32,1.15),(250,.16,1.59),(266,.005,1.73),(281,-.02,1.64),(304,.23,1.55)])
    for s in (-1,1):
        def front(u,v,add=0):
            t=147+v*157
            lo,hi,*_=line(t); a=lo+u*(hi-lo)
            pleat=(1.4+1.6*sin(pi*u))*sin(13*u+.13*t)*exp(-((t-268)/29)**2)
            x,y,z=torso(s*a,t)
            h=4.2+pleat+add
            return (x+s*h*sin(a),y-h*cos(a)-1.4,z-25*max(0,(v-.83)/.17)**2*(1-u))
        grid(front,22,39,copper)
        for u in (0,1):
            l([front(u,i/37,.7) for i in range(38)],2.1,braid,7)
            l([front(.055 if not u else .945,i/37,.85) for i in range(38)],.92,orange,6)
        for v in (0,1): l([front(i/18,v,1) for i in range(19)],1.9,seam,7)
        for k in range(4):
            ps=[front(i/17,.81+(i/17-.1)*(k-1.2)*.083,1.05) for i in range(18)]
            l(ps,[.4+1.77*sin(i*pi/17) for i in range(18)],seam if k%2 else orange,6)
        def back(u,v,add=0):
            t=147+v*153
            a=pi-u*(1.55-.61*exp(-((t-179)/43)**2))
            if t<169:a-=u*(169-t)*.033
            x,y,z=torso(s*a,t)
            h=3.8+add+1.5*sin(14*u+.17*t)*exp(-((t-275)/15)**2)
            return (x+s*h*sin(a),y-h*cos(a),z-14*v**5*(1-u))
        grid(back,18,32,copper)
        l([back(1,i/32,1) for i in range(33)],2.1,braid,7)
        for v in (0,1): l([back(i/18,v,1) for i in range(19)],1.9,seam,7)
        strap([(s*47,-38,179),(s*41,-27,160),(s*32,-13,149),(s*31,0,145),(s*35,14,150),(s*46,29,164),(s*51,34,179)],
              21,4,copper,seam,orange,(0,0,-1))
        def collar(u,v):
            top=Vector((29,-13,142)).lerp(Vector((33,-46,173)),v)
            outer=Vector((43,-16,151)).lerp(Vector((69,-48,172)),v)
            p=top.lerp(outer,u)
            return (s*p.x,p.y-4*sin(pi*u),p.z+u*5*sin(v*pi))
        grid(collar,8,11,copper)
        for q in (0,1):l([collar(q,i/11) for i in range(12)],1.95,orange)
        l([collar(i/10,1) for i in range(11)],2,seam)
    for s in (-1,1):
        p=[(s*x,d,t) for x,d,t in [(64,-10,165),(70,13,168),(69,29,174),(70,42,190),(74,44,218),(79,37,254),(77,24,269)]]
        strap(p,12,5,leather,cognac,saddle,(s,0,0))
    section('Brass ring harness')
    for s in (-1,1):
        strap([(s*x,y,t) for x,y,t in [(15,-85,226),(32,-81,206),(51,-56,184),
              (64,-43,171),(66,-15,163),(64,3,161),(62,29,171),(47,50,184),(28,61,208),(12,65,222)]],
              14,4,leather,dark,saddle,(0,0,-1))
        strap([(s*x,y,z) for x,y,z in [(66,-10,165),(70,-42,182),(75,-52,212),(82,-47,245),(80,-36,265)]],12,5,leather,dark,cognac,(s,0,0))
        for y in (-1,1):
            for d in (0,1):pin((s*(16+14*d),y*(86-8*d if y<0 else 66-3*d),219-15*d),2.6,bronze)
    for y,z in [(-90,231),(67,229),(-69,356),(62,332)]:
        l([(14*sin(i*tau/32),y,z+14*cos(i*tau/32)) for i in range(32)],2.95,bronze,8,True)
    strap([(0,67,241),(0,68,256),(0,60,290),(0,56,314),(0,60,323)],15,5,leather,dark,saddle,(0,1,0))
    strap([(0,62,343),(0,69,363)],15,5,leather,dark,saddle,(0,1,0))
    strap([(0,-90,243),(0,-86,258),(0,-65,287),(0,-56,321),(0,-62,346)],15,5,leather,dark,saddle)
    strap([(0,-68,369),(0,-74,381)],14,5,leather,dark,saddle)
    for z,y in [(250,-90),(333,-61),(259,70),(316,59)]:pin((0,y,z),2.94,bronze)

    section('Tied blouse ends')
    b((0,-84,273),(12,12,10),seam,15,9)
    b((0,-91,274),(6,7,10),orange,14,9,(0,.28,0))
    for s in (-1,1):
        def tie(u,v):
            w=8*sin(pi*v)**.57+3*(1-v)
            return (s*(4+14*v+w*(u*2-1)),-85+13*v-4*sin(v*6+u*2),275+31*v-7*sin(pi*v)*u)
        grid(tie,7,15,copper)
        for u in (0,1): l([tie(u,i/12) for i in range(13)],1.15,seam,5)
        l([tie(.48,i/12) for i in range(13)],.85,orange,5)

    section('Work trousers and fly')
    hips=shape([(337,77,62,0,2),(351,82,65,0,3),(373,91,73,0,5),(399,98,78,0,8),
        (431,106,82,0,11),(461,107,84,0,12),(484,95,78,0,10),(508,67,61,0,7),
        (523,30,31,0,4),(527,18,19,0,4)],base,48,2,
        mod=lambda x,y,t,a,d:(x,y,t+(28*max(0,cos(a))**3+6*max(0,sin(a)**2))*max(0,(411-t)/74)))
    for a in (0,-.16,.16,pi):
        l([hips(a,t,1.21) for t in range(354,501,6)],1.82,charcoal)
    stitch([hips(-.1,t,1.61) for t in range(369,499,9)],lace)
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' voluminous trouser leg')
        pantrows=[(393,35,49,s*45,3,1),(427,47,63,46*s,8,2.1),(460,52,70,48*s,9,3.8),
            (490,54,75,s*51,6,3.5),(528,56,76,s*54,4,3.7),(560,59,76,s*59,2,3.2),
            (591,62,68,s*63,0,2.8),(612,65,72,s*66,-1,3.2),(633,57,65,s*65,-3,4.7),
            (657,62,66,s*70,-3,4.2),(683,54,58,s*70,-2,4.5),(703,62,66,s*78,2,6),
            (722,58,66,s*78,2,5.5),(740,58,58,s*78,1,7.1),(759,53,52,s*78,1,6.1),
            (767,43,43,s*77,1,5),(780,26,30,s*76,1,3.8),(802,20,24,s*76,1,1.1)]
        def fold(x,y,t,a,d):
            k=exp(-((t-709)/96)**2)
            v=(4.5*sin(3*a-.073*t)+3.6*sin(5*a+.061*t)+2*cos(9*a-.13*t))*k
            return x+sin(a)*v,y-cos(a)*v,t+k*(6*cos(3*a+t*.064)+7*sin(2*a-t*.078))
        leg=shape(pantrows,stone,32,2,7,fold)
        ps=[leg(s*1.52,t,1.6) for t in range(415,780,8)]
        l(ps,1.23,charcoal,6)
        stitch(ps,cognac,.67)
        for a in (.73,2.11):
            l([leg(s*a,t,1.5) for t in range(433,621,9)],1.2,base,6)
        section(side+' knee shell')
        def panel(u,v,d=0):
            return (s*(69+u*(31-4*v**6)+2*v),-86+8*u*u+12*v*v-d,660+v*(39-4*u**6)-1.4*u)
        grid(lambda u,v:panel(u*2-1,v*2-1),12,12,knee)
        for k in (-1,1):
            grid(lambda u,v:panel(k,2*u-1,-31*v),14,2,cognac)
            grid(lambda u,v:panel(2*u-1,k,-31*v),14,2,cognac)
            l([panel(k,j/8) for j in range(-8,9)],2.5,dark)
            l([panel(j/8,k) for j in range(-8,9)],2.5,dark)
            for i in (-1,1):pin(panel(i*.76,k*.76,2),4.3,bronze)
        section(side+' crossed puttees')
        shin=shape([(772,31,33,s*76,1),(784,30,31,s*76,2),(808,25,26,s*76,3),
              (832,21,24,s*76,3),(851,24,24,s*76,1)],saddle,24)
        for k in range(6):
            def turn(u,v):
                a=tau*u
                return shin(a,773+10*k+13*v+5*sin(a+.88*k),1.6*sin(pi*v)+1)
            grid(turn,24,4,'aa7953' if k%2 else saddle,True)
            l([turn(i/28,.87) for i in range(28)],1.08,cognac,5,True)
        for k in (-1,1):
            l([shin(k*j*tau/15,780+1.23*j,3.4) for j in range(45)],1.85,lace,5)
        section(side+' laced boot')
        bootrows=[(828,27,29,s*76,1,.65),(836,28,30,s*76,0,.9),(849,24,27,s*76,0,1.3),
                 (861,26,27,s*76,-2,1.4),(876,25,27,s*76,-4,1.4),(889,27,33,s*76,-3,1)]
        boot=shape(bootrows,leather,28,2,6)
        for z,r,c in [(828,2.5,cognac),(834,1.4,dark),(864,1.3,cognac)]:loop(boot,z,r,c,1,30)
        def foot(x,y,z):return (s*(76+x-.137*y),y+.137*x,z)
        rows=[(-103,3,904,913,925),(-100,15,897,912,925),(-94,23,890,912,925),(-84,27,885,911,925),
             (-62,29,884,911,925),(-45,27,877,909,922),(-29,25,864,904,916),(-18,24,863,902,913),
             (0,24,871,904,916),(18,24,878,906,917),(26,16,886,907,917),(29,5,893,908,918)]
        def sole(y,w,t,m,h):
            return [foot(x*w,y,z) for x,z in [(-1,m),(-1.04,h-3),(-1,h),(1,h),(1.04,h-3),(1,m)]]
        for j in range(len(rows)-1):
            q=[sole(*row) for row in rows[j:j+2]]
            skinmesh(q[0]+q[1],[(k,(k+1)%6,(k+1)%6+6,k+6) for k in range(6)]+([(5,4,3,2,1,0)] if j==0 else [])+([(6,7,8,9,10,11)] if j==len(rows)-2 else []),soles)
        for j in (-1,1):
            ps=[foot(j*w,y,m+1) for y,w,t,m,h in rows]
            l(ps,2.2,saddle,6,False,2)
            stitch(ps,lace,.73)
        for y,w in [(-4,22),(10,22),(19,20)]:
            box(xyz(foot(0,y,916)),(w*U*2,15*U,20*U),leather,U*2,(0,0,s*.117))
        def upper(u,v):
            j=min(len(rows)-2,int(v*(len(rows)-1)))
            g=v*(len(rows)-1)-j
            y,w,t,m,h=[a+(bp-a)*g for a,bp in zip(rows[j],rows[j+1])]
            a=tau*u
            return foot(w*sin(a),y,m-(m-t)*max(0,cos(a))**.81+min(0,cos(a))*2)
        grid(upper,26,22,leather,True,True)
        for k in (-1,1):
            ps=[foot(x*k,y,z) for x,y,z in [(21,18,899),(23,11,890),(24,-6,878),(22,-22,886),(25,-30,901)]]
            l(ps,1.1,cognac,6,False,3)
        for v in (.35,.46):
            l([upper((i/24-.5)*.49,v) for i in range(25)],1.23,cognac,6)
        def holes(i,d):
            return foot(12*d,-66+8*i,885-i*7)
        for i in range(6):
            for d in (-1,1):
                b(holes(i,d),3.7,bronze,9,5)
                if i<5:l([holes(i,d),foot(d*4,-65+8*i,877-i*7),holes(i+1,-d)],1.49,lace)
        for d in (-1,1):
            l([holes(5,d),foot(4*d,-33,847),foot(1*d,-35,860),foot(12*d,-37,867),foot(15*d,-37,855),holes(5,d)],
                 1.48,saddle,6,False,3)

    section('Broad utility belt')
    def belt(a,t):
        return hips(a,342+24*t,9)
    grid(lambda u,v:belt(u*tau,v),64,4,leather,True)
    for k in (0,1): l([belt(a*tau/56,k) for a in range(56)],1.65,saddle,7,True)
    l([(16*sin(i*tau/24),-79,378+14*cos(i*tau/24)) for i in range(24)],3.3,bronze,7,True)
    for a in (-2.85,-1.89,-1.13,-.54,.54,1.13,1.89,2.85):
        strap([hips(a,t,11) for t in (337,345,359,368,374)],10,6,cognac,saddle,None,(sin(a),-cos(a),0))
        b(hips(a,366,15),2.3,gold,9,5)
    for j in range(14):
        b(belt(j*tau/14,.56),2.35,gold,8,5)

    def case(s,x,y,t,w,h,ang,c,flap,lined=False):
        # The pouch seams follow a local tangent plane. A full box gusset
        # keeps its mouth proud of the cloth in the side elevation.
        p=Vector((s*x,y,t))
        u=Vector((s*cos(ang),sin(ang),0))
        n=Vector((s*sin(ang),-cos(ang),0))
        v=Vector((0,0,1))
        def local(a,z,d=0):return p+u*a*w*.5+v*z*h*.5+n*d
        def body(a,b):
            return local(a,b,13+3*(1-a*a)*(1-b*b))
        box(xyz(p-n*3),(w*U,35*U,h*U),c,7*U,(0,0,s*ang))
        grid(lambda a,b:body(a*2-1,b*2-1),6,6,c)
        for k in (-1,1):
            l([body(k*.95,j/8) for j in range(-7,8)],1.9,cognac)
            stitch([local(k*.88,j/7,14.4) for j in range(-6,7)],lace,.65)
            l([body(j/8,k*.94) for j in range(-7,8)],1.65,cognac)
        def lip(a,z):
            return local(a,-1+z*(.52+.18*cos(a*pi*.5)),17+2.7*sin(z*pi))
        grid(lambda a,z:lip(a*2-1,z),12,5,flap)
        edge=[lip(j/8,1) for j in range(-8,9)]
        l(edge,2.22,leather)
        stitch([lip(j/8,.78) for j in range(-8,9)],lace,.7)
        b(local(0,-.48,20.2),3.95,bronze,10,6)
        for k in (-1,1):
            b(local(.77*k,.79,15.2),2.43,gold,8,5)
            if lined:l([local(.55*k,j/10,16) for j in range(-3,10)],1.68,cognac)
        return local
    for s,side in [(-1,'Right'),(1,'Left')]:
        section(side+' thigh bellows pocket')
        case(s,113,-15,554,84,105,1.18,'8b7056','#a58660',True)
        case(s,111,-21,493,67,38,1.26,stone,'9d7955')
        section(side+' belt cases')
        case(s,64,78,413,63,74,2.76,cognac,saddle)
        case(s,101,39,425,57,67,2.03,leather,cognac)
        for a in (.94,1.98,2.65):
            # Two short keepers carry the lower cases under the main belt.
            strap([hips(s*a,t,d) for t,d in [(348,12),(361,12),(378,11),(400,8),(428,6)]],
                  11,6,leather,cognac,saddle,(s*sin(a),-cos(a),0))
            b(hips(s*a,364,14),3,bronze,8,5)
        if s<0:
            case(s,93,-45,433,59,72,1.02,leather,cognac)
            strap([(s*58,-69,381),(s*67,-74,402),(s*69,-74,434),(s*69,-71,452)],12,5,cognac,saddle,lace)
        else:
            local=case(s,90,-49,448,74,81,.98,leather,cognac,True)
            section('Pin punch and two driver handles')
            for j in (-1,0,1):
                d=j*.541
                top=local(d,-1.91-.17*j,8)
                end=local(d,-.81,8)
                l([top,end],5.4,saddle,10)
                l([top,top+Vector((0,0,9))],7.2,bronze,10)
                l([end-Vector((0,0,6)),end],6.1,gold,10)
